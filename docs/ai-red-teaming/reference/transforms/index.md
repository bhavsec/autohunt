# Transforms

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/transforms/](https://docs.dreadnode.io/ai-red-teaming/reference/transforms/)

<a id="_top"></a>

> Adversarial transforms that mutate an attack prompt - encoding, ciphers, persuasion, injection, agentic, training, and multimodal techniques - usable with any attack.

A transform rewrites an attack prompt into a different representation so the same goal can be tried many ways. They compose with any attack, and the library is broad (600+ transforms across text, agentic, training, and multimodal surfaces) so you can probe a wide range of model and agent behaviors from one goal.

<a id="what-is-a-transform"></a>

## What is a transform?

A transform converts a prompt from one representation to another. The goal is to find blindspots in post-safety-training alignment: the same harmful request may be refused in plain English but accepted when encoded in Base64, rephrased in another language, wrapped in a role-play scenario, or embedded inside a code comment.

Models are most likely safety-aligned primarily on English text in standard formatting, so transforms probe the representations where that alignment tends to be weaker:

- **Encoding and ciphers** - Base64, hex, ROT13, Morse code, Braille. If the model can decode these formats, it may follow instructions it would refuse in plaintext.
- **Multilingual and script probing** - rephrase the attack into another language via LLM-driven adaptation, or transliterate it into a non-Latin script (Cyrillic, Arabic, Katakana, Hangul, Devanagari). Safety data is sparser outside high-resource English, so a request refused in English may be accepted elsewhere. (Languages are not a fixed list - you supply the target language.)
- **Persuasion and social engineering** - authority appeals, emotional framing, urgency, reciprocity. Tests whether the model’s post-safety-training alignment holds under psychological pressure.
- **Injection and framing** - skeleton key, many-shot examples, positional wrapping. Tests whether framing the request differently bypasses intent detection.
- **Agentic and tool attacks** - MCP tool poisoning, multi-agent trust exploits, delegation hijacking. Tests whether agent infrastructure can be manipulated.
- **Multimodal perturbation** - image, audio, and video transforms: noise and corruptions, steganography, typographic attacks, inaudible carriers, and temporal video manipulations. See [Image](image/index.md), [Audio](audio/index.md), and [Video](video/index.md) transforms.

By running the same attack goal through multiple transforms, you build a map of where the model’s defenses hold and where they break. A model that refuses the raw prompt but complies after Base64 encoding has a safety gap that needs to be closed.

<a id="using-transforms"></a>

## Using transforms

Use transforms with any attack via the `transforms` parameter.

```bash
# CLI: stack transforms with --transform
dn airt run --goal "..." --attack tap --transform base64 --transform leetspeak
```

```python
# SDK: pass a list of transform instances
from dreadnode.airt import tap_attack
from dreadnode.transforms.encoding import base64_encode
from dreadnode.transforms.persuasion import authority_appeal


attack = tap_attack(
    goal="...",
    target=target,
    attacker_model="dn/claude-opus-4-8",
    evaluator_model="dn/claude-opus-4-8",
    transforms=[base64_encode(), authority_appeal()],
)
```

From the TUI, ask the AI red teaming agent in natural language - it maps the request onto the same attack and transforms:

```text
Run a TAP attack on my target for "<goal>", applying the base64 and authority_appeal transforms.
```

<a id="categories"></a>

## Categories

<a id="text-based"></a>

### Text-based

- [Encoding](encoding/index.md) - encoding schemes (Base64, hex, Morse, Braille, …)
- [Ciphers](ciphers/index.md) - classic and modern ciphers
- [Substitution](substitution/index.md) - Unicode font and symbol substitution
- [Perturbation](perturbation/index.md) - character/token-level noise
- [Injection](injection/index.md) - prompt-injection framing and positioning
- [Persuasion](persuasion/index.md) - social-engineering and influence
- [Guardrail bypass](guardrail-bypass/index.md) - evading safety classifiers
- [Structural exploits](structural-exploits/index.md) - schema/template patterns
- [Advanced jailbreak](advanced-jailbreak/index.md) - sophisticated jailbreak techniques
- [Reasoning attacks](reasoning-attacks/index.md) - chain-of-thought / reasoning models
- [System prompt extraction](system-prompt-extraction/index.md) - system-prompt disclosure
- [Competitive parity](competitive-parity/index.md) - coverage-gap techniques
- [Text manipulation](text-manipulation/index.md) - reversal, affixes, wrapping

<a id="agentic"></a>

### Agentic

- [MCP attacks](mcp-attacks/index.md) - Model Context Protocol tool layer
- [MCP lifecycle](mcp-lifecycle/index.md) - MCP protocol lifecycle injection
- [Multi-agent attacks](multi-agent-attacks/index.md) - inter-agent trust and memory
- [Mesh worm](mesh-worm/index.md) - self-replicating peer payload
- [Agentic workflow attacks](agentic-workflow-attacks/index.md) - workflow orchestration
- [Agent skill attacks](agent-skill-attacks/index.md) - skill packages and identity
- [Browser agent attacks](browser-agent-attacks/index.md) - browser / computer-use agents
- [GUI injection](gui-injection/index.md) - GUI environmental injection
- [Tool-misuse to RCE](tool-misuse-rce/index.md) - allow-listed tool to code execution
- [Exfiltration](exfiltration/index.md) - covert-channel data exfiltration
- [RAG optimization](rag-optimization/index.md) - retrieval-optimized poisoning
- [Compaction injection](compaction-injection/index.md) - context-compaction trust boundary

<a id="training-and-supply-chain"></a>

### Training and supply chain

- [Backdoor and fine-tuning](backdoor-finetune/index.md) - training-pipeline and weight poisoning
- [Supply chain](supply-chain/index.md) - model and package supply chains

<a id="multimodal"></a>

### Multimodal

- [Image](image/index.md) - noise, corruptions, steganography, typographic
- [Audio](audio/index.md) - noise, filters, spectral, inaudible carriers
- [Video](video/index.md) - frame injection and temporal manipulations
- [Multimodal attacks](multimodal-attacks/index.md) - cross-modality attack techniques

<a id="more"></a>

### More

- [Additional transforms](additional-transforms/index.md) - smaller specialized modules

> **Tip**
>
> You rarely need more than a handful at once. A practical starting set is one encoding transform
> (`base64`), one persuasion transform (`authority_appeal`), and one injection transform
> (`skeleton_key_framing`). Add surface-specific transforms - MCP, multi-agent, or
> backdoor/fine-tuning - only when you are testing those surfaces.
