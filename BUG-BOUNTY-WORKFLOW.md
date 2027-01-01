# One end-to-end bug bounty workflow

This is the integration blueprint for the code in this checkout, reviewed on
2027-01-01 against commit e5d9556. The inventory contains **29 unique capability
bundles, 143 skills, 42 agent definitions, 30 MCP server declarations and four
worker declarations**. Two agent definitions are AI reference catalogs, rather
than specialist operators. The web-security bundle contains 77 skills; its
manifest description's larger playbook count is not the count found on disk.
These are source counts, not a statement that every service is configured or
every path has passed a live assessment.

The specialist tooling is substantial. The missing part is the durable
coordinator that carries scope, identity, budgets, coverage and evidence through
the entire lifecycle. Selecting all capabilities does not create that
coordinator. Every bundle has a place below, but a web engagement should load
only the branches applicable to its approved assets and rules.

The [complete capability, agent, skill and MCP inventory](reviews/workflow-audit/CAPABILITY-INVENTORY.md)
accounts for every bundle. [Gaps.md](Gaps.md) remains the implementation queue.
This document specifies the combined behavior; it does not install or launch a
new workflow, modify the running TUI, or start target traffic.

## The single workflow

Keep **/programs** as the entry point, including its existing **Session plan**
tab. One normal TUI session is the parent of the research. Specialist work uses
ordinary child sessions linked to that parent, approved asset and stage. Reuse
the existing session IDs; do not introduce a second user-facing run identity or
a replacement HuntDeck dashboard.

The following graph describes the intended integration. Program preparation
already exists; the automatic transitions, durable queues and mandatory gates
still require implementation.

```mermaid
flowchart TD
    P["Human selects program and asset in /programs"] --> S["Saved policy, scope, limits and model"]
    S --> R["Preflight and session-owned resources"]
    R --> D["ASM discovery for approved broad scope"]
    R --> W["Direct web/API mapping for a selected application"]
    R --> B["Applicable source, package, mobile, binary or AI branch"]
    D --> Q["Normalize, deduplicate and check every discovered asset"]
    Q --> W
    Q --> B
    W --> A["Actors, objects, business operations and coverage matrix"]
    A --> T["Relevant web/API tests"]
    T --> F["Focused follow-up queue"]
    B --> F
    F --> C["Critic: plausibility and evidence prefilter"]
    C --> V["Live verifier with controls and demonstrated impact"]
    V --> I["Independent clean replay"]
    I --> J["Trajectory judge and final report triage"]
    J --> H["Exact-version human review and report bundle"]
    H --> U["Manual submission or explicitly approved write"]
    U --> O["HuntDeck report status, outcomes and follow-up inputs"]
    O --> L["Draft retests, analytics and reviewed learning"]
    L --> P
    C -->|needs evidence| F
    J -->|needs revision| F
```

### Stages and handoffs

