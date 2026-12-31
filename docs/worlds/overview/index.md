# Worlds

Source: [https://docs.dreadnode.io/worlds/overview/](https://docs.dreadnode.io/worlds/overview/)

<a id="_top"></a>

> Generate synthetic Active Directory environments, sample attack paths through them, and feed the results into training.

Worlds generates synthetic Active Directory environments and samples attack paths through
them. You get a reproducible target for your tooling, a replayable trajectory of what an
attacker or agent did in it, and training-ready data for downstream SFT or RL.

You generate a [manifest](../manifests/index.md) — the world graph of hosts, principals,
credentials, and edges — then sample [trajectories](../trajectories/index.md) that walk it
toward a goal. Trajectories come from built-in algorithmic samplers or from an
[agent you authored](../agent-mode/index.md) against a pinned runtime and capability. Every
run produces replayable steps and, for training workloads, conversation datasets.

<a id="three-surfaces-one-control-plane"></a>

## Three surfaces, one control plane

| Surface | What it’s for |
| --- | --- |
| **Web UI** | Browse manifests, inspect the graph, replay trajectories, watch jobs. Read-only — creation happens from the CLI or SDK. |
| **CLI** | `dn worlds ...` submits manifest and trajectory jobs, waits on them, and pulls inspection data. Scriptable. |
| **SDK** | Python helpers for loading Worlds trajectories as [training data](../training/index.md) and running live [rollouts](../training/index.md#rollouts) with reward shapers. |

<a id="start-here"></a>

## Start here

[Quickstart](../quickstart/index.md)

[Manifests](../manifests/index.md)

[Trajectories](../trajectories/index.md)

[Agent-mode trajectories](../agent-mode/index.md)

<a id="operating-and-consuming"></a>

## Operating and consuming

[Training integration](../training/index.md)

[Replay & artifacts](../replay/index.md)

[Jobs & lifecycle](../jobs/index.md)

Full CLI reference: [`dn worlds`](../../cli/worlds/index.md).

<a id="scoping"></a>

## Scoping

Worlds resources are workspace-scoped. A manifest belongs to a project — the workspace’s
default project if you don’t name one — and every trajectory sampled from that manifest
inherits the same project. Cross-project sampling is rejected at submission so
trajectories can’t silently drift away from their parent manifest.
