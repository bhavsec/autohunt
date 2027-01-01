# AutoHunt research workflow gaps

This is the complete checklist from the supplied 211-line post, updated with
Bhav's notes and the existing HuntDeck installation. Line ranges refer to that
post. The author's report counts, earnings, fleet sizes and automation percentage
are context, not measured AutoHunt results or acceptance criteria.

AutoHunt has a substantial research toolkit, agents, sessions and evaluation
primitives. That does not establish a complete, recoverable research workflow.
An instruction in a skill is distinguished below from an enforced runtime
contract and from an integration exercised against a live service.

The [end-to-end workflow blueprint](BUG-BOUNTY-WORKFLOW.md) maps all 29 unique
capability bundles and 143 skill packages into one session-owned lifecycle,
including conditional specialist branches. Its
[full inventory](reviews/workflow-audit/CAPABILITY-INVENTORY.md) accounts for
agents, skills, MCP declarations and workers. The managed /bugbounty controller
executes this lifecycle locally. Controlled fixtures cover the contracts; live
coverage must be established from fresh execution evidence.

## Implemented workflow layer

The [workflow guide](BUG-BOUNTY-WORKFLOW.md) now describes the executable
/bugbounty screen, replacing /programs. The local controller provides a
session-owned SQLite stage/resource/evidence store; durable child checkpoints;
scoped asset-to-web dispatch; parent model/account inheritance; global limits;
isolated HTTP/browser actors and clean replay; required coverage; critic,
verification, independent validator, outcome judge and final-triage receipts;
versioned report bundles/review; and linked HuntDeck metadata monitoring/drafts.
Source, package, Android, native, .NET and AI branches use existing specialists
inside the managed tool contract. Tests cover the lifecycle with synthetic model
turns and HTTP; real Chromium is checked against loopback fixtures.

The controller handles retired scope, HuntDeck observation timestamps,
saved-evidence handoff between agents, actionable record errors and reviewed
allowance updates without counter resets.
Stage step/time stops retain partial records and identify their actual reason;
Resume continues their remaining work. Testing uses durable batches of at most
three operations, with independent work continuing after a local blocker.
Item **3b** remains the next live acceptance task.

New full-program plans now seed all active approved web URLs and run actual BBOT
passive recon across reviewed roots. Managed routes expose SDK/MCP tools,
referenced CLIs, packaged scripts and focused existing agents within the shared
scope/budget contract. **Tools & skills** accounts for availability and usage.
The [program-scope/tool audit](reviews/workflow-audit/PROGRAM-SCOPE-TOOLS.md)
describes the implementation, prerequisites and validation limits. Inventory is
not proof of live execution or exhaustive vulnerability coverage.

Recon supports reference-data and HTTPS transport handling, credential reuse,
streamed discoveries and per-source setup diagnostics. API-key-dependent sources
retain explicit prerequisites. Queued URLs are not completed security tests.

Stage instructions separate current-stage
completion from later work, and `bounty_finish` rejects partial/blocked results
without an explicit blocker. Failed attempts retain their full typed checkpoint.
Real blockers still prevent downstream work; this does not mark missing tests
complete or bypass scope, access, coverage or evidence requirements.

The lab controller provides instance-bound state, evidence verification,
keepalive/eligible extension and durable resume. Server-issued login-token
bindings are evidence-backed and actor/origin-bound, retaining inline-header
stripping and the ordinary bounty resource policy. Fresh live acceptance is
required; no previous evaluation state supplies current coverage or results.

This implements the lifecycle without silently exposing opaque shells/scanners
or claiming every optional service works. Native/mobile live impact contracts,
OAST/mail/device/region resource adapters, curated cross-session knowledge,
report activity/attachment archival and actual subscription accounting remain
extensions. The original comparison below is retained as the requirements
record; the queue statuses and workflow guide describe current implementation.

## Ownership and reuse decisions

