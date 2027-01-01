"""Controlled workflow integration: synthetic programs, model turns and HTTP only."""

import asyncio
import contextlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
from uuid import uuid4

import httpx
from autohunt.app.server import research
from autohunt.app.server.bugbounty import engine
from autohunt.app.server.bugbounty.api import router
from autohunt.app.server.bugbounty.store import Start, Store, require_scope
from autohunt.app.server.bugbounty.tools import CampaignTools, record
from autohunt.app.tui.screens.bugbounty import BugBountyScreen
from fastapi import FastAPI
from textual.app import App
from textual.widgets import Checkbox, Tabs


def synthetic(session_id, target="https://app.example.com"):
    snapshot = {
        "platform": "hackerone",
        "handle": "synthetic",
        "name": "Synthetic",
        "state": "open",
        "brief": {"policy": "Only owned accounts and data; no disruption."},
        "testing_rules": {"rate_limit_per_second": 10},
        "scope": [
            {"identifier": "*.example.com", "in_scope": True},
            {"identifier": "excluded.example.com", "in_scope": False},
        ],
        "scope_checked_at": "2027-01-01T00:00:00Z",
    }
    return {
        "version": 1,
        "session_id": session_id,
        "created_at": "2027-01-01T00:00:00Z",
        "program": {
            "platform": "hackerone",
            "handle": "synthetic",
            "source": "huntdeck",
            "origin": "http://huntdeck.test",
        },
        "target": {"identifier": target, "in_scope": True},
        "snapshot": snapshot,
        "snapshot_sha256": research.digest(snapshot),
        "limits": {"max_steps": 60, "turn_timeout_seconds": 60},
    }


