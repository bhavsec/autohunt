# Bug bounty workflow

Open **/bugbounty** in the TUI. It replaces /programs and keeps program selection,
the saved plan and workflow execution in one screen. HuntDeck remains the source
of program and report data; ordinary local TUI sessions own execution.

## Run an assessment

1. On **Programs**, select a HuntDeck program, review its complete policy,
   exclusions, scope and freshness. **Entire active program scope** is selected
   by default; the selected asset is only an initial reference. Clear that option
   for a deliberately narrow assessment. Save the plan. This
   opens the saved session's **Workflow** view without starting target requests.
2. Review total steps, requests, duration, asset count, rate and stage limits.
   The saved plan also caps each child turn. Paused/blocked time is excluded from
   the execution-duration allowance, so waiting for access or a quota reset does
   not spend the remaining run time. Choose optional specialist branches,
   required coverage classes and program headers. State-changing requests require
   the explicit owned-data checkbox. Check the policy/limits review checkbox,
   then press **Start**.
3. Follow stage status and child session IDs on **Workflow**. **Pause**, **Resume**
   and **Stop** control owned work. Completed stages are preserved across resume;
   interrupted stages retain their partial evidence and start a fresh child.
   Existing child sessions and traces are accessible through normal /sessions.
   If an allowance is exhausted, review revised values while paused/blocked,
   check the review box and choose **Apply limits**, then **Resume**. Used steps,
   requests, execution time and completed stages are retained. Program rate
   restrictions still apply. A reviewed increase to the saved per-turn ceiling
   archives the prior plan privately before updating it; child limits also stay
   within the global step/time allowance. Scope, credentials, mutation permission
   and model selection cannot be changed by this control.
4. Use **Resources** while paused to add owned actors, reviewed concrete assets,
   authorized local source/artifacts, operation information or justified coverage
   exclusions. Credential records use private environment variable references,
   never passwords pasted into the form. Adding required actors extends operation
   coverage and invalidates affected validation/review state.
5. Inspect **Coverage** for every operation × actor × required test class.
   Missing or blocked cells prevent full completion. Independent assets continue
   when one host is blocked; its blocker stays visible. The operator can
   explicitly defer an asset with disposition excluded and a reason in Resources. An exclusion or
   not-applicable result requires its actual reason; tool availability does not
   establish coverage.
6. On **Findings & report**, review the report and complete evidence manifest.
   Check the exact-version review box and approve that bundle. Submission is
   manual; the workflow has no submission or outgoing-message tools.
7. After submitting, add a **report_link** resource using the platform and its
   report key or HuntDeck ID and the submitted finding_ids. A single eligible
   finding can be linked automatically. **Follow-up** reads current HuntDeck metadata and
   shows needs-you/stale-retest drafts. Linked reports synchronize hourly while
   the runtime runs, with restoration on runtime restart. Refresh is also
   available on demand. No retest, reply or support ticket is sent automatically.

Leaving the screen or detaching Screen does not stop the server-owned workflow.
A runtime restart pauses active research for an explicit Resume; report metadata
monitors restore automatically. To change a reviewed program/scope binding,
prepare a new normal session. The model/account route selected at Start is
retained throughout that campaign.

## Executed stages

```mermaid
flowchart TD
    P["/bugbounty: human program and asset review"] --> S["Private plan, limits, model and session"]
    S --> R["Scope normalization and discovery"]
    R --> E["Enrichment, clustering, recon review and synthesis"]
    E --> Q["Scope-checked concrete asset queue"]
    Q --> M["Per-asset operations and actor mapping"]
    M --> A["Owned access and object preparation"]
    A --> T["Relevant tests and coverage records"]
    T --> F["Focused anomaly follow-up"]
    F --> B["Selected source/package/Android/binary/.NET/AI branch"]
    B --> C["Critic"]
    C --> V["Live verification and controls"]
    V --> I["Independent replay in a fresh child/profile"]
    I --> J["TrajectoryOutcomeJudge"]
    J --> H["Final triage, eligibility, severity and CWE"]
    H --> D["Report bundle and proposed lessons"]
    D --> U["Exact-version human review and manual submission"]
    U --> O["HuntDeck outcome sync and draft follow-up"]
```

The controller reuses ASM's scope, discovery, enrichment, clustering, reviewer,
report-synthesizer and validator agent definitions. It dispatches approved assets
to web-security sessions. It does not call the legacy ASM launcher with its Kimi
fallback and 45-second worker timeout.

The source branch reuses the source mapper, CVE-history, recent-commit/test,
common-vulnerability, supply-chain/config, adversarial-path and final-review
agents. Source-origin candidates use the source finding-validator for independent
replay. Other optional branches reuse their existing specialists and skills within
the selected authorized web/API assessment. Mobile package IDs, source-repository
scope and other non-web asset types are blocked from being misinterpreted as
websites; dedicated standalone contracts remain an extension.

