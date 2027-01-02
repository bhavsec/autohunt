"""Own external tool processes, meter HTTP, and prevent direct network escape."""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import secrets
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from autohunt.app.server.bugbounty.store import canonical, now, require_scope

REFERENCE_MAX_BYTES = 8 * 1024 * 1024

# Passive BBOT sources. These are intelligence services, never authorization to
# actively test their hosts. Other modules appear with an explicit blocker.
INTELLIGENCE_HOSTS = {
    "crt.sh",
    "api.certspotter.com",
    "certspotter.com",
    "jldc.me",
    "anubisdb.com",
    "api.hackertarget.com",
    "api.subdomain.center",
    "subdomain.center",
    "rapiddns.io",
    "dnsdumpster.com",
    "www.dnsdumpster.com",
    "web.archive.org",
    "index.commoncrawl.org",
    "otx.alienvault.com",
    "api.securitytrails.com",
    "api.shodan.io",
    "api.censys.io",
    "www.virustotal.com",
    "api.github.com",
    "api.bevigil.com",
    "api.netlas.io",
}


def native_binary(name):
    # Python's httpx CLI otherwise shadows ProjectDiscovery's scanner in .venv.
    if name in {
        "nuclei",
        "httpx",
        "katana",
        "subfinder",
        "dnsx",
        "naabu",
        "uncover",
        "alterx",
        "tlsx",
        "asnmap",
        "protoscope",
        "interactsh-client",
    }:
        path = Path.home() / ".pdtm/go/bin" / name
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    if name == "7z":
        return shutil.which("7z") or shutil.which("7zz")
    return shutil.which(name)


async def terminate(process):
    if process and process.returncode is None:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
        try:
            await asyncio.wait_for(process.wait(), 3)
        except TimeoutError:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            await process.wait()


