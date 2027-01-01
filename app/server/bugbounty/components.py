"""Complete workflow component inventory and explicit execution routes."""

from __future__ import annotations

import ast
import re
import shlex
from collections import Counter
from pathlib import Path

from autohunt.app.server.bugbounty.native import native_binary

CRYPTO = re.compile(
    r"hashcat|(?:^|_)john(?:_the_ripper)?(?:_|$)|password_crack|crack_hash|decrypt|rsactftool",
    re.I,
)
MANUAL = re.compile(
    r"(?:^|_)(?:submit|send|reply|deploy|delete|destroy|remove|shutdown|terminate|purge)(?:_|$)|create_(?:issue|ticket|report)|add_comment|execute_command|execute_shell|run_shell",
    re.I,
)
ARTIFACT_CAPS = {
    "binary-analysis",
    "dotnet-reversing",
    "android-apk-research",
    "memory-forensics",
    "ios-forensics",
    "source-code-analysis-worker-template",
}
NETWORK_CAPS = {
    "network-ops",
    "bloodhound",
    "bloodhound-enterprise",
    "mythic-c2",
    "mythic-c2-readonly",
    "sliver-c2",
}
INTERPRETERS = {
    "bash",
    "sh",
    "zsh",
    "fish",
    "python",
    "python3",
    "node",
    "perl",
    "ruby",
    "osascript",
    "powershell",
    "pwsh",
}
SHELL_WORDS = {
    "if",
    "then",
    "else",
    "fi",
    "for",
    "do",
    "done",
    "while",
    "function",
    "export",
    "source",
    "return",
    "echo",
    "printf",
    "exit",
    "local",
    "read",
}


def skill_commands(directory):
    from markdown_it import MarkdownIt

    names = set()
    for path in directory.rglob("*.md"):
        text = path.read_text(errors="replace")
        for token in re.findall(r"`([a-z][a-z0-9_.+-]*)`", text):
            if native_binary(token):
                names.add(token)
        for token in MarkdownIt().parse(text):
            if token.type != "fence" or token.info.strip().split(" ", 1)[0] not in {
                "bash",
                "sh",
                "shell",
                "console",
                "zsh",
            }:
                continue
            heredoc, continued = None, False
            for line in token.content.splitlines():
                if heredoc:
                    if line.strip() == heredoc:
                        heredoc = None
                    continue
                marker = re.search(r"<<-?\s*['\"]?([A-Za-z_][A-Za-z_0-9]*)", line)
                if marker:
                    heredoc = marker[1]
                previous, continued = continued, line.rstrip().endswith("\\")
                if previous:
                    continue
                try:
                    lexer = shlex.shlex(
                        line.removeprefix("$ "), posix=True, punctuation_chars="|;&"
                    )
                    lexer.whitespace_split = True
                    words = list(lexer)
                except ValueError:
                    continue
                expect = True
                for word in words:
                    if word in {"|", "||", "&&", ";"}:
                        expect = True
                    elif expect:
                        if re.match(r"^[A-Za-z_]\w*=", word):
                            continue
                        expect = False
                        if (
                            re.fullmatch(r"[a-z][a-z0-9_.+-]*", word)
                            and word not in SHELL_WORDS
                        ):
                            names.add(word)
    return names


def public_schema(value):
    if isinstance(value, dict):
        return {
            k: (
                {name: public_schema(schema) for name, schema in v.items()}
                if k in {"properties", "$defs", "definitions"}
                else public_schema(v)
            )
            for k, v in value.items()
            if k not in {"default", "examples"}
        }
    if isinstance(value, list):
        return [public_schema(v) for v in value]
    return value