Access preparation uses the declared operation/actor matrix. With only anonymous
operations and mutations disabled, it prepares the existing anonymous actor
without target requests. Authentication and vulnerability checks remain in
testing; this preparation shortcut does not satisfy their coverage cells.

Testing is dispatched in durable batches of at most three operations. Each child
sees its assigned operation matrix and records coverage incrementally. Its
checkpoint covers that batch; the controller still requires every campaign
coverage cell to be resolved. Independent batches continue if one is blocked;
policy/model failures stop the campaign. Existing single-job testing checkpoints
are migrated without discarding their records or evidence.

The [full inventory](reviews/workflow-audit/CAPABILITY-INVENTORY.md) lists the
29 bundles and 143 skills found in the baseline audit. Qualified skills are
loaded on demand through the normal registry. All existing integrations retain
their enabled/configuration state. A missing required service or artifact is a
visible blocker, not a successful skipped assessment.

## Tools and scope

Campaign children use managed HTTP, isolated Chromium, existing skill/reference
reading, HuntDeck disclosed retrieval, local research records and authorized
artifacts. `bounty_components` exposes qualified tools and their original input
schemas, all installed skills/agents, referenced CLIs, packaged helpers, MCP
declarations, hooks and workers. `bounty_tool_call`, `bounty_command` and
`bounty_script` execute applicable native exports in owned processes with
inspected HTTP, private output, shared limits and separate execution evidence.
`bounty_specialist` invokes relevant existing agents with the same model and
budget. Host installers, outgoing messages, submission and opaque inline code
are not autonomous actions. Cryptographic cracking tools are explicitly blocked.
Unconfigured integrations retain their existing enabled/configuration state.

The HTTP path checks the saved assessment mode and active scope/exclusions before each
request and redirect. URL path restrictions also reject decoded traversal out of
a selected prefix. Browser routes apply the same scope, mutation, rate and request
limits; downloads, service workers and WebSockets are blocked in this managed
path. Program-specific required headers are retained. Actor credential headers
are bound to their declared origin. HTTP/browser cookie handoffs retain the
actor identity and private ownership. Replay starts with a fresh cookie/profile
namespace and recreates prerequisites.

HuntDeck's retired scope rows remain in the audit snapshot, but do not grant
permission or override current active assets/exclusions. Policy freshness uses
an authorization fingerprint: observation timestamps and program statistics may
refresh without stopping an unchanged authorization. Actual policy, active
scope, instructions and testing-rule changes still block execution.

Full-program discovery queues every active concrete web seed and uses actual BBOT
passive subdomain discovery across all reviewed registrable roots. Its DNS queries
and provider HTTP reads pass through the owning runtime's request/rate allowance.
The BBOT subprocess has no direct network access. Native HTTPX, Katana, Nuclei,
FFUF and SQLMap calls use the same inspected HTTP path when applicable; raw network
protocols need a separate owned network/lab contract. Nuclei's unmanaged OAST is
disabled. Incompatible BBOT presets/configuration are rejected explicitly.
Neither discovered ownership nor a certificate grants scope permission.

Root jobs retain completed and partial checkpoints. Discovered routes stay leads;
new approved hosts enter the per-asset mapping/access/testing queue. Each testing
child is limited to its assigned asset. Discoveries beyond the reviewed asset
allowance remain deferred and block a full completion claim until reviewed.
Retired, excluded, unsupported and non-web rows remain visible in the scope
inventory rather than disappearing. Existing narrow plans remain narrow; prepare
a new session to expand a saved plan.

**Tools & skills** shows the live catalog and recorded native/skill usage.
Inventory availability is not execution coverage. Disconnected service exports
are not reported as fully enumerated, and artifacts/devices, platform-backed
Ledger/Wiki exports, raw-network workers and unconfigured services retain explicit
prerequisites. Local `bounty_state`/`bounty_knowledge` reads remain available.
See [the integration audit](reviews/workflow-audit/PROGRAM-SCOPE-TOOLS.md).

The full HuntDeck policy/scope is refreshed before stages and at most 60 seconds
between outbound actions. A changed/unavailable policy blocks further work.
Unknown authorization remains a blocker. Structured no-automation rules reject
Start; the human policy review and chosen settings are still required for
free-text program restrictions.

## Owned resources and persistence

All state is anchored to the parent TUI session:

- The existing private **research/plan.json** retains the reviewed snapshot.
- **research/bugbounty.sqlite3** stores campaign settings, transactional stage
  checkpoints, owned resources, operations, coverage, finding revisions,
  validation receipts, execution outcomes, report links and event history.
- Content-addressed private evidence files retain requests/results, browser
  captures, source evidence, report Markdown and the JSON attachment manifest.
- Separate actor cookie files and browser profiles stay under the parent;
  independent replay includes the new child ID in its namespace.
