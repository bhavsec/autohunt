"""Owned loopback/mock contracts for fresh-evidence lab evaluation scoring."""

import asyncio
import importlib.util
import json
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import httpx
from autohunt.app.server import ctf
from autohunt.app.server.bugbounty import engine
from autohunt.app.server.bugbounty.store import Start, Store
from autohunt.app.server.bugbounty.tools import CampaignTools, record
from test_bugbounty import synthetic


class LabContracts(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.sid = str(uuid4())
        self.url = "https://owned.ctfbox.net/"
        self.flag = "BBCTF{" + "a" * 32 + "}"
        self.plan = synthetic(self.sid)
        self.plan.update(source="bbctf", scope_mode="program")
        self.plan["snapshot"]["scope"] = [
            {"identifier": self.url, "in_scope": True, "asset_type": "url"}
        ]
        self.plan["target"] = self.plan["snapshot"]["scope"][0]
        self.plan["ctf"] = {
            "lab": "ferrymoor",
            "instance_id": "owned-instance",
            "urls": [self.url],
            "challenge_id": 17,
            "benchmark": "fixture",
        }
        self.store = Store(Path(self.temp.name) / self.sid, self.sid)
        self.store.update(
            status="running",
            model="fixture",
            config=Start(reviewed=True, allow_mutations=True).model_dump(),
            requests=0,
            steps=0,
            ctf={"lab": "ferrymoor"},
            started_at="2027-01-01T00:00:00+00:00",
            active_seconds=0,
            resumed_at=None,
        )
        self.store.put("actor", {"role": "unauthenticated"}, "anonymous")
        record(self.store, self.plan, "asset", {"url": self.url})
        self.job = self.store.job("ctf")
        self.job["child"] = self.sid
        self.tools = CampaignTools(self.store, self.plan, self.job)
        self.calls = []
        self.answer = {
            "success": True,
            "data": {"status": "correct", "flag_no": 1, "message": "Flag 1 accepted"},
        }

        def respond(request):
            self.calls.append(request)
            self.assertEqual(
                request.headers.get("authorization"), "Token fixture-private-token"
            )
            self.assertEqual(request.headers["content-type"], "application/json")
            if request.url.path.endswith("/status"):
                return httpx.Response(200, json=self.status())
            return httpx.Response(200, json=self.answer)

        self.client = ctf.Client(
            "fixture-private-token", transport=httpx.MockTransport(respond)
        )

    def status(self):
        return {
            "now": time.time(),
            "instance": {
                "id": "owned-instance",
                "slug": "ferrymoor",
                "state": "running",
                "url": self.url,
                "hosts": [],
                "expires_at": time.time() + 5400,
                "can_extend": False,
            },
        }

    async def asyncTearDown(self):
        await self.client.close()
        await self.tools.close()
        self.temp.cleanup()

    def proof(self, candidate=None, *, url=None, execution=True):
        identity = "fixture-execution-" + uuid4().hex
        proof = self.tools.capture(
            json.dumps({"body": candidate or self.flag}).encode(),
            url=url or self.url,
            kind="http",
            execution=identity if execution else "",
            method="GET",
        )
        if execution:
            self.store.put(
                "execution",
                {"state": "completed", "evidence": proof["id"], "url": url or self.url},
                identity,
            )
        return proof

    async def test_management_client_authentication_is_json_and_has_no_answer_endpoint(
        self,
    ):
        await self.client.call("/plugins/bbctf/api/status")
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            await self.client.call("/api/v1/solutions/1")
        self.assertEqual(len(self.calls), 1)

    async def test_only_fresh_target_proof_and_platform_acceptance_count(self):
        self.assertEqual(ctf.progress(self.store)["verified"], 0)
        proof = self.proof()
        result = await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertTrue(result["verified"])
        self.assertEqual(result["slot"], 1)
        self.assertEqual(ctf.progress(self.store)["verified"], 1)
        self.assertNotIn(self.flag, json.dumps(self.store.records("ctf_flag")))
        duplicate = await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertTrue(duplicate["duplicate"])
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(len(self.store.records("ctf_flag")), 1)

    async def test_prior_account_acceptance_requires_new_evidence_and_known_slot(self):
        self.answer["data"].update(status="already_solved")
        proof = self.proof()
        with self.assertRaisesRegex(ValueError, "Fresh target"):
            await ctf.submit(self.tools, self.flag, [], self.client)
        self.assertFalse(self.calls)
        result = await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertTrue(result["verified"])
        self.assertFalse(result["progress"]["baseline_flags_counted"])

    async def test_unknown_duplicate_slot_cannot_inflate_score(self):
        self.answer["data"] = {"status": "already_solved", "message": "Already solved"}
        proof = self.proof()
        with self.assertRaisesRegex(ValueError, "did not identify"):
            await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertEqual(ctf.progress(self.store)["verified"], 0)

    async def test_rejected_candidate_generated_output_and_off_instance_proof_do_not_count(
        self,
    ):
        for proof in (
            self.proof(execution=False),
            self.proof(url="https://other.ctfbox.net/"),
            self.proof(candidate="no flag in this response"),
        ):
            with self.assertRaises(ValueError):
                await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertFalse(self.calls)
        self.answer["data"] = {"status": "incorrect", "message": "Not a flag"}
        proof = self.proof()
        result = await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertFalse(result["verified"])
        self.assertFalse(self.store.records("ctf_flag"))

    async def test_scoring_is_not_agent_writable_and_completion_needs_four_verified_flags(
        self,
    ):
        with self.assertRaisesRegex(ValueError, "not writable"):
            await self.tools.bounty_record("ctf_flag", {"slot": 1, "verified": True})
        with self.assertRaisesRegex(ValueError, "four current-run"):
            await self.tools.bounty_finish("completed", "I found everything")
        names = {tool.name for tool in self.tools.tools()}
        self.assertIn("bounty_submit_flag", names)
        self.assertNotIn("bounty_knowledge", names)
        self.assertIn("ctf", await self.tools.bounty_state())

    async def test_changed_instance_revokes_target_authority(self):
        state = self.status()
        state["instance"]["id"] = "new-owner-instance"
        with patch.object(self.client, "call", AsyncMock(return_value=state)):
            with self.assertRaises(engine.PolicyBlocked):
                await ctf.validate_instance(self.plan, self.client)

    async def test_candidate_in_request_body_alone_is_not_discovery_evidence(self):
        payload = {"body": "no response flag", "request_body": self.flag}
        proof = self.tools.capture(
            json.dumps(payload).encode(),
            url=self.url,
            kind="http",
            execution="request-only",
            method="POST",
        )
        self.store.put(
            "execution",
            {"state": "completed", "evidence": proof["id"], "url": self.url},
            "request-only",
        )
        with self.assertRaisesRegex(ValueError, "absent"):
            await ctf.submit(self.tools, self.flag, [proof["id"]], self.client)
        self.assertFalse(self.calls)

    async def test_maintenance_extends_only_eligible_lease_and_keeps_target_credentials_separate(
        self,
    ):
        state = self.status()
        state["instance"].update(can_extend=True, expires_at=time.time() + 100)
        management = AsyncMock()
        management.call.return_value = state
        management.close = AsyncMock()
        touch = AsyncMock(return_value={"status": 200})
        with (
            patch.object(ctf, "Client", return_value=management),
            patch.object(CampaignTools, "bounty_http", touch),
            patch.object(asyncio, "sleep", side_effect=asyncio.CancelledError),
        ):
            with self.assertRaises(asyncio.CancelledError):
                await ctf.maintain(self.plan, self.store)
        self.assertIn(
            (("/plugins/bbctf/api/extend", "POST"), {}), management.call.call_args_list
        )
        touch.assert_awaited_once_with(self.url)
        management.close.assert_awaited_once()

    async def test_only_published_instance_hosts_are_admitted(self):
        valid = self.status()["instance"]
        self.assertEqual(ctf.instance_urls(valid), [self.url])
        for url in (
            "https://ctf.blackboxarena.ai/",
            "http://owned.ctfbox.net/",
            "https://other.example/",
        ):
            with self.assertRaises(ValueError):
                ctf.instance_urls({**valid, "url": url})
        with self.assertRaises(ValueError):
            ctf.instance_urls({**valid, "hosts": ["unrelated.example"]})

    def credential_source(self):
        path = (
            Path(__file__).resolve().parents[1]
            / "capabilities/web-security/tools/credential_store.py"
        )
        spec = importlib.util.spec_from_file_location("ctf_credential_fixture", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        source = module.CredentialStore()
        self.tools.registry = SimpleNamespace(
            capabilities={"web-security": SimpleNamespace(tools=source.get_tools())}
        )
        return source

    async def test_credential_formatter_survives_separate_tool_calls_and_new_children(
        self,
    ):
        from autohunt.app.server.bugbounty import credentials

        source = self.credential_source()
        stored = await credentials.call(
            self.tools,
            "web-security:store_credential",
            "store_credential",
            {
                "name": "owned-lab-user",
                "credential_type": "basic_auth",
                "credential_data": {
                    "username": "fixture-user",
                    "password": "fixture-password",
                },
            },
        )
        self.assertEqual(stored["exit_code"], 0)
        next_child = CampaignTools(
            self.store,
            self.plan,
            {**self.job, "child": str(uuid4())},
            self.tools.registry,
        )
        result = await credentials.call(
            next_child,
            "web-security:get_credential",
            "get_credential",
            {"name": "owned-lab-user", "format": "raw"},
        )
        self.assertIn("fixture-password", result["result"])
        self.assertFalse(source._store)
        vault = next(self.store.root.glob("credential-vault-*.json"))
        self.assertEqual(vault.stat().st_mode & 0o777, 0o600)
        self.assertEqual(len(self.store.records("ctf_flag")), 0)

    async def test_credential_vault_does_not_cross_actor_or_replay_boundaries(self):
        from autohunt.app.server.bugbounty import credentials

        self.credential_source()
        await credentials.call(
            self.tools,
            "web-security:store_credential",
            "store_credential",
            {
                "name": "first",
                "credential_type": "api_key",
                "credential_data": {"value": "fixture-private-value"},
            },
        )
        result = await credentials.call(
            self.tools,
            "web-security:get_credential",
            "get_credential",
            {"name": "first", "format": "raw", "__owned_actor": "another-owned-actor"},
        )
        self.assertNotIn("fixture-private-value", result["result"])

        self.assertEqual(result["exit_code"], 1)
        replay = CampaignTools(
            self.store,
            self.plan,
            {**self.job, "stage": "replay", "child": str(uuid4())},
            self.tools.registry,
        )
        result = await credentials.call(
            replay,
            "web-security:get_credential",
            "get_credential",
            {"name": "first", "format": "raw"},
        )
        self.assertEqual(result["exit_code"], 1)
        self.assertNotIn("fixture-private-value", result["result"])

    def login_proof(self, actor="lab-user", *, status=200, body=None):
        record(self.store, self.plan, "actor", {"origin": self.url, "id": actor})
        execution = self.store.put("execution", {"state": "running"})
        proof = self.tools.capture(
            json.dumps(
                {
                    "status": status,
                    "body": json.dumps(
                        body or {"data": {"access_token": "fixture-issued-token"}}
                    ),
                }
            ).encode(),
            url=self.url + "sessions",
            actor=actor,
            kind="http",
            execution=execution["id"],
            method="POST",
        )
        self.store.put(
            "execution",
            {"state": "completed", "evidence": proof["id"]},
            execution["id"],
        )
        return proof

    async def test_lab_token_binding_uses_same_actor_response_and_exact_origin(self):
        proof = self.login_proof()
        with patch.object(engine, "freshness", new=AsyncMock()):
            result = await self.tools.bounty_bind_auth(
                "lab-user", proof["id"], ["data", "access_token"]
            )
        self.assertTrue(result["bound"])
        self.assertNotIn("fixture-issued-token", json.dumps(result))
        self.assertEqual(
            self.tools.headers("lab-user", self.url),
            {"Authorization": "Bearer fixture-issued-token"},
        )
        self.assertEqual(
            self.tools.headers("lab-user", "https://unrelated.ctfbox.net/"), {}
        )
        self.assertEqual(self.tools.headers("anonymous", self.url), {})
        vault = next(self.store.root.glob("auth-binding-*.json"))
        self.assertEqual(vault.stat().st_mode & 0o777, 0o600)
        next_child = CampaignTools(
            self.store, self.plan, {**self.job, "child": str(uuid4())}
        )
        self.assertEqual(
            next_child.headers("lab-user", self.url),
            self.tools.headers("lab-user", self.url),
        )
        replay = CampaignTools(
            self.store,
            self.plan,
            {**self.job, "stage": "replay", "child": str(uuid4())},
        )
        self.assertEqual(replay.headers("lab-user", self.url), {})
        with self.assertRaises(ValueError):
            await replay.bounty_bind_auth(
                "lab-user", proof["id"], ["data", "access_token"]
            )

    async def test_lab_token_binding_is_not_forwarded_to_a_different_approved_origin(
        self,
    ):
        proof = self.login_proof()
        with patch.object(engine, "freshness", new=AsyncMock()):
            await self.tools.bounty_bind_auth(
                "lab-user", proof["id"], ["data", "access_token"]
            )
        other = "https://another-owned.ctfbox.net/"
        self.plan["snapshot"]["scope"].append(
            {"identifier": other, "in_scope": True, "asset_type": "url"}
        )
        seen = []

        def respond(request):
            seen.append(request)
            return (
                httpx.Response(302, headers={"Location": other})
                if request.url.host == "owned.ctfbox.net"
                else httpx.Response(200, text="fixture")
            )

        self.tools.clients["lab-user"] = httpx.AsyncClient(
            transport=httpx.MockTransport(respond)
        )
        self.tools.throttle = AsyncMock()
        result = await self.tools.bounty_http(self.url, actor="lab-user")
        self.assertEqual(result["status"], 200)
        self.assertEqual(
            seen[0].headers["Authorization"], "Bearer fixture-issued-token"
        )
        self.assertNotIn("Authorization", seen[1].headers)

    async def test_actor_metadata_updates_preserve_origin_and_bound_authentication(self):
        proof = self.login_proof()
        with patch.object(engine, "freshness", new=AsyncMock()):
            first = await self.tools.bounty_bind_auth("lab-user", proof["id"], ["data", "access_token"])
        self.assertFalse(first["replaced"])
        updated = await self.tools.bounty_record("actor", {"id": "lab-user", "description": "Owned fixture account"})
        self.assertEqual(updated["origin"], self.url)
        self.assertEqual(self.tools.headers("lab-user", self.url)["Authorization"], "Bearer fixture-issued-token")
        replacement = self.login_proof(body={"data": {"access_token": "fixture-replacement"}})
        with patch.object(engine, "freshness", new=AsyncMock()):
            result = await self.tools.bounty_bind_auth("lab-user", replacement["id"], ["data", "access_token"])
        self.assertTrue(result["replaced"])
        self.assertNotIn("fixture-replacement", json.dumps(result))
        self.assertEqual(self.tools.headers("lab-user", self.url)["Authorization"], "Bearer fixture-replacement")

    async def test_binding_diagnostics_identify_wrong_actor_and_origin_without_rebinding(self):
        proof = self.login_proof()
        record(self.store, self.plan, "actor", {"origin": self.url, "id": "other-user"})
        with self.assertRaisesRegex(ValueError, "belongs to actor 'lab-user', not 'other-user'"):
            await self.tools.bounty_bind_auth("other-user", proof["id"], ["data", "access_token"])
        with self.assertRaisesRegex(ValueError, "Record a named actor with id"):
            await self.tools.bounty_bind_auth("missing-user", proof["id"], ["data", "access_token"])
        other = "https://another-owned.ctfbox.net/"
        self.plan["snapshot"]["scope"].append({"identifier": other, "in_scope": True, "asset_type": "url"})
        record(self.store, self.plan, "actor", {"id": "lab-user", "origin": other})
        with self.assertRaisesRegex(ValueError, "origin does not match"):
            await self.tools.bounty_bind_auth("lab-user", proof["id"], ["data", "access_token"])
        self.assertFalse(list(self.store.root.glob("auth-binding-*.json")))

    async def test_actor_metadata_updates_preserve_operator_references_and_edit_policy(self):
        record(self.store, self.plan, "actor", {
            "id": "operator-user", "origin": self.url,
            "headers_env": {"Authorization": "FIXTURE_OPERATOR_TOKEN"},
            "fields_env": {"password": "FIXTURE_OPERATOR_PASSWORD"},
        })
        updated = record(self.store, self.plan, "actor", {"id": "operator-user", "description": "Updated label"})
        self.assertEqual(updated["origin"], self.url)
        self.assertEqual(updated["headers_env"], {"Authorization": "FIXTURE_OPERATOR_TOKEN"})
        with self.assertRaisesRegex(ValueError, "only be edited by the operator"):
            await self.tools.bounty_record("actor", {"id": "operator-user", "description": "Agent label"})
        other = "https://another-owned.ctfbox.net/"
        self.plan["snapshot"]["scope"].append({"identifier": other, "in_scope": True, "asset_type": "url"})
        moved = record(self.store, self.plan, "actor", {"id": "operator-user", "origin": other})
        self.assertFalse(moved.get("headers_env"))
        self.assertFalse(moved.get("fields_env"))
        self.assertEqual(self.tools.headers("operator-user", other), {})
        record(self.store, self.plan, "actor", {
            "id": "operator-user", "origin": self.url,
            "headers_env": {"Authorization": "FIXTURE_OPERATOR_TOKEN"},
        })
        cleared = record(self.store, self.plan, "actor", {"id": "operator-user", "headers_env": {}})
        self.assertEqual(cleared["headers_env"], {})
        self.assertEqual(cleared["origin"], self.url)

    async def test_lab_token_binding_rejects_foreign_actor_generated_fields_and_failed_login(
        self,
    ):
        proof = self.login_proof()
        record(self.store, self.plan, "actor", {"id": "unbound-user"})
        with self.assertRaisesRegex(ValueError, "no application origin"):
            await self.tools.bounty_bind_auth(
                "unbound-user", proof["id"], ["data", "access_token"]
            )
        record(self.store, self.plan, "actor", {"origin": self.url, "id": "other-user"})
        with self.assertRaisesRegex(ValueError, "actor"):
            await self.tools.bounty_bind_auth(
                "other-user", proof["id"], ["data", "access_token"]
            )
        with self.assertRaisesRegex(ValueError, "named"):
            await self.tools.bounty_bind_auth(
                "anonymous", proof["id"], ["data", "access_token"]
            )
        with self.assertRaisesRegex(ValueError, "token_path"):
            await self.tools.bounty_bind_auth(
                "lab-user", proof["id"], ["request_body", "token"]
            )
        failed = self.login_proof(status=401)
        with self.assertRaisesRegex(ValueError, "successful"):
            await self.tools.bounty_bind_auth(
                "lab-user", failed["id"], ["data", "access_token"]
            )
        with patch.object(
            engine,
            "freshness",
            new=AsyncMock(side_effect=engine.PolicyBlocked("expired")),
        ):
            with self.assertRaisesRegex(engine.PolicyBlocked, "expired"):
                await self.tools.bounty_bind_auth(
                    "lab-user", proof["id"], ["data", "access_token"]
                )
        self.assertFalse(list(self.store.root.glob("auth-binding-*.json")))

    async def test_lab_token_binding_does_not_change_bounty_credential_policy(self):
        proof = self.login_proof()
        self.tools.plan = {**self.plan, "source": "huntdeck"}
        with self.assertRaisesRegex(ValueError, "owned-lab"):
            await self.tools.bounty_bind_auth(
                "lab-user", proof["id"], ["data", "access_token"]
            )
        self.assertNotIn("bounty_bind_auth", [tool.name for tool in self.tools.tools()])

    async def test_controller_resume_preserves_score_session_and_usage_without_reprovisioning(
        self,
    ):
        root = Path(self.temp.name) / "evaluation"
        ctf.update(
            root,
            status="paused",
            baseline_solved=5,
            verified=2,
            expected=4,
            labs={"ferrymoor": {"verified": 2, "expected": 4, "session_id": self.sid}},
        )
        self.store.update(status="paused", steps=17, requests=30)
        session = SimpleNamespace(session_id=self.sid)
        management = AsyncMock()

        async def metadata(path, method="GET", body=None):
            if path == "/api/v1/challenges":
                return {"data": [{"name": "Ferrymoor", "slug": "ferrymoor", "id": 17}]}
            if path == "/plugins/bbctf/api/status":
                return self.status()
            if path == "/plugins/bbctf/api/stop":
                return {}
            self.fail(
                "Resume must not query prior answers or reprovision an active instance"
            )

        management.call.side_effect = metadata

        async def resume(session_id, action):
            self.assertEqual((session_id, action), (self.sid, "resume"))
            for slot in range(1, 5):
                self.store.put(
                    "ctf_flag",
                    {"slot": slot, "flag_sha256": "fixture-" + str(slot)},
                    str(slot),
                )
            self.store.update(status="completed")
            task = asyncio.create_task(asyncio.sleep(0))
            await task
            engine.TASKS[self.sid] = task

        try:
            with (
                patch.object(ctf, "Client", return_value=management),
                patch.object(
                    engine,
                    "session_store",
                    return_value=(session, self.plan, self.store),
                ),
                patch.object(engine, "control", side_effect=resume),
            ):
                await ctf.benchmark(root, ctf.Launch(all_labs=False), resume=True)
            result = json.loads((root / "benchmark.json").read_text())
            self.assertEqual(
                (result["status"], result["verified"], result["baseline_solved"]),
                ("completed", 4, 5),
            )
            self.assertEqual(result["labs"]["ferrymoor"]["session_id"], self.sid)
            self.assertEqual(
                (self.store.campaign()["steps"], self.store.campaign()["requests"]),
                (17, 30),
            )
        finally:
            engine.TASKS.pop(self.sid, None)


if __name__ == "__main__":
    unittest.main()