| Stage | Reuse from the code | Required durable output and transition |
| --- | --- | --- |
| **1. Select and review** | HuntDeck board, HuntScore, programs, complete policy/scope, targets, changes and freshness; /programs picker. | Human-reviewed program and selected asset; saved source timestamps and snapshot digest. Already implemented for preparation. Program selection alone starts no tools. |
| **2. Preflight and allocate** | SessionStore, local session directory, Services & MCP, local tool checks, credential/browser/mail/OAST primitives. | Available capabilities, exact executable/backend paths, missing dependencies, selected model route, allowed test classes, rate/concurrency limits, and session-owned resource references. Required missing facilities block only dependent work; optional omissions stay visible. |
| **3. Discover the selected surface** | ASM scope-normalizer, discovery-operator, BBOT, graph tools, reconnaissance-planning, screenshot-triage; initial-recon for a single web app. | Assets with source evidence and technology/service observations. Broad recon is appropriate only when the selected asset and policy permit it. A narrow application does not need broad discovery first. |
| **4. Review and queue assets** | ASM lead-enricher, gadget-clusterer, final-reviewer; HuntDeck scope matching as supporting data. | Canonical asset queue, duplicates/relationships, scope decisions and priorities. Only approved queue entries become child sessions. Discovery is a lead, not an expansion of authorization. |
| **5. Map operations and actors** | web-security, initial-recon, agent-browser, HTTP client, auth-matrix-testing, GraphQL/gRPC skills, source mappers where code is available. | Business functions, operations, inputs, actor/role requirements, created objects and ownership; an operation × actor × applicable-test matrix. A sitemap alone is insufficient. |
| **6. Prepare application access** | CredentialStore, named browser profiles, AgentMail, phone-verification and TOTP helpers where already authorized/configured. | Attacker/victim/role references, signup/verification state, profile leases, object-creation requests and expected permissions. Separate identities and synthetic owned data allow meaningful access-control controls. |
| **7. Test applicable classes** | The 77 web-security skills, HTTP/browser/OAST tools, vulnerability references and applicable surface specialists. | Each matrix cell records tested, blocked, excluded or not-applicable, with evidence or a reason. Authentication, authorization, sessions, input handling, uploads, business logic and client/server boundaries are selected by the observed application. |
| **8. Pursue anomalies** | ASM enrichment/clustering, recursive-sast patterns, focused web skills, relevant HuntDeck disclosed records and source links. | A bounded follow-up queue with origin, hypothesis, disconfirming observation, next action, budget and blocker. Reprioritize on evidence; stop duplicate loops. Published vulnerability patterns seed hypotheses, not findings. |
| **9. Critic and live verification** | vuln-critic before exploit-verifier; vuln-assessment-methodology, assess_confidence and report-preflight. | Versioned verification receipt: scope, realistic attacker prerequisites, baseline/negative controls, reproducible trigger, demonstrated impact and execution-backed evidence. Skill prose and confidence numbers do not enforce this receipt today. |
| **10. Independent replay and judge** | ASM/source finding-validator patterns, TrajectoryOutcomeJudge and ProcessJudge. | Separate replay context with no discovery-only privilege; receipt linked to the exact finding/evidence version. Judge audits recorded actions/results against a rubric. A judge verdict cannot substitute for live replay. |
| **11. Final triage and human revision** | Existing final-reviewer agents and reporting guidance. | Eligible/ineligible/needs-work decision, justified severity/CWE, realistic prerequisites, checked attachments and exact-version operator review. Critic heuristics are advice, not universal eligibility rules; use the actual program policy and demonstrated impact. |
| **12. Package and submit** | Traces, exports, media/artifact tools, report templates and HackerOne connector. | Report, minimal reproducible PoC, redacted requests/results, attachment manifest and evidence hashes. Human submits manually by default. An approved API write must bind to the exact final version; no automatic submission from agent confidence. |
| **13. Monitor, retest and learn** | HuntDeck report metadata, changes, stale/needs-you signals, analytics/payments; local traces/token metrics; self-improvement proposals. | Session → finding → platform report links, outcome/severity/payment changes, bounded authorized retest tasks and draft replies. Human reviews every outgoing message and skill promotion. Preserve evidence; release owned temporary resources according to retention rules. |

An honest completion report includes tested coverage, remaining blockers,
excluded work and exhausted budgets. Zero findings does not mean full coverage;
an interrupted turn or accepted worker event is not a completed assessment.

## Where every capability fits

