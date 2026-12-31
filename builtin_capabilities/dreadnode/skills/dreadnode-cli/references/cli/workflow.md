<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/cli/workflow.mdx -->
<!-- public: https://docs.dreadnode.io/cli/workflow/ -->
<!-- bundle: dreadnode-cli.json (regenerate via `just docs sync` or pre-commit) -->

# Workflows

> Compile, run, and inspect multi-step agent workflows from the Dreadnode CLI.

V1 execution limits

V1 workflows do not resume after their runtime stops. The platform rejects workflow approval gates, and `cancel` only succeeds before a runtime claims the run. The `approvals`, `approve`, and `deny` commands still manage in-agent tool approvals.

Workflow commands require a project UUID

The shared `--project` scope does not replace `--project-id` on `run`, `list`, or `approvals`. Pass the project’s UUID explicitly.

Terminal window

```
$ dn workflow <command>
```

Authored multi-step agent pipelines: definitions, runs, and approvals.

Shared options

Commands that hit the platform or a runtime server accept these flags:

* `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../getting-started/authentication.md).

## definitions

*Aliases: `defs`*

Terminal window

```
$ dn workflow definitions
```

List compiled workflow definitions in your organization.

**Options**

* `--capability` — Only workflows from this capability.
* `--name` — Only workflows with this name.
* `--agent` — Only workflows whose steps call this agent.
* `--limit` *(default `50`)* — Maximum results to show.
* `--json` *(default `False`)* — Output as JSON.

## get

Terminal window

```
$ dn workflow get <definition-id>
```

Show a workflow definition.

**Options**

* `<definition-id>`, `--definition-id` *(**Required**)* — The definition to show.
* `--topology` *(default `False`)* — Print the full compiled topology document.
* `--json` *(default `False`)* — Output as JSON.

## run

Terminal window

```
$ dn workflow run --project-id <str> <definition-id>
```

Start a workflow run.

**Options**

* `<definition-id>`, `--definition-id` *(**Required**)* — The compiled definition to run.
* `--project-id` *(**Required**)* — Project the run belongs to.
* `--input` — Workflow input as key=value; repeatable. Values are JSON-decoded when possible, so `max_steps=200` is an int.
* `--local` *(default `False`)* — Execute here, in this process, shipping facts to the platform as it goes. Without it the selected runtime executes the workflow.
* `--model` — Default model for agents using inherit. Requires `--local`; pinned agent models and explicit step models take precedence.
* `--runtime-id` — Runtime that owns remote execution. Required unless `--local`.
* `--runtime-url` — Runtime to run agents against when using `--local`.
* `--json` *(default `False`)* — Output as JSON.

## list

*Aliases: `ls`*

Terminal window

```
$ dn workflow list --project-id <str>
```

Show workflow runs in a project.

**Options**

* `--project-id` *(**Required**)* — Project to list runs for.
* `--definition-id` — Only runs of this definition.
* `--status` — Filter by run status.
* `--limit` *(default `50`)* — Maximum results to show.
* `--json` *(default `False`)* — Output as JSON.

## status

Terminal window

```
$ dn workflow status <run-id>
```

Show a run with its node statuses.

**Options**

* `<run-id>`, `--run-id` *(**Required**)* — The run to show.
* `--json` *(default `False`)* — Output as JSON.

## cancel

Terminal window

```
$ dn workflow cancel --project-id <str> <run-id>
```

Cancel a workflow before a runtime claims it.

**Options**

* `<run-id>`, `--run-id` *(**Required**)* — The run to cancel.
* `--project-id` *(**Required**)* — Project containing the run.
* `--force` *(default `False`)* — Skip the confirmation prompt.

## approvals

Terminal window

```
$ dn workflow approvals --project-id <str>
```

List approvals waiting on a decision.

V1 uses this queue for in-agent tool calls. Authored workflow gates are rejected when the run is created.

**Options**

* `--project-id` *(**Required**)* — Project to list approvals for.
* `--limit` *(default `50`)* — Maximum results to show.
* `--json` *(default `False`)* — Output as JSON.

## approve

Terminal window

```
$ dn workflow approve <approval-id>
```

Allow a pending approval.

**Options**

* `<approval-id>`, `--approval-id` *(**Required**)* — The approval to allow.
* `--session` *(default `False`)* — Allow for the rest of the session rather than once.
* `--note` — Optional note recorded with the decision.

## deny

Terminal window

```
$ dn workflow deny <approval-id>
```

Deny a pending approval.

**Options**

* `<approval-id>`, `--approval-id` *(**Required**)* — The approval to deny.
* `--note` — Optional note recorded with the decision.
