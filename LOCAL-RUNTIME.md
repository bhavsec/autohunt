# Local runtime setup

Verified on the Intel Mac mini, macOS 15.8.3, on 2026-12-31. Local mode uses the
installed capability view and does not query the AutoHunt cloud catalog.
OpenCode Go and the previously configured HackerOne integration remain available.

CLI processes inherit `AUTOHUNT_LOCAL=1` from the TUI and direct launcher.
Identity and artifact discovery use a filesystem backend with no HTTP client,
saved platform profile, or platform key. For example:

```sh
./run-local-model whoami --json
./run-local-model capability info web-security --json
./run-local-model capability list --include-public --search web --json
./run-local-model task list --include-public --limit 10 --json
```

These commands also work as `ah ...` from the agent's shell inside the TUI.
Task, dataset, model, and task-set catalogs search the matching directories in
the current project and `~/.autohunt`, plus this checkout. Additional stores
can be supplied through `AUTOHUNT_TASK_DIRS`, `AUTOHUNT_DATASET_DIRS`,
`AUTOHUNT_MODEL_DIRS`, and `AUTOHUNT_TASK_SET_DIRS` (path-separated lists).
`AUTOHUNT_..._DIRS` aliases are also supported. Capability discovery retains
the existing project/user/custom search-path precedence. Discovery reads
manifests without executing capability tools or dependency checks.

`ah login` is unnecessary in local mode; `ah llm list` and `ah llm validate`
inspect configured local and Go routes. Validation checks configuration, not
model-server health. Unsupported hosted operations return a local alternative
instead of asking for platform credentials. Their cloud-only behavior is not
emulated. Local session management remains in `/sessions` and `/export`, and
local runtime inspection uses the `runtime_info` tool. Third-party API keys
and integrations remain independent of AutoHunt login and are unchanged.

The launcher discovers user tool directories before capability preflight checks:
`~/.pdtm/go/bin`, `~/go/bin`, and `~/.local/bin`. ProjectDiscovery's Go `httpx`
takes precedence over the unrelated Python HTTPX command. Java and Ghidra are
discovered under `~/.local/share/autohunt/tools`, with Intel and ARM Homebrew
Ghidra paths as alternatives. Explicit `JAVA_HOME` and `GHIDRA_INSTALL_DIR` win.
The active Python environment stays available for preflight imports. Homebrew
and Docker Desktop binary directories are also discovered when SSH supplies
only a system `PATH`.

| Installed tool | Version |
| --- | --- |
| Temurin JDK | 25.0.5.1, macOS x64 |
| GNU Screen | 5.0.4 |
| Azure CLI | 2.94.1, isolated Python 3.13 environment |
| Samba SMB client | 4.25.4 |
| Ghidra | 12.2 |
| JADX / APKTool / aapt2 | 1.5.7 / 3.0.3 / bundled macOS executable |
| APKID | 3.2.0, isolated Python 3.12 environment |
| Semgrep | 1.182.0, isolated Python 3.12 environment |
| BBOT | 3.1.1, isolated Python 3.12 environment |
| mitmproxy / SevenZip | 12.3.2 / 26.06, native recon adapter dependencies |
| Nmap | 7.993, upstream macOS x64 distribution |
| ripgrep | 16.0.0, macOS x64 |
| Caido MCP server and its history CLI | 4.3.0, macOS amd64 |
| agent-browser / Chrome for Testing | 0.35.1 / 159.0.8154.112 |
| .NET runtime / ILSpy libraries | 8.0.34 / 8.2.0.7535 |
| nuclei / httpx / subfinder | 3.11.1 / 1.12.0 / 2.16.0 |
| naabu / dnsx / katana | 2.6.1 / 1.3.1 / 1.7.0 |
| tlsx / alterx / asnmap | 1.4.0 / 0.1.0 / 1.1.1 |
| uncover / interactsh-client | 1.2.1 / 1.3.1 |
| protoscope | commit `8e7a6aafa2c9` |

Java, Ghidra, JADX, APKTool, ripgrep, Caido MCP, and downloaded ProjectDiscovery release
assets were checked against upstream SHA256 metadata. ASNMap and Protoscope
were built with Go's module verification. Nmap was obtained directly from its
upstream HTTPS distribution. The installed Semgrep version includes the Intel
Mac binary; newer releases omit that binary. Python tool environments are
separate from AutoHunt's SDK environment.

For full-program `/bugbounty` recon, run `./setup-native-recon --check`.
`./setup-native-recon` installs missing macOS adapter dependencies, including
`asyncpg` in BBOT's own environment, the private HTTP proxy and SevenZip. It also
installs the runtime's DNS/offline public-suffix dependencies. The native adapter
requires macOS `sandbox-exec`; unsupported hosts fail explicitly. BBOT gets a
private compatibility copy of its configuration and existing API keys, with only
the removed legacy `modules.trufflehog.api_key` option omitted. Global BBOT
settings and AutoHunt integration selections are preserved. Scan children cannot
install dependencies or invoke sudo. Nuclei configuration writes stay inside
the private lease workspace through `NUCLEI_CONFIG_DIR`.

