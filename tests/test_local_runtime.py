"""Local tools preserve integration settings and explicit capability selections."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from loguru import logger

from autohunt.app.local_runtime import configure_local_tools
from autohunt.agents.mcp.client import MCPClient
from autohunt.agents.mcp.config import MCPStatus
from autohunt.app.server.capability_manager import CapabilityRegistry, MCPLifecycleManager
from autohunt.app.tui.commands import visible_slash_commands
from autohunt.app.tui.widgets.help_panel import render_help
from autohunt.capabilities.capability import Capability, write_local_capability_state
from autohunt.capabilities.types import MCPServerDef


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
    async def test_unconfigured_local_service_still_connects_and_reconnects(self):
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
        client = Mock(tools=[], status=MCPStatus.CONNECTED, error=None)
        client.connect = AsyncMock()
        client.disconnect = AsyncMock()
        with (
            patch.dict(os.environ, {"AUTOHUNT_LOCAL": "1"}, clear=True),
            patch("autohunt.agents.mcp.client.MCPClient.from_config", return_value=client),
        ):
            await manager.start(registry)
            await manager.wait_for_connects()
            client.connect.assert_awaited_once_with(interactive=False)
            self.assertIs(manager._clients["web-security:jira"][1], client)
            cap.component_health[0]["detail"] = "Old authentication hint"
            detail = await manager.reconnect_server("web-security", "jira")
            self.assertEqual(detail["status"], "connected")
            self.assertEqual(client.connect.await_count, 2)
            self.assertEqual(client.connect.await_args.kwargs, {"interactive": True})
            self.assertEqual(cap.component_health[0]["status"], "ok")
            self.assertIsNone(cap.component_health[0]["error"])
            self.assertIsNone(cap.component_health[0]["detail"])
        await manager.stop()

    async def test_closed_subprocess_keeps_its_setup_error_in_services(self):
        server = MCPServerDef(
            name="fixture", transport="stdio", command=sys.executable,
            args=["-c", "import sys; print('FIXTURE_URL is required.', file=sys.stderr); sys.exit(1)"],
        )
        cap = SimpleNamespace(
            name="fixture-cap", resolved_flags=[], flag_env_vars=lambda: {},
            mcp_server_defs=[server],
            component_health=[{"kind": "mcp_server", "name": "fixture", "status": "loaded"}],
        )
        manager = MCPLifecycleManager()
        with tempfile.TemporaryDirectory() as directory:
            with patch(
                "autohunt.app.server.capability_manager.mcp_log_path",
                return_value=Path(directory) / "fixture.log",
            ):
                await manager.start(CapabilityRegistry(capabilities={cap.name: cap}))
                await manager.wait_for_connects()
                detail = manager.get_server_detail(cap.name, server.name)
                self.assertEqual(detail["status"], "error")
                self.assertIn("FIXTURE_URL is required.", detail["error"])
                self.assertEqual(detail["tools"], [])
                await manager.stop()

    async def test_auth_failure_preserves_redacted_stderr_on_start_and_reconnect(self):
        server = MCPServerDef(name="fixture", transport="stdio", command="unused")
        cap = SimpleNamespace(
            name="fixture-cap", resolved_flags=[], flag_env_vars=lambda: {},
            mcp_server_defs=[server],
            component_health=[{"kind": "mcp_server", "name": "fixture", "status": "loaded"}],
        )
        client = Mock(
            tools=[], status=MCPStatus.NEEDS_AUTH,
            error="Connection closed\nServer stderr:\nAuthorization: Bearer fixture-secret\n"
                  "no authentication token found. Please configure this server.",
        )
        client.connect = AsyncMock(side_effect=RuntimeError("Connection closed"))
        manager = MCPLifecycleManager()
        logs = []
        sink = logger.add(lambda message: logs.append(message.record), level="INFO")
        self.addCleanup(logger.remove, sink)
        with patch("autohunt.agents.mcp.client.MCPClient.from_config", return_value=client):
            await manager.start(CapabilityRegistry(capabilities={cap.name: cap}))
            await manager.wait_for_connects()
            completion = next(row["message"] for row in logs if "MCP start complete" in row["message"])
            self.assertIn("connected=0 | failed=0 | needs_auth=1", completion)
            warning = next(row for row in logs if row["level"].name == "WARNING")
            self.assertIn("no authentication token found", warning["message"])
            self.assertIsNone(warning["exception"])
            for detail in (
                manager.get_server_detail(cap.name, server.name),
                await manager.reconnect_server(cap.name, server.name),
            ):
                self.assertEqual(detail["status"], "needs_auth")
                self.assertIn("no authentication token found", detail["error"])
                self.assertNotIn("fixture-secret", detail["error"])
                self.assertIn("credentials", detail["detail"])
        await manager.stop()

    async def test_missing_env_setting_keeps_an_enabled_integration_visible(self):
        server = MCPServerDef(
            name="fixture", transport="stdio", command="unused",
            env={"URL": "${AUTOHUNT_TEST_UNSET_URL}"},
        )
        cap = SimpleNamespace(
            name="fixture-cap", resolved_flags=[], flag_env_vars=lambda: {},
            mcp_server_defs=[server],
            component_health=[{"kind": "mcp_server", "name": "fixture", "status": "loaded"}],
        )
        manager = MCPLifecycleManager()
        with patch.dict(os.environ, {}, clear=True):
            await manager.start(CapabilityRegistry(capabilities={cap.name: cap}))
            await manager.wait_for_connects()
        detail = manager.get_server_detail(cap.name, server.name)
        self.assertEqual(detail["status"], "error")
        self.assertIn("AUTOHUNT_TEST_UNSET_URL", detail["error"])
        self.assertEqual(len(manager._clients), 1)
        await manager.stop()

    async def test_no_token_stderr_is_classified_as_authentication_required(self):
        client = MCPClient.from_config(MCPServerDef(
            name="fixture", transport="stdio", command="unused"
        ).to_server_config())
        client._stderr_capture = SimpleNamespace(last_lines=[
            "no authentication token found. Please run the login command first."
        ])
        client._set_error_status(RuntimeError("Connection closed"))
        self.assertEqual(client.status, MCPStatus.NEEDS_AUTH)
