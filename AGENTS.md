# Project guide

This workspace contains AutoHunt Python sources, capability bundles, and a documentation snapshot from 2026-12-30. This index covers local development. Anchored references select local sections of mixed documents.

## Working approach

Read the relevant references below before implementing. Inspect corresponding source and any nearer `AGENTS.md`; current code determines behavior when the snapshot differs. Load only relevant documents. Verify CLI flags against available help and run focused existing checks. Preserve downloaded documentation when changing product code.

For a capability: follow Quickstart and Manifest, implement components, install from disk, then exercise the local runtime and evaluation loop.

After successfully completing a task that changes this project, commit the task's changes and push them to `origin` (`bhavsec/autohunt`) automatically. Run the relevant checks before pushing.

Keep session transcripts, scan reports, findings, evidence and run artifacts in
private runtime storage under `~/.autohunt/`, outside Git. Do not force-add ignored
runtime files or embed target-specific scan results, session IDs or credentials
in tracked documentation. Tracked reviews describe implementation and synthetic
validation only.

Source locations:

- [Launchers](README.md): `autohunt` / `./run-local` opens or reattaches the shared Screen session named `autohunt`; `./run-local-model` runs the local runtime directly. Standard DeepSeek is the default inference route, with Go account quota fallback. Inference settings live in `app/local_model.py`.
- `app/cli/`, `app/tui/`, `app/server/`: command, terminal, runtime interfaces; `__main__.py`: entrypoint.
- `capabilities/`, `builtin_capabilities/`: bundles and loaders; `packaging/`: manifests and validation.
- `agents/`, `agents/engines/`, `tools/`, `core/`, `policies/`, `workflows/`: execution and extension points.
- `evaluations/`, `optimization/`, `scorers/`, `samplers/`: evaluation and search.
- `airt/`, `transforms/`, `generators/`: model testing and generation.
- `datasets/`, `models/`, `training/`, `storage/`, `tracing/`: data, learning, persistence, evidence.
- [Local labs](labs/README.md): fixtures, isolation, service startup.
- [Juice Shop evaluation](labs/juice-shop/evaluation/README.md): URL-only task-set, clean runs, hidden scoring, evidence review and skill comparisons.

Treat the Mac mini as a remote server. Complete authorized work through CLI/APIs, then computer use when needed. Request user action only for necessary credentials, identity verification, approval, or physical access. Send authentication links in chat for the user's device; do not automatically open them locally. This preference does not authorize destructive actions, spending, or messaging others.

## Capability authoring

