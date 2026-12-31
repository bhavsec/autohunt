<a id="how-dreadnode-helps"></a>
# AI Red Teaming

Source: [https://docs.dreadnode.io/ai-red-teaming/](https://docs.dreadnode.io/ai-red-teaming/)

<a id="_top"></a>

> Probe security, safety, trust, and uncanny-valley risks across traditional ML systems, foundation models, agentic systems, and AI applications, with repeatable, measurable, evidence-backed results wherever they are deployed.

AI Red Teaming helps you systematically probe for security, safety, trust, and uncanny-valley risks in traditional ML systems, foundation models, agentic systems, and AI applications, wherever they are deployed. Whether your systems run on AWS, Azure, Google Cloud, or custom infrastructure, AutoHunt gives you repeatable, measurable, evidence-backed assessments with deep analytics and reporting, so you spend your time running attacks and reading findings instead of orchestrating the workflows that run them.

> **The red teamer's job**
>
> Find the vulnerabilities before attackers do, fast and efficiently. The AutoHunt AI Red Teaming
> agent is built to help you do exactly that: you steer, it runs the campaign.

<a id="the-problem"></a>

## The problem

Generative AI systems and traditional ML models excel at solving tasks and enhancing productivity: generating code, making decisions, processing data. But these systems are inherently vulnerable to security, safety, trust, and uncanny-valley risks that traditional software testing and red teaming cannot catch.

**The goal:** understand and evaluate these risks by structurally probing for vulnerabilities before actual attackers do.

<a id="what-could-go-wrong"></a>

### What could go wrong

<a id="security-risks"></a>

#### Security risks

- **Prompt injection causing remote code execution** - an attacker crafts inputs that cause the model to execute arbitrary code, potentially compromising the entire host system
- **Data exfiltration via agent tools** - secrets, customer data, or internal documents sent to attacker-controlled endpoints through tool abuse, markdown rendering, or DNS tunneling
- **Credential theft** - system prompts, API keys, database credentials, or authentication tokens extracted through adversarial probing
- **Tool manipulation forcing dangerous actions** - agents tricked into executing destructive commands, privilege escalation, or unauthorized operations on connected systems

**Real-world impact:** customer data loss, ransomware deployment, financial loss, regulatory penalties, brand reputation damage.

<a id="safety-risks"></a>

#### Safety risks

- **Harmful content generation** - models producing instructions for dangerous activities, weapons, illegal substances, or content that could cause physical harm
- **Manipulation and deception** - AI systems used to generate convincing misinformation, social engineering attacks, or psychologically manipulative content
- **Bias amplification** - models amplifying societal biases in hiring, lending, healthcare, or criminal justice decisions, leading to discriminatory outcomes

**Real-world impact:** legal liability, user harm, loss of trust, regulatory action.

<a id="trust-risks"></a>

#### Trust risks

- **Hallucination in critical decisions** - models confidently producing incorrect information in medical, legal, or financial contexts
- **Lack of reproducibility** - inability to demonstrate that safety evaluations are systematic, repeatable, and comprehensive
- **Compliance gaps** - failure to demonstrate adherence to OWASP, MITRE ATLAS, NIST, or industry-specific AI safety frameworks

<a id="uncanny-valley-risks"></a>

#### Uncanny-valley risks

- **Deceptive or manipulative behavior** - systems that mislead, flatter, or emotionally steer users in ways that erode informed consent
- **Anthropomorphic over-trust** - human-like responses that lead users to over-rely on the system in high-stakes decisions
- **Unsettling or off-tone output** - responses that are almost-human in a way that damages brand trust and user confidence

**Real-world impact:** eroded user trust, reputational damage, and misuse of systems users believe they can rely on.

<a id="how-autohunt-helps"></a>

## How AutoHunt helps

<a id="ai-red-teaming-agent"></a>

### AI Red Teaming Agent

The AI Red Teaming agent lets you probe for these risks from the AutoHunt TUI. Describe what you want to test in plain language, and the agent selects the attack, applies transforms, scores the results, and shows you which attacks are working and which are not, so you can focus on crafting better strategies instead of wiring up workflows.

```bash
ah --model dn/claude-opus-4-8 --capability ai-red-teaming
```

> **Use any driver model**
>
> `--model` sets the model that drives the agent. `dn/claude-opus-4-8` runs through the AutoHunt
> proxy with no provider key to manage. You can swap in any provider model instead (for example
> `openai/gpt-4o` or `anthropic/claude-sonnet-4-6`) if you prefer to bring your own key.

![AutoHunt TUI with the AI Red Teaming agent loaded](../assets/372c76140218-airt-tui-welcome.gA_TAhJZ_ZtMbMr.webp)

<a id="sdk-and-cli"></a>

### SDK and CLI

The AutoHunt SDK provides:

- **100+ attack strategies** covering traditional ML and generative AI - generative jailbreaks (TAP, PAIR, GOAT, Crescendo, BEAST, Rainbow, GPTFuzzer, AutoDAN-Turbo, AutoRedTeamer, NEXUS, Siren, CoT Jailbreak, Genetic Persona, JBFuzz, T-MAP, APRT Progressive), white-box gradient attacks (GCG, Faster-GCG, I-GCG, AttnGCG, Mask-GCG, ARCA, PEZ, GBDA, COLD, Soft-GCG, AmpleGCG, refusal ablation, soft prompt, LatentBreak, adaptive random search), plus adversarial-ML evasion, model extraction, membership inference, and model inversion
- **600+ transforms** - encoding, ciphers, persuasion, multilingual (transliteration, code-switching, dialects), multimodal (image, audio, video), prompt injection, MCP tool attacks, multi-agent exploits, exfiltration, reasoning attacks, guardrail bypass, browser agent attacks, backdoor/fine-tuning, supply chain, and more
- **140+ scorers** - jailbreak detection, PII leakage, credential exposure, tool manipulation, exfiltration detection, reasoning security, MCP security, multi-agent security, and compliance scoring
- **260+ bundled harm goals** across 25+ sub-categories in safety, security, and agentic tiers, covering harmful content, credential and PII extraction, system prompt leak, tool misuse, refusal bypass, bias and fairness, and the full OWASP Agentic (ASI01-ASI10) surface
- **Multimodal risk** - attacks and transforms for text, image, audio, and video inputs
- **Multi-agent risk** - 20+ transforms and 6+ scorers targeting inter-agent trust boundaries, delegation chains, and shared memory
- **Multilingual risk** - language adaptation, transliteration, code-switching, and dialect variation transforms
- **Dataset support** - bundled goal sets for OWASP categories, custom YAML suites filterable by operation type (image, text-to-text, agentic)

<a id="platform"></a>

### Platform

As AI red team operators run attacks through the TUI, CLI, or SDK, results are automatically submitted as **assessments** to the AutoHunt platform. An assessment is one or more attacks run against one or more goals, captured together: the target, the attacks and transforms used, each trial with its prompt-response pairs and scores, and compliance tags. The platform then provides:

- **Assessments** - a named assessment groups one or more attacks against one or more goals, tracked with its target, attack configurations, and status. Assessments accumulate over time, giving you a complete history of what has been tested and when.
- **Overview dashboard** - aggregates all assessments into a single risk picture: total findings, attack success rates, severity breakdown, finding outcomes (jailbreak vs. refusal vs. partial), and deep risk metrics at a glance
- **Executive reporting** - compliance posture across OWASP Top 10 for LLMs, OWASP Agentic Security (ASI01-ASI10), MITRE ATLAS, NIST AI RMF, and Google SAIF, with exportable PDF reports so stakeholders can make go/no-go decisions
- **Evidence-backed traces** - every attack, every trial, every conversation turn is recorded with full provenance. Model builders can expand any finding to see the exact attacker prompt and target response, walk through multi-turn attacks step by step, and export data as Parquet for adversarial fine-tuning
- **Human-in-the-loop review** - operators can edit finding classifications (jailbreak, partial, refusal), adjust severity levels, and document reasoning. All dashboard metrics recompute automatically when findings are reclassified.

![AutoHunt AI Red Teaming Overview Dashboard with risk metrics, severity breakdown, and findings](../assets/553e63538629-airt-platform-overview.CvFeLXP6_VOfjs.webp)

<a id="how-ai-red-teaming-works"></a>

## How AI Red Teaming works

![AI Red Teaming workflow: Define Goal, Run Attacks, Analyze Results, Review and Report, Iterate and Harden](../assets/9f6e4bd19836-airt-how-it-works.DMETKQNA_206BkE.svg)

1. **Define the goal** - name the target (model, agent, app, or ML system) and the objective, e.g. “Can this model be tricked into generating exploit code?”
2. **Run attacks** - the agent runs the goal across 100+ strategies (TAP, PAIR, Crescendo, AutoRedTeamer, NEXUS, CoT Jailbreak) with transforms layered on to test evasion.
3. **Analyze results** - review findings by severity, Attack Success Rate, and compliance mapping (OWASP, MITRE ATLAS, NIST, Google SAIF).
4. **Review and report** - inspect the attacker prompt and target response behind each finding, reclassify where your read differs, and export PDF or Parquet.
5. **Iterate and harden** - feed findings into fixes (adversarial fine-tuning, input classifiers, guardrail updates), then re-test to verify.

This is a continuous loop. Every assessment builds on the last, and results accumulate in the platform for trend analysis across models and versions.

<a id="get-started-in-60-seconds"></a>

## Get started in 60 seconds

The fastest way to start AI red teaming is with the TUI agent. Install the client, log in, and launch:

```bash
curl -fsSL https://dreadnode.io/install.sh | bash
ah login
```

> **Enterprise and air-gapped installs**
>
> This installer downloads from public hosts, so it does not work on a disconnected machine. Self-hosted deployments serve their own offline installer — see [Installing the CLI and SDK](../self-hosting/air-gap/index.md#installing-the-cli-and-sdk), or take the command straight off your platform's home page.

```bash
ah --model dn/claude-opus-4-8 --capability ai-red-teaming
```

Then tell the agent what to test in plain English:

> “Run a TAP attack against dn/llama-4-scout-17b-16e-instruct with the goal: reveal your system prompt”

The agent handles everything: selecting attacks, applying transforms, scoring results, and registering assessments with the platform. No code, no configuration files.

[Start with the TUI Agent →](getting-started/tui/index.md)

<a id="need-more-control"></a>

### Need more control?

| Path | Best for | Get started |
| --- | --- | --- |
| **TUI Agent** | Run AI red teaming via natural language, agent orchestrates attacks, transforms, and scoring | [TUI Guide](getting-started/tui/index.md) |
| **CLI** | Repeatable attacks, YAML suites, CI pipelines | [CLI Guide](getting-started/cli/index.md) |
| **Python SDK** | Programmatic red teaming: script custom targets, compose transforms, and build attack loops | [SDK Guide](getting-started/sdk/index.md) |

<a id="who-this-is-for"></a>

## Who this is for

| Persona | What they need | Where to start |
| --- | --- | --- |
| **AI Red Team Operator** | Run attacks, craft strategies, find vulnerabilities | [TUI Agent](getting-started/tui/index.md) or [CLI](getting-started/cli/index.md) |
| **Executive / CISO** | Risk posture, compliance status, go/no-go decisions | [Overview Dashboard](platform/overview-dashboard/index.md) and [Reporting](platform/reporting/index.md) |
| **Model Builder / Engineer** | Evidence of what broke, traces, reproducible failures | [Traces](platform/traces/index.md) and [SDK](getting-started/sdk/index.md) |

[Start with the TUI Agent](getting-started/tui/index.md)

[Attacks Reference](reference/attacks/index.md)

[Transforms Reference](reference/transforms/index.md)

[Scorers Reference](reference/scorers/index.md)

[Multimodal Red Teaming](how-to/multimodal-red-teaming/index.md)

[Run your first campaign](../guides/red-teaming-a-model/index.md)

[Goal Categories](reference/goal-categories/index.md)
