<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/cli/overview.mdx -->
<!-- public: https://docs.dreadnode.io/cli/overview/ -->
<!-- bundle: dreadnode-cli.json (regenerate via `just docs sync` or pre-commit) -->

# CLI

> The dreadnode CLI — shared flags, environment variables, and conventions that apply across every subcommand.

The `dreadnode` CLI (aliased as `dn`) does two different jobs:

* bare `dn` launches the app, resumes a session, or runs a one-shot `--print` prompt
* `dn <subcommand>` talks to the platform control plane and registry

The rest of the reference lists every subcommand group in the sidebar. This page covers the conventions every subcommand inherits.

## Shared platform flags

Every subcommand that hits the Dreadnode platform accepts the same identity and scope flags:

| Flag                    | Purpose                                 |
| ----------------------- | --------------------------------------- |
| `--profile <name>`      | use a saved profile from `~/.dreadnode` |
| `--server <url>`        | platform API URL                        |
| `--api-key <key>`       | raw API key (requires `--server`)       |
| `--organization <slug>` | organization scope                      |
| `--workspace <slug>`    | workspace scope                         |
| `--project <slug>`      | project scope                           |

[Connect clients](https://docs.dreadnode.io/self-hosting/connect-clients/) owns the precedence rules, mutual-exclusion errors, and platform environment variables; [Authentication](../getting-started/authentication.md) covers the profile model and machine keys.

## Environment variables

The `DREADNODE_*` vars split into two families. The **platform** family (`DREADNODE_SERVER`, `DREADNODE_API_KEY`, `DREADNODE_ORGANIZATION`, `DREADNODE_WORKSPACE`, `DREADNODE_PROJECT`) is read by platform subcommands and SDK scripts—not by `dn login`. See [Connect clients](https://docs.dreadnode.io/self-hosting/connect-clients/#environment-variables).

**Local runtime** — read when launching or connecting to the agent runtime started by [`dn serve`](./main.md#serve):

| Variable                                            | Meaning                         |
| --------------------------------------------------- | ------------------------------- |
| `DREADNODE_RUNTIME_URL`                             | client URL to connect to        |
| `DREADNODE_RUNTIME_HOST` / `DREADNODE_RUNTIME_PORT` | server bind address             |
| `DREADNODE_RUNTIME_TOKEN`                           | optional bearer for the runtime |
| `DREADNODE_RUNTIME_ID`                              | sandbox detection               |

`DREADNODE_SERVER_HOST`, `DREADNODE_SERVER_PORT`, and `SANDBOX_AUTH_TOKEN` stay accepted for one release with a deprecation warning — prefer the `DREADNODE_RUNTIME_*` names.

## Registry references

The [`capability`](./capability.md), [`dataset`](./dataset.md), and [`model`](./model.md) groups accept any of these reference forms:

* `name`
* `name@version`
* `org/name`
* `org/name@version`

[`task`](./task.md) resolves the latest visible version; scripts and automation use `name@latest`.

## Registry verbs at a glance

The four registry groups share a verb vocabulary:

| Verb                    | What it does                                               |
| ----------------------- | ---------------------------------------------------------- |
| `init`                  | scaffold a new local artifact directory                    |
| `inspect` / `validate`  | check a local artifact before publishing                   |
| `push`                  | publish one new artifact version                           |
| `sync`                  | bulk-publish a directory of artifacts                      |
| `info`                  | show a published artifact’s metadata and versions          |
| `pull` / `download`     | fetch a published artifact locally without activating it   |
| `install`               | download **and** activate a capability (capabilities only) |
| `publish` / `unpublish` | change cross-organization visibility                       |

`--publish` on `push` or `sync` is the shortcut for uploading and making the artifact public in one step.

## Common confusion points

* `--server` is the **platform API URL**. The runtime host uses `--runtime-server`.
* `dn serve` starts a local runtime server. [`dn runtime list`](./runtime.md) inspects hosted runtime records.
* [`dn sandbox`](./sandbox.md) expects a provider sandbox ID, not an internal database UUID.
* `dn capability install ./path` activates a local capability; `dn capability pull org/name@ver` only downloads it.
* `dn airt run` and `dn airt run-suite` launch attacks. Review results from the CLI ([`dn airt analytics|traces|trials|findings`](./airt.md)) or in the web app’s [AI Red Teaming module](https://docs.dreadnode.io/ai-red-teaming/platform/overview-dashboard/) — overview dashboard, per-assessment view, trace view, and a [custom report builder](https://docs.dreadnode.io/ai-red-teaming/platform/reports/).
