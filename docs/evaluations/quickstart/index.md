# Quickstart

Source: [https://docs.dreadnode.io/evaluations/quickstart/](https://docs.dreadnode.io/evaluations/quickstart/)

<a id="_top"></a>

> Launch your first hosted evaluation against a published task, inspect results, and debug a failure.

Launch a hosted evaluation, watch it run, and drill into a failing sample — all from the CLI.

<a id="prerequisites"></a>

## Prerequisites

- The Dreadnode CLI authenticated (`dn login`) — see [Authentication](../../getting-started/authentication/index.md)
- A [published task](../tasks/index.md) (scaffold with `dn task init`, validate, then `dn task push`)
- A model identifier like `openai/gpt-4.1-mini`

<a id="1-launch-the-evaluation"></a>

## 1. Launch the evaluation

```bash
dn evaluation create flag-file-check \
  --task [email protected] \
  --model openai/gpt-4.1-mini \
  --concurrency 1 \
  --wait
```

`--wait` blocks until the evaluation finishes and prints a summary. Hosted E2B evaluations clean
up the runtime and task sandboxes after every terminal outcome.

<a id="2-check-overall-results"></a>

## 2. Check overall results

```bash
dn evaluation get 9ab81fc1
```

```plaintext
● completed  flag-file-check
ID  9ab81fc1-...


Model        openai/gpt-4.1-mini
Concurrency  1
Cleanup      always


Progress  ████████████████████████████  1/1  pass: 100.0%
          passed=1


Results   100.0%  ✓ 1 passed
          [email protected]  100.0% (1/1)
          durations: p50=34s  p95=34s  max=34s
```

UUID prefix matching works everywhere — the first 8 characters are enough.

<a id="3-list-samples-and-read-a-transcript"></a>

## 3. List samples and read a transcript

```bash
dn evaluation list-samples 9ab81fc1
dn evaluation get-transcript 9ab81fc1/75e4914f
```

`list-samples` shows status, task, and duration per sample. `get-transcript` returns the full
agent conversation — every user message, assistant response, and tool call. Sample references use
`eval/sample` slash syntax.

<a id="4-debug-a-failure"></a>

## 4. Debug a failure

```bash
dn evaluation list-samples 9ab81fc1 --status failed
dn evaluation get-sample 9ab81fc1/75e4914f
```

`get-sample` adds the lifecycle breakdown — when the item was queued, provisioned, started, and
finished — plus the error message and any verification result.

Hosted evaluations remove failed sandboxes, so use the transcript and lifecycle details captured
by the evaluation instead of connecting to the task environment after completion.

<a id="5-retry-or-compare"></a>

## 5. Retry or compare

```bash
# requeue failed, timed-out, and errored samples
dn evaluation retry 9ab81fc1


# or launch a new evaluation with a different model
dn evaluation create flag-file-check-v2 \
  --task [email protected] \
  --model openai/o4-mini \
  --wait


dn evaluation compare 9ab81fc1 b2c34de5
```

<a id="what-to-reach-for-next"></a>

## What to reach for next

- Author your own task → [Tasks](../tasks/index.md)
- Author verification logic → [Verification](../verification/index.md)
- Run many variants of the same task → [Inputs](../inputs/index.md)
- Automate runs in CI or source-control them → [Running evaluations](../running/index.md)
- Watch a long run live → [Monitoring evaluations](../monitoring/index.md)
- Browse every CLI command and flag → [`dn evaluation`](../../cli/evaluation/index.md)
