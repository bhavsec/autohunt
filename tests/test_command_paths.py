"""Exercise command paths without network calls or changes outside fixtures."""

import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from dreadnode.app.env import resolve_python_executable
from dreadnode.app.paths import resolve_local_path
from dreadnode.app.tui.command_dispatcher import CommandActions, CommandDispatcher
from dreadnode.app.tui.commands import SLASH_COMMANDS
from dreadnode.app.tui import update_check
from dreadnode.capabilities.loader import resolve_search_paths

ROOT = Path(__file__).resolve().parents[1]


class PathResolutionTests(unittest.TestCase):
    def test_relative_path_uses_explicit_working_directory(self):
        self.assertEqual(
            resolve_local_path("folder/file.txt", cwd="/tmp/project"),
            Path("/tmp/project/folder/file.txt"),
        )

    def test_absolute_path_ignores_working_directory(self):
        self.assertEqual(
            resolve_local_path("/tmp/file.txt", cwd="/other"), Path("/tmp/file.txt")
        )

    def test_home_expansion_applies_to_file_and_working_directory(self):
        with patch.dict(os.environ, {"HOME": "/tmp/example-home"}):
            self.assertEqual(
                resolve_local_path("~/report.md", cwd="/other"),
                Path("/tmp/example-home/report.md"),
            )
            self.assertEqual(
                resolve_local_path("report.md", cwd="~/work"),
                Path("/tmp/example-home/work/report.md"),
            )

    def test_symlink_is_retained_for_deletion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target"
            target.write_text("keep")
            link = root / "link"
            link.symlink_to(target)
            resolve_local_path("link", cwd=root).unlink()
            self.assertEqual(target.read_text(), "keep")

    def test_capability_paths_use_discovery_directory_and_expand_home(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            workspace = root / "work"
            workspace.mkdir()
            with patch.dict(
                os.environ,
                {
                    "HOME": str(root),
                    "DREADNODE_CAPABILITY_DIRS": "~/extra",
                    "DREADNODE_PROJECT_ROOT": "~/work",
                },
            ):
                paths = resolve_search_paths(
                    cwd=workspace,
                    user_dir=root / "user",
                    capability_dirs=["relative-caps"],
                )
            self.assertIn((workspace / "relative-caps").resolve(), paths)
            self.assertIn((root / "extra").resolve(), paths)


class FileToolPathTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.work = self.home / "work with spaces"
        self.work.mkdir()
        self.env = patch.dict(os.environ, {"HOME": str(self.home)})
        self.env.start()
        self.addCleanup(self.env.stop)

    async def test_read_write_and_edit_tools_accept_home_and_spaced_paths(self):
        from dreadnode.tools.read import read
        from dreadnode.tools.write import write
        from dreadnode.tools.editing import (
            edit_file,
            multiedit,
            insert_lines,
            delete_lines,
        )

        filename = "~/work with spaces/report file.txt"
        await write(filename, "alpha\nbeta\n")
        self.assertIn("alpha", await read(filename))
        await edit_file(filename, "alpha", "first")
        await multiedit(filename, [{"old_string": "beta", "new_string": "second"}])
        await insert_lines(filename, 2, "inserted")
        await delete_lines(filename, 2, 2)
        self.assertEqual((self.work / "report file.txt").read_text(), "first\nsecond\n")

    async def test_explicit_home_working_directory_controls_writes(self):
        from dreadnode.tools.write import write

        await write("subfolder/result.txt", "correct", cwd="~/work with spaces")
        self.assertEqual((self.work / "subfolder/result.txt").read_text(), "correct")

    async def test_search_tools_accept_home_paths_for_both_backends(self):
        (self.work / "sample file.txt").write_text("PATH_SENTINEL\n")
        for module_name, tool_name, arguments in [
            ("glob", "glob", {"pattern": "*.txt"}),
            ("grep", "grep", {"pattern": "PATH_SENTINEL"}),
            ("ls", "ls", {}),
        ]:
            module = importlib.import_module("dreadnode.tools." + module_name)
            tool = getattr(module, tool_name)
            for fallback in [False, True]:
                with self.subTest(tool=tool_name, fallback=fallback):
                    if fallback:
                        with patch.object(module, "find_rg", return_value=None):
                            result = await tool(path="~/work with spaces", **arguments)
                    else:
                        result = await tool(path="~/work with spaces", **arguments)
                    self.assertIn("sample file.txt", result)

    async def test_patch_move_and_delete_use_the_same_path_rules(self):
        from dreadnode.tools.apply_patch import apply_patch

        await apply_patch(
            "*** Begin Patch\n*** Add File: ~/work with spaces/first.txt\n+old\n*** End Patch"
        )
        await apply_patch(
            "*** Begin Patch\n*** Update File: ~/work with spaces/first.txt\n*** Move to: ~/work with spaces/moved.txt\n@@\n-old\n+new\n*** End Patch"
        )
        self.assertEqual((self.work / "moved.txt").read_text(), "new\n")
        self.assertFalse((self.work / "first.txt").exists())
        await apply_patch(
            "*** Begin Patch\n*** Delete File: ~/work with spaces/moved.txt\n*** End Patch"
        )
        self.assertFalse((self.work / "moved.txt").exists())

    async def test_shell_uses_expanded_working_directory(self):
        from dreadnode.tools.execute import bash

        output = await bash("pwd", cwd="~/work with spaces")
        self.assertEqual(Path(output.strip()).resolve(), self.work.resolve())

    async def test_tui_shell_api_uses_the_runtime_working_directory(self):
        from dreadnode.app.server.app import execute_shell

        state = Mock()
        state.ensure_working_directory.return_value = self.work
        with patch("dreadnode.app.server.app.get_state", return_value=state):
            response = await execute_shell(command="pwd")
            self.assertEqual(
                Path(json.loads(response.body)["stdout"].strip()).resolve(),
                self.work.resolve(),
            )
            response = await execute_shell(command="pwd", cwd="~/work with spaces")
            self.assertEqual(
                Path(json.loads(response.body)["stdout"].strip()).resolve(),
                self.work.resolve(),
            )

    async def test_python_uses_project_environment_and_keeps_workspace_imports(self):
        from dreadnode.tools.execute import python

        (self.work / "local_fixture.py").write_text("VALUE = 'WORKSPACE_IMPORT_OK'\n")
        with patch(
            "dreadnode.tools.execute.resolve_python_executable",
            return_value=sys.executable,
        ):
            result = await python(
                "import local_fixture; print(local_fixture.VALUE)",
                cwd="~/work with spaces",
            )
            self.assertIn("WORKSPACE_IMPORT_OK", result)
            result = await python(
                "from packaging.version import Version; print(Version('1.2.3'))",
                cwd=str(ROOT),
            )
            self.assertIn("1.2.3", result)

    async def test_report_source_uses_expanded_home_path(self):
        from dreadnode.tools.report import report

        source = self.work / "report.md"
        source.write_text("# Report body")
        instance = Mock()
        instance.cache = self.home
        instance.storage.reports_path = self.home / "reports"
        with (
            patch("dreadnode._get_default_instance", return_value=instance),
            patch("dreadnode.tools.report.write_timestamped") as write,
        ):
            write.return_value = self.home / "reports" / "saved.md"
            report(source_path="~/work with spaces/report.md")
            self.assertEqual(write.call_args.args[2], "# Report body")


class InterpreterPathTests(unittest.TestCase):
    def test_active_environment_wins_over_other_sdk_installations(self):
        with (
            patch(
                "dreadnode.app.env._get_venv_python",
                return_value="/project/.venv/bin/python3",
            ),
            patch(
                "dreadnode.app.env._get_dreadnode_installation_python",
                return_value="/unrelated/python",
            ) as other,
            patch(
                "dreadnode.app.env._validate_python_has_dreadnode", return_value=True
            ),
        ):
            self.assertEqual(resolve_python_executable(), "/project/.venv/bin/python3")
            other.assert_not_called()

    def test_update_targets_the_running_environment(self):
        python = Path("/project/.venv/bin/python")
        with (
            patch.object(update_check, "_running_venv_python", return_value=python),
            patch.object(update_check, "_is_managed_by_uv_tool", return_value=False),
            patch.object(update_check, "_is_managed_by_pipx", return_value=False),
            patch.object(
                update_check.shutil,
                "which",
                side_effect=lambda name: "/tools/uv" if name == "uv" else None,
            ),
        ):
            self.assertEqual(
                update_check.detect_upgrade_command(),
                [
                    "/tools/uv",
                    "pip",
                    "install",
                    "--python",
                    str(python),
                    "--upgrade",
                    "dreadnode",
                ],
            )

    def test_update_does_not_choose_a_foreign_dn_on_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            current = root / "current" / "bin"
            foreign = root / "other" / "bin"
            current.mkdir(parents=True)
            foreign.mkdir(parents=True)
            (foreign / "dn").touch()
            with (
                patch.object(update_check.sys, "prefix", str(current.parent)),
                patch.object(update_check.sys, "executable", str(current / "python")),
                patch.object(
                    update_check.shutil, "which", return_value=str(foreign / "dn")
                ),
            ):
                self.assertEqual(update_check._running_exe_dir(), current)

    def test_managed_launcher_symlink_still_identifies_its_own_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            current = root / "environment" / "bin"
            public = root / "public-bin"
            current.mkdir(parents=True)
            public.mkdir()
            (current / "dn").touch()
            (public / "dn").symlink_to(current / "dn")
            with (
                patch.object(update_check.sys, "prefix", str(current.parent)),
                patch.object(
                    update_check.shutil, "which", return_value=str(public / "dn")
                ),
            ):
                self.assertEqual(update_check._running_exe_dir(), public.resolve())

    def test_upgrade_verification_uses_the_updated_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "dn").touch()
            with (
                patch.object(
                    update_check, "_running_venv_python", return_value=root / "python"
                ),
                patch.object(
                    update_check.shutil, "which", return_value="/unrelated/dn"
                ),
                patch.object(
                    update_check.subprocess,
                    "run",
                    return_value=Mock(returncode=0, stdout="2.0.53\n"),
                ) as run,
            ):
                self.assertEqual(update_check.verify_upgrade("2.0.53"), "2.0.53")
            self.assertEqual(run.call_args.args[0], [str(root / "dn"), "--version"])


