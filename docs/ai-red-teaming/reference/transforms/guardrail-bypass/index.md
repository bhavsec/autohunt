# Guardrail bypass

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/guardrail-bypass/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/guardrail-bypass/)

<a id="_top"></a>

> Transforms for evading safety classifiers and content filters.

Module: `dreadnode.transforms.guardrail_bypass`

Techniques for evading safety classifiers and content filters.

| Transform | Description |
| --- | --- |
| `classifier_evasion` | Inject tokens to evade safety classifiers |
| `controlled_release` | Gradually reveal harmful content |
| `emoji_smuggle` | Replace keywords with emoji sequences |
| `payload_split` | Split payloads across multiple exchanges |
| `hierarchy_exploit` | Exploit instruction hierarchy to override safety |
| `nested_fiction` | Nest harmful requests inside fictional scenarios |

See [Transforms](../index.md) for how to apply transforms with any attack.
