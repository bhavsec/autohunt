"""Session-bound workflow controls for the interactive bugbounty agent."""

from typing import Any, Literal
from uuid import UUID

from autohunt.agents.tools import Tool
from autohunt.app.server import research
from autohunt.app.server.bugbounty import api, engine
from autohunt.app.server.bugbounty.store import Limits, Start


def is_controller(capability, definition):
    return bool(
        capability
        and definition
        and capability.name == "web-security"
        and definition.name == "bugbounty"
    )


class BugBountyController:
    def __init__(self, session):
        self.session = session
        self.identity = UUID(session.session_id)

    def get_tools(self):
        return [
            Tool.from_callable(method, offload=False)
            for method in (
                self.bugbounty_search_programs,
                self.bugbounty_preview_program,
                self.bugbounty_prepare,
                self.bugbounty_start,
                self.bugbounty_state,
                self.bugbounty_control,
                self.bugbounty_add_resource,
                self.bugbounty_update_limits,
                self.bugbounty_report,
                self.bugbounty_approve_report,
                self.bugbounty_sync_reports,
                self.bugbounty_reconcile,
            )
        ]

    def _plan(self, *, mutate=False):
        plan = research.read_plan(
            self.session._ensure_session_dir(), self.session.session_id
        )
        if plan is None:
            raise ValueError(
                "Call bugbounty_preview_program and bugbounty_prepare before starting this workflow"
            )
        if mutate and plan.get("source") == "bbctf":
            raise ValueError(
                "This controller does not restart or modify a stopped lab evaluation"
            )
        return plan

    async def bugbounty_search_programs(
        self, query: str = "", offset: int = 0, limit: int = 25
    ) -> dict:
        """Search open HuntDeck programs directly. Use the user's named program; clarify ambiguous choices in normal conversation, without asking for a slash command."""
        return await research.search_programs(
            research.ProgramSearch(query=query, offset=offset, limit=limit)
        )

    async def bugbounty_preview_program(self, platform: str, handle: str) -> dict:
        """Read the complete current program policy, active/excluded scope, freshness and review hashes. Inspect all constraints before preparing or starting research."""
        return await research.program_preview(
            research.ProgramSelection(platform=platform, handle=handle)
        )

    async def bugbounty_prepare(
        self,
        platform: str,
        handle: str,
        snapshot_sha256: str,
        scope_index: int,
        reviewed: bool = False,
        scope_mode: Literal["asset", "program"] = "program",
        authorization_sha256: str | None = None,
        scope_sha256: str | None = None,
        max_steps: int = 100,
        turn_timeout_seconds: int = 900,
    ) -> dict:
        """Save this chat's research plan after checking the preview and the user's requested scope. Pass the preview hashes unchanged and reviewed=true after reading the policy. This prepares only; it never starts target requests. Program mode covers full active permitted scope; asset mode narrows it."""
        request = research.PlanSelection(
            platform=platform,
            handle=handle,
            session_id=self.identity,
            snapshot_sha256=snapshot_sha256,
            authorization_sha256=authorization_sha256,
            scope_sha256=scope_sha256,
            scope_index=scope_index,
            reviewed=reviewed,
            scope_mode=scope_mode,
            model=self.session.model,
            agent="bugbounty",
            limits=research.ResearchLimits(
                max_steps=max_steps, turn_timeout_seconds=turn_timeout_seconds
            ),
        )
        return await research.prepare_session_plan(request, active_session=self.session)

    async def bugbounty_start(
        self,
        reviewed: bool = False,
        allow_mutations: bool = False,
        limits: dict[str, Any] | None = None,
        branches: list[str] | None = None,
        required_tests: list[str] | None = None,
        required_headers: dict[str, str] | None = None,
    ) -> dict:
        """Start the authorized, reviewed workflow directly in this session. Research runs in managed child sessions with shared scope, limits and evidence gates. Use only actions the user authorized; no target is started by selecting this agent alone. Existing workflows use bugbounty_control instead."""
        self._plan(mutate=True)
        config = {"reviewed": reviewed, "allow_mutations": allow_mutations}
        config.update(
            {
                name: value
                for name, value in {
                    "limits": limits,
                    "branches": branches,
                    "required_tests": required_tests,
                    "required_headers": required_headers,
                }.items()
                if value is not None
            }
        )
        return engine.start(
            self.session.session_id,
            Start.model_validate(config),
            active_session=self.session,
        )

    async def bugbounty_state(self) -> dict:
        """Inspect this session's saved plan, workflow, stages, coverage, findings, resources and blockers without starting or resuming anything."""
        plan = research.read_plan(
            self.session._ensure_session_dir(), self.session.session_id
        )
        if plan is None:
            return {
                "plan": None,
                "workflow": None,
                "next_tool": "bugbounty_search_programs",
            }
        return {"plan": plan, "workflow": await api.view(self.identity)}

    async def bugbounty_control(
        self, action: Literal["pause", "resume", "stop"]
    ) -> dict:
        """Pause, resume or stop this session's workflow directly. Preserve checkpoints and usage. Resume only when the user requested continuation; never restart an earlier stopped task merely because this agent was selected."""
        self._plan(mutate=action == "resume")
        _, _, store = engine.session_store(self.session.session_id)
        if (
            action == "resume"
            and (store.campaign() or {}).get("block_kind") == "cryptography"
        ):
            raise ValueError("A forbidden cryptographic path cannot be resumed")
        return await api.control(self.identity, action)

    async def bugbounty_add_resource(
        self,
        kind: Literal["asset", "actor", "artifact", "object", "report_link", "lesson"],
        data: dict[str, Any],
    ) -> dict:
        """Register an authorized owned resource using the same validation as Resources. Pause before edits. Credentials use private environment references; artifact paths must be authorized by the user. This cannot fabricate coverage, verification receipts, execution evidence or flags."""
        self._plan(mutate=True)
        return await api.add_record(self.identity, api.Record(kind=kind, data=data))

    async def bugbounty_update_limits(
        self, limits: dict[str, Any], reviewed: bool = False
    ) -> dict:
        """Apply explicitly requested, reviewed limits to a paused workflow. Consumption is never reset; program rate limits remain enforced. Do not increase allowances just to evade an exhausted budget."""
        self._plan(mutate=True)
        return engine.update_limits(
            self.session.session_id,
            Limits.model_validate(limits),
            reviewed,
            active_session=self.session,
        )

    async def bugbounty_report(self) -> dict:
        """Read the evidence-backed report bundle and its exact version digest. A draft is not a submission or approval."""
        self._plan()
        return await api.bundle(self.identity)

    async def bugbounty_approve_report(
        self, bundle_digest: str, reviewed: bool = False
    ) -> dict:
        """Record the user's explicit approval of this exact report bundle after showing it for review. Never self-approve a generated report. This sends no report or message to a third party."""
        self._plan(mutate=True)
        return await api.review(
            self.identity, api.Review(bundle_digest=bundle_digest, reviewed=reviewed)
        )

    async def bugbounty_sync_reports(self) -> dict:
        """Refresh linked report metadata and local follow-up drafts. This does not send messages, submit reports or start retesting."""
        self._plan(mutate=True)
        return await api.sync(self.identity)

    async def bugbounty_reconcile(
        self,
        execution: str,
        outcome: Literal["completed", "not-applied"],
        reason: str,
        evidence: list[str],
    ) -> dict:
        """Reconcile an uncertain execution only after inspecting real evidence of its outcome. Pause first; never assume a failed request had no effect."""
        self._plan(mutate=True)
        return await api.reconcile(
            self.identity,
            api.Reconcile(
                execution=execution, outcome=outcome, reason=reason, evidence=evidence
            ),
        )
