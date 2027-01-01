"""Execute one existing exported tool inside its native process lease."""

import asyncio
import inspect
import json
import os
import sys


async def invoke(request):
    from autohunt.capabilities.loader import load_capability

    capability = await load_capability(request["capability_path"])
    client = None
    try:
        if request.get("server"):
            from autohunt.agents.mcp.client import MCPClient

            definition = next(
                d for d in capability.mcp_server_defs if d.name == request["server"]
            )
            from autohunt.agents.mcp.config import StdioServerConfig
            from autohunt.app.local_credentials import local_mcp_credentials

            config = local_mcp_credentials(definition).to_server_config()
            if isinstance(config, StdioServerConfig):
                if config.command == "uv" and config.args and config.args[0] == "run":
                    scripts = [arg for arg in config.args[1:] if arg.endswith(".py")]
                    if len(scripts) == 1:
                        config.command, config.args = sys.executable, scripts
                inherited = {
                    key: value
                    for key, value in os.environ.items()
                    if key
                    in {
                        "HTTP_PROXY",
                        "HTTPS_PROXY",
                        "ALL_PROXY",
                        "NO_PROXY",
                        "http_proxy",
                        "https_proxy",
                        "all_proxy",
                        "no_proxy",
                        "SSL_CERT_FILE",
                        "REQUESTS_CA_BUNDLE",
                        "CURL_CA_BUNDLE",
                        "NUCLEI_CONFIG_DIR",
                        "NODE_EXTRA_CA_CERTS",
                        "TMPDIR",
                        "XDG_CACHE_HOME",
                        "XDG_CONFIG_HOME",
                        "PATH",
                        "PYTHONDONTWRITEBYTECODE",
                    }
                }
                config.env = {**(config.env or {}), **inherited}
            client = MCPClient.from_config(config)
            await client.connect(interactive=False)
            tools = client.tools
        else:
            tools = capability.tools
        flat = [
            t
            for item in tools
            for t in (item.get_tools() if hasattr(item, "get_tools") else [item])
        ]
        selected = next(t for t in flat if t.name == request["name"])
        result = selected.fn(**request["arguments"])
        if inspect.isawaitable(result):
            result = await result
        if hasattr(result, "model_dump"):
            result = result.model_dump(mode="json")
        print(json.dumps({"result": result}, default=str), flush=True)
    finally:
        if client:
            await client.disconnect()


if __name__ == "__main__":
    asyncio.run(invoke(json.load(sys.stdin)))
