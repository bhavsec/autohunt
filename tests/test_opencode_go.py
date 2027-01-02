"""Go subscriptions must remain separate from local and platform inference."""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from autohunt.app import opencode_go as go
from autohunt.app.cli.args import TuiArgs
from autohunt.app.cli.main import create_app
from autohunt.app.local_model import configure_local_model
from autohunt.app.model_catalog import (
    display_name,
    infer_provider,
    resolve_model,
    resolve_model_info,
)
from autohunt.app.server.model_resolution import (
    build_turn_generator,
    resolve_turn_model_config,
    validate_model_environment,
)
from autohunt.app.tui.model_manager import ModelCatalogState, ModelManager
from autohunt.app.tui.model_variants import default_effort, get_variants
from autohunt.app.tui.screens.models import ModelBrowserScreen, _build_entries, _filter_entries
from autohunt.generators.generator import GenerateParams, LiteLLMGenerator, get_generator
from autohunt.generators.message import Message
from autohunt.tracing.span import bind_session_id

MODEL = "opencode-go/deepseek-v4.1-flash"
RETIRED_FAST_MODEL = MODEL + "-fast"
ACCOUNT1_MODEL = "opencode-go/account-1/deepseek-v4.1-flash"
ACCOUNT2_MODEL = "opencode-go/account-2/deepseek-v4.1-flash"


class GoFixture:
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        env_file = Path(directory.name) / ".env"
        env_patch = patch.object(go, "ENV_FILE", env_file)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        environment = patch.dict(
            os.environ,
            {"OPENCODE_GO_API_KEY_1": "fixture-one", "OPENCODE_GO_API_KEY_2": "fixture-two"},
            clear=True,
        )
        environment.start()
        self.addCleanup(environment.stop)
        go._account_state.clear()
        self.addCleanup(go._account_state.clear)


