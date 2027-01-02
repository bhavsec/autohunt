"""Persist the audited credential formatter's data within its owning campaign."""

import asyncio
import inspect
import json
from urllib.parse import urlsplit

from autohunt.app.server import research

METHODS = {
    "store_credential",
    "get_credential",
    "list_credentials",
    "delete_credential",
}
LOCKS = {}


async def call(tools, identity, name, arguments):
    from autohunt.app.server.bugbounty.engine import atomic_json

    capability = tools.registry.capabilities["web-security"]
    source = next(
        (
            candidate
            for item in capability.tools
            for candidate in (item, getattr(getattr(item, "fn", None), "__self__", None))
            if type(candidate).__name__ == "CredentialStore"
        ),
        None,
    )
    if source is None or name not in METHODS:
        raise ValueError("The installed credential formatter is unavailable")
    parsed = urlsplit(tools.job.get("asset") or tools.plan["target"]["identifier"])
    actor = arguments.pop("__owned_actor", "anonymous")
    scope = tools.job["child"] if tools.job["stage"] == "replay" else "shared"
    namespace = research.digest([actor, scope, parsed.scheme, parsed.netloc])[:24]
    path = tools.store.root / ("credential-vault-" + namespace + ".json")
    if path.is_symlink():
        raise ValueError("Credential vault cannot be a symlink")
    async with LOCKS.setdefault(str(path), asyncio.Lock()):
        formatter = type(source)()
        formatter._store = json.loads(path.read_text()) if path.exists() else {}
        selected = next(tool for tool in formatter.get_tools() if tool.name == name)
        result = selected.fn(**arguments)
        if inspect.isawaitable(result):
            result = await result
        if name in {"store_credential", "delete_credential"}:
            atomic_json(path, formatter._store)
        failed = isinstance(result, str) and result.startswith("Error:")
        proof = tools.capture(
            research.canonical({"result": result}), kind="local-credential-result"
        )
        tools.store.put(
            "tool_usage",
            {
                "tool": identity,
                "job": tools.job["id"],
                "child": tools.job["child"],
                "status": "error" if failed else "completed",
                "evidence": [proof["id"]],
            },
        )
        return {
            "tool": identity,
            "exit_code": 1 if failed else 0,
            "evidence": proof["id"],
            "execution_evidence": [],
            "result": json.dumps({"result": result}),
            "error": "Credential operation failed" if failed else "",
        }