class ScopeTests(unittest.TestCase):
    def test_scope_intersection_exclusions_ports_paths_and_redirects(self):
        plan = synthetic(str(uuid4()))
        self.assertEqual(
            require_scope(plan, "https://app.example.com/settings"),
            "https://app.example.com/settings",
        )
        for url in (
            "https://sibling.example.com/",
            "https://app.example.com:8443/",
            "https://app.example.com.evil.test/",
            "http://127.0.0.1/",
            "https://me:password@app.example.com/",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                require_scope(plan, url)
        plan["target"]["identifier"] = "*.example.com"
        with self.assertRaises(ValueError):
            require_scope(plan, "https://excluded.example.com/")
        with self.assertRaises(ValueError):
            require_scope(plan, "https://example.com/")
        ip_plan = synthetic(str(uuid4()), "http://192.0.2.7/")
        ip_plan["snapshot"]["scope"] = [
            {"identifier": "192.0.2.7", "in_scope": True},
            {"identifier": "192.0.2.0/24", "in_scope": False},
        ]
        with self.assertRaises(ValueError):
            require_scope(ip_plan, "http://192.0.2.7/")
        plan["target"]["identifier"] = "https://app.example.com/api"
        for suffix in (
            "/api/../outside",
            "/api/%2e%2e/outside",
            "/api/%252e%252e/outside",
        ):
            with self.assertRaises(ValueError):
                require_scope(plan, "https://app.example.com" + suffix)
        with self.assertRaises(ValueError):
            require_scope(plan, "https://app.example.com/apix")


class WorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.identity = str(uuid4())
        self.plan = synthetic(self.identity)
        self.sessions = {}
        self.registry = SimpleNamespace(
            get=lambda cap: SimpleNamespace(
                agents=[
                    SimpleNamespace(
                        name="web-security", system_prompt="Synthetic specialist"
                    )
                ]
            ),
            all_tools=lambda: [],
            all_skills=lambda: [],
        )
        self.parent = SimpleNamespace(
            session_id=self.identity,
            model="opencode-go/account-2/deepseek-v4.1-flash",
            is_busy=False,
            turn_coordinator=SimpleNamespace(queue_depth=0),
            _generate_params_extra={},
            _ensure_session_dir=lambda: self.root / self.identity,
        )
        (self.root / self.identity).mkdir()
        research.save_plan(self.root / self.identity, self.plan)
        self.sessions[self.identity] = self.parent
        self.runtime = SimpleNamespace(
            get_session=lambda sid: self.sessions.get(sid),
            capability_registry=self.registry,
            create_session=self.create_child,
        )
        self.patchers = [
            patch.object(research, "state", return_value=self.runtime),
            patch.object(engine, "freshness", new=AsyncMock()),
            patch.object(engine, "judge", new=self.judge),
        ]
        for p in self.patchers:
            p.start()
            self.addCleanup(p.stop)
        self.store = Store(self.root / self.identity, self.identity)
        self.children = []
        self.mock_transport = httpx.MockTransport(
            lambda r: httpx.Response(
                200,
                text="control" if "trigger" not in str(r.url) else "synthetic impact",
                request=r,
            )
        )
        self.fail_stage = None
        app = FastAPI()
        app.include_router(router)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://runtime.test"
        )
        self.addAsyncCleanup(self.client.aclose)
        self.addAsyncCleanup(engine.shutdown)

    def create_child(self, session_id, model, **kwargs):
        case = self

        class Child:
            def __init__(self):
                self.session_id = session_id
                self.model = model
                self._generate_params_extra = {}
                self.worker = None
                self._agent = None
                self.title = None

            def _ensure_session_dir(self):
                path = case.root / session_id
                path.mkdir(exist_ok=True)
                return path

            def _persist_state(self, **kwargs):
                pass

            async def cancel(self, **kwargs):
                if self.worker and not self.worker.done():
                    self.worker.cancel()
                    with contextlib.suppress(asyncio.CancelledError):
                        await self.worker

            async def enqueue_chat(self, *args, **kwargs):
                queue = asyncio.Queue()

                async def turn():
                    try:
                        await case.perform_stage(self)
                        await queue.put(
                            {"type": "agentend", "data": {"stop_reason": "finished"}}
                        )
                    except asyncio.CancelledError:
                        raise
                    except Exception as exc:
                        await queue.put(
                            {"type": "generationerror", "data": {"error": str(exc)}}
                        )
                    finally:
                        await queue.put(None)

                self.worker = asyncio.create_task(turn())
                return "turn", queue

        child = Child()
        self.sessions[session_id] = child
        self.children.append((child, kwargs))
        return child

    async def perform_stage(self, child):
        job = next(j for j in self.store.jobs() if j["child"] == child.session_id)
        stage = job["stage"]
        target = job["asset"] or "https://app.example.com/"
        tools = CampaignTools(self.store, self.plan, job, self.registry)
        tools.clients["anonymous"] = httpx.AsyncClient(
            transport=self.mock_transport, follow_redirects=False
        )
        try:
            if stage == self.fail_stage and (
                not getattr(self, "fail_asset", None) or target == self.fail_asset
            ):
                await tools.bounty_finish(
                    "blocked",
                    "Synthetic missing dependency",
                    blocker="Synthetic missing dependency",
                )
                return
            if stage == "mapping":
                await tools.bounty_record(
                    "operation",
                    {
                        "url": target,
                        "method": "GET",
                        "description": "Synthetic operation",
                        "auth_required": False,
                        "actors": ["anonymous"],
                    },
                )
            if stage == "testing":
                proof = await tools.bounty_http(target)
                op = next(
                    op for op in self.store.records("operation") if op["url"] == target
                )
                for test in self.store.campaign()["config"]["required_tests"]:
                    await tools.bounty_record(
                        "coverage",
                        {
                            "operation": op["id"],
                            "actor": "anonymous",
                            "test": test,
                            "status": "tested",
                            "evidence": [proof["evidence"]],
                        },
                    )
                await tools.bounty_record(
                    "finding",
                    {
                        "url": target,
                        "title": "Synthetic candidate",
                        "description": "Synthetic test behavior",
                        "impact": "Synthetic fixture impact only",
                        "prerequisites": "An owned test identity",
                        "reproduction_steps": [
                            "Open the controlled fixture",
                            "Compare control and trigger responses",
                        ],
                        "evidence": [proof["evidence"]],
                    },
                )
            if stage in {"critic", "verification", "replay", "triage"}:
                payload = {"verdict": "pass", "reason": "Synthetic fixture result"}
                if stage == "triage":
                    payload.update(
                        severity="medium",
                        cwe="CWE-79",
                        eligibility="Explicit synthetic fixture policy",
                    )
                if stage in {"verification", "replay"}:
                    a = await tools.bounty_http(target)
                    b = await tools.bounty_http(target + "?trigger=1")
                    payload.update(
                        evidence=[a["evidence"], b["evidence"]],
                        controls="Baseline has no trigger",
                        prerequisites="Owned fixture",
                        impact="Fixture behavior differs",
                    )
                await tools.bounty_record("receipt", payload)
            if stage == "learning":
                await tools.bounty_record(
                    "lesson", {"proposed": True, "lesson": "Synthetic lesson"}
                )
            await tools.bounty_finish("completed", "Synthetic stage complete")
        finally:
            await tools.close()

    async def judge(self, parent, plan, store, finding):
        store.put(
            "receipt",
            {
                "finding": finding["id"],
                "finding_version": finding["version"],
                "stage": "judge",
                "verdict": "pass",
                "reason": "Simulated judge; no external model call",
            },
            research.digest([finding["id"], finding["version"], "judge"])[:24],
        )

    async def begin(self):
        view = engine.start(
            self.identity,
            Start(
                reviewed=True, limits={"requests_per_second": 10, "stage_seconds": 60}
            ),
        )
        await engine.TASKS[self.identity]
        await asyncio.sleep(0)
        return view

    async def test_complete_pipeline_child_inheritance_evidence_review_and_offline_restore(
        self,
    ):
        await self.begin()
        c = self.store.campaign()
        self.assertEqual(c["status"], "review", c.get("reason"))
        stages = [j["stage"] for j in self.store.jobs()]
        for name in (
            "scope",
            "discovery",
            "mapping",
            "access",
            "testing",
            "followup",
            "critic",
            "verification",
            "replay",
            "triage",
            "report",
            "learning",
        ):
            self.assertIn(name, stages)
        self.assertFalse(engine.coverage_gaps(self.store))
        for child, kwargs in self.children:
            saved = research.read_plan(child._ensure_session_dir(), child.session_id)
            self.assertEqual(child.model, self.parent.model)
            self.assertEqual(saved["snapshot"], self.plan["snapshot"])
            self.assertEqual(kwargs["labels"]["bounty_parent"], [self.identity])
        self.assertGreaterEqual(len(self.store.records("evidence")), 5)
        bundle = c["bundle"]
        self.assertEqual(bundle["findings"], 1)
        self.assertEqual(
            engine.approve(self.identity, bundle["digest"], True)["campaign"]["status"],
            "awaiting_submission",
        )
        reopened = Store(self.root / self.identity, self.identity)
        self.assertEqual(reopened.campaign()["approval"]["digest"], bundle["digest"])
        self.assertEqual(reopened.path.stat().st_mode & 0o777, 0o600)
        response = await self.client.get(
            f"/api/bugbounty/sessions/{self.identity}/bundle"
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Nothing has been submitted", response.json()["report_text"])
        child_view = await self.client.get(
            f"/api/bugbounty/sessions/{self.children[0][0].session_id}"
        )
        self.assertEqual(child_view.status_code, 200)
        self.assertEqual(child_view.json()["parent_session_id"], self.identity)

    async def test_blocked_stage_resume_does_not_repeat_completed_stage_sessions(self):
        self.fail_stage = "mapping"
        await self.begin()
        self.assertEqual(self.store.campaign()["status"], "blocked")
        completed = [
            j["child"] for j in self.store.jobs() if j["status"] == "completed"
        ]
        self.fail_stage = None
        await engine.control(self.identity, "resume")
        await engine.TASKS[self.identity]
        self.assertEqual(
            self.store.campaign()["status"], "review", self.store.campaign()["reason"]
        )
        self.assertTrue(
            all(
                any(
                    j["child"] == sid and j["status"] == "completed"
                    for j in self.store.jobs()
                )
                for sid in completed
            )
        )

    async def test_browser_can_only_read_actor_bound_credential_references(self):
        await self.begin()
        job = self.store.job("testing", "https://app.example.com/")
        tools = CampaignTools(self.store, self.plan, job, self.registry)
        self.store.put(
            "actor",
            {
                "role": "user",
                "origin": "https://app.example.com",
                "fields_env": {"password": "TARGET_PASSWORD_A"},
            },
            "owner",
        )
        with patch(
            "autohunt.app.server.bugbounty.tools.env_value",
            return_value="synthetic-password",
        ) as read_secret:
            with self.assertRaises(ValueError):
                tools.bound_secret(
                    "owner", "OPENCODE_GO_API_KEY_1", "https://app.example.com/login"
                )
            with self.assertRaises(ValueError):
                tools.bound_secret(
                    "owner", "TARGET_PASSWORD_A", "https://other.example.com/login"
                )
            self.assertEqual(
                tools.bound_secret(
                    "owner", "TARGET_PASSWORD_A", "https://app.example.com/login"
                ),
                "synthetic-password",
            )
            read_secret.assert_called_once_with("TARGET_PASSWORD_A")

    async def test_live_receipt_rejects_forged_cross_child_or_static_evidence(self):
        await self.begin()
        finding = self.store.records("finding")[0]
        job = self.store.job("verification", finding["url"], finding["id"])
        proofs = [
            p for p in self.store.records("evidence") if p["child"] != job["child"]
        ][:2]
        with self.assertRaises(ValueError):
            record(
                self.store,
                self.plan,
                "receipt",
                {
                    "verdict": "pass",
                    "reason": "Narrative only",
                    "controls": "x",
                    "prerequisites": "x",
                    "impact": "x",
                    "evidence": [p["id"] for p in proofs],
                },
                job=job,
            )
        with self.assertRaises(ValueError):
            record(
                self.store,
                self.plan,
                "coverage",
                {
                    "operation": self.store.records("operation")[0]["id"],
                    "actor": "foreign-session",
                    "test": "authentication",
                    "status": "tested",
                    "evidence": [proofs[0]["id"]],
                },
            )

    async def test_blocked_asset_does_not_prevent_independent_assets_then_human_deferral_resumes(
        self,
    ):
        self.plan["target"]["identifier"] = "*.example.com"
        (self.root / self.identity / "research/plan.json").unlink()
        research.save_plan(self.root / self.identity, self.plan)
        engine.start(
            self.identity, Start(reviewed=True, limits={"requests_per_second": 10})
        )
        bad = "https://app.example.com/"
        good = "https://second.example.com/"
        record(self.store, self.plan, "asset", {"url": bad})
        record(self.store, self.plan, "asset", {"url": good})
        self.fail_stage = "mapping"
        self.fail_asset = bad
        await engine.TASKS[self.identity]
        states = {a["url"]: a["status"] for a in self.store.records("asset")}
        self.assertEqual(states[bad], "blocked")
        self.assertEqual(states[good], "completed")
        record(
            self.store,
            self.plan,
            "operation",
            {
                "url": bad,
                "method": "GET",
                "auth_required": False,
                "description": "Partial inaccessible operation",
                "actors": ["anonymous"],
            },
        )
        good_job = next(
            j
            for j in self.store.jobs()
            if j["stage"] == "mapping" and j["asset"] == good
        )
        scoped = CampaignTools(self.store, self.plan, good_job, self.registry)
        state = await scoped.bounty_state("operation")
        self.assertTrue(all(op["url"] == good for op in state["records"]))
        with self.assertRaises(ValueError):
            require_scope(scoped.plan, bad)
        response = await self.client.post(
            f"/api/bugbounty/sessions/{self.identity}/records",
            json={
                "kind": "asset",
                "data": {
                    "url": bad,
                    "disposition": "excluded",
                    "reason": "Operator deferred this inaccessible fixture",
                },
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        await engine.control(self.identity, "resume")
        await engine.TASKS[self.identity]
        self.assertEqual(
            self.store.campaign()["status"], "review", self.store.campaign()["reason"]
        )

    async def test_mobile_identifiers_are_not_implicitly_scanned_as_domains(self):
        self.plan["target"] = {
            "identifier": "com.example.mobile",
            "asset_type": "google_play_app_id",
            "in_scope": True,
        }
        (self.root / self.identity / "research/plan.json").unlink()
        research.save_plan(self.root / self.identity, self.plan)
        with self.assertRaises(ValueError):
            engine.start(self.identity, Start(reviewed=True))
        self.assertIsNone(self.store.campaign())
        self.assertFalse(self.children)

    async def test_changed_evidence_and_bundle_digest_reject_approval(self):
        await self.begin()
        with self.assertRaises(ValueError):
            engine.approve(self.identity, "0" * 64, True)
        proof = self.store.records("evidence")[0]
        (self.store.root / proof["path"]).write_text("changed")
        with self.assertRaises(ValueError):
            engine.approve(
                self.identity, self.store.campaign()["bundle"]["digest"], True
            )

    async def test_missing_or_blocked_coverage_cannot_complete(self):
        await self.begin()
        cell = self.store.records("coverage")[0]
        record(
            self.store,
            self.plan,
            "coverage",
            {**cell, "status": "blocked", "reason": "No second account"},
        )
        self.assertTrue(engine.coverage_gaps(self.store))

    async def test_required_review_unknown_session_and_mutation_reconciliation(self):
        response = await self.client.post(
            f"/api/bugbounty/sessions/{self.identity}/start", json={"reviewed": False}
        )
        self.assertEqual(response.status_code, 409)
        self.assertIsNone(self.store.campaign())
        await self.begin()
        self.store.update(status="blocked")
        pending = self.store.put("execution", {"state": "uncertain", "mutating": True})
        with self.assertRaises(ValueError):
            await engine.control(self.identity, "resume")
        proof_path = self.root / "operator-response.txt"
        proof_path.write_text("Synthetic operator-observed response")
        imported = await self.client.post(
            f"/api/bugbounty/sessions/{self.identity}/records",
            json={"kind": "artifact", "data": {"path": str(proof_path)}},
        )
        self.assertEqual(imported.status_code, 200, imported.text)
        reconciled = await self.client.post(
            f"/api/bugbounty/sessions/{self.identity}/reconcile",
            json={
                "execution": pending["id"],
                "outcome": "completed",
                "reason": "Operator checked the synthetic result",
                "evidence": imported.json()["record"]["evidence"],
            },
        )
        self.assertEqual(reconciled.status_code, 200, reconciled.text)
        self.assertEqual(
            self.store.get("execution", pending["id"])["state"], "reconciled"
        )
        response = await self.client.get("/api/bugbounty/sessions/" + str(uuid4()))
        self.assertEqual(response.status_code, 409)

    async def test_http_redirect_cannot_escape_scope_and_post_requires_authorization(
        self,
    ):
        await self.begin()
        self.store.update(status="running")
        job = self.store.job("testing", "https://app.example.com/")
        tools = CampaignTools(self.store, self.plan, job, self.registry)
        self.store.put(
            "actor",
            {
                "role": "user",
                "origin": "https://app.example.com",
                "headers_env": {"Authorization": "SYNTHETIC_TOKEN"},
            },
            "secure-actor",
        )
        with patch(
            "autohunt.app.server.bugbounty.tools.env_value",
            return_value="Bearer fixture-auth",
        ):
            self.assertEqual(
                tools.headers("secure-actor", "http://app.example.com/"), {}
            )
            self.assertEqual(
                tools.headers("secure-actor", "https://app.example.com/")[
                    "Authorization"
                ],
                "Bearer fixture-auth",
            )
        calls = []

        def response(request):
            calls.append(request)
            return httpx.Response(302, headers={"location": "https://outside.test/"})

        tools.clients["anonymous"] = httpx.AsyncClient(
            transport=httpx.MockTransport(response)
        )
        try:
            with self.assertRaises(ValueError):
                await tools.bounty_http("https://app.example.com/")
            self.assertEqual(len(calls), 1)
            with self.assertRaises(ValueError):
                await tools.bounty_http("https://app.example.com/", "POST", body="test")
            self.assertEqual(len(calls), 1)
        finally:
            await tools.close()

    async def test_waiting_for_quota_or_credentials_does_not_spend_execution_time(self):
        await self.begin()
        self.store.update(status="paused", started_at="2000-01-01T00:00:00+00:00")
        previous = self.store.campaign()["active_seconds"]
        self.store.update(status="running")
        self.store.charge("steps", 0)
        from autohunt.app.server.bugbounty.store import active_seconds

        self.assertLess(active_seconds(self.store.campaign()) - previous, 5)

    async def test_step_and_request_budgets_persist_and_stop_work(self):
        await self.begin()
        c = self.store.campaign()
        self.store.update(
            status="running", requests=c["config"]["limits"]["max_requests"]
        )
        with self.assertRaises(ValueError):
            self.store.charge("requests")
        self.assertEqual(
            Store(self.root / self.identity, self.identity).campaign()["requests"],
            c["config"]["limits"]["max_requests"],
        )

    async def test_resource_change_invalidates_review_and_expands_required_actor_coverage(
        self,
    ):
        await self.begin()
        digest = self.store.campaign()["bundle"]["digest"]
        engine.approve(self.identity, digest, True)
        response = await self.client.post(
            f"/api/bugbounty/sessions/{self.identity}/records",
            json={"kind": "actor", "data": {"id": "new-account", "role": "user"}},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.store.campaign()["status"], "paused")
        self.assertIsNone(self.store.campaign()["approval"])
        self.assertIn("new-account", self.store.records("operation")[0]["actors"])
        self.assertTrue(engine.coverage_gaps(self.store))
        with self.assertRaises(ValueError):
            engine.approve(self.identity, digest, True)

    async def test_runtime_restart_detects_released_lease_and_keeps_checkpoints(self):
        await self.begin()
        completed = [j["id"] for j in self.store.jobs() if j["status"] == "completed"]
        self.store.update(status="running")
        response = await self.client.get(f"/api/bugbounty/sessions/{self.identity}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["campaign"]["status"], "paused")
        self.assertTrue(
            all(
                any(
                    j["id"] == identity and j["status"] == "completed"
                    for j in self.store.jobs()
                )
                for identity in completed
            )
        )

    async def test_huntdeck_report_keys_pagination_stale_drafts_and_deduplication(self):
        await self.begin()
        engine.approve(self.identity, self.store.campaign()["bundle"]["digest"], True)
        self.store.put(
            "report_link",
            {"platform": "hackerone", "report_id": "H1-123"},
            "linked-report",
        )
        calls = []

        class HuntDeck:
            async def initialize(self):
                pass

            def parameters(self, endpoint):
                return dict.fromkeys(["platform", "q", "limit", "offset"])

            async def query(self, endpoint, filters):
                calls.append(filters)
                if filters["offset"] == 0:
                    return {
                        "data": {
                            "reports": [
                                {"id": i, "key": str(i), "platform": "hackerone"}
                                for i in range(100)
                            ]
                        }
                    }
                return {
                    "data": {
                        "reports": [
                            {
                                "id": 900,
                                "key": "H1-123",
                                "platform": "hackerone",
                                "program": {"handle": "synthetic"},
                                "last_activity_at": "2020-01-01T00:00:00Z",
                                "needs_you": False,
                                "severity": "medium",
                                "earned": None,
                            }
                        ]
                    }
                }

        @contextlib.asynccontextmanager
        async def service():
            yield HuntDeck()

        with patch.object(research, "huntdeck", service):
            await engine.sync_reports(self.identity)
            await engine.sync_reports(self.identity)
        self.assertEqual(calls[1]["offset"], 100)
        self.assertEqual(
            self.store.records("report_link")[0]["metadata"]["key"], "H1-123"
        )
        followups = self.store.records("followup")
        self.assertEqual(len(followups), 1)
        self.assertEqual(followups[0]["action"], "stale-retest")
        self.assertIsNone(followups[0]["source"]["earned"])
        self.assertTrue(followups[0]["requires_human_review"])

    async def test_native_session_agent_creation_runs_managed_tool_and_budget_hook(
        self,
    ):
        from autohunt.agents.tools import ToolCall
        from autohunt.app.server.app import SessionRuntime
        from autohunt.generators.generator import (
            GeneratedMessage,
            GenerateParams,
            Generator,
            Usage,
        )
        from autohunt.generators.message import Message

        class Scripted(Generator):
            calls: int = 0

            async def supports_function_calling(self):
                return True

            async def generate_messages(self, messages, params):
                self.calls += 1
                usage = Usage(
                    input_tokens=1, output_tokens=1, total_tokens=2, cost_usd=0.0001
                )
                if self.calls == 1:
                    call = ToolCall(
                        id=str(uuid4()),
                        function={
                            "name": "bounty_finish",
                            "arguments": '{"status":"completed","summary":"Native fixture checkpoint"}',
                        },
                    )
                    return [
                        GeneratedMessage(
                            message=Message(
                                role="assistant", content="", tool_calls=[call]
                            ),
                            usage=usage,
                            stop_reason="tool_use",
                        )
                    ]
                return [
                    GeneratedMessage(
                        message=Message(role="assistant", content="Fixture complete"),
                        usage=usage,
                        stop_reason="end_turn",
                    )
                ]

        await self.begin()
        job = next(j for j in self.store.jobs() if j["stage"] == "testing")
        self.store.update(status="running")
        self.store.set_job(job["id"], "running", child=job["child"])
        native = SessionRuntime(
            job["child"], model=self.parent.model, enable_project_memory_preload=False
        )
        native._session_dir = self.root / job["child"]
        self.sessions[job["child"]] = native
        self.runtime.ensure_working_directory = Mock()
        scripted = Scripted(model="synthetic", params=GenerateParams())
        with (
            patch("autohunt.app.server.app.get_state", return_value=self.runtime),
            patch(
                "autohunt.app.server.model_resolution.build_turn_generator",
                return_value=scripted,
            ),
        ):
            agent = native._create_agent(model=self.parent.model)
            trajectory = await agent.run("Execute the synthetic checkpoint")
        saved = next(j for j in self.store.jobs() if j["id"] == job["id"])
        self.assertEqual(
            saved["body"]["result"]["summary"], "Native fixture checkpoint"
        )
        self.assertGreaterEqual(self.store.campaign()["steps"], 2)
        self.assertEqual(scripted.calls, 2)
        self.assertTrue(trajectory.messages)
        await engine.OWNED_TOOLS.pop(native.session_id).close()

    async def test_full_namespace_local_tools_and_generator_use_parent_selection(self):
        await self.begin()
        job = next(j for j in self.store.jobs() if j["stage"] == "testing")
        self.store.update(status="running")
        self.store.set_job(job["id"], "running", child=job["child"])
        child = self.sessions[job["child"]]
        self.registry.get = lambda cap: SimpleNamespace(
            agents=[
                SimpleNamespace(
                    name="web-security", system_prompt="Synthetic specialist"
                )
            ]
        )
        with patch(
            "autohunt.app.server.model_resolution.build_turn_generator",
            return_value="openai/synthetic",
        ) as generator:
            agent = engine.make_agent(
                child, self.plan, {"parent": self.identity, "job": job["id"]}
            )
        names = {t.name for t in agent.tools}
        self.assertIn("bounty_http", names)
        self.assertNotIn("bash", names)
        self.assertNotIn("hackerone_submit_report", names)
        self.assertEqual(generator.call_args.args[0].canonical_model, self.parent.model)
        await engine.OWNED_TOOLS.pop(child.session_id).close()


class WorkflowUiTests(unittest.IsolatedAsyncioTestCase):
    async def test_dashboard_controls_and_report_approval_are_inside_bugbounty(self):
        identity = str(uuid4())
        view = {
            "campaign": {
                "status": "paused",
                "reason": "Test blocker",
                "steps": 1,
                "requests": 1,
            },
            "jobs": [],
            "records": {},
            "events": [],
        }
        client = Mock(
            research_request=AsyncMock(
                return_value={"data": {"programs": [], "total": 0}}
            ),
            bugbounty_request=AsyncMock(return_value=view),
        )
        app = App()
        async with app.run_test(size=(120, 45)) as pilot:
            screen = BugBountyScreen(
                client,
                current_session_id=identity,
                model="openai/test",
                agent=None,
                show_workflow=True,
            )
            await app.push_screen(screen)
            await pilot.pause()
            await screen.workers.wait_for_complete()
            self.assertTrue(screen.query_one("#bounty-workflow").display)
            self.assertFalse(screen.query_one("#programs-list").display)
            self.assertFalse(screen.query_one("#bounty-resume").disabled)
            await pilot.click("#bounty-resume")
            await pilot.pause()
            self.assertTrue(
                any(
                    call.args[1] == "control/resume"
                    for call in client.bugbounty_request.call_args_list
                    if len(call.args) > 1
                )
            )
            screen.query_one("#programs-tabs", Tabs).active = "bounty-report-tab"
            await pilot.pause()
            self.assertTrue(screen.query_one("#bounty-report").display)
            self.assertFalse(
                screen.query_one("#bounty-report-reviewed", Checkbox).value
            )


@unittest.skipUnless(
    __import__("os").environ.get("AUTOHUNT_BROWSER_SMOKE") == "1",
    "Run explicitly with local Chromium and loopback sockets",
)
class BrowserSmokeTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_browser_isolation_http_cookie_handoff_replay_and_blocked_egress(
        self,
    ):
        from aiohttp import web

        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        forbidden = []

        async def prohibited(request):
            forbidden.append(request.path)
            return web.Response(text="must never be requested")

        outside = web.Application()
        outside.router.add_get("/{path:.*}", prohibited)
        outside_runner = web.AppRunner(outside)
        await outside_runner.setup()
        outside_site = web.TCPSite(outside_runner, "127.0.0.1", 0)
        await outside_site.start()
        forbidden_port = outside_site._server.sockets[0].getsockname()[1]

        async def handler(request):
            response = web.Response(
                text=f'<html><body>Cookie: {request.cookies.get("identity", "missing")}<input id="secret" type="password"><img src="http://127.0.0.1:{forbidden_port}/blocked"></body></html>',
                content_type="text/html",
            )
            response.set_cookie("identity", "owned-test-cookie", httponly=True)
            return response

        app = web.Application()
        app.router.add_get("/{path:.*}", handler)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        target = f"http://127.0.0.1:{port}/"
        identity = str(uuid4())
        directory = Path(root.name) / identity
        directory.mkdir()
        plan = synthetic(identity, target)
        plan["snapshot"]["scope"] = [{"identifier": target, "in_scope": True}]
        store = Store(directory, identity)
        store.update(
            status="running",
            config=Start(
                reviewed=True, limits={"requests_per_second": 10}
            ).model_dump(),
            started_at=engine.now(),
            policy_checked_at=__import__("time").time(),
            steps=0,
            requests=0,
        )
        for actor in ("anonymous", "actor-a", "actor-b"):
            store.put("actor", {"role": "user"}, actor)
        record(store, plan, "asset", {"url": target, "source": "controlled fixture"})
        job = store.job("testing", target)
        job["child"] = str(uuid4())
        tools = CampaignTools(store, plan, job)
        replay = None
        try:
            first = await tools.bounty_browser("open", target, actor="actor-a")
            self.assertIn("Cookie: missing", first["text"])
            store.put(
                "actor",
                {
                    "role": "user",
                    "origin": target,
                    "fields_env": {"password": "SYNTHETIC_PASSWORD"},
                },
                "actor-a",
            )
            with patch(
                "autohunt.app.server.bugbounty.tools.env_value",
                return_value="fixture-password",
            ):
                await tools.bounty_browser(
                    "fill",
                    actor="actor-a",
                    selector="#secret",
                    secret_env="SYNTHETIC_PASSWORD",
                )
                self.assertEqual(
                    await tools.contexts["actor-a"]
                    .pages[0]
                    .locator("#secret")
                    .input_value(),
                    "fixture-password",
                )
                with self.assertRaises(ValueError):
                    await tools.bounty_browser(
                        "fill",
                        actor="actor-a",
                        selector="#secret",
                        secret_env="OPENCODE_GO_API_KEY_1",
                    )
            http = await tools.bounty_http(target, actor="actor-a")
            self.assertIn("Cookie: owned-test-cookie", http["body"])
            other = await tools.bounty_browser("open", target, actor="actor-b")
            self.assertIn("Cookie: missing", other["text"])
            self.assertTrue(store.evidence([first["evidence"]]))
            await tools.close()
            replay_job = {**job, "stage": "replay", "child": str(uuid4())}
            replay = CampaignTools(store, plan, replay_job)
            clean = await replay.bounty_browser("open", target, actor="actor-a")
            self.assertIn("Cookie: missing", clean["text"])
            self.assertEqual(forbidden, [])
        finally:
            if replay:
                await replay.close()
            else:
                await tools.close()
            await runner.cleanup()
            await outside_runner.cleanup()
