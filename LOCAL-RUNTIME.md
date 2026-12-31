# Local runtime setup

Verified on the Intel Mac mini, macOS 15.8.3, on 2026-12-31. Local mode uses the
installed capability view and does not query the Dreadnode cloud catalog.
OpenCode Go and the previously configured HackerOne integration remain available.

The launcher discovers user tool directories before capability preflight checks:
`~/.pdtm/go/bin`, `~/go/bin`, and `~/.local/bin`. ProjectDiscovery's Go `httpx`
takes precedence over the unrelated Python HTTPX command. Java and Ghidra are
discovered under `~/.local/share/autohunt/tools`, with Intel and ARM Homebrew
Ghidra paths as alternatives. Explicit `JAVA_HOME` and `GHIDRA_INSTALL_DIR` win.

| Installed tool | Version |
| --- | --- |
| Temurin JDK | 25.0.5.1, macOS x64 |
| Ghidra | 12.2 |
| JADX / APKTool / aapt2 | 1.5.7 / 3.0.3 / bundled macOS executable |
| APKID | 3.2.0, isolated Python 3.12 environment |
| Semgrep | 1.182.0, isolated Python 3.12 environment |
| BBOT | 3.1.1, isolated Python 3.12 environment |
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

Nine local MCP servers completed initialization and tool discovery: Android
research, BBOT, static binary triage, Ghidra, MVT, Volatility, HackerOne,
agent-browser, and Protoscope. This checks the MCP connection and exported tools;
it does not run scans or verify every tool against a target. Browser startup
was exercised using `about:blank`. .NET and ILSpy were bootstrapped locally,
and the analysis service passed its loopback health check.

Ghidra projects use `~/AutoHunt/cache/ghidra-projects`. Ghidra rejects project
paths containing dot-prefixed directory names, including `.dreadnode`. Its MCP
script pins `mcp<2` because pyghidra-mcp uses the version 1 FastMCP API.
JPype 1.8.0 and 1.8.1 are excluded because of the upstream
[PyGhidra startup regression](https://github.com/NationalSecurityAgency/ghidra/issues/10466).
The BBOT MCP wrapper installs only its own Python dependencies and invokes
the separately installed `bbot` executable.

Optional cloud and backend-dependent capabilities are disabled in this
machine's `~/.dreadnode/local-capability-state.json`; their source bundles are
preserved. This includes Atlassian, Azure DevOps, GitHub, GitLab, Linear,
Spectra Assure, BloodHound, BloodHound Enterprise, Ghostwriter, Mythic, and
Sliver. Network-ops remains disabled, including its password/hash-cracking
dependencies. Saved selection was backed up before this change. Enable a
configured integration in the Installed capability view when needed.

Within enabled capabilities, optional MCP connectors show a prerequisite
instead of repeatedly failing at startup. Export the settings before launching
or restarting AutoHunt:

| Integration | Settings needed |
| --- | --- |
| Caido wrappers | `CAIDO_URL`, with the Caido application running and authenticated |
| Thermoptic | `THERMOPTIC_PROXY_URL`, with the proxy running |
| Burp | `BURP_MCP_URL`, with the Burp MCP extension running |
| Shodan | `SHODAN_API_KEY` |
| Jira | `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` |
| GitHub web tools | `GITHUB_TOKEN` |
| Linear web tools | `LINEAR_API_KEY` or `LINEAR_ACCESS_TOKEN` |
| SecurityContext | `SECURITYCONTEXT_API_KEY` |

`AUTOHUNT_LOCAL_SERVICES` accepts comma-separated qualified local backend
names, such as `web-security:burp`, to opt into an application's default URL.
Installing an MCP client does not configure or start the backing application.
BBOT's optional graph-query tools also require an operator-configured Neo4j
service; the BBOT MCP connection itself does not require that service.

Run the focused application checks with:

```sh
.venv/bin/python -P -m unittest discover -s tests
```
