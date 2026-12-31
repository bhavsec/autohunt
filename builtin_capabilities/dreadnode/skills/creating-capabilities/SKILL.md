---
name: creating-capabilities
description: Use when the user asks to build, scaffold, or improve a capability, skill, tool, MCP integration, agent, or workflow; describes a multi-step pipeline in natural language; or wants to package domain work for reuse.
---

# Creating Capabilities

A capability packages tooling and methodology so an agent can apply it on demand. Most of the time the user is not asking you to publish an artifact — they are asking you to **tool up for the next hour of work**. Treat that as the default. The ship-it-for-others arc is still here, but it's a second mode you reach for only when the user explicitly wants to polish, review, and publish.

Two modes:

- **Fast path** — "I want to do X." You scout, pick a shape, write the thinnest skill that helps, load it into the current session, and do X. The capability is the receipt of the work, not the point of the work.
- **Ship-it path** — "I want to build a capability for team X that does Y." You draft, test against realistic prompts, iterate, and publish.

The fast path is the default. Drop into ship-it only when the user asks, or when a scratch capability has proven itself and the user wants to promote it.

For a workflow-only request in an existing capability, go directly to `workflows-authoring.md`.
It includes small runnable examples under `assets/workflows/`. Inspect the capability's existing
agents and tools first; research external tooling only if the pipeline needs something it lacks.

## References, at a glance

The `references/` directory is auto-synced from `docs.dreadnode.io`. Read on demand at the decision points called out below; do not pre-load.

| Question | Read |
|---|---|
| What goes in `capability.yaml`? | `references/capabilities/manifest.md` |
| What syntax does a skill / tool / MCP server / agent use? | `references/capabilities/{skills,tools,mcp-servers,agents,workers}.md` |
| How do I build a typed multi-step pipeline? | `workflows-authoring.md` (example selection and local smoke test), then `references/capabilities/workflows.md` |
| How do I write a *good* skill? | `references/capabilities/writing-skills.md` |
| How do I scaffold, install, or publish? | `references/capabilities/{quickstart,installing,publishing}.md` |
| What tools does every agent already have? | `references/tui/default-tools.md` |
| Programmatic SDK surface (`dreadnode.Capability`, `Agent`, `tool`) | `references/sdk/{capabilities,agents}.md` |
| Evaluation-driven improvement workflow | `references/optimization/capability-improvement.md` |

Hand-written companions sit next to this skill. Load on demand at the hooks called out in the body.

Quality bar — applies to every capability:

- `quality-bar.md` — per-surface bars (MCP / agents / skills / tools / manifest), premise sentence, self-verify recipe.
- `references-and-depth.md` — whenever SKILL prose names sources by URL: OWASP categories, MITRE/ATT&CK technique IDs, CWE/CVE entries, RFCs, NIST controls, vendor write-ups, or any external knowledge base.
- `prior-art-audit.md` — whenever research surfaced MCP / library / tool candidates, even if the shape ends up skill-only. Session-time decision check; the deliverable is a confident choice, not a recorded note.
- `methodology-grounding.md` — when the domain has a canonical taxonomy (ATT&CK, OWASP, CWE, CIS, NIST, …).

Situation-specific:

- `workflows-authoring.md` — the request describes a bounded multi-step pipeline, fan-out, branching, joins, or asks to build a workflow from natural language.
- `promoting-capabilities.md` — scratch capability earned its keep; user wants to share it.
- `capability-improvement.md` — optimizing beyond agent `instructions` (stack-aware mutation across skills, prompts, tool rules).
- `runtime-default-capability.md` — how the bundled `dreadnode` capability fits into the runtime.

The sibling `research-capabilities` skill owns the "what's out there" research mechanic. Invoked from Step 2 of both paths; also valid standalone for "what tools exist for X" without committing to build.

---

## Fast path: tool up and go

Use when the user's ask is "help me do X" or "build a capability so I can do X." Goal: get them doing X as quickly and effectively as possible.

### 1. Restate the work in one sentence

Confirm you understood. Do not interview.

> "Got it — you want to sweep your Packagist extensions for leaked secrets in old image tags. Let me find the right tools."

