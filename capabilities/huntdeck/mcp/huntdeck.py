#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = ["fastmcp>=2.0", "httpx>=0.28"]
# ///
"""Read-only HuntDeck MCP bridge. All HTTP goes to the configured HuntDeck.

No platform keys, database mounts, polls, claims, invitations, submissions or
comments are needed. Query filters are checked against the running API's
OpenAPI contract. Program policy text is never silently truncated.
"""

from __future__ import annotations

import asyncio
import json
import os
from contextlib import asynccontextmanager
from typing import Any, Literal
from urllib.parse import quote

import httpx
from fastmcp import FastMCP

DEFAULT_URL = "http://127.0.0.1:8080"
MAX_PAGE = 100
MAX_OUTPUT_CHARS = 200_000
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}
ROUTES = {
    "status": "/api/v1/status",
    "board": "/api/v1/board",
    "programs": "/api/v2/programs",
    "program": "/api/v2/programs/{platform}/{handle}",
    "targets": "/api/v1/targets",
    "match": "/api/v1/match",
    "changes": "/api/v1/changes",
    "disclosed": "/api/v1/disclosed",
    "reports": "/api/v1/reports",
    "analytics": "/api/v1/reports/analytics",
    "stats": "/api/v1/stats",
    "platforms": "/api/v1/stats/platforms",
    "platform": "/api/v1/stats/platforms/{platform}",
    "paid": "/api/v1/paid",
    "invites": "/api/v1/invites",
}


class HuntDeckClient:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        url = httpx.URL(os.environ.get("HUNTDECK_BASE_URL") or DEFAULT_URL)
        if url.scheme not in {"http", "https"} or not url.host or url.userinfo:
            raise ValueError("HUNTDECK_BASE_URL must be an HTTP(S) service origin without credentials")
        if url.path not in {"", "/"} or url.query or url.fragment:
            raise ValueError("HUNTDECK_BASE_URL must omit /api/v1, query strings and fragments")
        timeout = float(os.environ.get("HUNTDECK_TIMEOUT") or "30")
        if not 1 <= timeout <= 120:
            raise ValueError("HUNTDECK_TIMEOUT must be between 1 and 120 seconds")
        self.url = str(url).rstrip("/")
        self.http = client or httpx.AsyncClient(
            base_url=self.url, timeout=timeout, trust_env=False, follow_redirects=False,
            headers={"Accept": "application/json"},
        )
        self.spec: dict[str, Any] | None = None
        self.routes = dict(ROUTES)
        self._lock = asyncio.Lock()

    async def close(self) -> None:
        await self.http.aclose()

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        try:
            response = await self.http.get(path, params=params)
        except httpx.RequestError as exc:
            # Do not put private handles, query strings or response bodies into logs.
            raise RuntimeError("HuntDeck is unreachable; check HUNTDECK_BASE_URL and the service") from exc
        if response.status_code != 200:
            raise RuntimeError(f"HuntDeck returned HTTP {response.status_code}")
        try:
            return response.json()
        except ValueError as exc:
            raise RuntimeError("HuntDeck returned a non-JSON API response") from exc

    async def initialize(self) -> None:
        async with self._lock:
            if self.spec is not None:
                return
            health = await self._get("/healthz")
            if not isinstance(health, dict) or health.get("status") != "ok":
                raise RuntimeError("HuntDeck health check is not OK")
            spec = await self._get("/api/v1/openapi.json")
            if not isinstance(spec, dict) or "/api/v1/programs" not in spec.get("paths", {}):
                raise RuntimeError("The configured service does not expose HuntDeck's program API")
            if "/api/v2/programs" not in spec["paths"]:
                self.routes["programs"] = "/api/v1/programs"
                self.routes["program"] = "/api/v1/programs/{platform}/{handle}"
            self.spec = spec

    def _resolve(self, value: dict[str, Any]) -> dict[str, Any]:
        if "$ref" not in value:
            return value
        ref = value["$ref"]
        if not isinstance(ref, str) or not ref.startswith("#/"):
            raise ValueError("Only local OpenAPI references are supported")
        node: Any = self.spec
        for key in ref[2:].split("/"):
            node = node[key.replace("~1", "/").replace("~0", "~")]
        return node

    def parameters(self, endpoint: str) -> dict[str, dict[str, Any]]:
        assert self.spec is not None
        path = self.routes[endpoint]
        definition = self.spec["paths"].get(path, {})
        if "get" not in definition:
            raise ValueError(f"This HuntDeck version does not expose {endpoint}")
        parameters = [*definition.get("parameters", []), *definition["get"].get("parameters", [])]
        return {
            p["name"]: p for entry in parameters
            if (p := self._resolve(entry)).get("in") == "query"
        }

    def _query(self, endpoint: str, filters: dict[str, Any] | None) -> dict[str, str]:
        rules = self.parameters(endpoint)
        values = dict(filters or {})
        unknown = set(values) - set(rules)
        if unknown:
            raise ValueError("Unsupported HuntDeck filters: " + ", ".join(sorted(unknown)))
        if "limit" in rules:
            values.setdefault("limit", 25)
            values.setdefault("offset", 0)
        result = {}
        for name, value in values.items():
            if value is None:
                continue
            schema = self._resolve(rules[name].get("schema", {}))
            kind = schema.get("type")
            if isinstance(value, dict) or isinstance(value, list) and kind != "array":
                raise ValueError(f"Invalid value type for {name}")
            if kind in {"integer", "number"}:
                if isinstance(value, bool):
                    raise ValueError(f"{name} must be a number")
                try:
                    number = float(value)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{name} must be a number") from exc
                if kind == "integer" and not number.is_integer():
                    raise ValueError(f"{name} must be an integer")
                minimum = schema.get("minimum", float("-inf"))
                maximum = min(schema.get("maximum", float("inf")), MAX_PAGE) if name == "limit" else schema.get("maximum", float("inf"))
                if not minimum <= number <= maximum:
                    raise ValueError(f"{name} is outside its supported range (page limit: {MAX_PAGE})")
                value = int(number) if kind == "integer" else number
            elif kind == "array":
                values_list = value if isinstance(value, list) else str(value).split(",")
                if any(not isinstance(item, str) for item in values_list):
                    raise ValueError(f"{name} must contain strings")
                choices = self._resolve(schema.get("items", {})).get("enum")
                if choices and any(item not in choices for item in values_list):
                    raise ValueError(f"Unsupported {name}; allowed values: {', '.join(choices)}")
                value = ",".join(values_list)
            elif not isinstance(value, (str, int, float, bool)):
                raise ValueError(f"Invalid value type for {name}")
            if isinstance(value, bool):
                value = "1" if value else "0"
            if choices := schema.get("enum"):
                if str(value) not in choices:
                    raise ValueError(f"Unsupported {name}; allowed values: {', '.join(map(str, choices))}")
            result[name] = str(value)
        for name, rule in rules.items():
            if rule.get("required") and name not in result:
                raise ValueError(f"Missing required HuntDeck filter: {name}")
        return result

    @staticmethod
    def _segment(value: str) -> str:
        if not value or value in {".", ".."} or any(char in value for char in ("/", "\\", "\x00", "%")):
            raise ValueError("Invalid HuntDeck platform or handle")
        return quote(value, safe="")

    async def query(
        self, endpoint: str, filters: dict[str, Any] | None = None, **segments: str,
    ) -> dict[str, Any]:
        await self.initialize()
        if endpoint not in self.routes:
            raise ValueError("Unsupported HuntDeck endpoint")
        params = self._query(endpoint, filters)
        path = self.routes[endpoint].format(**{key: self._segment(value) for key, value in segments.items()})
        data = await self._get(path, params)
        result: dict[str, Any] = {"source": "huntdeck", "endpoint": endpoint, "data": data}
        if isinstance(data, dict) and isinstance(data.get("total"), int) and "limit" in params:
            total, limit, offset = data["total"], int(params["limit"]), int(params.get("offset", 0))
            more = offset + limit < total
            result["pagination"] = {
                "total": total, "limit": limit, "offset": offset, "has_more": more,
                "next_offset": offset + limit if more else None,
            }
        return result