class GoConfigurationTests(GoFixture, unittest.TestCase):
    def test_project_env_loads_only_go_settings_and_preserves_shell_overrides(self):
        go.ENV_FILE.write_text(
            "OPENCODE_GO_API_KEY_1=ignored-file-value\n"
            "OPENCODE_GO_API_KEY_3=fixture-three\n"
            "OPENCODE_GO_ACCOUNTS=3,1\n"
            "UNRELATED_SECRET=do-not-load\n"
        )
        accounts = go.configured_accounts()
        self.assertEqual(
            accounts,
            [
                ("OPENCODE_GO_API_KEY_3", "fixture-three"),
                ("OPENCODE_GO_API_KEY_1", "fixture-one"),
            ],
        )
        self.assertNotIn("UNRELATED_SECRET", os.environ)

    def test_duplicate_keys_are_not_retried(self):
        os.environ["OPENCODE_GO_API_KEY_2"] = "fixture-one"
        self.assertEqual(len(go.configured_accounts()), 1)

    def test_single_key_is_supported(self):
        os.environ.pop("OPENCODE_GO_API_KEY_1")
        os.environ.pop("OPENCODE_GO_API_KEY_2")
        os.environ["OPENCODE_GO_API_KEY"] = "fixture-single"
        self.assertEqual(go.configured_accounts(), [("OPENCODE_GO_API_KEY", "fixture-single")])

    def test_local_mode_routes_go_to_the_go_endpoint(self):
        os.environ["AUTOHUNT_LOCAL"] = "1"
        for model in (MODEL, RETIRED_FAST_MODEL):
            with self.subTest(model=model):
                config = resolve_turn_model_config(model, None, None)
                self.assertTrue(config.opencode_go)
                self.assertFalse(config.local)
                self.assertEqual(config.api_base, go.API_BASE)
                self.assertEqual(config.api_key, "fixture-one")
                generator = build_turn_generator(config)
                self.assertIsInstance(generator, go.OpenCodeGoGenerator)
                self.assertEqual(generator.model, "openai/deepseek-v4.1-flash")
                self.assertIsNone(validate_model_environment(config))

    def test_resumed_go_session_retains_its_route(self):
        os.environ["AUTOHUNT_LOCAL"] = "1"
        config = resolve_turn_model_config(None, RETIRED_FAST_MODEL, None)
        self.assertTrue(config.opencode_go)
        self.assertEqual(config.canonical_model, MODEL)

    def test_account_selection_is_preserved_by_runtime_and_resume(self):
        os.environ["AUTOHUNT_LOCAL"] = "1"
        for model, key in ((ACCOUNT1_MODEL, "fixture-one"), (ACCOUNT2_MODEL, "fixture-two")):
            with self.subTest(model=model):
                config = resolve_turn_model_config(None, model, None)
                self.assertEqual(config.canonical_model, model)
                self.assertEqual(config.api_key, key)
                self.assertEqual(config.generator_model, "openai/deepseek-v4.1-flash")
                generator = build_turn_generator(config)
                self.assertEqual(generator.api_key, key)
                self.assertEqual(generator.to_identifier(short=True), model)

    def test_account_specific_startup_does_not_drop_the_account(self):
        app = create_app(TuiArgs(local=True, model=ACCOUNT2_MODEL + "-fast"))
        self.assertEqual(app.model, ACCOUNT2_MODEL)
        self.assertFalse(app.authenticated)

    def test_missing_selected_account_does_not_use_another_account(self):
        del os.environ["OPENCODE_GO_API_KEY_2"]
        config = resolve_turn_model_config(ACCOUNT2_MODEL, None, None)
        self.assertIsNone(config.api_key)
        self.assertIn("OPENCODE_GO_API_KEY_2", validate_model_environment(config))
        with self.assertRaisesRegex(ValueError, "OPENCODE_GO_API_KEY_2"):
            go.build_go_generator(ACCOUNT2_MODEL)
        self.assertFalse(any("account-2/" in row["id"] for row in go.go_browser_models()))

    def test_account_model_rejects_a_conflicting_explicit_api_key(self):
        with self.assertRaisesRegex(ValueError, "account's configured API key"):
            go.build_go_generator(ACCOUNT2_MODEL, api_key="fixture-one")

    def test_account_model_identifier_round_trips_without_secrets(self):
        generator = get_generator(ACCOUNT2_MODEL + "-fast")
        identifier = generator.to_identifier()
        self.assertNotIn("fixture-", identifier)
        restored = get_generator(identifier)
        self.assertEqual(restored.to_identifier(short=True), ACCOUNT2_MODEL)
        self.assertEqual(restored.api_key, "fixture-two")

    def test_account_names_are_visible_in_status_and_preserve_model_capabilities(self):
        self.assertIn("Go 2", display_name(ACCOUNT2_MODEL))
        self.assertEqual(infer_provider(ACCOUNT2_MODEL), "deepseek")
        self.assertEqual(resolve_model_info(ACCOUNT2_MODEL)["max_input_tokens"], 1_000_000)
        self.assertEqual(list(get_variants(ACCOUNT2_MODEL)), ["low", "high", "max"])
        self.assertEqual(default_effort(ACCOUNT2_MODEL), "max")

    def test_invalid_account_qualifiers_are_rejected(self):
        for account in ("account-0", "account-invalid", "other-2"):
            with self.subTest(account=account):
                with self.assertRaisesRegex(ValueError, "Unsupported OpenCode Go account"):
                    go.build_go_generator(f"opencode-go/{account}/deepseek-v4.1-flash")

    def test_deepseek_is_the_default_without_platform_login(self):
        model = configure_local_model()
        self.assertEqual(model, MODEL)
        app = create_app(TuiArgs(local=True))
        self.assertEqual(app.model, MODEL)
        self.assertFalse(app.authenticated)
        config = resolve_turn_model_config(model, None, None)
        self.assertFalse(config.local)
        self.assertTrue(config.opencode_go)
        self.assertEqual(config.api_base, go.API_BASE)
        self.assertEqual(build_turn_generator(config).api_key, "fixture-one")

    def test_explicit_go_startup_keeps_its_model_and_skips_platform_login(self):
        app = create_app(TuiArgs(local=True, model=MODEL))
        self.assertTrue(app.local_mode)
        self.assertFalse(app.authenticated)
        self.assertEqual(app.model, MODEL)
        self.assertIsNone(app._current_profile)
        self.assertEqual(app.effort_label, "max")
        self.assertEqual(app.generate_params_extra, {"reasoning_effort": "max"})

    def test_missing_credentials_have_a_useful_error_and_hide_unconfigured_entries(self):
        os.environ.pop("OPENCODE_GO_API_KEY_1")
        os.environ.pop("OPENCODE_GO_API_KEY_2")
        config = resolve_turn_model_config(MODEL, None, None)
        self.assertIn("OPENCODE_GO_API_KEY_1", validate_model_environment(config))
        self.assertEqual(go.go_browser_models(), [])
        with self.assertRaisesRegex(ValueError, "project .env"):
            build_turn_generator(config)

    def test_nonexistent_model_versions_are_not_invented(self):
        self.assertEqual(resolve_model_info(MODEL + "-1215"), {})
        with self.assertRaisesRegex(ValueError, "Unsupported OpenCode Go model"):
            go.build_go_generator(MODEL + "-1215")

    def test_sdk_model_identifier_round_trips_without_credentials(self):
        generator = get_generator(RETIRED_FAST_MODEL, params={"max_tokens": 20_000})
        identifier = generator.to_identifier()
        self.assertNotIn("fixture-", identifier)
        self.assertNotIn("fixture-", str(generator.model_dump()))
        self.assertEqual(generator.to_identifier(short=True), MODEL)
        restored = get_generator(identifier)
        self.assertIsInstance(restored, go.OpenCodeGoGenerator)
        self.assertEqual(restored.params.api_base, go.API_BASE)
        self.assertEqual(restored.params.max_tokens, 20_000)
        self.assertEqual(generator.params.extra["reasoning_effort"], "low")

    def test_metadata_and_reasoning_levels_match_the_provider(self):
        for model in (MODEL, ACCOUNT1_MODEL, ACCOUNT2_MODEL):
            with self.subTest(model=model):
                self.assertEqual(infer_provider(model), "deepseek")
                self.assertEqual(resolve_model_info(model)["max_input_tokens"], 1_000_000)
                self.assertEqual(list(get_variants(model)), ["low", "high", "max"])
                self.assertEqual(default_effort(model), "max")
        self.assertEqual(default_effort("anthropic/claude-opus-4-6"), "max")
        self.assertEqual(default_effort("google/gemini-2.5-pro"), "max")
        self.assertEqual(default_effort("openai/gpt-4.1"), "high")
        self.assertIsNone(default_effort("unsupported-provider/fixture"))
        self.assertEqual(resolve_model("DeepSeek V4.1 Flash"), MODEL)

    def test_model_browser_lists_and_searches_go_without_platform_authentication(self):
        context = Mock()
        context.current_model.return_value = "openai/NemoChonk-MXFP4-MOE"
        context.is_authenticated.return_value = False
        manager = ModelManager(
            state=ModelCatalogState(),
            context=context,
            ui_host=Mock(),
            runner=Mock(),
            notifier=Mock(),
            actions=Mock(),
        )
        entries = _build_entries([], manager.browser_seed_models(), context.current_model())
        matches = _filter_entries(entries, "deepseek")
        self.assertEqual(
            {entry.model_id for entry in matches},
            {
                MODEL,
                ACCOUNT1_MODEL,
                ACCOUNT2_MODEL,
            },
        )
        self.assertTrue(all(entry.provider == "opencode-go" for entry in matches))
        self.assertTrue(all(entry.context_window == 1_000_000 for entry in matches))
        account2 = _filter_entries(entries, "account 2")
        self.assertEqual({entry.model_id for entry in account2}, {ACCOUNT2_MODEL})

    def test_retired_fast_preferences_and_current_model_do_not_reappear_in_picker(self):
        context = Mock()
        context.current_model.return_value = ACCOUNT2_MODEL + "-fast"
        context.is_authenticated.return_value = False
        host = Mock()
        host.model_browser_open.return_value = False
        manager = ModelManager(
            state=ModelCatalogState(user_model_ids=[RETIRED_FAST_MODEL, ACCOUNT2_MODEL + "-fast"]),
            context=context,
            ui_host=host,
            runner=Mock(),
            notifier=Mock(),
            actions=Mock(),
        )
        manager.open_model_browser_screen()
        arguments = host.open_model_browser.call_args.kwargs
        self.assertEqual(arguments["current_model"], ACCOUNT2_MODEL)
        self.assertEqual(
            {row["id"] for row in arguments["byok_models"]},
            {
                MODEL,
                ACCOUNT1_MODEL,
                ACCOUNT2_MODEL,
            },
        )
        self.assertFalse(any("-fast" in row["id"] for row in arguments["byok_models"]))


