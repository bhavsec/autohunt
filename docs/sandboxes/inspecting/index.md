# Inspecting compute

Source: [https://docs.dreadnode.io/sandboxes/inspecting/](https://docs.dreadnode.io/sandboxes/inspecting/)

<a id="_top"></a>

> List, inspect, fetch logs from, and clean up hosted sandboxes with the ah sandbox CLI.

When an evaluation, optimization job, training run, or runtime looks
stuck, the `ah sandbox` CLI is the fastest way to see whether the
underlying compute is still alive — and to clean it up when it isn’t.

<a id="what-you-can-do"></a>

## What you can do

```bash
ah sandbox list --state running
ah sandbox get <provider-sandbox-id>
ah sandbox logs <provider-sandbox-id>
ah sandbox usage --json
ah sandbox delete --yes <provider-sandbox-id>
```

All `get`, `logs`, and `delete` commands take the **provider sandbox
ID**, not the internal AutoHunt UUID.

> **Note**
>
> A 404 from `ah sandbox get` or `ah sandbox delete` usually means you passed the internal sandbox
> UUID instead of the `provider_sandbox_id` surfaced on runtime and evaluation records.

<a id="list-whats-running"></a>

## List what’s running

```bash
# default view: every sandbox, newest first
ah sandbox list


# filter by state — repeatable
ah sandbox list --state running
ah sandbox list --state paused --state killed


# filter by project (explicit UUID only; not the project key)
ah sandbox list --project-id 11111111-2222-3333-4444-555555555555


# scripting
ah sandbox list --json
```

`--state` is repeatable and can also be passed as a comma-separated
list. The list uses your active organization scope and does not apply
a project filter unless you pass one.

Evaluation-backed sandboxes include compact workload context in JSON
output: evaluation ID, sample ID, sandbox role, task name, model, and
resolved project labels. Use those fields when you need to map a live
sandbox back to the evaluation sample that created it.

<a id="inspect-one-sandbox"></a>

## Inspect one sandbox

```bash
ah sandbox get <provider-sandbox-id>
ah sandbox get <provider-sandbox-id> --json
```

`get` returns kind, state, provider identity, timing, and billing
totals — billed credits, running credits, and estimated total.

<a id="fetch-server-logs"></a>

## Fetch server logs

```bash
ah sandbox logs <provider-sandbox-id>
```

Use this when an evaluation sample hangs, an interactive session goes
unresponsive, or a training run dies without a clear error. The logs
are what the sandbox’s runtime server emitted, streamed back to you.

In the App, open a sandbox’s **Logs** tab to inspect highlighted server
output. Use **Wrap** for long lines, or enable **Tail** to refresh the
output and follow its latest line while the sandbox is active.

AutoHunt retrieves these logs from the sandbox provider and does not
store a separate copy. After the provider removes the compute, the
sandbox record remains available for billing and audit, but its server
logs cannot be retrieved. Rerun the task or restart its runtime to
collect new logs.

<a id="see-org-level-usage"></a>

## See org-level usage

```bash
ah sandbox usage
ah sandbox usage --json
```

`usage` aggregates runtime seconds, session counts, and current-month
usage across every sandbox in your active organization. Use it when
you want the compute summary rather than inspecting a single sandbox.

<a id="clean-up"></a>

## Clean up

```bash
# prompts for confirmation
ah sandbox delete <provider-sandbox-id>


# skip the prompt — useful for scripts
ah sandbox delete --yes <provider-sandbox-id>
```

Delete transitions the sandbox to `killed` and releases its provider
instance. The record stays for billing and audit; only the compute is
gone.

<a id="common-diagnostic-flows"></a>

## Common diagnostic flows

- **Evaluation sample stuck** → `ah evaluation list-samples --status running` → find the agent sandbox ID → `ah sandbox logs`
- **Runtime unresponsive** → `ah runtime get <id>` to find the provider sandbox ID → `ah sandbox logs`
- **Unexpected credit burn** → `ah sandbox list --state running` to see what’s live → `ah sandbox usage` for the aggregate
- **Orphaned compute after a failed run** → `ah sandbox list --state running` with `--project-id` → `ah sandbox delete --yes`

<a id="see-also"></a>

## See also

- [Sandboxes overview](../overview/index.md) — kinds, states, and billing semantics
- [Managing runtimes](../../runtimes/managing/index.md) — when compute belongs to an interactive runtime
- [`ah sandbox` reference](../../cli/sandbox/index.md) — every flag and output shape
