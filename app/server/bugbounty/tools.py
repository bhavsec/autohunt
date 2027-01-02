"""Scoped tools: execution-produced evidence and session-owned research records.

Native capability exports, referenced CLIs and packaged scripts run through a
session-owned process/HTTP lease. Specialists and skill packages retain their
qualified identities; configured services retain their existing settings.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import inspect
import json
import os
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

import httpx

from autohunt.agents.tools import Tool
from autohunt.app.server.bugbounty.store import (
    StageResult,
    Store,
    matches,
    now,
    require_scope,
)
from autohunt.app.server.research import canonical, digest

READ_ONLY = {"critic", "triage", "report", "learning"}
RECORDS = {
    "ctf": {"asset", "operation", "actor", "object", "finding", "lesson"},
    "scope": {"asset"},
    "discovery": {"asset"},
    "enrichment": {"asset"},
    "mapping": {"operation", "actor"},
    "access": {"actor", "object"},
    "testing": {"operation", "object", "coverage", "finding"},
    "followup": {"operation", "object", "coverage", "finding"},
    "critic": {"receipt"},
    "verification": {"receipt"},
    "replay": {"receipt"},
    "triage": {"receipt"},
    "source": {"finding"},
    "packages": {"finding"},
    "android": {"finding"},
    "binary": {"finding"},
    "dotnet": {"finding"},
    "ai": {"finding"},
    "learning": {"lesson"},
    "report": set(),
    "specialist": {"finding"},
}

for _name in ("clustering", "asm-review", "asm-report"):
    RECORDS[_name] = {"asset"}
for _name in (
    "source-cve",
    "source-history",
    "source-vulns",
    "source-supply-chain",
    "source-paths",
    "source-review",
):
    RECORDS[_name] = {"finding"}
READ_ONLY.update({"clustering", "asm-review", "asm-report", "source-review"})


def env_value(name: str) -> str:
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,127}", name):
        raise ValueError("Use a private environment variable reference")
    from dotenv import dotenv_values

    value = os.environ.get(name) or dotenv_values(
        Path(__file__).resolve().parents[3] / ".env"
    ).get(name)
    if not value:
        raise ValueError(f"Missing target credential variable: {name}")
    return str(value)


def actor_applies(actor: dict, url: str) -> bool:
    if not actor.get("origin"):
        return True
    a, b = urlsplit(actor["origin"]), urlsplit(url)
    return (a.scheme, a.netloc) == (b.scheme, b.netloc)


def record(
    store: Store, plan: dict, kind: str, data: dict, *, job: dict | None = None
) -> dict:
    phase = "specialist" if job and job["stage"].startswith("specialist:") else (job or {}).get("stage", "")
    if job and kind not in RECORDS.get(phase, set()):
        allowed = ", ".join(sorted(RECORDS.get(phase, set()))) or "none"
        raise ValueError(
            f"This record is not writable in the current stage; writable types: {allowed}"
        )
    if len(canonical(data)) > 100000:
        raise ValueError("Research record is too large")
    data = dict(data)
    identity = data.pop("id", None)
    if identity and not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", identity):
        raise ValueError("Invalid record ID")
    if kind == "asset":
        if not isinstance(data.get("url"), str) or not data["url"].strip():
            raise ValueError(
                "Asset records require a nonempty url field, for example {'url': 'https://app.example.com/'}"
            )
        data["url"] = require_scope(plan, str(data["url"]))
        identity = digest(data["url"])[:24]
        existing = next((a for a in store.records("asset") if a["id"] == identity), {})
        if job and data.get("disposition") == "excluded":
            raise ValueError("Only the operator can defer an approved asset")
        data = {**existing, **data}
        if data.get("disposition") not in {None, "queued", "excluded"}:
            raise ValueError("Asset disposition must be queued or excluded")
        if data.get("disposition") == "excluded" and not data.get("reason"):
            raise ValueError("An excluded/deferred asset requires an explicit reason")
        if (
            not isinstance(data.get("priority", 50), int)
            or not 0 <= data.get("priority", 50) <= 100
        ):
            raise ValueError("Asset priority must be between 0 and 100")
        if len(store.records("asset")) >= store.campaign()["config"]["limits"][
            "max_assets"
        ] and not any(r["id"] == identity for r in store.records("asset")):
            raise ValueError(
                "Asset limit reached; keep additional discoveries as blocked leads"
            )
    elif kind == "actor":
        allowed = {
            "role",
            "headers_env",
            "fields_env",
            "description",
            "required",
            "origin",
            "id",
        }
        if set(data) - allowed:
            raise ValueError("Actors store references, never passwords or cookies")
        previous = next(
            (a for a in store.records("actor") if a["id"] == identity), {}
        ) if identity else {}
        if job and (previous.get("headers_env") or previous.get("fields_env")):
            raise ValueError("Credential-bound actors can only be edited by the operator")
        # Metadata updates must not discard an existing origin or credential refs.
        # Explicit values (including empty credential maps) still replace old values.
        retained = {k: v for k, v in previous.items() if k in allowed and k != "id"}
        if "origin" in data:
            if data["origin"]:
                data["origin"] = require_scope(plan, str(data["origin"]))
            before = urlsplit(previous.get("origin") or "")
            after = urlsplit(data["origin"] or "")
            if (before.scheme, before.netloc) != (after.scheme, after.netloc):
                # Moving an account must not implicitly rebind old secrets.
                retained.pop("headers_env", None)
                retained.pop("fields_env", None)
        data = {**retained, **data}
        data.setdefault("role", "user")
        data.setdefault("required", True)
        if identity == "anonymous" and (
            data.get("headers_env")
            or data.get("fields_env")
            or data["role"] != "unauthenticated"
        ):
            raise ValueError("The anonymous actor cannot be authenticated")
        if data.get("origin") or data.get("headers_env") or data.get("fields_env"):
            data["origin"] = require_scope(plan, str(data.get("origin", "")))
        for header, name in data.get("headers_env", {}).items():
            if not re.fullmatch(r"[A-Za-z0-9-]+", header):
                raise ValueError("Invalid credential header")
            if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,127}", name):
                raise ValueError("Use environment references for credentials")
        fields = data.get("fields_env", {})
        if not isinstance(fields, dict) or any(
            not isinstance(v, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,127}", v)
            for v in fields.values()
        ):
            raise ValueError(
                "Browser fields use private environment variable references"
            )
        # Agents can propose access needs; only the operator can bind credential references.
        if job and (data.get("headers_env") or data.get("fields_env")):
            raise ValueError("Bind credentials through /bugbounty Resources")
    elif kind == "artifact":
        if job:
            raise ValueError("Only the operator can authorize a local artifact")
        path = Path(data["path"]).expanduser().resolve(strict=True)
        if not path.is_file() and not path.is_dir():
            raise ValueError("Choose a local file or source directory")
        data = {"path": str(path), "description": str(data.get("description", ""))}
        if path.is_file() and path.stat().st_size <= 2_000_000:
            proof = store.put(
                "evidence",
                {
                    **store.artifact(path.read_bytes(), ".bin"),
                    "kind": "operator-import",
                    "source_path": str(path),
                    "actor": "operator",
                    "child": "operator",
                    "at": now(),
                },
            )
            data["evidence"] = [proof["id"]]
    elif kind == "operation":
        data["url"] = require_scope(plan, str(data["url"]))
        data["method"] = str(data.get("method", "GET")).upper()
        if data["method"] not in {
            "GET",
            "HEAD",
            "OPTIONS",
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        }:
            raise ValueError("Unknown operation method")
        if not data.get("description"):
            raise ValueError("Describe the business operation")
        if not isinstance(data.get("auth_required"), bool):
            raise ValueError("Specify whether this operation requires authentication")
        data["actors"] = list(
            dict.fromkeys(
                (data.get("actors") or ["anonymous"])
                + [
                    a["id"]
                    for a in store.records("actor")
                    if a.get("required") and actor_applies(a, data["url"])
                ]
            )
        )
        for actor in data["actors"]:
            if not actor_applies(store.get("actor", actor), data["url"]):
                raise ValueError("Actor is bound to a different application origin")
        identity = digest([data["method"], data["url"]])[:24]
    elif kind == "object":
        store.get("actor", data["actor"])
        proofs = store.evidence([data["creation_evidence"]])
        if proofs[0].get("actor") != data["actor"]:
            raise ValueError("Object creation must match its owner")
        if proofs[0].get("method") not in {"POST", "PUT", "PATCH"}:
            raise ValueError("Object creation needs its actual state-changing request")
    elif kind == "coverage":
        if (
            job
            and job.get("operations")
            and data.get("operation") not in job["operations"]
        ):
            raise ValueError("This coverage cell belongs to another operation batch")
        op = store.get("operation", data["operation"])
        require_scope(plan, op["url"])
        if data["actor"] not in op["actors"]:
            raise ValueError("Actor is not assigned to this operation")
        if data["test"] not in store.campaign()["config"]["required_tests"]:
            raise ValueError("Unknown coverage class")
        if data["status"] not in {"tested", "blocked", "excluded", "not-applicable"}:
            raise ValueError(
                "Invalid coverage outcome; use tested, blocked, excluded or not-applicable"
            )
        if data["status"] == "tested":
            if not data.get("evidence"):
                raise ValueError("Tested coverage requires execution evidence")
            evidence = store.evidence(data["evidence"])
            if not any(
                e.get("actor") == data["actor"]
                and e.get("url") == op["url"]
                and e.get("method") == op["method"]
                for e in evidence
            ):
                raise ValueError(
                    "Coverage evidence must identify this operation and actor. Include a matching baseline evidence ID from bounty_state.operation.matching_execution_evidence_ids alongside any modified-query/control evidence."
                )
        elif not data.get("reason"):
            raise ValueError("An explicit outcome reason is required")
        identity = digest([data["operation"], data["actor"], data["test"]])[:24]
    elif kind == "finding":
        data["url"] = require_scope(plan, str(data["url"]))
        if not all(
            data.get(k) for k in ("title", "impact", "prerequisites", "description")
        ):
            raise ValueError(
                "Findings need title, description, realistic prerequisites and impact"
            )
        if not data.get("evidence"):
            raise ValueError("A candidate needs observed execution evidence")
        store.evidence(data["evidence"])
        data["origin_child"] = job["child"] if job else "operator"
        data["origin_stage"] = job["stage"] if job else "operator"
        if (
            not isinstance(data.get("reproduction_steps"), list)
            or not data["reproduction_steps"]
            or not all(
                isinstance(v, str) and v.strip() for v in data["reproduction_steps"]
            )
        ):
            raise ValueError("Reproduction steps are required")
        data["version"] = digest(
            {
                k: v
                for k, v in data.items()
                if k
                not in {
                    "version",
                    "status",
                    "origin_child",
                    "origin_stage",
                    "job",
                    "updated_at",
                    "id",
                }
            }
        )
        data["status"] = "candidate"
        if identity:
            previous = store.get("finding", identity)
            require_scope(plan, previous["url"])
            if previous["version"] != data["version"]:
                store.update(
                    approval=None,
                    bundle=None,
                    status="running" if job else "paused",
                    reason="" if job else "Finding changed; revalidation required",
                )
                for r in store.records("receipt"):
                    if r.get("finding") == identity:
                        store.put("receipt", {**r, "invalidated": True}, r["id"])
                with store.db() as db:
                    db.execute(
                        "UPDATE jobs SET status='queued' WHERE finding=?", (identity,)
                    )
    elif kind == "receipt":
        if not job or not job["finding"]:
            raise ValueError("A receipt must be produced by a finding review job")
        finding = store.get("finding", job["finding"])
        if data.get("verdict") not in {"pass", "reject", "needs-work"} or not data.get(
            "reason"
        ):
            raise ValueError(
                "A reasoned pass, reject or needs-work verdict is required"
            )
        data.update(
            finding=finding["id"],
            finding_version=finding["version"],
            stage=job["stage"],
            child=job["child"],
        )
        if job["stage"] in {"verification", "replay"} and data["verdict"] == "pass":
            if len(set(data.get("evidence", []))) < 2:
                raise ValueError(
                    "Require separate baseline/control and impact executions"
                )
            evidence = store.evidence(data["evidence"], child=job["child"])
            if any(e.get("kind") not in {"http", "browser"} for e in evidence):
                raise ValueError(
                    "Live verification requires actual HTTP/browser executions"
                )
            if len({e["sha256"] for e in evidence}) < 2:
                raise ValueError("Control and impact evidence must differ")
            if (
                finding.get("category") in {"authorization", "idor", "bola"}
                and len({e.get("actor") for e in evidence}) < 2
            ):
                raise ValueError(
                    "Access-control replay requires two distinct owned actors"
                )
            if not all(data.get(k) for k in ("controls", "prerequisites", "impact")):
                raise ValueError(
                    "Document controls, realistic prerequisites and observed impact"
                )
            if any(
                e.get("url") and not require_scope(plan, e["url"]) for e in evidence
            ):
                raise ValueError("Out-of-scope evidence")
            if job["stage"] == "replay" and job["child"] == finding.get("origin_child"):
                raise ValueError("Replay must be independent")
        if job["stage"] == "triage" and data["verdict"] == "pass":
            if (
                data.get("severity")
                not in {"critical", "high", "medium", "low", "informational"}
                or not re.fullmatch(r"CWE-[0-9]+", str(data.get("cwe", "")))
                or not data.get("eligibility")
            ):
                raise ValueError(
                    "Final triage needs severity, CWE and program-specific eligibility reasoning"
                )
        identity = digest([finding["id"], finding["version"], job["stage"]])[:24]
    elif kind in {"report_link", "followup", "lesson"}:
        if job and kind != "lesson":
            raise ValueError("Only the operator links submitted reports")
    else:
        raise ValueError("Unknown research record type")
    if job:
        data["job"] = job["id"]
    result = store.put(kind, data, identity)
    if kind == "actor" and result.get("required"):
        for operation in store.records("operation"):
            if result["id"] not in operation["actors"] and actor_applies(
                result, operation["url"]
            ):
                store.put(
                    "operation",
                    {**operation, "actors": [*operation["actors"], result["id"]]},
                    operation["id"],
                )
    store.event("record.updated", {"kind": kind, "id": result["id"]})
    return result


class CampaignTools:
    def __init__(self, store: Store, plan: dict, job: dict, registry=None):
        self.store, self.plan, self.job, self.registry = store, plan, job, registry
        if job.get("asset"):
            approved = [
                a["url"]
                for a in store.records("asset")
                if matches(a["url"], job["asset"])
            ]
            if not approved:
                raise ValueError(
                    "Queue an approved asset covering this stage before dispatch"
                )
            selected = max(approved, key=len)
            self.plan = {**plan, "scope_mode": "asset", "target": {**plan["target"], "identifier": selected}}
        self.clients: dict[str, httpx.AsyncClient] = {}
        self.contexts: dict[str, Any] = {}
        self.playwright = None
        self.lock = asyncio.Lock()

    def tools(self):
        methods = [
            self.bounty_state,
            self.bounty_read_evidence,
            self.bounty_skill,
            self.bounty_record,
            self.bounty_finish,
            self.bounty_knowledge,
            self.bounty_read_artifact,
            self.bounty_inspect_artifact,
            self.bounty_components,
        ]
        if self.job["stage"] not in READ_ONLY and not self.anonymous_access_only():
            methods += [self.bounty_http, self.bounty_browser, self.bounty_tool_call, self.bounty_command, self.bounty_script]
            if not self.job["stage"].startswith("specialist:"):
                methods.append(self.bounty_specialist)
        if self.job["stage"] == "discovery":
            methods += [self.bounty_passive_recon, self.bounty_bbot_recon]
        if self.plan.get("source") == "bbctf":
            methods = [method for method in methods if method != self.bounty_knowledge]
            if self.job["stage"] not in READ_ONLY:
                methods.append(self.bounty_bind_auth)
            if self.job["stage"] == "ctf":
                methods.append(self.bounty_submit_flag)
        return [Tool.from_callable(fn, offload=False) for fn in methods]

    async def bounty_bind_auth(self, actor: str, evidence: str, token_path: list[str], scheme: str = "Bearer", header: str = "Authorization") -> dict:
        """Bind a JSON token from this named lab actor's successful completed POST authentication response to its exact origin. Record the actor with id/origin, then make its login request with actor set to that exact id. Pass the returned evidence ID and token_path as response-body keys, e.g. ['data', 'access_token']. Rebinding the same actor/header replaces its previous credential; use distinct actor IDs for separate authentication contexts and obtain each response as that actor. Inline Authorization headers are stripped by native tools. The runtime stores the server-issued token privately and injects it in managed HTTP/browser/native requests for this actor. Tokens cannot be supplied or fabricated as arguments. Replay requires its own fresh login proof."""
        from autohunt.app.server.bugbounty.session_auth import bind

        async with self.lock:
            return await bind(self, actor, evidence, token_path, scheme, header)

    async def bounty_submit_flag(self, candidate: str, evidence: list[str]) -> dict:
        """Verify a lab flag against the platform using current-run inspected target evidence. Account baseline flags never count as discoveries. The management credential stays outside agent tools and target requests."""
        from autohunt.app.server.ctf import submit

        async with self.lock:
            return await submit(self, candidate, evidence)

    async def bounty_components(self, kind: str = "", query: str = "", offset: int = 0, limit: int = 30, include_schema: bool = False) -> dict:
        """Discover all capability tools, MCP exports, skills, agents and workers with routes/prerequisites. Inventory is not execution coverage. Request an exact tool ID and include_schema before native invocation."""
        from autohunt.app.server.bugbounty.components import catalog

        self.require_running()
        if offset < 0 or not 1 <= limit <= 100:
            raise ValueError("Use nonnegative offset and limit 1..100")
        result = catalog(self.registry)
        rows = [r for r in result["components"] if (not kind or r["kind"] == kind) and (not query or query.casefold() in (r["id"] + " " + r.get("name", "")).casefold())]
        page = rows[offset:offset+limit]
        if not include_schema:
            page = [{k: v for k, v in row.items() if k != "input_schema"} for row in page]
        return {"components": page, "total": len(rows), "has_more": offset+limit < len(rows), "totals": result["totals"], "enumeration_complete": result["enumeration_complete"], "coverage_definition": result["coverage_definition"]}

    async def bounty_tool_call(self, tool: str, arguments: dict[str, Any], artifact: str = "", actor: str = "anonymous") -> dict:
        """Invoke a qualified native capability/MCP tool from bounty_components using its original schema. Arguments remain bound to approved URLs/artifacts; opaque command overrides and automatic submissions are unavailable. Actual inspected HTTP evidence is stored separately from tool output."""
        from autohunt.app.server.bugbounty.bridge import call

        try:
            return await call(self, tool, arguments, artifact, actor)
        except Exception as exc:
            self.store.put("tool_usage", {"tool": tool, "job": self.job['id'], "child": self.job['child'], "status": "blocked", "reason": str(exc)[:1000]})
            raise

    async def bounty_command(self, command: str, arguments: list[str], artifact: str = "", actor: str = "anonymous") -> dict:
        """Run an actual CLI referenced by installed capability skills, with a literal argv, private output, inspected HTTP and no direct network escape. Discover qualified command identities/prerequisites in bounty_components. No shell pipelines or arbitrary inline interpreters."""
        from autohunt.app.server.bugbounty.bridge import command as invoke

        try:
            return await invoke(self, command, arguments, artifact, actor)
        except Exception as exc:
            self.store.put("tool_usage", {"tool": command, "job": self.job['id'], "child": self.job['child'], "status": "blocked", "reason": str(exc)[:1000]})
            raise

    async def bounty_script(self, script: str, arguments: list[str], artifact: str = '', actor: str = 'anonymous') -> dict:
        """Execute an existing packaged capability/skill helper by its exact catalog ID and pinned source hash. Uses inspected HTTP, private output and bound artifact arguments. Inline code, arbitrary scripts and installers are unavailable."""
        from autohunt.app.server.bugbounty.bridge import script as invoke

        return await invoke(self,script,arguments,artifact,actor)

    async def bounty_bbot_recon(self, roots: list[str] | None = None) -> dict:
        """Run actual BBOT passive subdomain discovery across reviewed active program roots. Existing automatic recon checkpoints are reused; every discovered hostname is checked against current exclusions before queuing."""
        from autohunt.app.server.bugbounty.recon import execute_bbot

        if self.job["stage"] != "discovery":
            raise ValueError("BBOT belongs to discovery")
        from autohunt.app.server.bugbounty.recon import roots as program_roots

        selected = program_roots(self.plan) if roots is None else roots
        prior = [j for j in self.store.jobs() if j["stage"] == "bbot" and j["status"] == "completed" and j["asset"] in selected]
        pending = [root for root in selected if root not in {j["asset"] for j in prior}]
        result = await execute_bbot(self, pending) if pending else {}
        return {**result, "saved_root_checkpoints": [{"root": j["asset"], "result": j["body"]} for j in prior]}

    async def bounty_specialist(self, agent: str, goal: str) -> dict:
        """Delegate a focused question to any qualified capability agent. It inherits scope, model, shared limits, tools and private evidence; its advice never bypasses coverage or independent verification gates."""
        from autohunt.app.server.bugbounty.engine import specialist

        self.require_running()
        return await specialist(self, agent, goal)

    def anonymous_access_only(self) -> bool:
        if (
            self.job["stage"] != "access"
            or self.store.campaign()["config"]["allow_mutations"]
        ):
            return False
        operations = [
            op
            for op in self.store.records("operation")
            if matches(self.job.get("asset") or self.plan["target"]["identifier"], op["url"])
        ]
        return bool(operations) and all(
            op.get("auth_required") is False
            and set(op.get("actors", [])) == {"anonymous"}
            for op in operations
        )

    def require_running(self):
        c = self.store.campaign()
        if c["status"] != "running":
            raise ValueError("Workflow is not running")

    async def close(self):
        for context in list(self.contexts.values()):
            with contextlib.suppress(Exception):
                await context.close()
        self.contexts.clear()
        for client in list(self.clients.values()):
            with contextlib.suppress(Exception):
                await client.aclose()
        self.clients.clear()
        if self.playwright:
            with contextlib.suppress(Exception):
                await self.playwright.stop()
            self.playwright = None

    def cookie_path(self, actor: str) -> Path:
        scope = self.job["child"] if self.job["stage"] == "replay" else "shared"
        return self.store.root / ("cookies-" + digest([actor, scope])[:24] + ".json")

    def load_cookies(self, actor: str) -> list[dict]:
        path = self.cookie_path(actor)
        if path.is_symlink():
            raise ValueError("Cookie storage cannot be a symlink")
        return json.loads(path.read_text()) if path.exists() else []

    def restore_http_cookies(self, actor: str, cookies: list[dict]):
        from http.cookiejar import Cookie

        client = self.clients[actor]
        client.cookies.clear()
        for c in cookies:
            expires = c.get("expires", -1)
            client.cookies.jar.set_cookie(
                Cookie(
                    version=0,
                    name=c["name"],
                    value=c["value"],
                    port=None,
                    port_specified=False,
                    domain=c["domain"],
                    domain_specified=True,
                    domain_initial_dot=c["domain"].startswith("."),
                    path=c.get("path", "/"),
                    path_specified=True,
                    secure=c.get("secure", False),
                    expires=expires if expires > 0 else None,
                    discard=expires <= 0,
                    comment=None,
                    comment_url=None,
                    rest={"HttpOnly": None} if c.get("httpOnly") else {},
                    rfc2109=False,
                )
            )

    def save_cookies(self, actor: str, cookies: list[dict]):
        from autohunt.app.server.bugbounty.engine import atomic_json

        atomic_json(self.cookie_path(actor), cookies)

    def capture(
        self,
        data: bytes,
        *,
        url: str = "",
        actor: str = "anonymous",
        kind: str = "http",
        suffix: str = ".json",
        execution: str = "",
        method: str = "",
    ) -> dict:
        artifact = self.store.artifact(data, suffix)
        return self.store.put(
            "evidence",
            {
                **artifact,
                "url": url,
                "actor": actor,
                "kind": kind,
                "child": self.job["child"],
                "job": self.job["id"],
                "execution": execution,
                "method": method,
                "at": now(),
            },
        )

    async def throttle(self):
        from autohunt.app.server.bugbounty.engine import freshness

        campaign = self.store.campaign()
        checked = campaign.get("policy_checked_at", 0)
        if time.time() - checked > 60:
            await freshness(self.plan)
            self.store.update(policy_checked_at=time.time())
        self.store.charge("requests")
        with self.store.db() as db:
            c = json.loads(
                db.execute("SELECT body FROM campaign WHERE id=1").fetchone()[0]
            )
            timestamp = time.time()
            scheduled = max(timestamp, c.get("next_request_at", timestamp))
            c["next_request_at"] = (
                scheduled + 1 / c["config"]["limits"]["requests_per_second"]
            )
            db.execute(
                "UPDATE campaign SET body=? WHERE id=1", (canonical(c).decode(),)
            )
        await asyncio.sleep(max(0, scheduled - time.time()))
        self.require_running()

    def headers(self, actor: str, url: str = "") -> dict[str, str]:
        from autohunt.app.server.bugbounty import session_auth

        data = self.store.get("actor", actor)
        origin, destination = urlsplit(data.get("origin", "")), urlsplit(url)
        if data.get("headers_env") and (origin.scheme, origin.netloc) != (
            destination.scheme,
            destination.netloc,
        ):
            return {}
        return {
            **session_auth.headers(self, actor, url),
            **{name: env_value(ref) for name, ref in data.get("headers_env", {}).items()},
        }

    def bound_secret(self, actor: str, reference: str, url: str) -> str:
        data = self.store.get("actor", actor)
        if reference not in data.get("fields_env", {}).values() or not actor_applies(
            data, url
        ):
            raise ValueError(
                "This credential reference is not bound to the actor and application origin"
            )
        require_scope(self.plan, url)
        return env_value(reference)

    async def bounty_http(
        self,
        url: str,
        method: str = "GET",
        actor: str = "anonymous",
        headers: dict[str, str] | None = None,
        body: str = "",
    ) -> dict:
        """Execute a scoped request as an owned actor. Every redirect is checked; evidence is captured by the runtime."""
        self.require_running()
        url = require_scope(self.plan, url)
        method = method.upper()
        c = self.store.campaign()
        if method not in {"GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"}:
            raise ValueError("Unsupported method")
        if (
            method not in {"GET", "HEAD", "OPTIONS"}
            and not c["config"]["allow_mutations"]
        ):
            raise ValueError(
                "State-changing requests require operator authorization in workflow settings"
            )
        if headers and any(
            k.lower() in {"host", "authorization", "cookie", "proxy-authorization"}
            for k in headers
        ):
            raise ValueError("Use an actor credential reference for authentication")
        if actor not in self.clients:
            client = httpx.AsyncClient(
                timeout=30, follow_redirects=False, trust_env=False
            )
            self.clients[actor] = client
            self.restore_http_cookies(actor, self.load_cookies(actor))
        async with self.lock:
            for _ in range(6):
                url = require_scope(self.plan, url)
                request_headers = {
                    **(headers or {}),
                    **self.headers(actor, url),
                    **c["config"]["required_headers"],
                }
                await self.throttle()
                execution = self.store.put(
                    "execution",
                    {
                        "state": "running",
                        "url": url,
                        "method": method,
                        "child": self.job["child"],
                        "mutating": method not in {"GET", "HEAD", "OPTIONS"},
                    },
                )
                try:
                    async with self.clients[actor].stream(
                        method, url, headers=request_headers, content=body.encode()
                    ) as response:
                        content = bytearray()
                        async for chunk in response.aiter_bytes():
                            content.extend(chunk)
                            if len(content) > 2_000_000:
                                raise ValueError(
                                    "Response exceeds evidence size limit; request a smaller resource"
                                )
                        result = {
                            "url": url,
                            "method": method,
                            "actor": actor,
                            "status": response.status_code,
                            "headers": dict(response.headers),
                            "body": bytes(content).decode("utf-8", errors="replace"),
                            "request_body": body,
                        }
                    evidence = self.capture(
                        canonical(result),
                        url=url,
                        actor=actor,
                        execution=execution["id"],
                        method=method,
                    )
                    self.store.put(
                        "execution",
                        {**execution, "state": "completed", "evidence": evidence["id"]},
                        execution["id"],
                    )
                    cookies = [
                        {
                            "name": v.name,
                            "value": v.value,
                            "domain": v.domain,
                            "path": v.path,
                            "expires": v.expires or -1,
                            "secure": v.secure,
                            "httpOnly": v.has_nonstandard_attr("HttpOnly"),
                        }
                        for v in self.clients[actor].cookies.jar
                    ]
                    self.save_cookies(actor, cookies)
                    if actor in self.contexts:
                        await self.contexts[actor].add_cookies(cookies)
                except BaseException:
                    # A request accepted by the server has an uncertain outcome until reconciled.
                    self.store.put(
                        "execution",
                        {**execution, "state": "uncertain"},
                        execution["id"],
                    )
                    raise
                if response.status_code in {
                    301,
                    302,
                    303,
                    307,
                    308,
                } and response.headers.get("location"):
                    next_url = require_scope(
                        self.plan, urljoin(url, response.headers["location"])
                    )
                    if (
                        __import__("urllib.parse", fromlist=["urlsplit"])
                        .urlsplit(next_url)
                        .netloc
                        != __import__("urllib.parse", fromlist=["urlsplit"])
                        .urlsplit(url)
                        .netloc
                    ):
                        request_headers = {
                            k: v
                            for k, v in request_headers.items()
                            if k.lower() not in {"authorization", "cookie"}
                        }
                    if response.status_code == 303 or (
                        response.status_code in {301, 302} and method == "POST"
                    ):
                        method, body = "GET", ""
                    url = next_url
                    continue
                return {
                    "evidence": evidence["id"],
                    "status": result["status"],
                    "url": url,
                    "body": result["body"][:40000],
                    "truncated": len(result["body"]) > 40000,
                }
        raise ValueError("Redirect limit reached")

    async def bounty_browser(
        self,
        action: str,
        url: str = "",
        actor: str = "anonymous",
        selector: str = "",
        value: str = "",
        secret_env: str = "",
    ) -> dict:
        """Use an isolated actor browser: open, snapshot, click, fill or screenshot. Network routes enforce scope and shared limits."""
        if action not in {"open", "snapshot", "click", "fill", "screenshot"}:
            raise ValueError("Unsupported browser action")
        self.require_running()
        self.store.get("actor", actor)
        if actor == "anonymous" and secret_env:
            raise ValueError("Use a named actor for login credentials")
        if actor not in self.contexts:
            from playwright.async_api import async_playwright

            if self.playwright is None:
                self.playwright = await async_playwright().start()
            root = self.store.root / "browsers"
            root.mkdir(mode=0o700, exist_ok=True)
            if root.is_symlink():
                raise ValueError("Browser root cannot be a symlink")
            profile = (
                root
                / digest(
                    [
                        actor,
                        self.job["child"]
                        if self.job["stage"] == "replay"
                        else "shared",
                    ]
                )[:24]
            )
            context = await self.playwright.chromium.launch_persistent_context(
                str(profile),
                headless=True,
                service_workers="block",
                accept_downloads=False,
                extra_http_headers=self.store.campaign()["config"]["required_headers"],
            )

            existing_cookies = self.load_cookies(actor)
            if existing_cookies:
                await context.add_cookies(existing_cookies)
            browser_executions = {}

            async def completed_response(response):
                execution = browser_executions.get(response.request)
                if execution is None:
                    return
                try:
                    await response.finished()
                    raw = await response.body()
                    if len(raw) > 2_000_000:
                        raise ValueError("Browser response exceeds evidence size limit")
                    proof = self.capture(
                        canonical(
                            {
                                "url": response.url,
                                "status": response.status,
                                "method": response.request.method,
                                "body": raw.decode("utf-8", errors="replace"),
                                "request_body": response.request.post_data,
                            }
                        ),
                        url=response.url,
                        actor=actor,
                        kind="http",
                        execution=execution["id"],
                        method=response.request.method,
                    )
                    self.store.put(
                        "execution",
                        {**execution, "state": "completed", "evidence": proof["id"]},
                        execution["id"],
                    )
                except Exception:
                    self.store.put(
                        "execution",
                        {**execution, "state": "uncertain"},
                        execution["id"],
                    )

            context.on("response", completed_response)

            async def route(request_route):
                try:
                    require_scope(self.plan, request_route.request.url)
                    if (
                        request_route.request.method not in {"GET", "HEAD", "OPTIONS"}
                        and not self.store.campaign()["config"]["allow_mutations"]
                    ):
                        raise ValueError("Mutating browser request is not approved")
                    await self.throttle()
                except (ValueError, RuntimeError):
                    await request_route.abort()
                    return
                execution = self.store.put(
                    "execution",
                    {
                        "state": "uncertain",
                        "url": request_route.request.url,
                        "method": request_route.request.method,
                        "child": self.job["child"],
                        "mutating": request_route.request.method
                        not in {"GET", "HEAD", "OPTIONS"},
                    },
                )
                browser_executions[request_route.request] = execution
                await request_route.continue_(
                    headers={
                        **request_route.request.headers,
                        **self.headers(actor, request_route.request.url),
                        **self.store.campaign()["config"]["required_headers"],
                    }
                )

            await context.route("**/*", route)

            async def block_websocket(websocket):
                await websocket.close()

            await context.route_web_socket("**/*", block_websocket)
            self.contexts[actor] = context
        context = self.contexts[actor]
        page = context.pages[0] if context.pages else await context.new_page()
        if action == "open":
            await page.goto(
                require_scope(self.plan, url),
                wait_until="domcontentloaded",
                timeout=30000,
            )
        elif action == "click":
            await page.locator(selector).click(timeout=15000)
        elif action == "fill":
            await page.locator(selector).fill(
                self.bound_secret(actor, secret_env, page.url) if secret_env else value,
                timeout=15000,
            )
        await page.wait_for_timeout(250)
        current = require_scope(self.plan, page.url)
        cookies = await context.cookies()
        self.save_cookies(actor, cookies)
        if actor in self.clients:
            self.restore_http_cookies(actor, cookies)
        # Chromium's actual viewport can be captured while restricted web fonts
        # are still loading. Playwright's screenshot helper waits on fonts.ready
        # and can otherwise consume an entire stage on an aborted font request.
        session = await context.new_cdp_session(page)
        try:
            async with asyncio.timeout(10):
                capture = await session.send(
                    "Page.captureScreenshot",
                    {
                        "format": "png",
                        "fromSurface": True,
                        "captureBeyondViewport": False,
                    },
                )
            screenshot = base64.b64decode(capture["data"], validate=True)
        finally:
            with contextlib.suppress(Exception):
                await session.detach()
        proof = self.capture(
            screenshot, url=current, actor=actor, kind="browser", suffix=".png"
        )
        return {
            "url": current,
            "evidence": proof["id"],
            "capture": "current Chromium viewport; pending resources may be incomplete",
            "text": (await page.locator("body").inner_text())[:30000],
        }

    async def bounty_passive_recon(self) -> dict:
        """Read certificate-transparency names for the selected domain; only in-scope names enter the asset queue."""

        raw = self.plan["target"]["identifier"]
        host = (
            urlsplit(raw if "://" in raw else "https://" + raw).hostname or ""
        ).removeprefix("*.")
        if not re.fullmatch(r"[a-zA-Z0-9.-]{1,253}", host):
            raise ValueError("Passive recon requires a DNS domain")
        await self.throttle()
        async with httpx.AsyncClient(
            timeout=45, follow_redirects=False, trust_env=False
        ) as client:
            async with client.stream(
                "GET", "https://crt.sh/", params={"q": "%." + host, "output": "json"}
            ) as response:
                response.raise_for_status()
                content = bytearray()
                async for chunk in response.aiter_bytes():
                    content.extend(chunk)
                    if len(content) > 2_000_000:
                        raise ValueError(
                            "Certificate feed is too large; use a narrower selected asset"
                        )
        proof = self.capture(
            bytes(content), kind="passive-intelligence", suffix=".json"
        )
        rows = json.loads(content)
        names = set()
        for row in rows:
            for name in str(row.get("name_value", "")).splitlines():
                if "*" not in name:
                    try:
                        names.add(require_scope(self.plan, "https://" + name))
                    except ValueError:
                        pass
        accepted = []
        for name in sorted(names):
            try:
                accepted.append(
                    record(
                        self.store,
                        self.plan,
                        "asset",
                        {
                            "url": name,
                            "source": "certificate-transparency",
                            "evidence": [proof["id"]],
                        },
                        job=self.job,
                    )
                )
            except ValueError as exc:
                if "limit" in str(exc):
                    break
                raise
        return {
            "evidence": proof["id"],
            "assets": accepted,
            "discovered_count": len(names),
            "queued_count": len(accepted),
            "limited": len(accepted) < len(names),
        }

    async def bounty_state(
        self, kind: str = "all", limit: int = 100, offset: int = 0
    ) -> dict:
        """Read local records in explicit pages; use each kind's total/offset to visit all operations and evidence."""
        if not 1 <= limit <= 200 or offset < 0:
            raise ValueError("Use a limit between 1 and 200 and a nonnegative offset")
        records = self.store.view()["records"]
        if self.job.get("asset"):
            for name in ("operation", "finding", "evidence", "discovery_lead"):
                scoped = []
                for row in records[name]:
                    if not row.get("url"):
                        scoped.append(row)
                        continue
                    try:
                        require_scope(self.plan, row["url"])
                    except ValueError:
                        continue
                    scoped.append(row)
                records[name] = scoped
            if self.job.get("operations"):
                records["operation"] = [
                    r for r in records["operation"] if r["id"] in self.job["operations"]
                ]
            operation_ids = {r["id"] for r in records["operation"]}
            finding_ids = {r["id"] for r in records["finding"]}
            records["coverage"] = [
                r for r in records["coverage"] if r["operation"] in operation_ids
            ]
            records["receipt"] = [
                r for r in records["receipt"] if r["finding"] in finding_ids
            ]
        for operation in records["operation"]:
            operation["matching_execution_evidence_ids"] = {
                actor: [
                    e["id"]
                    for e in records["evidence"]
                    if e.get("url") == operation["url"]
                    and e.get("method") == operation["method"]
                    and e.get("actor") == actor
                ]
                for actor in operation["actors"]
            }
        # Paths and checksums are archival metadata, not callable proof IDs.
        records["evidence"] = [
            {k: v for k, v in row.items() if k not in {"path", "sha256"}}
            for row in records["evidence"]
        ]

        def page(rows):
            return {
                "records": rows[offset : offset + limit],
                "total": len(rows),
                "offset": offset,
                "has_more": offset + limit < len(rows),
            }

        if kind == "all":
            result = {
                "records": {name: page(rows) for name, rows in records.items()},
                "job": self.job,
                "limits": self.store.campaign()["config"],
                "writable_records": sorted(RECORDS.get("specialist" if self.job["stage"].startswith("specialist:") else self.job["stage"], set())),
                "record_help": {
                    "actor": "Update a named actor with id and metadata; omitted origin/credential references are preserved. For lab authentication, record its in-scope origin first, make the login request as that same actor, then bind the returned evidence ID. A new binding for the same actor/header replaces the old one; separate authentication contexts need distinct actor IDs and their own login responses.",
                    "asset": "Use url (a concrete in-scope HTTP(S) URL), not identifier or domain. Keep paths/operations within an already queued asset as operations; do not queue each path as another asset.",
                    "evidence": "Evidence references are IDs from the evidence records created by actual tool executions. Use bounty_read_evidence to inspect saved response bodies without new target traffic. Asset, operation and job IDs or descriptions are not evidence. Metadata-only stage checkpoints may use an empty evidence list.",
                    "coverage": "Use operation/actor/test/status/evidence or reason. Allowed status values: tested, blocked, excluded, not-applicable. Use exact required_tests names. For tested cells include this operation's matching_execution_evidence_ids for the actor, plus the actual variant/control evidence.",
                },
                **(
                    {
                        "access_preparation": {
                            "anonymous_only": self.anonymous_access_only(),
                            "instruction": (
                                "The mapped operations use only the existing anonymous actor and mutations are disabled. No accounts or objects need setup. Finish completed with this limitation; actual authentication and vulnerability checks belong to testing."
                                if self.anonymous_access_only()
                                else "Prepare only declared owned actors/objects. If required access is missing, finish blocked with the exact operator resource needed. Do not conduct vulnerability testing in this preparation stage."
                            ),
                        }
                    }
                    if self.job["stage"] == "access"
                    else {}
                ),
            }
            if self.plan.get("source") == "bbctf":
                from autohunt.app.server.ctf import progress

                result["ctf"] = progress(self.store)
            return result
        if kind not in records:
            raise ValueError("Unknown record type")
        return page(records[kind])

    async def bounty_read_evidence(
        self, evidence: str, offset: int = 0, limit: int = 40000
    ) -> dict:
        """Read hash-verified saved evidence without network requests. Text is explicitly paginated; binary screenshots return metadata for human review, not invented visual analysis. This does not create new verification/replay evidence."""
        self.require_running()
        if offset < 0 or not 1 <= limit <= 80000:
            raise ValueError("Use a nonnegative offset and a limit between 1 and 80000")
        records = self.store.records("evidence")
        exact = next((row for row in records if row["id"] == evidence), None)
        if exact is None:
            matches = [
                row
                for row in records
                if evidence in {row.get("sha256"), row.get("path")}
            ]
            if not matches:
                raise ValueError(
                    "Unknown session-owned evidence. Use an evidence.id from bounty_state; arbitrary file paths are not readable."
                )
            exact = max(matches, key=lambda row: row.get("at", row["updated_at"]))
        proof = self.store.evidence([exact["id"]])[0]
        if proof.get("url"):
            require_scope(self.plan, proof["url"])
        payload = (self.store.root / proof["path"]).read_bytes()
        try:
            text = payload.decode("utf-8")
        except UnicodeDecodeError:
            return {
                "evidence": proof,
                "binary": True,
                "bytes": len(payload),
                "note": "Binary evidence is retained for human review. No visual interpretation was performed by this text reader.",
            }
        return {
            "evidence": proof,
            "text": text[offset : offset + limit],
            "total_characters": len(text),
            "offset": offset,
            "has_more": offset + limit < len(text),
            "next_offset": offset + limit if offset + limit < len(text) else None,
        }

    async def bounty_record(self, kind: str, data: dict[str, Any]) -> dict:
        """Record only a writable_records type from bounty_state. Asset data requires url; operation data requires url/method/description/auth_required/actors. Evidence lists use actual evidence IDs, never resource IDs."""
        self.require_running()
        try:
            return record(self.store, self.plan, kind, data, job=self.job)
        except KeyError as exc:
            raise ValueError(f"Missing required {kind} field: {exc.args[0]}") from None

    async def bounty_finish(
        self,
        status: str,
        summary: str,
        blocker: str = "",
        evidence: list[str] | None = None,
    ) -> dict:
        """Submit this stage's typed result. Partial/blocked results require an explicit concrete blocker; remaining work in later stages is not a blocker for this stage. Evidence must contain actual evidence IDs from bounty_state; an empty list is valid for metadata-only stages. Resource IDs and narrative references are not evidence. Coverage gates still apply."""
        self.require_running()
        result = StageResult(
            status=status, summary=summary, blocker=blocker, evidence=evidence or []
        )
        if self.job["stage"] == "ctf" and result.status == "completed" and len(self.store.records("ctf_flag")) != 4:
            raise ValueError("All four current-run lab flags must verify before completion; continue or checkpoint partial with the remaining-work reason")
        if result.status != "completed" and not result.blocker.strip():
            raise ValueError(
                "A partial/blocked checkpoint requires a concrete blocker in blocker. "
                "If this stage's deliverables are saved, finish completed and hand off "
                "to the next stage; remaining crawling, access preparation or testing "
                "is not a discovery blocker. Otherwise continue this stage or state "
                "the exact missing resource, failed tool or allowance."
            )
        self.store.evidence(result.evidence)
        self.store.set_job(
            self.job["id"], "running", body={"result": result.model_dump()}
        )
        return {
            "recorded": True,
            "instruction": "Return a concise final response now; do not start more work.",
        }

    async def bounty_skill(self, name: str, reference: str = "") -> dict:
        """Read an existing qualified capability skill, including its exact methodology and reference paths."""
        if not self.registry:
            raise ValueError("Capability registry unavailable")
        from autohunt.agents.skills import resolve_skill

        skill = resolve_skill(name, self.registry.all_skills())
        path = skill.path
        if reference:
            path = (skill.directory / reference).resolve()
            if not path.is_relative_to(skill.directory.resolve()):
                raise ValueError("Outside this skill package")
        self.store.put('tool_usage', {'kind':'skill', 'tool':skill.qualified_id, 'reference':reference, 'job':self.job['id'], 'child':self.job['child'], 'status':'read'})
        return {"name": skill.qualified_id, "content": path.read_text()[:120000]}

    async def bounty_knowledge(self, query: str, kind: str = "disclosed") -> dict:
        """Retrieve HuntDeck disclosed references or local research records, retaining their candidate/proposal status."""
        if kind in {"ledger", "wiki", "findings"}:
            return {
                "records": [
                    r
                    for r in self.store.records("finding")
                    + self.store.records("lesson")
                    if query.lower() in json.dumps(r).lower()
                ]
            }
        if kind != "disclosed":
            raise ValueError("Unknown knowledge source")
        from autohunt.app.server.research import huntdeck

        async with huntdeck() as api:
            await api.initialize()
            params = api.parameters("disclosed")
            filters = {
                k: v
                for k, v in {"q": query, "limit": 25, "offset": 0}.items()
                if k in params
            }
            return await api.query("disclosed", filters)

    async def bounty_read_artifact(
        self, artifact: str, relative_path: str = ""
    ) -> dict:
        """Read an operator-authorized artifact/source file; records actual file provenance without shell execution."""
        row = self.store.get("artifact", artifact)
        base = Path(row["path"])
        path = (base / relative_path).resolve() if base.is_dir() else base.resolve()
        if base.is_dir() and not path.is_relative_to(base):
            raise ValueError("Outside authorized artifact root")
        if path.is_dir():
            return {
                "files": [str(p.relative_to(base)) for p in sorted(path.iterdir())][
                    :200
                ]
            }
        data = path.read_bytes()
        if len(data) > 2_000_000:
            raise ValueError("File is too large; authorize a smaller artifact")
        proof = self.capture(data, kind="artifact", suffix=".bin")
        return {
            "evidence": proof["id"],
            "path": str(path),
            "text": data.decode("utf-8", errors="replace")[:60000],
        }

    async def bounty_inspect_artifact(
        self, artifact: str, tool: str, arguments: dict[str, Any] | None = None
    ) -> dict:
        """Run an installed read-only static inspector on an operator-authorized artifact. No downloads or arbitrary commands."""
        allowed = {
            "pe_info",
            "bin_strings",
            "pe_hash",
            "bin_bytes_at",
            "bin_format_info",
            "dotnet_list_namespaces",
            "dotnet_list_types",
            "dotnet_list_methods",
            "dotnet_decompile_module",
            "dotnet_decompile_type",
            "dotnet_decompile_methods",
            "dotnet_search_references",
            "dotnet_search_by_name",
            "dotnet_get_call_flows",
        }
        if tool not in allowed:
            raise ValueError("Inspector is not a managed read-only artifact tool")
        row = self.store.get("artifact", artifact)
        if not self.registry:
            raise ValueError("Capability registry unavailable")
        candidates = []
        for item in self.registry.all_tools():
            candidates.extend(
                item.get_tools() if hasattr(item, "get_tools") else [item]
            )
        chosen = next(
            (
                t
                for t in candidates
                if t.name == tool
                and t.namespace
                and t.namespace[0] in {"binary-analysis", "dotnet-reversing"}
            ),
            None,
        )
        if chosen is None:
            raise ValueError("Inspector is not connected; see Services & MCP")
        args = dict(arguments or {})
        if any(
            k in args
            for k in {"url", "command", "script", "code", "output_path", "output_dir"}
        ):
            raise ValueError("Arbitrary executable arguments are not allowed")
        props = chosen.parameters_schema.get("properties", {})
        field = next(
            (
                k
                for k in ("file_path", "path", "binary_path", "assembly_path", "file")
                if k in props
            ),
            None,
        )
        if field is None:
            raise ValueError("This inspector needs a session-safe artifact adapter")
        args[field] = row["path"]
        result = chosen.fn(**args)
        if inspect.isawaitable(result):
            result = await result
        proof = self.capture(
            canonical(
                {"tool": chosen.wire_name, "artifact": artifact, "result": str(result)}
            ),
            kind="artifact-inspection",
        )
        return {"evidence": proof["id"], "result": str(result)[:50000]}
