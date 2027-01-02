"""Workflow routes shared by the operator UI and its session-bound chat controller.

Managed research children retain their scoped execution tools.
"""

from __future__ import annotations

import json
from typing import Any, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from autohunt.app.server.bugbounty import engine
from autohunt.app.server.bugbounty.store import Limits, Start, active_seconds
from autohunt.app.server.bugbounty.tools import record

router = APIRouter(prefix="/api/bugbounty/sessions", tags=["bugbounty"])


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal[
        "asset",
        "actor",
        "artifact",
        "object",
        "operation",
        "coverage",
        "finding",
        "report_link",
        "followup",
        "lesson",
    ]
    data: dict[str, Any]


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bundle_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    reviewed: bool = False


class LimitReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    limits: Limits
    reviewed: bool = False


class Reconcile(BaseModel):
    execution: str
    outcome: Literal["completed", "not-applied"]
    reason: str = Field(min_length=10, max_length=5000)
    evidence: list[str] = Field(min_length=1)


def fail(exc):
    raise HTTPException(409, str(exc)) from None


@router.get("/{session_id}")
async def view(session_id: UUID):
    try:
        parent, _, store = engine.session_store(str(session_id))
        campaign = store.campaign()
        if (
            campaign
            and campaign["status"] == "running"
            and parent.session_id not in engine.TASKS
        ):
            # Do not declare another server process dead: test the actual lease.
            import fcntl

            path = store.root / "bugbounty.lock"
            if path.exists() and not path.is_symlink():
                with path.open("rb") as lock:
                    try:
                        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError:
                        pass
                    else:
                        store.update(
                            status="paused",
                            active_seconds=active_seconds(
                                campaign,
                                campaign.get("heartbeat_at", campaign["updated_at"]),
                            ),
                            reason="Runtime restarted; Resume continues saved checkpoints",
                        )
                        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
            elif not path.exists():
                store.update(
                    status="paused",
                    active_seconds=active_seconds(
                        campaign, campaign.get("heartbeat_at", campaign["updated_at"])
                    ),
                    reason="Runtime stopped before acquiring its lease; Resume saved state",
                )
        result = store.view()
        result["parent_session_id"] = parent.session_id
        if campaign:
            result["coverage_gaps"] = engine.coverage_gaps(store)
        return result
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/start")
async def start(session_id: UUID, request: Start):
    try:
        return engine.start(str(session_id), request)
    except (ValueError, OSError) as exc:
        fail(exc)


@router.get("/{session_id}/components")
async def components(session_id: UUID):
    from autohunt.app.server.bugbounty.components import catalog

    try:
        _, _, store = engine.session_store(str(session_id))
        result = catalog(engine.research.state().capability_registry)
        result["usage"] = store.records("tool_usage")
        result["scope"] = store.records("scope_entry")
        result["deferred_discoveries"] = store.records("discovery_lead")
        result["discoveries"] = store.records("discovery_observation")
        result["recon_modules"] = store.records("recon_module")
        return result
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/control/{action}")
async def control(session_id: UUID, action: Literal["pause", "resume", "stop"]):
    try:
        return await engine.control(str(session_id), action)
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/limits")
async def update_limits(session_id: UUID, request: LimitReview):
    try:
        return engine.update_limits(str(session_id), request.limits, request.reviewed)
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/records")
async def add_record(session_id: UUID, request: Record):
    try:
        _, plan, store = engine.session_store(str(session_id))
        c = store.campaign()
        if not c:
            raise ValueError("Start the workflow before adding owned resources")
        if c["status"] == "running":
            raise ValueError("Pause the workflow before editing resources")
        if len(json.dumps(request.data)) > 100000:
            raise ValueError("Resource record is too large")
        if request.kind == "report_link":
            if not c.get("approval") or c["approval"]["digest"] != (
                c.get("bundle") or {}
            ).get("digest"):
                raise ValueError(
                    "Approve the report bundle before linking a manually submitted report"
                )
            if request.data.get("platform") != plan["program"][
                "platform"
            ] or not request.data.get("report_id"):
                raise ValueError("Link a report ID on the selected platform")
            request.data.update(bundle_digest=c["bundle"]["digest"])
            eligible = [
                f["id"]
                for f in store.records("finding")
                if engine.report_ready(store, f)
            ]
            selected = request.data.get("finding_ids") or (
                eligible if len(eligible) == 1 else []
            )
            if not selected or any(identity not in eligible for identity in selected):
                raise ValueError(
                    "Choose the report-ready finding_ids submitted in this report"
                )
            request.data["finding_ids"] = selected
        result = record(store, plan, request.kind, request.data)
        if request.kind == "report_link":
            engine.launch_monitor(str(session_id))
        if request.kind in {"actor", "operation", "asset", "artifact", "coverage"}:
            store.update(
                status="paused",
                bundle=None,
                approval=None,
                reason="Resources changed; resume to validate the updated state",
            )
            for receipt in store.records("receipt"):
                store.put("receipt", {**receipt, "invalidated": True}, receipt["id"])
            with store.db() as db:
                db.execute(
                    "UPDATE jobs SET status='queued' WHERE stage IN ('critic','verification','replay','judge','triage','report','learning')"
                )
                if request.kind in {"actor", "operation"}:
                    db.execute(
                        "UPDATE jobs SET status='queued' WHERE stage IN ('access','testing','followup')"
                    )
                if request.kind == "artifact":
                    db.execute(
                        "UPDATE jobs SET status='queued' WHERE stage LIKE 'source%' OR stage IN ('packages','android','binary','dotnet')"
                    )
        return {"record": result, "workflow": store.view()}
    except (ValueError, OSError, KeyError) as exc:
        fail(exc)


@router.post("/{session_id}/review")
async def review(session_id: UUID, request: Review):
    try:
        return engine.approve(str(session_id), request.bundle_digest, request.reviewed)
    except (ValueError, OSError) as exc:
        fail(exc)


@router.get("/{session_id}/bundle")
async def bundle(session_id: UUID):
    try:
        _, _, store = engine.session_store(str(session_id))
        c = store.campaign()
        if not c or not c.get("bundle"):
            raise ValueError("No report bundle is ready")
        b = c["bundle"]
        return {
            **b,
            "report_text": (store.root / b["report"]["path"]).read_text(),
            "manifest": json.loads((store.root / b["manifest"]["path"]).read_text()),
        }
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/sync")
async def sync(session_id: UUID):
    try:
        return await engine.sync_reports(str(session_id))
    except (ValueError, OSError) as exc:
        fail(exc)


@router.post("/{session_id}/reconcile")
async def reconcile(session_id: UUID, request: Reconcile):
    try:
        _, _, store = engine.session_store(str(session_id))
        if store.campaign()["status"] == "running":
            raise ValueError("Pause before reconciling executions")
        row = store.get("execution", request.execution)
        if row["state"] != "uncertain":
            raise ValueError("This execution does not need reconciliation")
        store.evidence(request.evidence)
        store.put(
            "execution",
            {
                **row,
                "state": "reconciled",
                "operator_outcome": request.outcome,
                "reason": request.reason,
                "operator_evidence": request.evidence,
            },
            row["id"],
        )
        store.event("execution.reconciled", request.model_dump())
        return store.view()
    except (ValueError, OSError) as exc:
        fail(exc)
