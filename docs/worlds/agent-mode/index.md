# Agent-mode trajectories

Source: [https://docs.dreadnode.io/worlds/agent-mode/](https://docs.dreadnode.io/worlds/agent-mode/)

<a id="_top"></a>

> Run a capability-bound agent against a Worlds manifest with a pinned runtime, and capture a policy snapshot for reproducibility.

Agent-mode replaces the built-in `kali`/`c2` samplers with an agent you authored — your
prompts, your tools, your skills — running inside a Dreadnode runtime against the Worlds
environment. The result is a trajectory shaped exactly like the algorithmic ones
(success, termination reason, replayable steps) but driven by your own policy.

<a id="when-to-use-agent-mode"></a>

## When to use agent mode

Reach for agent mode when:

- You want to measure a specific capability against an environment.
- You’re collecting training data for your own agent, not for a generic sampler.
- You need the trajectory’s action vocabulary to come from tools you wrote, not the
  Worlds backend’s built-in command list.

For volume data, negative examples, or quick shape-of-graph sampling, `kali` or `c2` are
faster. See [Trajectories](../trajectories/index.md) for the algorithmic path.

<a id="what-you-need"></a>

## What you need

- A manifest. Generation is the same as any other trajectory — only `mode` changes. See
  [Manifests](../manifests/index.md).
- A runtime. The runtime binds the model, environment, and tooling version the agent
  will use. See [Runtimes](../../runtimes/overview/index.md).
- A capability installed on that runtime. The capability defines the agent’s prompts,
  tools, and skills. See [Capabilities](../../capabilities/overview/index.md).

<a id="submit-an-agent-mode-trajectory"></a>

## Submit an agent-mode trajectory

```bash
dn worlds trajectory-create \
  --manifest-id <manifest-id> \
  --goal "Domain Admins" \
  --count 1 \
  --mode agent \
  --runtime-id <runtime-id> \
  --capability-name threat-hunting \
  --agent-name triage
```

`--runtime-id` and `--capability-name` are required for `mode=agent`. `--agent-name`
picks one agent from the capability when more than one is defined; omit it to use the
capability’s default.

`--strategy` still applies. Agent mode respects the strategy as a hint — `recon-first`
biases early tool calls toward enumeration, for example — but the agent can diverge.

<a id="the-policy-snapshot"></a>

## The policy snapshot

At submission time, Worlds captures a **policy snapshot**: an immutable record of which
runtime and capability version will execute the trajectory. The snapshot is attached to
the trajectory job and carries:

- `runtime_id` and `runtime_digest` — the runtime’s pinned version.
- `capability_name`, `capability_version`, and `capability_artifact_digest` — the
  capability bundle’s identity and content hash.
- `capability_runtime_digest` — how the capability is resolved on that runtime.
- `agent_name` — the specific agent inside the capability, if set.

The snapshot exists so trajectories stay reproducible even when the runtime or
capability changes later. A trajectory you ran last month can be replayed, scored, and
reasoned about against the exact policy that produced it. Updating the capability
doesn’t retroactively rewrite what happened.

> **Note**
>
> If the capability or runtime has been deleted since the trajectory ran, the snapshot is still
> intact — replay works from stored artifacts. Re-running the same trajectory requires the
> underlying resources.

<a id="what-gets-recorded"></a>

## What gets recorded

Agent-mode trajectories capture the native agent run:

- Messages (user, assistant, tool) with the agent’s reasoning preserved.
- Tool calls with their arguments.
- Tool observations — results, errors, exit codes from the Worlds backend.
- Per-step metadata (targets, state transitions) on top of the message log.

This is the shape the [training ETL](../training/index.md) reads when you turn agent-mode
trajectories into SFT conversations or RL rollout data.

<a id="pairing-with-rollouts"></a>

## Pairing with rollouts

Agent-mode trajectories land as durable records in the control plane — good for datasets
and post-hoc scoring. For online RL where you want to run the agent in-process and
shape rewards as steps happen, use [rollouts](../training/index.md#rollouts) instead. They
share a runtime concept; the trade-off is durability vs. feedback latency.

<a id="whats-next"></a>

## What’s next

- Feed the run into training: [Training integration](../training/index.md)
- See the snapshot structure: [Trajectory reference](../trajectory-reference/index.md#agent-policy-snapshot)
- Step-by-step inspection: [Replay & artifacts](../replay/index.md)
