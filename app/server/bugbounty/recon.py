"""Program-wide seeds and durable BBOT recon, never a selected-host substitute."""

from __future__ import annotations

import ast
import ipaddress
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import httpx

from autohunt.app.server import research
from autohunt.app.server.bugbounty.native import NativeLease
from autohunt.app.server.bugbounty.store import (
    WEB_KINDS,
    now,
    require_scope,
    scope_inventory,
)


class ReconUnavailable(ValueError):
    """A global adapter/dependency failure, not one unresponsive target."""


RECON_ADAPTER_VERSION = 4


def bbot_python():
    binary = shutil.which("bbot")
    if not binary:
        raise ValueError(
            "BBOT is not installed; install the ASM capability dependencies"
        )
    first = Path(binary).read_text().splitlines()[0]
    if not first.startswith("#!/") or " " in first[2:]:
        raise ValueError("BBOT launcher must identify its installed Python environment")
    return first[2:]


def roots(plan):
    import tldextract

    extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)
    found = set()
    for row in scope_inventory(plan):
        host = row["root"]
        if row["status"] not in {"seed", "enumerate"} or not host:
            continue
        try:
            ipaddress.ip_address(host)
        except ValueError:
            pass
        else:
            continue
        parsed = extract(host)
        found.add(parsed.top_domain_under_public_suffix or host)
    return sorted(found)


def provider_hosts():
    """Only literal provider hosts in installed passive BBOT modules, not target content."""
    names = {"publicsuffix.org", "raw.githubusercontent.com"}
    for folder in Path(bbot_python()).parent.parent.glob(
        "lib/python*/site-packages/bbot/modules"
    ):
        for path in folder.glob("*.py"):
            text = path.read_text()
            try:
                tree = ast.parse(text)
            except SyntaxError:
                continue
            passive = False
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and any(
                    getattr(t, "id", "") == "flags" for t in node.targets
                ):
                    try:
                        passive = "passive" in ast.literal_eval(node.value)
                    except (ValueError, TypeError):
                        pass
            if passive:
                names.update(re.findall(r"https?://([a-zA-Z0-9.-]+)", text))
    return names


def admit(tools, url, evidence, source):
    from autohunt.app.server.bugbounty.store import matches
    from autohunt.app.server.bugbounty.tools import record

    url = require_scope(tools.plan, url)
    original = url
    parsed = urlsplit(url)
    origin = urlunsplit((parsed.scheme, parsed.netloc, "/", "", ""))
    try:
        url = require_scope(tools.plan, origin)
    except ValueError:
        owners = [
            a["url"]
            for a in tools.store.records("asset")
            if matches(a["url"], original)
        ]
        if owners:
            url = min(owners, key=len)
    if original != url:
        tools.store.put(
            "discovery_lead",
            {
                "url": original,
                "asset_url": url,
                "status": "observed-route",
                "source": source,
                "evidence": evidence,
            },
            research.digest(original)[:32],
        )
    identity = research.digest(url)[:32]
    try:
        asset = record(
            tools.store,
            tools.plan,
            "asset",
            {"url": url, "source": source, "evidence": evidence},
            job=tools.job,
        )
    except ValueError as exc:
        if "Asset limit" not in str(exc):
            raise
        tools.store.put(
            "discovery_lead",
            {
                "url": url,
                "source": source,
                "evidence": evidence,
                "status": "deferred",
                "reason": str(exc),
            },
            identity,
        )
        return None
    if any(row["id"] == identity for row in tools.store.records("discovery_lead")):
        tools.store.put(
            "discovery_lead",
            {"url": url, "status": "queued", "asset": asset["id"]},
            identity,
        )
    return asset


def domain_candidates(plan, hostname):
    """Keep declared schemes/paths when a DNS event covers a restricted URL."""
    from autohunt.app.server.bugbounty.store import matches

    candidates = {"https://" + hostname + "/"}
    for row in plan["snapshot"].get("scope") or []:
        kind = str(
            row.get("asset_type")
            or row.get("type")
            or row.get("platform_asset_type")
            or ""
        ).lower()
        if (
            row.get("removed_at")
            or row.get("in_scope") is not True
            or kind not in WEB_KINDS
        ):
            continue
        raw = str(row.get("identifier") or "")
        try:
            parsed = urlsplit(raw if "://" in raw else "https://" + raw)
            netloc = hostname + (":" + str(parsed.port) if parsed.port else "")
            path = (parsed.path or "/").split("*", 1)[0]
            candidate = urlunsplit((parsed.scheme, netloc, path, "", ""))
            if matches(raw, candidate):
                candidates.add(require_scope(plan, candidate))
        except ValueError:
            continue
    return candidates


