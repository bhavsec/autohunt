# Program-wide recon and native tool integration

This change follows base commit `9eb3754`. New `/bugbounty` plans default to the
entire active program scope. Existing plans retain their original authorization.

## Implemented behavior

- Queue every active concrete approved web URL. Run the installed BBOT passive
  `subdomain-enum` preset across all reviewed registrable roots using offline PSL
  handling. Each root has a durable checkpoint; completed work is reused.
- Check every discovered URL against active permissions, exclusions, schemes,
  ports and paths. Ownership/certificate evidence is not permission. Keep paths
  as mapping leads, overflow as deferred discoveries, and each testing child
  confined to its assigned asset. Retired and non-web rows remain inventoried.
- Expose qualified Python/MCP tools and original schemas, referenced commands,
  packaged scripts, skills, agents, hooks and workers in **Tools & skills**.
  `bounty_tool_call`, `bounty_command`, `bounty_script` and `bounty_specialist`
  provide managed execution routes for applicable existing components.
- Fence native subprocesses to an inspected HTTP proxy. The owning runtime
  meters HTTP/DNS, refreshes policy, applies required headers and bound actor
  credentials, and records actual execution evidence separately from stdout.
  Timeouts terminate owned process groups and retain partial output.
- Keep interrupted mutations subject to reconciliation. Passive provider access
  is read only. Reject unsupported BBOT options explicitly instead of discarding
  them. Never install host dependencies from an autonomous scan child.
- Bridge BBOT's Rust DNS backend to actual runtime DNS responses. CloudCheck
  uses its evidence-cached provider domain/CIDR signatures without raw DNS. Use a
  private BBOT configuration compatibility copy and private Nuclei configuration.
  Prefer Go HTTPX over the unrelated Python CLI. Preserve upstream TLS checking.

## Inventory and prerequisites

The checked source/runtime inventory contains **29 capabilities, 143 skills,
42 agents, 674 named tool exports (341 Python and 333 MCP), 214 referenced command
candidates, 46 packaged scripts, 30 MCP declarations, four workers and three
exported hook files**. Shell examples and installed inline references supply CLI
candidates; arbitrary prose is not an exhaustive executable specification.
Python heredocs and pipeline commands are distinguished during extraction.

At the connection check, 19 MCP declarations were connected, three needed
authentication and eight reported errors. Remote enumeration was explicitly
incomplete; 61 named tool entries were unavailable. Existing optional-service
settings and enabled selections were preserved. Disconnected dynamic exports
cannot be verified in advance.

| Component | Route or prerequisite |
| --- | --- |
| BBOT passive enumeration | Automatic per-root jobs; `bounty_bbot_recon` for unresolved discovery |
| Python/MCP exports | `bounty_tool_call`, original schema and approved URL/artifact/service binding |
| HTTPX, Katana, Nuclei, FFUF, SQLMap and other referenced CLIs | `bounty_command`, installed binary and inspected HTTP; unmanaged Nuclei OAST is disabled |
| Packaged helpers | `bounty_script`, exact package path, source digest and bound arguments |
| Skills and executable agents | `bounty_skill` / `bounty_specialist`; agent catalogs remain reference material |
| Source, native, .NET, mobile and memory tools | Authorized artifacts/devices and installed dependencies |
| AD, raw-network and C2 tools/workers | A separately owned network/lab contract; unavailable under a web-only transport |
| Platform-backed Ledger/Wiki exports | Existing platform prerequisites remain; local campaign state/knowledge reads need no platform login |
| Host setup, submission, messages and service writes | Explicit operator action |
| Cryptographic cracking tools | Explicitly blocked |
| Global hooks/worker processes | Accounted for; not launched outside campaign ownership, model and budget rules |

This accounts for components instead of hiding them. It does **not** establish
100% live tool execution, full feature parity for every specialized transport or
exhaustive vulnerability coverage. Missing services, resources and adapters are
visible prerequisites. Unrelated device/AD/C2 tools are not run against each URL.

## Verification and setup

Controlled tests exercise the real BBOT engine with a local feed, production
preset initialization/dependency audit, actual Python and stdio MCP calls, Go
HTTPX and a harmless Nuclei loopback template. They check inspected HTTP, direct
and off-scope egress rejection, required headers, timeout cleanup, partial output,
mutation recovery, overflow, multi-domain scope and child isolation. Chromium
checks browser isolation/replay separately. Fixture DNS data is not a live discovery.

`./setup-native-recon --check` verifies installed prerequisites. The setup command
installs missing macOS dependencies, including `asyncpg` in BBOT's own environment.
Other platforms require a verified egress sandbox before native execution.
All **226 regression tests passed**, including the explicit Chromium smoke and
19 program/native integration checks. Ruff, shell syntax, compilation and diff
checks passed. The wheel contains all 14 bugbounty runtime modules with exact
source parity and declared runtime DNS/PSL dependencies. The host prerequisite
check passed. Live multi-domain assessment completion is still separate.

Follow-up checks cover cancellation of concurrent broker clients before listener
shutdown and prevent workflow polling from cancelling the component inventory
load. The live Tools & skills tab renders the native catalog successfully.
