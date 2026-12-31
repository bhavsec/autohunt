# Optimization

Source: [https://docs.dreadnode.io/cli/optimize/](https://docs.dreadnode.io/cli/optimize/)

<a id="_top"></a>

> Submit and manage agent optimization jobs.

```bash
$ dn optimize <command>
```

Optimize agents with jobs.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="submit"></a>

## submit

```bash
$ dn optimize submit --model <str> --capability <str> --reward-recipe <literal[contains_v1,> <exact_match_v1,> <gsm8k_v1,> <row_reward_v1,> <trajectory_imitation_v1]>
```

Submit a hosted optimization job.

**Options**

- `--model` *(**Required**)* — Model identifier. Run `dn inference-model list` for platform models; pass any LiteLLM-compatible BYOK ID after configuring credentials with `dn secret list`.
- `--capability` *(**Required**)* — Capability ref in NAME@VERSION form (e.g. acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Run `dn capability list` to discover available capabilities.
- `--reward-recipe` — Hosted reward recipe name **[required]** *[choices: contains\_v1, exact\_match\_v1, gsm8k\_v1, row\_reward\_v1, trajectory\_imitation\_v1]*
- `--dataset` — Agent-scored dataset ref (NAME@VERSION, e.g. acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)). Rows drive the agent’s user message and reward-recipe scoring. Mutually exclusive with —task and —task-dataset.
- `--task` — Env-scored training task (repeatable). One value = single task, multiple = train-across-tasks. Mutually exclusive with —dataset and —task-dataset.
- `--task-dataset` — Env-scored dataset ref (NAME@VERSION, e.g. acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)) where rows carry task\_ref plus per-row content (inputs, scoring fields). Use when the corpus warrants versioning — otherwise reach for —task. Mutually exclusive with —dataset and —task.
- `--val-dataset` — Optional held-out validation dataset (NAME@VERSION, e.g. acme/[[email protected]](https://docs.dreadnode.io/cdn-cgi/l/email-protection)).
- `--val-task` — Env-scored held-out validation task (repeatable). Never merged with training — candidates are mutated against train, scored for selection against val.
- `--reward-params` — Reward recipe parameters as JSON
- `--agent-name` — Optional agent name when the capability exports multiple agents
- `--objective` — Optional natural-language optimization objective
- `--name` — Optional optimization job name
- `--run-ref` — Run reference for tracking
- `--tag` — Tag for the job (repeatable)
- `--seed` — Random seed for reproducibility
- `--max-metric-calls` — Maximum metric evaluation calls
- `--max-trials` — Maximum optimization trials before stopping
- `--max-trials-without-improvement` — Stop after this many finished trials without improving the best score
- `--max-runtime-sec` — Maximum hosted runtime seconds before the job is timed out
- `--reflection-lm` — Language model for reflection steps
- `--max-reflection-examples` — Maximum examples for reflection
- `--max-side-info-chars` — Maximum characters of side information
- `--track-best-outputs` *(default `False`)*
- `--display-progress-bar` *(default `False`)*
- `--capture-traces`, `--no-capture-traces` *(default `True`)*
- `--include-outputs`, `--no-include-outputs` *(default `True`)*
- `--include-errors`, `--no-include-errors` *(default `True`)*
- `--wait` *(default `False`)*
- `--poll-interval-sec` *(default `5.0`)* — Polling interval in seconds
- `--timeout-sec` — Timeout in seconds for waiting
- `--json` *(default `False`)*
- `--env-timeout-sec` — Per-trial TaskEnvironment timeout in seconds (env-mode only).
- `--parallel-rows` — Dataset rows scored concurrently within one candidate (env-mode only; default 1).
- `--dataset-input-mapping` — Optional dataset->task input remap as JSON. Use to align a dataset whose columns don’t match the agent’s expected input — e.g. ’{“question”: “goal”}’ for openai/gsm8k.
- `--concurrency` — Candidates evaluated in parallel across the search (default 1).
- `--component` — Capability surface to optimize (env-mode only, repeatable). Defaults to all four: agent\_prompt, capability\_prompt, skill\_descriptions, skill\_bodies. *[choices: agent\_prompt, capability\_prompt, skill\_descriptions, skill\_bodies]*

<a id="list"></a>

## list

```bash
$ dn optimize list
```

List hosted optimization jobs.

**Options**

- `--page` *(default `1`)*
- `--page-size` *(default `20`)*
- `--status`, `--state` — *[choices: queued, running, completed, failed, cancelled]*
- `--backend` — *[choices: gepa]*
- `--target-kind` — *[choices: capability\_agent, capability\_env]*
- `--json` *(default `False`)*

<a id="get"></a>

## get

```bash
$ dn optimize get <job-id>
```

Get a hosted optimization job.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="wait"></a>

## wait

```bash
$ dn optimize wait <job-id>
```

Wait for a hosted optimization job to reach a terminal state.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--poll-interval-sec` *(default `5.0`)* — Polling interval in seconds
- `--timeout-sec` — Timeout in seconds for waiting
- `--json` *(default `False`)*

<a id="logs"></a>

## logs

```bash
$ dn optimize logs <job-id>
```

Show hosted optimization logs.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="artifacts"></a>

## artifacts

```bash
$ dn optimize artifacts <job-id>
```

Show hosted optimization artifacts.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="cancel"></a>

## cancel

```bash
$ dn optimize cancel <job-id>
```

Cancel a hosted optimization job.

**Options**

- `<job-id>`, `--job-id` *(**Required**)* — The optimization job ID.
- `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.
- `--json` *(default `False`)* — Output as JSON.

<a id="retry"></a>

## retry

```bash
$ dn optimize retry <job-id>
```

Retry a terminal hosted optimization job.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*
