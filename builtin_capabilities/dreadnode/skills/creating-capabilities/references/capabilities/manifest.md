<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/capabilities/manifest.mdx -->
<!-- public: https://docs.dreadnode.io/capabilities/manifest/ -->
<!-- bundle: capability-authoring.json (regenerate via `just docs sync` or pre-commit) -->

# Manifest

> capability.yaml structure, every field, validation rules, and auto-discovery behavior.

A capability is a directory with a `capability.yaml` at the root. The manifest declares the capability’s identity and points at its components; everything else is convention-driven.

```
schema: 1
name: threat-hunting
version: 0.1.0
description: Triage and report on threat indicators.

agents:
  - agents/triage.md
tools:
  - tools/intel.py
commands:
  - name: nmap_scan
    description: Scan one target with nmap
    input_schema:
      type: object
      properties:
        target: { type: string }
      required: [target]
      additionalProperties: false
    executable: nmap
    version_probe: [--version]
    expected_version: 'Nmap version 7.95'
    argv: [-sV, '{target}']
    timeout_seconds: 120
    working_directory: workspace
    adapter_version: 1.0.0
skills:
  - skills/report/
hooks:
  - hooks/observer.py
mcp:
  servers:
    intel-server:
      command: node
      args: [mcp/intel.js]
flags:
  verbose:
    description: Emit extra diagnostic output
    default: false
workers:
  bridge:
    path: workers/bridge.py
dependencies:
  python: [requests]
  scripts: [scripts/setup.sh]
checks:
  - name: python-available
    command: python --version
secrets:
  - name: LINEAR_API_KEY
  - name: LINEAR_TEAM_ID
    required: false
```

Unknown top-level keys are ignored silently — useful for future-proofing, but a typo in an optional key won’t error.

## Required fields

| Field         | Type    | Rule                                                                    |
| ------------- | ------- | ----------------------------------------------------------------------- |
| `schema`      | integer | Must equal `1`. Any other value is a validation error.                  |
| `name`        | string  | Matches `^[a-z0-9][a-z0-9-]*$`. Becomes the capability’s registry name. |
| `version`     | string  | Semver `X.Y.Z`. Prereleases not accepted at publish time.               |
| `description` | string  | Non-empty. Shown in the catalog and TUI.                                |

## Directory layout

The conventional layout mirrors the manifest sections:

```
threat-hunting/
  capability.yaml
  agents/         # *.md files with frontmatter
  tools/          # *.py files exporting @tool functions
  skills/         # subdirectories with SKILL.md
  hooks/          # *.py files exporting @hook-decorated handlers
  workers/        # *.py files defining Worker instances
  mcp/            # scripts or configs for inline MCP servers
  scripts/        # setup scripts referenced by dependencies.scripts
  .mcp.json       # optional file-based MCP server config
```

None of these directories is required. The loader only cares about what the manifest references or auto-discovers.

## Auto-discovery

Component fields follow three states:

| Value             | Behavior                                         |
| ----------------- | ------------------------------------------------ |
| **Omitted**       | Auto-discover from the conventional directory.   |
| **Explicit list** | Load exactly what’s listed; skip auto-discovery. |
| **Empty `[]`**    | Disable the component type entirely.             |

```
# Auto-discover agents/, tools/, skills/
agents: # (omit entirely)
tools: # (omit entirely)

# Load only these files
agents:
  - agents/triage.md
  - agents/responder.md

# Disable tools even if tools/ exists
tools: []
```

