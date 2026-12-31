<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/capabilities/dependencies-and-checks.mdx -->
<!-- public: https://docs.dreadnode.io/capabilities/dependencies-and-checks/ -->
<!-- bundle: capability-authoring.json (regenerate via `just docs sync` or pre-commit) -->

# Dependencies & Checks

> Declare sandbox install steps and preflight checks that run when a capability loads.

Some capabilities need packages, system tools, or setup scripts before they work. Declare those under `dependencies:` and the sandbox runtime installs them after the capability syncs and before its components register. Declare `checks:` and the loader verifies the environment every time the capability loads.

```
dependencies:
  python: [requests, httpx]
  packages: [libssl-dev]
  scripts: [scripts/setup.sh]

checks:
  - name: python-available
    command: python --version
  - name: subfinder-installed
    command: command -v subfinder
```

Together they cover the install step (once per sandbox) and the verification step (every load).

## Dependencies

Three categories, all sandbox-specific. Local installs ignore them — you manage your own Python env.

For Python MCP servers and subprocess workers, prefer shipping each as a self-contained PEP 723 script and invoking it through `uv run` — the same file works locally and in a sandbox without touching `dependencies.python`. See [MCP servers](./mcp-servers.md#python-mcp-servers-with-uv) and [Workers](./workers.md#declaring-dependencies-with-uv) for the pattern.

| Field      | Installed by                                     | Use for                                                 |
| ---------- | ------------------------------------------------ | ------------------------------------------------------- |
| `python`   | `uv pip install` (falls back to `pip`)           | Python packages the capability imports                  |
| `packages` | `sudo apt-get update && sudo apt-get install -y` | System packages (Debian-based sandboxes)                |
| `scripts`  | `bash`                                           | Arbitrary setup scripts relative to the capability root |

```
dependencies:
  python:
    - requests>=2.31
    - dnspython==2.6.1
  packages:
    - libpcap-dev
    - nmap
  scripts:
    - scripts/install_pd_tools.sh
    - scripts/seed_rules.sh
```

The runtime installs in a fixed order: `packages` → `python` → `scripts`. On the default non-root sandbox image, the package step refreshes apt indexes with `sudo apt-get update` before `sudo apt-get install -y`. Scripts run in declaration order with the capability root as their working directory. Non-zero exit codes fail the install for that capability.

When multiple capabilities are bound to the same runtime, `python` deps are unioned across all of them and installed in a single `uv pip install` call — version conflicts surface immediately as a resolver error. That call targets whichever Python environment the runtime is using: an active virtualenv when the image provides one, otherwise the image’s system Python via `--system` and `sudo`.

### When the runtime re-runs installs

A successful pass marks the capability with an internal `.dreadnode-installed` file inside its sync cache, so subsequent boots skip `packages` and `scripts` for capabilities that haven’t changed. When you publish a new version of the capability, the sync replaces the cache directory and the install runs fresh on the next boot — you don’t need to bump or clear anything yourself.

`python` deps re-install on every boot so the environment re-resolves whenever the binding set changes. `pip` and `uv pip` are fast no-ops when nothing is missing, and neither contacts an index when every requirement is already satisfied.

`packages` is skipped entirely when every declared package is already installed, checked with `dpkg-query`. This matters because `apt-get update` contacts the archives whether or not anything needs installing, so the step has to be avoided rather than merely made fast.

Adding a capability to a runtime that is already up reruns this same pipeline, so it can take as long as a cold start. The runtime reports the step it is on while it works — which capability is downloading, which install step is running — and the UI shows them as they arrive. Give a slow install time to finish rather than reloading the page: the runtime keeps serving throughout, and the install carries on whether or not anything is watching.

### Putting tools on PATH

If your install scripts drop binaries into a directory that isn’t already on PATH — a Go bin dir, `~/.local/bin`, a project-discovery install dir — declare those directories under `dependencies.path`:

```
dependencies:
  scripts:
    - scripts/install_tools.sh
  path:
    - $HOME/go/bin
    - $HOME/.local/bin
```

Entries may use `$HOME`/`${VAR}` placeholders. The runtime **appends** them to PATH — after the image’s existing PATH, so the platform’s verified copy of a tool wins over one a capability ships — and everything the runtime spawns inherits the result: install scripts, preflight checks, MCP subprocesses, and the agent’s own shell tools. Because the SDK applies this (not the platform), it works the same under a local `dreadnode serve`. An `export PATH=...` inside an install script only affects that script and its children, so declaring the directory here is what makes the tool resolvable afterward.

### Writing installs that work offline

Self-hosted deployments can run with no route to the internet, and the install pipeline runs on every boot where the capability has changed — not just the first. An install step that re-downloads something it already has will fail there, and it wastes time everywhere else.

On a deployment marked air-gapped, the platform installs without network access rather than trusting steps to be quiet. `python` resolves from the local cache and what is already installed; `packages` is not requested at all when something is missing, and is reported as an unmet prerequisite instead. **Your scripts still run**, because a capability whose tools are already present has to keep working — which makes their contents the one part of the pipeline that can still reach out. A script that fetches something it does not already have will fail, that failure is bounded rather than left to hang, and it is recorded as an outbound attempt rather than a generic error.

Guard every fetch on the artefact it produces:

Terminal window

```
if ! command -v mytool &>/dev/null; then
  curl -fsSL "https://example.com/mytool.tar.gz" | tar -xz -C /usr/local/bin
fi

if [ ! -f /opt/vendor/tool.jar ]; then
  curl -fsSL "https://example.com/tool.jar" -o /opt/vendor/tool.jar
fi
```

`python` and `packages` already behave this way. `scripts` cannot, because only you know what a script produces — so the guard is your responsibility, and it is what lets an operator pre-install your tooling into a custom runtime image and have your script quietly do nothing.

Two more things help:

**Pin your versions.** `go install ...@latest`, `npm install -g pkg`, and unpinned downloads resolve differently over time, so the same capability version produces different tooling on different days. Pin them, and the runtime becomes reproducible and describable in an SBOM.

**Read endpoints from the environment.** Anything that resolves packages from a registry already reads the standard variables (`UV_INDEX_URL`, `PIP_INDEX_URL`, `GOPROXY`, `HF_ENDPOINT`, and the proxy set), and your scripts inherit them, so an operator running internal mirrors gets them for free. For a service your capability talks to, read its address from an environment variable rather than hardcoding a public host — operators can set it per-deployment.

### When installs fail

Install failures log on the runtime but **do not block** the capability from loading — the loader will still register its components, and any preflight `checks:` you’ve declared run afterward. A failure also marks the capability’s component health as `error`, so a runtime whose dependencies never landed reports as degraded rather than clean. When a check goes red or health shows an install error, fix the manifest or the host environment and reload.

## Checks

Checks are shell commands that must exit 0 for the capability to be considered healthy. They run at capability load time with a 5-second timeout per check.

```
checks:
  - name: python-available
    command: python --version
  - name: sqlite-fts5
    command: python -c "import sqlite3; conn = sqlite3.connect(':memory:'); conn.execute('create virtual table t using fts5(x)')"
  - name: subfinder
    command: command -v subfinder >/dev/null 2>&1
```

Each check runs with the capability root as its working directory, so relative paths like `scripts/foo.py` or `tools/probe.sh` resolve against the installed capability.

Each check produces a component health entry with `kind="check"`. Failed checks surface in the TUI capability manager with the command and exit code. The capability still loads — failed checks don’t block it, but operators see the red signal.

Failed checks also reach the **agent**: when an agent runs from a capability with failed checks, the runtime prepends a `## Runtime Tooling Health` block to its system prompt listing the missing tools and instructing it to engage the operator rather than proceeding with a tool-dependent task on a broken host. This is automatic for any capability that declares `checks:` — the agent no longer silently half-completes work with missing binaries. Declare a check for every external tool your capability’s agents call, and they inherit this protection for free.

Note

Checks are the right place for “does this host have the tool I call?” verification. They are **not** the right place for fetching data or running tests — a 5-second budget and load-time execution make them a smoke test, not a full verifier.

## Common pattern

Use them as a pair: `dependencies` prepares the environment, `checks` verifies it worked.

```
dependencies:
  scripts:
    - scripts/install_pd_tools.sh

checks:
  - name: subfinder
    command: command -v subfinder >/dev/null 2>&1
  - name: httpx
    command: command -v httpx >/dev/null 2>&1
  - name: nuclei
    command: command -v nuclei >/dev/null 2>&1
```

When a capability ships local orchestration around third-party binaries, this pattern makes failures visible before the agent tries to call a missing tool.

## Inspecting results

The TUI capability manager lists check names with pass/fail state on each capability’s detail panel. From a worker, `client.fetch_runtime_info()` returns the same health list for programmatic monitoring.
