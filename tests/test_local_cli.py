"""Local CLI discovery must work without profiles, sockets, or cloud calls."""

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dreadnode.app.api.client import NotFoundError
from dreadnode.app.cli.args import PlatformArgs
from dreadnode.app.cli.local_backend import LocalApiClient, LocalOperationUnavailable
from dreadnode.app.cli.main import cli
from dreadnode.app.cli.shared import configured_dreadnode
from dreadnode.app.server.prompt import get_runtime_shell_prompt


class LocalCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.cwd = self.root / "project with spaces"
        self.cwd.mkdir()
        self.caps = self.root / "installed"
        self.cap = self.caps / "fixture-cap"
        self.cap.mkdir(parents=True)
        (self.cap / "capability.yaml").write_text(
            "schema: 1\nname: fixture-cap\nversion: 1.2.3\ndescription: A local needle\n"
        )
        (self.cap / "README.md").write_text("Local fixture documentation\n")
        (self.cap / "skills/ready").mkdir(parents=True)
        (self.cap / "skills/ready/SKILL.md").write_text(
            "---\nname: ready\ndescription: Local fixture\n---\nReady.\n"
        )
        env = patch.dict(
            os.environ,
            {
                "DREADNODE_LOCAL": "1",
                "HOME": str(self.root),
                "DREADNODE_CAPABILITY_DIRS": str(self.caps),
                "DREADNODE_PROJECT_ROOT": str(self.cwd),
                "AUTOHUNT_LOCAL_BASE_URL": "http://127.0.0.1:8080/v1",
                "OPENCODE_GO_ACCOUNTS": "",
            },
            clear=True,
        )
        env.start()
        self.addCleanup(env.stop)
        cwd = patch("pathlib.Path.cwd", return_value=self.cwd)
        cwd.start()
        self.addCleanup(cwd.stop)
        for target in (
            "httpx.Client",
            "socket.create_connection",
            "dreadnode.app.cli.args.UserConfig.read",
        ):
            block = patch(
                target, side_effect=AssertionError("Local CLI attempted network/profile access")
            )
            block.start()
            self.addCleanup(block.stop)
        get_runtime_shell_prompt.cache_clear()
        self.addCleanup(get_runtime_shell_prompt.cache_clear)

    def call_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            try:
                cli([*args])
            except SystemExit as exc:
                self.assertIn(exc.code, (None, 0), output.getvalue())
        return output.getvalue()

    def call_json(self, *args):
        return json.loads(self.call_cli(*args, "--json"))

    def artifact(self, collection, filename, name):
        path = self.cwd / collection / name
        path.mkdir(parents=True)
        (path / filename).write_text(f"name: {name}\nversion: 2.3.4\ndescription: Local artifact\n")
        return path

    def test_whoami_reports_local_identity_without_login(self):
        info = self.call_json("whoami")
        self.assertEqual(info["mode"], "local")
        self.assertFalse(info["platform_login_required"])
        self.assertEqual(info["working_directory"], str(self.cwd))

    def test_capability_info_reads_installed_manifest(self):
        info = self.call_json("capability", "info", "fixture-cap")
        self.assertEqual(info["version"], "1.2.3")
        self.assertEqual(info["available_versions"], ["1.2.3"])
        self.assertEqual(info["local_path"], str(self.cap))
        self.assertEqual(info["source"], "local")

    def test_metadata_discovery_does_not_execute_capability_code(self):
        marker = self.root / "executed"
        (self.cap / "tools").mkdir()
        (self.cap / "tools/tool.py").write_text(
            f"from pathlib import Path\nPath({str(marker)!r}).touch()\n"
        )
        self.call_json("capability", "info", "fixture-cap")
        self.assertFalse(marker.exists())

    def test_public_search_stays_local_and_limits_results(self):
        rows = self.call_json(
            "capability", "list", "--include-public", "--search", "needle", "--limit", "1"
        )
        self.assertEqual([row["name"] for row in rows], ["fixture-cap"])

    def test_empty_task_store_is_an_honest_empty_list(self):
        self.assertEqual(self.call_json("task", "list", "--include-public"), [])

    def test_artifact_lists_and_details_use_local_files(self):
        for command, folder, filename in (
            ("task", "tasks", "task.yaml"),
            ("dataset", "datasets", "dataset.yaml"),
            ("model", "models", "model.yaml"),
            ("task-set", "task_sets", "task-set.yaml"),
        ):
            with self.subTest(command=command):
                name = f"fixture-{command}"
                self.artifact(folder, filename, name)
                rows = self.call_json(command, "list", "--search", name)
                self.assertEqual([row["name"] for row in rows], [name])
                info = self.call_json(command, "info", name)
                self.assertEqual(info["name"], name)

    def test_version_mismatch_does_not_fall_back_to_cloud(self):
        api, profile = PlatformArgs(api_key="ignored", server="https://unused.invalid").connect()
        self.assertIsInstance(api, LocalApiClient)
        self.assertIsNone(profile.api_key)
        with self.assertRaises(NotFoundError):
            api.get_capability("local", "fixture-cap", "9.9.9")

    def test_readme_and_file_access_remain_inside_local_bundle(self):
        api = LocalApiClient()
        self.assertIn("Local fixture", api.get_capability_readme("local", "fixture-cap")["content"])
        self.assertEqual(
            api.get_capability_file("local", "fixture-cap", "1.2.3", "README.md"),
            b"Local fixture documentation\n",
        )
        with self.assertRaisesRegex(ValueError, "inside"):
            api.get_capability_file("local", "fixture-cap", "1.2.3", "../../outside")

    def test_artifact_named_readme_is_not_mistaken_for_a_route(self):
        self.artifact("tasks", "task.yaml", "readme")
        self.assertEqual(self.call_json("task", "info", "readme")["name"], "readme")

    def test_named_install_uses_existing_local_bundle(self):
        self.call_cli("capability", "install", "fixture-cap")
        self.assertTrue((self.root / ".dreadnode/capabilities/fixture-cap").is_symlink())

    def test_hosted_operation_explains_local_alternative_without_auth(self):
        api, _ = PlatformArgs().connect()
        with self.assertRaises(LocalOperationUnavailable) as error:
            api.request("POST", "/org/local/ws/local/runtimes")
        self.assertIn("dn serve", str(error.exception))
        self.assertNotIn("credentials", str(error.exception).lower())

    def test_sdk_factory_uses_local_storage_and_client(self):
        dn = configured_dreadnode(PlatformArgs())
        self.assertEqual(dn.server, "local")
        self.assertIsInstance(dn.api, LocalApiClient)
        self.assertIsNone(dn.storage.api)
        self.assertFalse(dn.can_sync)
        self.assertEqual(dn.api.get_capability("local", "fixture-cap")["version"], "1.2.3")

    def test_capability_build_stays_local(self):
        output = self.call_cli("capability", "push", str(self.cap), "--skip-upload")
        self.assertIn("Built", output)

    def test_login_is_a_local_noop_and_inference_validation_uses_configuration(self):
        self.call_cli("login")
        row = self.call_json("llm", "validate", "openai/NemoChonk-MXFP4-MOE")
        self.assertTrue(row["valid"])
        self.assertEqual(row["source"], "local_configuration")

    def test_local_agent_guidance_prefers_local_resources(self):
        prompt = get_runtime_shell_prompt()
        self.assertIn("AutoHunt local operation", prompt)
        self.assertIn("wait for that target", prompt)
        self.assertNotIn("dn login", prompt)
        self.assertNotIn("/environments", prompt)