_client: HuntDeckClient | None = None


async def client() -> HuntDeckClient:
    global _client
    if _client is None:
        _client = HuntDeckClient()
    await _client.initialize()
    return _client


def bounded(result: dict[str, Any]) -> dict[str, Any]:
    if len(json.dumps(result, ensure_ascii=False, default=str)) > MAX_OUTPUT_CHARS:
        raise ValueError("HuntDeck response is too large; choose a smaller page or narrower program section. No policy text was truncated.")
    return result


@asynccontextmanager
async def lifespan(server: FastMCP):
    global _client
    try:
        await client()
        yield {}
    finally:
        if _client is not None:
            await _client.close()
            _client = None


mcp = FastMCP("huntdeck", lifespan=lifespan, instructions=(
    "Read-only access to the operator's HuntDeck. Use huntdeck_api to discover filters. "
    "Lists default to 25 rows, maximum 100. Preserve freshness and unknown/null numbers. "
    "Disclosed reports provide metadata, links and optional summaries, not guaranteed full write-ups."
))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_api(endpoint: str = "programs") -> dict[str, Any]:
    """Describe a read-only endpoint's supported query filters and enum values."""
    api = await client()
    if endpoint not in api.routes:
        raise ValueError("Endpoint must be one of: " + ", ".join(api.routes))
    return {"endpoint": endpoint, "path": api.routes[endpoint], "filters": api.parameters(endpoint), "max_page": MAX_PAGE, "available_endpoints": list(api.routes)}


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_health() -> dict[str, Any]:
    """Check HuntDeck health and read stored platform/poll status. Starts no polls."""
    api = await client()
    return bounded(await api.query("status"))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_board() -> dict[str, Any]:
    """Read HuntDeck's existing hunt-board summary and target-prioritization data."""
    return bounded(await (await client()).query("board"))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_programs(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """List programs with freshness. Filters include q, platform, bounty, visibility,
    state, sort=huntscore, apps, api, creds, limit and offset. See huntdeck_api.
    """
    return bounded(await (await client()).query("programs", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_program(
    platform: str, handle: str,
    section: Literal["overview", "policy", "scope", "reports", "all"] = "overview",
    limit: int = 50, offset: int = 0,
) -> dict[str, Any]:
    """Read a program. Policy includes the full brief, exclusions and testing rules.
    Overview omits scope/report arrays; scope and reports sections are paginated.
    Platform names include hackerone, bugcrowd, intigriti, yeswehack and independent.
    """
    if not 1 <= limit <= MAX_PAGE or offset < 0:
        raise ValueError("Use limit 1-100 and a non-negative offset")
    result = await (await client()).query("program", platform=platform, handle=handle)
    program = result["data"]
    if not isinstance(program, dict):
        raise RuntimeError("HuntDeck returned an invalid program response")
    heavy = {"scope", "disclosed_reports", "accepted_reports", "resolved_reports"}
    if section == "overview":
        result["data"] = {key: value for key, value in program.items() if key not in heavy}
        result["omitted_sections"] = sorted(heavy & program.keys())
    elif section == "policy":
        fields = {"platform", "handle", "name", "url", "state", "private", "brief", "testing_rules", "requirements", "facts", "announcements", "last_synced_at", "scope_checked_at", "scope_synced_at", "scope_unavailable_at"}
        result["data"] = {key: value for key, value in program.items() if key in fields}
    elif section == "scope":
        scope = program.get("scope")
        if not isinstance(scope, list):
            raise RuntimeError("HuntDeck scope is unavailable; do not treat it as an empty allowed scope")
        result["data"] = {key: value for key, value in program.items() if key in {"platform", "handle", "testing_rules", "scope_checked_at", "scope_synced_at", "scope_unavailable_at"}}
        result["data"]["scope"] = scope[offset:offset + limit]
        result["pagination"] = {"total": len(scope), "limit": limit, "offset": offset, "has_more": offset + limit < len(scope), "next_offset": offset + limit if offset + limit < len(scope) else None}
    elif section == "reports":
        result["data"] = {key: value for key, value in program.items() if key in heavy - {"scope"}}
        result["pagination"] = {}
        for name, value in result["data"].items():
            if isinstance(value, dict) and isinstance(value.get("reports"), list):
                rows = value["reports"]
                result["data"][name] = {**value, "reports": rows[offset:offset + limit]}
                result["pagination"][name] = {"available": len(rows), "total": value.get("total"), "limit": limit, "offset": offset, "has_more": offset + limit < len(rows)}
    result["section"] = section
    return bounded(result)


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_targets(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read scope targets. Filters: kind, scope=in/out, platform, bounty, q, sort=best,
    limit, offset. Kind defaults to all. JSON is enforced; this does not scan targets.
    """
    return bounded(await (await client()).query("targets", {"kind": "all", **(filters or {}), "format": "json"}))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_match(host: str) -> dict[str, Any]:
    """Match a host against stored scope and exclusions. Also inspect program rules
    and freshness before testing; a match is not authorization to run tools.
    """
    return bounded(await (await client()).query("match", {"host": host}))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_changes(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read scope/policy/reward changes. Filters include since, program=platform/handle,
    kind, field, platform, limit, offset. New scope can include exclusion changes.
    """
    return bounded(await (await client()).query("changes", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_disclosed(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Search disclosed report records, links and optional summaries. Filters:
    q, platform, severity, weakness, paid, since, sort, limit, offset. These are
    references, not proof of a new finding or a guaranteed full-text corpus.
    """
    return bounded(await (await client()).query("disclosed", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_reports(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read your stored report status/payment metadata. Filters include
    status=you/stale/unpaid/valid/duplicate/all, platform, state, severity, q,
    since, year, sort, limit, offset. Write-ups and comments are not included.
    """
    return bounded(await (await client()).query("reports", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_analytics(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read HuntDeck report/earnings analytics; range=all/month/3m/12m/year/lastyear,
    or from/to date filters. Does not infer unknown amounts as zero.
    """
    return bounded(await (await client()).query("analytics", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_stats(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read program statistics with HuntDeck filters. See huntdeck_api('stats')."""
    return bounded(await (await client()).query("stats", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_platform_stats(platform: str | None = None, filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read all-platform statistics, or a platform's statistics and program page."""
    api = await client()
    return bounded(await api.query("platform", filters, platform=platform)) if platform else bounded(await api.query("platforms", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_paid(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read the existing paid-report feed. Filters: q, platform, visibility, min,
    disclosed, since, sort, limit, offset. Makes no payment or platform write.
    """
    return bounded(await (await client()).query("paid", filters))


@mcp.tool(annotations=READ_ONLY)
async def huntdeck_invites(filters: dict[str, Any] | None = None) -> dict[str, Any]:
    """List invitation metadata using HuntDeck filters. Accepts no invitations."""
    return bounded(await (await client()).query("invites", filters))


if __name__ == "__main__":
    mcp.run()
