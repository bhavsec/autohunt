"""Bind server-issued lab tokens to an owned actor without inline auth headers."""

import json
from urllib.parse import urlsplit

from autohunt.app.server.research import digest


def origin(url):
    value = urlsplit(url)
    return value.scheme + "://" + value.netloc


def path(tools, actor, url):
    scope = tools.job["child"] if tools.job["stage"] == "replay" else "shared"
    return tools.store.root / (
        "auth-binding-" + digest([actor, scope, origin(url)])[:24] + ".json"
    )


def headers(tools, actor, url):
    if tools.plan.get("source") != "bbctf" or actor == "anonymous":
        return {}
    account = tools.store.get("actor", actor)
    if origin(account.get("origin", "")) != origin(url):
        return {}
    vault = path(tools, actor, url)
    if vault.is_symlink():
        raise ValueError("Authentication binding cannot be a symlink")
    return json.loads(vault.read_text())["headers"] if vault.exists() else {}


async def bind(
    tools, actor, evidence, token_path, scheme="Bearer", header="Authorization"
):
    from autohunt.app.server.bugbounty.engine import atomic_json, freshness
    from autohunt.app.server.bugbounty.store import require_scope

    tools.require_running()
    if tools.plan.get("source") != "bbctf" or actor == "anonymous":
        raise ValueError("Automatic token binding requires a named owned-lab actor")
    if header not in {"Authorization", "X-API-Key"} or scheme not in {
        "Bearer",
        "Token",
        "raw",
    }:
        raise ValueError(
            "Use Authorization or X-API-Key with Bearer, Token or raw format"
        )
    if not token_path or any(not isinstance(key, str) or not key for key in token_path):
        raise ValueError("token_path must select the token in a JSON response body")
    account = tools.store.get("actor", actor)
    if not account.get("origin"):
        raise ValueError(
            "This actor has no application origin. Update its actor record with "
            "bounty_record(kind='actor', data={'id': actor, 'origin': login_origin}) "
            "using the in-scope login URL, then bind the same response evidence."
        )
    proof = tools.store.evidence(
        [evidence], child=tools.job["child"] if tools.job["stage"] == "replay" else None
    )[0]
    url = require_scope(tools.plan, proof.get("url") or "")
    if proof.get("kind") != "http" or not proof.get("execution"):
        raise ValueError(
            "Use completed HTTP authentication response evidence returned by bounty_http. "
            "Tool-output, browser and generated artifacts cannot bind authentication."
        )
    if proof.get("actor") != actor:
        raise ValueError(
            f"Authentication evidence belongs to actor {proof.get('actor')!r}, "
            f"not {actor!r}. Make the login request with actor={actor!r}, then "
            "bind that response's evidence ID. Evidence cannot be transferred between actors."
        )
    if origin(account["origin"]) != origin(url):
        raise ValueError(
            "Authentication evidence origin does not match this actor's bound origin. "
            "Use a login response from the actor's exact application origin."
        )
    execution = tools.store.get("execution", proof["execution"])
    payload = json.loads((tools.store.root / proof["path"]).read_bytes())
    if (
        execution.get("state") != "completed"
        or execution.get("evidence") != proof["id"]
        or proof.get("method") != "POST"
        or not isinstance(payload.get("status"), int)
        or not 200 <= payload["status"] < 300
    ):
        raise ValueError("Use a successful completed POST login response")
    token = json.loads(payload["body"])
    try:
        for key in token_path:
            token = token[key]
    except (KeyError, TypeError):
        raise ValueError("The JSON response does not contain this token_path") from None
    if (
        not isinstance(token, str)
        or not token
        or len(token) > 16384
        or any(character in token for character in "\r\n\x00")
    ):
        raise ValueError("The selected response field is not a valid header token")
    await freshness(tools.plan)
    vault = path(tools, actor, url)
    if vault.is_symlink():
        raise ValueError("Authentication binding cannot be a symlink")
    previous = json.loads(vault.read_text()) if vault.exists() else {"headers": {}}
    value = token if scheme == "raw" else scheme + " " + token
    atomic_json(vault, {"headers": {**previous["headers"], header: value}})
    metadata = tools.store.put(
        "auth_binding",
        {
            "actor": actor,
            "origin": origin(url),
            "header": header,
            "evidence": [evidence],
        },
        digest(
            [
                actor,
                origin(url),
                header,
                tools.job["child"] if tools.job["stage"] == "replay" else "shared",
            ]
        )[:24],
    )
    tools.store.event(
        "auth.bound", {"actor": actor, "evidence": evidence, "header": header}
    )
    return {
        "bound": True,
        "binding": metadata,
        "replaced": header in previous["headers"],
        "secret_returned": False,
    }
