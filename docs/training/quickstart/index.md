# Quickstart

Source: [https://docs.dreadnode.io/training/quickstart/](https://docs.dreadnode.io/training/quickstart/)

<a id="_top"></a>

> Submit your first hosted SFT job, wait for it to finish, and inspect the outputs.

Run a supervised fine-tuning job from the CLI in a few minutes. This assumes you already have:

- a workspace you can submit jobs into ([authentication](../../getting-started/authentication/index.md))
- a published [capability](../../capabilities/publishing/index.md) that defines the agent you want to adapt
- a published [dataset](../../datasets/publishing/index.md) of prompt/response demonstrations
- a base model identifier the training backend can reach

<a id="submit"></a>

## Submit

```bash
ah train sft \
  --model Qwen/Qwen3-8B \
  --capability [email protected] \
  --dataset [email protected] \
  --steps 100 \
  --wait
```

With `--wait`, the command blocks until the job reaches a terminal state and exits non-zero on
anything other than `completed`. Without it, `sft` prints the job ID and returns immediately —
you poll or open the App to track progress.

> **Note**
>
> The command reuses your active profile’s organization, workspace, and project. If you haven’t set
> a profile yet, pass `--organization`, `--workspace`, and optionally `--project-ref` explicitly.
> See [authentication](../../getting-started/authentication/index.md) for the one-time setup.

<a id="watch-it-run"></a>

## Watch it run

Three places show progress:

```bash
ah train get <job-id>      # resolved refs + current status + metrics
ah train logs <job-id>     # structured worker log entries
```

The App’s [Training view](../monitoring/index.md) renders the same job with live loss, accuracy,
reward, and learning-rate charts, plus the logs panel and a one-click cancel/retry.

<a id="inspect-the-output"></a>

## Inspect the output

When the job completes:

```bash
ah train artifacts <job-id> --json
```

You’ll get a JSON document with the resolved capability, the checkpoint handles the backend
produced, the training dataset reference, and the eval dataset if you passed one. See
[outputs](../outputs/index.md) for the full artifact shape and the manual path to publishing a
checkpoint into the [Models registry](../../models/overview/index.md).

<a id="what-you-just-ran"></a>

## What you just ran

- `--model` names the base model being adapted.
- `--capability NAME@VERSION` pins the policy scaffold — system prompt, instructions, and agent
  config come from the capability at submission time.
- `--dataset NAME@VERSION` is the supervised corpus. Rows are normalized into chat-formatted
  conversations before training.
- `--steps` caps the optimizer step count. Pair with `--learning-rate`, `--batch-size`,
  `--gradient-accumulation-steps`, and `--lora-rank` when you want to tune.
- `--wait` turns the submit into a synchronous shell workflow.

The App’s **+ New job** button on the [Training view](../monitoring/index.md) exposes the same
four-step CLI flow as a guided modal, so you can pick up the exact command from there:

![Create a training job modal showing the four CLI steps](../../assets/8aae67e99808-new-job-modal.9--GHZAw_ZMqICF.webp)

<a id="where-to-go-next"></a>

## Where to go next

- [Supervised fine-tuning](../supervised/index.md) goes deeper on dataset shape, trajectory-backed
  training, and LoRA tuning.
- [Reinforcement learning](../reinforcement/index.md) walks the reward-driven path.
- [Running training jobs](../running/index.md) covers the lifecycle commands in full — list, get,
  wait, logs, cancel, retry.
