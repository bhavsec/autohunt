<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/cli/overview.mdx -->
<!-- public: https://docs.dreadnode.io/cli/overview/ -->
<!-- bundle: autohunt-cli.json (regenerate via `just docs sync` or pre-commit) -->

# CLI

> The autohunt CLI — shared flags, environment variables, and conventions that apply across every subcommand.

The `autohunt` CLI (aliased as `ah`) does two different jobs:

* bare `ah` launches the app, resumes a session, or runs a one-shot `--print` prompt
* `dn <subcommand>` talks to the platform control plane and registry

The rest of the reference lists every subcommand group in the sidebar. This page covers the conventions every subcommand inherits.

## Shared platform flags

Every subcommand that hits the AutoHunt platform accepts the same identity and scope flags:

| Flag                    | Purpose                                 |
| ----------------------- | --------------------------------------- |
| `--profile <name>`      | use a saved profile from `~/.autohunt` |
| `--server <url>`        | platform API URL                        |
| `--api-key <key>`       | raw API key (requires `--server`)       |
| `--organization <slug>` | organization scope                      |
| `--workspace <slug>`    | workspace scope                         |
| `--project <slug>`      | project scope                           |

[Connect clients](https://docs.dreadnode.io/self-hosting/connect-clients/) owns the precedence rules, mutual-exclusion errors, and platform environment variables; [Authentication](../getting-started/authentication.md) covers the profile model and machine keys.

## Environment variables

The `AUTOHUNT_*` vars split into two families. The **platform** family (`AUTOHUNT_SERVER`, `AUTOHUNT_API_KEY`, `AUTOHUNT_ORGANIZATION`, `AUTOHUNT_WORKSPACE`, `AUTOHUNT_PROJECT`) is read by platform subcommands and SDK scripts—not by `ah login`. See [Connect clients](https://docs.dreadnode.io/self-hosting/connect-clients/#environment-variables).

**Local runtime** — read when launching or connecting to the agent runtime started by [`ah serve`](./main.md#serve):

| Variable                                            | Meaning                         |
| --------------------------------------------------- | ------------------------------- |
| `AUTOHUNT_RUNTIME_URL`                             | client URL to connect to        |
| `AUTOHUNT_RUNTIME_HOST` / `AUTOHUNT_RUNTIME_PORT` | server bind address             |
| `AUTOHUNT_RUNTIME_TOKEN`                           | optional bearer for the runtime |
| `AUTOHUNT_RUNTIME_ID`                              | sandbox detection               |

`AUTOHUNT_SERVER_HOST`, `AUTOHUNT_SERVER_PORT`, and `SANDBOX_AUTH_TOKEN` stay accepted for one release with a deprecation warning — prefer the `AUTOHUNT_RUNTIME_*` names.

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
* `ah serve` starts a local runtime server. [`ah runtime list`](./runtime.md) inspects hosted runtime records.
* [`ah sandbox`](./sandbox.md) expects a provider sandbox ID, not an internal database UUID.
* `ah capability install ./path` activates a local capability; `ah capability pull org/name@ver` only downloads it.
* `ah airt run` and `ah airt run-suite` launch attacks. Review results from the CLI ([`ah airt analytics|traces|trials|findings`](./airt.md)) or in the web app’s [AI Red Teaming module](https://docs.dreadnode.io/ai-red-teaming/platform/overview-dashboard/) — overview dashboard, per-assessment view, trace view, and a [custom report builder](https://docs.dreadnode.io/ai-red-teaming/platform/reports/).
