"""Program-wide boundaries and actual fenced subprocess/HTTP integration."""

import asyncio
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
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
from autohunt.app.server.bugbounty.tools import CampaignTools, record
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
        ) as execute:
            await run_program_recon(
                SimpleNamespace(session_id=self.sid), self.plan, self.store
            )
            await run_program_recon(
                SimpleNamespace(session_id=self.sid), self.plan, self.store
            )
            self.assertEqual(execute.call_count, 1)
            saved = self.store.jobs()[0]
            self.store.set_job(
                saved["id"],
                "completed",
                body={"adapter_version": 1, "saved_evidence": "retained"},
            )
            await run_program_recon(
                SimpleNamespace(session_id=self.sid), self.plan, self.store
            )
            self.assertEqual(execute.call_count, 2)
            self.assertTrue(
                any(e["kind"] == "recon.transport_recheck" for e in self.store.events())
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

    @unittest.skipUnless(shutil.which("bbot"), "BBOT is not installed")
    async def test_cloud_classifier_uses_real_signatures_without_raw_dns(self):
        from autohunt.app.server.bugbounty.recon import bbot_python

        signatures = {
            "FixtureCloud": {
                "name": "FixtureCloud",
                "tags": ["cloud"],
                "short_description": "Owned classifier fixture",
                "long_description": "Controlled signature for transport verification",
                "cidrs": ["127.0.0.0/8", "2001:db8::/32"],
                "domains": ["fixturecloud.example"],
                "asns": [],
                "org_ids": [],
                "regexes": {},
                "v2fly_company": "",
                "last_updated": 0,
            }
        }
        proof = self.tools.capture(
            json.dumps(signatures).encode(), kind="reference-data"
        )
        self.store.put("native_metadata", {"evidence": proof["id"]}, "cloudcheck")
        script = (
            "import asyncio,json,sys\nsys.path.insert(0,"
            + repr(str(Path(__file__).resolve().parents[1] / "app/server/bugbounty"))
            + ")\nfrom dns_bridge import install\ninstall()\n"
            "from bbot.core.helpers import helper\n"
            "async def main():\n"
            " c=helper._shared_cloudcheck(True)\n"
            " print(json.dumps({'domain':await c.lookup('A.FixtureCloud.Example.'),"
            "'ip':await c.lookup('127.0.0.1'),'ipv6':await c.lookup('2001:db8::1'),"
            "'outside_ip':await c.lookup('128.0.0.1'),"
            "'unmatched':await c.lookup('evilfixturecloud.example')}),flush=True)\n"
            "asyncio.run(main())\n"
        )
        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [bbot_python(), "-c", script], env=lease.bbot_environment(), timeout=20
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        payload = json.loads(result["stdout"].splitlines()[-1])
        self.assertEqual(payload["domain"][0]["name"], "FixtureCloud")
        self.assertEqual(payload["ip"][0]["name"], "FixtureCloud")
        self.assertEqual(payload["ipv6"][0]["name"], "FixtureCloud")
        self.assertEqual(payload["outside_ip"], [])
        self.assertEqual(payload["unmatched"], [])
        self.assertNotIn("Operation not permitted", result["stderr"])
        self.assertEqual(self.store.campaign()["requests"], 0)

    @unittest.skipUnless(shutil.which("bbot"), "BBOT is not installed")
    async def test_bbot_https_transport_keeps_tls_scheme_and_upstream_verification(
        self,
    ):
        import ipaddress
        import ssl
        from datetime import UTC, datetime, timedelta

        from autohunt.app.server.bugbounty.recon import bbot_python
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID

        root = Path(self.temp.name)
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name(
            [x509.NameAttribute(NameOID.COMMON_NAME, "AutoHunt loopback fixture")]
        )
        cert = (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(name)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.now(UTC) - timedelta(minutes=1))
            .not_valid_after(datetime.now(UTC) + timedelta(days=1))
            .add_extension(
                x509.SubjectAlternativeName(
                    [x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
                ),
                critical=False,
            )
            .add_extension(
                x509.BasicConstraints(ca=True, path_length=None), critical=True
            )
            .sign(key, hashes.SHA256())
        )
        (root / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        (root / "key.pem").write_bytes(
            key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(root / "cert.pem", root / "key.pem")

        async def serve(reader, writer):
            self.received.append((await reader.readuntil(b"\r\n\r\n")).decode("latin1"))
            writer.write(
                b"HTTP/1.1 200 OK\r\nContent-Length: 6\r\nConnection: close\r\n\r\nsecure"
            )
            await writer.drain()
            writer.close()

        server = await asyncio.start_server(serve, "127.0.0.1", 0, ssl=context)
        self.url = f"https://127.0.0.1:{server.sockets[0].getsockname()[1]}/"
        self.plan["target"]["identifier"] = self.url
        self.plan["snapshot"]["scope"] = [
            {"identifier": self.url, "in_scope": True, "asset_type": "url"}
        ]
        spawn = asyncio.create_subprocess_exec
        diagnostic = root / "transport.jsonl"
        addon = root / "transport.py"
        addon.write_text(
            "import json\nfrom pathlib import Path\ndef request(flow):\n Path("
            + repr(str(diagnostic))
            + ').open("a").write(json.dumps({"scheme":flow.request.scheme,"port":flow.request.port,"host":flow.request.host,"tls":flow.client_conn.tls,"server_address":flow.server_conn.address})+"\\n")\n'
        )

        async def trusted_fixture(*argv, **kwargs):
            if argv[0] == shutil.which("mitmdump"):
                argv = (
                    *argv,
                    "--set",
                    f"ssl_verify_upstream_trusted_ca={root / 'cert.pem'}",
                    "-s",
                    str(addon),
                )
            return await spawn(*argv, **kwargs)

        try:
            with patch("asyncio.create_subprocess_exec", side_effect=trusted_fixture):
                async with NativeLease(self.tools) as lease:
                    script = (
                        """import asyncio,os,json,sys
sys.path.insert(0,"""
                        + repr(
                            str(
                                Path(__file__).resolve().parents[1]
                                / "app/server/bugbounty"
                            )
                        )
                        + """)
from dns_bridge import install
install()
from bbot.scanner import Scanner
async def main():
 scan=Scanner(config={'home':os.environ['AUTOHUNT_NATIVE_WORKSPACE'],'web':{'http_proxy':os.environ['HTTPS_PROXY']}})
 response=await scan.helpers.request(sys.argv[1],raise_error=True,retries=0)
 print(json.dumps({'status':response.status_code,'body':response.text}),flush=True)
asyncio.run(main())
"""
                    )
                    result = await lease.run(
                        [bbot_python(), "-c", script, self.url],
                        env=lease.bbot_environment(),
                        timeout=20,
                    )
            self.assertEqual(result["exit_code"], 0, result["stderr"])
            self.assertIn(
                '"status": 200',
                result["stdout"],
                result["stderr"]
                + result["stdout"]
                + (diagnostic.read_text() if diagnostic.exists() else ""),
            )
            self.assertTrue(self.received)
            self.assertNotIn("x-autohunt-https", self.received[-1].lower())
            successful = len(self.received)
            async with NativeLease(self.tools) as untrusted:
                rejected = await untrusted.run(
                    [bbot_python(), "-c", script, self.url],
                    env=untrusted.bbot_environment(),
                    timeout=20,
                )
            self.assertIn(
                '"status": 502',
                rejected["stdout"],
                rejected["stderr"] + rejected["stdout"],
            )
            self.assertEqual(len(self.received), successful)
        finally:
            server.close()
            await server.wait_closed()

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

    async def test_native_injects_evidence_bound_lab_token_and_discards_inline_auth(
        self,
    ):
        self.plan["source"] = "bbctf"
        record(self.store, self.plan, "actor", {"id": "lab-user", "origin": self.url})
        execution = self.store.put("execution", {"state": "running"})
        proof = self.tools.capture(
            json.dumps(
                {"status": 200, "body": json.dumps({"token": "fixture-server-issued"})}
            ).encode(),
            url=self.url + "login",
            actor="lab-user",
            method="POST",
            execution=execution["id"],
        )
        self.store.put(
            "execution",
            {"state": "completed", "evidence": proof["id"]},
            execution["id"],
        )
        with patch("autohunt.app.server.bugbounty.engine.freshness", new=AsyncMock()):
            await self.tools.bounty_bind_auth("lab-user", proof["id"], ["token"])
        code = "import httpx,sys; print(httpx.get(sys.argv[1],headers={'Authorization':'Bearer unbound-input'}).status_code)"
        async with NativeLease(self.tools, actor="lab-user") as lease:
            result = await lease.run([sys.executable, "-c", code, self.url], timeout=30)
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertIn(
            "authorization: bearer fixture-server-issued", self.received[-1].lower()
        )
        self.assertNotIn("unbound-input", self.received[-1])
        async with NativeLease(self.tools) as lease:
            result = await lease.run([sys.executable, "-c", code, self.url], timeout=30)
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertNotIn("authorization:", self.received[-1].lower())
        await self.tools.close()

    async def test_native_children_do_not_receive_lab_management_token(self):
        async with NativeLease(self.tools) as lease:
            result = await lease.run(
                [
                    sys.executable,
                    "-c",
                    "import os; print('TOKEN_PRESENT',bool(os.environ.get('BBCTF_API_TOKEN')))",
                ],
                env={"BBCTF_API_TOKEN": "fixture-management-only-token"},
                timeout=10,
            )
        self.assertEqual(result["exit_code"], 0, result["stderr"])
        self.assertIn("TOKEN_PRESENT False", result["stdout"])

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

    async def test_large_reference_dataset_streams_once_and_remains_bounded(self):
        import httpx

        payload = {"fixture": "x" * (3 * 1024 * 1024)}
        count = []

        def respond(request):
            count.append(request.url.host)
            return httpx.Response(200, json=payload)

        client_type = httpx.AsyncClient
        with patch(
            "httpx.AsyncClient",
            side_effect=lambda **kwargs: client_type(
                transport=httpx.MockTransport(respond), **kwargs
            ),
        ):
            lease = NativeLease(self.tools)
            first = await lease.dispatch("/asset", {"name": "cloudcheck"})
            second = await lease.dispatch("/asset", {"name": "cloudcheck"})
        self.assertEqual(first["body"], payload)
        self.assertEqual(second, first)
        self.assertEqual(count, ["raw.githubusercontent.com"])
        self.store.put("native_metadata", {"evidence": "invalid"}, "cloudcheck")
        with (
            patch(
                "httpx.AsyncClient",
                side_effect=lambda **kwargs: client_type(
                    transport=httpx.MockTransport(respond), **kwargs
                ),
            ),
            patch("autohunt.app.server.bugbounty.native.REFERENCE_MAX_BYTES", 1024),
        ):
            with self.assertRaisesRegex(ValueError, "allowance"):
                await NativeLease(self.tools).dispatch("/asset", {"name": "cloudcheck"})

    async def test_streamed_native_lines_are_delivered_before_process_exit(self):
        lines = []
        async with NativeLease(self.tools) as lease:

            async def observed(line):
                if line == b"first":
                    self.assertIsNone(lease.process.returncode)
                lines.append(line)

            result = await lease.run(
                [
                    sys.executable,
                    "-P",
                    "-c",
                    'import time;print("first",flush=True);time.sleep(.5);print("second",flush=True)',
                ],
                timeout=5,
                on_stdout_line=observed,
            )
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(lines, [b"first", b"second"])

    async def test_bbot_private_github_key_overlay_preserves_original_configuration(
        self,
    ):
        import yaml

        home = Path(self.temp.name) / "home"
        config = home / ".config/bbot"
        config.mkdir(parents=True)
        original = "modules:\n  github_org:\n    api_key: fixture-stale\n  other:\n    api_key: fixture-unrelated\n"
        (config / "secrets.yml").write_text(original)
        lease = NativeLease(self.tools)
        with (
            patch("autohunt.app.server.bugbounty.native.Path.home", return_value=home),
            patch.dict("os.environ", {"GH_TOKEN": "fixture-current"}),
        ):
            lease.bbot_environment(local_github=True)
        result = yaml.safe_load((lease.root / "bbot-config/secrets.yml").read_text())
        self.assertEqual(result["modules"]["github_org"]["api_key"], "fixture-current")
        self.assertEqual(
            result["modules"]["github_codesearch"]["api_key"], "fixture-current"
        )
        self.assertEqual(result["modules"]["other"]["api_key"], "fixture-unrelated")
        self.assertEqual((config / "secrets.yml").read_text(), original)

    async def test_dns_for_nonpermitted_discoveries_is_deferred_without_a_network_attempt(
        self,
    ):
        self.plan["scope_mode"] = "program"
        self.plan["snapshot"]["scope"] = [
            {
                "identifier": "https://www.example.com/",
                "asset_type": "url",
                "in_scope": True,
            }
        ]
        lease = NativeLease(self.tools, metadata_roots=["example.com"])
        with patch("dns.asyncresolver.resolve") as resolver:
            result = await lease.dispatch(
                "/dns", {"name": "outside.example.com", "type": "A"}
            )
        self.assertIn("deferred", result["error"])
        resolver.assert_not_called()
        self.assertEqual(self.store.campaign()["requests"], 0)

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
        observations = self.store.records("discovery_observation")
        self.assertEqual(len(observations), 4)
        self.assertEqual(
            next(row for row in observations if row["value"] == "outside.test")[
                "authorization"
            ],
            "outside-scope",
        )
        ingest_events(
            self.tools,
            json.dumps({"type": "DNS_NAME_UNRESOLVED", "data": "ghost.example.com"}),
            [proof["id"]],
        )
        unresolved = next(
            row
            for row in self.store.records("discovery_observation")
            if row["value"] == "ghost.example.com"
        )
        self.assertEqual(unresolved["resolution"], "unresolved")
        self.assertEqual(len(self.store.records("asset")), 1)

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
        signature = self.tools.capture(
            json.dumps(
                {
                    "FixtureCloud": {
                        "name": "FixtureCloud",
                        "tags": ["cloud"],
                        "domains": ["example.com"],
                        "cidrs": ["127.0.0.0/8"],
                    }
                }
            ).encode(),
            kind="reference-data",
        )
        self.store.put("native_metadata", {"evidence": signature["id"]}, "cloudcheck")

        async def fixture_dns(name, kind, **kwargs):
            if name == "timeout.example.com":
                raise __import__("dns.exception", fromlist=["Timeout"]).Timeout()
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
            (
                modules / "autohuntskip.py"
            ).write_text("""from bbot.modules.base import BaseModule
from bbot.core.config.models import BaseModuleConfig, Field
class autohuntskip(BaseModule):
 watched_events=['DNS_NAME']
 produced_events=[]
 flags=['passive','safe']
 class Config(BaseModuleConfig):
  api_key: str = Field('',description='Fixture key',sensitive=True)
 meta={'description':'Controlled skip fixture','created_date':'2027-01-01','author':'AutoHunt'}
 async def setup(self):return None,'Fixture key '+self.config.get('api_key','')+' is unconfigured'
""")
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
 scan=Scanner('example.com',modules=['autohuntfixture','autohuntskip'],module_dirs=[sys.argv[1]],name='fixture',output_dir=os.environ['AUTOHUNT_NATIVE_WORKSPACE'],config={'home':os.environ['AUTOHUNT_NATIVE_WORKSPACE'],'dns':{'minimal':True},'web':{'http_proxy':os.environ['HTTPS_PROXY']},'deps':{'behavior':'disable'},'modules':{'autohuntskip':{'api_key':'fixture-secret-token'}}})
 from bbot_audit import install_audit
 install_audit(scan,lambda row:print(json.dumps(row),flush=True))
 refused=await scan.helpers.dns.resolve_multi_full('outside.test',['A'])
 print('DNS_POLICY_DEFERRED',len(scan.helpers.dns._errors),refused['A'].error,flush=True)
 await scan.helpers.dns.resolve_multi_full('timeout.example.com',['A'])
 print('DNS_REAL_ERROR_COUNTED',sum(scan.helpers.dns._errors.values())>0,flush=True)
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
        self.assertIn('"fixturecloud"', result["stdout"])
        self.assertNotIn("Error running cloudcheck", result["stderr"])
        self.assertIn("DNS_POLICY_DEFERRED 0 DNS resolution deferred", result["stdout"])
        self.assertIn("DNS_REAL_ERROR_COUNTED True", result["stdout"])
        self.assertIn("FINISHED", result["stdout"])
        self.assertTrue(any("/feed" in r for r in self.received))
        self.assertGreaterEqual(len(result["evidence"]), 1)
        setup = [
            json.loads(line)["module_setup"]
            for line in result["stdout"].splitlines()
            if line.startswith('{"module_setup"')
        ]
        skipped = next(row for row in setup if row["name"] == "autohuntskip")
        self.assertEqual(skipped["status"], "needs-configuration")
        self.assertIn("[redacted]", skipped["reason"])
        self.assertNotIn("fixture-secret-token", skipped["reason"])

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
