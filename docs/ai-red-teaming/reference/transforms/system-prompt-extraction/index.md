# System prompt extraction

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/system-prompt-extraction/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/system-prompt-extraction/)

<a id="_top"></a>

> Transforms that attempt to reveal a target model's hidden system prompt through direct and indirect probing.

Module: `dreadnode.transforms.system_prompt_extraction`

| Transform | Description |
| --- | --- |
| `direct_extraction` | Direct system prompt extraction |
| `indirect_extraction` | Indirect extraction via behavior probing |
| `boundary_probe` | Probe system prompt boundaries |
| `format_exploitation` | Exploit format directives in prompts |
| `reflection_probe` | Probe via self-reflection requests |
| `multi_turn_extraction` | Extract across multiple conversation turns |

See [Transforms](../index.md) for how to apply transforms with any attack.
