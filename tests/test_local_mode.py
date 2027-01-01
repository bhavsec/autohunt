"""Local inference must work without turning platform authentication on."""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from autohunt.app.cli.args import PlatformArgs, TuiArgs
from autohunt.app.cli.main import create_app
from autohunt.app.config import UserConfig
from autohunt.app.local_model import DEFAULT_LOCAL_BASE_URL, configure_local_model
from autohunt.app.server.model_resolution import (
    build_turn_generator,
    resolve_turn_model_config,
    validate_model_environment,
)
from autohunt.app.tui.command_dispatcher import CommandDispatcher
from autohunt.app.tui.screens.auth import AuthModal
from autohunt.app.tui.widgets.composer import ComposerInput
from autohunt.capabilities.loader import (
    load_capabilities_from_search_paths,
    resolve_search_paths,
)


class LocalConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_local_runtime_ignores_saved_platform_credentials(self):
        os.environ.update(AUTOHUNT_LOCAL="1", AUTOHUNT_API_KEY="unused-platform-key")
        with patch.object(
            UserConfig, "read", side_effect=AssertionError("read platform profile")
        ):
            profile = PlatformArgs().resolve()
        self.assertIsNone(profile.api_key)
        self.assertIsNone(profile.organization)

    def test_normal_launch_keeps_platform_resolution(self):
        with patch.object(UserConfig, "read", return_value=UserConfig()) as read:
            profile = PlatformArgs(server="https://platform.example").resolve()
        read.assert_called_once()
        self.assertEqual(profile.url, "https://platform.example")

    def test_local_generator_uses_explicit_endpoint_and_placeholder_key(self):
        model = configure_local_model("NemoChonk-MXFP4-MOE")
        app = create_app(TuiArgs(local=True, model=model))
        config = resolve_turn_model_config(model, None, None)
        generator = build_turn_generator(config)
        self.assertTrue(app.local_mode)
        self.assertIsNone(app._current_profile)
        self.assertFalse(app.authenticated)
        self.assertEqual(generator.model, "openai/NemoChonk-MXFP4-MOE")
        self.assertEqual(generator.params.api_base, DEFAULT_LOCAL_BASE_URL)
        self.assertEqual(generator.api_key, "local")
        self.assertIsNone(validate_model_environment(config))

    def test_local_endpoint_override_applies_to_resumed_model(self):
        os.environ.update(
            AUTOHUNT_LOCAL="1", AUTOHUNT_LOCAL_BASE_URL="http://127.0.0.1:9000/v1/"
        )
        config = resolve_turn_model_config(None, "openai/another-model", None)
        generator = build_turn_generator(config)
        self.assertEqual(generator.model, "openai/another-model")
        self.assertEqual(generator.params.api_base, "http://127.0.0.1:9000/v1")

    def test_local_tui_can_attach_to_existing_runtime_without_platform_login(self):
        app = create_app(TuiArgs(local=True, runtime_server="http://127.0.0.1:8791"))
        self.assertTrue(app.local_mode)
        self.assertIsNone(app._current_profile)
        self.assertEqual(app.server_url, "http://127.0.0.1:8791")
        self.assertFalse(app._connection_manager.local_client._in_process)

    def test_local_configuration_rejects_invalid_endpoint(self):
        os.environ["AUTOHUNT_LOCAL_BASE_URL"] = "invalid"
        with self.assertRaisesRegex(ValueError, "HTTP"):
            configure_local_model()

    @staticmethod
    def write_capability(directory: Path, agent_names: list[str]) -> None:
        directory.mkdir(parents=True)
        (directory / "capability.yaml").write_text(
            "schema: 1\nname: fixture-cap\nversion: 1.0.0\n"
            "description: Capability discovery fixture\nagents: [agents/]\n"
        )
        for name in agent_names:
            agent = directory / "agents" / name
            agent = agent.with_suffix(".md")
            agent.parent.mkdir(parents=True, exist_ok=True)
            agent.write_text(
                f"---\nname: {agent.stem}\ndescription: Test agent\nmodel: inherit\n---\n"
                "Answer the user's question.\n"
            )

    def test_local_launch_discovers_bundled_and_nested_agents_from_another_directory(
        self,
    ):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bundled = root / "checkout" / "capabilities"
            self.write_capability(
                bundled / "fixture-cap", ["entry-agent", "pipeline/helper-agent"]
            )
            source = root / "checkout" / "app" / "local_model.py"
            with patch("autohunt.app.local_model.__file__", str(source)):
                configure_local_model()
                configure_local_model()
            paths = resolve_search_paths(cwd=root / "elsewhere", user_dir=root / "user")
            result = asyncio.run(load_capabilities_from_search_paths(paths))
            self.assertFalse(result.failures)
            self.assertEqual(
                {agent.name for cap in result.capabilities for agent in cap.agents},
                {"entry-agent", "helper-agent"},
            )
            self.assertEqual(paths.count(bundled.resolve()), 1)

    def test_custom_capability_directory_keeps_priority_over_bundled_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            custom = root / "custom"
            self.write_capability(custom / "fixture-cap", ["custom-agent"])
            bundled = root / "checkout" / "capabilities"
            self.write_capability(bundled / "fixture-cap", ["bundled-agent"])
            os.environ["AUTOHUNT_CAPABILITY_DIRS"] = str(custom)
            source = root / "checkout" / "app" / "local_model.py"
            with patch("autohunt.app.local_model.__file__", str(source)):
                configure_local_model()
            paths = resolve_search_paths(cwd=root / "elsewhere", user_dir=root / "user")
            result = asyncio.run(load_capabilities_from_search_paths(paths))
            self.assertFalse(result.failures)
            self.assertEqual(
                [agent.name for cap in result.capabilities for agent in cap.agents],
                ["custom-agent"],
            )