If the domain is actually ambiguous, one clarifying question — not three.

Land the premise in one sentence — *user X doing workflow Y, the tool that owns this work, the cheapest valid shape*. If you can't, scope isn't decided yet. See `quality-bar.md` for the full sentence and the smells it catches.

### 2. Research the space — invoke `research-capabilities`

Hand off to the `research-capabilities` skill. It owns the parallel query fan-out (methodology, CLIs, MCP servers, existing Dreadnode capabilities, recent signal), provenance tiers, and the fixed output shape. Target is ~30–60 seconds and a confident recommendation.

The recommendation you get back drives Step 3. If `research-capabilities` returns "not enough signal," stop and surface that to the user — don't fabricate a shape.

Quick sanity rules that apply regardless:

- Methodologies beat greenfield design. A respected write-up that already encodes the workflow is worth more than any tool.
- An expert CLI + bash beats a new Python wrapper almost always. A capability that ships ten thin Python tools around CLIs the agent could have called directly is a maintenance liability — the wrappers go stale and the schemas drift.
- MCP is worth it when the agent will call the same operation many times in a run, or when the CLI is genuinely awkward (GUI tools, stateful sessions, structured outputs that don't survive a pipe).
- **Python `@tool` is the last fallback, and it must be `async def` for any I/O.** Subprocess calls (`subprocess.run`, blocking `requests`, sync file scans against large trees) belong behind `async def` + `asyncio.create_subprocess_exec` / `await asyncio.to_thread(...)`. Sync tools work because the runtime offloads them to a thread, but that's a safety net — `async def` is the supported shape and what the rest of the SDK is built around. See `references/capabilities/tools.md`.
- Never auto-install external MCP servers or skills you haven't eyeballed. The shortlist from research is a recommendation, not a dependency graph.
- **If research surfaced a Dreadnode capability that already targets this workflow** — default to extending it (new skill, added tool, version bump), not shipping a parallel. `dn capability pull <name>` reads its source; the merge-vs-fork decision goes in the manifest description if you ship a new one.

Two checks before any code lands, fast-path or not:

- **Research surfaced any MCP / library / tool candidates** → produce the decision table from `prior-art-audit.md` *even if the shape ends up skill-only*. Each candidate gets a row with stars / release / license / surface coverage / decision. The table lives in the Phase 1 findings note (so the user can redirect); it does not get baked into the artifact, which would only go stale.
- **The domain has a canonical taxonomy** (ATT&CK, OWASP, CWE, CIS, NIST, MASVS, ATLAS) → work through `methodology-grounding.md` and cite by URL at the points of decision. Five minutes; sets the prose's grounding for the life of the capability.

### 3. Decide shape, then surface it — ── CHECKPOINT ──

```
Does the request describe a bounded pipeline with named stages and a result?
  YES → read workflows-authoring.md; use a workflow, plus only the agents/tools it needs.
  NO  → Can the agent do this with bash + an existing CLI?
    YES → a short skill teaching the methodology is enough. Stop here.
    NO  → Is there a trustworthy MCP server or library?
      YES → reference it in the manifest, skill teaches the workflow.
      NO  → write a minimal tool. Prefer MCP when the call shape is awkward
           from bash (stateful session, structured output, GUI helper).
           If Python: `async def` only — `subprocess.run` and blocking HTTP
           in a sync @tool stall the agent runtime. Keep it scoped to this
           session. Only consider a custom agent definition if the default
           agent's posture is genuinely wrong.
```

Most fast-path capabilities bottom out at the first arrow: one skill, no custom tools.

**Before writing any files**, surface the decision in one short message:

> "Found: existing `<sibling>` capability covers some of this; canonical methodology is `<framework>`; upstream MCP candidates `<list>` (decision: skip / adopt / wrap). Going to build a `<shape>` scoped to `<workflow>`. Redirect before I write?"

Wait for the user to redirect or confirm. This is one text message, not an interview — fast-path still moves fast. The checkpoint exists because the apk-vuln-hunter run shipped a duplicate of an existing capability and a parallel to four unevaluated MCP candidates; one surface-it-to-the-user moment catches both classes of miss.

Skim `quality-bar.md` for the section matching whichever surface you landed on.

### 4. Write the thinnest shape that helps

Don't reach for `dn capability init`'s full scaffold unless you're already in ship-it mode. A fast-path capability is usually:

```
scratch-<slug>/
├── capability.yaml       # 4 lines: schema, name, version, description
└── skills/<slug>/
    └── SKILL.md          # half a page — workflow, invocations, what to look for
```

If Step 3 selected a workflow, edit the target capability instead of creating a scratch skill. Follow
`workflows-authoring.md`: inspect its agents and manifest, surface the event graph, add one workflow
module, and compile it with `dn capability push . --skip-upload`.

Two ways to bootstrap:

- `dn capability init scratch-<slug> --with-skills`, then delete `agents/example.md` and anything else you don't need. You're left with manifest + one skill.
- Or hand-write the two files directly in the user's working directory.

To load it into the current session, either:

- `dn capability install ./scratch-<slug>` — symlinks into `~/.dreadnode/capabilities/`, live edits, easy to uninstall.
- Or set `DREADNODE_CAPABILITY_DIRS=./` so the runtime picks up any capability folder in the working tree without touching the user-local store.

For skill-writing craft, read `references/capabilities/writing-skills.md`. If the agent already knows the tool well (common CLIs), a skill of 40 lines is plenty — resist the urge to write a manual.

Before writing skill prose, read whichever applies:

- SKILL prose will contain URLs to OWASP / MITRE / ATT&CK / CWE / CVE / RFC / NIST / a vendor write-up → `references-and-depth.md`.
- Working in a domain with a canonical framework → `methodology-grounding.md`.

### 5. Do the work — expect 2–3 iterations

Run `/reload` in the TUI so the session picks up the new capability, then run the user's actual request. The session is the test.

**First pass is rarely final.** Expect 2–3 `/reload` → run → read transcript → edit cycles before the skill helps the agent produce clean work. The symlink install means your edits are already on disk; `/reload` re-reads the capability registry so they take effect on the next turn. If the *first* pass passes cleanly, you under-tested — run a second, harder prompt.

Read the transcript, not just the final output. Intermediate steps reveal wasted effort and skipped decisions.

If the capability ships an MCP, run the self-verify recipe in `quality-bar.md` before declaring done.

Two patterns worth watching for:

- **The agent ignores the skill.** Description is likely the culprit — rewrite the "Use when…" line with the user's actual phrasing. Skills undertrigger more often than overtrigger.
- **The agent uses the skill but re-derives the workflow each time.** The body has too much preamble and not enough working instruction. Cut the preamble; the agent already knows the domain.

### 6. Offer to promote — only when it worked

At a natural stopping point, if the capability earned its keep:

> "This worked on the first three tags. Want me to flesh this out into a proper capability you could share? I'd tighten the description, add a couple of test prompts, and set up the publish path."

If yes, see `promoting-capabilities.md` for the upgrade path, then jump to the ship-it section below. If no, leave the scratch capability where it is — the user can delete it, keep it as a workbench, or come back to it later.

Do not push this. Most scratch capabilities should stay scratch.

---

## Ship-it path: authoring a shared capability

Use when the user explicitly wants to design, polish, and publish a capability for reuse — their team, their org, the public catalog. Also use when a scratch capability from the fast path has proven its value and the user wants to promote it (see `promoting-capabilities.md`).

The difference from the fast path is posture: a shared capability is built across **phases with checkpoints and a loop**, not in one continuous turn. The default agent failure here is "I'll one-shot this" — research → write → ship in a single session, no surfaced findings, no iteration. The phase structure exists to prevent that.

```
Phase 1 — Gather & Propose (no writes)   → CHECKPOINT to user
Phase 2 — Bootstrap minimal (first writes, narrow scope)
Phase 3 — Iterate (LOOP, 3–5 passes expected)
Phase 4 — Harden
Phase 5 — Ship
```

### Phase 1 — Gather & Propose (no files written)

This phase is research and proposal *only*. The agent should not call `dn capability init`, `write`, or any file-write tool during this phase. Output is one structured message to the user.

**Gather:**

- Invoke `research-capabilities` with a wider lens — methodology, CLIs, MCP candidates, recent signal.
- Run the discovery surface: `dn capability list --search "<keywords>" --include-public`, `dn capability info <name>` on hits, `dn capability pull <name>` to read source on the most relevant sibling.
- For each MCP / library / tool candidate research surfaced, **open the hits** (`gh repo view`, README, license) and build the decision table from `prior-art-audit.md`. Candidates skipped without opening need at least a "didn't pursue because — " line.
- If the domain has a canonical taxonomy (ATT&CK, OWASP, CWE, CIS, NIST, MASVS, ATLAS), work through `methodology-grounding.md` and pin the URL anchors you'll cite.
- Identify **target samples** for testing — what real APK / image / repo / dataset will you validate against?

**Propose:** assemble a single findings note for the user with these sections:

```
PREMISE
  user X / workflow Y / tool Z / shape W / methodology M (one sentence)

CANDIDATES
  per-MCP/lib/tool decision table from prior-art-audit.md
  (stars, release, license, surface coverage, decision)

SIBLINGS
  what dn capability list --search returned
  recommendation: extend / fork / replace existing capability X (with reason)

METHODOLOGY
  framework + URL anchors that will appear in the SKILL prose

PROPOSED SHAPE
  manifest + N skills (named) + M MCPs + agents (or none)
  decision tree path taken

SCOPE
  in:  <workflows the capability will cover at v0.1>
  out: <workflows explicitly deferred to a later version or upstream>

TARGET SAMPLES
  what real artifact(s) we'll validate against during Phase 3
```

── **CHECKPOINT** ── Surface the findings note to the user. Wait for redirect. Common redirects:

- *"That existing capability is what I meant — extend it instead of forking."*
- *"Scope down to just the network and platform categories for v0.1."*
- *"Adopt the upstream MCP rather than going bash."*
- *"Add a different target sample I care about."*

Do not proceed to Phase 2 without an explicit go-ahead. "I didn't hear back so I assumed go" is the failure mode this checkpoint exists to prevent.

### Phase 2 — Bootstrap minimal (first writes)

First files land here. Build *narrow* — the smallest valid capability that does the **one workflow you'll validate against the first target sample**. Not the full scope from the findings note; the scope expands in Phase 3.

- `dn capability init <name>` with `--with-skills` if skills are in the shape (almost always).
- Trim the scaffold — delete `agents/example.md` and the example skill. Empty subdirs rot.
- Write the manifest + **one skill** covering the narrowest workflow from the scope statement.
- If the approved shape includes an authored workflow, read `workflows-authoring.md`, add one
  `workflows/<name>.py` module, and list it explicitly in `capability.yaml`.
- `dn capability install ./<name>` to symlink into `~/.dreadnode/capabilities/`. Edits are live.
- For skill-writing craft, read `references/capabilities/writing-skills.md`. If the SKILL prose will name URLs (OWASP / MITRE / CWE / vendor write-ups / RFCs), also read `references-and-depth.md`.
- `quality-bar.md` has per-surface bars for whichever surfaces you committed to. The agents section especially: `model: inherit` + no `tools:` gate + no `skills:` list = the body is effectively a skill. Either lean in or drop the agent.

**Validate the minimal cut** on the *first* target sample from the findings note:

- `/reload` in the TUI.
- Run a realistic prompt against that sample.
- Read the transcript.

Done when: the agent produces good work on this one case. If it doesn't, fix the skill *before* expanding scope — symptoms only get harder to read when more surface is added.

### Phase 3 — Iterate (LOOP, 3–5 passes expected)

This phase is a loop, not a step. Most ship-it capabilities converge in 3–5 passes; finishing in one is a red flag (you under-tested), finishing in ten means you're patching instead of fixing.

**Each pass:**

1. Pick the next target sample or surface from the scope statement.
2. Write the prompt that should exercise it.
3. Run it.
4. Read the transcript — not just the final output. Intermediate steps reveal wasted effort and skipped decisions.
5. Edit the skill at the decision points where the agent went off-track. *Add a sentence explaining why, not a paragraph of new rules.* Cut what isn't pulling weight.
6. If repeated work appears across runs, drop it in `scripts/` and have the skill call it.

**Loop exit conditions — both must hold:**

- Target prompts pass on the surface you committed to.
- Complexity is *decreasing* across passes (line count, rule count, prose density).

If complexity is *increasing* over passes, the iteration is patching. Stop, go back to Phase 1, re-examine premise and scope.

### Phase 4 — Harden

The capability works on real targets. Now make it survive the next reader.

- Run the **self-verify recipe** in `quality-bar.md` — boot any MCP, `tools/list`, grep SKILL prose for tool names the MCP doesn't expose, verify side-effecting tools honor their kwargs, exercise the fallback paths the docstrings promise.
- **References-and-depth scope statement** — if the SKILL cites external URLs, decide consciously between inline-distill / `references/external/` mirror / honest scope-down and make the choice visible in the SKILL prose. Implicit scope-down is fine on the fast path; explicit is the bar for ship-it.
- **URL verification** — `curl --head` every citation. 404s are worse than no citation.
- **Post-rename grep** — if anything was renamed during Phase 3, grep the *entire capability tree* (not just Python imports — SKILL prose, agent bodies, reference files, test fixtures).

Done when: the recipes pass with no findings.

### Phase 5 — Ship

- `dn capability validate ./<name> --strict` clean.
- For capabilities with workflows, run `dn capability push ./<name> --skip-upload`; structural
  validation alone does not compile workflow graphs.
- `dn capability push` to publish. `dn capability --help` covers visibility, versioning, and CI sync.
- If promoting from a scratch capability, see `promoting-capabilities.md` for the upgrade pattern.

For evaluation-driven scaling beyond Phase 3's manual loop — formal datasets, scorers, the optimization loop — read `references/optimization/capability-improvement.md`. The hosted `dn optimize submit` path currently mutates only agent `instructions`; for stack-aware improvement across skills, prompts, and tool rules, read `capability-improvement.md`.

---

## Common pitfalls

- **Over-scaffolding on the first pass.** A Python toolset, an MCP server, a custom agent, and three skills before the user has done the work once is a cathedral when you need a tent.
- **Implementing a bounded pipeline as a worker.** Workers react to runtime events; workflows provide typed stages, a run graph, and per-step sessions. Read `workflows-authoring.md` before choosing.
- **One-shotting the build.** Research → write → ship in one continuous turn, no checkpoint, no iteration loop. Ship-it has phases for a reason; the apk-vuln-hunter run is the cautionary tale (forked over an existing capability, never evaluated four MCP candidates, premise sentence appeared only in the final report).
- **Duplicating reference docs.** If it's in `--help` or a file the agent can read, point at it.
- **Promoting a scratch capability that didn't actually work.** Fix or discard — don't paper over with polish.
- **Citing without carrying** — SKILL names OWASP categories, MITRE technique IDs, CWE/CVE entries, RFCs, vendor write-ups, or framework standards by URL but doesn't carry the depth locally → `references-and-depth.md`.
- **Research surfaced candidates that never got evaluated** → `prior-art-audit.md`. Open the hits at session time so the Phase 1 checkpoint surfaces a real decision to the user. The trail belongs in the session log, not the artifact.
- **Skipping methodology grounding in a domain that has one** → `methodology-grounding.md`.
- **SKILL teaches tool names the MCP doesn't expose** → self-verify recipe in `quality-bar.md`.
- **Discovering "capabilities" by `ls ~/.dreadnode/capabilities/`.** That's only what's locally installed. Use `dn capability list --search "<keywords>" --include-public` to query the org and public catalog; `dn capability info <name>` and `dn capability pull <name>` for details.
- **Shipping a parallel capability when a similar one already exists in the catalog.** Default is extend, not fork. On the rare occasion fork is correct, the manifest description should describe what the new capability *is* (forward-looking positioning), not catalogue what it isn't.
