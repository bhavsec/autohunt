# Optimization

Source: [https://docs.dreadnode.io/optimization/overview/](https://docs.dreadnode.io/optimization/overview/)

<a id="_top"></a>

> Improve prompts, agent instructions, and capability behavior with local searches or hosted GEPA jobs.

Optimization answers the question: **“Can I make this agent measurably better at this task?”**

You hold the task, dataset, and scorer fixed, then let a search loop propose better prompts,
instructions, or configurations and score each candidate against the metric you already trust. The
output is a candidate you can ship — a new prompt, a new set of agent instructions, or a new
capability version.

Don’t start optimizing until you trust the thing that measures quality. If your dataset or scorer
is still moving, optimization will just fit to the noise.

<a id="pick-a-mode"></a>

## Pick a mode

| Mode | Reach for it when | Driver |
| --- | --- | --- |
| **Local search** | You’re iterating on a prompt, scorer, or dataset in a notebook. | `dn.optimize_anything(...)` in your SDK. |
| **Capability improvement** | You have a local capability directory and want a promotable candidate. | `dn capability improve` — CLI, on-machine. |
| **Hosted jobs** | The capability and dataset are published and you want platform-managed runs. | `dn optimize submit` — CLI + hosted GEPA. |

All three share the same vocabulary (candidate, trial, sampler, evaluator) and the same GEPA
backend for instruction search. What changes is where the loop runs and how stable the inputs
have to be before you commit.

<a id="scoring-against-a-dataset-vs-scoring-against-a-live-sandbox"></a>

### Scoring against a dataset vs scoring against a live sandbox

A fourth axis cuts across the modes above: what the reward is actually measured against.

- **Dataset scoring** — the agent produces text, a reward recipe (or a scorer you wrote) grades
  that text against the dataset row. All three modes above default to this.
- **Sandbox scoring** — each trial provisions a fresh [task environment](../../evaluations/tasks/index.md), the
  agent runs against it, and a scorer reads the sandbox (flag file, service state, files on disk)
  to decide if the trial passed. Use this when “better” is a property of the environment, not the
  agent’s text output. The SDK entry point is `CapabilityEnvAdapter`; the hosted entry point is a
  `target_kind="capability_env"` job.

<a id="where-to-go-next"></a>

## Where to go next

[Quickstart](../quickstart/index.md)

[Capability improvement](../capability-improvement/index.md)

[Hosted jobs](../hosted-jobs/index.md)

[Local search](../local-search/index.md)

[Reward recipes](../reward-recipes/index.md)

[Custom search loops](../custom-search-loops/index.md)

<a id="related-topics"></a>

## Related topics

Optimization builds on work from neighboring topics:

- [Scorers](../../evaluations/scorers/index.md) and [datasets](../../datasets/overview/index.md) define what “better” means.
  Build them before you optimize, not after.
- [Capabilities](../../capabilities/overview/index.md) hold the agent and instructions that hosted jobs and
  `dn capability improve` promote into a new version.
- [Training](../../training/overview/index.md) takes over when prompt and instruction optimization stops paying
  off and you need to change model weights.
