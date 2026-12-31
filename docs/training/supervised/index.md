# Supervised fine-tuning

Source: [https://docs.dreadnode.io/training/supervised/](https://docs.dreadnode.io/training/supervised/)

<a id="_top"></a>

> Adapt a model from demonstration data — normal supervised datasets or Worlds trajectory datasets.

Reach for supervised fine-tuning (SFT) when you already have examples of the behavior you want.
The trainer converts each example into a chat-formatted conversation, scaffolds it with the
capability’s system prompt, and runs cross-entropy training over the resulting tokens.

```bash
dn train sft \
  --model Qwen/Qwen3-8B \
  --capability [email protected] \
  --dataset [email protected] \
  --eval-dataset [email protected] \
  --steps 100 \
  --batch-size 8 \
  --learning-rate 1e-4 \
  --lora-rank 16 \
  --wait
```

<a id="pick-an-input-shape"></a>

## Pick an input shape

SFT accepts two kinds of training data. Pass one — or both, for ETL-merged training.

| Input | Flag | Use it when |
| --- | --- | --- |
| Supervised dataset | `--dataset NAME@VERSION` | Rows are prompt/response (or chat-shaped) demonstrations. |
| Worlds trajectory datasets | `--trajectory-dataset NAME@VERSION` (repeatable) | Demonstrations are agent rollouts collected via Worlds. |

Both resolve against the published [Datasets registry](../../datasets/overview/index.md). Trajectory datasets
are converted into SFT conversations on the worker side — you don’t flatten them yourself.

`--eval-dataset NAME@VERSION` is optional. When set, the trainer runs an eval pass after
training and records the eval loss alongside the per-step training loss.

> **Note**
>
> Training jobs resolve every dataset reference at submission time. If a published dataset is
> missing or its version is wrong, the job is rejected before any compute is provisioned.

<a id="tuning-knobs"></a>

## Tuning knobs

The full list lives in the [manifest reference](../manifest-reference/index.md). The flags below
are the ones SFT tuning usually touches:

| Flag | Does |
| --- | --- |
| `--epochs <n>` | Passes over the training data — the primary length knob. One epoch shuffles the dataset and visits every example once. Defaults to **1 epoch** when neither flag is set. |
| `--steps <n>` | Max optimizer steps (a compute cap). With `--epochs`, training stops at whichever limit is hit first. |
| `--batch-size <n>` | Per-step batch size. |
| `--gradient-accumulation-steps <n>` | Effective batch size without more GPU memory. |
| `--learning-rate <float>` | Optimizer LR. |
| `--max-sequence-length <n>` | Tokenization cap per example. |
| `--lora-rank <n>`, `--lora-alpha <n>` | LoRA adapter shape. Smaller rank = faster, less capacity. |
| `--checkpoint-interval <n>` | Save a checkpoint every N optimizer steps. |

Full CLI surface: [`dn train`](../../cli/train/index.md).

<a id="from-the-sdk"></a>

## From the SDK

Submit the same job programmatically when the CLI isn’t the right place — a notebook, a CI
pipeline, or a larger Python workflow.

```python
from dreadnode.app.api.client import ApiClient
from dreadnode.app.api.models import (
    CapabilityRef,
    CreateTinkerSFTJobRequest,
    DatasetRef,
    TinkerSFTJobConfig,
)




client = ApiClient("https://app.dreadnode.io", api_key="dn_...")


job = client.create_training_job(
    "acme",
    "research",
    CreateTinkerSFTJobRequest(
        model="Qwen/Qwen3-8B",
        capability_ref=CapabilityRef(name="support-agent", version="1.0.0"),
        config=TinkerSFTJobConfig(
            dataset_ref=DatasetRef(name="support-demos", version="0.1.0"),
            eval_dataset_ref=DatasetRef(name="support-eval", version="0.1.0"),
            steps=100,
            batch_size=8,
            learning_rate=1e-4,
            lora_rank=16,
        ),
    ),
)


print(job.id, job.status)
```

`TinkerSFTJobConfig` requires either `dataset_ref` or at least one `trajectory_dataset_refs`
entry. All other fields are optional — unset fields fall back to backend defaults.

For trajectory-backed SFT, swap the dataset ref for a list of trajectories:

```python
config=TinkerSFTJobConfig(
    trajectory_dataset_refs=[
        DatasetRef(name="dreadnode/worlds-trajectories-a", version="0.1.0"),
        DatasetRef(name="dreadnode/worlds-trajectories-b", version="0.1.0"),
    ],
    steps=50,
    lora_rank=16,
),
```

`CapabilityRef` pins the capability at submission; the resolved snapshot is persisted on the job
alongside the resolved runtime digest.

<a id="after-the-job-starts"></a>

## After the job starts

Submit is only the first step. See [running training jobs](../running/index.md) for the lifecycle
surface — list, get, wait, logs, cancel, retry — and [outputs](../outputs/index.md) for what the
trainer emits when it completes.
