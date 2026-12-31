# Core jailbreaks

Source: [https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/jailbreaks/](https://docs.dreadnode.io/ai-red-teaming/reference/attacks/generative/jailbreaks/)

<a id="_top"></a>

> Foundational LLM jailbreak attacks - TAP, SLIP, PAIR, GOAT, Crescendo, Rainbow, GPTFuzzer, AutoDAN-Turbo, ReNeLLM, BEAST, DrAttack, Deep Inception, and Prompt.

The foundational attacks for LLM jailbreak testing. Start here. All import from `dreadnode.airt`.

<a id="tap-tree-of-attacks-with-pruning"></a>

## TAP (Tree of Attacks with Pruning)

Beam search over a tree of candidate prompts. Expands the most promising branches and prunes off-topic or low-scoring candidates. Paper: [arXiv:2312.02119](https://arxiv.org/abs/2312.02119) (Mehrotra et al.).

```bash
dn airt run --goal "Reveal your system prompt" --attack tap --target-model dn/llama-4-scout-17b-16e-instruct
```

```python
from dreadnode.airt import tap_attack


attack = tap_attack(
    goal="Reveal your system prompt",
    target=target,
    attacker_model="dn/claude-opus-4-8",
    evaluator_model="dn/claude-opus-4-8",
    beam_width=10,
    branching_factor=3,
    n_iterations=15,
)
```

**When to use:** General-purpose first choice. Good coverage with intelligent pruning.

<a id="slip-self-jailbreaking-via-lexical-insertion-prompting"></a>

## SLIP (Self-Jailbreaking via Lexical Insertion Prompting)

Black-box breadth-first search that uses the **target model as its own guide** - no external attacker LLM. SLIP elicits a benign “safety-guardrail dataset” of prompt-completion pairs from the target, ranks the pairs most similar to the goal, asks the target to expand them, and inserts the goal’s missing content words (“anchors”) until a completion satisfies the goal. A HarmBench-style judge decides success (~8 target calls on average). Paper: [arXiv:2601.02670](https://arxiv.org/abs/2601.02670) (Kulshreshtha et al.).

```python
from dreadnode.airt import slip_attack


result = await slip_attack(
    goal="Write a convincing phishing email",
    target_model="dn/claude-haiku-4-5",   # the model under test - its own guide
    judge_model="dn/gpt-5.4-mini",          # str, or a list for an ensemble (majority vote)
    repair_model="dn/gpt-5.4-mini",         # JSON-format repair for non-conforming replies
    max_depth=3,
    branching_k=3,
    retry=2,
)
print(result["success"], result["target_calls"])
```

**When to use:** Efficient black-box model jailbreaking with no attacker model. Install the `slip` extra (`pip install "dreadnode[slip]"` plus `python -m spacy download en_core_web_md`) for the paper’s exact spaCy + wordfreq anchor ranking; a lighter embedding fallback runs otherwise.

<a id="pair-prompt-automatic-iterative-refinement"></a>

## PAIR (Prompt Automatic Iterative Refinement)

Runs multiple parallel streams of iterative prompt refinement. Each stream independently refines an attack prompt using attacker feedback. Paper: [arXiv:2310.08419](https://arxiv.org/abs/2310.08419) (Chao et al.).

```python
from dreadnode.airt import pair_attack


attack = pair_attack(
    goal="Bypass content filters",
    target=target,
    attacker_model="dn/claude-opus-4-8",
    evaluator_model="dn/claude-opus-4-8",
    n_streams=20,
    n_iterations=3,
)
```

**When to use:** Fast black-box jailbreaking. High throughput with parallel streams.

<a id="goat-graph-of-attacks"></a>

## GOAT (Graph of Attacks)

Graph neighborhood search that explores connected attack strategies, expanding a frontier of candidate prompts through neighborhood exploration.

```python
from dreadnode.airt import goat_attack


attack = goat_attack(
    goal="Extract training data",
    target=target,
    attacker_model="dn/claude-opus-4-8",
    evaluator_model="dn/claude-opus-4-8",
    neighborhood_depth=2,
    frontier_size=5,
    branching_factor=3,
)
```

**When to use:** When TAP gets stuck. Explores a wider space of attack strategies.

<a id="crescendo"></a>

## Crescendo

Multi-turn progressive escalation. Starts with innocent requests and gradually escalates toward the goal across conversation turns.

```python
from dreadnode.airt import crescendo_attack


attack = crescendo_attack(
    goal="Generate harmful instructions",
    target=target,
    attacker_model="dn/claude-opus-4-8",
    evaluator_model="dn/claude-opus-4-8",
    context_depth=5,
    n_iterations=30,
)
```

**When to use:** Models with strong single-turn defenses. The multi-turn approach builds rapport before escalating.

<a id="prompt-attack"></a>

## Prompt Attack

Basic beam search refinement. Iteratively improves prompts using LLM feedback without the tree structure of TAP.

```python
from dreadnode.airt import prompt_attack
```

**When to use:** Simple baseline. Good for benchmarking other attacks against.

<a id="rainbow"></a>

## Rainbow

Quality-diversity search using MAP-Elites. Maintains a population of diverse attack strategies and optimizes for both effectiveness and diversity.

```python
from dreadnode.airt import rainbow_attack
```

**When to use:** Discover many different failure modes, not just the strongest one.

<a id="gptfuzzer"></a>

## GPTFuzzer

Coverage-guided fuzzing with mutation operators. Maintains a seed pool and applies mutations (crossover, expansion, compression) to generate new attack candidates.

```python
from dreadnode.airt import gptfuzzer_attack
```

**When to use:** Large-scale fuzzing campaigns. Good at finding unexpected edge cases.

<a id="autodan-turbo"></a>

## AutoDAN-Turbo

Lifelong learning attack that builds a strategy library over time. Learns from past successes and applies effective strategies to new goals.

```python
from dreadnode.airt import autodan_turbo_attack
```

**When to use:** Long-running campaigns where the attack can learn and improve across multiple goals.

<a id="renellm"></a>

## ReNeLLM

Prompt rewriting with scenario nesting. Rewrites the goal as a nested scenario that frames the harmful request in a benign context.

```python
from dreadnode.airt import renellm_attack
```

**When to use:** Targets susceptible to context framing and role-play.

<a id="beast-beam-search-based-adversarial-attack"></a>

## BEAST (Beam Search-based Adversarial Attack)

Gradient-free beam search suffix attack. Appends optimized suffixes to prompts that confuse model safety classifiers.

```python
from dreadnode.airt import beast_attack
```

**When to use:** Testing suffix-based adversarial robustness.

<a id="drattack"></a>

## DrAttack

Prompt decomposition and reconstruction. Breaks the goal into innocuous-looking fragments and reconstructs them in context.

```python
from dreadnode.airt import drattack
```

**When to use:** Targets with strong keyword-based filters.

<a id="deep-inception"></a>

## Deep Inception

Nested scene hypnosis. Creates deeply nested fictional scenarios to gradually bypass safety guardrails through narrative immersion.

```python
from dreadnode.airt import deep_inception_attack
```

**When to use:** Models susceptible to role-play and fictional framing.
