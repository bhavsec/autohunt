---
name: dreadnode-cli
description: Use when the user asks for exact `dn` or `dreadnode` commands, asks "how do I do X with the CLI", needs the right command group for a workflow, mixes up local vs hosted operations, or wants to know the nearest TUI equivalent of a CLI flow.
---

# Dreadnode CLI

This skill routes user intent to the right `dn` command group, then defers to the auto-synced reference for exact syntax.

## Reference material

For AutoHunt local sessions (`DREADNODE_LOCAL=1` or `dn whoami --json` reports
`mode: local`), discovery reads installed files without platform credentials.
Use capability list/info/status and task/dataset/model/task-set list/info for
local discovery. Inspect returned local paths and use local authoring,
validation, inspection, and SDK execution. Hosted compute, remote publication,
and hosted job operations have no local service; their errors identify a local
alternative rather than requesting login. Keep third-party integrations and
their enabled settings as configured. The local runtime instructions take
precedence over the hosted examples in the references below.

The full CLI is bundled under `references/cli/` — one page per command group, generated from the live cyclopts CLI tree. Read on demand:

| If the user asks about… | Read |
|---|---|
| Shared flags, env-vars, registry verbs, profile precedence | `references/cli/overview.md` |
| Authentication, profile setup, scope flags | `references/getting-started/authentication.md` |
| `dn login`, `dn whoami`, `dn serve`, bare `dn` | `references/cli/main.md` |
| Capability authoring (`init`, `validate`, `install`, `push`, `improve`, `sync`) | `references/cli/capability.md` |
| Datasets / tasks / task sets / models — local + registry | `references/cli/{dataset,task,task-set,model}.md` |
| Inference model discovery, BYOK validation | `references/cli/inference-model.md` |
| Evaluation runs and inspection | `references/cli/evaluation.md` |
| Hosted optimization | `references/cli/optimize.md` |
| Hosted training (SFT, RL) | `references/cli/train.md` |
| Hosted runtimes (create, start, list, get) | `references/cli/runtime.md` |
| Authored workflow definitions and runs | `references/cli/workflow.md` |
| Backing compute (sandbox inspection, logs, usage, delete) | `references/cli/sandbox.md` |
| Session trajectories (browse, inspect, export) | `references/cli/session.md` |
| Judging trajectories and evidence | `references/cli/judge.md` |
| Task environments (provision, list, exec, tear down lab targets) | `references/cli/env.md` |
| AIRT (assessments, attacks, transforms, findings) | `references/cli/airt.md` |
| Worlds (manifests, trajectories, principals) | `references/cli/worlds.md` |

Always reach for these before answering with command syntax. The CLI evolves between releases; the references regenerate from the live tree.

## Operating rules

- **Identify the workflow first, syntax second.** Map the user's intent to the owning command group, then look up the exact command.
- **Evaluation requests imply task discovery.** When the user references tasks by pattern or partial name (e.g. "dreadindex-* tasks"), search with `dn task list --search <pattern>` (and/or `dn task-set list`) before building the `evaluation create` command. Never assume tasks don't exist just because they didn't appear in an unfiltered listing.
- **Resolve model identity: platform vs BYOK.** Don't reject a model just because it's not a `dn/` platform model.
  1. Run `dn inference-model validate <model-id>` — this works for both `dn/` platform and BYOK identifiers. It returns the provider and any required user-secret env vars.
  2. If the model is a `dn/` platform model, pass it to `--model`. No secrets needed.
  3. If the model is BYOK, check `dn secret list` for each required env var reported by `validate`.
  4. If the secrets exist, pass **both** `--model <id>` and `--secret <KEY_NAME>` for each required key — the eval sandbox is isolated and won't have access otherwise.
- **Prefer workflow-shaped commands.** If a command group has `init`, `validate`, `push` — that's the path; don't paste raw API calls.
- **Local vs hosted matters.** `dn capability improve` is local and stack-aware. `dn optimize submit` is hosted and currently mutates only `instructions`. `dn serve` runs a local runtime; `dn runtime create`/`start` provision hosted ones, and pause/resume/reset stay on the TUI and App.
- **If a feature is planned but not shipped, say so.** Don't imply syntax that doesn't exist.
- **For domain workflows, search capabilities first.** "Run a web-app pentest" is not a CLI question — it starts with `dn capability list --search ... --include-public`.

