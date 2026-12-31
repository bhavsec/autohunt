"""Local prerequisites should be explicit and disabled components should stay idle."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from dreadnode.app.local_runtime import configure_local_tools, local_mcp_gate_reason
from dreadnode.app.server.capability_manager import CapabilityRegistry, MCPLifecycleManager
from dreadnode.app.tui.commands import visible_slash_commands
from dreadnode.app.tui.widgets.help_panel import render_help
from dreadnode.capabilities.capability import Capability, write_local_capability_state
from dreadnode.capabilities.types import MCPServerDef


class LocalRuntimeTests(unittest.TestCase):
    def test_local_help_and_command_menu_exclude_cloud_navigation(self):
        commands = {c.name for c in visible_slash_commands(local_only=True)}
        self.assertTrue({"/agents", "/model", "/mcp", "/capabilities"} <= commands)
        self.assertTrue({"/login", "/runtimes", "/workspace", "/update"}.isdisjoint(commands))
        text = render_help(local_only=True).plain
        self.assertNotIn("Ctrl+R", text)
        self.assertNotIn("/login", text)
        self.assertNotIn("Credits and pricing", text)

    def test_user_tool_directories_and_java_are_available_before_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            java = home / ".local/share/autohunt/tools/java"
            (java / "bin").mkdir(parents=True)
            (java / "bin/java").touch()
            (home / ".pdtm/go/bin").mkdir(parents=True)
            with patch.dict(os.environ, {"HOME": directory, "PATH": "/usr/bin"}, clear=True):
                configure_local_tools()
                configure_local_tools()
                self.assertEqual(os.environ["JAVA_HOME"], str(java))
                paths = os.environ["PATH"].split(os.pathsep)
                self.assertEqual(paths[0], str(java / "bin"))
                self.assertIn(str(home / ".pdtm/go/bin"), paths)
                self.assertEqual(len(paths), len(set(paths)))

    def test_disabled_capability_does_not_execute_its_preflight(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            caps = root / "caps"
            cap = caps / "fixture-cap"
            (cap / "skills/example").mkdir(parents=True)
            (cap / "skills/example/SKILL.md").write_text(
                "---\nname: example\ndescription: Test fixture\n---\nHello.\n"
            )
            marker = root / "check-ran"
            (cap / "capability.yaml").write_text(
                "schema: 1\nname: fixture-cap\nversion: 1.0.0\ndescription: Test fixture\n"
                f"checks:\n  - name: marker\n    command: touch '{marker}'\n"
            )
            state_path = root / "state.json"
            storage = SimpleNamespace(
                local_capability_state_path=state_path, capabilities_path=caps
            )
            write_local_capability_state(state_path, {"fixture-cap": False})
            result = Capability.discover(cwd=root, storage=storage)
            self.assertFalse(result.failures)
            self.assertIn("fixture-cap", result.disabled)
            self.assertFalse(marker.exists())
            write_local_capability_state(state_path, {"fixture-cap": True})
            Capability.discover(cwd=root, storage=storage)
            self.assertTrue(marker.exists())


class OptionalMCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_unconfigured_local_service_is_gated_on_start_and_reconnect(self):
        server = MCPServerDef(name="jira", transport="stdio", command="uv")
        cap = SimpleNamespace(
            name="web-security",
            resolved_flags=[],
            flag_env_vars=lambda: {},
            mcp_server_defs=[server],
            component_health=[{"kind": "mcp_server", "name": "jira", "status": "loaded"}],
        )
        manager = MCPLifecycleManager()
        registry = CapabilityRegistry(capabilities={"web-security": cap})
        with patch.dict(os.environ, {"DREADNODE_LOCAL": "1"}, clear=True):
            await manager.start(registry)
            await manager.wait_for_connects()
            self.assertIsNone(manager._clients["web-security:jira"][1])
            detail = await manager.reconnect_server("web-security", "jira")
            self.assertTrue(detail["gated_off"])
            self.assertEqual(cap.component_health[0]["status"], "gated_off")
            self.assertIsNone(cap.component_health[0]["error"])
            self.assertIn("JIRA_BASE_URL", cap.component_health[0]["detail"])
        await manager.stop()

    async def test_credentials_enable_optional_connector_without_affecting_platform_mode(self):
        server = Mock(name="server")
        server.name = "github"
        with patch.dict(os.environ, {"DREADNODE_LOCAL": "1"}, clear=True):
            self.assertIn("GITHUB_TOKEN", local_mcp_gate_reason("web-security", server))
            os.environ["GITHUB_TOKEN"] = "fixture-only"
            self.assertIsNone(local_mcp_gate_reason("web-security", server))
            os.environ.pop("GITHUB_TOKEN")
            os.environ["DREADNODE_LOCAL"] = "0"
            self.assertIsNone(local_mcp_gate_reason("web-security", server))