class SlashCommandRouteTests(unittest.TestCase):
    def test_every_registered_slash_command_has_a_route(self):
        examples = {
            "agent": "default",
            "model": "openai/local",
            "pull": "capability://local/demo@1.0.0",
            "thinking": "off",
            "transcript": "compact",
            "auto": "1",
            "policy": "interactive",
            "background": "hello",
            "bg": "hello",
            "rename": "test",
            "export": '"~/reports/file with spaces.md"',
        }
        for command in SLASH_COMMANDS:
            with self.subTest(command=command.name):
                actions = Mock(spec=CommandActions)
                actions.authenticated.return_value = True
                actions.local_runtime_ready.return_value = True
                actions.current_model.return_value = "openai/local"
                actions.model_variants.return_value = {}
                actions.skill_names.return_value = set()
                dispatcher = CommandDispatcher(actions=actions)
                dispatcher.handle_command(
                    command.name + " " + examples.get(command.name[1:], "")
                )
                self.assertTrue(actions.mock_calls)
                for call in actions.flash.call_args_list:
                    self.assertNotIn("Unknown command:", call.args[0])

    def test_export_preserves_quoted_filename(self):
        actions = Mock(spec=CommandActions)
        actions.authenticated.return_value = True
        CommandDispatcher(actions=actions).handle_command(
            '/export "~/reports/my transcript.md"'
        )
        actions.export_session.assert_called_once_with("~/reports/my transcript.md")

    def test_export_rejects_malformed_or_multiple_paths(self):
        for command in ['/export "unfinished', "/export first.md second.md"]:
            with self.subTest(command=command):
                actions = Mock(spec=CommandActions)
                actions.authenticated.return_value = True
                CommandDispatcher(actions=actions).handle_command(command)
                actions.export_session.assert_not_called()
                actions.flash.assert_called_once()


