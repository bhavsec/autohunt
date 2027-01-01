"""Capability exports resolve locally without false health errors."""

import asyncio
import os
import tempfile
import unittest
from subprocess import CompletedProcess
from pathlib import Path
from unittest.mock import patch
import httpx

from autohunt.agents.skills import discover_skills
from autohunt.agents.mcp.client import MCPClient
from autohunt.app.local_credentials import local_mcp_credentials
from autohunt.app import local_credentials
from autohunt.capabilities.loader import (
    _load_python_module,
    load_capability,
    load_capabilities_from_search_paths,
)
from autohunt.capabilities.types import (
    _expand_env_vars,
    _expand_optional_env_vars,
    LoadOptions,
    MCPServerDef,
)


class CapabilityLoadingTests(unittest.TestCase):
    def test_symlinked_search_paths_run_checks_once_per_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            installed = root / "installed"
            source = root / "source"
            cap = source / "fixture-cap"
            (cap / "skills/example").mkdir(parents=True)
            installed.mkdir()
            (cap / "skills/example/SKILL.md").write_text(
                "---\nname: example\ndescription: Test fixture\n---\nHello.\n"
            )
            marker = root / "check-count"
            (cap / "capability.yaml").write_text(
                "schema: 1\nname: fixture-cap\nversion: 1.0.0\ndescription: Test fixture\n"
                f"checks:\n  - name: marker\n    command: printf x >> '{marker}'\n"
            )
            (installed / cap.name).symlink_to(cap, target_is_directory=True)
            for expected_count in (1, 2):
                result = asyncio.run(load_capabilities_from_search_paths([installed, source]))
                self.assertFalse(result.failures)
                self.assertEqual([item.name for item in result.capabilities], ["fixture-cap"])
                self.assertEqual(marker.read_text(), "x" * expected_count)

    def test_aliases_report_one_load_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, installed = root / "source", root / "installed"
            invalid = source / "invalid"
            invalid.mkdir(parents=True)
            installed.mkdir()
            (invalid / "capability.yaml").write_text("schema: invalid\n")
            (installed / "invalid").symlink_to(invalid, target_is_directory=True)
            result = asyncio.run(load_capabilities_from_search_paths([installed, source]))
            self.assertEqual(len(result.failures), 1)
            self.assertEqual(result.failures[0].name, "invalid")

    def test_direct_skill_export_keeps_resources_inside_the_skill(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            for child in ("references", "scripts", "assets"):
                (skill / child).mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: example\ndescription: Example skill\n---\nInstructions.\n"
            )
            (root / "capability.yaml").write_text(
                "schema: 1\nname: fixture-skill\nversion: 1.0.0\n"
                "description: Skill fixture\nskills: [skills/example/]\n"
            )
            cap = asyncio.run(load_capability(root))
            self.assertEqual([skill.name for skill in discover_skills(cap.skills_path)], ["example"])
            from autohunt.app.server.capability_manager import CapabilityRegistry

            registry = CapabilityRegistry(capabilities={cap.name: cap})
            self.assertEqual([skill.name for skill in registry.all_skills()], ["example"])
            self.assertEqual(
                [(entry["kind"], entry["name"], entry["status"]) for entry in cap.component_health],
                [("skill", "example", "ok")],
            )

    def test_sibling_imports_stay_inside_each_capability_namespace(self):
        with tempfile.TemporaryDirectory() as directory:
            modules = []
            for index in (1, 2):
                root = Path(directory) / f"cap-{index}"
                (root / "runtime").mkdir(parents=True)
                (root / "tools").mkdir()
                (root / "runtime" / "shared.py").write_text(f"VALUE = {index}\n")
                tool = root / "tools" / "reader.py"
                tool.write_text("from ..runtime.shared import VALUE\n")
                modules.append(_load_python_module(tool, root, f"fixture-import-{index}", "tool"))
            self.assertEqual([module.VALUE for module in modules], [1, 2])
            self.assertNotEqual(modules[0].__package__, modules[1].__package__)

    def test_bloodhound_tools_load_without_a_global_runtime_package(self):
        root = Path(__file__).resolve().parents[1] / "capabilities/bloodhound-enterprise"
        cap = asyncio.run(load_capability(root, LoadOptions(skip_checks_for=frozenset({"bloodhound-enterprise"}))))
        self.assertGreater(len(cap.tools), 10)
        self.assertFalse([
            entry for entry in cap.component_health
            if entry.get("status") in {"error", "degraded"}
        ])


class MCPEnvironmentTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def test_nested_docker_workspace_fallback_expands_to_one_absolute_path(self):
        os.environ["PWD"] = "/tmp/workspace with spaces"
        self.assertEqual(
            _expand_env_vars("${WORKSPACE_ROOT:-${PWD}}:/project"),
            "/tmp/workspace with spaces:/project",
        )

    def test_spectra_mount_and_credentials_reach_the_stdio_child(self):
        os.environ.update(PWD="/tmp/workspace with spaces", RL_TOKEN="fixture-token")
        root = Path(__file__).resolve().parents[1] / "capabilities/spectra-assure"
        cap = asyncio.run(load_capability(root))
        config = cap.mcp_server_defs[0].to_server_config()
        self.assertEqual(config.env["RL_TOKEN"], "fixture-token")
        self.assertEqual(
            config.args[config.args.index("-v") + 1],
            "/tmp/workspace with spaces:/project",
        )

    def test_explicit_workspace_does_not_require_an_unused_fallback(self):
        os.environ["WORKSPACE_ROOT"] = "/tmp/explicit"
        self.assertEqual(_expand_env_vars("${WORKSPACE_ROOT:-${PWD}}"), "/tmp/explicit")

    def test_multiple_nested_defaults_and_adjacent_values(self):
        os.environ["ACTUAL"] = "ready"
        self.assertEqual(
            _expand_env_vars("${OUTER:-${INNER:-${ACTUAL}}}/${SUFFIX:-value}"),
            "ready/value",
        )

    def test_credential_contents_are_not_interpreted_as_templates(self):
        os.environ["CREDENTIAL"] = "literal-${UNRELATED}"
        self.assertEqual(_expand_env_vars("Bearer ${CREDENTIAL}"), "Bearer literal-${UNRELATED}")

    def test_missing_required_values_raise_and_optional_values_stay_omitted(self):
        with self.assertRaisesRegex(ValueError, "REQUIRED"):
            _expand_env_vars("${OUTER:-${REQUIRED}}")
        self.assertIsNone(_expand_optional_env_vars("Bearer ${OUTER:-${REQUIRED}}"))

    def test_empty_configured_values_keep_existing_behavior(self):
        os.environ["EXPLICIT"] = ""
        self.assertEqual(_expand_env_vars("${EXPLICIT:-fallback}"), "")

    def test_unbalanced_templates_fail_before_starting_a_process(self):
        with self.assertRaisesRegex(ValueError, "Unterminated"):
            _expand_env_vars("${OUTER:-${INNER}")


class ExistingLocalLoginTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {"AUTOHUNT_LOCAL": "1"}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self.server = MCPServerDef(
            name="github", transport="streamable-http",
            url="https://api.githubcopilot.com/mcp/",
            headers={"Authorization": "Bearer ${GITHUB_PAT}"},
        )

    def test_service_env_file_respects_exports_and_ignores_unrelated_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text(
                "SHODAN_API_KEY=file-fixture\nADO_ORG=fixture-org\n"
                "UNRELATED_SECRET=not-for-this-runtime\n"
            )
            os.environ["SHODAN_API_KEY"] = "exported-fixture"
            with patch.object(local_credentials, "INTEGRATION_ENV_FILE", path):
                local_credentials.load_local_integration_environment()
        self.assertEqual(os.environ["SHODAN_API_KEY"], "exported-fixture")
        self.assertEqual(os.environ["ADO_ORG"], "fixture-org")
        self.assertNotIn("UNRELATED_SECRET", os.environ)

    def test_local_github_login_is_scoped_without_persisting_or_exporting_the_token(self):
        with (
            patch("autohunt.app.local_credentials.shutil.which", return_value="/bin/gh"),
            patch("autohunt.app.local_credentials.subprocess.run", return_value=CompletedProcess([], 0, "fixture-token\n")),
        ):
            resolved = local_mcp_credentials(self.server)
        self.assertEqual(resolved.headers["Authorization"], "Bearer fixture-token")
        self.assertEqual(self.server.headers["Authorization"], "Bearer ${GITHUB_PAT}")
        self.assertNotIn("GITHUB_PAT", os.environ)

    def test_explicit_credentials_take_precedence(self):
        os.environ["GITHUB_PAT"] = "explicit-fixture"
        with patch("autohunt.app.local_credentials.subprocess.run") as command:
            self.assertIs(local_mcp_credentials(self.server), self.server)
        command.assert_not_called()

    def test_similarly_named_hosts_cannot_receive_the_cached_login(self):
        self.server.url = "https://api.githubcopilot.com.example.test/mcp/"
        with patch("autohunt.app.local_credentials.subprocess.run") as command:
            self.assertIs(local_mcp_credentials(self.server), self.server)
        command.assert_not_called()

    def test_platform_runtime_does_not_read_local_credentials(self):
        os.environ["AUTOHUNT_LOCAL"] = "0"
        with patch("autohunt.app.local_credentials.subprocess.run") as command:
            self.assertIs(local_mcp_credentials(self.server), self.server)
        command.assert_not_called()

    def test_missing_local_login_keeps_the_original_configuration_error(self):
        with (
            patch("autohunt.app.local_credentials.shutil.which", return_value="/bin/gh"),
            patch("autohunt.app.local_credentials.subprocess.run", side_effect=OSError),
        ):
            resolved = local_mcp_credentials(self.server)
        with self.assertRaisesRegex(ValueError, "GITHUB_PAT"):
            resolved.to_server_config()

    def test_plain_text_jsonrpc_rejection_keeps_the_modern_transport(self):
        response = httpx.Response(
            400, headers={"Content-Type": "text/plain; charset=utf-8"},
            text='malformed payload: invalid message version tag ""; expected "2.0"',
        )
        self.assertTrue(MCPClient._looks_like_jsonrpc_probe_rejection(response))
        self.assertFalse(MCPClient._looks_like_jsonrpc_probe_rejection(
            httpx.Response(400, headers={"Content-Type": "text/plain"}, text="Bad request")
        ))
