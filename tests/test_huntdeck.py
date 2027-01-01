"""HuntDeck's MCP bridge uses the API contract without mutating platform data."""

import asyncio
import copy
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from fastmcp import Client

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "autohunt_huntdeck_test_service", ROOT / "capabilities/huntdeck/mcp/huntdeck.py"
)
SERVICE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = SERVICE
SPEC.loader.exec_module(SERVICE)


def parameter(name, kind="string", **schema):
    return {"name": name, "in": "query", "schema": {"type": kind, **schema}}


def api_contract():
    pages = [parameter("limit", "integer", minimum=1, maximum=1000), parameter("offset", "integer", minimum=0)]
    paths = {route: {"get": {"parameters": []}} for route in SERVICE.ROUTES.values()}
    paths["/api/v1/programs"] = {"get": {"parameters": pages}}
    for name in ("programs", "targets", "changes", "disclosed", "reports", "stats", "platform", "paid", "invites"):
        paths[SERVICE.ROUTES[name]]["get"]["parameters"] = copy.deepcopy(pages)
    paths[SERVICE.ROUTES["programs"]]["get"]["parameters"] += [parameter("q"), parameter("sort", enum=["name", "huntscore"])]
    paths[SERVICE.ROUTES["targets"]]["get"]["parameters"] += [{**parameter("kind", enum=["all", "domains", "apps"]), "required": True}, parameter("format", enum=["json", "txt"])]
    paths[SERVICE.ROUTES["changes"]]["get"]["parameters"] += [parameter("kind", "array", items={"type": "string", "enum": ["scope_added", "scope_updated"]})]
    paths[SERVICE.ROUTES["disclosed"]]["get"]["parameters"] += [parameter("weakness"), parameter("q")]
    paths[SERVICE.ROUTES["match"]]["get"]["parameters"] = [{**parameter("host"), "required": True}]
    paths["/api/v1/poll/{platform}"] = {"post": {"parameters": []}}
    return {"info": {"title": "HuntDeck API", "version": "1"}, "paths": paths}


class HuntDeckTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.environment = patch.dict(os.environ, {"HUNTDECK_BASE_URL": "http://huntdeck.test", "HUNTDECK_TIMEOUT": "5"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.requests = []
        self.spec = api_contract()
        self.program = {
            "platform": "hackerone", "handle": "acme", "name": "Acme",
            "brief": {"policy": "Keep the complete policy. " + "x" * 6000},
            "testing_rules": {"no_automation": True, "rate_limit_per_second": 2},
            "scope_synced_at": "2026-01-01T00:00:00Z", "scope_unavailable_at": None,
            "scope": [{"identifier": f"app{i}.example.com", "in_scope": True} for i in range(3)],
            "numbers": {"bounty": {"value": None, "source": "unknown"}},
            "disclosed_reports": {"total": 2, "reports": [{"id": "synthetic-1"}, {"id": "synthetic-2"}]},
        }
        self.api = SERVICE.HuntDeckClient(httpx.AsyncClient(
            base_url="http://huntdeck.test", transport=httpx.MockTransport(self.respond),
        ))
        SERVICE._client = self.api

    def respond(self, request):
        self.requests.append(request)
        if request.url.path == "/healthz":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/api/v1/openapi.json":
            return httpx.Response(200, json=self.spec)
        if request.url.path.startswith(("/api/v2/programs/", "/api/v1/programs/")):
            return httpx.Response(200, json=self.program)
        if request.url.path in {"/api/v2/programs", "/api/v1/programs"}:
            return httpx.Response(200, json={"total": 60, "programs": [{"handle": "acme", "numbers": self.program["numbers"]}]})
        if request.url.path == "/api/v1/disclosed":
            return httpx.Response(200, json={"total": 1, "reports": [{"title": "Synthetic disclosed example", "url": "https://example.com/reports/1", "weakness": "CWE-639", "summary": "Optional summary."}]})
        return httpx.Response(200, json={"status": "ok"})

    async def asyncTearDown(self):
        await self.api.close()
        SERVICE._client = None

    async def test_initialization_checks_the_existing_service_without_polling(self):
        await self.api.initialize()
        await self.api.initialize()
        self.assertEqual([r.url.path for r in self.requests], ["/healthz", "/api/v1/openapi.json"])
        self.assertTrue(all(r.method == "GET" for r in self.requests))

    async def test_program_pages_preserve_unknown_values_and_next_offset(self):
        result = await self.api.query("programs", {"sort": "huntscore", "limit": 10, "offset": 20})
        self.assertEqual(result["pagination"]["next_offset"], 30)
        self.assertIsNone(result["data"]["programs"][0]["numbers"]["bounty"]["value"])
        self.assertEqual(self.requests[-1].url.params["sort"], "huntscore")

    async def test_contract_rejects_unsupported_filters_and_bounds_before_data_request(self):
        await self.api.initialize()
        count = len(self.requests)
        for filters in ({"invented": "value"}, {"sort": "invented"}, {"limit": 101}, {"limit": 0}, {"offset": -1}, {"limit": True}, {"limit": 1.5}, {"q": {"nested": "object"}}):
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                await self.api.query("programs", filters)
        self.assertEqual(len(self.requests), count)

    async def test_array_filters_follow_the_huntdeck_contract(self):
        await self.api.query("changes", {"kind": ["scope_added", "scope_updated"]})
        self.assertEqual(self.requests[-1].url.params["kind"], "scope_added,scope_updated")

    async def test_unknown_and_mutating_routes_are_unavailable(self):
        for endpoint in ("poll", "acceptInvite", "claimTestCredentials", "submit_report", "credentials"):
            with self.subTest(endpoint=endpoint), self.assertRaises(ValueError):
                await self.api.query(endpoint)
        self.assertTrue(all(r.method == "GET" for r in self.requests))

    async def test_path_segments_cannot_escape_the_program_route(self):
        await self.api.initialize()
        count = len(self.requests)
        for handle in ("..", "../acme", "%2fcredentials", "acme/credentials", ""):
            with self.subTest(handle=handle), self.assertRaises(ValueError):
                await self.api.query("program", platform="hackerone", handle=handle)
        self.assertEqual(len(self.requests), count)

    async def test_v1_program_fallback_uses_the_available_contract(self):
        del self.spec["paths"]["/api/v2/programs"]
        del self.spec["paths"]["/api/v2/programs/{platform}/{handle}"]
        self.spec["paths"]["/api/v1/programs/{platform}/{handle}"] = {"get": {"parameters": []}}
        await self.api.query("programs")
        self.assertEqual(self.requests[-1].url.path, "/api/v1/programs")

    async def test_bad_health_and_non_json_responses_are_clear_errors(self):
        for response in (httpx.Response(503, json={"status": "unavailable"}), httpx.Response(200, text="not JSON")):
            with self.subTest(response=response.status_code):
                api = SERVICE.HuntDeckClient(httpx.AsyncClient(base_url="http://huntdeck.test", transport=httpx.MockTransport(lambda request: response)))
                with self.assertRaises(RuntimeError):
                    await api.initialize()
                await api.close()

    async def test_mcp_exports_read_only_tools_and_preserves_complete_policy(self):
        async with Client(SERVICE.mcp) as rpc:
            tools = await rpc.list_tools()
            names = {tool.name for tool in tools}
            self.assertEqual(len(names), 15)
            self.assertTrue({"huntdeck_programs", "huntdeck_program", "huntdeck_disclosed", "huntdeck_reports", "huntdeck_analytics"} <= names)
            self.assertTrue(all(tool.annotations.readOnlyHint for tool in tools))
            result = await rpc.call_tool("huntdeck_program", {"platform": "hackerone", "handle": "acme", "section": "policy"})
            data = json.loads(result.content[0].text)
            self.assertEqual(data["data"]["brief"]["policy"], self.program["brief"]["policy"])
            self.assertTrue(data["data"]["testing_rules"]["no_automation"])

    async def test_scope_pagination_is_explicit_and_disclosed_records_have_provenance(self):
        async with Client(SERVICE.mcp) as rpc:
            result = await rpc.call_tool("huntdeck_program", {"platform": "hackerone", "handle": "acme", "section": "scope", "limit": 1, "offset": 1})
            data = json.loads(result.content[0].text)
            self.assertEqual(data["data"]["scope"][0]["identifier"], "app1.example.com")
            self.assertEqual(data["pagination"]["next_offset"], 2)
            result = await rpc.call_tool("huntdeck_disclosed", {"filters": {"weakness": "CWE-639"}})
            data = json.loads(result.content[0].text)
            self.assertEqual(data["data"]["reports"][0]["url"], "https://example.com/reports/1")

    async def test_target_defaults_and_overrides_always_return_json(self):
        async with Client(SERVICE.mcp) as rpc:
            await rpc.call_tool("huntdeck_targets", {})
            self.assertEqual(self.requests[-1].url.params["kind"], "all")
            self.assertEqual(self.requests[-1].url.params["format"], "json")
            await rpc.call_tool("huntdeck_targets", {"filters": {"kind": "domains", "format": "txt"}})
            self.assertEqual(self.requests[-1].url.params["kind"], "domains")
            self.assertEqual(self.requests[-1].url.params["format"], "json")

    async def test_oversized_data_is_rejected_instead_of_silently_truncated(self):
        with self.assertRaisesRegex(ValueError, "No policy text was truncated"):
            SERVICE.bounded({"policy": "x" * (SERVICE.MAX_OUTPUT_CHARS + 1)})


class HuntDeckCapabilityTests(unittest.TestCase):
    def test_capability_registers_the_standard_service_and_skill(self):
        from autohunt.capabilities.loader import load_capability
        from autohunt.app.tui.screens.services import _build_items

        cap = asyncio.run(load_capability(ROOT / "capabilities/huntdeck"))
        self.assertEqual(cap.name, "huntdeck")
        self.assertEqual(len(cap.mcp_server_defs), 1)
        self.assertFalse([entry for entry in cap.component_health if entry.get("status") in {"error", "degraded"}])
        rows = _build_items([{"name": "huntdeck", "capability": cap.name, "status": "connected"}], [])
        self.assertEqual(rows[0]["kind"], "mcp_server")
        self.assertEqual(rows[0]["capability"], "huntdeck")

    def test_local_environment_reads_huntdeck_without_replacing_exports(self):
        from autohunt.app import local_credentials
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text("HUNTDECK_BASE_URL=http://file.example.com\nHUNTDECK_TIMEOUT=12\nUNRELATED_VALUE=not-imported\n")
            with patch.dict(os.environ, {"HUNTDECK_BASE_URL": "http://export.example.com"}, clear=True), patch.object(local_credentials, "INTEGRATION_ENV_FILE", path):
                local_credentials.load_local_integration_environment()
                self.assertEqual(os.environ["HUNTDECK_BASE_URL"], "http://export.example.com")
                self.assertEqual(os.environ["HUNTDECK_TIMEOUT"], "12")
                self.assertNotIn("UNRELATED_VALUE", os.environ)
