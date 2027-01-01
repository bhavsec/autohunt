"""Program-wide boundaries and actual fenced subprocess/HTTP integration."""

import asyncio
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from autohunt.app.server.bugbounty.bridge import validate_arguments
from autohunt.app.server.bugbounty.components import route
from autohunt.app.server.bugbounty.native import NativeLease
from autohunt.app.server.bugbounty.store import (
    Start,
    Store,
    require_scope,
    scope_inventory,
)
from autohunt.app.server.bugbounty.tools import CampaignTools
from test_bugbounty import synthetic


class ProgramScopeTests(unittest.TestCase):
    def test_command_inventory_ignores_embedded_python_and_keeps_pipeline_tools(self):
        from autohunt.app.server.bugbounty.components import skill_commands

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "SKILL.md").write_text(
                "```bash\ncurl https://example.com | jq .\npython3 - <<'PY'\nfrom pathlib import Path\nimport json\nPY\n```\n```python\nimport os\n```\n"
            )
            found = skill_commands(path)
        self.assertTrue({"curl", "jq", "python3"} <= found)
        self.assertFalse({"from", "import"} & found)

    def test_program_boundary_uses_all_active_rows_and_preserves_exclusions(self):
        plan = synthetic(str(uuid4()))
        plan["snapshot"]["scope"] += [
            {
                "identifier": "https://second.test/api",
                "in_scope": True,
                "asset_type": "url",
            },
            {
                "identifier": "*.retired.test",
                "in_scope": True,
                "removed_at": "2026-01-01",
            },
            {
                "identifier": "mobile.application",
                "asset_type": "android_app",
                "in_scope": True,
            },
        ]
        with self.assertRaises(ValueError):
            require_scope(plan, "https://api.example.com/")
        plan["scope_mode"] = "program"
        for url in ("https://api.example.com/", "https://second.test/api/v1"):
            self.assertEqual(require_scope(plan, url), url)
        for url in (
            "https://excluded.example.com/",
            "https://second.test/",
            "https://a.retired.test/",
            "https://foreign.test/",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                require_scope(plan, url)
        entries = scope_inventory(plan)
        self.assertEqual(
            next(r for r in entries if r["identifier"] == "mobile.application")[
                "status"
            ],
            "requires-resource",
        )
        self.assertEqual(
            next(r for r in entries if r["identifier"] == "*.retired.test")["status"],
            "retired",
        )
        self.assertEqual(
            next(r for r in entries if r["identifier"] == "*.example.com")["root"],
            "example.com",
        )

    def test_native_arguments_cannot_escape_scope_artifact_or_override_proxy(self):
        plan = synthetic(str(uuid4()))
        plan["scope_mode"] = "program"
        validate_arguments(plan, {"url": "https://api.example.com/"})
        for args in (
            {"url": "https://foreign.test/"},
            {"proxy": "http://foreign.test"},
            {"command": "anything"},
            {"file_path": "/etc/passwd"},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                validate_arguments(plan, args)

    def test_crypto_and_outgoing_actions_have_explicit_nonautomatic_routes(self):
        self.assertEqual(route("network-ops", "hashcat")[0], "blocked")
        self.assertEqual(route("web-security", "submit_report")[0], "manual")
        self.assertEqual(
            route("attack-surface-management", "run_bbot_scan")[2], "bounty_bbot_recon"
        )
        self.assertEqual(route("binary-analysis", "bin_strings")[2], "bounty_tool_call")

    def test_recon_roots_use_all_active_registrable_domains(self):
        from autohunt.app.server.bugbounty.recon import roots

        plan = synthetic(str(uuid4()))
        plan["scope_mode"] = "program"
        plan["snapshot"]["scope"] += [
            {
                "identifier": "https://www.other.co.uk/api",
                "asset_type": "url",
                "in_scope": True,
            },
            {
                "identifier": "*.stale.test",
                "in_scope": True,
                "removed_at": "2026-01-01",
            },
        ]
        self.assertEqual(roots(plan), ["example.com", "other.co.uk"])

    def test_dns_discovery_preserves_path_and_scheme_restrictions(self):
        from autohunt.app.server.bugbounty.recon import domain_candidates

        plan = synthetic(str(uuid4()))
        plan["scope_mode"] = "program"
        plan["snapshot"]["scope"] = [
            {
                "identifier": "http://*.example.com/api/*",
                "asset_type": "url",
                "in_scope": True,
            }
        ]
        candidates = domain_candidates(plan, "api.example.com")
        permitted = [url for url in candidates if url.startswith("http://")]
        self.assertEqual(permitted, ["http://api.example.com/api/"])
        self.assertEqual(require_scope(plan, permitted[0]), permitted[0])


@unittest.skipUnless(
    sys.platform == "darwin" and shutil.which("mitmdump"),
    "native adapter needs macOS sandbox and mitmdump",
)
class NativeIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.received = []

        async def handler(reader, writer):
            request = await reader.readuntil(b"\r\n\r\n")
            self.received.append(request.decode("latin1"))
            body = json.dumps(
                {"names": ["api.example.com"]}
                if b"/feed " in request
                else {"controlled": True}
            ).encode()
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: "
                + str(len(body)).encode()
                + b"\r\n\r\n"
                + body
            )
            await writer.drain()
            writer.close()

        self.server = await asyncio.start_server(handler, "127.0.0.1", 0)
        self.addAsyncCleanup(self.close_server)
        self.url = f"http://127.0.0.1:{self.server.sockets[0].getsockname()[1]}/"
        self.sid = str(uuid4())
        self.plan = synthetic(self.sid, self.url)
        self.plan["snapshot"]["scope"] = [
            {"identifier": self.url, "asset_type": "url", "in_scope": True}
        ]
        directory = Path(self.temp.name) / self.sid
        directory.mkdir()
        self.store = Store(directory, self.sid)
        self.store.update(
            status="running",
            config=Start(required_headers={"X-Research": "fixture"}).model_dump(),
            steps=0,
            requests=0,
        )
        self.store.put("actor", {"role": "unauthenticated"}, "anonymous")
        self.tools = CampaignTools(
            self.store,
            self.plan,
            {"id": "native-fixture", "child": self.sid, "stage": "discovery"},
        )

        async def throttle():
            self.store.charge("requests")

        self.tools.throttle = throttle

    async def close_server(self):
        self.server.close()
        await self.server.wait_closed()

    async def test_asset_children_keep_their_assignment_boundary_in_program_mode(self):
        self.plan["scope_mode"] = "program"
        self.plan["snapshot"]["scope"] = [
            {"identifier": "*.example.com", "asset_type": "wildcard", "in_scope": True}
        ]
        self.store.put("asset", {"url": "https://api.example.com/"})
        child = CampaignTools(
            self.store,
            self.plan,
            {
                "id": "asset-boundary",
                "child": self.sid,
                "stage": "testing",
                "asset": "https://api.example.com/",
            },
        )
        self.assertEqual(
            require_scope(child.plan, "https://api.example.com/a"),
            "https://api.example.com/a",
        )
        with self.assertRaises(ValueError):
            require_scope(child.plan, "https://sibling.example.com/")

    async def test_program_recon_does_not_treat_metadata_root_as_an_active_asset(self):
        from autohunt.app.server.bugbounty.recon import run_program_recon

        self.plan["scope_mode"] = "program"
        self.plan["snapshot"]["scope"] = [
            {
                "identifier": "https://www.example.com/",
                "asset_type": "url",
                "in_scope": True,
            }
        ]

        async def probe(tools, selected):
            self.assertEqual(selected, ["example.com"])
            self.assertEqual(tools.plan["scope_mode"], "program")
            self.assertFalse(tools.job["asset"])
            with self.assertRaises(ValueError):
                require_scope(tools.plan, "https://example.com/")
            return {"controlled_recon_probe": True}

        with patch(
            "autohunt.app.server.bugbounty.recon.execute_bbot", side_effect=probe
        ):
            await run_program_recon(
                SimpleNamespace(session_id=self.sid), self.plan, self.store
            )
        self.assertEqual(self.store.jobs()[0]["status"], "completed")

    async def test_actual_proxy_captures_requests_enforces_scope_and_blocks_direct_egress(
        self,
    ):
        code = """import httpx,json,sys,http.client
url=sys.argv[1]
with httpx.Client(timeout=10) as client:
 good=client.get(url,headers={'Authorization':'forged','Cookie':'forged','X-Research':'forged'})
 bad=client.get('http://outside.invalid/')
try:
 p=__import__('urllib.parse',fromlist=['urlsplit']).urlsplit(url)
 c=http.client.HTTPConnection(p.hostname,p.port,timeout=2);c.request('GET','/direct');c.getresponse();direct=True
except OSError:direct=False
print(json.dumps({'good':good.status_code,'bad':bad.status_code,'direct':direct}))"""
        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [sys.executable, "-P", "-c", code, self.url], timeout=25
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        payload = json.loads(result["stdout"])
        self.assertEqual(payload, {"good": 200, "bad": 403, "direct": False})
        self.assertEqual(len(self.received), 1)
        self.assertIn("X-Research: fixture", self.received[0])
        self.assertNotIn("forged", self.received[0])
        self.assertEqual(self.store.campaign()["requests"], 1)
        self.assertEqual(len(result["evidence"]), 1)
        self.store.evidence(result["evidence"])

    async def test_timeout_kills_owned_process_and_keeps_partial_output(self):
        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [
                    sys.executable,
                    "-P",
                    "-c",
                    'import time; print("checkpoint",flush=True);time.sleep(30)',
                ],
                timeout=0.3,
            )
            self.assertTrue(result["timed_out"])
            self.assertIsNotNone(lease.process.returncode)
            self.assertIn("checkpoint", result["stdout"])
        usage = self.store.records("tool_usage")
        self.assertTrue(usage[-1]["timed_out"])
        self.store.evidence(usage[-1]["evidence"])

    async def test_native_cleanup_cancels_waiting_broker_requests(self):
        started = asyncio.Event()

        async def waiting_throttle():
            started.set()
            await asyncio.Future()

        self.tools.throttle = waiting_throttle
        lease = await NativeLease(self.tools).__aenter__()

        async def request():
            reader, writer = await asyncio.open_connection(
                "127.0.0.1", lease.broker_port
            )
            try:
                body = json.dumps({"url": self.url, "method": "GET"}).encode()
                writer.write(
                    f"POST /request HTTP/1.1\r\nAuthorization: {lease.token}\r\nContent-Length: {len(body)}\r\n\r\n".encode()
                    + body
                )
                await writer.drain()
                return await reader.read()
            finally:
                writer.close()
                await writer.wait_closed()

        calls = [asyncio.create_task(request()) for _ in range(3)]
        try:
            await asyncio.wait_for(started.wait(), 3)
        finally:
            await asyncio.wait_for(lease.__aexit__(None, None, None), 8)
        await asyncio.wait_for(asyncio.gather(*calls), 3)
        self.assertFalse(lease.handlers)
        self.assertFalse(self.received)

    async def test_native_interrupted_mutation_requires_reconciliation_and_sources_are_read_only(
        self,
    ):
        campaign = self.store.campaign()
        campaign["config"]["allow_mutations"] = True
        self.store.update(config=campaign["config"])
        async with NativeLease(self.tools, intelligence=True) as lease:
            denied = await lease.dispatch(
                "/request",
                {
                    "url": "https://api.github.com/repos/owner/repo/issues",
                    "method": "POST",
                    "body": "{}",
                },
            )
            self.assertFalse(denied["allowed"])
            pending = await lease.dispatch(
                "/request", {"url": self.url, "method": "POST", "body": "{}"}
            )
        execution = self.store.get("execution", pending["execution"])
        self.assertTrue(execution["mutating"])
        self.assertEqual(execution["state"], "uncertain")
        self.assertFalse(self.received)

    async def fixture_registry(self, *, mcp=False):
        from autohunt.app.server.capability_manager import CapabilityRegistry
        from autohunt.capabilities.loader import load_capability

        cap = Path(self.temp.name) / ("mcp-fixture" if mcp else "python-fixture")
        cap.mkdir()
        (cap / "tools").mkdir()
        (cap / "tools/fixture.py").write_text("""import httpx
from autohunt.agents.tools import tool
@tool
async def get_fixture(url: str) -> dict:
 async with httpx.AsyncClient() as client:
  response=await client.get(url)
  return {'status':response.status_code, 'body':response.json()}
""")
        manifest = "schema: 1\nname: fixture-cap\nversion: 1.0.0\ndescription: Controlled integration fixture\n"
        if mcp:
            (cap / "server.py").write_text("""import httpx
from mcp.server.fastmcp import FastMCP
mcp=FastMCP('fixture')
@mcp.tool()
async def get_fixture(url: str) -> dict:
 async with httpx.AsyncClient() as client:
  response=await client.get(url)
  return {'status':response.status_code,'body':response.json()}
mcp.run(transport='stdio')
""")
            manifest += f'mcp:\n  servers:\n    fixture:\n      command: {sys.executable}\n      args: ["${{CAPABILITY_ROOT}}/server.py"]\n'
        (cap / "capability.yaml").write_text(manifest)
        loaded = await load_capability(cap)
        registry = CapabilityRegistry(capabilities={"fixture-cap": loaded})
        if mcp:
            registry.mcp_manager = SimpleNamespace(
                get_server_detail=lambda *_: {
                    "status": "connected",
                    "tools": [
                        {
                            "name": "get_fixture",
                            "input_schema": {
                                "type": "object",
                                "properties": {"url": {"type": "string"}},
                                "required": ["url"],
                            },
                        }
                    ],
                }
            )
        self.tools.registry = registry
        return registry

    async def test_real_sdk_export_executes_through_native_bridge(self):
        await self.fixture_registry()
        result = await self.tools.bounty_tool_call(
            "fixture-cap:get_fixture", {"url": self.url}
        )
        self.assertEqual(result["exit_code"], 0, result["error"])
        self.assertEqual(json.loads(result["result"])["result"]["status"], 200)
        self.assertEqual(len(result["execution_evidence"]), 1)
        self.assertEqual(len(self.received), 1)

    async def test_projectdiscovery_cli_uses_guarded_http_and_actual_evidence(self):
        from autohunt.app.server.bugbounty.native import native_binary

        if not native_binary("httpx"):
            self.skipTest("ProjectDiscovery httpx is not installed")
        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [
                    native_binary("httpx"),
                    "-u",
                    self.url,
                    "-silent",
                    "-json",
                    "-http-proxy",
                    lease.url,
                    "-nfs",
                    "-duc",
                    "-timeout",
                    "5",
                    "-retries",
                    "0",
                ],
                timeout=30,
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertIn('"status_code":200', result["stdout"])
        self.assertTrue(result["evidence"])
        self.assertTrue(self.received)

    async def test_nuclei_owned_fixture_template_uses_guarded_http(self):
        from autohunt.app.server.bugbounty.native import native_binary

        if not native_binary("nuclei"):
            self.skipTest("Nuclei is not installed")
        async with NativeLease(self.tools) as lease:
            template = lease.root / "fixture.yaml"
            template.write_text("""id: autohunt-loopback-fixture
info:
  name: Controlled loopback transport fixture
  author: autohunt
  severity: info
http:
  - method: GET
    path:
      - "{{BaseURL}}/"
    matchers:
      - type: word
        words: [controlled]
""")
            result = await lease.run(
                [
                    native_binary("nuclei"),
                    "-u",
                    self.url,
                    "-t",
                    str(template),
                    "-proxy",
                    lease.url,
                    "-duc",
                    "-jsonl",
                    "-silent",
                    "-ni",
                    "-timeout",
                    "5",
                    "-retries",
                    "0",
                ],
                timeout=30,
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertIn("autohunt-loopback-fixture", result["stdout"], result["stderr"])
        self.assertTrue(result["evidence"])
        self.assertTrue(self.received)

    async def test_real_stdio_mcp_export_executes_through_native_bridge(self):
        from autohunt.app.server.bugbounty.components import catalog

        registry = await self.fixture_registry(mcp=True)
        connected = registry.mcp_manager
        registry.mcp_manager = SimpleNamespace(
            get_server_detail=lambda *_: {"status": "failed", "tools": []}
        )
        self.assertFalse(catalog(registry)["enumeration_complete"])
        registry.mcp_manager = connected
        result = await self.tools.bounty_tool_call(
            "fixture-cap:fixture:get_fixture", {"url": self.url}
        )
        self.assertEqual(result["exit_code"], 0, result["error"])
        self.assertIn("200", result["result"])
        self.assertEqual(len(result["execution_evidence"]), 1)
        self.assertEqual(len(self.received), 1)

    async def test_bbot_events_keep_all_permitted_domains_and_defer_asset_overflow(
        self,
    ):
        from autohunt.app.server.bugbounty.recon import ingest_events

        self.plan["scope_mode"] = "program"
        self.plan["snapshot"]["scope"] = [
            {"identifier": "*.example.com", "asset_type": "wildcard", "in_scope": True}
        ]
        campaign = self.store.campaign()
        campaign["config"]["limits"]["max_assets"] = 1
        self.store.update(config=campaign["config"])
        proof = self.tools.capture(b"controlled-event-fixture", kind="fixture")
        events = [
            {"type": "DNS_NAME", "data": "api.example.com"},
            {"type": "URL", "data_json": "https://api.example.com/path"},
            {"type": "DNS_NAME", "data": "second.example.com"},
            {"type": "DNS_NAME", "data": "outside.test"},
        ]
        queued, rejected, _ = ingest_events(
            self.tools, "\n".join(json.dumps(row) for row in events), [proof["id"]]
        )
        self.assertEqual(len(queued), 1)
        self.assertEqual(rejected, 1)
        self.assertEqual(len(self.store.records("asset")), 1)
        leads = self.store.records("discovery_lead")
        self.assertTrue(
            any(
                row["status"] == "deferred" and "second." in row["url"] for row in leads
            )
        )
        self.assertTrue(
            any(
                row["status"] == "observed-route" and row["url"].endswith("/path")
                for row in leads
            )
        )

    @unittest.skipUnless(shutil.which("bbot"), "BBOT is not installed")
    async def test_actual_bbot_engine_uses_proxy_and_emits_fixture_domains(self):
        import dns.message
        import dns.rcode
        import dns.rrset
        from autohunt.app.server.bugbounty.recon import bbot_python

        self.plan["scope_mode"] = "program"
        self.plan["snapshot"]["scope"].append(
            {"identifier": "*.example.com", "in_scope": True}
        )

        async def fixture_dns(name, kind, **kwargs):
            query = dns.message.make_query(name + ".", kind)
            answer = dns.message.make_response(query)
            if name in {"example.com", "api.example.com"}:
                if kind == "A":
                    answer.answer.append(
                        dns.rrset.from_text(name + ".", 60, "IN", "A", "127.0.0.1")
                    )
            else:
                answer.set_rcode(dns.rcode.NXDOMAIN)
            return SimpleNamespace(response=answer)

        resolver = patch("dns.asyncresolver.resolve", side_effect=fixture_dns)
        resolver.start()
        self.addCleanup(resolver.stop)

        async with NativeLease(self.tools) as lease:
            resolved = await lease.dispatch(
                "/dns", {"name": "example.com", "type": "A"}
            )
            self.assertIn("response", resolved)
            modules = lease.root / "fixture_modules"
            modules.mkdir()
            (modules / "autohuntfixture.py").write_text(
                """from bbot.modules.base import BaseModule
class autohuntfixture(BaseModule):
    watched_events=['DNS_NAME']
    produced_events=['DNS_NAME']
    flags=['passive','safe','subdomain-enum']
    meta={'description':'Controlled fixture only','created_date':'2027-01-01','author':'AutoHunt'}
    async def handle_event(self,event):
        if str(event.data)=='example.com':
            response=await self.helpers.request("""
                + repr(self.url + "feed")
                + """)
            for name in response.json()['names']:
                await self.emit_event(name,'DNS_NAME',parent=event,context='Controlled fixture discovery')
"""
            )
            script = (
                """import asyncio,json,os,sys
sys.path.insert(0,"""
                + repr(
                    str(Path(__file__).resolve().parents[1] / "app/server/bugbounty")
                )
                + """)
from dns_bridge import install
install()
from bbot.scanner import Scanner
async def main():
 from bbot.core.helpers.dns.dns import Client
 print('DNS_BRIDGE_PROBE',await Client().resolve_full('example.com','A'),flush=True)
 scan=Scanner('example.com',modules=['autohuntfixture'],exclude_modules=['cloudcheck'],module_dirs=[sys.argv[1]],name='fixture',output_dir=os.environ['AUTOHUNT_NATIVE_WORKSPACE'],config={'home':os.environ['AUTOHUNT_NATIVE_WORKSPACE'],'dns':{'minimal':True},'web':{'http_proxy':os.environ['HTTPS_PROXY']},'deps':{'behavior':'disable'}})
 async for event in scan.async_start():print(json.dumps(event.json()),flush=True)
 print(json.dumps({'status':scan.status}),flush=True)
asyncio.run(main())"""
            )
            result = await lease.run(
                [bbot_python(), "-c", script, str(modules)],
                env=lease.bbot_environment(),
                timeout=60,
            )
        self.assertEqual(
            result["exit_code"],
            0,
            result["stderr"][-6500:] + "\n" + result["stdout"][-1000:],
        )
        self.assertIn(
            '"status": "FINISHED"', result["stdout"], result["stderr"][-6500:]
        )
        self.assertIn("api.example.com", result["stdout"], result["stderr"][-6500:])
        self.assertIn("FINISHED", result["stdout"])
        self.assertTrue(any("/feed" in r for r in self.received))
        self.assertGreaterEqual(len(result["evidence"]), 1)

    @unittest.skipUnless(shutil.which("bbot"), "BBOT is not installed")
    async def test_real_production_bbot_preset_initializes_without_scanning(self):
        import autohunt.app.server.bugbounty.bbot_runner as runner
        from autohunt.app.server.bugbounty.recon import bbot_python

        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [bbot_python(), str(Path(runner.__file__).resolve())],
                input_data={"roots": ["example.com"], "inspect_only": True},
                env=lease.bbot_environment(),
                timeout=30,
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"][-4000:])
        parsed = [
            json.loads(line)
            for line in result["stdout"].splitlines()
            if line.startswith("{")
        ]
        self.assertEqual(parsed[-1]["module_coverage"]["scan_status"], "INSPECTED")
        self.assertGreater(len(parsed[-1]["module_coverage"]["planned"]), 5)