class GoRequestError(Exception):
    def __init__(self, status):
        self.status_code = status
        super().__init__(f"Fixture status {status}")


class GoGenerationTests(GoFixture, unittest.IsolatedAsyncioTestCase):
    async def test_explicit_account_choices_ignore_automatic_account_preference(self):
        go._account_state["preferred"] = "OPENCODE_GO_API_KEY_2"
        with patch.object(LiteLLMGenerator, "_generate_message", new_callable=AsyncMock) as request:
            await go.build_go_generator(ACCOUNT1_MODEL)._generate_message([], GenerateParams())
            await go.build_go_generator(ACCOUNT2_MODEL)._generate_message([], GenerateParams())
        self.assertEqual(
            [call.args[0].api_key for call in request.call_args_list],
            ["fixture-one", "fixture-two"],
        )
        self.assertEqual(go._account_state["preferred"], "OPENCODE_GO_API_KEY_2")

    async def test_each_account_choice_falls_back_and_remembers_the_working_account(self):
        for model, primary, fallback in (
            (ACCOUNT1_MODEL, "fixture-one", "fixture-two"),
            (ACCOUNT2_MODEL, "fixture-two", "fixture-one"),
        ):
            with self.subTest(model=model):
                go._account_state.clear()
                calls = []

                async def respond(attempt, messages, params):
                    calls.append(attempt.api_key)
                    if attempt.api_key == primary:
                        raise GoRequestError(429)
                    return Mock()

                with patch.object(LiteLLMGenerator, "_generate_message", new=respond):
                    await go.build_go_generator(model)._generate_message([], GenerateParams())
                    await go.build_go_generator(model)._generate_message([], GenerateParams())
                self.assertEqual(calls, [primary, fallback, fallback])

    async def test_both_accounts_exhausted_has_a_clear_error_for_account_choice(self):
        with patch.object(
            LiteLLMGenerator, "_generate_message", side_effect=GoRequestError(429)
        ) as request:
            with self.assertRaisesRegex(go.GoQuotaExhaustedError, "all configured accounts"):
                await go.build_go_generator(ACCOUNT2_MODEL)._generate_message([], GenerateParams())
        self.assertEqual(
            [call.args[0].api_key for call in request.call_args_list],
            ["fixture-two", "fixture-one"],
        )

    async def test_picker_can_select_go_without_a_platform_login(self):
        app = create_app(TuiArgs(local=True))
        app._install_notify_subscriber = Mock()
        app._connection_manager.local_client.start = AsyncMock()
        app._connection_manager.local_client.close = AsyncMock()
        app._capabilities_manager.refresh = AsyncMock()
        app._refresh_server_sessions = AsyncMock()
        app._command_dispatcher.refresh_skill_names = AsyncMock()
        app._profile_manager.schedule_boot = Mock()
        async with app.run_test(size=(120, 40)) as pilot:
            await pilot.pause()
            app._command_dispatcher.handle_command("/models")
            await pilot.pause()
            self.assertIsInstance(app.screen, ModelBrowserScreen)
            self.assertTrue(
                {MODEL, ACCOUNT1_MODEL, ACCOUNT2_MODEL}.issubset(
                    {entry.model_id for entry in app.screen._visible}
                )
            )
            self.assertFalse(any("-fast" in row.model_id for row in app.screen._visible))
            await pilot.press(*"account 2", "enter")
            await pilot.pause()
            self.assertEqual(app.model, ACCOUNT2_MODEL)
            self.assertEqual(app.effort_label, "max")
            self.assertFalse(app.authenticated)
            app._on_model_changed(ACCOUNT2_MODEL + "-fast")
            self.assertEqual(app.model, ACCOUNT2_MODEL)
            app._command_dispatcher.handle_command("/thinking low")
            app._on_model_changed(ACCOUNT1_MODEL)
            self.assertEqual(app.effort_label, "max")
            app._on_model_changed(ACCOUNT2_MODEL)
            self.assertEqual(app.generate_params_extra, {"reasoning_effort": "low"})
            app._command_dispatcher.handle_command("/thinking off")
            app._on_model_changed(ACCOUNT1_MODEL)
            app._on_model_changed(ACCOUNT2_MODEL)
            self.assertFalse(app.thinking_enabled)
            self.assertEqual(app.generate_params_extra, {})

    async def test_requests_have_client_identity_and_a_stable_conversation_id(self):
        generator = go.build_go_generator(MODEL)
        calls = []

        async def respond(attempt, messages, params):
            calls.append((attempt, params))
            return Mock()

        with patch.object(LiteLLMGenerator, "_generate_message", new=respond):
            with bind_session_id("conversation-fixture"):
                await generator._generate_message(
                    [Message(role="user", content="hello")], GenerateParams()
                )
                await go.build_go_generator(ACCOUNT2_MODEL)._generate_message([], GenerateParams())
        for _, params in calls:
            headers = params.extra["extra_headers"]
            self.assertEqual(headers["x-opencode-session"], "conversation-fixture")
            self.assertTrue(headers["User-Agent"].startswith("AutoHunt/"))
        self.assertNotIn("extra_headers", generator.params.extra)

    async def test_standalone_session_id_is_stable_and_user_headers_are_retained(self):
        generator = go.build_go_generator(MODEL)
        with patch.object(LiteLLMGenerator, "_generate_message", new_callable=AsyncMock) as request:
            params = GenerateParams(extra={"extra_headers": {"fixture-header": "retained"}})
            await generator._generate_message([], params)
            await generator._generate_message([], params)
        first = request.call_args_list[0].args[2].extra["extra_headers"]
        second = request.call_args_list[1].args[2].extra["extra_headers"]
        self.assertEqual(first["x-opencode-session"], second["x-opencode-session"])
        self.assertEqual(first["fixture-header"], "retained")

    async def test_quota_failure_uses_next_configured_account_and_remembers_it(self):
        calls = []

        async def respond(attempt, messages, params):
            calls.append(attempt.api_key)
            if attempt.api_key == "fixture-one":
                raise GoRequestError(429)
            return Mock()

        with patch.object(LiteLLMGenerator, "_generate_message", new=respond):
            await go.build_go_generator(MODEL)._generate_message([], GenerateParams())
            await go.build_go_generator(MODEL)._generate_message([], GenerateParams())
        self.assertEqual(calls, ["fixture-one", "fixture-two", "fixture-two"])

    async def test_authentication_privacy_and_server_errors_do_not_switch_accounts(self):
        for status in (401, 403, 500):
            with self.subTest(status=status):
                with patch.object(
                    LiteLLMGenerator, "_generate_message", side_effect=GoRequestError(status)
                ) as request:
                    with self.assertRaises(GoRequestError):
                        await go.build_go_generator(MODEL)._generate_message([], GenerateParams())
                self.assertEqual(request.call_count, 1)

    async def test_quota_fallback_never_requests_the_retired_fast_model(self):
        calls = []

        async def respond(attempt, messages, params):
            calls.append((attempt.model, attempt.api_key))
            if attempt.api_key == "fixture-one":
                raise GoRequestError(429)
            return Mock()

        with patch.object(LiteLLMGenerator, "_generate_message", new=respond):
            await go.build_go_generator(RETIRED_FAST_MODEL)._generate_message([], GenerateParams())
        self.assertEqual(
            calls,
            [
                ("openai/deepseek-v4.1-flash", "fixture-one"),
                ("openai/deepseek-v4.1-flash", "fixture-two"),
            ],
        )

    async def test_exhausted_accounts_stop_after_one_attempt_per_key(self):
        with patch.object(
            LiteLLMGenerator, "_generate_message", side_effect=GoRequestError(429)
        ) as request:
            with self.assertRaisesRegex(go.GoQuotaExhaustedError, "Account 1, Account 2"):
                await go.build_go_generator(MODEL)._generate_message([], GenerateParams())
        self.assertEqual(request.call_count, 2)

    async def test_cancellation_does_not_start_another_request(self):
        with patch.object(
            LiteLLMGenerator, "_generate_message", side_effect=asyncio.CancelledError
        ) as request:
            with self.assertRaises(asyncio.CancelledError):
                await go.build_go_generator(MODEL)._generate_message([], GenerateParams())
        self.assertEqual(request.call_count, 1)


if __name__ == "__main__":
    unittest.main()
