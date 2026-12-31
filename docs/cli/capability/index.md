# Capabilities

Source: [https://docs.dreadnode.io/cli/capability/](https://docs.dreadnode.io/cli/capability/)

<a id="_top"></a>

> Build, package, and share composable agent capabilities.

```bash
$ dn capability <command>
```

Composable packages of agents, tools, and skills — capture domain expertise, share it, and refine it over time.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="init"></a>

## init

*Aliases: `new`*

```bash
$ dn capability init <name>
```

Scaffold a new capability directory ready for development.

Creates a capability.yaml manifest and a starter agent definition.
The result passes `capability validate` immediately. Use
`capability install` to make it available to local agents.

**Options**

- `<name>`, `--name` *(**Required**)* — Capability name (e.g. my-recon-cap). Lowercase letters, digits, and hyphens only.
- `--description` *(default `A new capability`)* — One-line description of what this capability does.
- `--initial-version` *(default `0.1.0`)* — Initial semver version.
- `--author` — Author name to include in the manifest.
- `--with-skills` *(default `False`)* — Also create a starter skill directory.
- `--with-mcp` *(default `False`)* — Also create a starter .mcp.json file.
- `--path` *(default `.`)* — Parent directory to create the capability folder in.

<a id="install"></a>

## install

```bash
$ dn capability install <ref>
```

Install a capability so agents can use it.

If the argument is a path to a directory on disk, the capability
is validated and symlinked into ~/.dreadnode/capabilities/ so edits
are live. Use —copy to create a frozen snapshot instead.

Otherwise the argument is treated as a registry reference and the
capability is downloaded from the platform. Capabilities from another
organization whose publisher is not verified show a third-party code
warning and ask for confirmation first.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Capability reference or local path. Registry: my-cap, [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection), acme/my-cap. Local: ./my-cap, /abs/path/to/cap.
- `--force` *(default `False`)* — Overwrite if already installed.
- `--copy` *(default `False`)* — Copy files instead of symlinking (local installs only).
- `--yes`, `-y` *(default `False`)* — Skip the third-party code confirmation prompt.

<a id="uninstall"></a>

## uninstall

```bash
$ dn capability uninstall <name>
```

Uninstall a locally-installed capability.

Removes the entry from the local user store (symlink or directory) and
its state record. Idempotent: succeeds even if the capability was already
partially removed.

To delete a published capability version from the platform registry,
use `rm` instead.

**Options**

- `<name>`, `--name` *(**Required**)* — Bare or org-qualified capability name (e.g. `my-cap` or `acme/my-cap`).

<a id="push"></a>

## push

*Aliases: `upload`*

```bash
$ dn capability push <path>
```

Publish a capability to your organization’s registry.

**Options**

- `<path>`, `--path` *(**Required**)* — Capability directory containing capability.yaml.
- `--name` — Override the registry name. Bare names are auto-prefixed with the active organization.
- `--skip-upload` *(default `False`)* — Build and validate locally without publishing.
- `--force` *(default `False`)* — Overwrite even if this version already exists with different content.
- `--publish` *(default `False`)* — Ensure the capability is publicly discoverable after publishing.

<a id="publish"></a>

## publish

```bash
$ dn capability publish <refs>
```

Make one or more capability families visible to other organizations.

**Options**

- `<refs>`, `--refs` *(**Required**)*

<a id="unpublish"></a>

## unpublish

```bash
$ dn capability unpublish <refs>
```

Make one or more capability families private.

**Options**

- `<refs>`, `--refs` *(**Required**)*

<a id="list"></a>

## list

*Aliases: `ls`*

```bash
$ dn capability list
```

Show capabilities in your organization.

**Options**

- `--search`, `--query` — Search by name or description.
- `--limit` *(default `50`)* — Maximum results to show.
- `--include-public` *(default `False`)* — Include public capabilities from other organizations.
- `--json` *(default `False`)* — Output raw JSON instead of a summary.

<a id="status"></a>

## status

```bash
$ dn capability status
```

Show capabilities installed locally and whether they’re enabled.

Reads the local install state (`~/.dreadnode/capabilities/` plus the
state file) so agents and humans can see at a glance what the running
runtime will pick up on the next reload.

**Options**

- `--json` *(default `False`)* — Output raw JSON instead of a summary.

<a id="info"></a>

## info

```bash
$ dn capability info <ref>
```

Show details and available versions for a capability.

Version is optional — defaults to the latest. Use org/name to
inspect public capabilities from other organizations.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Capability to inspect (e.g. my-cap, [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection), or acme/my-cap).
- `--json` *(default `False`)* — Output raw JSON instead of a summary.
- `--readme`, `-R` *(default `False`)* — Render the bundled README (markdown) instead of the summary metadata.

<a id="pull"></a>

## pull

*Aliases: `download`*

```bash
$ dn capability pull <ref>
```

Download a capability to a local directory.

Fetches the capability from the registry and writes it to disk.
Defaults to a folder named after the capability in the current
directory. Use `--output` to choose a different destination.

This does **not** install or activate the capability — use
`install` for that.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Capability to pull (e.g. my-cap, [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection), or acme/my-cap).
- `--output`, `-o` — Destination directory. Defaults to ./\<capability-name\>.
- `--force` *(default `False`)* — Overwrite the destination if it already exists.

<a id="delete"></a>

## delete

*Aliases: `rm`*

```bash
$ dn capability delete <ref>
```

Remove a published capability version from the registry.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Capability to delete (e.g. [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Version is required.
- `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.

<a id="sync"></a>

## sync

```bash
$ dn capability sync <src>
```

Bulk-copy capabilities between a local directory and a platform.

One operand is a platform URL, the other a local directory; the direction
follows from which is which:

- `sync <dir> <url>` — publish every capability under the directory,
  pushing only those whose content changed (ideal for CI). `sync <dir>`
  alone pushes to the platform your connection flags point at.
- `sync <url> <dir>` — pull every capability in your organization down into
  the directory (one subfolder per capability), for carrying onto an
  air-gapped instance.

The platform URL resolves to a profile you have logged in to; if none
matches, the command tells you to `dn login --server <url>` first.

**Options**

- `<src>`, `--src` *(**Required**)* — A platform URL to pull from, or a directory to push from.
- `<dst>`, `--dst` — A directory to pull into, or a platform URL to push to. Omit to push `src` to the connection-flag platform (back-compat form).
- `--force` *(default `False`)* — Copy every capability even if unchanged / already present.
- `--publish` *(default `False`)* — Ensure published capabilities are publicly discoverable (push only).

<a id="improve"></a>

## improve

```bash
$ dn capability improve --dataset <path> --scorer <list[str]> <path>
```

Improve a local capability against a local dataset with stack-aware optimization.

**Options**

- `<path>`, `--path` *(**Required**)*
- `--dataset` *(**Required**)* — Local dataset file or dataset directory used for optimization
- `--scorer` *(**Required**)* — Repeatable scorer identifier (path.py:name or package.module.name)
- `--agent` — Optional agent name when the capability exports multiple agents
- `--model` — Execution model override; required for inheriting agents
- `--reflection-model` — Reflection model override; defaults to the execution model
- `--proposer-capability` — Optional capability path or ref used to propose candidate text updates. Defaults to dreadnode/capability-improver when available from local capability roots.
- `--proposer-agent` — Optional agent name inside the proposer capability
- `--proposer-model` — Model override for the proposer capability agent
- `--holdout-dataset` — Optional held-out local dataset used for keep/discard gating
- `--surface` — Mutable capability-owned surfaces to optimize (repeatable)
- `--score-name` — Metric name to optimize when scorers emit multiple metrics
- `--goal-field` *(default `goal`)* — Dataset field to map to the agent goal when no explicit mapping is provided
- `--dataset-input` — Repeatable dataset input mapping as DATASET\_KEY=TASK\_PARAM
- `--objective` — Optional natural-language optimization objective
- `--max-metric-calls` *(default `40`)* — Metric-call budget for the local search
- `--max-trials` *(default `8`)* — Maximum number of local search trials
- `--max-trials-without-improvement` *(default `3`)* — Stop after this many finished trials without a better score
- `--seed` *(default `0`)* — Deterministic seed for the local optimization run
- `--output-dir` — Directory for the optimization ledger and candidate artifacts
- `--json` *(default `False`)*

<a id="validate"></a>

## validate

*Aliases: `check`*

```bash
$ dn capability validate <path>
```

Check that a capability is well-formed before publishing.

Loads and validates agents, tools, skills, MCP server, and worker
definitions. Validates a single capability if the path contains
capability.yaml, otherwise discovers and validates all capability
subdirectories.

**Options**

- `<path>`, `--path` *(**Required**)* — Capability directory or parent directory containing multiple capabilities.
- `--strict` *(default `False`)* — Treat warnings as failures (exit code 1).
