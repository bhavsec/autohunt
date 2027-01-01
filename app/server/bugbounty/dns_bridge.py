"""BBOT 3.1 BlastDNS transport backed by real, metered runtime DNS queries."""

import asyncio
import ipaddress
import json
import shutil
import urllib.request
from urllib.parse import urlsplit


def install():
    from functools import cache

    import bbot.core.helpers.dns.dns as backend
    import bbot.core.helpers.helper as helpers
    from bbot.core.helpers.depsinstaller.installer import DepsInstaller
    from bbot.core.helpers.web.web import WebHelper

    original_request = WebHelper._build_blasthttp_kwargs

    def request_context(self, url, **kwargs):
        url, method, options = original_request(self, url, **kwargs)
        if options.get("proxy") and urlsplit(url).scheme == "https":
            options.setdefault("headers", []).append(("X-AutoHunt-HTTPS", "1"))
        return url, method, options

    WebHelper._build_blasthttp_kwargs = request_context

    @cache
    def cloud_data(ssl_verify):
        class ManagedCloudCheck:
            def __init__(self):
                self.domains = None
                self.cidrs = {4: {}, 6: {}}
                self.lock = asyncio.Lock()

            async def lookup(self, target):
                host = str(target).lower().rstrip(".")
                try:
                    address = ipaddress.ip_address(host)
                except ValueError:
                    address = None
                # BBOT already resolves hosts through BrokerDNS and checks
                # those IPs separately. CloudCheck initializes raw DNS sockets
                # even for IP lookups. Index its actual domain/CIDR signatures
                # locally; do not open another unmetered resolver.
                async with self.lock:
                    if self.domains is None:

                        def read():
                            with urllib.request.urlopen(
                                "http://autohunt-assets.invalid/cloudcheck", timeout=180
                            ) as response:
                                return json.load(response)

                        signatures = await asyncio.to_thread(read)
                        domains, cidrs = {}, {4: {}, 6: {}}
                        for provider in signatures.values():
                            details = {
                                key: provider[key]
                                for key in (
                                    "name",
                                    "tags",
                                    "short_description",
                                    "long_description",
                                )
                                if key in provider
                            }
                            for domain in provider.get("domains", []):
                                domains.setdefault(
                                    domain.lower().strip("."), []
                                ).append(details)
                            for cidr in provider.get("cidrs", []):
                                network = ipaddress.ip_network(cidr, strict=False)
                                prefixes = cidrs[network.version]
                                mask = int(network.netmask)
                                prefixes.setdefault(mask, {}).setdefault(
                                    int(network.network_address), []
                                ).append(details)
                        self.cidrs, self.domains = cidrs, domains
                matches = {}
                if address is not None:
                    for mask, networks in self.cidrs[address.version].items():
                        for provider in networks.get(int(address) & mask, []):
                            matches[provider["name"]] = provider
                    return list(matches.values())
                labels = host.split(".")
                for index in range(len(labels)):
                    for provider in self.domains.get(".".join(labels[index:]), []):
                        matches[provider["name"]] = provider
                return list(matches.values())

        return ManagedCloudCheck()

    helpers._shared_cloudcheck = cloud_data
    from blastdns import DNSError, DNSResult
    from blastdns.exceptions import BlastDNSError

    record_error = backend.DNSHelper.record_dns_error

    def count_transport_errors(self, query, rdtype):
        key = (str(query).lower().rstrip("."), str(rdtype))
        if key in getattr(self.blastdns, "policy_deferred", ()):
            # A deliberate scope refusal is still returned as an explicit
            # DNSError. It is not evidence of broken internet connectivity.
            return 0
        return record_error(self, query, rdtype)

    backend.DNSHelper.record_dns_error = count_transport_errors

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
            self.policy_deferred = set()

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
                key = (str(host).lower().rstrip("."), str(kind))
                self.policy_deferred.discard(key)
                try:
                    return await self.resolve_full(host, kind)
                except BlastDNSError as exc:
                    if str(exc).startswith(
                        "DNS resolution deferred outside active web scope"
                    ):
                        self.policy_deferred.add(key)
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
