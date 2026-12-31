"""Local inference must work without turning platform authentication on."""

import os
import unittest
from unittest.mock import AsyncMock, Mock, patch

from dreadnode.app.cli.args import PlatformArgs, TuiArgs
from dreadnode.app.cli.main import create_app
from dreadnode.app.config import UserConfig
from dreadnode.app.local_model import DEFAULT_LOCAL_BASE_URL, configure_local_model
from dreadnode.app.server.model_resolution import (
    build_turn_generator,
    resolve_turn_model_config,
    validate_model_environment,
)
from dreadnode.app.tui.command_dispatcher import CommandDispatcher
from dreadnode.app.tui.screens.auth import AuthModal
from dreadnode.app.tui.widgets.composer import ComposerInput


class LocalConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_local_runtime_ignores_saved_platform_credentials(self):
        os.environ.update(DREADNODE_LOCAL="1", DREADNODE_API_KEY="unused-platform-key")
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
        model = configure_local_model()
        app = create_app(TuiArgs(local=True))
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
            DREADNODE_LOCAL="1", AUTOHUNT_LOCAL_BASE_URL="http://127.0.0.1:9000/v1/"
        )
        config = resolve_turn_model_config(None, "openai/another-model", None)
        generator = build_turn_generator(config)
        self.assertEqual(generator.model, "openai/another-model")
        self.assertEqual(generator.params.api_base, "http://127.0.0.1:9000/v1")

    def test_local_configuration_rejects_invalid_endpoint(self):
        os.environ["AUTOHUNT_LOCAL_BASE_URL"] = "invalid"
        with self.assertRaisesRegex(ValueError, "HTTP"):
            configure_local_model()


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
            self.assertNotIsInstance(app.screen, AuthModal)
            app._profile_manager.schedule_boot.assert_not_called()
            app._turn.go_idle(authenticated=app.runtime_access_allowed)
            self.assertFalse(app.query_one("#composer", ComposerInput).disabled)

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


if __name__ == "__main__":
    unittest.main()