The recon adapter can reuse `GH_TOKEN`, `GITHUB_TOKEN`, or the existing GitHub
CLI login for BBOT's GitHub modules. It replaces stale pooled GitHub keys only
in the private scan configuration; it does not change global BBOT settings or
write the token to this checkout. Other provider sources retain their own API
key requirements. **Tools & skills** shows each root's real module setup outcome
and discovered names, including unresolved and out-of-scope observations.

To view an already-running local runtime without platform login, use
`./run-local-model --runtime-server http://127.0.0.1:8791 --resume <session-id>`.
Closing that frontend leaves the external runtime running. The usual launcher
continues to open or reattach the shared Screen session.

Nine local MCP servers completed initialization and tool discovery: Android
research, BBOT, static binary triage, Ghidra, MVT, Volatility, HackerOne,
agent-browser, and Protoscope. This checks the MCP connection and exported tools;
it does not run scans or verify every tool against a target. Browser startup
was exercised using `about:blank`. .NET and ILSpy were bootstrapped locally,
and the analysis service passed its loopback health check.

Ghidra projects use `~/AutoHunt/cache/ghidra-projects`. Ghidra rejects project
paths containing dot-prefixed directory names, including `.autohunt`. Its MCP
script pins `mcp<2` because pyghidra-mcp uses the version 1 FastMCP API.
JPype 1.8.0 and 1.8.1 are excluded because of the upstream
[PyGhidra startup regression](https://github.com/NationalSecurityAgency/ghidra/issues/10466).
The BBOT MCP wrapper installs only its own Python dependencies and invokes
the separately installed `bbot` executable.

Capability selections in `~/.autohunt/local-capability-state.json` were restored
from the backup taken before the dependency setup. Integrations keep their
original enabled settings. Missing credentials or an unavailable backend do
not automatically disable a capability or MCP server; its normal connection
or authentication status remains visible in `/mcp`.

Discovery resolves symlinked capability directories before loading them, so a
bundle installed from this checkout runs its preflight checks once per reload.
MCP failures include the captured subprocess error in Services, with recognizable
credentials redacted. The console shows the failure reason at WARNING and the
connection traceback at DEBUG. Startup totals report authentication requests
separately from failed connections; reconnecting successfully clears old setup
hints.

The following settings configure existing integrations. They are not new
startup requirements imposed by local mode:

Supported service settings can be saved in this checkout's private `.env`;
they load before capability checks and server startup. Exported shell values
take precedence. Unrelated environment keys are not imported.

| Integration | Settings needed |
| --- | --- |
| HuntDeck | `HUNTDECK_BASE_URL` (service origin, without `/api/v1`), optional `HUNTDECK_TIMEOUT` (default 30 seconds); no extra platform credentials |
| Caido wrappers | `CAIDO_URL`, with the Caido application running and authenticated |
| Thermoptic | `THERMOPTIC_PROXY_URL`, with the proxy running |
| Burp | `BURP_MCP_URL`, with the Burp MCP extension running |
| Shodan | `SHODAN_API_KEY` |
| Jira | `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` |
| GitHub web tools | `GITHUB_TOKEN` |
| Linear web tools | `LINEAR_API_KEY` or `LINEAR_ACCESS_TOKEN` |
| SecurityContext | `SECURITYCONTEXT_API_KEY` |
| Azure DevOps | `ADO_ORG`, with an authenticated `az login` session |
| GitHub official MCP | `GITHUB_PAT`, or the existing GitHub CLI login in local mode |
| GitLab official MCP | `GITLAB_PAT` |
| Ghostwriter | `GHOSTWRITER_URL` and the service's API credentials |
| Mythic read-only connector | `MYTHIC_PASSWORD` or `MYTHIC_API_TOKEN` |
| Spectra Assure | `RL_TOKEN`, Docker, and optional Enterprise portal settings |

Installing an MCP client does not configure or start the backing application.
BBOT's optional graph-query tools also require an operator-configured Neo4j
service; the BBOT MCP connection itself does not require that service.

Skill health ignores compatibility links and validates direct skill exports
without treating their support folders as additional skills. Overlapping
collection and direct exports register each skill once. Python capability
packages resolve sibling imports inside their own namespace; BloodHound
Enterprise's 61 tools load without a global `runtime` package. Spectra Assure
expands nested workspace defaults and explicitly forwards its configured
credentials to the Docker client. Unconfigured services remain enabled and
continue to report the actual missing settings.
The Mythic task annotator resolves the AutoHunt SDK from this checkout rather
than requesting an unpublished package from PyPI.
Local GitHub MCP connections can reuse the existing `gh` login without copying
its token into `.env` or the process environment. Explicit `GITHUB_PAT` values
take precedence, and this fallback is restricted to GitHub's official MCP URL.
SSH sessions that cannot read the login Keychain use the private `.env`
`GITHUB_PAT` setting instead.
The transport probe recognizes GitHub's plain-text JSON-RPC validation response
instead of incorrectly falling back to the legacy SSE endpoint.

Run the focused application checks with:

```sh
.venv/bin/python -P -m unittest discover -s tests
```