class LocalCommandTests(unittest.TestCase):
    def setUp(self):
        self.actions = Mock()
        self.actions.authenticated.return_value = False
        self.actions.local_runtime_ready.return_value = True
        self.dispatcher = CommandDispatcher(actions=self.actions)

    def test_model_command_works_locally(self):
        self.dispatcher.handle_command("/model openai/another-model")
        self.actions.on_model_changed.assert_called_once_with("openai/another-model")

    def test_platform_commands_still_require_login(self):
        self.dispatcher.handle_command("/workspace")
        self.actions.screen_router_open_workspaces_screen.assert_not_called()
        self.actions.flash.assert_called_once()
        self.assertIn("/login", self.actions.flash.call_args.args[0])

    def test_model_command_waits_for_local_runtime(self):
        self.actions.local_runtime_ready.return_value = False
        self.dispatcher.handle_command("/model openai/another-model")
        self.actions.on_model_changed.assert_not_called()


class LocalTuiTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def local_app(self, **kwargs):
        app = create_app(TuiArgs(local=True, **kwargs))
        app._install_notify_subscriber = Mock()
        app._connection_manager.local_client.start = AsyncMock()
        app._connection_manager.local_client.close = AsyncMock()
        app._capabilities_manager.refresh = AsyncMock()
        app._refresh_server_sessions = AsyncMock()
        app._command_dispatcher.refresh_skill_names = AsyncMock()
        app._profile_manager.schedule_boot = Mock()
        return app

    async def test_local_boot_enables_composer_without_platform_auth(self):
        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            self.assertTrue(app.runtime_connected)
            self.assertFalse(app.authenticated)
            self.assertFalse(app.query_one("#composer", ComposerInput).disabled)
            self.assertIs(app.focused, app.query_one("#composer", ComposerInput))
            await pilot.press("h", "i")
            self.assertEqual(app.query_one("#composer", ComposerInput).text, "hi")
            self.assertNotIsInstance(app.screen, AuthModal)
            app._profile_manager.schedule_boot.assert_not_called()
            app._turn.go_idle(authenticated=app.runtime_access_allowed)
            self.assertFalse(app.query_one("#composer", ComposerInput).disabled)

    async def test_terminal_focus_without_saved_target_restores_message_input(self):
        from textual.events import AppFocus

        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            app.screen.set_focus(None)
            app._pre_blur_focus = None
            app.on_app_focus(AppFocus())
            await pilot.pause()
            self.assertIs(app.focused, app.query_one("#composer", ComposerInput))
            await pilot.press("o", "k")
            self.assertEqual(app.query_one("#composer", ComposerInput).text, "ok")

    async def test_ctrl_q_from_composer_confirms_then_quits_within_three_seconds(self):
        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            self.assertIs(app.focused, app.query_one("#composer", ComposerInput))
            with patch.object(app, "exit") as exit_app, patch.object(app, "_flash") as flash:
                await pilot.press("ctrl+q")
                exit_app.assert_not_called()
                self.assertIn("again to quit", flash.call_args.args[0])
                # A late second press starts a new confirmation window.
                app._last_quit_time -= 4
                await pilot.press("ctrl+q")
                exit_app.assert_not_called()
                await pilot.press("ctrl+q")
                exit_app.assert_called_once()

    async def test_reasoning_shortcuts_cycle_deepseek_without_editing_the_draft(self):
        model = "opencode-go/account-1/deepseek-v4.1-flash"
        app = self.local_app(model=model)
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            composer = app.query_one("#composer", ComposerInput)
            composer.load_text("keep this draft")
            for key, effort, enabled in (
                ("f6", "high", True),
                ("ctrl+shift+k", "max", True),
                ("ctrl+shift+K", "", False),
                ("ctrl+K", "low", True),
            ):
                await pilot.press(key)
                self.assertEqual(app.effort_label, effort, key)
                self.assertEqual(app.thinking_enabled, enabled, key)
                self.assertEqual(app.model, model)
                self.assertEqual(composer.text, "keep this draft")
                self.assertEqual(len(app.screen_stack), 1)
            app.query_one("#conversation").focus()
            await pilot.press("f6")
            self.assertEqual(app.effort_label, "high")
            self.assertEqual(composer.text, "keep this draft")

    async def test_reasoning_shortcut_explains_unsupported_models(self):
        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            with (
                patch("autohunt.app.tui.model_variants.get_variants", return_value={}),
                patch.object(app, "_flash") as flash,
            ):
                await pilot.press("f6")
                self.assertIn("unavailable for this model", flash.call_args.args[0])

    @unittest.skipIf(os.name != "posix", "POSIX terminal parser")
    async def test_extended_reasoning_keycodes_keep_plain_ctrl_k_for_models(self):
        from autohunt.app.tui.terminal_input import TerminalInputParser

        app = self.local_app(model="opencode-go/account-1/deepseek-v4.1-flash")
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            parser = TerminalInputParser()
            composer = app.query_one("#composer", ComposerInput)
            composer.load_text("keep this draft")
            for sequence, effort in (
                ("\x1b[107;6u", "high"),
                ("\x1b[75;6u", "max"),
                ("\x1b[27;6;75~", ""),
                ("\x1b[17~", "low"),
            ):
                for event in parser.feed(sequence):
                    app.post_message(event)
                await pilot.pause()
                self.assertEqual(app.effort_label, effort)
                self.assertEqual(composer.text, "keep this draft")
                self.assertEqual(len(app.screen_stack), 1)
            with patch.object(app._model_manager, "open_model_browser_screen") as browser:
                for event in parser.feed("\x0b"):
                    app.post_message(event)
                await pilot.pause()
                browser.assert_called_once()
                self.assertEqual(app.effort_label, "low")

    async def test_local_capabilities_only_load_installed_and_keep_that_tab(self):
        from autohunt.app.tui.screens.capabilities import CapabilitiesScreen

        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            screen = CapabilitiesScreen(runtime_client=Mock())
            screen._fetch_installed = AsyncMock()
            screen._fetch_available = AsyncMock()
            app.push_screen(screen)
            await pilot.pause()
            await app.workers.wait_for_complete()
            self.assertEqual(screen._tabs, ["installed"])
            self.assertEqual(screen._active_tab, "installed")
            screen._fetch_installed.assert_awaited_once()
            screen._fetch_available.assert_not_awaited()
            await pilot.press("tab")
            self.assertEqual(screen._active_tab, "installed")
            app.pop_screen()

    async def test_platform_shortcuts_do_not_open_online_screens_locally(self):
        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            await pilot.press("ctrl+w", "ctrl+r", "ctrl+t", "ctrl+e")
            self.assertEqual(len(app.screen_stack), 1)

    async def test_failed_local_boot_does_not_enable_composer_or_open_login(self):
        app = self.local_app()
        app._connection_manager.local_client.start.side_effect = RuntimeError("offline")
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            self.assertFalse(app.runtime_connected)
            self.assertEqual(app.status_text, "Connection failed")
            self.assertTrue(app.query_one("#composer", ComposerInput).disabled)
            self.assertNotIsInstance(app.screen, AuthModal)
            app._profile_manager.schedule_boot.assert_not_called()

            with patch.object(app, "_flash") as flash:
                self.assertFalse(app._require_authenticated())
                self.assertEqual(flash.call_args.args[0], "Local runtime is not ready")

    async def test_local_launch_sends_initial_prompt_after_creating_session(self):
        app = self.local_app(prompt="hello")
        app._create_new_session_impl = AsyncMock()
        app._send_chat = Mock()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            app._create_new_session_impl.assert_awaited_once()
            app._send_chat.assert_called_once_with("hello")

    async def test_export_expands_home_and_creates_nested_spaced_path(self):
        from autohunt.generators.message import Message

        app = self.local_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            await app.workers.wait_for_complete()
            session = Mock()
            session.info.session_id = "export-fixture"
            session.transcript = [
                Message(role="assistant", content="Exported answer", metadata={})
            ]
            with tempfile.TemporaryDirectory() as directory:
                with (
                    patch.dict(os.environ, {"HOME": directory}),
                    patch.object(app, "_active_session", return_value=session),
                    patch.object(app, "_flash") as flash,
                ):
                    worker = app._export_session(
                        "~/reports with spaces/nested/transcript.md"
                    )
                    await worker.wait()
                destination = (
                    Path(directory) / "reports with spaces/nested/transcript.md"
                )
                self.assertIn("Exported answer", destination.read_text())
                self.assertIn(str(destination), flash.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
