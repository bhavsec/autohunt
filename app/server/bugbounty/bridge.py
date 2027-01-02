"""Reach native capability tools through validated arguments and inspected egress."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import jsonschema

from autohunt.app.server.bugbounty.components import (
    ARTIFACT_CAPS,
    NETWORK_CAPS,
    catalog,
)
from autohunt.app.server.bugbounty.native import NativeLease, native_binary
from autohunt.app.server.bugbounty.store import require_scope


def validate_arguments(plan, arguments, artifact=None):
    """Reject escape hatches; native HTTP remains independently checked per request."""
    for name, value in arguments.items():
        if name.lower() in {
            "command",
            "cmd",
            "shell",
            "script",
            "code",
            "extra_args",
            "env",
            "environment",
            "proxy",
            "proxy_url",
            "ssl_verify",
            "insecure",
        }:
            raise ValueError("This argument requires its dedicated managed adapter")
        if isinstance(value, dict):
            validate_arguments(plan, value, artifact)
        elif isinstance(value, list):
            for item in value:
                validate_arguments(plan, {name: item}, artifact)
        elif isinstance(value, str):
            if name.lower() in {"query", "cypher", "sql"} and re.search(
                r"\b(?:CREATE|DELETE|MERGE|SET|DROP|INSERT|UPDATE|LOAD|CALL|MUTATION)\b",
                value,
                re.I,
            ):
                raise ValueError(
                    "Only read-only context queries are available in a web research session"
                )
            if value.startswith(("http://", "https://")):
                require_scope(plan, value)
            elif name.lower() in {
                "target",
                "host",
                "domain",
                "hostname",
                "ip",
                "origin",
            }:
                require_scope(plan, value)
            elif name.lower() in {
                "path",
                "file",
                "file_path",
                "binary_path",
                "assembly_path",
                "input_path",
                "directory",
                "repo_path",
            }:
                if not artifact:
                    raise ValueError(
                        "Bind file arguments to an authorized artifact resource"
                    )
                path, base = Path(value).resolve(), Path(artifact["path"]).resolve()
                if path != base and not (base.is_dir() and path.is_relative_to(base)):
                    raise ValueError("File argument is outside the authorized artifact")


async def call(tools, identity, arguments, artifact="", actor="anonymous"):
    from autohunt.app.server.bugbounty.engine import remaining_seconds
    from autohunt.app.server.bugbounty.tools import READ_ONLY

    tools.require_running()
    if tools.job["stage"] in READ_ONLY:
        raise ValueError(
            "This reviewer reads saved evidence; native target actions belong to execution stages"
        )
    if not tools.registry:
        raise ValueError("Capability registry unavailable")
    entries = catalog(tools.registry)["components"]
    entry = next(
        (r for r in entries if r["id"] == identity and r["kind"] == "tool"), None
    )
    if not entry:
        raise ValueError("Unknown qualified tool; inspect bounty_components")
    if entry["status"] in {"blocked", "manual", "unavailable"}:
        raise ValueError(entry["reason"])
    if entry["route"] == "bounty_bbot_recon":
        from autohunt.app.server.bugbounty.recon import execute_bbot, roots

        # Do not silently discard the native tool's target/module options.
        jsonschema.validate(arguments, entry.get("input_schema") or {})
        unknown = set(arguments) - {
            "targets",
            "modules",
            "presets",
            "flags",
            "config",
            "extra_args",
            "graph_api_url",
        }
        if unknown or any(
            arguments.get(k) for k in ("config", "extra_args", "graph_api_url")
        ):
            raise ValueError(
                "Managed recon owns configuration, egress and evidence output; config/extra_args/graph exports need a dedicated resource adapter"
            )

        def strings(value):
            if isinstance(value, str):
                try:
                    value = json.loads(value)
                except ValueError:
                    value = [value]
            if value is None:
                return []
            if not isinstance(value, list) or any(
                not isinstance(item, str) for item in value
            ):
                raise ValueError("Use a list of target/module/preset names")
            return value

        allowed = roots(tools.plan)
        selected = strings(arguments.get("targets"))
        selected = [target.removeprefix("*.") for target in selected]
        if not selected or any(target not in allowed for target in selected):
            raise ValueError(
                "Managed BBOT targets must be reviewed recon roots from bounty_bbot_recon"
            )
        if strings(arguments.get("presets")) not in ([], ["subdomain-enum"]):
            raise ValueError(
                "This recon adapter supports subdomain-enum; use the scoped native web tools for active testing"
            )
        if set(strings(arguments.get("flags"))) - {"passive", "safe", "subdomain-enum"}:
            raise ValueError(
                "Recon runs passive discovery; active web tools have their own scoped routes"
            )
        return await execute_bbot(
            tools, selected, modules=strings(arguments.get("modules")) or None
        )
    cap = entry["capability"]
    owned = tools.store.get("artifact", artifact) if artifact else None
    if cap in ARTIFACT_CAPS and not owned:
        raise ValueError("This tool requires its authorized artifact resource")
    if cap in NETWORK_CAPS:
        raise ValueError(
            "This web session has no owned raw-network/AD/C2 resource contract; tool remains visible but blocked"
        )
    args = dict(arguments)
    validate_arguments(tools.plan, args, owned)
    jsonschema.validate(args, entry.get("input_schema") or {})
    tools.store.get("actor", actor)
    if cap == "web-security" and not entry.get("server"):
        from autohunt.app.server.bugbounty import credentials

        if entry["name"] in credentials.METHODS:
            return await credentials.call(
                tools, identity, entry["name"], {**args, "__owned_actor": actor}
            )
    services = []
    if entry.get("server"):
        if not re.search(
            r"(?:^|_)(?:get|list|search|health|query)(?:_|$)", entry["name"]
        ):
            raise ValueError(
                "This service action requires its explicit owned-service/egress contract; metadata reads are available now"
            )
        if entry["server"] == "hackerone":
            services.append("https://api.hackerone.com/v1/hackers")
        if cap == "huntdeck":
            endpoint = os.environ.get("HUNTDECK_BASE_URL") or os.environ.get(
                "HUNTDECK_API_URL"
            )
            if endpoint:
                services.append(endpoint.rstrip("/") + "/api/v1")
        definition = next(
            d
            for d in tools.registry.capabilities[cap].mcp_server_defs
            if d.name == entry["server"]
        )
        config = definition.to_server_config()
        if getattr(config, "url", None):
            services.append(str(config.url))
        for key in definition.env or {}:
            endpoint = os.environ.get(key, "")
            if key.endswith(("_URL", "_URI")) and endpoint.startswith(
                ("https://", "http://")
            ):
                services.append(endpoint)
    async with NativeLease(
        tools,
        intelligence=tools.job["stage"] == "discovery",
        actor=actor,
        services=services,
    ) as lease:
        result = await lease.run(
            [sys.executable, "-P", "-m", "autohunt.app.server.bugbounty.tool_runner"],
            input_data={
                "capability_path": str(tools.registry.capabilities[cap].path),
                "name": entry["name"],
                "server": entry.get("server"),
                "arguments": args,
            },
            timeout=min(
                tools.store.campaign()["config"]["limits"]["stage_seconds"],
                remaining_seconds(tools.store),
            ),
        )
    proof = tools.capture(json.dumps(result).encode(), kind="native-tool-result")
    tools.store.put(
        "tool_usage",
        {
            "tool": identity,
            "job": tools.job["id"],
            "child": tools.job["child"],
            "exit_code": result["exit_code"],
            "evidence": [proof["id"], *result["evidence"]],
        },
    )
    return {
        "tool": identity,
        "exit_code": result["exit_code"],
        "evidence": proof["id"],
        "execution_evidence": result["evidence"],
        "result": result["stdout"][-50000:],
        "error": result["stderr"][-4000:] if result["exit_code"] else "",
    }


async def command(tools, identity, arguments, artifact="", actor="anonymous"):
    from autohunt.app.server.bugbounty.engine import remaining_seconds
    from autohunt.app.server.bugbounty.tools import READ_ONLY

    tools.require_running()
    if tools.job["stage"] in READ_ONLY:
        raise ValueError("Native commands belong to execution stages")
    entry = next(
        (
            row
            for row in catalog(tools.registry)["components"]
            if row["kind"] == "command" and row["id"] == identity
        ),
        None,
    )
    if not entry:
        raise ValueError("Use a qualified referenced command from bounty_components")
    if entry["status"] in {"blocked", "manual", "unavailable", "requires-adapter"}:
        raise ValueError(entry["reason"])
    if entry["route"] != "bounty_command":
        raise ValueError(entry["reason"])
    owned = tools.store.get("artifact", artifact) if artifact else None
    if entry["capability"] in NETWORK_CAPS:
        raise ValueError("This command requires an owned raw-network/lab contract")
    for value in arguments:
        if not isinstance(value, str) or "\x00" in value:
            raise ValueError(
                "Command arguments are literal strings, not shell expressions"
            )
        if value.startswith(("/", "~")) or ".." in Path(value).parts:
            validate_arguments(tools.plan, {"file_path": value}, owned)
        elif value.startswith(("http://", "https://")):
            require_scope(tools.plan, value)
        if value.split("=", 1)[0].lstrip("-") in {
            "proxy",
            "http-proxy",
            "config",
            "cfile",
            "env",
        }:
            raise ValueError("The runtime owns proxy/configuration overrides")
    binary = native_binary(entry["name"])
    tools.store.get("actor", actor)
    async with NativeLease(
        tools, intelligence=tools.job["stage"] == "discovery", actor=actor
    ) as lease:
        extra = {
            "nuclei": ["-proxy", lease.url, "-duc", "-jsonl", "-ni"],
            "ffuf": ["-x", lease.url],
            "httpx": ["-http-proxy", lease.url, "-json"],
            "katana": ["-proxy", lease.url, "-jsonl"],
            "sqlmap": ["--proxy=" + lease.url, "--batch"],
        }.get(entry["name"], [])
        result = await lease.run(
            [binary, *arguments, *extra],
            timeout=min(
                tools.store.campaign()["config"]["limits"]["stage_seconds"],
                remaining_seconds(tools.store),
            ),
        )
    proof = tools.capture(json.dumps(result).encode(), kind="native-command-result")
    tools.store.put(
        "tool_usage",
        {
            "tool": identity,
            "job": tools.job["id"],
            "child": tools.job["child"],
            "exit_code": result["exit_code"],
            "evidence": [proof["id"], *result["evidence"]],
        },
    )
    return {
        "command": identity,
        "exit_code": result["exit_code"],
        "evidence": proof["id"],
        "execution_evidence": result["evidence"],
        "result": result["stdout"][-50000:],
        "error": result["stderr"][-4000:] if result["exit_code"] else "",
    }


async def script(tools, identity, arguments, artifact="", actor="anonymous"):
    import hashlib

    from autohunt.app.server.bugbounty.components import CRYPTO
    from autohunt.app.server.bugbounty.engine import remaining_seconds
    from autohunt.app.server.bugbounty.tools import READ_ONLY

    tools.require_running()
    if tools.job["stage"] in READ_ONLY:
        raise ValueError("This reviewer uses saved evidence")
    entry = next(
        (
            r
            for r in catalog(tools.registry)["components"]
            if r["id"] == identity and r["kind"] == "script"
        ),
        None,
    )
    if not entry:
        raise ValueError("Use an exact packaged script ID from bounty_components")
    if entry["status"] in {"manual", "blocked"}:
        raise ValueError(entry["reason"])
    if entry["capability"] in NETWORK_CAPS:
        raise ValueError("This script requires its owned raw-network/lab contract")
    cap = tools.registry.capabilities[entry["capability"]]
    path = (cap.path / entry["name"]).resolve()
    if not path.is_relative_to(cap.path.resolve()):
        raise ValueError("Packaged script escapes the capability")
    content = path.read_bytes()
    if CRYPTO.search(path.name):
        raise ValueError("Cryptographic cracking scripts are not enabled")
    owned = tools.store.get("artifact", artifact) if artifact else None
    for argument in arguments:
        if not isinstance(argument, str) or "\x00" in argument:
            raise ValueError("Use literal argv strings")
        if argument.startswith(("http://", "https://")):
            require_scope(tools.plan, argument)
        elif argument.startswith(("/", "~")) or ".." in Path(argument).parts:
            validate_arguments(tools.plan, {"file_path": argument}, owned)
    async with NativeLease(tools, actor=actor) as lease:
        interpreter = sys.executable if path.suffix == ".py" else "/bin/bash"
        result = await lease.run(
            [interpreter, str(path), *arguments],
            timeout=min(
                tools.store.campaign()["config"]["limits"]["stage_seconds"],
                remaining_seconds(tools.store),
            ),
        )
    proof = tools.capture(json.dumps(result).encode(), kind="packaged-script-result")
    tools.store.put(
        "tool_usage",
        {
            "tool": identity,
            "job": tools.job["id"],
            "child": tools.job["child"],
            "source_sha256": hashlib.sha256(content).hexdigest(),
            "exit_code": result["exit_code"],
            "evidence": [proof["id"], *result["evidence"]],
        },
    )
    return {
        "script": identity,
        "evidence": proof["id"],
        "execution_evidence": result["evidence"],
        "exit_code": result["exit_code"],
        "result": result["stdout"][-50000:],
        "error": result["stderr"][-4000:] if result["exit_code"] else "",
    }
