"""Run with BBOT's own Python environment, behind the owned HTTP proxy."""

import asyncio
import json
import os
import sys


async def main():
    from dns_bridge import install

    install()
    from bbot.scanner import Scanner
    from bbot.scanner.preset import Preset

    request = json.load(sys.stdin)
    workspace = os.environ["AUTOHUNT_NATIVE_WORKSPACE"]
    preset = Preset()
    if not request.get("modules"):
        preset.include_preset("subdomain-enum")
    else:
        installed = preset.module_loader.preloaded()
        for name in request["modules"]:
            if name not in installed or "passive" not in installed[name].get(
                "flags", []
            ):
                raise ValueError(
                    "Managed recon modules must be installed passive BBOT modules: "
                    + name
                )
    scan = Scanner(
        *request["roots"],
        preset=preset,
        modules=request.get("modules") or [],
        exclude_flags=[
            flag
            for flag in ("active", "aggressive", "deadly", "invasive")
            if flag in preset.module_loader.flag_choices
        ],
        require_flags=["passive"],
        output_dir=workspace,
        name="autohunt-recon",
        config={
            "home": workspace,
            "deps": {"behavior": "disable"},
            "dns": {"minimal": True},
            "web": {
                "http_proxy": os.environ["HTTPS_PROXY"],
                # Include the wait for the shared request allowance. BBOT's
                # short default otherwise expires while its proxy is queued.
                "http_timeout": 180,
                "http_timeout_infrastructure": 180,
            },
            "scope": {"search_distance": 0, "report_distance": 0},
        },
    )
    planned = sorted(scan.preset.scan_modules)
    from importlib.metadata import PackageNotFoundError, version

    from packaging.requirements import Requirement

    requirements = {
        Requirement(value).name
        for name in planned
        for value in scan.preset.module_loader.preloaded()[name]
        .get("deps", {})
        .get("pip", [])
    }
    missing = []
    for name in sorted(requirements):
        try:
            version(name)
        except PackageNotFoundError:
            missing.append(name)
    if missing:
        print(
            json.dumps(
                {
                    "module_coverage": {
                        "planned": planned,
                        "loaded": [],
                        "missing_dependencies": missing,
                        "scan_status": "SETUP_FAILED",
                    }
                }
            ),
            flush=True,
        )
        raise RuntimeError(
            "Install missing BBOT-environment dependencies before recon: "
            + ", ".join(missing)
        )
    if request.get("inspect_only"):
        print(
            json.dumps(
                {"module_coverage": {"planned": planned, "scan_status": "INSPECTED"}}
            ),
            flush=True,
        )
        return
    from bbot_audit import install_audit

    setup = install_audit(scan, lambda value: print(json.dumps(value), flush=True))
    try:
        async for event in scan.async_start():
            print(json.dumps({"event": event.json()}), flush=True)
    finally:
        print(
            json.dumps(
                {
                    "module_coverage": {
                        "planned": planned,
                        "loaded": sorted(scan.modules),
                        "skipped": sorted(set(planned) - set(scan.modules)),
                        "setup": setup,
                        "scan_status": scan.status,
                    }
                }
            ),
            flush=True,
        )
    if scan.status != "FINISHED":
        raise RuntimeError("BBOT did not finish; retain its events as partial recon")


if __name__ == "__main__":
    asyncio.run(main())