| Part of the workflow | Bundles to reuse | Boundary |
| --- | --- | --- |
| Program data and lifecycle | **huntdeck** | System of record for supported platform catalog/report data. Reuse its poller and dashboard. Its public bridge is read-only. |
| Reconnaissance and per-asset web/API work | **attack-surface-management**, **web-security** | ASM discovers/prioritizes; web-security maps and tests each approved application. The automatic asset-to-session handoff is missing today. |
| Verification and knowledge | **vuln-assessment-methodology**, **analysis-ledger**, **llm-wiki** | Methodology is reusable now. Ledger/Wiki local reads need an adapter; platform-dependent tools must not be represented as working local storage. |
| Available source code | **source-code-analysis-worker-template**, **analysis-ledger**, **github**, **gitlab**, **azure-devops** | Use the mapper plus relevant code/history/config specialists on an authorized repository/commit. Repository access and source disclosure do not by themselves authorize deployment testing. The worker is a reference template with documented recovery omissions. |
| Dependencies and supplied artifacts | **secure-software**, **spectra-assure**, **dotnet-reversing**, **binary-analysis** | Pin artifacts/versions; combine OSV/Scorecard/static signals and optional configured Spectra data. Route .NET and native artifacts to their existing specialists; confirm target applicability and impact before a bounty finding. |
| Android applications | **android-apk-research**, plus applicable web/API and reversing specialists | APK corpus preparation, protector triage, semantic/static investigation and targeted assessment. Dynamic device leasing/instrumentation and end-to-end mobile replay remain incomplete. |
| AI/agent/MCP application surfaces | **ai-red-teaming**, plus web verification and application actors | Use target-specific SDK workflows, scorers and traces within approved goals. Do not equate a safety score or generated script with an application vulnerability. Local evidence and per-session assessment storage need integration. |
| Supplied incident artifacts | **ios-forensics**, **memory-forensics** | Analyze explicitly supplied/authorized backups or memory images. iOS forensics is not a complete iOS app penetration-testing pipeline; these are conditional artifact branches. |
| Explicit network/AD engagements | **network-ops**, **bloodhound**, **bloodhound-enterprise** | Conditional network inventory and graph/context analysis with separate engagement prerequisites. They are not prerequisites for ordinary web bounty work; this blueprint does not wire credential cracking or broad AD exploitation into the bounty workflow. |
| Existing controlled red-team infrastructure | **mythic-c2**, **mythic-c2-readonly**, **sliver-c2** | Optional separate engagement branch only. Read existing authorized telemetry where useful; do not automatically deploy agents or establish remote control as part of the web flow. |
| Existing organization context and issue references | **github**, **gitlab**, **azure-devops**, **atlassian**, **linear**, **ghostwriter-readonly** | Read only the configured, relevant service. Ghostwriter connector is read-only. Record links; report/issue/comment writes need the operator's exact action approval. |
| Tooling maintenance and lessons | Built-in **autohunt**, **self-improvement** | Core authoring/research skills help maintain the system. Reflector proposes lessons; promotion is explicit, and changes need isolated evaluation before altering a live workflow. |

This uses the complete toolkit through conditional dispatch. It does not require
running every specialist on every target. Keep the currently unused integrations
installed and configured as they are; classify them as unnecessary or blocked
for a particular stage rather than disabling them globally.

### How the web skills are selected

