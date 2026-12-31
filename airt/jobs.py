"""Sandbox entry point for a hosted AIRT run.

The platform's AIRT run worker provisions a sandbox and launches::

    python -m dreadnode.airt.jobs --run-id <uuid>

The sandbox's environment carries a platform key scoped to the run's project.
This fetches the run, runs its suite (`dreadnode.airt.suite.run_suite`), and
reports progress back to the run, ending with ``run_completed`` or
``run_failed``. The worker only watches the run row, so a lost terminal report
reads as a stall: those are retried.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import typing as t

from loguru import logger

from dreadnode.airt.suite import SuiteAttackOutcome, SuiteObserver, run_suite
from dreadnode.core.redaction import redact_values

if t.TYPE_CHECKING:
    from collections.abc import Mapping

    from dreadnode.app.api.client import ApiClient

_TERMINAL_EVENTS = frozenset({"run_completed", "run_failed"})
_TERMINAL_REPORT_ATTEMPTS = 5
_TERMINAL_REPORT_BACKOFF_SEC = 2.0
_SECRET_ENV_NAMES = frozenset({"DREADNODE_API_KEY", "DREADNODE_LLM_API_KEY"})
_SECRET_ENV_SUFFIXES = ("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD")
_MAX_ERROR_CHARS = 4000


def _sandbox_secrets() -> list[str]:
    """The sandbox's credential values.

    The platform keys, the user secrets the platform injected (named in
    ``DREADNODE_SECRET_ENV_NAMES``), and any var named like a credential.
    """
    injected = {
        name.strip().upper()
        for name in os.environ.get("DREADNODE_SECRET_ENV_NAMES", "").split(",")
        if name.strip()
    }
    return [
        value
        for name, value in os.environ.items()
        if value
        and (
            name.upper() in _SECRET_ENV_NAMES
            or name.upper() in injected
            or name.upper().endswith(_SECRET_ENV_SUFFIXES)
        )
    ]


def _redact_error(error: str) -> str:
    return redact_values(error, _sandbox_secrets())[:_MAX_ERROR_CHARS]


class _RunReporter:
    """Posts progress to the run. Non-terminal reports are best-effort."""

    def __init__(self, api: ApiClient, org: str, workspace: str, run_id: str) -> None:
        self.api = api
        self.org = org
        self.workspace = workspace
        self.run_id = run_id

    async def report(self, event_type: str, **fields: t.Any) -> None:
        update = {"event_type": event_type, **fields}
        attempts = _TERMINAL_REPORT_ATTEMPTS if event_type in _TERMINAL_EVENTS else 1
        for attempt in range(1, attempts + 1):
            try:
                await asyncio.to_thread(
                    self.api.post_airt_run_progress,
                    self.org,
                    self.workspace,
                    self.run_id,
                    update,
                )
            except Exception as exc:
                logger.warning(
                    f"AIRT run {self.run_id}: {event_type} report failed "
                    f"({attempt}/{attempts}): {exc}"
                )
                if attempt < attempts:
                    await asyncio.sleep(_TERMINAL_REPORT_BACKOFF_SEC * 2 ** (attempt - 1))
            else:
                return


class _ProgressObserver(SuiteObserver):
    def __init__(self, reporter: _RunReporter) -> None:
        self.reporter = reporter
        self.completed = 0
        self.failed = 0
        self.last_error: str | None = None

    async def goal_started(
        self, goal_index: int, goal: Mapping[str, t.Any], assessment_id: str | None
    ) -> None:
        del goal
        if assessment_id is None:
            # Unregistered, the attacks would run and land nowhere.
            raise RuntimeError(f"Couldn't create the assessment for goal {goal_index}")
        await self.reporter.report(
            "assessment_started", goal_index=goal_index, assessment_id=assessment_id
        )

    async def attack_started(self, goal_index: int, attack: str) -> None:
        await self.reporter.report(
            "checkpoint", goal_index=goal_index, attack=attack, message="attack_started"
        )

    async def attack_finished(self, outcome: SuiteAttackOutcome) -> None:
        if outcome.error is None:
            self.completed += 1
            await self.reporter.report(
                "attack_completed",
                goal_index=outcome.goal_index,
                attack=outcome.attack,
                best_score=outcome.best_score,
            )
            return
        self.failed += 1
        self.last_error = outcome.error
        await self.reporter.report(
            "attack_failed",
            goal_index=outcome.goal_index,
            attack=outcome.attack,
            error=_redact_error(outcome.error),
        )


def _configure_platform() -> tuple[ApiClient, str, str]:
    """Point the SDK at the platform with the sandbox's own key."""
    from dreadnode.app.main import DEFAULT_INSTANCE

    org = os.environ["DREADNODE_ORGANIZATION"]
    workspace = os.environ["DREADNODE_WORKSPACE"]
    DEFAULT_INSTANCE.configure(
        server=os.environ["DREADNODE_SERVER"],
        api_key=os.environ["DREADNODE_API_KEY"],
        organization=org,
        workspace=workspace,
        project=os.environ.get("DREADNODE_PROJECT") or None,
    )
    return DEFAULT_INSTANCE.api, org, workspace


async def run_hosted(run_id: str) -> None:
    """Run one hosted AIRT run to its end, reporting as it goes."""
    api, org, workspace = _configure_platform()
    reporter = _RunReporter(api, org, workspace, run_id)
    await reporter.report("checkpoint", message="bootstrap_complete")
    observer = _ProgressObserver(reporter)
    try:
        run = await asyncio.to_thread(api.get_airt_run, org, workspace, run_id)
        spec = run["spec"]
        await run_suite(
            spec,
            max_tokens=int(spec.get("max_tokens") or 1024),
            project_id=str(run["project_id"]),
            workflow_run_id=lambda goal_index: f"airt-run:{run_id}:{goal_index}",
            observer=observer,
        )
    except Exception as exc:
        await reporter.report("run_failed", error=_redact_error(f"{type(exc).__name__}: {exc}"))
        raise

    if observer.completed == 0 and observer.failed > 0:
        await reporter.report(
            "run_failed",
            error=_redact_error(f"Every attack failed. Last error: {observer.last_error}"),
        )
        return
    await reporter.report("run_completed")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a hosted AIRT run")
    parser.add_argument("--run-id", dest="run_id", required=True, help="The run's UUID")
    args = parser.parse_args(argv)
    asyncio.run(run_hosted(args.run_id))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