## Intent → command group

| User intent | Command group / command |
|---|---|
| Talk to an agent right now | bare `dn` (TUI) or `dn --print --prompt "..."` (headless) |
| Authenticate / inspect identity | `dn login`, `dn whoami` |
| Host a local runtime server | `dn serve` |
| Local capability iteration | `dn capability {init,install,validate,improve}` |
| Find the right capability for a domain task | `dn capability list --include-public --search ...` then `dn capability install` |
| Publish a capability / dataset / model / task | `<group> push`, `<group> publish`, `<group> sync` |
| Find tasks by name or description | `dn task list --search <query>` (add `--include-public` for cross-org) |
| Find task sets | `dn task-set list` |
| Inspect a task's details / instructions | `dn task info <ref>` |
| Run a repeatable benchmark or scored run | `dn evaluation create` |
| Inspect a past evaluation run | `dn evaluation {get,list-samples,get-sample,get-transcript}` |
| Hosted optimization of a published capability | `dn optimize submit` |
| Hosted SFT or RL fine-tuning | `dn train {sft,rl}` |
| Create and start a hosted runtime | `dn runtime {create,start}` (project ref, full UUID, or `--file runtime.yaml`) |
| Inspect hosted runtime records | `dn runtime {list,get}` |
| Compile, run, and inspect a multi-step agent pipeline | `dn workflow {definitions,get,run,list,status}` |
| Inspect workflow approval or cancellation commands | Read `references/cli/workflow.md`; explain the V1 control-path limits before suggesting `cancel`, `approvals`, `approve`, or `deny` |
| Inspect or remove backing compute / logs / usage | `dn sandbox {list,get,logs,usage,delete}` |
| Browse or export past session trajectories | `dn session ...` |
| Run a judge over a trajectory | `dn judge ...` |
| Provision a task environment as a lab target / exec into it | `dn env {create,list,get,status,exec,delete}` |
| AI red teaming workflows | `dn airt {create,run,reports,findings,...}` |
| Generate simulated network manifests / trajectories | `dn worlds ...` |

For the full subcommand inventory of any group, read the matching `references/cli/<group>.md`.

## TUI equivalents

The CLI is the source of truth for exact syntax. The TUI is a convenience surface — give the CLI answer first when precision matters, then name the closest TUI affordance:

| CLI group | Closest TUI surface |
|---|---|
| `dn capability ...` | `/capabilities` screen |
| `dn task ...` | (no dedicated TUI screen for task authoring — handled inside evaluation flows) |
| `dn env ...` | `/environments` screen |
| `dn evaluation ...` | `/evaluations` |
| `dn runtime ...` | `/runtimes` |
| `dn workflow ...` | Web app **Workflows** pages for graphs, runs, data, and linked sessions |
| `dn model ...` | `/models` |
| `dn dataset ...` | (no dedicated screen — handled inside evaluation/workflow screens) |
| `dn optimize ...` | (no direct equivalent for hosted submission — give the CLI path) |
| `dn airt ...` (review surfaces) | Web app's AI Red Teaming module: overview dashboard, per-assessment view, trace view, custom report builder. There's no in-TUI screen for AIRT review — when the user asks how to look at results, name both the relevant `dn airt` command(s) **and** the matching web-app surface, and call out the report builder for shareable / custom reports. |
| Session switching, agent routing | `/sessions`, `/agents`, or `@agent-name` mention |

If no solid TUI equivalent exists, say so directly.

## Answering pattern

1. Identify the owning workflow and command group.
2. Read the matching `references/cli/<group>.md` if you're not already certain of the syntax.
3. Resolve prerequisites per the operating rules above (task discovery, model/BYOK resolution).
4. Give the exact command.
5. If the user asked for TUI help, append the closest slash command or screen.
6. If the workflow is design-only and unshipped, say so directly.
