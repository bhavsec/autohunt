"""Standalone mitmdump addon. Authorization remains in the owning runtime."""

import asyncio
import json
import os
import urllib.request

from mitmproxy import http


def exchange(path, payload):
    request = urllib.request.Request(
        os.environ["AUTOHUNT_TOOL_BROKER"] + path,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": os.environ["AUTOHUNT_TOOL_TOKEN"],
        },
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        return json.load(response)


async def http_connect(flow):
    try:
        result = await asyncio.to_thread(
            exchange, "/connect", {"host": flow.request.host, "port": flow.request.port}
        )
        if not result.get("allowed"):
            flow.response = http.Response.make(
                403, b"AutoHunt: tunnel outside the reviewed contract"
            )
    except Exception:
        flow.response = http.Response.make(
            503, b"AutoHunt: tunnel authorization unavailable"
        )


def tcp_start(flow):
    flow.kill()


def udp_start(flow):
    flow.kill()


def websocket_start(flow):
    flow.kill()


async def request(flow):
    try:
        # blasthttp forwards HTTPS as origin-form HTTP through a local proxy.
        # Restore the original scheme before scope checks/upstream selection.
        # This transport hint grants no authority and never goes upstream.
        https = flow.request.headers.pop("X-AutoHunt-HTTPS", "") == "1"
        if (https or flow.client_conn.tls) and flow.request.scheme == "http":
            flow.request.scheme = "https"
            address = flow.server_conn.address
            if flow.request.port == 80:
                flow.request.port = address[1] if address and address[1] != 80 else 443
        if (
            flow.request.host == "autohunt-assets.invalid"
            and flow.request.path == "/cloudcheck"
        ):
            result = await asyncio.to_thread(exchange, "/asset", {"name": "cloudcheck"})
            flow.response = http.Response.make(
                200 if "body" in result else 503,
                json.dumps(result.get("body", {})).encode(),
                {"Content-Type": "application/json"},
            )
            return
        if (
            flow.request.host == "autohunt-dns.invalid"
            and flow.request.path == "/resolve"
        ):
            result = await asyncio.to_thread(
                exchange, "/dns", json.loads(flow.request.get_text())
            )
            flow.response = http.Response.make(
                200, json.dumps(result).encode(), {"Content-Type": "application/json"}
            )
            return
        result = await asyncio.to_thread(
            exchange,
            "/request",
            {
                "url": flow.request.pretty_url,
                "method": flow.request.method,
                "body": flow.request.get_text(strict=False)[:200000],
            },
        )
        if not result.get("allowed"):
            flow.response = http.Response.make(
                403, b"AutoHunt: request outside this tool's reviewed contract"
            )
            return
        flow.metadata["autohunt_execution"] = result["execution"]
        if result.get("target"):
            for name in list(flow.request.headers):
                if name.lower() in {
                    "authorization",
                    "cookie",
                    "proxy-authorization",
                    "x-api-key",
                }:
                    del flow.request.headers[name]
        for key, value in result.get("headers", {}).items():
            flow.request.headers[key] = value
    except Exception:
        flow.response = http.Response.make(
            503, b"AutoHunt: owning runtime unavailable or allowance exhausted"
        )


async def response(flow):
    execution = flow.metadata.get("autohunt_execution")
    if execution:
        text = flow.response.get_text(strict=False)
        await asyncio.to_thread(
            exchange,
            "/response",
            {
                "execution": execution,
                "status": flow.response.status_code,
                "body": text[:1_000_000],
                "truncated": len(text) > 1_000_000,
                "set_cookies": flow.response.headers.get_all("set-cookie"),
            },
        )


async def error(flow):
    execution = flow.metadata.get("autohunt_execution")
    if execution:
        try:
            await asyncio.to_thread(exchange, "/error", {"execution": execution})
        except Exception:
            pass