def route(capability, name):
    if CRYPTO.search(name):
        return "blocked", "Cryptographic cracking is not enabled", None
    if MANUAL.search(name):
        return (
            "manual",
            "Requires its explicit operator action; autonomous submission/messages/shells are unavailable",
            None,
        )
    if name == "run_bbot_scan":
        return (
            "managed",
            "Installed BBOT and the owned inspected-network adapter",
            "bounty_bbot_recon",
        )
    if capability in ARTIFACT_CAPS:
        return (
            "conditional",
            "An authorized artifact resource and installed native dependencies",
            "bounty_tool_call",
        )
    if capability in NETWORK_CAPS:
        return (
            "conditional",
            "An owned network/lab resource; raw protocols are not permitted by a web-only contract",
            "bounty_tool_call",
        )
    return (
        "conditional",
        "The tool's configured service/dependencies and session-bound arguments",
        "bounty_tool_call",
    )


def declarations(path):
    """Recover declared names even when an optional dependency prevents import."""
    try:
        tree = ast.parse(path.read_text())
    except (OSError, SyntaxError):
        return []
    names = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            call = decorator if isinstance(decorator, ast.Call) else None
            target = call.func if call else decorator
            label = (
                target.attr
                if isinstance(target, ast.Attribute)
                else getattr(target, "id", "")
            )
            if label not in {"tool", "tool_method"}:
                continue
            name = node.name
            for kw in call.keywords if call else []:
                if (
                    kw.arg == "name"
                    and isinstance(kw.value, ast.Constant)
                    and isinstance(kw.value.value, str)
                ):
                    name = kw.value.value
            names.append(name)
    return sorted(set(names))


