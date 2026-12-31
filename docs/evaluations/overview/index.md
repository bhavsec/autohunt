# Evaluations

Source: [https://docs.dreadnode.io/evaluations/overview/](https://docs.dreadnode.io/evaluations/overview/)

<a id="_top"></a>

> Run AI agents against security tasks at scale, check pass/fail against ground truth, and compare models.

An evaluation answers the question: **“How well does this agent solve these security tasks?”**

You pick one or more [published tasks](../tasks/index.md), choose a model, and launch. The
platform provisions isolated sandboxes, runs the agent against each task, checks pass/fail using
the task’s own [verification rules](../verification/index.md), and records every transcript,
trace, and score. Compare across models, prompts, and configurations without running the
infrastructure yourself.

<a id="two-paths"></a>

## Two paths

Dreadnode supports two evaluation shapes for different stages of work:

| Shape | When to reach for it | Where it lives |
| --- | --- | --- |
| **Hosted** | Production-grade benchmarks against published tasks with full sandbox isolation. | Launched from CLI, TUI, App, or API. |
| **Local SDK** | Iterating on prompts, scorers, or agent logic during development. | Your Python process via `Evaluation(...)`. |

Hosted evaluations use deterministic verification (scripts, flag checks). Local SDK evaluations
bring their own task function, dataset, and scorers — and support LLM-as-judge patterns through
custom [scorers](../scorers/index.md). The two combine well: run hosted for pass/fail, then
score transcripts with SDK scorers.

<a id="working-with-hosted-evaluations"></a>

## Working with hosted evaluations

[Quickstart](../quickstart/index.md)

[Tasks](../tasks/index.md)

[Task Sets](../task-sets/index.md)

[Verification](../verification/index.md)

[Inputs](../inputs/index.md)

[Instruction templates](../templates/index.md)

[Manifest reference](../manifest-reference/index.md)

An evaluation’s sandboxes reach the internet unless the task says otherwise. To bound what the agent
and the environment can connect to — keeping a run off production, or pinning it to one target — see
[Scoping what a sandbox can reach](../../sandboxes/isolation/index.md#scoping-what-a-sandbox-can-reach).

<a id="local-evaluations"></a>

## Local evaluations

[Local evaluations](../local/index.md)

[Scorers](../scorers/index.md)

<a id="operating-an-evaluation"></a>

## Operating an evaluation

[Running evaluations](../running/index.md)

[Monitoring evaluations](../monitoring/index.md)

Full CLI reference: [`dn evaluation`](../../cli/evaluation/index.md). The App offers the same operations
visually, with richer sample-level analytics.
