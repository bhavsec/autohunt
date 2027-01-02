"""Controlled workflow integration: synthetic programs, model turns and HTTP only."""

import asyncio
import contextlib
import json
import sqlite3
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
from autohunt.app.server.bugbounty.store import Limits, Start, Store, require_scope
from autohunt.app.server.bugbounty.tools import CampaignTools, record
from autohunt.app.tui.screens.bugbounty import BugBountyScreen
from fastapi import FastAPI
from textual.app import App
from textual.widgets import Checkbox, Input, Tabs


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
    def test_retired_scope_history_does_not_override_current_authorization(self):
        plan = synthetic(str(uuid4()), "https://app.example.com/")
        plan["snapshot"]["scope"] = [
            {"identifier": "https://app.example.com/", "in_scope": True},
            {
                "identifier": "*.example.com",
                "in_scope": True,
                "removed_at": "2026-12-01T00:00:00Z",
            },
            {
                "identifier": "https://app.example.com/",
                "in_scope": False,
                "removed_at": "2026-12-01T00:00:00Z",
            },
        ]
        self.assertEqual(
            require_scope(plan, "https://app.example.com/"),
            "https://app.example.com/",
        )
        # Retired permissions cannot authorize siblings, even with a broad selection.
        plan["target"]["identifier"] = "*.example.com"
        with self.assertRaisesRegex(ValueError, "No active in-scope"):
            require_scope(plan, "https://sibling.example.com/")
        plan["snapshot"]["scope"].append(
            {"identifier": "app.example.com", "in_scope": False}
        )
        with self.assertRaisesRegex(ValueError, "Excluded"):
            require_scope(plan, "https://app.example.com/")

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
                        stage = next(
                            j["stage"]
                            for j in case.store.jobs()
                            if j["child"] == session_id
                        )
                        await queue.put(
                            {
                                "type": "agentend",
                                "data": {
                                    "stop_reason": "max_steps_reached"
                                    if stage == getattr(case, "stop_stage", None)
                                    else "finished"
                                },
                            }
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
            if stage == getattr(self, "timeout_stage", None):
                await asyncio.Future()
            if stage == "testing" and getattr(self, "fail_operation", None) in job.get(
                "operations", []
            ):
                await tools.bounty_finish(
                    "blocked",
                    "One controlled operation is blocked",
                    blocker="One controlled operation is blocked",
                )
                return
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
                operations = [
                    op
                    for op in self.store.records("operation")
                    if op["id"] in job.get("operations", [])
                ]
                for op in operations:
                    proof = await tools.bounty_http(op["url"])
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
                            "url": op["url"],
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

    async def test_catalog_specialist_id_creates_a_bounded_normal_child(self):
        await self.begin()
        self.store.update(status='running')
        self.registry.capabilities={'web-security':self.registry.get('web-security')}
        result=await engine.specialist(SimpleNamespace(registry=self.registry,job={'id':'controlled-caller','stage':'testing','asset':'https://app.example.com/'},plan=self.plan), 'web-security:agent:web-security', 'Review the controlled fixture evidence')
        self.assertEqual(result['status'],'completed')
        child=self.sessions[result['child']]
        self.assertEqual(child.model,self.store.campaign()['model'])
        plan=research.read_plan(child._ensure_session_dir(),child.session_id)
        self.assertEqual(plan['scope_mode'],'asset')
        self.assertTrue(any(event['kind']=='stage.started' and (event['data'].get('assignment') or {}).get('goal')=='Review the controlled fixture evidence' for event in self.store.events()))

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

    async def test_testing_batches_keep_legacy_evidence_and_enforce_each_assignment(
        self,
    ):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        for path in ("a", "b", "c"):
            record(
                self.store,
                self.plan,
                "operation",
                {
                    "url": f"https://app.example.com/{path}",
                    "method": "GET",
                    "description": "Fixture operation",
                    "auth_required": False,
                    "actors": ["anonymous"],
                },
            )
        legacy = self.store.job("testing", "https://app.example.com/")
        self.store.set_job(
            legacy["id"],
            "partial",
            child=str(uuid4()),
            body={"reason": "Prior stage limit"},
        )
        self.store.put(
            "lesson", {"proposed": True, "text": "Retain prior records"}, "prior-record"
        )
        engine.launch(self.identity)
        await engine.TASKS[self.identity]
        self.assertEqual(
            self.store.campaign()["status"], "review", self.store.campaign()["reason"]
        )
        jobs = [j for j in self.store.jobs() if j["stage"] == "testing"]
        self.assertEqual(
            next(j for j in jobs if j["id"] == legacy["id"])["status"], "superseded"
        )
        batches = [j for j in jobs if j["operations"]]
        self.assertEqual(sorted(len(j["operations"]) for j in batches), [1, 3])
        all_ids = {op["id"] for op in self.store.records("operation")}
        self.assertEqual(set().union(*(set(j["operations"]) for j in batches)), all_ids)
        self.assertFalse(engine.coverage_gaps(self.store))
        self.assertEqual(
            self.store.get("lesson", "prior-record")["text"], "Retain prior records"
        )
        tools = CampaignTools(self.store, self.plan, batches[0])
        state = await tools.bounty_state()
        self.assertEqual(
            {op["id"] for op in state["records"]["operation"]["records"]},
            set(batches[0]["operations"]),
        )
        outside = next(
            identity for identity in all_ids if identity not in batches[0]["operations"]
        )
        with self.assertRaisesRegex(ValueError, "another operation batch"):
            record(
                self.store,
                self.plan,
                "coverage",
                {
                    "operation": outside,
                    "actor": "anonymous",
                    "test": "authentication",
                    "status": "not-applicable",
                    "reason": "Fixture",
                },
                job=batches[0],
            )

    async def test_blocked_testing_batch_does_not_stop_independent_batches(self):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        for path in ("", "a", "b", "c"):
            record(
                self.store,
                self.plan,
                "operation",
                {
                    "url": f"https://app.example.com/{path}",
                    "method": "GET",
                    "description": "Fixture operation",
                    "auth_required": False,
                    "actors": ["anonymous"],
                },
            )
        batches = engine.testing_batches(self.store, "https://app.example.com/")
        self.fail_operation = batches[0]["operations"][0]
        engine.launch(self.identity)
        await engine.TASKS[self.identity]
        self.assertEqual(self.store.campaign()["status"], "blocked")
        independent = next(j for j in self.store.jobs() if j["id"] == batches[1]["id"])
        self.assertEqual(independent["status"], "completed")
        previous_child = independent["child"]
        self.assertTrue(engine.coverage_gaps(self.store))
        self.fail_operation = None
        await engine.control(self.identity, "resume")
        await engine.TASKS[self.identity]
        self.assertEqual(
            self.store.campaign()["status"], "review", self.store.campaign()["reason"]
        )
        self.assertEqual(
            next(j for j in self.store.jobs() if j["id"] == independent["id"])["child"],
            previous_child,
        )
        self.assertFalse(engine.coverage_gaps(self.store))

    async def test_existing_job_schema_migrates_without_losing_checkpoints(self):
        identity = str(uuid4())
        directory = self.root / identity
        folder = directory / "research"
        folder.mkdir(parents=True)
        db = sqlite3.connect(folder / "bugbounty.sqlite3")
        try:
            db.execute(
                "CREATE TABLE jobs(id TEXT PRIMARY KEY,stage TEXT,asset TEXT,finding TEXT,status TEXT,child TEXT,attempt INTEGER,body TEXT)"
            )
            db.execute(
                "INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?)",
                (
                    "legacy",
                    "testing",
                    "https://app.example.com/",
                    "",
                    "partial",
                    "prior-child",
                    0,
                    '{"reason":"saved checkpoint"}',
                ),
            )
            db.commit()
        finally:
            db.close()
        migrated = Store(directory, identity)
        row = migrated.jobs()[0]
        self.assertEqual(
            (row["id"], row["child"], row["body"]),
            ("legacy", "prior-child", {"reason": "saved checkpoint"}),
        )
        self.assertEqual(row["operations"], [])
        created = migrated.job(
            "testing", "https://app.example.com/", operations=["op-b", "op-a"]
        )
        self.assertEqual(
            Store(directory, identity).jobs()[-1]["operations"], ["op-a", "op-b"]
        )
        self.assertNotEqual(created["id"], row["id"])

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

    async def test_discovery_handoff_requires_a_concrete_blocker_for_partial_work(self):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        job = self.store.job("discovery")
        tools = CampaignTools(self.store, self.plan, job)
        for status in ("partial", "blocked"):
            with self.assertRaisesRegex(ValueError, "concrete blocker"):
                await tools.bounty_finish(
                    status, "Discovery saved; mapping and testing remain", blocker=" "
                )
        saved = next(j for j in self.store.jobs() if j["id"] == job["id"])
        self.assertNotIn("result", saved["body"])
        await tools.bounty_finish("completed", "Approved queue saved for mapping")
        saved = next(j for j in self.store.jobs() if j["id"] == job["id"])
        self.assertEqual(saved["body"]["result"]["status"], "completed")

    async def test_actual_discovery_blocker_is_preserved_and_stops_mapping(self):
        self.fail_stage = "discovery"
        await self.begin()
        self.assertEqual(self.store.campaign()["status"], "blocked")
        job = next(j for j in self.store.jobs() if j["stage"] == "discovery")
        self.assertEqual(job["status"], "partial")
        self.assertEqual(job["body"]["result"]["status"], "blocked")
        self.assertEqual(
            job["body"]["result"]["blocker"], "Synthetic missing dependency"
        )
        self.assertFalse(any(j["stage"] == "mapping" for j in self.store.jobs()))
        self.fail_stage = None
        await engine.control(self.identity, "resume")
        await engine.TASKS[self.identity]
        self.assertEqual(self.store.campaign()["status"], "review")

    async def test_step_limited_stage_preserves_records_for_resume(
        self,
    ):
        self.stop_stage = "mapping"
        await self.begin()
        mapping = next(j for j in self.store.jobs() if j["stage"] == "mapping")
        self.assertEqual(mapping["status"], "partial")
        self.assertIn("max_steps_reached", mapping["body"]["reason"])
        previous_child = mapping["child"]
        operations = self.store.records("operation")
        self.assertTrue(operations)
        self.stop_stage = None
        await engine.control(self.identity, "resume")
        await engine.TASKS[self.identity]
        self.assertEqual(self.store.campaign()["status"], "review")
        mapping = next(j for j in self.store.jobs() if j["stage"] == "mapping")
        self.assertNotEqual(mapping["child"], previous_child)
        self.assertEqual(
            {r["id"] for r in self.store.records("operation")},
            {r["id"] for r in operations},
        )

    async def test_lab_attempts_continue_the_same_conversation_and_keep_shared_usage(self):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        self.plan["source"] = "bbctf"

        async def attempt(child):
            child.saved_messages = getattr(child, "saved_messages", []) + ["fixture turn"]
            self.store.charge("steps")
            job = next(j for j in self.store.jobs() if j["child"] == child.session_id)
            tools = CampaignTools(self.store, self.plan, job, self.registry)
            if len(child.saved_messages) == 1:
                await tools.bounty_finish("partial", "Fixture checkpoint", blocker="Remaining fixture work")
            else:
                for slot in range(1, 5):
                    self.store.put("ctf_flag", {"slot": slot, "fixture": True}, str(slot))
                await tools.bounty_finish("completed", "Controlled fixture completed")

        self.perform_stage = attempt
        with self.assertRaisesRegex(ValueError, "Remaining fixture"):
            await engine.execute(self.parent, self.plan, self.store, "ctf")
        before = self.store.job("ctf")
        self.assertEqual(before["attempt"], 1)
        child = self.sessions[before["child"]]
        await engine.execute(self.parent, self.plan, self.store, "ctf")
        after = self.store.job("ctf")
        self.assertEqual(after["child"], before["child"])
        self.assertEqual(len(self.children), 1)
        self.assertEqual(len(child.saved_messages), 2)
        self.assertEqual(self.store.campaign()["steps"], 2)
        self.assertEqual(after["status"], "completed")
        self.assertEqual(after["attempt"], 2)
        starts = [e["data"] for e in self.store.events() if e["kind"] == "stage.started"]
        self.assertEqual([e["attempt"] for e in starts], [1, 2])
        self.assertEqual({e["job"] for e in starts}, {after["id"]})

    async def test_legacy_attempts_restore_from_matching_starts_without_changing_checkpoints(self):
        first = self.store.job("testing", "https://app.example.com/", operations=["one"])
        second = self.store.job("testing", "https://app.example.com/", operations=["two"])
        untouched = self.store.job("mapping", "https://app.example.com/")
        checkpoint = {"result": {"status": "partial", "summary": "Saved fixture"}}
        self.store.set_job(first["id"], "partial", child="original-child", body=checkpoint)
        for job in (first, first, second):
            self.store.event("stage.started", {
                "stage": job["stage"], "asset": job["asset"],
                "finding": job["finding"], "operations": job["operations"],
            })
        self.store.event("stage.completed", {"stage": "testing"})
        restored = Store(self.root / self.identity, self.identity)
        jobs = {j["id"]: j for j in restored.jobs()}
        self.assertEqual(jobs[first["id"]]["attempt"], 2)
        self.assertEqual(jobs[second["id"]]["attempt"], 1)
        self.assertEqual(jobs[untouched["id"]]["attempt"], 0)
        self.assertEqual(jobs[first["id"]]["body"], checkpoint)
        self.assertEqual(jobs[first["id"]]["child"], "original-child")
        reopened = Store(self.root / self.identity, self.identity)
        self.assertEqual(reopened.start_job(first["id"], child="continued-child"), 3)
        reopened.set_job(first["id"], "partial", body=checkpoint)
        reopened.set_job(first["id"], "completed", body=checkpoint)
        self.assertEqual(reopened.job("testing", first["asset"], operations=["one"])["attempt"], 3)
        with self.assertRaisesRegex(ValueError, "Unknown session-owned job"):
            reopened.start_job("missing", child="fixture")

    async def test_attempt_starts_increment_atomically(self):
        job = self.store.job("mapping", "https://app.example.com/")
        attempts = await asyncio.gather(*(
            asyncio.to_thread(self.store.start_job, job["id"], child=f"fixture-{n}")
            for n in range(8)
        ))
        self.assertEqual(sorted(attempts), list(range(1, 9)))
        self.assertEqual(self.store.jobs()[0]["attempt"], 8)

    async def test_checkpoint_rejects_resource_ids_and_recovers_using_exact_evidence_id(self):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        job = self.store.job("discovery")
        self.store.start_job(job["id"], child="fixture-child")
        tools = CampaignTools(self.store, self.plan, {**job, "child": "fixture-child"})
        proof = tools.capture(b"fixture response", kind="http", url=self.plan["target"]["identifier"])
        resource = self.store.records("asset")[0]
        before = self.store.jobs()
        for invalid in (resource["id"], proof["sha256"], proof["path"]):
            with self.subTest(reference=invalid):
                with self.assertRaisesRegex(ValueError, "bounty_state\\(kind='evidence'\\)"):
                    await tools.bounty_finish("completed", "Fixture checkpoint", evidence=[invalid])
                self.assertEqual(self.store.jobs(), before)
        self.assertEqual(self.store.records("evidence")[0]["id"], proof["id"])
        await tools.bounty_finish("completed", "Fixture checkpoint", evidence=[proof["id"]])
        saved = self.store.job("discovery")
        self.assertEqual(saved["body"]["result"]["evidence"], [proof["id"]])
        self.assertEqual(saved["attempt"], 1)

    async def test_stage_timeout_is_reported_as_a_limit_not_operator_pause(self):
        self.timeout_stage = "mapping"
        with patch.object(engine, "remaining_seconds", return_value=0.1):
            await self.begin()
        mapping = next(j for j in self.store.jobs() if j["stage"] == "mapping")
        self.assertEqual(mapping["status"], "partial")
        self.assertIn("time allowance exhausted", mapping["body"]["reason"])
        self.assertNotIn("operator", mapping["body"]["reason"])

    async def test_agent_record_contract_recovers_invalid_inputs_without_evidence_fabrication(
        self,
    ):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        job = self.store.job("discovery")
        tools = CampaignTools(self.store, self.plan, job)
        state = await tools.bounty_state()
        self.assertEqual(state["writable_records"], ["asset"])
        self.assertIn("actual tool executions", state["record_help"]["evidence"])
        with self.assertRaisesRegex(ValueError, "nonempty url"):
            await tools.bounty_record("asset", {"identifier": "app.example.com"})
        with self.assertRaisesRegex(ValueError, "writable types: asset"):
            await tools.bounty_record("operation", {"url": "https://app.example.com/"})
        resource = self.store.records("asset")[0]
        with self.assertRaisesRegex(ValueError, "Unknown session-owned evidence"):
            await tools.bounty_finish(
                "completed", "Metadata review", evidence=[resource["id"]]
            )
        await tools.bounty_finish("completed", "Metadata review", evidence=[])
        self.assertEqual(self.store.records("evidence"), [])
        mapping = CampaignTools(self.store, self.plan, {**job, "stage": "mapping"})
        with self.assertRaisesRegex(
            ValueError, "Missing required operation field: url"
        ):
            await mapping.bounty_record("operation", {"method": "GET"})

    async def test_anonymous_access_setup_finishes_without_exposing_testing_tools(self):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        data = {
            "url": "https://app.example.com/",
            "method": "GET",
            "description": "Public page",
            "auth_required": False,
            "actors": ["anonymous"],
        }
        record(self.store, self.plan, "operation", data)
        job = self.store.job("access", data["url"])
        tools = CampaignTools(self.store, self.plan, job)
        self.assertTrue(
            (await tools.bounty_state())["access_preparation"]["anonymous_only"]
        )
        self.assertNotIn("bounty_http", {t.name for t in tools.tools()})
        self.assertNotIn("bounty_browser", {t.name for t in tools.tools()})
        await tools.bounty_finish(
            "completed", "Only anonymous access is prepared; testing still required."
        )
        self.assertEqual(self.store.campaign()["requests"], 0)
        config = self.store.campaign()["config"]
        self.store.update(config={**config, "allow_mutations": True})
        self.assertIn("bounty_http", {t.name for t in tools.tools()})
        self.store.update(config=config)
        record(
            self.store,
            self.plan,
            "actor",
            {
                "id": "owned",
                "origin": data["url"],
                "headers_env": {"Authorization": "SYNTHETIC_TOKEN"},
            },
        )
        record(
            self.store,
            self.plan,
            "operation",
            {**data, "auth_required": True, "actors": ["owned"]},
        )
        self.assertFalse(
            (await tools.bounty_state())["access_preparation"]["anonymous_only"]
        )
        self.assertIn("bounty_browser", {t.name for t in tools.tools()})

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

    async def test_read_only_reviewer_can_read_verified_evidence_without_new_requests(
        self,
    ):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        job = {
            **self.store.job("testing", "https://app.example.com/"),
            "child": str(uuid4()),
        }
        tools = CampaignTools(self.store, self.plan, job)
        tools.clients["anonymous"] = httpx.AsyncClient(transport=self.mock_transport)
        self.addAsyncCleanup(tools.close)
        result = await tools.bounty_http("https://app.example.com/")
        before = self.store.campaign()["requests"]
        reviewer = CampaignTools(self.store, self.plan, {**job, "stage": "critic"})
        names = {tool.name for tool in reviewer.tools()}
        self.assertIn("bounty_read_evidence", names)
        self.assertNotIn("bounty_http", names)
        read = await reviewer.bounty_read_evidence(result["evidence"])
        self.assertEqual(json.loads(read["text"])["body"], "control")
        self.assertFalse(read["has_more"])
        self.assertEqual(self.store.campaign()["requests"], before)
        proof = self.store.get("evidence", result["evidence"])
        for reference in (proof["sha256"], proof["path"]):
            alias = await reviewer.bounty_read_evidence(reference)
            self.assertEqual(alias["evidence"]["id"], result["evidence"])
            self.assertEqual(alias["text"], read["text"])
        with self.assertRaisesRegex(ValueError, "arbitrary file paths"):
            await reviewer.bounty_read_evidence("../../.env")
        first = await reviewer.bounty_read_evidence(result["evidence"], limit=8)
        rest = await reviewer.bounty_read_evidence(
            result["evidence"], offset=first["next_offset"]
        )
        self.assertEqual(first["text"] + rest["text"], read["text"])
        self.assertEqual(len(self.store.records("evidence")), 1)
        outside = tools.capture(b"outside", url="https://sibling.example.com/")
        with self.assertRaisesRegex(ValueError, "Outside the selected asset"):
            await reviewer.bounty_read_evidence(outside["id"])
        image = tools.capture(
            b"\x89PNG\r\n\x1a\n", kind="browser", url="https://app.example.com/"
        )
        binary = await reviewer.bounty_read_evidence(image["id"])
        self.assertTrue(binary["binary"])
        self.assertNotIn("text", binary)
        proof = self.store.get("evidence", result["evidence"])
        (self.store.root / proof["path"]).write_text("tampered")
        with self.assertRaisesRegex(ValueError, "changed"):
            await reviewer.bounty_read_evidence(result["evidence"])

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
        for kind, identifier in (
            ("google_play_app_id", "com.example.mobile"),
            ("windows", "com.example.desktop"),
            ("other", "ColorOS"),
            ("hardware", "OPPO device"),
        ):
            with self.subTest(kind=kind):
                self.plan["target"] = {
                    "identifier": identifier,
                    "asset_type": kind,
                    "in_scope": True,
                }
                self.plan["snapshot"]["scope"] = [dict(self.plan["target"])]
                self.plan["snapshot_sha256"] = research.digest(self.plan["snapshot"])
                (self.root / self.identity / "research/plan.json").unlink()
                research.save_plan(self.root / self.identity, self.plan)
                with (
                    patch.object(engine, "launch"),
                    self.assertRaisesRegex(ValueError, "dedicated"),
                ):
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

    async def test_freshness_ignores_poll_metadata_but_blocks_real_policy_changes(self):
        self.patchers[1].stop()
        current = json.loads(json.dumps(self.plan["snapshot"]))
        current["last_seen_at"] = "2027-01-01T01:00:00Z"
        current["last_synced_at"] = "2027-01-01T01:00:00Z"
        preview = {
            "program": current,
            "blockers": [],
            "snapshot_sha256": research.digest(current),
        }
        with patch.object(
            research, "program_preview", new=AsyncMock(return_value=preview)
        ):
            await engine.freshness(self.plan)
            current["brief"]["policy"] += " New restriction."
            with self.assertRaises(engine.PolicyBlocked):
                await engine.freshness(self.plan)

    async def test_reviewed_limit_update_keeps_usage_scope_controls_and_checkpoints(
        self,
    ):
        request = Start(reviewed=True, limits=Limits(max_steps=20, max_requests=2))
        with patch.object(engine, "launch"):
            engine.start(self.identity, request)
        self.store.charge("steps", 11)
        self.store.charge("requests", 2)
        with self.assertRaises(ValueError):
            self.store.charge("requests")
        checkpoint = self.store.job("scope")
        self.store.set_job(checkpoint["id"], "completed")
        limits = Limits(
            max_steps=40, max_requests=5, stage_steps=300, stage_seconds=500
        )
        endpoint = f"/api/bugbounty/sessions/{self.identity}/limits"
        payload = {"reviewed": True, "limits": limits.model_dump()}
        self.assertEqual(
            (await self.client.post(endpoint, json=payload)).status_code, 409
        )
        await engine.control(self.identity, "pause")
        self.assertEqual(
            (
                await self.client.post(endpoint, json={**payload, "reviewed": False})
            ).status_code,
            409,
        )
        self.assertEqual(
            (
                await self.client.post(
                    endpoint, json={**payload, "allow_mutations": True}
                )
            ).status_code,
            422,
        )
        lower = {**limits.model_dump(), "max_steps": 10}
        self.assertEqual(
            (
                await self.client.post(endpoint, json={**payload, "limits": lower})
            ).status_code,
            409,
        )
        response = await self.client.post(endpoint, json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        campaign = self.store.campaign()
        self.assertEqual((campaign["steps"], campaign["requests"]), (11, 2))
        self.assertEqual(campaign["config"]["limits"]["stage_steps"], 40)
        self.assertEqual(campaign["config"]["limits"]["stage_seconds"], 500)
        self.assertFalse(campaign["config"]["allow_mutations"])
        self.assertEqual(campaign["model"], self.parent.model)
        self.assertEqual(self.store.jobs()[0]["status"], "completed")
        with patch.object(engine, "launch"):
            await engine.control(self.identity, "resume")
        self.store.charge("requests")
        self.assertEqual(self.store.campaign()["requests"], 3)
        self.store.update(status="paused", approval={"digest": "already-reviewed"})
        self.assertEqual(
            (await self.client.post(endpoint, json=payload)).status_code, 409
        )

    async def test_reviewed_stage_ceiling_revision_keeps_policy_and_private_history(
        self,
    ):
        with patch.object(engine, "launch"):
            engine.start(self.identity, Start(reviewed=True))
        await engine.control(self.identity, "pause")
        before = research.read_plan(self.root / self.identity, self.identity)
        result = engine.update_limits(
            self.identity,
            Limits(max_steps=200, stage_steps=80, stage_seconds=120),
            True,
        )
        after = research.read_plan(self.root / self.identity, self.identity)
        self.assertEqual(
            after["limits"], {"max_steps": 80, "turn_timeout_seconds": 120}
        )
        self.assertEqual(
            (after["program"], after["target"], after["snapshot_sha256"]),
            (before["program"], before["target"], before["snapshot_sha256"]),
        )
        self.assertEqual(result["campaign"]["config"]["limits"]["stage_steps"], 80)
        history = (
            self.root
            / self.identity
            / "research/plan-history"
            / (before["manifest_sha256"] + ".json")
        )
        self.assertEqual(json.loads(history.read_text()), before)
        self.assertEqual(history.stat().st_mode & 0o777, 0o600)
        self.assertFalse(result["campaign"]["config"]["allow_mutations"])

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
    async def test_component_load_survives_workflow_polling(self):
        from textual.widgets import Tabs, TextArea

        started,release=asyncio.Event(),asyncio.Event()
        view={'campaign':None,'jobs':[],'records':{},'events':[]}
        async def respond(session_id,action='',payload=None):
            if action=='components':
                started.set()
                await release.wait()
                return {'components':[{'kind':'tool','id':'fixture:native','status':'conditional'}],'totals':{'tool':1},'enumeration_complete':False}
            return view
        client=Mock(research_request=AsyncMock(return_value={'data':{'programs':[],'total':0}}),bugbounty_request=AsyncMock(side_effect=respond))
        app=App()
        async with app.run_test(size=(120,45)) as pilot:
            screen=BugBountyScreen(client,current_session_id=str(uuid4()),model='openai/test',agent=None,show_workflow=True)
            await app.push_screen(screen)
            await pilot.pause()
            screen.query_one('#programs-tabs',Tabs).active='bounty-components-tab'
            await asyncio.wait_for(started.wait(),3)
            screen.poll_workflow()
            release.set()
            await pilot.pause()
            await screen.workers.wait_for_complete()
            self.assertIn('fixture:native',screen.query_one('#bounty-components-text',TextArea).text)

    async def test_dashboard_controls_and_report_approval_are_inside_bugbounty(self):
        identity = str(uuid4())
        view = {
            "campaign": {
                "status": "paused",
                "reason": "Test blocker",
                "steps": 1,
                "requests": 1,
                "config": Start(limits=Limits(max_requests=3)).model_dump(),
            },
            "jobs": [],
            "records": {},
            "events": [],
        }

        async def respond(session_id, action="", payload=None):
            if action == "limits":
                view["campaign"]["config"]["limits"] = payload["limits"]
            return view

        client = Mock(
            research_request=AsyncMock(
                return_value={"data": {"programs": [], "total": 0}}
            ),
            bugbounty_request=AsyncMock(side_effect=respond),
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
            self.assertEqual(screen.query_one("#bounty-requests", Input).value, "3")
            screen.query_one("#bounty-requests", Input).value = "8"
            await screen.load_workflow()
            self.assertEqual(screen.query_one("#bounty-requests", Input).value, "8")
            screen.query_one("#bounty-reviewed", Checkbox).value = True
            await pilot.click("#bounty-limits")
            await pilot.pause()
            limit_call = next(
                call
                for call in client.bugbounty_request.call_args_list
                if len(call.args) > 1 and call.args[1] == "limits"
            )
            self.assertEqual(limit_call.args[2]["limits"]["max_requests"], 8)
            self.assertTrue(limit_call.args[2]["reviewed"])
            self.assertFalse(screen.query_one("#bounty-reviewed", Checkbox).value)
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
        font_requested, release_font = asyncio.Event(), asyncio.Event()

        async def handler(request):
            if request.path == "/slow-font.woff2":
                font_requested.set()
                await release_font.wait()
                return web.Response(body=b"not-a-font", content_type="font/woff2")
            response = web.Response(
                text=f"""<html><head><style>@font-face {{font-family: stalled; src: url('/slow-font.woff2')}} body {{font-family: stalled, monospace}}</style></head><body>Cookie: {request.cookies.get("identity", "missing")}<input id="secret" type="password"><img src="http://127.0.0.1:{forbidden_port}/blocked"></body></html>""",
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
            async with asyncio.timeout(8):
                first = await tools.bounty_browser("open", target, actor="actor-a")
            await asyncio.wait_for(font_requested.wait(), 3)
            self.assertFalse(release_font.is_set())
            self.assertEqual(
                await tools.contexts["actor-a"]
                .pages[0]
                .evaluate("document.fonts.status"),
                "loading",
            )
            proof = store.evidence([first["evidence"]])[0]
            self.assertTrue(
                (store.root / proof["path"])
                .read_bytes()
                .startswith(b"\x89PNG\r\n\x1a\n")
            )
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
            release_font.set()
            if replay:
                await replay.close()
            else:
                await tools.close()
            await runner.cleanup()
            await outside_runner.cleanup()