- **HuntDeck owns platform data.** Reuse its existing program dashboard,
  policies, targets, scope history, HuntScore, polling, disclosed-report records,
  own-report metadata, payments and analytics. Do not build another catalog,
  platform-credential store or poller in AutoHunt.
- **Existing TUI sessions own research execution.** Use the existing session ID,
  session directory, model choice and conversation persistence as the foundation
  for research runs. Extend them with program references, resource ownership,
  findings, stage checkpoints and evidence. A new parallel run identity is not
  needed just to connect a selected program to research.
- **Reuse the existing judges and validators.** TrajectoryOutcomeJudge,
  ProcessJudge, AgentJudge, the ASM finding-validator and web verification skills
  have different roles. Connect them with explicit evidence and promotion rules;
  none alone proves that an exploit independently reproduced live.
- **Keep decisions with the operator.** Program choice, research direction,
  finding review, final submission and outgoing messages remain human decisions.

HuntDeck is already running in Docker on the Mac mini. Its source is
`/Users/bhav/Developer/huntdeck`, upstream is
[mdpsec/huntdeck](https://github.com/mdpsec/huntdeck), and the integration uses the
running service's [OpenAPI contract](http://192.168.2.123:8080/api/v1/openapi.json).
The bridge does not change or restart that service.

## Full comparison with the post

| Post lines and requirement | Already present or reusable | Remaining work and Bhav's direction |
| --- | --- | --- |
| **1–19: A complete research environment, beyond prompts** | Local runtime, TUI, tools, capability agents, MCP services, workflow execution, tracing and evaluation primitives. | Integration of these pieces into one recoverable and evidence-driven workflow is partial. Do not claim the author's results or 95% automation from tool availability. |
| **21–27: Programs, scope, exclusions, rules, rewards and changes** | **HuntDeck already supplies the dashboard, catalog, policies, structured scope, reward data, HuntScore, history and scheduled synchronization.** AutoHunt also has direct HackerOne and BBScope helpers. | **Bhav: use the running HuntDeck, rather than implementing the catalog again.** MCP reads preserve full policy text, scope exclusions, null values and freshness. `/bugbounty` now binds the complete policy/scope snapshot to a normal TUI session. Live scope synchronization remains separate work. |
| **29–35: Human program selection, selection-quality analytics and a plan launcher** | HuntDeck has the dashboard and prioritization data. AutoHunt has manual agent selection and an executable ASM scope → discovery → enrichment → review → validation pipeline. `/bugbounty` now offers HuntScore-ordered program search, human selection/review and a session-owned plan; the **Session plan** tab in `/bugbounty` reopens it. | **Bhav: use HuntDeck API.** The plan is prepared without starting tools; the operator sends the first research message. Join completed research sessions to reports/outcomes before claiming selection-quality analytics; HuntScore alone does not measure our research yield. |
| **37: Different flows for web/API, Android, iOS, extensions and smart contracts** | Web/API playbooks and tools; Android static research; iOS forensics; selectable agents and workflows. | Add a common surface dispatcher and explicit supported-flow contracts. Complete iOS research, browser-extension and smart-contract pipelines were not established. |
| **39: Each run owns files, accounts, browsers, models, limits, findings and recovery state** | TUI session IDs, session directories, saved conversations, model selection, run labels and workflow limits/workspaces already exist. Research plans now retain the selected program/asset, complete policy/scope, freshness and per-turn step/time limits in that directory; constraints are restored each turn. | **Bhav: use the sessions feature in TUI.** Account/profile references, artifact/finding ownership and durable workflow checkpoints remain next. Current session identity is the anchor, but does not already enforce ownership of every resource or a global research budget. |
| **41: Recover after a service restart** | SQLite persists local session metadata and conversations; sessions can be resumed. | WorkflowHost facts and execution state are process-local. Persist stage checkpoints, pending operations and retry receipts under the existing session, and make restart/resume idempotent. Conversation restoration is not workflow-stage recovery. |
| **43: Browser recovery retains the correct target identity** | Browser tools support named persistent profiles/sessions. | Add session → program → browser-profile ownership, leases, crash recovery and cleanup. The existing session feature does not automatically associate every browser instance with the correct target. |
| **45–49: Explicit blockers, human input and useful recovery** | TUI prompts, approvals and worker/tool lifecycle controls exist. | Add durable blocked states, concise blocker reasons, retry/resume transitions and a queue of required human actions. Preserve these through runtime/browser failure. |
| **51–57: Map operations, authentication and business functions, not just URLs** | Recon skills, ASM discovery/enrichment, endpoint and AnalysisTarget models, API/GraphQL and Android mapping tools. | Normalize hosts, services, JS, API operations, routes, authentication, business functions and exposed configuration into an operation inventory with actor, resource and required-test relationships. |
| **59–61: Signup, verification email, OTP and product access** | AgentMail, browser automation, SMS/TOTP primitives and credential helpers. HuntDeck has optional HuntMail functionality for program mailbox use. | Build an account-access workflow with signup/verification state and resource creation. HuntMail is not exposed by the provided public API contract; do not assume the new bridge supplies OTP/mailbox automation. |
| **63–67: Attacker/victim accounts and object ownership** | Auth-matrix testing instructions and credential helpers exist. | Persist actor roles, account references, the request that created each object, ownership and expected permissions. **Bhav: check TUI sessions**—use their IDs as owners, then add this structured state; current conversations alone do not prove ownership. |
| **69–77: Persistent isolated browsers, regional routing, capture and VNC** | agent-browser supports persistent profiles. HuntDeck includes browser/VNC support for **platform login**. | Research-target profile allocation, proxy/region binding, traffic capture, CAPTCHA/takeover and recovery are not a managed fleet. HuntDeck's platform-login browser is not the target research fleet. Size and regional distribution should follow actual needs, not copy the author's 100-browser deployment. |
| **79–81: Unique email, OTP, controlled PoC servers and OOB callbacks** | AgentMail, callback tooling and PoC-hosting helpers such as Wrangler. | Allocate resources per TUI session, record ownership and expiration, route incoming events to the correct session, and clean up after research. |
| **83–85: APK/IPA analysis, physical devices, MITM and instrumentation** | APK decompilation/static research and iOS backup/forensics tooling. | A managed real-phone pool, device leases, end-to-end IPA research, mobile MITM and runtime instrumentation have not been established as one verified workflow. |
| **87–91: Realistic mobile attacker prerequisites** | Finding fields for attacker capability and exploit prerequisites, plus verification guidance. | Require clean attacker replay without discovery-only root, ADB, physical access or privileged tools. These fields are optional today; their descriptions do not enforce the condition. |
| **93–95: Coverage of access control, auth, sessions, SSRF, uploads, GraphQL, logic, client behavior and injection** | Broad web-security playbooks and tools cover these classes. | Connect applicable test classes to each operation and actor. Tool availability and a skill checklist are not evidence that each relevant operation was tested. |
| **97–99: Every relevant operation has a recorded outcome** | Recon coverage-ledger writer, AnalysisTarget states and dispositions. | Enforce an operation × actor × test matrix with tested, blocked, excluded or not-applicable outcomes. Require evidence or a reason, and reject phase completion with unresolved relevant work. The existing ledger is a recorder, not a completeness gate. |
| **101–113: Focused follow-up after the broad phases** | ASM enrichment, gadget clustering, independent validator turns and recursive source-analysis patterns. | Add a durable anomaly/follow-up queue with budgets, blocked reasons, continuation state and finding-origin attribution. The post's 17%/83% distribution is not measured for AutoHunt. |
| **115–125: Retrieve relevant patterns from validated findings** | Static vulnerability references, conversation search, Analysis Ledger and LLM Wiki. **HuntDeck's disclosed page API supplies searchable records, source links, weakness/severity and optional summaries.** | **Bhav: use HuntDeck's disclosed API.** The first bridge exposes that feed. Full write-ups are not guaranteed; curated personal-finding ingestion, validation provenance and surface-specific retrieval remain work. Ledger/Wiki reads still require a platform-connected runtime and need a local adapter. |
| **127–137: Try to disprove findings; validate impact, controls and scope (P8)** | Exploit-verifier's triple-check methodology, confidence assessment, report-preflight/Credence guidance, **TrajectoryOutcomeJudge**, **ProcessJudge** and existing finding-validator agents. | **Bhav: check and reuse judge/agents/capabilities.** Add mandatory, persisted receipts for scope, realistic prerequisites, negative controls, demonstrated impact and live reproduction. A trajectory judge audits recorded evidence; it does not itself execute an independent exploit. |
| **139: Independent reproduction and screenshot checks (P9)** | ASM creates separate finding-validator sessions for selected findings, and the source-code-analysis template has a finding-validator agent. | Make independent clean-attacker replay, reproducible PoC corrections and screenshot provenance an enforced contract across research flows, not only a selected pipeline path. |
| **141–147: Hostile final triage, severity and classification (P10)** | Vulnerability-critic, preflight and CWE/classification guidance. The existing critic is largely a pre-verification review. | Add a final review gate that can pass, block, downgrade or reject, checks prerequisites and classification, and cannot invent a new angle to rescue a weak report. Persist the reviewed finding version and reasons. |
| **149–157: Evidence comes from real executions** | Browser screenshots, HTTP/OOB results, execution traces and media/artifact tools are available. | Require provenance linking every report claim and attachment to an execution, request/result, timestamp and artifact hash. An existing image file is currently sufficient for some logging paths; that does not prove a real execution. |
| **159–163: Human review, revision and final revalidation** | Generic TUI prompts and tool approvals. | Add a versioned finding-review queue, exact revision instructions and mandatory revalidation when relevant content or evidence changes. Distinguish approving an action from approving a final report version. |
| **165–169: Report, PoC and attachment package; manual submission** | Report templates, synthesis, evidence tools and a direct HackerOne submission API. | Assemble a reproducible bundle and attachment manifest, add form-filling if useful, and require explicit human approval/submission of the exact final version. The submission tool does not currently require a stored validation receipt or report approval. |
| **171–175: Daily monitoring, report activity and stale retests** | **HuntDeck already polls and stores own-report status, severity/payment metadata, timestamps, needs-you/stale signals and analytics.** Direct report-activity helpers also exist. | **Bhav: use HuntDeck.** Reuse its synchronization and follow-up inputs. Its own-report store deliberately omits write-ups/comment text. Replies, images/attachments, support tickets, a ten-day live-retest schedule and draft-only follow-ups still need explicit integration/workflows. |
| **177: Human checks every outgoing message** | General tool approval controls. | Persist the exact outgoing draft/version and require approval before posting. HuntDeck metadata does not provide a comment-text archive or this approval queue. The first HuntDeck bridge performs no writes. |
| **179–181: Feed outcomes back into phase/model analytics** | Run labels, traces, token/cost metrics and **HuntDeck's report, severity, payment and outcome analytics**. | Join TUI session → finding → HuntDeck report → outcome. Attribute originating phase/model, validation revisions, token use and eventual platform decisions without duplicating HuntDeck's report analytics. |
| **183–187: Subscription economics and actual cost** | Two OpenCode Go accounts, quota/rate-limit fallback and token-based estimated costs. | Track actual subscription spending and report/session attribution separately from equivalent API cost; calculate yield and cost per validated/submitted/paid finding. The author's token/cost figures are not our figures. |
| **189–211: Automation with human ownership of decisions** | TUI selection, direction, approvals and session management provide useful human controls. | Connect the complete workflow and measure demonstrated coverage/recovery/quality before stating an automation percentage. Program choice, direction, finding review, final submission and messages remain operator decisions. |

## What the first HuntDeck integration delivers

Implementation: [capability](capabilities/huntdeck/capability.yaml),
[MCP bridge](capabilities/huntdeck/mcp/huntdeck.py),
[usage skill](capabilities/huntdeck/skills/huntdeck/SKILL.md) and
[setup](capabilities/huntdeck/README.md).

- A standard `huntdeck` capability with a `huntdeck` stdio MCP server, displayed
  in the existing **Services & MCP** page with the same status, tools and
  reconnect controls as other services. No separate dashboard replaces HuntDeck.
- Fifteen read-only tools for API-filter discovery, health/poll status, board,
  programs, complete policy and scope, targets, scope matching, changes,
  disclosed records, own-report metadata, analytics, platform statistics,
  paid-report feed and invitation metadata.
- The existing private `.env` supplies `HUNTDECK_BASE_URL`; no AutoHunt platform
  login or duplicate bounty-platform keys are required.
- The running OpenAPI contract validates query filters. Lists have bounded,
  explicit pagination. Program policy text is not silently shortened, unknown
  numbers remain unknown, and scope freshness/exclusions remain visible.
- Only reads of the existing service are exposed. Program selection does not
  start research. Invitations, credential claims, polls, submissions and
  outgoing messages are not triggered by this bridge.

This is the data-access foundation. The program-to-session preparation layer is
now implemented below; resource ownership, workflow recovery, findings gates and
follow-up scheduling remain separate checklist items.

### Session-owned research preparation

`/bugbounty [search]` opens the HuntDeck program picker. The operator reviews the
full policy, exclusions, scope and freshness, chooses an active in-scope asset,
sets per-turn limits, and saves to a new normal TUI session or the selected
session. The **Session plan** tab inside `/bugbounty` reopens its saved plan after
resume, including offline. Program browsing and plan viewing share one screen
and one slash command.

The private session `research/plan.json` stores the complete policy/scope
snapshot, source timestamps, content hashes, selected asset, proposed stages and
limits. It is indexed by the normal session ID and SQLite session record. There
is no separate run ID/catalog. Saving does not execute a model or target tool.
The runtime restores the snapshot context and primary-agent step cap on every
turn and applies a wall-clock cap to that turn.

Preparation rejects missing review, changed snapshots, non-open programs,
missing policy/scope/freshness, excluded assets, invalid limits and busy sessions.
Repeating a save is idempotent; a different binding requires a new session.
Snapshots survive restart and fail closed if damaged. They retain their recorded
freshness; the operator still needs to recheck stale scope. This is preparation,
not durable stage execution, automatic live-policy refresh or universal tool gates.

Sources: [research API/storage](app/server/research.py),
[TUI picker and workflow](app/tui/screens/bugbounty.py),
[session runtime](app/server/app.py) and [checks](tests/test_research.py).

## Existing session and judge features: exact reuse boundaries

| Existing feature | Use it for | What still has to be added |
| --- | --- | --- |
| [SessionStore](storage/session_store.py), [SessionRuntime](app/server/app.py) and TUI session management | Existing session ID, model, capability/agent, conversation/trajectory, local session directory and resume. Research plans now persist complete program/scope snapshots, the selected asset and per-turn limits there. | Resource ownership, actor/object relationships, durable stage checkpoints and research findings. The current record is not a complete research database. |
| [TrajectoryOutcomeJudge](judges/trajectory.py) | Skeptically assess actual tool results in an exported local trajectory against an explicit rubric; produce a structured outcome verdict. | Rubrics and persisted receipts tied to the exact finding/evidence version. Its TrajectoryViewer/Memory toolset does not perform live target replay. |
| [Local judge CLI](app/cli/judge.py) | `ah judge outcome --trajectory <file> --config <file> --output <file>` can consume local exported evidence. | Wire session exports and judge results into finding promotion. `--session-id` currently fetches from the platform; use the local-file path for local execution. |
| [ProcessJudge](agents/process_judge.py) | Assess step/process quality against configured criteria. | Do not substitute process scores for independently demonstrated exploit impact. |
| AgentJudge / [guard policy](docs/tui/guard-policy/index.md) | Govern continuation, scope and action approvals. | It is not the finding-truth or final-report gate. |
| [ASM coordinator](capabilities/attack-surface-management/workers/coordinator.py) and [validator](capabilities/attack-surface-management/agents/pipeline/finding-validator.md) | Reuse independent validator sessions and their existing pipeline wiring. | Generalize across research flows, persist machine-readable receipts and enforce clean-attacker replay. |
| [Source finding-validator](capabilities/source-code-analysis-worker-template/agents/finding-validator.md), [exploit-verifier](capabilities/web-security/skills/exploit-verifier/SKILL.md), [vuln-critic](capabilities/web-security/skills/vuln-critic/SKILL.md), [report-preflight](capabilities/web-security/skills/report-preflight/SKILL.md) | Reuse reproduction, skepticism, severity, impact and eligibility instructions. | Enforce a single promotion/review contract; instructions alone do not make fields or evidence mandatory. |

## Storage split requested by Bhav

**Use HuntDeck wherever it already supplies the data.** Programs, policy/scope
history, disclosed records, own-report lifecycle metadata and payout analytics
should remain there. Research sessions should store references and intentional
policy/scope snapshots rather than fork its entire catalog.

The supplied API does **not** expose a generic write surface for AutoHunt
operations, identities, findings, evidence or reviews. It also deliberately does
not store own report write-ups or comments. Those cannot be considered solved by
adding a GET bridge. Use the existing AutoHunt session store for execution state;
decide on a research-items adapter or an explicit HuntDeck API extension when
that item is implemented.

[Analysis Ledger](capabilities/analysis-ledger/tools/analysis_items.py) and
[LLM Wiki](capabilities/llm-wiki/tools/wiki_items.py) still reject local reads
when `can_sync` is false. The HuntDeck bridge does not remove those platform
dependencies. A later local adapter should reuse HuntDeck's supported catalog
and disclosed data, plus session-owned research records for information that
HuntDeck does not hold.

## Original correctness audit and legacy boundaries

The following are the original audit findings. The managed /bugbounty path
addresses them through its own controller/tool/state contracts as described
below. Legacy standalone worker, item and CLI paths retain their stated limits.

1. **Ledger/Wiki local reads:** their `_platform_context()` functions require
   platform sync and an active project. Local session persistence does not
   satisfy that condition.
2. **Workflow restart:** [WorkflowHost](workflows/host.py) initializes facts and
   pending execution state in memory; its default workspace can be temporary.
   It does not restore stages after process death.
3. **Finding confirmation:** [WebVulnerability](capabilities/web-security/items.py)
   allows optional evidence, attacker capability and prerequisites. A claimed
   confirmed finding can exist without reproducible proof or a passed validation
   verdict; descriptions are not validators.
4. **Coverage completion:** the
   [coverage-ledger writer](capabilities/web-security/skills/initial-recon/scripts/write_coverage_ledger.py)
   can record completion without all applicable checks completed. A separate
   completion invariant is needed.
5. **Submission prerequisites:**
   [HackerOne submission](capabilities/web-security/mcp/hackerone.py) describes
   prerequisites but does not verify stored judge receipts and exact-version
   human approval before posting. Generic action approval is a separate layer.
6. **Template recovery:** the
   [source-analysis coordinator](capabilities/source-code-analysis-worker-template/workers/coordinator.py)
   explicitly omits production run-state and recovery behavior.
7. **Recon-to-testing handoff and inherited constraints:** the ASM coordinator
   does not dispatch discovered assets into web-security sessions. Its child
   sessions do not automatically receive the parent research manifest or a
   shared campaign budget. Add a typed, scope-reviewed asset queue and durable
   parent/child links before claiming end-to-end recon and testing.
8. **ASM model, timeout and completion behavior:** the
   [launcher](capabilities/attack-surface-management/tools/pipeline.py) defaults
   to an OpenRouter Kimi model rather than the selected DeepSeek route and
   always runs an extra lightweight probe after the coordinator result. Worker
   turns have a 45-second timeout and 5–8-step stage caps; incomplete stages
   can still flow into synthesis/completion. Correct these together with
   scoped shared budgets and explicit partial/blocked results. Validator fan-out
   currently handles only high/critical recorded candidates.
9. **Helper models and shared AI state:** some agent frontmatter and the
   self-improvement reflector pin other providers. AI assessment and context
   tools default to shared files, allowing concurrent assessments to overwrite
   state. Inherit the selected model/account route and isolate resource/state
   ownership; distinguish target-model requirements from orchestrator inference.
10. **Local orchestration boundaries:** CLI workflow launch, including
    `ah workflow run --local`, and the session-group endpoint retain platform
    requirements. Plain Python WorkflowHost can execute locally, but durable
    orchestration needs a local state adapter and normal session IDs. A global
    tool pool and capability hooks also do not enforce per-stage scope or
    budgets. See the [source-linked audit](BUG-BOUNTY-WORKFLOW.md#tools-and-scope).

## Prioritized implementation queue

Work on these one by one. Completion means the acceptance check passes, not just
that a skill describes the intended behavior.

| Order | Priority / status | Work | Acceptance check |
| --- | --- | --- | --- |
| **0** | **P0 — complete and verified** | HuntDeck MCP and skill in the existing Services & MCP page; full policy/scope access; disclosed and report analytics tools; private environment configuration. | Contract/MCP and regression tests pass; 31 live read checks succeed through a stdio MCP process; the standard Services detail is connected with all 15 tools. Existing conversations, selected agent/model and integration settings are preserved; only HuntDeck was added. |
| **1** | **P1 — complete and verified** | `/bugbounty` prepares a normal new/current TUI session from a human-selected HuntDeck program/asset; the **Session plan** tab in `/bugbounty` opens the saved complete policy/scope, freshness and limits. | Synthetic API/UI checks cover selection, private atomic storage, unchanged existing conversations/models, idempotence, policy changes, blocked selections, damaged manifests, restart/offline restoration, interrupted metadata persistence, step/time limits and small-terminal navigation. Live catalog/preview reads and the TUI picker are checked without starting target research. No second catalog or parallel run ID is created. |
| **2** | **P1 — managed workflow implemented** | Bind parent/child sessions, test-account references, attacker/victim roles, object-creation requests, isolated HTTP/browser identities and other resources to the same session. Include per-session AI assessment/context storage. | Two synthetic sessions cannot claim each other's profiles, cookie jars, objects or assessment state; role/ownership state and recovery survive browser/runtime failure. Credentials stay in private storage, with references in manifests. |
| **3** | **P1 — managed workflow implemented** | Durable stage checkpoints, blocker reasons and idempotent resume using existing session persistence; shared limits/cancellation and selected model/account inheritance across children, judges and helpers. | Interrupt a fixture at each stage and restart; completed actions are not repeated, uncertain writes reconcile, and blockers show the smallest necessary human action. Quota exhaustion and timeouts preserve partial evidence without silently changing provider or escaping limits. |
| **3a** | **P1 — managed workflow implemented** | Wire ASM discovery into a normalized, scope-reviewed asset queue and per-asset web-security sessions through the existing /bugbounty entry point. Correct launcher model, fallback probes, timeout and incomplete-completion behavior. | Synthetic recon creates sessions only for approved assets; exclusions, narrow selected assets and redirects cannot expand scope. Every child inherits the complete reviewed constraints and shared limits. Timed-out work reports partial status, and validation covers every reportable severity. |
| **3aa** | **P1 — full-scope/native integration implemented; fresh live acceptance pending** | Full active web-scope seeds, per-root BBOT jobs, scoped native SDK/MCP/CLI/script routes and complete registered-component accounting. See the program-scope/tool audit. | Actual BBOT discovery and all permitted web assets retain provenance, exclusions, bounded execution, durable partial work and visible prerequisites; inventory is not proof of 100% execution. |
| **3b** | **P1 — live acceptance remains open; next** | Improve prompt/tool usability and progress within bounded testing batches, then exercise a full lifecycle against an owned application with two owned accounts and a known reproducible finding. Keep partial coverage and real access blockers explicit. | Actual configured-model execution saves coverage incrementally and reaches independent verification, clean replay and exact-version report review; compare each claimed cell with its real control/trigger evidence. Do not treat a runtime-accepted coverage record or a fixture-only report as live security validation. |
| **4** | **P1 — managed workflow implemented** | Mandatory operation × actor × test coverage and evidence/readiness rules. | An incomplete or unjustified matrix cannot complete a phase; excluded/not-applicable/blocked states retain reasons and provenance. |
| **5** | **P1 — managed web verification implemented** | Reuse validators and judges for live validation, independent reproduction and hostile triage; persist receipts before promotion. | A convincing narrative with missing controls, unrealistic prerequisites, missing provenance or failed replay cannot become a confirmed/report-ready finding. Exact finding and evidence versions are reviewed. |
| **6** | **P2 — partial; after live acceptance** | HuntDeck disclosed-record retrieval with provenance, curated validated finding ingestion and surface-specific retrieval; local Ledger/Wiki adapter. | Relevant synthetic API/mobile examples are retrieved without unrelated records; links and validation provenance persist; local reads require no platform login. Missing full text is explicit. |
| **7** | **P2 — local bundle/review implemented** | Versioned human review, requested revisions, revalidation and a reproducible report/PoC/attachment bundle. | Any material revision invalidates the old approval. Only the exact reviewed version can reach manual submission or an explicitly approved write. |
| **8** | **P2 — metadata monitoring/drafts implemented; archive/retest extensions open** | Reuse HuntDeck's report synchronization and needs-you/stale signals for follow-up planning, bounded stale-report retests and draft-only replies. | Follow-up is deduplicated; retest evidence is recorded; no message/support ticket is sent without exact-draft approval. Reuse the existing poller; separately implement any needed activity/image archive. |
| **9** | **P2 — phase/model usage and report links implemented; actual spend open** | Join session/phase/model/token/subscription data to HuntDeck report outcomes. | Synthetic report links produce traceable yield, severity changes and actual-versus-equivalent cost; unknown values are not converted to zero. |
| **10** | **P3** | Remaining surface flows, target-browser fleet/regions, takeover, mobile device leasing and other infrastructure as needed. | Each claimed supported surface has a repeatable isolated evaluation and recovery test; no claim of full coverage from installing a tool alone. |
| **11** | **P3 — local housekeeping** | Implement local session archive/unarchive independently of platform login. | An archived local session disappears from the active list, survives restart and can be restored with its workflow/evidence intact. Live preparation-only cleanup currently encounters the existing platform-only archive boundary; deletion of an empty test session works. |

## Validation scope

HuntDeck contract checks use a mocked OpenAPI service and the actual FastMCP
protocol. They cover policy preservation, filtering, bounds, pagination,
read-only endpoint restrictions, environment precedence and standard service
registration.

Research preparation checks cover interrupted-save recovery, offline session
hydration, policy changes, invalid/excluded selections, private storage,
model/conversation preservation, damaged manifests, limits, timeout approval
cleanup, small-terminal navigation and offline plan viewing.

Controlled checks do not establish live research completeness. A new run needs
its own authorization, evidence, coverage and independent verification.
