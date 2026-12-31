# Evaluations

Source: [https://docs.dreadnode.io/cli/evaluation/](https://docs.dreadnode.io/cli/evaluation/)

<a id="_top"></a>

> Batch evaluation of agents against security tasks.

```bash
$ dn evaluation <command>
```

Batch evaluation of agents against security tasks — measure capability, track regressions, and compare models.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="create"></a>

## create

```bash
$ dn evaluation create
```

Launch an evaluation against one or more security tasks.

Builds the evaluation request from CLI flags, an evaluation.yaml
manifest (`--file`), or both (flags override the manifest).
Use `--wait` to block until the evaluation completes and print
a results summary. When `--model` requires provider credentials,
create fails fast if the required user Secrets are not configured.

**Options**

- `<name>`, `--name` — Evaluation name (e.g. my-eval-v3). Optional when set in —file.
- `--task` — Security task to evaluate on, NAME[@VERSION] or org/name@version (e.g. security-bandit-00 or acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Repeatable.
- `--task-set` — Task set to expand into the evaluation, ‘\<org\>/\<name\>’ (e.g. acme/apex-web). Mutually exclusive with —task. Members unresolvable under your visibility are skipped and reported.
- `--file` — Path to evaluation.yaml request manifest.
- `--runtime-id` — Runtime record ID for tracking; does not select a model.
- `--model` — Model identifier (e.g. dn/gpt-5 or openai/gpt-4o-mini for BYOK). Required unless —capability provides one. Run `dn inference-model list` for platform models; pass any LiteLLM-compatible BYOK ID after configuring credentials.
- `--capability` — Capability to load, NAME[@VERSION] or org/name@version (e.g. acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Also pass —model if it has no entry-agent model. Run `dn capability list` to discover.
- `--agent` — Entry agent to run, by name as declared in the capability’s agents/ directory. Defaults to the capability’s first declared agent, which is ordering-dependent — name one explicitly when the capability defines more than one. Fails at session creation if the capability does not define it.
- `--engine` — Loop-owner override for the agent under evaluation (e.g. claude-code). When omitted, the agent’s declared engine (or native) is used. Requires the harness in the eval sandbox.
- `--secret` — Secret selector to inject into evaluation sandboxes. Repeatable. Exact names are strict; glob selectors are best-effort. Run `dn secret list` to discover configured names.
- `--concurrency` — Maximum concurrent evaluation samples.
- `--task-timeout-sec` — Timeout per task in seconds.
- `--max-steps` — Maximum agent tool/generation steps per sample. Enforced via a headless session policy; the task timeout still applies as a wall-clock bound.
- `--cleanup-policy` — Sandbox cleanup policy. Hosted E2B evaluations support only `always`; `on_success` is available on Docker and OpenSandbox deployments. *[choices: always, on\_success]*
- `--judge-model` — Override the judge model for all tasks in this evaluation.
- `--env-model` — Override a task ENVIRONMENT (defender) model by role: ROLE=MODEL\_ID (e.g. —env-model blue=dn/claude-sonnet-4-6, repeatable). Distinct from —model (solver) and —judge-model. The role must be declared overridable in the task’s models map.
- `--egress` — Additional outbound destination for this run’s sandboxes (e.g. —egress staging.example.com, —egress ‘\*.internal.corp’, —egress 10.20.0.0/16; repeatable). Targets union with the task’s own egress.allow and are checked against the deployment’s egress floor identically, so they grant no reach a task declaration could not. Supplying any target makes this run a declaration, restricting it to what is named plus the platform destinations the platform derives.
- `--wait` *(default `False`)* — Block until the evaluation reaches a terminal state.
- `--poll-interval-sec` *(default `10.0`)* — Seconds between status polls when —wait is set.
- `--timeout-sec` — Maximum seconds to wait before timing out.
- `--json` *(default `False`)* — Output as JSON.

<a id="list"></a>

## list

*Aliases: `ls`*

```bash
$ dn evaluation list
```

Show evaluations in your workspace.

**Options**

- `--status`, `--state` — Filter by evaluation status (e.g. running, completed, failed). *[choices: queued, running, completed, partial, failed, cancelled]*
- `--project-id` — Filter by project ID.
- `--limit` *(default `50`)* — Maximum results to show.
- `--json` *(default `False`)* — Output as JSON.

<a id="get"></a>

## get

```bash
$ dn evaluation get <evaluation-id>
```

Show evaluation configuration, progress, and results.

Displays configuration, current sample progress, and timing. When
the evaluation has finished, also shows pass rates, per-task
breakdown, and duration percentiles from the analytics snapshot.

If any sample ran on a runtime with a degraded capability component,
a count is shown; use `get-sample` for the per-component detail.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID (e.g. 0fe36a23-…).
- `--json` *(default `False`)* — Output as JSON.

<a id="list-samples"></a>

## list-samples

```bash
$ dn evaluation list-samples <evaluation-id>
```

List samples in an evaluation.

Each sample represents one agent run against a security task.
Use `--status failed` to drill into failures.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID.
- `--status`, `--state` — Filter by sample status (e.g. passed, failed, timed\_out). *[choices: queued, claiming, provisioning, agent\_running, agent\_finished, verifying, passed, failed, timed\_out, cancelled, infra\_error]*
- `--json` *(default `False`)* — Output as JSON.

<a id="get-sample"></a>

## get-sample

```bash
$ dn evaluation get-sample <eval/sample>
```

Show details of a single evaluation sample.

Displays the sample’s lifecycle status, timing breakdown, sandbox
IDs, error details, and verification result.

Also lists any capability component that did not come up cleanly on
the runtime this sample ran on — a failed dependency install, an MCP
server that never connected, a tool that failed to import. Components
degrade rather than block a run, so a sample can pass or fail normally
with components missing.

**Options**

- `<eval/sample>`, `--eval/sample` *(**Required**)* — Sample reference as EVAL\_ID/SAMPLE\_ID (e.g. 9ab81fc1/75e4914f).
- `--json` *(default `False`)* — Output as JSON.

<a id="get-transcript"></a>

## get-transcript

```bash
$ dn evaluation get-transcript <eval/sample>
```

Download the agent conversation transcript for a sample.

Returns the session transcript linked to this evaluation item as raw JSON.
The payload is a `SessionTranscriptResponse` with the following top-level
fields:

- `session`: session metadata (id, title, model, agent, project, timestamps)
- `messages`: ordered list of messages, each with `id`, `seq`, `parent_id`,
  `role`, `content`, `tool_calls`, `tool_call_id`, `metadata`, `agent`,
  `model`, `created_at`, and `compacted_at`
- `current_system_prompt`: the active system prompt for restore
- `has_more`: pagination flag

Returns 404 if the item has no linked session (old evals or items where
the runtime’s session registration failed). Available mid-run — the link
is established as soon as the runtime creates the session, before the
agent begins streaming.

**Options**

- `<eval/sample>`, `--eval/sample` *(**Required**)* — Sample reference as EVAL\_ID/SAMPLE\_ID (e.g. 9ab81fc1/75e4914f).

<a id="wait"></a>

## wait

```bash
$ dn evaluation wait <evaluation-id>
```

Block until an evaluation reaches a terminal state.

Polls the evaluation status and exits when it completes, fails,
or is cancelled. Exits non-zero if the evaluation did not complete
successfully.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID.
- `--poll-interval-sec` *(default `10.0`)* — Seconds between status polls.
- `--timeout-sec` — Maximum seconds to wait before timing out.
- `--json` *(default `False`)* — Output as JSON.

<a id="cancel"></a>

## cancel

```bash
$ dn evaluation cancel <evaluation-id>
```

Cancel a running evaluation.

Requests cancellation and terminates active sandboxes. Samples
that are already in progress will be marked as cancelled.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID.
- `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.
- `--json` *(default `False`)* — Output as JSON.

<a id="retry"></a>

## retry

```bash
$ dn evaluation retry <evaluation-id>
```

Retry failed samples in an evaluation.

Resets samples that ended in failed, timed\_out, cancelled, or infra\_error
back to queued so they are picked up by workers again. Samples whose judge
errored are not requeued: rerunning the agent would produce a different
trajectory.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID.
- `--json` *(default `False`)* — Output as JSON.

<a id="export"></a>

## export

```bash
$ dn evaluation export <evaluation-id>
```

Export evaluation results, samples, and transcripts.

Writes evaluation metadata, per-sample results, and agent transcripts
to a directory. Transcripts are included by default; use —no-transcripts
to skip them.

Each transcript file is a `SessionTranscriptResponse` JSON payload — see
`dn evaluation get-transcript --help` for the shape. Samples without a
linked session (old evals or items where the runtime’s session
registration failed) are skipped with a warning.

**Options**

- `<evaluation-id>`, `--evaluation-id` *(**Required**)* — The evaluation ID (full or 8-char prefix).
- `--output`, `-o` — Output directory (default: ./eval-\<short-id\>/).
- `--transcripts`, `--no-transcripts` *(default `True`)* — Include agent transcripts (default: yes).
- `--status`, `--state` — Only export samples with this status (e.g. failed, timed\_out). *[choices: queued, claiming, provisioning, agent\_running, agent\_finished, verifying, passed, failed, timed\_out, cancelled, infra\_error]*
- `--json` *(default `False`)* — Dump combined JSON to stdout instead of writing files.

<a id="compare"></a>

## compare

```bash
$ dn evaluation compare <eval-a> <eval-b>
```

Compare two evaluation runs side by side.

Shows pass rate delta, per-task breakdown, duration changes,
and error pattern differences between two evaluations.

**Options**

- `<eval-a>`, `--eval-a` *(**Required**)* — First evaluation ID (baseline).
- `<eval-b>`, `--eval-b` *(**Required**)* — Second evaluation ID (comparison).
- `--json` *(default `False`)* — Output as JSON.