class NativeLease:
    """One tool call, private working directory, credentials and process group."""

    def __init__(
        self,
        tools,
        *,
        intelligence=False,
        actor="anonymous",
        services=(),
        intelligence_hosts=(),
        metadata_roots=(),
    ):
        self.tools, self.intelligence, self.actor = tools, intelligence, actor
        self.services = tuple(services)
        self.intelligence_hosts = INTELLIGENCE_HOSTS | set(intelligence_hosts)
        self.metadata_roots = tuple(metadata_roots)
        self.root = tools.store.root / "native" / secrets.token_hex(12)
        self.root.mkdir(parents=True, mode=0o700)
        self.root = self.root.resolve()
        self.root.chmod(0o700)
        self.token = secrets.token_urlsafe(32)
        self.server = self.proxy = self.process = None
        self.executions = {}
        self.evidence = []
        self.blocker = ""
        self.related_dns = set()
        self.handlers = set()
        self.dispatch_lock = asyncio.Lock()
        self.closed = False

    def bbot_environment(self, *, local_github=False):
        # BBOT 3.1's supported isolated-config mode also runs its services in
        # threads. It does not mock modules, HTTP or events. This avoids writing
        # global BBOT logs/config or granting uninspected IPC network ports.
        import yaml

        folder = self.root / "bbot-config"
        folder.mkdir(mode=0o700, exist_ok=True)
        github_token = None
        if local_github:
            github_token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
            if not github_token and shutil.which("gh"):
                try:
                    result = subprocess.run(
                        ["gh", "auth", "token", "--hostname", "github.com"],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        env={**os.environ, "GH_PROMPT_DISABLED": "1"},
                    )
                    if result.returncode == 0:
                        github_token = result.stdout.strip() or None
                except (OSError, subprocess.TimeoutExpired):
                    pass
        for name in ("bbot.yml", "secrets.yml"):
            source = Path.home() / ".config/bbot" / name
            data = yaml.safe_load(source.read_text()) if source.is_file() else {}
            data = data if isinstance(data, dict) else {}
            # BBOT 3.1 removed this legacy option; it is not an API-backed
            # module. Preserve every other key in the private compatibility copy.
            trufflehog = (data.get("modules") or {}).get("trufflehog")
            if isinstance(trufflehog, dict):
                trufflehog.pop("api_key", None)
            if github_token:
                # BBOT pools keys from all five GitHub modules. Replace stale
                # pooled keys only in this owned compatibility copy.
                for module in (
                    "git_clone",
                    "github_codesearch",
                    "github_org",
                    "github_usersearch",
                    "github_workflows",
                ):
                    data.setdefault("modules", {}).setdefault(module, {})["api_key"] = (
                        github_token
                    )
            if name == "bbot.yml":
                data["home"] = str(self.root / "bbot")
            target = folder / name
            target.write_text(json.dumps(data))
            target.chmod(0o600)
        return {"BBOT_TESTING": "True", "BBOT_TEST_CONFIG_DIR": str(folder)}

    async def broker(self, reader, writer):
        task = asyncio.current_task()
        self.handlers.add(task)
        try:
            await self._broker(reader, writer)
        finally:
            self.handlers.discard(task)
            writer.close()
            with contextlib.suppress(Exception):
                await writer.wait_closed()

    async def _broker(self, reader, writer):
        result, status = {"allowed": False}, 403
        headers = {}
        try:
            head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 10)
            lines = head.decode("latin1").split("\r\n")
            route = lines[0].split()[1]
            headers = dict(line.split(": ", 1) for line in lines[1:] if ": " in line)
            if headers.get("Authorization") != self.token:
                raise ValueError("Invalid tool lease")
            size = int(headers.get("Content-Length", "0"))
            if not 0 <= size <= 2_000_000:
                raise ValueError("Tool message exceeds limit")
            payload = json.loads(await asyncio.wait_for(reader.readexactly(size), 10))
            if route in {"/dns", "/asset", "/request"}:
                # Don't reserve thousands of future shared rate slots when a
                # scanner sends concurrent requests. Responses never wait here.
                async with self.dispatch_lock:
                    if self.closed or reader.at_eof():
                        return
                    result = await self.dispatch(route, payload)
            else:
                if self.closed:
                    return
                result = await self.dispatch(route, payload)
            status = 200
        except Exception as exc:
            result = {"allowed": False, "error": type(exc).__name__}
            if headers.get("Authorization") == self.token:
                self.blocker = str(exc)
        body = json.dumps(result).encode()
        writer.write(
            f"HTTP/1.1 {status} OK\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode()
            + body
        )
        with contextlib.suppress(Exception):
            await writer.drain()
        writer.close()

    async def dispatch(self, route, payload):
        if route == "/asset":
            import httpx

            if payload.get("name") != "cloudcheck":
                raise ValueError("Unknown reference asset")
            try:
                cached = self.tools.store.get("native_metadata", "cloudcheck")
                proof = self.tools.store.evidence([cached["evidence"]])[0]
                raw = (self.tools.store.root / proof["path"]).read_bytes()
            except ValueError:
                await self.tools.throttle()
                async with httpx.AsyncClient(timeout=30, trust_env=False) as client:
                    async with client.stream(
                        "GET",
                        "https://raw.githubusercontent.com/blacklanternsecurity/cloudcheck/refs/heads/stable/cloud_providers_v3.json",
                    ) as response:
                        response.raise_for_status()
                        chunks = bytearray()
                        async for chunk in response.aiter_bytes():
                            chunks.extend(chunk)
                            if len(chunks) > REFERENCE_MAX_BYTES:
                                raise ValueError(
                                    "Reference metadata exceeds the 8 MiB allowance"
                                )
                        raw = bytes(chunks)
                if not isinstance(json.loads(raw), dict):
                    raise ValueError("Invalid cloud provider dataset")
                proof = self.tools.capture(raw, kind="reference-data")
                self.tools.store.put(
                    "native_metadata", {"evidence": proof["id"]}, "cloudcheck"
                )
            return {"body": json.loads(raw)}
        if route == "/connect":
            host, port = payload["host"], int(payload["port"])
            if (
                self.intelligence
                and host in self.intelligence_hosts
                and port in {80, 443}
            ):
                return {"allowed": True}
            for prefix in self.services:
                parsed = urlsplit(prefix)
                if (
                    parsed.hostname == host
                    and (parsed.port or (443 if parsed.scheme == "https" else 80))
                    == port
                ):
                    return {"allowed": True}
            for row in [
                self.tools.plan["target"],
                *(self.tools.plan["snapshot"].get("scope") or []),
            ]:
                raw = str(row.get("identifier", ""))
                parsed = urlsplit(raw if "://" in raw else "https://" + raw)
                candidate = f"https://{host}:{port}" + (parsed.path or "/")
                try:
                    require_scope(self.tools.plan, candidate)
                except ValueError:
                    continue
                return {"allowed": True}
            return {"allowed": False}
        if route == "/dns":
            import dns.asyncresolver
            import dns.exception
            import dns.resolver

            from autohunt.app.server.bugbounty.store import scope_inventory

            name = str(payload["name"]).lower().rstrip(".")
            kind = payload["type"]
            permitted = (
                any(
                    name == root
                    or (
                        name.endswith("." + root)
                        and any(label.startswith("_") for label in name.split("."))
                    )
                    for root in self.metadata_roots
                )
                or name in self.related_dns
                or name
                in {
                    r["root"]
                    for r in scope_inventory(self.tools.plan)
                    if r["status"] in {"seed", "enumerate"}
                }
                or (self.intelligence and name in self.intelligence_hosts)
            )
            if not permitted:
                from autohunt.app.server.bugbounty.recon import domain_candidates

                permitted = False
                for candidate in domain_candidates(self.tools.plan, name):
                    try:
                        require_scope(self.tools.plan, candidate)
                    except ValueError:
                        continue
                    permitted = True
                    break
                if not permitted:
                    return {
                        "error": "DNS resolution deferred outside active web scope; retain the passive observation"
                    }
            key = self.tools.plan["session_id"] + ":" + name + ":" + str(kind)
            try:
                cached = self.tools.store.get("dns_resolution", key)
            except ValueError:
                cached = None
            if cached and cached["expires"] > time.time():
                self.remember_dns(cached["response"])
                return {"response": cached["response"], "cached": True}
            await self.tools.throttle()
            try:
                resolved = await dns.asyncresolver.resolve(
                    name, kind, lifetime=10, raise_on_no_answer=False
                )
                wire = resolved.response.to_wire().hex()
            except dns.resolver.NXDOMAIN as exc:
                wire = next(iter(exc.responses().values())).to_wire().hex()
            except dns.exception.DNSException as exc:
                return {"error": type(exc).__name__}
            from autohunt.app.server.bugbounty.resolution import blast_response

            response = blast_response(wire)
            self.remember_dns(response)
            self.tools.store.put(
                "dns_resolution",
                {"response": response, "expires": time.time() + 300},
                key,
            )
            proof = self.tools.capture(
                canonical({"dns_name": name, "record_type": kind, "wire": wire}),
                kind="passive-intelligence",
            )
            self.evidence.append(proof["id"])
            return {"response": response, "cached": False}
        if route == "/request":
            url, method = payload["url"], payload["method"].upper()
            try:
                require_scope(self.tools.plan, url)
                target = True
            except ValueError:
                target = False
                service = any(
                    url.startswith(prefix.rstrip("/") + "/")
                    or url == prefix.rstrip("/")
                    for prefix in self.services
                )
                if not service and (
                    not self.intelligence
                    or urlsplit(url).hostname not in self.intelligence_hosts
                ):
                    return {"allowed": False}
                if not service and method not in {"GET", "HEAD", "OPTIONS"}:
                    # Passive-source access is not consent to publish, send,
                    # submit or alter the external intelligence service.
                    return {"allowed": False}
                if service and method not in {"GET", "HEAD", "OPTIONS"}:
                    try:
                        data = json.loads(payload.get("body", ""))
                    except ValueError:
                        return {"allowed": False}
                    allowed = False
                    if method == "POST" and isinstance(data, dict):
                        if isinstance(data.get("query"), str):
                            query = data["query"].lstrip()
                            allowed = (
                                query.startswith("{") or query.startswith("query")
                            ) and not __import__("re").search(
                                r"\b(?:mutation|subscription)\b", query
                            )
                        elif data.get("method") in {
                            "initialize",
                            "notifications/initialized",
                            "tools/list",
                            "resources/list",
                            "resources/read",
                            "prompts/list",
                            "prompts/get",
                            "ping",
                        }:
                            allowed = True
                        elif data.get("method") == "tools/call":
                            name = (data.get("params") or {}).get("name", "")
                            allowed = bool(
                                __import__("re").search(
                                    r"(?:^|_)(?:get|list|search|health|query)(?:_|$)",
                                    name,
                                )
                            )
                    if not allowed:
                        return {"allowed": False}
            if (
                target
                and method not in {"GET", "HEAD", "OPTIONS"}
                and not self.tools.store.campaign()["config"]["allow_mutations"]
            ):
                return {"allowed": False}
            if target:
                from autohunt.app.server.bugbounty.tools import actor_applies

                if self.actor != "anonymous" and not actor_applies(
                    self.tools.store.get("actor", self.actor), url
                ):
                    return {"allowed": False}
            await self.tools.throttle()
            execution = self.tools.store.put(
                "execution",
                {
                    "url": url if target else "",
                    "source_url": url if not target else "",
                    "actor": self.actor,
                    "child": self.tools.job["child"],
                    "job": self.tools.job["id"],
                    "method": method,
                    "mutating": target and method not in {"GET", "HEAD", "OPTIONS"},
                    "state": "pending",
                    "at": now(),
                },
            )
            self.executions[execution["id"]] = execution
            headers = (
                {
                    **self.tools.headers(self.actor, url),
                    **self.tools.store.campaign()["config"]["required_headers"],
                }
                if target
                else {}
            )
            if target:
                host = urlsplit(url).hostname or ""
                path = urlsplit(url).path or "/"
                cookies = [
                    c
                    for c in self.tools.load_cookies(self.actor)
                    if (
                        host == c.get("domain", "").lstrip(".")
                        or host.endswith("." + c.get("domain", "").lstrip("."))
                    )
                    and path.startswith(c.get("path", "/"))
                    and (not c.get("secure") or url.startswith("https://"))
                    and (c.get("expires", -1) < 0 or c.get("expires", 0) > time.time())
                ]
                if cookies:
                    headers["Cookie"] = "; ".join(
                        c["name"] + "=" + c["value"] for c in cookies
                    )
            return {
                "allowed": True,
                "execution": execution["id"],
                "headers": headers,
                "target": target,
            }
        execution = self.executions[payload["execution"]]
        if route == "/response":
            if execution["url"] and payload.get("set_cookies"):
                import httpx

                if self.actor not in self.tools.clients:
                    self.tools.clients[self.actor] = httpx.AsyncClient()
                self.tools.restore_http_cookies(
                    self.actor, self.tools.load_cookies(self.actor)
                )
                jar = self.tools.clients[self.actor].cookies
                jar.extract_cookies(
                    httpx.Response(
                        payload["status"],
                        headers=[
                            ("set-cookie", value) for value in payload["set_cookies"]
                        ],
                        request=httpx.Request(execution["method"], execution["url"]),
                    )
                )
                self.tools.save_cookies(
                    self.actor,
                    [
                        {
                            "name": c.name,
                            "value": c.value,
                            "domain": c.domain,
                            "path": c.path,
                            "expires": c.expires or -1,
                            "secure": c.secure,
                            "httpOnly": c.has_nonstandard_attr("HttpOnly"),
                        }
                        for c in jar.jar
                    ],
                )
            proof = self.tools.capture(
                canonical(
                    {
                        "url": execution["url"],
                        "method": execution["method"],
                        "status": payload["status"],
                        "body": payload["body"],
                        "truncated": payload.get("truncated", False),
                    }
                ),
                url=execution["url"],
                actor=self.actor,
                kind="http" if execution["url"] else "passive-intelligence",
                execution=execution["id"],
                method=execution["method"],
            )
            self.evidence.append(proof["id"])
            self.tools.store.put(
                "execution",
                {**execution, "state": "completed", "evidence": proof["id"]},
                execution["id"],
            )
        else:
            self.tools.store.put(
                "execution", {**execution, "state": "uncertain"}, execution["id"]
            )
        return {"ok": True}

    def remember_dns(self, response):
        import ipaddress

        import dns.reversename

        for record in response["answers"]:
            for kind, target in record.get("targets", []):
                if kind in {"A", "AAAA"}:
                    try:
                        self.related_dns.add(
                            str(
                                dns.reversename.from_address(
                                    str(ipaddress.ip_address(target))
                                )
                            ).rstrip(".")
                        )
                    except ValueError:
                        pass
                else:
                    self.related_dns.add(target.lower().rstrip("."))

    async def __aenter__(self):
        if sys.platform != "darwin" or not shutil.which("sandbox-exec"):
            raise ValueError(
                "Native tool execution needs a verified OS egress sandbox on this host"
            )
        binary = shutil.which("mitmdump")
        if not binary:
            raise ValueError(
                "Install the native HTTP adapter dependency: uv tool install mitmproxy"
            )
        self.server = await asyncio.start_server(
            self.broker, "127.0.0.1", 0, limit=2_100_000
        )
        self.broker_port = self.server.sockets[0].getsockname()[1]
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            self.port = probe.getsockname()[1]
        self.url = f"http://127.0.0.1:{self.port}"
        env = {
            **os.environ,
            "AUTOHUNT_TOOL_BROKER": f"http://127.0.0.1:{self.broker_port}",
            "AUTOHUNT_TOOL_TOKEN": self.token,
        }
        self.log = (self.root / "proxy.log").open("wb")
        self.proxy = await asyncio.create_subprocess_exec(
            binary,
            "--listen-host",
            "127.0.0.1",
            "--listen-port",
            str(self.port),
            "--set",
            f"confdir={self.root / 'ca'}",
            "--set",
            "connection_strategy=lazy",
            "--set",
            "upstream_cert=false",
            "--set",
            "block_global=false",
            "-s",
            str(Path(__file__).with_name("proxy_addon.py")),
            env=env,
            stdout=self.log,
            stderr=self.log,
            start_new_session=True,
        )
        try:
            async with asyncio.timeout(30):
                while True:
                    if self.proxy.returncode is not None:
                        raise ValueError(
                            "Native HTTP adapter failed to start; inspect its private proxy.log"
                        )
                    try:
                        reader, writer = await asyncio.open_connection(
                            "127.0.0.1", self.port
                        )
                        writer.close()
                        await writer.wait_closed()
                        if (self.root / "ca/mitmproxy-ca-cert.pem").exists():
                            break
                    except OSError:
                        pass
                    await asyncio.sleep(0.1)
        except BaseException:
            await self.__aexit__(None, None, None)
            raise
        return self

    async def run(
        self, argv, *, input_data=None, env=None, timeout=600, on_stdout_line=None
    ):
        # Children cannot connect anywhere except their own inspected proxy.
        # No direct DNS/UDP/raw socket exception is granted to scanners.
        profile = f'(version 1)(allow default)(deny network*)(allow network-outbound (remote ip "localhost:{self.port}"))(deny file-write*)(allow file-write* (subpath {json.dumps(str(self.root))}) (literal "/dev/null"))'
        ca = str(self.root / "ca/mitmproxy-ca-cert.pem")
        environment = {
            **os.environ,
            **(env or {}),
            "HTTP_PROXY": self.url,
            "HTTPS_PROXY": self.url,
            "http_proxy": self.url,
            "https_proxy": self.url,
            "ALL_PROXY": self.url,
            "all_proxy": self.url,
            "NO_PROXY": "",
            "no_proxy": "",
            "SSL_CERT_FILE": ca,
            "REQUESTS_CA_BUNDLE": ca,
            "NODE_EXTRA_CA_CERTS": ca,
            "AUTOHUNT_NATIVE_WORKSPACE": str(self.root),
            "TMPDIR": str(self.root),
            "XDG_CACHE_HOME": str(self.root / "cache"),
            "XDG_CONFIG_HOME": str(self.root / "config"),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        environment["PATH"] = (
            str(Path.home() / ".pdtm/go/bin") + os.pathsep + environment.get("PATH", "")
        )
        environment["NUCLEI_CONFIG_DIR"] = str(self.root / "nuclei-config")
        environment.pop("BBCTF_API_TOKEN", None)
        environment["CURL_CA_BUNDLE"] = ca
        if not shutil.which("7z") and shutil.which("7zz"):
            folder = self.root / "bin"
            folder.mkdir(exist_ok=True)
            alias = folder / "7z"
            alias.write_text(
                "#!/bin/sh\nexec " + shlex.quote(shutil.which("7zz")) + ' "$@"\n'
            )
            alias.chmod(0o700)
            environment["PATH"] = str(folder) + os.pathsep + environment["PATH"]
        output = bytearray()
        self.process = await asyncio.create_subprocess_exec(
            "sandbox-exec",
            "-p",
            profile,
            *argv,
            cwd=self.root,
            env=environment,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )

        async def consume(stream, target, callback=None):
            pending = bytearray()
            while chunk := await stream.read(65536):
                target.extend(chunk)
                if len(target) > 20_000_000:
                    raise ValueError(
                        "Native tool output reached the private capture limit"
                    )
                if callback:
                    pending.extend(chunk)
                    while b"\n" in pending:
                        line, _, tail = pending.partition(b"\n")
                        pending = bytearray(tail)
                        await callback(bytes(line))
            if callback and pending:
                await callback(bytes(pending))

        stderr = bytearray()
        timed_out, stop_reason = False, ""
        try:
            if input_data is not None:
                self.process.stdin.write(canonical(input_data))
                await self.process.stdin.drain()
            self.process.stdin.close()
            async with asyncio.timeout(timeout):
                await asyncio.gather(
                    consume(self.process.stdout, output, on_stdout_line),
                    consume(self.process.stderr, stderr),
                    self.process.wait(),
                )
        except TimeoutError:
            timed_out = True
        except ValueError as exc:
            stop_reason = str(exc)
        finally:
            await terminate(self.process)
            proof = self.tools.capture(
                canonical(
                    {
                        "stdout": output.decode(errors="replace"),
                        "stderr": stderr.decode(errors="replace"),
                    }
                ),
                kind="native-tool-output",
            )
            self.tools.store.put(
                "tool_usage",
                {
                    "child": self.tools.job["child"],
                    "job": self.tools.job["id"],
                    "evidence": [proof["id"]],
                    "exit_code": self.process.returncode,
                    "timed_out": timed_out,
                },
            )
        return {
            "exit_code": self.process.returncode,
            "stdout": output.decode(errors="replace"),
            "stderr": stderr.decode(errors="replace"),
            "evidence": list(self.evidence),
            "timed_out": timed_out,
            "blocker": self.blocker or stop_reason,
        }

    async def __aexit__(self, *_args):
        self.closed = True
        await terminate(self.process)
        await terminate(self.proxy)
        if self.server:
            self.server.close()
        pending = [task for task in self.handlers if task is not asyncio.current_task()]
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        if self.server:
            await self.server.wait_closed()
        for identity in self.executions:
            execution = self.tools.store.get("execution", identity)
            if execution.get("state") == "pending":
                self.tools.store.put(
                    "execution", {**execution, "state": "uncertain"}, identity
                )
        if hasattr(self, "log"):
            self.log.close()