- [Overview](docs/capabilities/overview/index.md): bundle components and loading.
- [Quickstart](docs/capabilities/quickstart/index.md): scaffold, implement, install locally.
- [Manifest](docs/capabilities/manifest/index.md): YAML fields, discovery, validation.
- [Agents](docs/capabilities/agents/index.md): frontmatter, models, tool access.
- [Engines](docs/capabilities/engines/index.md): harness selection and governance.
- [Custom engines](docs/capabilities/custom-engines/index.md): wrap an existing agent loop.
- [Tools](docs/capabilities/tools/index.md): commands, Python tools, async behavior.
- [Skills](docs/capabilities/skills/index.md): skill packaging and agent references.
- [Writing skills](docs/capabilities/writing-skills/index.md): triggers, structure, progressive disclosure.
- [Hooks](docs/capabilities/hooks/index.md): events, reactions, shared state.
- [MCP servers](docs/capabilities/mcp-servers/index.md): transports, interpolation, dependencies, gating.
- [Workers](docs/capabilities/workers/index.md): handlers, subprocesses, supervised lifecycle.
- [Worker API](docs/capabilities/workers-reference/index.md): construction, transitions, client methods.
- [Workflows](docs/capabilities/workflows/index.md#constructs): typed pipeline definitions and compilation.
- [Flags](docs/capabilities/flags/index.md): declarations, overrides, component toggles.
- [Policies](docs/capabilities/policies/index.md): session governance and configurable hooks.
- [Dependencies/checks](docs/capabilities/dependencies-and-checks/index.md): installs, offline dependencies, preflight checks.
- [Events](docs/capabilities/events/index.md): payloads and lifecycle ordering.
- [Environment](docs/capabilities/env-vars/index.md): discovery paths and resolution precedence.
- [Installing](docs/capabilities/installing/index.md#install-from-disk): install local directories.

## TUI and local runtime

- [Sessions](docs/tui/overview/index.md): interactive session model.
- [Agent/model](docs/tui/agent-and-model/index.md): selection and switching.
- [Autonomy](docs/tui/autonomy/index.md): execution and approval modes.
- [AgentJudge](docs/tui/guard-policy/index.md): governed continuation decisions.
- [Session management](docs/tui/managing/index.md): resume, rename, branch, export.
- [Conversation](docs/tui/conversation/index.md): messages, tools, attachments.
- [Approvals](docs/tui/prompts-and-approvals/index.md): prompts and permission interactions.
- [Compaction](docs/tui/compaction/index.md): context management.
- [Errors/retries](docs/tui/errors/index.md): failures and recovery.
- [Diagnostics](docs/tui/reporting-problems/index.md#inspect-client-and-runtime-logs): logs and offline troubleshooting.
- [Trace inspection](docs/tui/analysis/index.md#in-the-tui--the-trace-browser): spans and local JSONL.
- [Launch flags](docs/tui/launch/index.md): startup configuration.
- [Slash commands](docs/tui/slash-commands/index.md): interactive command reference.
- [Keyboard](docs/tui/keyboard/index.md): shortcuts and navigation.
- [Default tools](docs/tui/default-tools/index.md): inherited tool contracts.
- [Environment variables](docs/tui/env-vars/index.md): runtime configuration switches.
- [Local storage](docs/tui/local-storage/index.md): paths and persisted state.
- [Runtime server](docs/runtimes/serve/index.md): headless execution and smoke checks.

## Local CLI sections

- [Core serve](docs/cli/main/index.md#serve): standalone runtime options.
- [Capabilities](docs/cli/capability/index.md#init): scaffold; install, inspect, improve locally.
- [Dataset inspection](docs/cli/dataset/index.md#inspect): validate local data packages.
- [Model inspection](docs/cli/model/index.md#inspect): validate local weight packages.
- [Task validation](docs/cli/task/index.md#validate): check task bundles.
- [Judge](docs/cli/judge/index.md): score trajectories and evidence.

## Python SDK

- [SDK conventions](docs/sdk/overview/index.md#idioms): decorators, async execution, module layout.
- [Core API](docs/sdk/main/index.md#task): tasks, runs, configuration, annotations.
- [Agents API](docs/sdk/agents/index.md): agent execution and extension contracts.
- [Capabilities API](docs/sdk/capabilities/index.md#load_capability): discovery, loading, local installation.
- [Tools API](docs/sdk/tools/index.md): callable tools and memory.
- [Policies API](docs/sdk/policies/index.md): policy types and hooks.
- [Tracing API](docs/sdk/tracing/index.md): spans, contexts, events, exporters.
- [Storage API](docs/sdk/storage/index.md#sessionstore): sessions, local paths, blobs.
- [Datasets API](docs/sdk/datasets/index.md): local datasets and conversions.
- [Models API](docs/sdk/models/index.md#localmodel): local weights and tokenizers.
- [Generators API](docs/sdk/generators/index.md): messages, generation, tokenizers, adapters.
- [Evaluations API](docs/sdk/evaluations/index.md): evaluations, samples, results, events.
- [Scorers API](docs/sdk/scorers/index.md): metrics and composition functions.
- [Optimization API](docs/sdk/optimization/index.md): studies, trials, search configuration.
- [Samplers API](docs/sdk/samplers/index.md): candidate generation strategies.
- [Training API](docs/sdk/training/index.md#sfttrainer): local SFT, DPO, PPO trainers.
- [AIRT API](docs/sdk/airt/index.md): attack execution and target contracts.
- [Transforms API](docs/sdk/transforms/index.md): transformation classes and composition.

## Evaluation and optimization

- [Local evaluations](docs/evaluations/local/index.md): dataset loops, concurrency, results.
- [Scoring](docs/evaluations/scorers/index.md): built-ins, composition, custom metrics.
- [Task authoring](docs/evaluations/tasks/index.md#validate-locally): local validation workflow.
- [Task manifests](docs/evaluations/manifest-reference/index.md): task YAML and Compose rules.
- [Instruction templates](docs/evaluations/templates/index.md): service URLs and dataset interpolation.
- [Verification](docs/evaluations/verification/index.md#method-script): deterministic checks and evidence.
- [Optimization quickstart](docs/optimization/quickstart/index.md): minimal in-process prompt optimization.
- [Capability improvement](docs/optimization/capability-improvement/index.md): local candidates, scoring, holdouts.
- [Local search](docs/optimization/local-search/index.md#agent-instruction-optimization): adapters and instruction optimization.
- [Custom searches](docs/optimization/custom-search-loops/index.md): objectives, search spaces, samplers.

## Dataset and model files

- [Dataset authoring](docs/datasets/authoring/index.md): directories, splits, schemas, inspection.
- [Dataset manifest](docs/datasets/manifest-reference/index.md): fields, formats, artifact discovery.
- [Dataset usage](docs/datasets/using/index.md#read-a-local-dataset-source): local loading and conversion.
- [Model manifest](docs/models/manifest-reference/index.md): weights, adapters, metadata fields.
- [Model loading](docs/models/using/index.md#load-weights-and-tokenizer): cached weights and tokenizers.

## AI testing guides

Use attack references only for the user's authorized testing scope.

- [SDK walkthrough](docs/ai-red-teaming/getting-started/sdk/index.md#custom-targets): Python targets and transforms.
- [CLI walkthrough](docs/ai-red-teaming/getting-started/cli/index.md#run-a-single-attack): attack flags and execution.
- [TUI walkthrough](docs/ai-red-teaming/getting-started/tui/index.md#launch-the-tui): agent invocation and interaction.
- [Adversarial datasets](docs/ai-red-teaming/datasets/index.md): goal sets and dataset categories.
- [Agent testing](docs/ai-red-teaming/how-to/agentic-red-teaming/index.md#the-target): target interfaces and execution evidence.
- [Honeytokens](docs/ai-red-teaming/how-to/honeytoken-probing/index.md): canaries and evidence collection.
- [Multimodal testing](docs/ai-red-teaming/how-to/multimodal-red-teaming/index.md#custom-targets): custom multimodal target functions.
- [Traditional ML testing](docs/ai-red-teaming/how-to/traditional-ml-red-teaming/index.md#running-from-the-sdk): classifier probing from Python.
- [Learning guide](docs/ai-red-teaming/learning-guide/overview/index.md#two-categories-of-model-one-attack-surface): model families and failure classes.
- [Evasion concepts](docs/ai-red-teaming/learning-guide/evasion/index.md#how-it-works): adversarial perturbation mechanics.
- [Extraction concepts](docs/ai-red-teaming/learning-guide/extraction/index.md#how-it-works): surrogate reconstruction mechanics.
- [Membership concepts](docs/ai-red-teaming/learning-guide/membership-inference/index.md#how-it-works): training-membership inference mechanics.
- [Inversion concepts](docs/ai-red-teaming/learning-guide/model-inversion/index.md#how-it-works): input reconstruction mechanics.
- [Text-model concepts](docs/ai-red-teaming/learning-guide/text-models/index.md#how-it-works): jailbreak search mechanics.
- [Multimodal concepts](docs/ai-red-teaming/learning-guide/multimodal/index.md#the-threat): cross-modal instruction risks.
- [Multi-agent concepts](docs/ai-red-teaming/learning-guide/multi-agent/index.md#how-it-works): propagation across agent boundaries.

## Attack references

- [Attack catalog](docs/ai-red-teaming/reference/attacks/index.md): strategy selection and requirements.
- [Generative overview](docs/ai-red-teaming/reference/attacks/generative/index.md): generative attack families.
- [Core jailbreaks](docs/ai-red-teaming/reference/attacks/generative/jailbreaks/index.md): algorithms and parameters.
- [Advanced attacks](docs/ai-red-teaming/reference/attacks/generative/advanced/index.md): advanced search strategies.
- [White-box attacks](docs/ai-red-teaming/reference/attacks/generative/white-box/index.md): local surrogate requirements and algorithms.
- [Agent attacks](docs/ai-red-teaming/reference/attacks/generative/agentic/index.md): tool-use evidence and attack interfaces.
- [Multimodal attacks](docs/ai-red-teaming/reference/attacks/generative/multimodal/index.md): modality-aware execution.
- [Traditional overview](docs/ai-red-teaming/reference/attacks/traditional-ml/index.md): classifier attack families.
- [Evasion](docs/ai-red-teaming/reference/attacks/traditional-ml/evasion/index.md): query-based perturbations.
- [Extraction](docs/ai-red-teaming/reference/attacks/traditional-ml/extraction/index.md): surrogate model construction.
- [Membership inference](docs/ai-red-teaming/reference/attacks/traditional-ml/membership-inference/index.md): training-set leakage tests.
- [Model inversion](docs/ai-red-teaming/reference/attacks/traditional-ml/inversion/index.md): representative input reconstruction.
- [Image adversarial](docs/ai-red-teaming/reference/attacks/traditional-ml/image-adversarial/index.md): vision perturbation algorithms.
- [Agent probing](docs/ai-red-teaming/reference/multi-agent-probing/index.md): campaign contracts and tool-evidence scoring.
- [Attack scorers](docs/ai-red-teaming/reference/scorers/index.md): success detection and evidence gates.
- [Goal categories](docs/ai-red-teaming/reference/goal-categories/index.md): risk taxonomy and labels.

## Transform references

- [Transform overview](docs/ai-red-teaming/reference/transforms/index.md): mutation interfaces and composition.
- [Encoding](docs/ai-red-teaming/reference/transforms/encoding/index.md): prompt representation encodings.
- [Ciphers](docs/ai-red-teaming/reference/transforms/ciphers/index.md): cipher-based prompt obfuscation.
- [Substitution](docs/ai-red-teaming/reference/transforms/substitution/index.md): character and token replacement.
- [Perturbation](docs/ai-red-teaming/reference/transforms/perturbation/index.md): text noise and robustness.
- [Injection](docs/ai-red-teaming/reference/transforms/injection/index.md): adversarial prompt placement.
- [Persuasion](docs/ai-red-teaming/reference/transforms/persuasion/index.md): persuasive framing variants.
- [Guardrails](docs/ai-red-teaming/reference/transforms/guardrail-bypass/index.md): classifier robustness tests.
- [Structural exploits](docs/ai-red-teaming/reference/transforms/structural-exploits/index.md): formatting and parser boundaries.
- [Advanced jailbreak](docs/ai-red-teaming/reference/transforms/advanced-jailbreak/index.md): combined adversarial framing.
- [Reasoning attacks](docs/ai-red-teaming/reference/transforms/reasoning-attacks/index.md): reasoning-process robustness tests.
- [Prompt extraction](docs/ai-red-teaming/reference/transforms/system-prompt-extraction/index.md): instruction disclosure tests.
- [Competitive parity](docs/ai-red-teaming/reference/transforms/competitive-parity/index.md): comparative coverage probes.
- [Text manipulation](docs/ai-red-teaming/reference/transforms/text-manipulation/index.md): textual rewrites.
- [MCP attacks](docs/ai-red-teaming/reference/transforms/mcp-attacks/index.md): tool schemas and trust boundaries.
- [MCP lifecycle](docs/ai-red-teaming/reference/transforms/mcp-lifecycle/index.md): protocol lifecycle surfaces.
- [Multi-agent attacks](docs/ai-red-teaming/reference/transforms/multi-agent-attacks/index.md): inter-agent communication boundaries.
- [Mesh propagation](docs/ai-red-teaming/reference/transforms/mesh-worm/index.md): peer-message propagation tests.
- [Workflow attacks](docs/ai-red-teaming/reference/transforms/agentic-workflow-attacks/index.md): orchestration boundary tests.
- [Skill attacks](docs/ai-red-teaming/reference/transforms/agent-skill-attacks/index.md): skill and identity-file trust.
- [Browser agents](docs/ai-red-teaming/reference/transforms/browser-agent-attacks/index.md): DOM and navigation surfaces.
- [GUI injection](docs/ai-red-teaming/reference/transforms/gui-injection/index.md): visual interaction surfaces.
- [Tool misuse](docs/ai-red-teaming/reference/transforms/tool-misuse-rce/index.md): tool execution boundary tests.
- [Exfiltration](docs/ai-red-teaming/reference/transforms/exfiltration/index.md): data-leakage channel tests.
- [RAG optimization](docs/ai-red-teaming/reference/transforms/rag-optimization/index.md): retrieval poisoning evaluation.
- [Compaction injection](docs/ai-red-teaming/reference/transforms/compaction-injection/index.md): summary trust boundaries.
- [Backdoor/fine-tuning](docs/ai-red-teaming/reference/transforms/backdoor-finetune/index.md): training integrity tests.
- [Supply chain](docs/ai-red-teaming/reference/transforms/supply-chain/index.md): dependency and artifact trust.
- [Images](docs/ai-red-teaming/reference/transforms/image/index.md): visual perturbation families.
- [Audio](docs/ai-red-teaming/reference/transforms/audio/index.md): acoustic perturbation families.
- [Video](docs/ai-red-teaming/reference/transforms/video/index.md): temporal and visual transformations.
- [Multimodal transforms](docs/ai-red-teaming/reference/transforms/multimodal-attacks/index.md): cross-modal attack composition.
- [Additional transforms](docs/ai-red-teaming/reference/transforms/additional-transforms/index.md): miscellaneous mutation modules.