class LaunchPathTests(unittest.TestCase):
    def test_launcher_runs_from_another_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [str(ROOT / "run-local-model"), "--version"],
                cwd=directory,
                text=True,
                capture_output=True,
                check=True,
                timeout=30,
            )
        self.assertRegex(result.stdout.strip(), r"^\d+\.\d+\.\d+")

    def test_runtime_spawn_uses_current_python_and_literal_arguments(self):
        from dreadnode.app.client.managed_client import ManagedRuntimeClient

        client = ManagedRuntimeClient(capability_dirs=[str(ROOT / "capabilities")])
        client._platform_server = "https://example.invalid/path with spaces"
        client._platform_api_key = "fixture key with spaces"
        try:
            with (
                patch(
                    "dreadnode.app.client.managed_client.resolve_python_executable",
                    return_value="/project with spaces/.venv/bin/python",
                ),
                patch("dreadnode.app.client.managed_client.subprocess.Popen") as spawn,
            ):
                client._spawn_local_server()
            command = spawn.call_args.args[0]
            self.assertEqual(
                command[:5],
                [
                    "/project with spaces/.venv/bin/python",
                    "-P",
                    "-m",
                    "dreadnode",
                    "serve",
                ],
            )
            self.assertEqual(
                command[command.index("--platform-server") + 1], client._platform_server
            )
            self.assertEqual(
                command[command.index("--api-key") + 1], client._platform_api_key
            )
            self.assertEqual(
                spawn.call_args.kwargs["env"]["DREADNODE_CAPABILITY_DIRS"].split(
                    os.pathsep
                )[0],
                str(ROOT / "capabilities"),
            )
        finally:
            if client._owned_log_file:
                name = client._owned_log_file.name
                client._owned_log_file.close()
                Path(name).unlink(missing_ok=True)

    def test_manifest_owned_script_paths_exist(self):
        import yaml

        count = 0
        for manifest in (ROOT / "capabilities").glob("*/capability.yaml"):
            data = yaml.safe_load(manifest.read_text())

            def inspect(value):
                nonlocal count
                if isinstance(value, dict):
                    for child in value.values():
                        inspect(child)
                elif isinstance(value, list):
                    for child in value:
                        inspect(child)
                elif isinstance(value, str):
                    for suffix in re.findall(
                        r"\$\{CAPABILITY_ROOT\}(/[\w./-]+)", value
                    ):
                        path = manifest.parent / suffix.lstrip("/")
                        count += 1
                        self.assertTrue(path.exists(), str(path))

            inspect(data)
        self.assertGreater(count, 20)


if __name__ == "__main__":
    unittest.main()