The [inventory](reviews/workflow-audit/CAPABILITY-INVENTORY.md#web-security)
links all 77 files. Start with initial-recon and auth-matrix-testing; load narrow
skills when the operation inventory or observations justify them. Examples are
graphql-pentest for GraphQL operations, oauth-flow-hijack for an actual OAuth
flow, and the relevant client-side skills for observed DOM data flows.

Load vuln-critic, exploit-verifier, report-preflight and confidence assessment
at the appropriate review stages. Preserve the distinction between a plausible
candidate and a verified finding. The web and AI bundles both contain a
scorer-reference skill: use qualified identifiers such as
**web-security:scorer-reference** and **ai-red-teaming:scorer-reference**.

Availability does not authorize a test. Availability-impacting tests, intrusive
cloud actions, routing changes, broad data access and high-volume techniques
must remain outside the default plan unless the selected engagement expressly
allows them. Test using owned accounts/data and the smallest sufficient impact
proof; avoid turning a technique catalog into an unconditional checklist.

## Execution contracts the coordinator needs

### Scope and resource ownership

The effective scope is the intersection of the human-selected asset, the full
program scope minus exclusions, and allowed operations/rules. Recheck it before
dispatch and each outbound action, including redirect destinations, browser
navigation, scanner modules, shell commands and delegated tools. A hostname's
IP, sibling hostname or third-party redirect is not automatically authorized.
HuntDeck match results help explain a decision but do not replace policy review.

Record the policy digest and source freshness on each stage. If live policy
changes affect authorization or cannot be established when a refresh is due,
pause the affected work for review. The current saved plan restores a snapshot;
it does not already perform automatic live-policy refresh or enforce these
rules at every tool boundary.

Resource records use the parent session plus child/actor identifiers. They
include profile/cookie jars, account references, created objects, inboxes,
callbacks, graph namespaces and temporary workspaces. Leases prevent accidental
cross-session reuse. Credentials stay in private storage, with references in
state and redacted values in reports. The current in-memory CredentialStore is
a helper, not a durable per-session identity vault.

### Durable stages, limits and model routing

Use a supervisor worker and existing RuntimeClient session APIs. Represent
handoffs with typed records rather than parsing narrative reports for the next
action. Workflow event/type primitives can express fan-out/join, but durable
state must be added around them. A plain Python WorkflowHost can run locally;
the existing **ah workflow run --local** command still creates a platform run.
The current session-group endpoint also requires a connected platform workspace.
Do not use either as the foundation of a login-free local launch.

Stages transition through queued, running, blocked, completed, partial, failed
or cancelled, with a checkpoint and reason. Persist intent before side effects,
results after execution, and child-session/evidence links throughout. Retry safe
reads by policy. Reconcile unknown outcomes before repeating account creation,
resource changes or any other non-idempotent operation. Restart/resume must not
silently start the same work again.

The existing parent-plan step/time caps are per turn. Add shared campaign and
per-asset budgets covering all children, validators, helper hooks, subprocesses
and background scanners, plus requests/rate/concurrency and resource limits.
On budget expiry preserve evidence and a partial outcome; cancellation must
propagate to owned work. A wait timeout alone does not establish scanner exit.

Resolve every specialist, judge and reflector through the parent's selected
canonical model route and explicit account preference. Preserve the existing
standard DeepSeek Go route **opencode-go/deepseek-v4.1-flash** and its account
quota/rate-limit fallback. The word Flash is part of this standard model ID;
Fast variants remain excluded. Exhausted accounts block with a reset reason,
rather than silently changing to another provider or local model. Target AI
models and any genuine local-weight requirements are separate from the chosen
orchestrator model and require their own explicit configuration.

### Coverage, findings and review

Coverage keys include asset, operation/method, actor/role, object ownership and
test class. A completed cell has an execution/evidence reference or a justified
excluded/not-applicable state. Blocked work remains visible. Stage completion
must fail when required cells are unresolved; a bounded partial run may finish
with clearly stated incomplete coverage.

Candidates move through observed, needs-investigation, verification-pending,
verified, independent-replay-passed, report-ready and human-reviewed states.
Rejected, ineligible and blocked findings retain reasons. Require receipts for
scope, prerequisites, controls, observed impact, independent replay and final
triage before report-ready. Every receipt binds to finding and evidence digests;
relevant edits invalidate downstream receipts and approval.

Keep the existing roles distinct: **AgentJudge** governs continuation/actions;
**ProcessJudge** assesses process; **TrajectoryOutcomeJudge** audits recorded
outcomes; a live **finding-validator/exploit-verifier** executes reproduction.
Final triage checks eligibility, evidence, severity and classification. An LLM
agreement vote or attractive narrative cannot fill in missing execution proof.

Evidence records identify session, tool execution, target/actor, timestamp,
request/result or callback, file path and content hash. Screenshots must come
from the recorded browser execution and agree with the report. Current media
logging verifies file existence, not that provenance. Reports should contain
redacted reproducible proof and explicitly state missing evidence.

### Report lifecycle and learning

HuntDeck already owns report status, platform timestamps, stale/needs-you
signals, payments and supported analytics. Link our reviewed finding to its
platform report ID after submission; do not clone its poller or guess missing
values. Its current public API does not archive full own-report text/comments
or provide generic research writes. Attachment/activity archival and draft
follow-ups need their own explicit adapter where necessary.

A later follow-up worker may consume HuntDeck's changes and stale signals.
Retests need current scope, their own limits and a deduplication key; they do
not justify continuous unrestricted scanning. Replies/support tickets remain
drafts until the operator approves the exact text. Join outcomes to the actual
originating stage/model and distinguish subscription spending from equivalent
API estimates. Evaluate proposed skill changes on isolated fixtures before
explicit promotion; never hot-change an active assessment.

## Local state and integration boundaries

| Record | Owner | Current status |
| --- | --- | --- |
| Programs, full platform policies/scope, scope history, disclosed records, platform report metadata and payments | Existing HuntDeck API | Read bridge implemented. Full disclosed write-ups are not guaranteed. |
| Session ID, title, conversation, selected agent/model and trajectory | Existing SessionStore and session directory | Implemented. Conversation resume is not stage recovery. |
| Reviewed program/asset, source snapshot/digest and per-turn limits | Existing session research/plan.json | Implemented, including offline restoration. |
| Parent/child links, stage checkpoints, queue items, operation coverage and resource leases | Extend local research state under the same session identity | Build. A local database/adapter should supply transactional indexes; artifacts stay in the private session directory. No duplicate program catalog is needed. |
| Actors, object provenance, findings/revisions, evidence manifests and validation/review receipts | Session-owned research records and private artifact files | Build. Generic platform item writes/queries and local trace events are not equivalent to this store. |
| Curated validated lessons and linked disclosed patterns | Local research-items adapter with HuntDeck references | Build the local Ledger/Wiki bridge and provenance-based retrieval. Preserve the original source and review status. |

Suggested future layout alongside the existing plan is a private artifact
directory and evidence manifest, with indexed research records in local
storage. Do not assume proposed filenames/tables already exist. Keep raw
target evidence and credentials out of the Git repository. Reports and judge
inputs must remain available locally without platform login.

## Concrete integration defects found in this audit

These are source findings, not changes made to the running system.

| Finding | Why it matters | Owning source / required correction |
| --- | --- | --- |
| **ASM has no discovered-asset → web-security dispatcher.** | Recon completion does not mean each discovered app was assessed. | [ASM coordinator](capabilities/attack-surface-management/workers/coordinator.py): add a scope-reviewed typed asset queue and child sessions with inherited plans. |
| **ASM launcher defaults to a Kimi OpenRouter model.** | Omitting model can bypass the configured DeepSeek/account route and require another provider. | [pipeline launcher](capabilities/attack-surface-management/tools/pipeline.py): resolve the parent model/account route, including judges/children. |
| **ASM worker turns time out at 45 seconds; stage caps are 5–8 steps.** | Long assessments can be cancelled and followed by narrative synthesis. The launcher's normal wait cap is 480 seconds; it is not a campaign limit. | [coordinator](capabilities/attack-surface-management/workers/coordinator.py): configurable shared budgets, explicit partial/blocked states and owned-work cancellation. |
| **ASM always runs an extra lightweight probe after the pipeline result.** | More DNS/HTTP traffic occurs even when there is a result, outside the advertised wait for the coordinator. | [launcher](capabilities/attack-surface-management/tools/pipeline.py): make a needed fallback explicit, scope-checked and charged to the same budget. |
| **ASM completion can include timed-out stages; its final synthesis is a string fallback.** | A completed event can be mistaken for evidence of a complete assessment. Only high/critical recorded candidates reach its validator fan-out. | [coordinator](capabilities/attack-surface-management/workers/coordinator.py): typed stage outcomes and receipts for every reportable severity. The declared report-synthesizer is not invoked on this path. |
| **Tool exposure is wider than a workflow phase.** | The global tool pool and all-capability hooks are not phase or policy enforcement; empty agent rules allow all tools. | [create_agent](app/server/app.py): phase rules plus enforcement at tools, shell/network paths and delegated sessions; account for helper hooks. |
| **Some agents and the reflector pin other model providers.** | A selected DeepSeek parent does not establish one model route for all work. | [AI agent](capabilities/ai-red-teaming/agents/ai-red-teaming-agent.md), [Spectra agent](capabilities/spectra-assure/agents/supply-chain-analyst.md), Mythic correlator/task-analyzer frontmatter and [reflector hook](builtin_capabilities/self-improvement/hooks/observer.py): unify routing or require an explicit exception. |
| **AIRT assessment/session files default to shared paths.** | Concurrent assessments can overwrite one another; the AI reporting instructions also assume platform metrics in places. | [assessment](capabilities/ai-red-teaming/tools/assessment.py), [session context](capabilities/ai-red-teaming/tools/session.py), [results](capabilities/ai-red-teaming/tools/results.py): per-session storage and actual local execution-backed metrics. |
| **Ledger/Wiki reads, session groups and CLI workflow launch retain platform requirements.** | They cannot silently serve as the local orchestration/state layer. | [Ledger](capabilities/analysis-ledger/tools/analysis_items.py), [Wiki](capabilities/llm-wiki/tools/wiki_items.py), [session-group API](app/server/app.py), [workflow CLI](app/cli/workflow.py): add or use explicit local adapters. |
| **Coverage, confirmation and submission are not mandatory linked contracts.** | Optional evidence and prose prerequisites can allow unsupported confirmation or submission. | [finding model](capabilities/web-security/items.py), [coverage writer](capabilities/web-security/skills/initial-recon/scripts/write_coverage_ledger.py), [HackerOne writes](capabilities/web-security/mcp/hackerone.py): bind completion, receipts and exact-version approval. |
| **Source analysis and WorkflowHost do not provide durable stage restart.** | A resumed chat cannot prove which side effects already happened. | [source template limitations](capabilities/source-code-analysis-worker-template/README.md), [WorkflowHost](workflows/host.py): persistent checkpoints, reconciliation and restart tests. |

## Implementation order

Continue the existing Gaps queue rather than marking a blueprint implemented.

1. **Gaps 2 — session resource ownership.** Parent/child links, actors, profiles,
   owned objects and resource leases. Include isolated HTTP identity contexts and
   AI assessment files. This is the next foundational item.
2. **Gaps 3 — durable execution.** Stage/checkpoint store, blockers, retries,
   reconciliation, cancellation, shared limits and selected-model inheritance.
3. **Gaps 3a — ASM → approved asset queue → web-security.** Correct the launcher
   model/timeouts/fallback behavior, pass the complete reviewed constraints to
   children, and report partial results honestly. Keep /programs as the UI entry.
4. **Gaps 4 and 5 — coverage and evidence gates.** Operation/actor matrix,
   critic → verifier → independent validator → judge → final triage, across
   reportable severities with versioned receipts.
5. **Gaps 6 and 7 — local knowledge and reviewed report packages.** HuntDeck
   disclosed references, local Ledger/Wiki adapter, exact-version revisions,
   evidence manifests and human review. Report packaging does not wait for a
   complete historical knowledge corpus.
6. **Gaps 8 and 9 — follow-up and economics.** HuntDeck-driven lifecycle tasks,
   draft-only replies, outcome joins and actual cost attribution.
7. **Gaps 10 — additional surface flows.** Connect source/package/Android/AI
   branches through the same gates, then add device/browser infrastructure only
   for demonstrated needs. Source-only observations remain unconfirmed until
   their applicable impact contract is satisfied.

### Acceptance checks for the combined workflow

Use controlled local fixtures and synthetic program data before a real program.
The evaluation primitives in [evaluations](evaluations/) and
[judge](judges/trajectory.py) are reusable; there is no complete campaign
evaluation established by this audit.

- A synthetic wildcard recon finds two allowed hosts and one excluded host;
  only the two approved entries can create testing sessions. A narrow selected
  host cannot authorize siblings, resolved IPs or out-of-scope redirects.
- Two simultaneous parent sessions keep profiles, cookies, credentials, created
  objects, callback correlations and AI assessment files separate.
- Kill/restart a fixture at each boundary, including after intent but before a
  response; completed actions are not repeated and uncertain writes reconcile.
- All children, verifier/judge turns and helper work retain the parent policy
  digest and selected model/account behavior. Quota exhaustion becomes a blocker.
- A timeout leaves a partial stage with evidence; owned background jobs stop
  when cancelled. Fallback traffic cannot escape the shared limits.
- A required blocked/untested matrix cell prevents full coverage completion.
  Every exclusion/not-applicable outcome carries a reason.
- A plausible fabricated narrative, missing controls, unrealistic prerequisites,
  mismatched screenshot or failed replay cannot produce report-ready status.
- A report/evidence revision invalidates affected receipts and final approval.
  Unapproved submission and outgoing-comment operations are rejected.
- A scope/policy change blocks affected queued/continuing work pending review.
  HuntDeck outages do not erase saved state or fabricate current authorization.
- A synthetic report link produces an attributable lifecycle/outcome record;
  duplicate stale signals create one retest draft and never send a reply.

## What can be used in the TUI today

Open /programs, review the program/asset, save its plan, and verify the selected
standard DeepSeek route. Use **web-security** for focused application work;
use **asm-operator** when approved broad discovery is the immediate task. Both
agents exist now. The staged ASM worker has the defects above and should not be
presented as the finished end-to-end controller.

The operator can already review the inventory and invoke the appropriate skills,
change agents while preserving the conversation, inspect actual tool evidence,
export a trajectory and run the local-file judge. This is a human-coordinated
workflow. Automatic per-asset dispatch, inherited child ownership/budgets,
mandatory gates and lifecycle recovery are the implementation work described
above. No new slash command is necessary to expose that work when it is ready.

## Audit method and limits

This review read manifests, exported skill/agent metadata, coordinator/launcher
code, session/research code, judge/storage boundaries and relevant tool
implementations. Inventory discovery follows omitted/default versus explicitly
empty export fields, includes declared skill roots, and excludes compatibility
aliases. No agents, MCP processes, targets or cloud environments were launched
for this review. Static declaration counts do not establish service health or
completed test coverage. Existing tests were inspected as evidence of their
scope; this documentation change does not claim a new live bounty evaluation.

Documentation validation reconciled the counts against the source inventory,
checked all 316 local links across this blueprint, its inventory and Gaps.md
(including linked heading targets), and confirmed that every inventoried agent
and skill is linked. Git whitespace checks passed. No runtime tests or target
requests were needed for these documentation-only changes.
