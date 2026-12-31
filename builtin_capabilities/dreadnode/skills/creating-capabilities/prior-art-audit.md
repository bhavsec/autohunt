# Prior art audit

Run this audit **whenever research surfaced MCP, library, or tool candidates** for a wrapping decision — *regardless of the eventual shape*. The audit is the *act of looking* at session time; the deliverable is a confident decision the user sees at the Phase 1 checkpoint, not a record encoded in the artifact.

The trail belongs in the session log, not in the capability. A list of "considered X, rejected because Y" baked into the SKILL or manifest goes stale the moment X relicenses, releases, or a new candidate appears; future maintainers should re-do the audit, not trust a snapshot.

Output-gating ("only run this before writing `mcp/<name>.py`") fires too late — agents pre-decide skill-only and skip the audit. The audit's value is the decision quality at the moment of choice.

Audit is per-candidate, not per-capability. A capability where research surfaced three candidates needs three evaluated rows in the Phase 1 findings note even if the final shape wraps none of them.

## Search recipe — five minutes per tool

```sh
# GitHub
gh search repos "<tool> mcp"
gh search repos "mcp-server-<tool>"

# PyPI naming patterns: <tool>-mcp, mcp-<tool>, mcp-server-<tool>

# Registries
# - https://github.com/modelcontextprotocol/servers
# - https://github.com/punkpeye/awesome-mcp-servers
# - Domain-specific lists (ghidra-mcp, binaryninja-mcp, etc.)
```

If `research-capabilities` already produced a candidate list, start there.

## Open the hits — search results are leads, not evaluations

The search returned N candidates; the audit isn't complete until you've **opened each above-floor one**. For each:

```sh
gh repo view <owner>/<repo>              # stars, last commit, last release
gh repo view <owner>/<repo> --json licenseInfo,pushedAt,stargazerCount
# Or fetch the README directly:
curl -s https://raw.githubusercontent.com/<owner>/<repo>/HEAD/README.md
# Or for non-GitHub candidates:
web_extract https://<docs-or-pypi-page>
```

You're looking for: license, last release date, stars, the tool list (the README's "tools" / "API" section), surface coverage vs. yours.

A row in the decision table without "I opened the page" behind it is a guess. The single most common audit failure is *"I searched and saw N candidates"* followed by no actual page reads — the apk-vuln-hunter run hit this exact pattern (search returned `zinja-coder/apktool-mcp-server` + 3 others, none opened, none evaluated, none cited).

If a candidate is below the maturity floor, one line of notes is enough. If it's at or above the floor, the row needs real evaluation — stars, license, surface coverage — not a snippet quote.

## Maturity floor

A public wrapper is a serious alternative if **any** of:

- ≥100 stars on the primary repo, **or**
- a release in the last 12 months, **or**
- pip-installable from PyPI under a permissive license (MIT / Apache-2.0 / BSD).

Below the floor: note its existence in the findings note; not a real alternative. Above the floor: the bespoke version needs a defensible reason at decision time. "We didn't know" is not one — the search above is the check.

## Surface coverage

Read the upstream's tool list. Map ours to theirs:

- **Superset** — upstream covers everything yours does plus more. Adopt.
- **Partial** — identifiable gap. PR upstream, wrap upstream and add the missing pieces locally, or keep bespoke with the gap recorded.
- **Disjoint** — same tool, different surface entirely. Keep bespoke, record what differentiates.

"Ours is read-only by default" is a differentiator; "ours uses snake_case" is not.

## Decision table

One row per MCP. Worked example from a real audit (windows-reversing):

| MCP | Upstream candidate | Stars / last release | License | Surface coverage of ours | Decision |
|---|---|---|---|---|---|
| ghidra | `clearbluejar/pyghidra-mcp` | 270★ / Feb 2026 | Apache-2.0 | superset (also callgraph + semantic search) | **adopt via uvx** |
| pe-triage | `eversinc33/TriageMCP` | 8 commits / no license | none | partial (has YARA/DIE, missing capa+FLOSS combo) | keep bespoke — license blocker |
| qiling | none found | — | — | — | keep bespoke — greenfield |

Three decision shapes:

1. **Adopt.** Use upstream via `uvx` / `pip`. Delete the bespoke MCP. Update `mcp.servers`. Sanity-check the agent posture against the wider surface.
2. **Keep bespoke, with reason.** License blocker, missing surface, materially different semantics. The reason lives in the session findings note, not in the artifact — a future maintainer should re-run the audit, not trust a stale note.
3. **Keep bespoke, greenfield.** No public wrapper. Next audit re-searches.

## Verify differentiator claims before writing them

When you write "no upstream wrapper exists" or "no Windows host required" or "first MCP for X", that's a hypothesis to verify, not a conclusion. A five-minute `gh search` either confirms or turns it into a `duplication` finding. A differentiator that's also true of the upstream is meaningless — read the upstream's README first.

## When to re-run

- Before promoting from `capabilities-internal` to the public catalog — the upstream may have shipped while you polished.
- Before a major version bump — if you're touching the surface anyway, five minutes.
- When a contributor adds a sibling MCP wrapping the same toolchain — audit both.
