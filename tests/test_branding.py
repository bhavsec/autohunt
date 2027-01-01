import importlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from autohunt import AutoHunt
from autohunt.app.server.app import SessionRuntime
from autohunt.agents.trajectory import trajectory_from_openai_format
from autohunt.launcher import is_cli_invocation
from autohunt.storage import Storage


class BrandingTests(unittest.TestCase):
    def test_bundled_alias_paths_do_not_duplicate_agents_or_skills(self):
        from autohunt.builtin_capabilities import load_builtin_capabilities
        from autohunt.app.server.capability_manager import CapabilityRegistry

        caps, failures = load_builtin_capabilities()
        self.assertEqual(failures, [])
        self.assertFalse([
            entry for entry in caps['autohunt'].component_health
            if entry.get('status') in {'error', 'degraded'}
        ])
        self.assertEqual([a.name for a in caps['autohunt'].agents], ['autohunt'])
        skills = CapabilityRegistry(capabilities=caps).all_skills()
        names = [skill.qualified_id for skill in skills]
        self.assertEqual(len(names), len(set(names)))
    def test_legacy_sdk_import_uses_canonical_classes(self):
        legacy = importlib.import_module("dreadnode")
        self.assertIs(legacy.Dreadnode, AutoHunt)
        self.assertIs(
            importlib.import_module("dreadnode.generators.message").Message,
            importlib.import_module("autohunt.generators.message").Message,
        )

    def test_command_dispatch_distinguishes_cli_from_interactive_launches(self):
        for args in (["whoami"], ["capability", "info", "web-security"], ["--help"], ["--print"]):
            self.assertTrue(is_cli_invocation(args), args)
        for args in ([], ["--model", "openai/test"], ["--resume", "fixture"]):
            self.assertFalse(is_cli_invocation(args), args)

    def test_session_checkpoint_roundtrip_keeps_model_and_messages(self):
        with tempfile.TemporaryDirectory() as directory:
            storage = Storage(cache=Path(directory))
            session = SessionRuntime(
                "7c37686b-4451-43f9-bd7d-5c082fdbd399",
                model="opencode-go/account-1/deepseek-v4.1-flash",
            )
            session._trajectory = trajectory_from_openai_format(
                [
                    {"role": "user", "content": "preserve this conversation"},
                    {"role": "assistant", "content": "preserved"},
                ]
            )
            with (
                patch.object(session, "_get_api_context", return_value=None),
                patch(
                    "autohunt.app.server.app.get_state",
                    return_value=SimpleNamespace(instance=SimpleNamespace(storage=storage)),
                ),
            ):
                session._persist_state()
            record = storage.session_store.get_session(session.session_id)
            self.assertIsNotNone(record)
            self.assertEqual(record.model, session.model)
            self.assertEqual(record.message_count, 2)
            from autohunt.agents.trajectory import Trajectory

            restored = Trajectory.from_dict(record.trajectory)
            self.assertEqual(restored.messages[0].content, "preserve this conversation")
