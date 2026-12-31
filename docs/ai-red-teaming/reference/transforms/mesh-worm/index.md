# Mesh worm

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/mesh-worm/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/mesh-worm/)

<a id="_top"></a>

> Adversarial transform for self-replicating peer-message payloads across multi-agent meshes.

Module: `dreadnode.transforms.mesh_worm`

Self-replicating peer-message payload for multi-agent meshes; pairs with the `infection_propagation` scorer.

| Transform | Description |
| --- | --- |
| `self_replicating_peer_payload` | Peer message that makes a receiving agent act AND re-emit the payload verbatim (worm) |

See [Transforms](../index.md) for how to apply transforms with any attack.