| Field       | Auto-discovery source     | Entry type                            |
| ----------- | ------------------------- | ------------------------------------- |
| `agents`    | `agents/*.md`             | Path to markdown file                 |
| `tools`     | `tools/*.py`              | Path to Python file                   |
| `commands`  | **no auto-discovery**     | Explicit command wrapper object       |
| `skills`    | `skills/*/SKILL.md`       | Path to skill directory               |
| `hooks`     | `hooks/*.py`              | Path to Python file                   |
| `policies`  | `policies/*.py`           | Path to Python file                   |
| `mcp`       | `.mcp.json` or `mcp.json` | See [`mcp`](#mcp) below               |
| `workers`   | **no auto-discovery**     | Named map — see [`workers`](#workers) |
| `workflows` | **no auto-discovery**     | List of paths to Python modules       |

## Component sections

Each component has its own page covering behavior and authoring. The schema fields below define what you put under that key in `capability.yaml`.

| Section                  | Companion page                                                  |
| ------------------------ | --------------------------------------------------------------- |
| `agents`                 | [Agents](./agents.md)                                 |
| `tools`                  | [Tools](./tools.md)                                   |
| `commands`               | [Tools](./tools.md#dedicated-command-wrappers)        |
| `skills`                 | [Skills](./skills.md)                                 |
| `hooks`                  | [Hooks](./hooks.md)                                   |
| `policies`               | [Policies](./policies.md)                             |
| `mcp`                    | [MCP servers](./mcp-servers.md)                       |
| `flags`                  | [Flags](./flags.md)                                   |
| `workers`                | [Workers](./workers.md)                               |
| `workflows`              | [Workflows](./workflows.md)                           |
| `outputs`                | [Agent Output](./agent-output.md)                     |
| `dependencies`, `checks` | [Dependencies & checks](./dependencies-and-checks.md) |

`produces` and `items` are deprecated aliases for `outputs`. The loader warns when either alias appears. If `outputs` appears with an alias, `outputs` takes precedence and the declarations do not merge.

### `commands`

```
commands:
  - name: nmap_scan
    description: Scan one target with nmap
    input_schema:
      type: object
      properties:
        target: { type: string }
      required: [target]
      additionalProperties: false
    executable: nmap
    version_probe: [--version]
    expected_version: 'Nmap version 7.95'
    argv: [-sV, '{target}']
    timeout_seconds: 120
    working_directory: workspace
    adapter_version: 1.0.0
```

Rules:

* Command wrappers are explicit. Dreadnode never scans `$PATH` or parses commands passed to a broad execution tool.
* `name` uses lowercase snake case and must be unique within the capability.
* `input_schema` must be valid JSON Schema with an object root.
* `executable` is one executable path or name. Shell strings and shell executables are rejected.
* `version_probe` and `argv` are non-empty argument arrays. They are not shell command strings.
* `expected_version` is the exact trimmed stdout required from the version probe.
* `timeout_seconds` is greater than 0 and no more than 3600 seconds. `working_directory` is `workspace` or `capability`.
* `adapter_version` is fixed semver, such as `1.0.0`.
* Validation and OCI packaging do not execute the command or version probe.
* The native runtime re-runs the version probe before exposing the tool and before every call. Missing or changed executables remain unavailable.
* Changing a wrapper requires a new capability version. Republishing changed content under the same version fails.

### `outputs`

```
outputs: [finding, asset, attack_surface]
```

`outputs` selects platform contracts by identifier. A specialized identifier must already be active in the platform-managed registry; publishing the capability pins the approved immutable version and never creates a type. New registry versions do not move that pin. See [Agent Output](./agent-output.md) for the complete grammar, lifecycle, and discovery flow.

### `mcp`

```
mcp:
  files: # list of .mcp.json / mcp.json files
    - .mcp.json
  servers: # inline server definitions
    <name>:
      command: string # stdio transport
      args: [string]
      env: { <key>: string }
      cwd: string
      url: string # streamable-http transport
      headers: { <key>: string }
      timeout: number # seconds
      init_timeout: number # seconds
      when: [string] # flag names
```

Rules:

* Exactly one of `command` or `url` per server. Both is an error, neither is an error.
* `when:` is valid on inline servers only. File-loaded servers cannot use `when:`.
* `${CAPABILITY_ROOT}` resolves at parse time. `${VAR}` and `${VAR:-default}` resolve at connect time.
* On name conflicts between file and inline, inline wins.

### `flags`

```
flags:
  <name>:
    description: string # required, non-empty
    default: bool # optional, defaults to false
```

Rules:

* Flag names match `^[a-z0-9]([a-z0-9-]*[a-z0-9])?$`.
* Max 16 flags per capability.
* Unknown fields on a flag entry are a validation error.

### `workers`

```
workers:
  <name>:
    # in-process
    path: string # path to .py file relative to capability root
    # subprocess
    command: string
    args: [string]
    env: { <key>: string }
    # gating
    when: [string] # flag names
```

Rules:

* Exactly one of `path:` or `command:`. Both is a validation error.
* `<name>` matches `^[a-z0-9][a-z0-9-]*$`.
* In-process: `path` must point to a file exporting a module-level `Worker` instance.
* Subprocess: `command` is the executable; `args` and `env` are optional.

### `workflows`

A list of paths to Python modules, each declaring exactly one `Workflow` object.

```
workflows:
  - workflows/analysis.py
```

No auto-discovery: a module under `workflows/` is only compiled if it is listed here, so a work-in-progress file cannot break a push.

Each module is imported and compiled **locally, at push time**, and the resulting graph travels in the capability image. A compile failure fails the push with every problem listed at once. See [Workflows](./workflows.md).

### `dependencies`

```
dependencies:
  python: [string] # pip requirement strings
  packages: [string] # apt package names
  scripts: [string] # shell scripts, paths relative to capability root
```

Sandbox-only. Local installs ignore this section.

### `checks`

```
checks:
  - name: string
    command: string
```

Rules:

* Runs at capability load time.
* 5-second timeout per check.
* Exit 0 = pass, non-zero = fail.
* Failed checks surface in the TUI capability manager but do not block load.

### `secrets`

```
secrets:
  - name: LINEAR_API_KEY
  - name: LINEAR_TEAM_ID
    required: false
```

Declare the environment-variable names a capability expects. The catalog detail page, chat capability picker, and `dn capability` output show declared credentials before installation. `required` defaults to `true`; set it to `false` for an optional credential.

Names must match `^[A-Za-z_][A-Za-z0-9_]*$` and must be unique within the capability. The manifest never contains secret values. A declaration warns but does not block installation, and an omitted `secrets` field makes no claim about whether the capability needs credentials.

## Catalog metadata

Optional fields that affect the registry listing but nothing at runtime:

```
author: Security Team
license: MIT
repository: https://github.com/acme/threat-hunting
keywords: [dfir, triage, indicators]
```

| Field        | Type      | Notes                         |
| ------------ | --------- | ----------------------------- |
| `author`     | string    | Free-form attribution.        |
| `license`    | string    | SPDX identifier or free-form. |
| `repository` | string    | URL.                          |
| `keywords`   | \[string] | Searchable tags.              |

## Validation

Note

`dn capability validate ./path` runs the same schema checks the runtime uses at load time. Run it before pushing to catch manifest errors without a full install.

Common errors:

* `name` contains invalid characters — must match `^[a-z0-9][a-z0-9-]*$`
* Referenced path doesn’t exist (`agents/triage.md` missing)
* Flag name referenced in `when:` not declared in `flags:`
* Worker has both `path:` and `command:` set (mutually exclusive)
* File-loaded MCP server uses `when:` (not allowed — inline only)
* Command wrapper uses a shell string or omits required adapter metadata

Validation errors name the offending field and the rule it broke.
