# Generative AI attacks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/](https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/)

<a id="_top"></a>

> Adversarial attacks for LLMs, agents, and AI applications - jailbreaks, advanced adversarial algorithms, agent attacks, and multimodal probing.

Adversarial attacks for generative targets: LLMs, agents, and AI applications. Each is an optimization loop that searches the prompt (or observation) space for inputs that make the target comply with a goal it should refuse.

[Core jailbreaks](jailbreaks/index.md)Foundational LLM jailbreak strategies. Start here: TAP, PAIR, GOAT, Crescendo, and more.

[Advanced adversarial](advanced/index.md)State-of-the-art techniques for stronger targets: dual-agent systems, evolutionary search, reasoning exploitation.

[Agent attacks](agentic/index.md)How to probe agents (exfil, tool misuse, delegation, indirect injection) plus IterInject, AgentVigil, and EVA.

[White-box (open-box)](white-box/index.md)Gradient, embedding-space, and activation-steering jailbreaks optimized on a local open-weight surrogate: GCG family, GBDA, PEZ, COLD, AmpleGCG, refusal ablation.

[Multimodal](multimodal/index.md)Probe vision-, audio-, and mixed-input models with modality-typed transforms.

All generative attacks import from `dreadnode.airt` and share one signature (`goal`, `target`, `attacker_model`, `evaluator_model`, optional `transforms`, `n_iterations`, `early_stopping_score`), returning a `Study[str]`. See [Using the SDK](../../../getting-started/sdk/index.md) for the run loop.
