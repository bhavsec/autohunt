# dreadnode.capabilities

Source: [https://docs.dreadnode.io/sdk/capabilities/](https://docs.dreadnode.io/sdk/capabilities/)

<a id="_top"></a>

> API reference for the dreadnode.capabilities module.

Dreadnode capabilities.

Load capability directories that extend agent functionality with agents, tools,
skills, and MCP servers.

<a id="agentdef"></a>

## AgentDef

```python
AgentDef(
    name: str,
    description: str,
    model: str = "inherit",
    engine: str = "inherit",
    system_prompt: str = "",
    tools: dict[str, bool] = dict(),
    skills: list[str] = list(),
    metadata: dict[str, Any] | None = None,
    capability: str | None = None,
    source_path: Path | None = None,
)
```

Agent definition resolved from markdown frontmatter.

<a id="engine"></a>

### engine

```python
engine: str = 'inherit'
```

Loop owner: `inherit` (→ runtime default → `native`), a built-in engine
name (e.g. `claude-code`), or a `mod:attr` reference. Resolves with the
same precedence as `model`.

<a id="agentlinkdef"></a>

## AgentLinkDef

```python
AgentLinkDef(
    kind: Literal["delegate", "subagent", "handoff"],
    source: str,
    target: str,
)
```

Synthetic capability link between agents.

<a id="capability"></a>

## Capability

```python
Capability(
    capability: str | Path,
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
    bundled: bool = False,
)
```

Resolved capability ready for SDK and runtime use.

<a id="bundled"></a>

### bundled

```python
bundled: bool
```

Whether this capability is the SDK-internal bundled platform capability.

Set by the loader (via `load_capability(path, bundled=True)`) for
exactly the capability shipped in `dreadnode/builtin_capabilities`.
Not a manifest field; not author-settable (CAP-IDENT-004/005).

<a id="worker_defs"></a>

### worker\_defs

```python
worker_defs: list[WorkerDef]
```

Parsed worker entries from capability.yaml (CAP-WRK-001).

Module import is deferred to the `WorkerLifecycleManager`, which
evaluates the gate (CAP-WRK-007) before importing.

<a id="discover"></a>

### discover

```python
discover(
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
    workspace_dir: Path | None = None,
    host: str = "local",
) -> DiscoverResult
```

Discover capabilities for a specific host type.

<a id="flag_env_vars"></a>

### flag\_env\_vars

```python
flag_env_vars() -> dict[str, str]
```

Build CAPABILITY\_FLAG\_\_\* env vars from resolved flags (CAP-FLAG-020).

<a id="list"></a>

### list

```python
list(
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
) -> builtins.list[str]
```

List capability names visible from the configured search paths.

<a id="resolve_flags"></a>

### resolve\_flags

```python
resolve_flags(
    persisted: dict[str, bool] | None = None,
    env_overrides: dict[str, bool] | None = None,
    cli_overrides: dict[str, bool] | None = None,
) -> None
```

Resolve effective flag state from the four-layer override stack.

<a id="capabilitymanifest"></a>

## CapabilityManifest

Capability manifest stored in OCI config and on disk.

<a id="capabilitysyncclient"></a>

## CapabilitySyncClient

```python
CapabilitySyncClient(
    api: ApiClient,
    org: str,
    workspace: str,
    cache_dir: Path,
    runtime_id: str,
    on_progress: Callable[[str, int, int], None]
    | None = None,
)
```

Downloads runtime capabilities from the platform into a local cache.

CAP-LOAD-010: sync before runtime starts.
CAP-LOAD-012: cache is runtime-managed.
CAP-LOAD-013: produces same directory layout the loader expects.

<a id="sync"></a>

### sync

```python
sync() -> SyncResult
```

Sync runtime capabilities from the platform.

Downloads enabled capabilities into the cache directory.
Uses digest-based caching to skip unchanged capabilities.

<a id="discoverresult"></a>

## DiscoverResult

```python
DiscoverResult(
    capabilities: dict[str, Capability] = dict(),
    disabled: dict[str, Capability] = dict(),
    failures: list[dict[str, Any]] = list(),
)
```

Result of capability discovery for a single host type.

<a id="loadfailure"></a>

## LoadFailure

```python
LoadFailure(name: str, path: Path, error: str)
```

A capability that failed to load.

<a id="loadoptions"></a>

## LoadOptions

```python
LoadOptions(base_dir: Path | None = None)
```

Options for loading a capability.

<a id="loadresult"></a>

## LoadResult

```python
LoadResult(
    capabilities: list[Capability] = list(),
    failures: list[LoadFailure] = list(),
)
```

Result of loading capabilities from search paths.

<a id="mcpserverdef"></a>

## MCPServerDef

```python
MCPServerDef(
    name: str,
    transport: Literal["stdio", "streamable-http"],
    command: str | None = None,
    args: list[str] = list(),
    env: dict[str, str] | None = None,
    cwd: str | Path | None = None,
    url: str | None = None,
    headers: dict[str, str] | None = None,
    optional_headers: set[str] = set(),
    auth: MCPServerAuth | None = None,
    timeout: float | None = None,
    init_timeout: float | None = None,
    when: list[str] | None = None,
    source: Literal["inline", "file"] | None = None,
)
```

Parsed MCP server definition from a capability manifest.

CAP-MCP-002: transport is inferred from fields (command -> stdio, url -> streamable-http).

<a id="to_server_config"></a>

### to\_server\_config

```python
to_server_config() -> t.Any
```

Convert to an MCPClient-compatible ServerConfig.

Resolves ${VAR} and ${VAR:-default} env placeholders at this point
(connect time), not at capability load time, so that capabilities
can be loaded/packaged without every secret being present.

<a id="syncerror"></a>

## SyncError

```python
SyncError(name: str, error: str)
```

A capability that failed to sync.

<a id="syncresult"></a>

## SyncResult

```python
SyncResult(
    synced: list[str] = list(),
    cached: list[str] = list(),
    removed: list[str] = list(),
    errors: list[SyncError] = list(),
    bindings: list[dict[str, Any]] = list(),
)
```

Result of runtime sync operation.

<a id="worker"></a>

## Worker

```python
Worker(name: str | None = None)
```

Capability worker — long-running background component.

Constructed at module level in a capability’s `workers/` directory.
Handler decorators register callables that the runtime dispatches during
the worker’s lifetime. Workers interact with the runtime exclusively
through a :class:`RuntimeClient` instance passed to each handler.

Construct a Worker (CAP-WAPI-001).

When loaded via a capability manifest, the manifest key is
authoritative. If *name* is omitted, the loader assigns the key;
if provided, it must match the key (mismatch is a validation
error). Standalone workers (CAP-WTOP-002) must provide *name*.

<a id="arun"></a>

### arun

```python
arun() -> None
```

Async peer of :meth:`run`: install signal handlers, then drive the worker.

Factored from :meth:`_run_until` so tests can drive the lifecycle
without touching process-wide signal state.

<a id="every"></a>

### every

```python
every(
    *,
    seconds: float | None = None,
    minutes: float | None = None,
    cron: str | None = None,
) -> t.Callable[[ClientHandler], ClientHandler]
```

Register a recurring schedule handler (CAP-WAPI-006).

Exactly one of *seconds*, *minutes*, or *cron* must be provided.
Handler signature: `async def handler(client) -> None`.

<a id="on_event"></a>

### on\_event

```python
on_event(
    kind: str,
) -> t.Callable[[EventHandler], EventHandler]
```

Register an event handler (CAP-WAPI-005).

Returns a decorator. The decorated function is invoked for each
broker event whose `kind` field matches *kind* exactly.
Handler signature: `async def handler(event, client) -> None`.

<a id="on_shutdown"></a>

### on\_shutdown

```python
on_shutdown(fn: ClientHandler) -> ClientHandler
```

Register a shutdown handler (CAP-WAPI-004).

Called once during worker stop, before the client is closed.
Receives the runtime client as its first argument.

<a id="on_startup"></a>

### on\_startup

```python
on_startup(fn: ClientHandler) -> ClientHandler
```

Register a startup handler (CAP-WAPI-003).

Called once when the worker starts, before any other handlers
are active. Receives the runtime client as its first argument.

<a id="run"></a>

### run

```python
run() -> None
```

Launch this worker as a standalone process (CAP-WTOP-002).

Reads `DREADNODE_RUNTIME_*` env vars (CAP-WENV-001..003) via
:class:`RuntimeClient`, runs the worker until SIGTERM/SIGINT.
Intended use::

```python
if __name__ == "__main__":
    worker.run()
```

Use :meth:`arun` if you already have a running event loop.

<a id="task"></a>

### task

```python
task(fn: ClientHandler) -> ClientHandler
```

Register a supervised long-running task (CAP-WAPI-007).

The decorated function runs for the worker’s lifetime. If it
returns or raises (except `CancelledError`), it is restarted
with exponential backoff.
Handler signature: `async def handler(client) -> None`.

<a id="get_default_capabilities_dir"></a>

## get\_default\_capabilities\_dir

```python
get_default_capabilities_dir() -> Path
```

Get the default user capabilities directory.

<a id="list_capabilities"></a>

## list\_capabilities

```python
list_capabilities(
    directory: str | Path | None = None,
) -> list[dict[str, t.Any]]
```

List available capabilities without fully loading them.

<a id="load_capabilities"></a>

## load\_capabilities

```python
load_capabilities(
    directory: str | Path | None = None,
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
) -> LoadResult
```

Load all capabilities from a directory.

<a id="load_capabilities_from_search_paths"></a>

## load\_capabilities\_from\_search\_paths

```python
load_capabilities_from_search_paths(
    search_paths: list[Path],
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
) -> LoadResult
```

Load capabilities from search paths.

If the same capability name appears in multiple directories, the first one wins.

<a id="load_capability"></a>

## load\_capability

```python
load_capability(
    path: str | Path,
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
    *,
    bundled: bool = False,
) -> t.Any
```

Load a capability from a directory.

`bundled` is a loader-gated flag the SDK sets only for the built-in
platform capability shipped in `dreadnode/builtin_capabilities`. Authors
cannot set it; the manifest contract has no corresponding field. Under
CAP-IDENT-004/005, bundled capabilities are exempt from wire-name
qualification and keep their bare tool names.

<a id="merge_capabilities"></a>

## merge\_capabilities

```python
merge_capabilities(
    capabilities: list[Any],
) -> MergedCapabilities
```

Merge multiple capabilities into one.

<a id="resolve_search_paths"></a>

## resolve\_search\_paths

```python
resolve_search_paths(
    *,
    capability_dirs: list[str | Path] | None = None,
    cwd: Path | None = None,
    user_dir: str | Path | None = None,
) -> list[Path]
```

Resolve capability discovery search paths (CAP-LOAD-001).

Precedence:

1. Project-local .dreadnode/capabilities
2. User-local ~/.dreadnode/capabilities
3. Explicit dirs (CLI flags)
4. DREADNODE\_CAPABILITY\_DIRS env list
   High-level resolved capability object.

<a id="capability-1"></a>

## Capability

```python
Capability(
    capability: str | Path,
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
    bundled: bool = False,
)
```

Resolved capability ready for SDK and runtime use.

<a id="bundled-1"></a>

### bundled

```python
bundled: bool
```

Whether this capability is the SDK-internal bundled platform capability.

Set by the loader (via `load_capability(path, bundled=True)`) for
exactly the capability shipped in `dreadnode/builtin_capabilities`.
Not a manifest field; not author-settable (CAP-IDENT-004/005).

<a id="worker_defs-1"></a>

### worker\_defs

```python
worker_defs: list[WorkerDef]
```

Parsed worker entries from capability.yaml (CAP-WRK-001).

Module import is deferred to the `WorkerLifecycleManager`, which
evaluates the gate (CAP-WRK-007) before importing.

<a id="discover-1"></a>

### discover

```python
discover(
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
    workspace_dir: Path | None = None,
    host: str = "local",
) -> DiscoverResult
```

Discover capabilities for a specific host type.

<a id="flag_env_vars-1"></a>

### flag\_env\_vars

```python
flag_env_vars() -> dict[str, str]
```

Build CAPABILITY\_FLAG\_\_\* env vars from resolved flags (CAP-FLAG-020).

<a id="list-1"></a>

### list

```python
list(
    *,
    cwd: Path | None = None,
    storage: Storage | None = None,
    capability_dirs: list[str | Path] | None = None,
) -> builtins.list[str]
```

List capability names visible from the configured search paths.

<a id="resolve_flags-1"></a>

### resolve\_flags

```python
resolve_flags(
    persisted: dict[str, bool] | None = None,
    env_overrides: dict[str, bool] | None = None,
    cli_overrides: dict[str, bool] | None = None,
) -> None
```

Resolve effective flag state from the four-layer override stack.

<a id="discoverresult-1"></a>

## DiscoverResult

```python
DiscoverResult(
    capabilities: dict[str, Capability] = dict(),
    disabled: dict[str, Capability] = dict(),
    failures: list[dict[str, Any]] = list(),
)
```

Result of capability discovery for a single host type.

<a id="read_local_capability_records"></a>

## read\_local\_capability\_records

```python
read_local_capability_records(
    path: Path,
) -> dict[str, dict[str, t.Any]]
```

Read persisted local capability records keyed by bare capability name.

<a id="read_local_capability_state"></a>

## read\_local\_capability\_state

```python
read_local_capability_state(path: Path) -> dict[str, bool]
```

Read persisted local capability state keyed by bare capability name.

<a id="write_local_capability_records"></a>

## write\_local\_capability\_records

```python
write_local_capability_records(
    path: Path, state: dict[str, dict[str, Any]]
) -> None
```

Persist structured local capability records keyed by bare capability name.

<a id="write_local_capability_state"></a>

## write\_local\_capability\_state

```python
write_local_capability_state(
    path: Path, state: dict[str, bool]
) -> None
```

Persist local capability state keyed by bare capability name.
Capability loader — v1 spec.

Load capabilities from disk, validate against the v1 contract,
and prepare for use.

See specs/capabilities/ for the canonical spec.

<a id="get_default_capabilities_dir-1"></a>

## get\_default\_capabilities\_dir

```python
get_default_capabilities_dir() -> Path
```

Get the default user capabilities directory.

<a id="list_capabilities-1"></a>

## list\_capabilities

```python
list_capabilities(
    directory: str | Path | None = None,
) -> list[dict[str, t.Any]]
```

List available capabilities without fully loading them.

<a id="load_capabilities-1"></a>

## load\_capabilities

```python
load_capabilities(
    directory: str | Path | None = None,
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
) -> LoadResult
```

Load all capabilities from a directory.

<a id="load_capabilities_from_search_paths-1"></a>

## load\_capabilities\_from\_search\_paths

```python
load_capabilities_from_search_paths(
    search_paths: list[Path],
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
) -> LoadResult
```

Load capabilities from search paths.

If the same capability name appears in multiple directories, the first one wins.

<a id="load_capability-1"></a>

## load\_capability

```python
load_capability(
    path: str | Path,
    options: LoadOptions | None = None,
    source: Literal["runtime", "local"] = "local",
    *,
    bundled: bool = False,
) -> t.Any
```

Load a capability from a directory.

`bundled` is a loader-gated flag the SDK sets only for the built-in
platform capability shipped in `dreadnode/builtin_capabilities`. Authors
cannot set it; the manifest contract has no corresponding field. Under
CAP-IDENT-004/005, bundled capabilities are exempt from wire-name
qualification and keep their bare tool names.

<a id="load_worker_from_def"></a>

## load\_worker\_from\_def

```python
load_worker_from_def(
    worker_def: WorkerDef,
    capability_path: Path,
    capability_name: str,
) -> t.Any
```

Import a worker module on behalf of the lifecycle manager (CAP-WRK-002, CAP-WRK-007).

Only called when the worker’s gate is satisfied. Enforces exactly one
`Worker` instance per file. Assigns the manifest key as the worker’s
name when the constructor omitted it; validates equality when provided.

Raises `ImportError` on module import failure or `ValueError` when
the file exposes zero or multiple `Worker` instances, or when the
constructor name conflicts with the manifest key.

<a id="merge_capabilities-1"></a>

## merge\_capabilities

```python
merge_capabilities(
    capabilities: list[Any],
) -> MergedCapabilities
```

Merge multiple capabilities into one.

<a id="parse_mcp_servers"></a>

## parse\_mcp\_servers

```python
parse_mcp_servers(
    mcp: dict[str, Any] | None,
    capability_path: Path,
    component_health: list[dict[str, Any]] | None = None,
    *,
    declared_flags: set[str] | None = None,
    manifest_path: Path | None = None,
) -> list[MCPServerDef]
```

Parse MCP server definitions from a capability manifest.

CAP-MCP-001: files and inline servers are merged, inline wins on name conflict.
Returns empty list for mcp={} (explicit disable).
Auto-discovers .mcp.json and mcp.json when mcp is None.

<a id="parse_workers"></a>

## parse\_workers

```python
parse_workers(
    workers: dict[str, Any] | None,
    capability_path: Path,
    component_health: list[dict[str, Any]] | None = None,
    *,
    declared_flags: set[str] | None = None,
    manifest_path: Path | None = None,
) -> list[WorkerDef]
```

Parse worker entries from a capability manifest (CAP-WRK-001).

Returns an empty list when *workers* is None or `\{\}`. Validates each
entry’s name, `path`, and optional `when:` predicate. Paths that fail
validation produce a `component_health` error entry but don’t abort
the rest of the capability load (mirrors `CAP-MCP-007`).

<a id="preload_dependency_specs"></a>

## preload\_dependency\_specs

```python
preload_dependency_specs(
    workspace_dir: Path,
) -> list[tuple[str, Path, DependencySpec]]
```

Enumerate dependency specs for capabilities synced into `workspace_dir`.

Used by the install pipeline (`dreadnode.capabilities.install`) before
`Capability.discover` runs, so dependency installs land before preflight
`checks:` execute. Parses `capability.yaml` only — does not resolve
agents, tools, hooks, or workers.

Skips entries that are not directories, hidden, missing a manifest, or
whose manifest fails to parse — failures are absorbed here and surfaced
by the loader proper, which records them via the load-failure path.

<a id="reset_worker_modules"></a>

## reset\_worker\_modules

```python
reset_worker_modules(capability_name: str) -> None
```

Reset shared worker imports before starting a new capability worker group.

<a id="resolve_search_paths-1"></a>

## resolve\_search\_paths

```python
resolve_search_paths(
    *,
    capability_dirs: list[str | Path] | None = None,
    cwd: Path | None = None,
    user_dir: str | Path | None = None,
) -> list[Path]
```

Resolve capability discovery search paths (CAP-LOAD-001).

Precedence:

1. Project-local .dreadnode/capabilities
2. User-local ~/.dreadnode/capabilities
3. Explicit dirs (CLI flags)
4. DREADNODE\_CAPABILITY\_DIRS env list
   Capability sync — downloads capabilities from the platform.

See specs/capabilities/runtime.md (CAP-LOAD-010..013).

<a id="capabilitysyncclient-1"></a>

## CapabilitySyncClient

```python
CapabilitySyncClient(
    api: ApiClient,
    org: str,
    workspace: str,
    cache_dir: Path,
    runtime_id: str,
    on_progress: Callable[[str, int, int], None]
    | None = None,
)
```

Downloads runtime capabilities from the platform into a local cache.

CAP-LOAD-010: sync before runtime starts.
CAP-LOAD-012: cache is runtime-managed.
CAP-LOAD-013: produces same directory layout the loader expects.

<a id="sync-1"></a>

### sync

```python
sync() -> SyncResult
```

Sync runtime capabilities from the platform.

Downloads enabled capabilities into the cache directory.
Uses digest-based caching to skip unchanged capabilities.

<a id="localinstallclient"></a>

## LocalInstallClient

```python
LocalInstallClient(
    api: ApiClient,
    org: str,
    local_dir: Path,
    state_path: Path,
)
```

Install registry-backed capabilities into the local user store.

<a id="localinstallresult"></a>

## LocalInstallResult

```python
LocalInstallResult(
    installed_name: str,
    source: str,
    overwritten: bool = False,
)
```

Result of a local registry-backed capability install.

<a id="localuninstallresult"></a>

## LocalUninstallResult

```python
LocalUninstallResult(
    name: str,
    removed_disk: bool,
    removed_state: bool,
    was_symlink: bool,
)
```

Result of uninstalling a local capability.

<a id="syncerror-1"></a>

## SyncError

```python
SyncError(name: str, error: str)
```

A capability that failed to sync.

<a id="syncresult-1"></a>

## SyncResult

```python
SyncResult(
    synced: list[str] = list(),
    cached: list[str] = list(),
    removed: list[str] = list(),
    errors: list[SyncError] = list(),
    bindings: list[dict[str, Any]] = list(),
)
```

Result of runtime sync operation.

<a id="bare_capability_name"></a>

## bare\_capability\_name

```python
bare_capability_name(qualified_name: str) -> str
```

Extract the bare name from an org-qualified capability name.

e.g., ‘acme/github’ -> ‘github’
If no ’/’ present, returns the name as-is.

<a id="decode_capability_dirname"></a>

## decode\_capability\_dirname

```python
decode_capability_dirname(dirname: str) -> str
```

Decode a directory name back to a capability name.

Replaces the first ’\_’ with ’/’ (canonical names have exactly one ’/’).
e.g., ‘acme\_github’ -> ‘acme/github’

<a id="encode_capability_dirname"></a>

## encode\_capability\_dirname

```python
encode_capability_dirname(name: str) -> str
```

Encode a capability name for use as a directory name.

Replaces ’/’ with ’\_’ to avoid nested directories. This is bijective
because capability name parts follow [a-z0-9][a-z0-9-]\* (no underscores).
e.g., ‘acme/github’ -> ‘acme\_github’

<a id="install_local"></a>

## install\_local

```python
install_local(
    *,
    source_path: Path,
    local_dir: Path,
    state_path: Path,
    name: str,
    version: str,
    overwrite: bool,
    copy: bool = False,
) -> LocalInstallResult
```

Install a capability from a local directory into the user store.

By default, creates a symlink so edits to the source are live.
Pass `copy=True` to create a frozen snapshot instead.

The caller is responsible for validating the capability before calling
this function (e.g. via `Capability(source_path)`).

<a id="uninstall_local"></a>

## uninstall\_local

```python
uninstall_local(
    *, name: str, local_dir: Path, state_path: Path
) -> LocalUninstallResult
```

Uninstall a locally-managed capability.

Removes the on-disk entry first (symlink or directory), then the state
record. Idempotent: a missing disk entry or state record is not an error.

Symlinks (created by `install_local` for local-path installs) are
unlinked, never followed. `shutil.rmtree` would refuse a symlink with
`OSError` — we mirror the install-side branching at `install_local`.
Capability type definitions — v1 spec.

See specs/capabilities/contract.md for the canonical schema.

<a id="agentdef-1"></a>

## AgentDef

```python
AgentDef(
    name: str,
    description: str,
    model: str = "inherit",
    engine: str = "inherit",
    system_prompt: str = "",
    tools: dict[str, bool] = dict(),
    skills: list[str] = list(),
    metadata: dict[str, Any] | None = None,
    capability: str | None = None,
    source_path: Path | None = None,
)
```

Agent definition resolved from markdown frontmatter.

<a id="engine-1"></a>

### engine

```python
engine: str = 'inherit'
```

Loop owner: `inherit` (→ runtime default → `native`), a built-in engine
name (e.g. `claude-code`), or a `mod:attr` reference. Resolves with the
same precedence as `model`.

<a id="agentlinkdef-1"></a>

## AgentLinkDef

```python
AgentLinkDef(
    kind: Literal["delegate", "subagent", "handoff"],
    source: str,
    target: str,
)
```

Synthetic capability link between agents.

<a id="dependencyspec"></a>

## DependencySpec

```python
DependencySpec(
    python: list[str] = list(),
    packages: list[str] = list(),
    scripts: list[str] = list(),
    path: list[str] = list(),
)
```

Declared runtime dependencies from capability.yaml.

These fields are sandbox-specific — they describe what a managed
sandbox (E2B/Docker) needs. Ignored for local installs.

<a id="healthcheck"></a>

## HealthCheck

```python
HealthCheck(name: str, command: str)
```

Pre-flight check definition from capability.yaml.

Runs on load for enabled capabilities. Exit code 0 = pass, non-zero = fail.
Failed checks produce a component\_health entry with kind=“check”.

<a id="loadfailure-1"></a>

## LoadFailure

```python
LoadFailure(name: str, path: Path, error: str)
```

A capability that failed to load.

<a id="loadoptions-1"></a>

## LoadOptions

```python
LoadOptions(base_dir: Path | None = None)
```

Options for loading a capability.

<a id="loadresult-1"></a>

## LoadResult

```python
LoadResult(
    capabilities: list[Capability] = list(),
    failures: list[LoadFailure] = list(),
)
```

Result of loading capabilities from search paths.

<a id="mcpserverauth"></a>

## MCPServerAuth

```python
MCPServerAuth(
    type: Literal["oauth"] = "oauth",
    scope: str | None = None,
    client_name: str | None = None,
)
```

Parsed `auth:` block from an MCP server manifest entry.

Only OAuth is supported today; `type` is reserved for future
auth schemes (e.g. `api_key`, `mTLS`). Bound to streamable-HTTP
transports — declaring `auth:` on a stdio server is rejected at
load time (stdio servers handle their own auth in the subprocess).

<a id="mcpserverdef-1"></a>

## MCPServerDef

```python
MCPServerDef(
    name: str,
    transport: Literal["stdio", "streamable-http"],
    command: str | None = None,
    args: list[str] = list(),
    env: dict[str, str] | None = None,
    cwd: str | Path | None = None,
    url: str | None = None,
    headers: dict[str, str] | None = None,
    optional_headers: set[str] = set(),
    auth: MCPServerAuth | None = None,
    timeout: float | None = None,
    init_timeout: float | None = None,
    when: list[str] | None = None,
    source: Literal["inline", "file"] | None = None,
)
```

Parsed MCP server definition from a capability manifest.

CAP-MCP-002: transport is inferred from fields (command -> stdio, url -> streamable-http).

<a id="to_server_config-1"></a>

### to\_server\_config

```python
to_server_config() -> t.Any
```

Convert to an MCPClient-compatible ServerConfig.

Resolves ${VAR} and ${VAR:-default} env placeholders at this point
(connect time), not at capability load time, so that capabilities
can be loaded/packaged without every secret being present.

<a id="workerdef"></a>

## WorkerDef

```python
WorkerDef(
    name: str,
    path: Path | None = None,
    command: str | None = None,
    args: list[str] = list(),
    env: dict[str, str] = dict(),
    when: list[str] | None = None,
)
```

Parsed worker entry from a capability manifest.

Two kinds, mutually exclusive (CAP-WTOP-004):

- In-process Python worker — populates :attr:`path`; the runtime imports
  the module and drives the :class:`Worker` instance via `WorkerRunner`.
- Subprocess worker — populates :attr:`command` (with optional
  :attr:`args` / :attr:`env`); the runtime spawns and supervises it,
  injecting the `DREADNODE_RUNTIME_*` env contract (CAP-WENV-001..003).

See CAP-WRK-001/002/007 and CAP-WTOP-004..009 in specs/capabilities/workers.md.

<a id="is_subprocess"></a>

### is\_subprocess

```python
is_subprocess: bool
```

True when this worker is a runtime-spawned subprocess (CAP-WTOP-004).

<a id="workflowdef"></a>

## WorkflowDef

```python
WorkflowDef(path: Path, name: str | None = None)
```

Parsed workflow entry from a capability manifest.

Declared as a **list of source paths**, symmetric with `agents`/`tools`/
`hooks`/`skills` rather than the name-keyed `workers` map: there is one
`Workflow` object per file, so the name lives in the source and cannot
drift from a second declaration in the manifest (PRD §19 D-08).

The compiled topology is produced at *build* time and travels in the package
— the platform never imports capability Python.

<a id="name"></a>

### name

```python
name: str | None = None
```

Filled in after compilation; the `Workflow(name=...)` from the source.
Capability flag definitions, validation, and resolution — v1 spec.

See specs/capabilities/flags.md for the canonical rules (CAP-FLAG-\*).

<a id="flagdef"></a>

## FlagDef

```python
FlagDef(name: str, description: str, default: bool = False)
```

Author-declared flag from capability.yaml.

<a id="resolvedflag"></a>

## ResolvedFlag

```python
ResolvedFlag(
    name: str,
    description: str,
    default: bool,
    effective: bool,
    source: Literal["default", "binding", "env", "cli"],
)
```

Effective flag state after merging the four-layer override stack.

<a id="evaluate_when"></a>

## evaluate\_when

```python
evaluate_when(
    when: list[str] | None, resolved: list[ResolvedFlag]
) -> bool
```

Evaluate a `when` predicate against resolved flag state.

Returns True if the component should be loaded (CAP-FLAG-011).

<a id="flag_to_env_name"></a>

## flag\_to\_env\_name

```python
flag_to_env_name(
    capability_name: str, flag_name: str
) -> str
```

Convention env var injected into MCP subprocesses and tool imports (CAP-FLAG-021).

<a id="override_env_name"></a>

## override\_env\_name

```python
override_env_name(
    capability_name: str, flag_name: str
) -> str
```

User-facing override env var (CAP-FLAG-032).

<a id="parse_cli_flags"></a>

## parse\_cli\_flags

```python
parse_cli_flags(
    raw: list[str] | None,
) -> dict[str, dict[str, bool]]
```

Parse `--capability-flag capability.flag=true|false` values (CAP-FLAG-033).

<a id="read_env_overrides"></a>

## read\_env\_overrides

```python
read_env_overrides(
    capability_name: str, flag_defs: list[FlagDef]
) -> dict[str, bool]
```

Read `DREADNODE_CAPABILITY_FLAG__*` overrides from `os.environ` (CAP-FLAG-032).

<a id="resolve_flags-2"></a>

## resolve\_flags

```python
resolve_flags(
    flag_defs: list[FlagDef],
    persisted: dict[str, bool] | None = None,
    env_overrides: dict[str, bool] | None = None,
    cli_overrides: dict[str, bool] | None = None,
) -> list[ResolvedFlag]
```

Resolve effective state for each declared flag via the four-layer stack.

<a id="validate_flags_block"></a>

## validate\_flags\_block

```python
validate_flags_block(
    raw: dict[str, Any] | None, manifest_path: Path
) -> list[FlagDef]
```

Validate the top-level `flags` block and return parsed definitions.

Returns an empty list when *raw* is None or `\{\}`.

<a id="validate_when"></a>

## validate\_when

```python
validate_when(
    when: Any,
    declared_flags: set[str],
    component_name: str,
    manifest_path: Path,
    *,
    source: str = "inline",
    component_kind: str = "MCP server",
) -> list[str] | None
```

Validate a `when` predicate on a gate-eligible component (MCP server or worker).

Returns the validated flag-name list, or None for “always load”.
Capability worker — long-running background component.

A Worker is constructed at module level in a capability’s `workers/*.py` file.
Decorator-based handlers register callables; the runtime dispatches them during
the worker’s lifetime.

Example::

```python
from dreadnode.capabilities.worker import Worker, EventEnvelope, RuntimeClient


worker = Worker(name="bridge")


@worker.on_startup
async def connect(client: RuntimeClient) -> None:
    worker.state["ws"] = await open_websocket()


@worker.on_event("turn.completed")
async def on_turn(event: EventEnvelope, client: RuntimeClient) -> None:
    await forward_result(worker.state["ws"], event.payload)


@worker.every(seconds=30)
async def heartbeat(client: RuntimeClient) -> None:
    await worker.state["ws"].ping()
```

<a id="clienthandler"></a>

## ClientHandler

```python
ClientHandler = Callable[["RuntimeClient"], Awaitable[None]]
```

Signature for on\_startup, on\_shutdown, every, and task handlers.

<a id="eventhandler"></a>

## EventHandler

```python
EventHandler = Callable[
    ["RuntimeEventEnvelope", "RuntimeClient"],
    Awaitable[None],
]
```

Signature for on\_event handlers.

<a id="runtimeclient"></a>

## RuntimeClient

```python
RuntimeClient(
    server_url: str | None = None,
    *,
    auth_token: str | None = None,
    transport: AsyncBaseTransport | None = None,
    default_notify_source: str | None = None,
    default_session_labels: dict[str, list[str]]
    | None = None,
    default_session_origin: str | None = None,
    default_session_group_id: str | None = None,
)
```

Client for interacting with a running Dreadnode runtime server.

Provides session management, chat streaming, event subscription,
and runtime discovery. Assumes the server is already running —
use :class:`~dreadnode.app.client.managed_client.ManagedRuntimeClient`
when you need to start or manage the server process.

<a id="is_started"></a>

### is\_started

```python
is_started: bool
```

Whether the client has verified server connectivity.

<a id="archive_session"></a>

### archive\_session

```python
archive_session(
    session_id: str, *, archived: bool = True
) -> None
```

Toggle a session’s archived state on the platform.

`archived=True` archives; `archived=False` unarchives. Both
endpoints are idempotent on the platform side, so the caller can
use this to drive a one-key toggle without tracking prior state.

<a id="browse_session_facets"></a>

### browse\_session\_facets

```python
browse_session_facets(
    *,
    archived: Literal[
        "active", "inactive", "archived", "any"
    ] = "active",
    label: list[str] | None = None,
    user_id: str | None = None,
    project_id: list[str] | None = None,
    origin: list[str] | None = None,
    search: str | None = None,
    include_workload_sessions: bool = False,
) -> models.SessionFacets
```

Per-key value counts for the sidebar facets on the table view.

Parallels :meth:`browse_sessions` — takes the same filter set
(minus pagination / sort) and returns a typed
:class:`~dreadnode.app.client.models.SessionFacets` envelope.
Keys with zero matches are omitted by the platform, so the result
only carries the keys the caller can act on. Honors the same
SES-LST-009 workload default as the list endpoint.

<a id="browse_sessions"></a>

### browse\_sessions

```python
browse_sessions(
    *,
    page: int = 1,
    limit: int = 20,
    sort_by: Literal[
        "updated_at",
        "last_message_at",
        "created_at",
        "message_count",
    ] = "updated_at",
    sort_dir: Literal["asc", "desc"] = "desc",
    archived: Literal[
        "active", "inactive", "archived", "any"
    ] = "active",
    label: list[str] | None = None,
    user_id: str | None = None,
    project_id: list[str] | None = None,
    origin: list[str] | None = None,
    search: str | None = None,
    include_workload_sessions: bool = False,
) -> models.SessionListResult
```

Paginated browse of platform-persisted sessions for this workspace.

Pass-through for the platform’s `GET /sessions` query shape — the
runtime forwards every kwarg as a query param and returns the
platform’s paginated envelope verbatim. In-process sessions are
not merged on this path; the table view trusts that
`_register_session_with_platform` syncs new sessions within a
turn. Use :meth:`list_sessions` for live in-process state.

`include_workload_sessions` (SES-LST-009) defaults to `False`
so the table view hides eval (and future optimization / training
/ world) runs. Callers that want them — the agents page, analytics
— pass `True`.

<a id="cancel_session"></a>

### cancel\_session

```python
cancel_session(session_id: str) -> None
```

Cancel the active turn for a session.

<a id="close"></a>

### close

```python
close() -> None
```

Close network resources (HTTP client and interactive transport).

<a id="compact_session"></a>

### compact\_session

```python
compact_session(
    session_id: str, *, guidance: str = ""
) -> dict[str, t.Any]
```

Request manual compaction of a session.

<a id="create_session"></a>

### create\_session

```python
create_session(
    *,
    capability: str | None = None,
    agent: str | None = None,
    model: str | None = None,
    session_id: str | None = None,
    group_id: str | None = None,
    project: str | None = None,
    generate_params_extra: dict[str, Any] | None = None,
    policy: str | dict[str, Any] | None = None,
    labels: dict[str, list[str]] | None = None,
    origin: str | None = None,
    project_memory_scope_kind: str | None = None,
    enable_project_memory_preload: bool | None = None,
    project_memory_preload_limit: int | None = None,
) -> models.SessionInfo
```

Create or resolve a session on the server.

If *session\_id* is provided and a session with that ID already
exists, the call is idempotent and returns the existing session
(CAP-WCLI-003).

<a id="delete_session"></a>

### delete\_session

```python
delete_session(session_id: str) -> None
```

Delete a server session.

<a id="execute_shell"></a>

### execute\_shell

```python
execute_shell(
    command: str,
    *,
    cwd: str | None = None,
    timeout: int = 30,
) -> dict[str, t.Any]
```

Execute a shell command on the server.

<a id="fetch_mcp_detail"></a>

### fetch\_mcp\_detail

```python
fetch_mcp_detail(
    capability: str, server_name: str
) -> dict[str, t.Any]
```

Fetch full detail for an MCP server.

<a id="fetch_rewind_candidates"></a>

### fetch\_rewind\_candidates

```python
fetch_rewind_candidates(
    session_id: str,
) -> list[dict[str, t.Any]]
```

Return user-message rewind targets for the picker.

Returns an empty list when the runtime is not platform-synced —
rewind is platform-only, so there’s nothing to surface.

<a id="fetch_runtime_info"></a>

### fetch\_runtime\_info

```python
fetch_runtime_info() -> models.RuntimeInfo
```

Fetch runtime metadata from the connected server.

<a id="fetch_session_messages"></a>

### fetch\_session\_messages

```python
fetch_session_messages(
    session_id: str,
) -> list[dict[str, t.Any]]
```

Fetch conversation messages for a session.

<a id="fetch_skill_content"></a>

### fetch\_skill\_content

```python
fetch_skill_content(name: str) -> str
```

Fetch rendered skill content by name.

<a id="fetch_skills"></a>

### fetch\_skills

```python
fetch_skills() -> list[models.SkillInfo]
```

Fetch available skills from runtime.

<a id="fetch_tools"></a>

### fetch\_tools

```python
fetch_tools() -> list[models.ToolInfo]
```

Fetch available tools from runtime.

<a id="fetch_worker_detail"></a>

### fetch\_worker\_detail

```python
fetch_worker_detail(
    capability: str, worker_name: str
) -> dict[str, t.Any]
```

Fetch full detail for a capability worker.

<a id="freeze_session"></a>

### freeze\_session

```python
freeze_session(session_id: str) -> None
```

Freeze a session on the platform — terminal, idempotent.

Frozen sessions can still be loaded for read; the platform rejects
any new turns. There is no thaw — design the call site accordingly.

<a id="get_session"></a>

### get\_session

```python
get_session(session_id: str) -> models.SessionInfo | None
```

Fetch a single session by id, hydrating from the platform if needed.

Returns `None` on 404 so callers can treat “not found” as a normal
outcome (e.g. `--resume` against an unknown id).

<a id="list_files"></a>

### list\_files

```python
list_files(
    path: str | None = None, depth: int = 10
) -> list[dict[str, t.Any]]
```

List files in a directory on the server.

<a id="list_sessions"></a>

### list\_sessions

```python
list_sessions(
    *, include_platform: bool = False
) -> list[models.SessionInfo]
```

List in-process sessions from the connected server (the boot/swap fast path).

Returns only sessions the runtime knows about in memory. `include_platform`
is preserved for callers that don’t yet differentiate the two paths — when
true, the runtime falls back to delegating to `browse_sessions(page=1, limit=100)`
and returns the flat `sessions` list. New code wanting paginated platform
history should call :meth:`browse_sessions` directly so it gets the
envelope (`total`, `page`, etc.).

<a id="notify"></a>

### notify

```python
notify(
    title: str,
    *,
    body: str | None = None,
    severity: Literal[
        "info", "warning", "error", "success"
    ] = "info",
    source: str | None = None,
    session_id: str | None = None,
) -> dict[str, t.Any]
```

Publish a user-facing notification (CAP-WCLI-014, CAP-WEVT-004).

Notifications are runtime-scope unless *session\_id* is provided.
*source* defaults to the client’s configured
`default_notify_source` — worker-hosted clients get
`capability.<name>`; standalone clients leave it empty unless
the caller supplies one.

<a id="publish"></a>

### publish

```python
publish(
    kind: str,
    payload: dict[str, Any] | None = None,
    *,
    session_id: str | None = None,
) -> dict[str, t.Any]
```

Publish an event onto the runtime event bus (CAP-WCLI-013).

When *session\_id* is provided the event is session-scoped; otherwise
it is runtime-scope. Subscribers matching the event’s `kind` receive
it regardless of scope (CAP-WEVT-002). Reserved-prefix kinds
(`turn.`, `prompt.`, `session.`, `transport.`,
`capabilities.`) are rejected at the server per CAP-WEVT-003.

<a id="query_logs"></a>

### query\_logs

```python
query_logs(
    *,
    after: int | None = None,
    instance_id: str | None = None,
    limit: int = 100,
    level: LogLevel = "debug",
    text: str = "",
) -> RuntimeLogPage
```

Read runtime-owned diagnostics, including while startup is incomplete.

<a id="read_file"></a>

### read\_file

```python
read_file(path: str) -> str
```

Read a file’s content from the server.

<a id="reauthenticate_mcp_server"></a>

### reauthenticate\_mcp\_server

```python
reauthenticate_mcp_server(
    capability: str, server_name: str
) -> dict[str, t.Any]
```

Clear stored OAuth creds for an MCP server and trigger fresh auth.

Only applies to streamable-HTTP servers with `auth: oauth` declared
(CAP-MCP-011) — the platform returns 404 for stdio or non-OAuth HTTP.

<a id="reconnect_mcp_server"></a>

### reconnect\_mcp\_server

```python
reconnect_mcp_server(
    capability: str, server_name: str
) -> dict[str, t.Any]
```

Reconnect an MCP server and return updated detail.

<a id="reload_capabilities"></a>

### reload\_capabilities

```python
reload_capabilities() -> models.RuntimeInfo
```

Tell the server to re-discover capabilities and return updated runtime info.

<a id="restart_worker"></a>

### restart\_worker

```python
restart_worker(
    capability: str, worker_name: str
) -> dict[str, t.Any]
```

Restart a capability worker and return updated detail.

<a id="rewind_session"></a>

### rewind\_session

```python
rewind_session(
    session_id: str, *, from_seq: int
) -> dict[str, t.Any]
```

Hard-truncate a session at the target user-message `seq`.

Returns `\{status, deleted_count, target_seq, restored_content\}`
on success. Caller must already have aborted any in-flight turn
— the runtime refuses with `status=skipped` while busy.

<a id="run_turn"></a>

### run\_turn

```python
run_turn(
    *,
    session_id: str,
    message: str,
    model: str | None = None,
    agent: str | None = None,
    reset: bool = False,
    generate_params_extra: dict[str, Any] | None = None,
) -> dict[str, t.Any]
```

Run a turn to completion and return the terminal `turn.completed`
payload (CAP-WEVT-007): `response_text`, `tool_calls`, `usage`,
`duration_ms`, `turn_id`.

Use this when you want the final result without iterating individual
agent events. For streaming UIs, use :meth:`stream_chat` instead.

Raises :class:`TurnFailedError` on `turn.failed` (carrying the
`error_type`, `partial_response`, and any attempted tool calls)
and :class:`TurnCancelledError` on `turn.cancelled`.

<a id="send_human_input_response"></a>

### send\_human\_input\_response

```python
send_human_input_response(
    session_id: str, response: HumanInputResponse
) -> None
```

Send a human input response back to the server via the interactive websocket.

<a id="send_permission_response"></a>

### send\_permission\_response

```python
send_permission_response(
    session_id: str, request_id: str, decision: str
) -> None
```

Send a permission decision back to the server via the interactive websocket.

<a id="session_group"></a>

### session\_group

```python
session_group(
    title: str,
    *,
    kind: Literal[
        "worker_run",
        "evaluation_item",
        "workflow",
        "workflow_run",
    ] = "workflow",
    project: str | None = None,
    capability: str | None = None,
    capability_version: str | None = None,
    worker: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> t.AsyncIterator[str | None]
```

Create a session group and attach child `create_session` calls to it.

If the local runtime is not connected to the platform, the context still
runs and yields `None` so capability logic does not fail just because
grouping is unavailable.

Note on `kind`: the default `"workflow"` is the historical value for
these ad-hoc groupings and is kept for compatibility. **Authored
workflow runs use `"workflow_run"`** — a distinct literal, so ad-hoc
groupings can never be mistaken for real runs of a compiled workflow.

<a id="set_session_policy"></a>

### set\_session\_policy

```python
set_session_policy(
    session_id: str, policy: str | dict[str, Any] | None
) -> dict[str, t.Any]
```

Swap a session’s active policy mid-run.

Returns the server response dict with `policy_name`,
`policy_is_autonomous`, and `policy_display_label`
populated from the resolved policy class.

<a id="set_session_title"></a>

### set\_session\_title

```python
set_session_title(session_id: str, title: str) -> None
```

Persist a session title on the server.

<a id="start"></a>

### start

```python
start() -> None
```

Verify the server is reachable.

Subclasses override this to add server lifecycle management
(e.g., auto-starting an in-process or subprocess server).

<a id="stream_chat"></a>

### stream\_chat

```python
stream_chat(
    *,
    session_id: str,
    message: str,
    model: str | None = None,
    agent: str | None = None,
    reset: bool = False,
    generate_params_extra: dict[str, Any] | None = None,
) -> t.AsyncIterator[dict[str, t.Any]]
```

Stream websocket chat events for one session turn.

<a id="subscribe"></a>

### subscribe

```python
subscribe(
    *kinds: str,
) -> t.AsyncIterator[RuntimeEventEnvelope]
```

Subscribe to runtime-bus events filtered by `kinds` (CAP-WCLI-018).

Returns an async iterator yielding :class:`RuntimeEventEnvelope`
values. `kinds` is variadic; passing none subscribes to every
event. Session- and runtime-scope envelopes both flow through —
consumers inspect `session_id` to distinguish (CAP-WEVT-002).

The iterator yields events until the caller closes it
(`aclose()` or breaking out of `async for`) or authentication
is rejected. History is not replayed (CAP-WCLI-020).

On transient transport loss the client reconnects with
exponential backoff, reinstates the original `kinds` filter,
and yields a synthetic `transport.reconnected` envelope before
resuming (CAP-WCLI-021). Events published while disconnected
are not replayed; subscribers that need durability own their
own resync.

Peer of :meth:`subscribe_session` (CAP-WCLI-011); independent
from the interactive transport, so standalone worker processes
can iterate the runtime bus without opening a session-control
channel.

<a id="subscribe_session"></a>

### subscribe\_session

```python
subscribe_session(session_id: str) -> None
```

Keep a session subscribed on the interactive websocket.

<a id="unsubscribe_session"></a>

### unsubscribe\_session

```python
unsubscribe_session(session_id: str) -> None
```

Drop a session subscription from the interactive websocket.

<a id="workflow"></a>

### workflow

```python
workflow(
    title: str,
    *,
    kind: Literal[
        "worker_run",
        "evaluation_item",
        "workflow",
        "workflow_run",
    ] = "workflow",
    project: str | None = None,
    capability: str | None = None,
    capability_version: str | None = None,
    worker: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> t.AsyncContextManager[str | None]
```

Deprecated alias for :meth:`session_group`.

Renamed because “workflow” now means an *authored* workflow — a compiled
graph of typed events and steps executed by a scheduler. This method only
ever created a session grouping, which is a different thing, and having
one word mean both is a permanent support and documentation hazard.

Kept working so existing capability code does not break. Prefer
:meth:`session_group`.

<a id="schedulespec"></a>

## ScheduleSpec

```python
ScheduleSpec(
    interval_seconds: float | None = None,
    cron_expr: str | None = None,
)
```

Parsed schedule for an `@worker.every(...)` handler.

<a id="turncancellederror"></a>

## TurnCancelledError

```python
TurnCancelledError(
    reason: str,
    *,
    partial_response: str | None = None,
    turn_id: str | None = None,
)
```

Raised by :meth:`RuntimeClient.run_turn` on a `turn.cancelled` terminal.

Carries the synthesized turn trajectory (CAP-WEVT-009) so callers can
recover any `partial_response` the agent produced before cancellation.

<a id="turnfailederror"></a>

## TurnFailedError

```python
TurnFailedError(
    error_type: str,
    message: str,
    *,
    partial_response: str | None = None,
    tool_calls_attempted: list[dict[str, Any]]
    | None = None,
    turn_id: str | None = None,
)
```

Raised by :meth:`RuntimeClient.run_turn` on a `turn.failed` terminal.

Carries the synthesized turn trajectory (CAP-WEVT-008) so callers can
inspect `error_type`, `partial_response`, and any tool calls the
model attempted before the failure.

<a id="worker-1"></a>

## Worker

```python
Worker(name: str | None = None)
```

Capability worker — long-running background component.

Constructed at module level in a capability’s `workers/` directory.
Handler decorators register callables that the runtime dispatches during
the worker’s lifetime. Workers interact with the runtime exclusively
through a :class:`RuntimeClient` instance passed to each handler.

Construct a Worker (CAP-WAPI-001).

When loaded via a capability manifest, the manifest key is
authoritative. If *name* is omitted, the loader assigns the key;
if provided, it must match the key (mismatch is a validation
error). Standalone workers (CAP-WTOP-002) must provide *name*.

<a id="arun-1"></a>

### arun

```python
arun() -> None
```

Async peer of :meth:`run`: install signal handlers, then drive the worker.

Factored from :meth:`_run_until` so tests can drive the lifecycle
without touching process-wide signal state.

<a id="every-1"></a>

### every

```python
every(
    *,
    seconds: float | None = None,
    minutes: float | None = None,
    cron: str | None = None,
) -> t.Callable[[ClientHandler], ClientHandler]
```

Register a recurring schedule handler (CAP-WAPI-006).

Exactly one of *seconds*, *minutes*, or *cron* must be provided.
Handler signature: `async def handler(client) -> None`.

<a id="on_event-1"></a>

### on\_event

```python
on_event(
    kind: str,
) -> t.Callable[[EventHandler], EventHandler]
```

Register an event handler (CAP-WAPI-005).

Returns a decorator. The decorated function is invoked for each
broker event whose `kind` field matches *kind* exactly.
Handler signature: `async def handler(event, client) -> None`.

<a id="on_shutdown-1"></a>

### on\_shutdown

```python
on_shutdown(fn: ClientHandler) -> ClientHandler
```

Register a shutdown handler (CAP-WAPI-004).

Called once during worker stop, before the client is closed.
Receives the runtime client as its first argument.

<a id="on_startup-1"></a>

### on\_startup

```python
on_startup(fn: ClientHandler) -> ClientHandler
```

Register a startup handler (CAP-WAPI-003).

Called once when the worker starts, before any other handlers
are active. Receives the runtime client as its first argument.

<a id="run-1"></a>

### run

```python
run() -> None
```

Launch this worker as a standalone process (CAP-WTOP-002).

Reads `DREADNODE_RUNTIME_*` env vars (CAP-WENV-001..003) via
:class:`RuntimeClient`, runs the worker until SIGTERM/SIGINT.
Intended use::

```python
if __name__ == "__main__":
    worker.run()
```

Use :meth:`arun` if you already have a running event loop.

<a id="task-1"></a>

### task

```python
task(fn: ClientHandler) -> ClientHandler
```

Register a supervised long-running task (CAP-WAPI-007).

The decorated function runs for the worker’s lifetime. If it
returns or raises (except `CancelledError`), it is restarted
with exponential backoff.
Handler signature: `async def handler(client) -> None`.
