# Tasks

Source: [https://docs.dreadnode.io/cli/task/](https://docs.dreadnode.io/cli/task/)

<a id="_top"></a>

> Define, publish, and validate security tasks for agents.

```bash
$ dn task <command>
```

Environments with success conditions that agents operate in — for evaluations, training, and optimization.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="init"></a>

## init

*Aliases: `new`*

```bash
$ dn task init <name>
```

Scaffold a new task directory ready for development.

The scaffolded `task.yaml` doubles as an entrypoint to the task contract:
every spec feature appears as a commented opt-in block with a one-line
hint. Pass `--with-verify` / `--with-solution` to scaffold the matching
script stub *and* uncomment the matching block. Pass any catalog metadata
flag (`--description`, `--difficulty`, `--tag`, etc.) to pre-fill
that field.

The result passes structural validation immediately. `dn task validate`
may still emit best-practice warnings until you fill in catalog metadata
and add a reference solution.

**Options**

- `<name>`, `--name` *(**Required**)*

**Catalog metadata**

- `--initial-version` *(default `0.1.0`)* — Initial semver version for the task.
- `--description` — One-line catalog summary.
- `--difficulty` — Difficulty level (easy, medium, or hard). *[choices: easy, medium, hard]*
- `--tag` — Discovery tag (repeatable).
- `--source` — Suite or group the task belongs to (e.g. apex, portswigger).
- `--author` — Task author (free-form string).
- `--license` — SPDX license identifier (e.g. MIT, Apache-2.0).
- `--repository` — Source repository URL.
- `--max-agent-timeout-sec` — Evaluation timeout hint in seconds (advisory).

**Optional supplemental scripts**

- `--with-verify` *(default `False`)* — Drop a verify.sh stub and switch verification.method to script.
- `--with-solution` *(default `False`)* — Drop a solution.sh stub and uncomment the solution: block.

**Shape**

- `--remote` *(default `False`)* — Scaffold a remote/external task — no docker-compose, no Dockerfile.
- `--force` *(default `False`)* — Overwrite an existing directory at the target path.
- `--path` *(default `.`)* — Parent directory to create the task folder in.

**Verification**

- `--with-verify` *(default `False`)* — Drop a verify.sh stub and switch verification.method to script.
- `--flag-value` — Plaintext value for verification.value (default flag method only).
- `--flag-path` — Path the agent writes for the flag (default /tmp/result.txt).

<a id="push"></a>

## push

*Aliases: `upload`*

```bash
$ dn task push <path>
```

Publish a task to your organization’s registry.

Builds an OCI image from the task directory and pushes it.
Skips the upload if the remote content already matches (idempotent).
Pass —publish to make the task discoverable by other organizations.

**Options**

- `<path>`, `--path` *(**Required**)* — Task directory containing task.yaml and docker-compose.yaml.
- `--name` — Override the registry name.
- `--skip-upload` *(default `False`)* — Build and validate locally without publishing.
- `--force` *(default `False`)* — Push even if the remote content already matches.
- `--publish` *(default `False`)* — Ensure the task is publicly discoverable after publishing.
- `--skip-validate` *(default `False`)* — Skip local validation (push even if the platform would reject it at ingest). Not recommended.

<a id="publish"></a>

## publish

```bash
$ dn task publish <refs>
```

Make one or more task families visible to other organizations.

**Options**

- `<refs>`, `--refs` *(**Required**)*

<a id="unpublish"></a>

## unpublish

```bash
$ dn task unpublish <refs>
```

Make one or more task families private.

**Options**

- `<refs>`, `--refs` *(**Required**)*

<a id="list"></a>

## list

*Aliases: `ls`*

```bash
$ dn task list
```

Show tasks in your organization.

**Options**

- `--search`, `--query` — Search by name or description.
- `--limit` *(default `50`)* — Maximum results to show.
- `--include-public` *(default `False`)* — Include public tasks from other organizations.
- `--json` *(default `False`)* — Output raw JSON instead of a summary.

<a id="info"></a>

## info

```bash
$ dn task info <ref>
```

Show details and instructions for a task.

Displays metadata, visibility, difficulty, tags, and the full
task instruction. Version is optional — defaults to the latest.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Task to inspect (e.g. my-task, [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)).
- `--json` *(default `False`)* — Output raw JSON instead of formatted summary.
- `--readme`, `-R` *(default `False`)* — Render the bundled README (markdown) instead of the summary metadata.

<a id="pull"></a>

## pull

*Aliases: `download`*

```bash
$ dn task pull <ref>
```

Download a task for local development or inspection.

Pulls the task from the registry into the local package cache. Use
this to inspect how a task is built, fork it, or test it locally
with docker compose. Pass `--output` to also materialize it to a
directory you choose — useful for carrying an environment onto an
air-gapped instance and pushing it there.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Task to pull (e.g. my-task or acme/my-task).
- `--output`, `-o` — Also copy the task to this directory. Defaults to the package cache only. Implies —upgrade, so the copy you carry out is always a complete fresh extraction rather than whatever the cache happens to hold.
- `--force` *(default `False`)* — Overwrite the output directory if it already exists.
- `--upgrade` *(default `False`)* — Re-download even if already cached locally.

<a id="delete"></a>

## delete

*Aliases: `rm`*

```bash
$ dn task delete <ref>
```

Remove a published task version from the registry.

**Options**

- `<ref>`, `--ref` *(**Required**)* — Task to delete (e.g. [[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Version is required.
- `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.

<a id="sync"></a>

## sync

```bash
$ dn task sync <src>
```

Bulk-copy task environments between a local directory and a platform.

One operand is a platform URL, the other a local directory; the direction
follows from which is which:

- `sync <dir> <url>` — publish every task under the directory, pushing
  only those whose content changed (ideal for CI). `sync <dir>` alone
  pushes to the platform your connection flags point at.
- `sync <url> <dir>` — pull every task in your organization down into the
  directory (one subfolder per task), for carrying onto an air-gapped
  instance.

The platform URL resolves to a profile you have logged in to; if none
matches, the command tells you to `dn login --server <url>` first.

**Options**

- `<src>`, `--src` *(**Required**)* — A platform URL to pull from, or a directory to push from.
- `<dst>`, `--dst` — A directory to pull into, or a platform URL to push to. Omit to push `src` to the connection-flag platform (back-compat form).
- `--force` *(default `False`)* — Copy every task even if unchanged / already present.
- `--publish` *(default `False`)* — Ensure published tasks are publicly discoverable (push only).
- `--workers` *(default `8`)* — Number of parallel upload workers (push only).
- `--skip-validate` *(default `False`)* — Skip local validation on push (upload even tasks the platform would reject at ingest). Not recommended.

<a id="validate"></a>

## validate

*Aliases: `check`*

```bash
$ dn task validate <path>
```

Check that task definitions are well-formed before publishing.

Validates task.yaml, docker-compose.yaml, port mappings, and
script references. Discovers and validates all tasks when given a
parent directory. When a path does not exist locally but resolves to
a published task, validation can pull the remote task into a temporary
local directory and run the same validation flow.

**Options**

- `<path>`, `--path` *(**Required**)* — Task directory, parent directory containing multiple tasks, or published task ref when using remote validation.
- `--strict` *(default `False`)* — Treat warnings as failures (exit code 1).
- `--build` *(default `False`)* — Also run docker compose build for each task.
- `--smoke` *(default `False`)* — Full lifecycle test — boot containers, verify that verify.sh rejects unsolved state, and (if solution.sh exists) verify it accepts the reference solution. Implies —build. Judge-backed methods (`script_and_judge`, `flag_and_judge`) run their mechanical half here; the judge is not invoked offline. `outcome_judge` has no mechanical half and is skipped.
- `--pull` *(default `False`)* — Treat path as a published task ref and pull it for local validation.
- `--yes`, `-y` *(default `False`)* — Accept remote validation without prompting when path is not local.
- `--env`, `-e` — Inject env into the challenge service at smoke time only (KEY=VALUE for a literal, or bare KEY to forward the value from your shell so secrets stay out of argv; repeatable). Scoped to the challenge/task service — does not reach solution.sh or verify.
- `--timeout` — Per-task wall-clock budget in seconds for smoke testing. When unset, falls back to the task’s `max_agent_timeout_sec` or 120 seconds if neither is declared.