def ingest_events(tools, output, evidence):
    queued, rejected, modules = set(), 0, {}
    for line in output.splitlines():
        try:
            payload = json.loads(line)
        except ValueError:
            continue
        if not isinstance(payload, dict):
            continue
        if "module_setup" in payload:
            report = payload["module_setup"]
            if isinstance(report, dict) and report.get("name"):
                tools.store.put(
                    "recon_module",
                    {
                        **report,
                        "job": tools.job["id"],
                        "roots": tools.job.get("recon_roots", []),
                        "evidence": evidence,
                    },
                    research.digest([tools.job["id"], report["name"]])[:32],
                )
        if "module_coverage" in payload:
            modules = payload["module_coverage"]
        event = payload.get("event", payload)
        if not isinstance(event, dict):
            continue
        kind, data = event.get("type"), event.get("data", event.get("data_json"))
        if (
            kind not in {"DNS_NAME", "DNS_NAME_UNRESOLVED", "URL", "URL_UNVERIFIED"}
            or not isinstance(data, str)
            or "*" in data
        ):
            continue
        accepted = False
        asset_ids = []
        for url in (
            domain_candidates(tools.plan, data)
            if kind.startswith("DNS_NAME")
            else [data]
        ):
            if kind == "DNS_NAME_UNRESOLVED":
                try:
                    require_scope(tools.plan, url)
                except ValueError:
                    continue
                accepted = True
                continue
            try:
                asset = admit(
                    tools,
                    url,
                    evidence,
                    "bbot:" + str(event.get("module", "discovery")),
                )
            except ValueError:
                continue
            accepted = True
            if asset:
                queued.add(asset["id"])
                asset_ids.append(asset["id"])
        tools.store.put(
            "discovery_observation",
            {
                "value": data,
                "type": kind,
                "module": str(event.get("module", "discovery")),
                "authorization": "permitted" if accepted else "outside-scope",
                "resolution": "unresolved"
                if kind == "DNS_NAME_UNRESOLVED"
                else "observed",
                "assets": sorted(set(asset_ids)),
                "job": tools.job["id"],
                "roots": tools.job.get("recon_roots", []),
                "evidence": evidence,
            },
            research.digest([kind, data, event.get("module")])[:32],
        )
        if not accepted:
            rejected += 1
    return queued, rejected, modules