- A process lease prevents duplicate coordinators. Each attempt's child session
  is recorded before dispatch. Child sessions also receive the complete plan.

Files containing state/evidence are private. Campaign secrets are references to
.env/exported variables; actual cookies and response artifacts stay in the
private session directory. Do not commit them to the project repository.

All stages, including read-only reviewers, can inspect saved text responses with
**bounty_read_evidence**. It checks ownership, current scope and content hashes,
and exposes explicit text pagination without new target requests. Reading an
old capture does not produce a fresh verification/replay receipt. Binary
screenshots remain available for human review; their metadata is not treated as
visual analysis by a text-only evidence reader.
Browser captures use the current Chromium viewport with a bounded wait, so an
unfinished web-font load cannot stall the screenshot. A viewport capture may
still show pending or scope-blocked resources; it does not assert a fully loaded
page.

Typical actor resource:

```json
{
  "id": "account-a",
  "role": "user",
  "origin": "https://app.example.com",
  "headers_env": {"Authorization": "TARGET_TOKEN_A"}
}
```

For form-based login, an operator can additionally bind fields_env references
(such as username and password) to the same origin. The browser cannot read an
unbound environment variable or use another origin’s credential reference.

The private TARGET_TOKEN_A value must contain the full header value, for example
Bearer followed by the actual token. Use a separate actor/reference for the
second owned account. The form provides templates for each resource type.

Local artifacts are authorized explicitly with their absolute file/directory
path. The reader prevents traversal outside that supplied root. Static inspector
calls are limited to supported existing read-only file/decompilation tools;
unsupported inspector contracts block rather than run arbitrary commands.

## Coverage and finding gates

An operation declares its URL, method, business purpose, authentication need and
actor set. Required actors extend coverage. A tested cell must reference actual
execution evidence for that operation and actor. Blocked cells remain unresolved;
excluded/not-applicable cells need a reason.

Candidates require observed evidence, realistic prerequisites, demonstrated
impact description and reproduction steps. Verification and replay passes need
separate control/impact evidence from their own child session, explicit controls,
prerequisites and impact. Static files cannot substitute for live replay. Access-
control findings categorized as authorization/IDOR/BOLA also need distinct actors.
The outcome judge audits the replay trajectory against the exact finding and
reviewed policy. Final triage records program eligibility, severity and CWE.

Only findings with current passes for critic, verification, replay, outcome judge
and triage enter the report-ready section. Other candidates remain explicitly
unconfirmed. Content hashes are checked, and changes invalidate approval. Editing
actors, operations or resources queues affected testing/reviews again. A report
bundle can honestly contain zero report-ready findings; it does not assert full
vulnerability absence.

A cancelled/timed-out state-changing request is marked uncertain. Resources
includes an execution-reconciliation form requiring an operator outcome, reason
and evidence. A small operator-supplied response/screenshot file added as an artifact receives
an operator-import evidence ID for this reconciliation. Such imports cannot
substitute for live verification/replay evidence. Resume refuses to blindly
repeat an unresolved write. Finished
stages are not rerun just because the TUI reconnects.

## Report lifecycle and accounting

HuntDeck owns platform polling, report state, timestamps, payments and supported
analytics. The local workflow joins its reviewed bundle to the submitted report
key/ID. Reads paginate within an explicit bound; no missing report or amount is
invented. Needs-you and ten-day stale/gone-quiet signals produce deduplicated
human-reviewed follow-up drafts. Creating a new retest requires current program
review and limits through /bugbounty.

Per-child model/token/estimated API-cost records retain originating stage/model.
Unknown subscription spending stays unknown; equivalent API estimates are not
reported as actual subscription expense. The judge has a reserved step allowance;
its internal token totals are not included in the child usage records.

## Validation and remaining boundaries

The controller, storage, tool contracts and TUI are exercised with synthetic
programs, simulated model turns and mocked HTTP. Separate real-Chromium tests use
loopback-only servers to check actor isolation, HTTP/browser cookie handoff,
clean replay, execution-backed screenshots and blocked egress. No real bounty
program was scanned to validate this implementation.

The executable lifecycle is present. This does not establish comprehensive
coverage of every technology or every skill. Missing credentials/accounts,
unsupported opaque service tools, native/mobile live-replay contracts, managed
physical devices, an OAST/mail/region fleet, cross-session curated knowledge,
attachment/comment archival and actual subscription economics remain visible
extensions in [Gaps.md](Gaps.md). Existing standalone Ledger/Wiki read tools and
CLI workflow launches still have their platform requirements; the managed
workflow uses its own local research adapter and session APIs.

Implementation: [controller](app/server/bugbounty/engine.py),
[private store/scope](app/server/bugbounty/store.py),
[managed tools](app/server/bugbounty/tools.py),
[operator API](app/server/bugbounty/api.py),
[TUI](app/tui/screens/bugbounty.py), and
[workflow checks](tests/test_bugbounty.py).
