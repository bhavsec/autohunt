"""Natural-language agent controls exercise the existing session workflow."""

import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import httpx
from autohunt.agents.tools import ToolCall
from autohunt.app.main import AutoHunt
from autohunt.app.server import research
from autohunt.app.server.app import SessionRuntime
from autohunt.app.server.bugbounty import engine
from autohunt.app.server.bugbounty.controller import BugBountyController
from autohunt.app.server.capability_manager import CapabilityRegistry
from autohunt.capabilities.huntdeck.mcp.huntdeck import HuntDeckClient
from autohunt.capabilities.loader import load_capability
from autohunt.capabilities.types import LoadOptions
from autohunt.generators.generator import GeneratedMessage, GenerateParams, Generator
from autohunt.generators.message import Message
from autohunt.storage import Storage
from fastapi import HTTPException
from test_research import FixtureRuntime, fixture_program


class BugBountyAgentTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.storage = Storage(cache=Path(self.temp.name))
        self.runtime = FixtureRuntime(self.storage)
        self.runtime.instance = AutoHunt()
        self.runtime.instance._storage = self.storage
        self.program = fixture_program()
        self.calls = []
        self.sid = str(uuid4())
        for patcher in (
            patch("autohunt.app.server.app.get_state", return_value=self.runtime),
            patch("autohunt._get_default_instance", return_value=self.runtime.instance),
            patch.object(SessionRuntime, "_get_api_context", return_value=None),
            patch.dict(os.environ, {"HUNTDECK_BASE_URL": "http://huntdeck.test"}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.session = self.runtime.create_session(
            self.sid, model="opencode-go/deepseek-v4.1-flash", agent="bugbounty"
        )
        self.controller = BugBountyController(self.session)
        for patcher in (
            patch(
                "autohunt.capabilities.huntdeck.mcp.huntdeck.HuntDeckClient",
                side_effect=lambda: HuntDeckClient(
                    httpx.AsyncClient(
                        base_url="http://huntdeck.test",
                        transport=httpx.MockTransport(self.respond),
                    )
                ),
            ),
            patch.object(engine, "launch"),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def respond(self, request):
        self.calls.append(request)
        if request.url.path == "/healthz":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/api/v1/openapi.json":
            return httpx.Response(
                200,
                json={
                    "paths": {
                        "/api/v1/programs": {"get": {}},
                        "/api/v2/programs": {
                            "get": {
                                "parameters": [
                                    {
                                        "in": "query",
                                        "name": key,
                                        "schema": {"type": kind},
                                    }
                                    for key, kind in (
                                        ("q", "string"),
                                        ("state", "string"),
                                        ("sort", "string"),
                                        ("limit", "integer"),
                                        ("offset", "integer"),
                                    )
                                ]
                            }
                        },
                        "/api/v2/programs/{platform}/{handle}": {"get": {}},
                    }
                },
            )
        if request.url.path == "/api/v2/programs":
            return httpx.Response(200, json={"programs": [self.program], "total": 1})
        return httpx.Response(200, json=self.program)

    async def prepare(self):
        preview = await self.controller.bugbounty_preview_program("hackerone", "acme")
        return await self.controller.bugbounty_prepare(
            "hackerone",
            "acme",
            preview["snapshot_sha256"],
            0,
            reviewed=True,
            authorization_sha256=preview["authorization_sha256"],
            scope_sha256=preview["scope_bindings"][0],
        )

    def make_busy(self):
        task = asyncio.create_task(asyncio.Event().wait())
        self.session.turn_coordinator._processing_task = task

        async def cleanup():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

        self.addAsyncCleanup(cleanup)

    async def load_agents(self):
        cap = await load_capability(
            Path(__file__).resolve().parents[1] / "capabilities/web-security",
            LoadOptions(skip_checks_for=frozenset({"web-security"})),
        )
        registry = CapabilityRegistry(capabilities={cap.name: cap})
        self.session._registry = registry
        self.session._capability = cap
        self.session._capability_name = cap.name
        return cap, registry

    async def test_bound_controller_prepares_and_starts_its_busy_session(self):
        self.make_busy()
        prepared = await self.prepare()
        self.assertEqual(prepared["plan"]["session_id"], self.sid)
        self.assertEqual(prepared["plan"]["scope_mode"], "program")
        self.assertEqual(len(self.runtime.sessions), 1)
        started = await self.controller.bugbounty_start(reviewed=True)
        self.assertEqual(started["campaign"]["status"], "running")
        self.assertEqual(started["campaign"]["model"], self.session.model)
        self.assertTrue(
            all(
                call.url.host == "huntdeck.test" and call.method == "GET"
                for call in self.calls
            )
        )
        stopped = await self.controller.bugbounty_control("stop")
        self.assertEqual(stopped["campaign"]["status"], "cancelled")

    async def test_unbound_and_same_id_impostor_still_cannot_prepare_busy_session(self):
        self.make_busy()
        preview = await self.controller.bugbounty_preview_program("hackerone", "acme")
        request = research.PlanSelection(
            platform="hackerone",
            handle="acme",
            session_id=self.sid,
            scope_index=0,
            reviewed=True,
            snapshot_sha256=preview["snapshot_sha256"],
        )
        with self.assertRaises(HTTPException):
            await research.prepare_plan(request)
        with self.assertRaises(HTTPException):
            await research.prepare_session_plan(
                request, active_session=SimpleNamespace(session_id=self.sid)
            )
        self.assertIsNone(
            research.read_plan(self.session._ensure_session_dir(), self.sid)
        )

    async def test_user_review_and_changed_scope_guards_are_retained(self):
        preview = await self.controller.bugbounty_preview_program("hackerone", "acme")
        with self.assertRaises(HTTPException):
            await self.controller.bugbounty_prepare(
                "hackerone", "acme", preview["snapshot_sha256"], 0
            )
        self.program["brief"]["policy"] += " Changed permission."
        with self.assertRaises(HTTPException):
            await self.controller.bugbounty_prepare(
                "hackerone", "acme", preview["snapshot_sha256"], 0, reviewed=True
            )
        self.assertIsNone(
            research.read_plan(self.session._ensure_session_dir(), self.sid)
        )

    async def test_plain_status_does_not_start_and_controls_cannot_address_other_sessions(
        self,
    ):
        result = await self.controller.bugbounty_state()
        self.assertIsNone(result["workflow"])
        self.assertEqual(self.calls, [])
        for tool in self.controller.get_tools():
            self.assertNotIn("session_id", tool.parameters_schema.get("properties", {}))

    async def test_limits_keep_usage_and_report_approval_remains_explicit(self):
        await self.prepare()
        await self.controller.bugbounty_start(reviewed=True)
        await self.controller.bugbounty_control("pause")
        _, _, store = engine.session_store(self.sid)
        store.update(steps=17, requests=29)
        self.make_busy()
        result = await self.controller.bugbounty_update_limits(
            {"max_steps": 700, "max_requests": 2000}, reviewed=True
        )
        self.assertEqual(
            (result["campaign"]["steps"], result["campaign"]["requests"]), (17, 29)
        )
        with self.assertRaises(HTTPException):
            await self.controller.bugbounty_approve_report("a" * 64)

    async def test_runtime_agent_keeps_web_security_tools_and_direct_controls(self):
        cap, registry = await self.load_agents()
        self.assertEqual(
            registry.resolve(capability_name="web-security")[2].name, "web-security"
        )
        definitions = {agent.name: agent for agent in cap.agents}
        self.assertEqual(definitions["bugbounty"].model, "inherit")
        with patch(
            "autohunt.app.server.model_resolution.build_turn_generator",
            return_value="openai/fixture",
        ):
            self.session._agent_def = definitions["web-security"]
            base = self.session._create_agent()
            self.session._agent_def = definitions["bugbounty"]
            extra = self.session._create_agent()
        base_names = {tool.name for tool in base.tools}
        extra_names = {tool.name for tool in extra.tools}
        self.assertTrue(base_names <= extra_names, base_names - extra_names)
        self.assertIn("execute_http", extra_names)
        self.assertIn("bugbounty_prepare", extra_names)
        self.assertIn(definitions["web-security"].system_prompt, extra.instructions)
        await self.prepare()
        await self.controller.bugbounty_start(reviewed=True)
        with patch(
            "autohunt.app.server.model_resolution.build_turn_generator",
            return_value="openai/fixture",
        ):
            self.assertIn(
                "bugbounty_control",
                {tool.name for tool in self.session._create_agent().tools},
            )
            with self.assertRaisesRegex(ValueError, "running bug bounty"):
                self.session._create_agent(agent_name="web-security")

    async def test_native_agent_runs_prepare_start_status_stop_without_slash_commands(
        self,
    ):
        cap, _ = await self.load_agents()
        self.session._agent_def = next(
            agent for agent in cap.agents if agent.name == "bugbounty"
        )
        program = research.snapshot(self.program)
        steps = [
            ("bugbounty_preview_program", {"platform": "hackerone", "handle": "acme"}),
            (
                "bugbounty_prepare",
                {
                    "platform": "hackerone",
                    "handle": "acme",
                    "snapshot_sha256": research.digest(program),
                    "authorization_sha256": research.authorization_digest(program),
                    "scope_sha256": research.scope_digest(program["scope"][0]),
                    "scope_index": 0,
                    "reviewed": True,
                },
            ),
            ("bugbounty_start", {"reviewed": True}),
            ("bugbounty_state", {}),
            ("bugbounty_control", {"action": "stop"}),
        ]

        class Scripted(Generator):
            index: int = 0

            async def supports_function_calling(self):
                return True

            async def generate_messages(self, messages, params):
                if self.index < len(steps):
                    name, arguments = steps[self.index]
                    self.index += 1
                    message = Message(
                        role="assistant",
                        content="",
                        tool_calls=[
                            ToolCall(
                                id=str(uuid4()),
                                function={
                                    "name": name,
                                    "arguments": json.dumps(arguments),
                                },
                            )
                        ],
                    )
                    return [GeneratedMessage(message=message, stop_reason="tool_use")]
                return [
                    GeneratedMessage(
                        message=Message(
                            role="assistant",
                            content="The fixture workflow was prepared, started, inspected and stopped.",
                        ),
                        stop_reason="end_turn",
                    )
                ]

        self.make_busy()
        with patch(
            "autohunt.app.server.model_resolution.build_turn_generator",
            return_value=Scripted(model="fixture", params=GenerateParams()),
        ):
            agent = self.session._create_agent()
            result = await agent.run(
                "Run the authorized Acme workflow, inspect its progress, then stop it."
            )
        _, plan, store = engine.session_store(self.sid)
        self.assertEqual(plan["scope_mode"], "program")
        self.assertEqual(store.campaign()["status"], "cancelled")
        self.assertEqual(
            [
                event["kind"]
                for event in store.events()
                if event["kind"].startswith("campaign.")
            ],
            ["campaign.started", "campaign.stop"],
        )
        self.assertNotIn("/bugbounty", result.messages[-1].content)


if __name__ == "__main__":
    unittest.main()