async def execute_bbot(tools, selected_roots=None, *, modules=None):
    tools.require_running()
    allowed = roots(tools.plan)
    selected = allowed if selected_roots is None else selected_roots
    if not selected or any(root not in allowed for root in selected):
        raise ValueError("BBOT roots must come from the complete reviewed active scope")
    tools.job["recon_roots"] = selected

    async def observed(line):
        try:
            payload = json.loads(line)
        except ValueError:
            return
        if not isinstance(payload, dict):
            return
        event = payload.get("event", payload)
        if not isinstance(event, dict):
            return
        if "module_setup" not in payload and event.get("type") not in {
            "DNS_NAME",
            "DNS_NAME_UNRESOLVED",
            "URL",
            "URL_UNVERIFIED",
        }:
            return
        proof = tools.capture(
            line, kind="bbot-module" if "module_setup" in payload else "bbot-event"
        )
        ingest_events(tools, line.decode(errors="replace"), [proof["id"]])

    async with NativeLease(
        tools,
        intelligence=True,
        intelligence_hosts=provider_hosts(),
        metadata_roots=selected,
    ) as lease:
        from autohunt.app.server.bugbounty.engine import (
            PolicyBlocked,
            remaining_seconds,
        )

        try:
            await lease.dispatch("/asset", {"name": "cloudcheck"})
        except PolicyBlocked:
            raise
        except (ValueError, OSError, httpx.HTTPError) as exc:
            raise ReconUnavailable(
                "BBOT cloud reference preflight failed; inspect the reference-data diagnostic"
            ) from exc
        result = await lease.run(
            [bbot_python(), str(Path(__file__).with_name("bbot_runner.py"))],
            input_data={"roots": selected, "modules": modules},
            env=lease.bbot_environment(local_github=True),
            timeout=min(
                tools.store.campaign()["config"]["limits"]["stage_seconds"],
                remaining_seconds(tools.store),
            ),
            on_stdout_line=observed,
        )
    proof = tools.capture(research.canonical(result), kind="bbot-recon")
    queued, rejected, modules = ingest_events(tools, result["stdout"], [proof["id"]])
    summary = {
        "adapter_version": RECON_ADAPTER_VERSION,
        "evidence": proof["id"],
        "roots": selected,
        "queued_count": len(queued),
        "rejected_count": rejected,
        "module_coverage": modules,
        "exit_code": result["exit_code"],
    }
    tools.store.set_job(tools.job["id"], "running", body=summary)
    if result.get("blocker"):
        if any(
            word in result["blocker"].lower()
            for word in ("policy", "scope changed", "refresh")
        ):
            from autohunt.app.server.bugbounty.engine import PolicyBlocked

            raise PolicyBlocked(result["blocker"])
        raise ValueError(result["blocker"])
    if result["exit_code"] or modules.get("scan_status") != "FINISHED":
        error = ValueError if modules.get("loaded") else ReconUnavailable
        if modules.get("missing_dependencies"):
            raise ReconUnavailable(
                "Missing BBOT-environment dependencies: "
                + ", ".join(modules["missing_dependencies"])
            )
        raise error(
            "BBOT recon stopped with partial evidence; see its checkpoint and native logs"
        )
    return summary


async def run_program_recon(parent, plan, store):
    from autohunt.app.server.bugbounty.tools import CampaignTools

    for lead in store.records("discovery_lead"):
        if lead.get("status") == "deferred":
            admit(
                CampaignTools(
                    store,
                    plan,
                    {
                        "id": "scope-seeds",
                        "child": parent.session_id,
                        "stage": "discovery",
                    },
                ),
                lead["url"],
                lead.get("evidence", []),
                lead.get("source", "saved discovery"),
            )
    failures = []
    pending = [store.job("bbot", root) for root in roots(plan)]
    # Each root is independently durable; failed providers cannot erase successful roots.
    for job in pending:
        root = job["asset"]
        if (
            job["status"] == "completed"
            and job["body"].get("adapter_version") == RECON_ADAPTER_VERSION
        ):
            continue
        if job["status"] == "completed":
            store.event(
                "recon.transport_recheck",
                {
                    "root": root,
                    "previous": job["body"],
                    "reason": "Recheck sources after HTTPS transport repair; saved evidence is retained",
                },
            )
        store.set_job(job["id"], "running", child=parent.session_id)
        tools = CampaignTools(
            store,
            plan,
            {
                **job,
                "asset": "",
                "stage": "discovery",
                "child": parent.session_id,
                "recon_roots": [root],
            },
        )
        try:
            for usage in store.records("tool_usage"):
                if usage.get("job") != job["id"]:
                    continue
                for proof in store.evidence(usage.get("evidence", [])):
                    if proof.get("kind") == "native-tool-output":
                        saved = json.loads((store.root / proof["path"]).read_text())
                        ingest_events(tools, saved.get("stdout", ""), [proof["id"]])
            result = await execute_bbot(tools, [root])
        except Exception as exc:
            from autohunt.app.server.bugbounty.engine import PolicyBlocked

            if isinstance(exc, PolicyBlocked):
                raise
            current = next(j for j in store.jobs() if j["id"] == job["id"])
            store.set_job(
                job["id"],
                "partial",
                body={**current["body"], "reason": str(exc), "at": now()},
            )
            failures.append(root)
            # Infrastructure/allowance failures are global; don't retry once per domain.
            if (
                isinstance(exc, ReconUnavailable)
                or "not installed" in str(exc)
                or "dependency" in str(exc)
                or "budget" in str(exc)
            ):
                break
        else:
            store.set_job(
                job["id"],
                "completed",
                body={**result, "adapter_version": RECON_ADAPTER_VERSION},
            )
        finally:
            await tools.close()
    store.update(recon_blockers=failures)
