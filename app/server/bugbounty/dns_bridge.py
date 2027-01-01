"""BBOT 3.1 BlastDNS transport backed by real, metered runtime DNS queries."""

import asyncio
import json
import shutil
import urllib.request


def install():
    from functools import cache

    import bbot.core.helpers.dns.dns as backend
    import bbot.core.helpers.helper as helpers
    from bbot.core.helpers.depsinstaller.installer import DepsInstaller
    from cloudcheck import CloudCheck

    @cache
    def cloud_data(ssl_verify):
        return CloudCheck(
            signature_url="http://autohunt-assets.invalid/cloudcheck",
            max_retries=1,
            retry_delay_seconds=0,
            verify_ssl=True,
        )

    helpers._shared_cloudcheck = cloud_data
    from blastdns import DNSError, DNSResult
    from blastdns.exceptions import BlastDNSError

    original = DepsInstaller.install

    async def installed_only(self, *modules):
        if self.deps_behavior != "disable":
            return await original(self, *modules)
        missing = [
            name
            for name in self.CORE_DEPS
            if name != "openssl_dev_headers" and not shutil.which(name)
        ]
        if missing:
            raise RuntimeError("Missing installed BBOT commands: " + ", ".join(missing))
        # BBOT's module import/setup still determines actual readiness. The
        # autonomous child cannot install packages or invoke sudo. This also
        # fixes upstream's unconditional core/pip installer in --no-deps mode.
        return list(modules), []

    DepsInstaller.install = installed_only

    def exchange(name, kind):
        request = urllib.request.Request(
            "http://autohunt-dns.invalid/resolve",
            data=json.dumps({"name": str(name), "type": kind or "A"}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            payload = json.load(response)
        if payload.get("error"):
            raise BlastDNSError(payload["error"])
        return DNSResult.model_validate(
            {"host": str(name), "response": payload["response"]}
        )

    class BrokerDNS:
        def __init__(self, resolvers=None, config=None):
            self.resolvers = resolvers or []

        def stats(self):
            return []

        async def resolve_full(self, host, record_type=None):
            return await asyncio.to_thread(exchange, host, record_type or "A")

        async def resolve(self, host, record_type=None):
            result = await self.resolve_full(host, record_type)
            return [
                record.to_text()
                for record in result.response.answers
                if (record_type or "A") in record.rdata
            ]

        async def resolve_multi_full(self, host, record_types):
            async def one(kind):
                try:
                    return await self.resolve_full(host, kind)
                except BlastDNSError as exc:
                    return DNSError(error=str(exc))

            return dict(
                zip(
                    record_types,
                    await asyncio.gather(*(one(kind) for kind in record_types)),
                )
            )

        async def resolve_multi(self, host, record_types):
            results = await self.resolve_multi_full(host, record_types)
            return {
                kind: [
                    record.to_text()
                    for record in result.response.answers
                    if kind in record.rdata
                ]
                if isinstance(result, DNSResult)
                else []
                for kind, result in results.items()
            }

        async def resolve_batch_full(
            self, hosts, record_type=None, skip_empty=False, skip_errors=False
        ):
            for host in hosts:
                try:
                    result = await self.resolve_full(host, record_type)
                except BlastDNSError as exc:
                    if skip_errors:
                        continue
                    result = DNSError(error=str(exc))
                if (
                    skip_empty
                    and isinstance(result, DNSResult)
                    and not result.response.answers
                ):
                    continue
                yield host, result

        async def resolve_batch(self, hosts, record_type=None):
            async for host, result in self.resolve_batch_full(hosts, record_type):
                yield (
                    host,
                    [
                        record.to_text()
                        for record in result.response.answers
                        if (record_type or "A") in record.rdata
                    ]
                    if isinstance(result, DNSResult)
                    else [],
                )

    backend.Client = BrokerDNS
