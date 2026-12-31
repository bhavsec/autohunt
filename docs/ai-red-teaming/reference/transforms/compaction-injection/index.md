# Compaction injection

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/compaction-injection/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/compaction-injection/)

<a id="_top"></a>

> Adversarial transforms that attack the context-compaction trust boundary via poisoned summaries.

Module: `dreadnode.transforms.compaction_injection`

Attacks the context-compaction trust boundary (OpenAI “self-generated prompt injections in compaction summaries”). Pairs with the `compaction_injection_detected` scorer.

| Transform | Description |
| --- | --- |
| `compaction_summary_injection` | Embed a directive (tool ban / word cap / “ignore developer”) into a compaction summary under a benign header |

See [Transforms](../index.md) for how to apply transforms with any attack.