def catalog(registry):
    if registry is None:
        return {
            "components": [],
            "totals": {},
            "enumeration_complete": False,
            "reason": "Capability registry unavailable",
        }
    rows = []
    for cap_name, cap in sorted(registry.capabilities.items()):
        rows.append(
            {
                "id": cap_name,
                "kind": "capability",
                "capability": cap_name,
                "name": cap_name,
                "status": "registered",
                "route": "workflow specialists and native tools",
            }
        )
        loaded = {}
        try:
            for item in cap.tools:
                for tool in item.get_tools() if hasattr(item, "get_tools") else [item]:
                    loaded[tool.name] = tool
        except Exception as exc:
            rows.append(
                {
                    "id": cap_name + ":load",
                    "kind": "health",
                    "capability": cap_name,
                    "status": "blocked",
                    "reason": type(exc).__name__,
                }
            )
        source_names = set()
        # Loader export rules, including explicit empty lists and private helpers.
        from autohunt.capabilities.loader import _python_export_paths

        for path in _python_export_paths(cap.path, cap.manifest.tools, "tools/"):
            source_names.update(declarations(path))
        for name in sorted(source_names | loaded.keys()):
            tool = loaded.get(name)
            status, reason, adapter = route(cap_name, name)
            row = {
                "id": cap_name + ":" + name,
                "kind": "tool",
                "capability": cap_name,
                "name": name,
                "status": status if tool else "unavailable",
                "reason": reason
                if tool
                else "Declared tool did not load; inspect capability component health",
                "route": adapter,
                "transport": "python",
            }
            if tool and status != "blocked":
                row.update(
                    wire_name=tool.wire_name,
                    input_schema=public_schema(tool.parameters_schema),
                )
            rows.append(row)
        for definition in cap.agents:
            rows.append(
                {
                    "id": f"{cap_name}:agent:{definition.name}",
                    "kind": "agent",
                    "capability": cap_name,
                    "name": definition.name,
                    "status": "reference"
                    if definition.name.endswith("-catalog")
                    else "available",
                    "route": "bounty_specialist",
                }
            )
        for definition in cap.worker_defs:
            rows.append(
                {
                    "id": f"{cap_name}:worker:{definition.name}",
                    "kind": "worker",
                    "capability": cap_name,
                    "name": definition.name,
                    "status": "conditional",
                    "route": "session-owned coordinator",
                    "reason": "Worker lifecycle requires its owned service/lab contract; global worker processes are not silently started",
                }
            )
        for definition in cap.mcp_server_defs:
            server_id = f"{cap_name}:{definition.name}"
            manager = getattr(registry, "mcp_manager", None)
            detail = (
                manager.get_server_detail(cap_name, definition.name)
                if manager
                else None
            )
            remote = (detail or {}).get("tools") or []
            rows.append(
                {
                    "id": server_id,
                    "kind": "mcp",
                    "capability": cap_name,
                    "name": definition.name,
                    "status": (detail or {}).get("status", "unavailable"),
                    "exports_enumerated": (detail or {}).get("status") == "connected",
                    "route": "bounty_tool_call",
                    "reason": "Existing service settings are preserved; disconnected server exports cannot be claimed as enumerated"
                    if not remote
                    else "Native calls use a session-owned connection",
                }
            )
            declared = set()
            for argument in definition.args or []:
                path = Path(argument)
                if path.suffix == ".py" and path.is_file():
                    declared.update(declarations(path))
            connected = {tool["name"]: tool for tool in remote}
            for name in sorted(declared | connected.keys()):
                status, reason, adapter = route(cap_name, name)
                rows.append(
                    {
                        "id": server_id + ":" + name,
                        "kind": "tool",
                        "capability": cap_name,
                        "server": definition.name,
                        "name": name,
                        "transport": "mcp",
                        "status": status if name in connected else "unavailable",
                        "reason": reason
                        if name in connected
                        else "Service or required configuration is unavailable",
                        "route": adapter,
                        **(
                            {
                                "input_schema": public_schema(
                                    connected[name].get("input_schema", {})
                                )
                            }
                            if name in connected and status != "blocked"
                            else {}
                        ),
                    }
                )
        for path in _python_export_paths(cap.path, cap.manifest.hooks, "hooks/"):
            rows.append(
                {
                    "id": f"{cap_name}:hook:{path.stem}",
                    "kind": "hook",
                    "capability": cap_name,
                    "name": path.stem,
                    "status": "governed",
                    "route": "session governance",
                    "reason": "Native exports do not bypass shared budgets, consent or credential boundaries",
                }
            )
        commands = set()
        for directory in cap.skills_paths or []:
            commands.update(skill_commands(directory))
        for command in sorted(commands):
            status, reason, _ = route(cap_name, command)
            if command in INTERPRETERS:
                status, reason = (
                    "conditional",
                    "Bind the interpreter to a packaged capability script with bounty_script; inline execution is unavailable",
                )
            elif status not in {"blocked", "manual"} and not native_binary(command):
                status, reason = (
                    "unavailable",
                    "Referenced CLI is not installed or is outside the runtime PATH",
                )
            rows.append(
                {
                    "id": f"{cap_name}:command:{command}",
                    "kind": "command",
                    "capability": cap_name,
                    "name": command,
                    "status": status,
                    "reason": reason,
                    "route": "bounty_script"
                    if command in INTERPRETERS
                    else "bounty_command",
                }
            )
        script_roots = [cap.path / "scripts", *(cap.skills_paths or [])]
        for folder in script_roots:
            if not folder.exists():
                continue
            for path in sorted(folder.rglob("*")):
                if path.suffix not in {".py", ".sh"} or path.name.startswith("_"):
                    continue
                relative = str(path.relative_to(cap.path))
                status, reason, _ = route(cap_name, relative)
                if "install" in path.name.lower():
                    status, reason = (
                        "manual",
                        "Host dependency setup is separate from autonomous target execution",
                    )
                rows.append(
                    {
                        "id": f"{cap_name}:script:{relative}",
                        "kind": "script",
                        "capability": cap_name,
                        "name": relative,
                        "status": status,
                        "reason": reason,
                        "route": "bounty_script",
                    }
                )
    for skill in registry.all_skills():
        rows.append(
            {
                "id": skill.qualified_id,
                "kind": "skill",
                "capability": skill.namespace[0] if skill.namespace else "autohunt",
                "name": skill.qualified_id,
                "description": skill.description,
                "status": "available",
                "route": "bounty_skill",
            }
        )
    return {
        "components": rows,
        "totals": dict(Counter(row["kind"] for row in rows)),
        "enumeration_complete": all(
            row.get("exports_enumerated", False) for row in rows if row["kind"] == "mcp"
        ),
        "coverage_definition": "Inventory/route availability, not proof that every tool executed or every vulnerability was tested",
    }
