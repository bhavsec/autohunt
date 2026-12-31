# References and depth

Read this whenever SKILL prose will contain URLs that point at material the agent might need to reference: OWASP categories, MITRE / ATT&CK technique IDs, CWE / CVE entries, RFCs, NIST controls, vendor write-ups, knowledge bases (Check Point, Unprotect, Intezer, SANS posters), framework standards. Any URL the agent could plausibly fetch *is* a reference under this rule.

The agent **cannot fetch URLs mid-workflow**. A skill that names sources by URL as load-bearing must carry the content, not just cite it.

## The test: cite or carry?

For each source the skill names, ask: *can the agent do the work reading only local files, never reaching for the URL?*

- **Yes** — the local distillation is doing its job.
- **No, but the skill's scope is honestly narrowed** to what the local file covers — also fine.
- **No, and the prose promises broader depth** — this is `hollow-reference`. Pick a valid shape below.

The threshold isn't a fixed ratio; it's whether an agent reading only the local file has enough. If the cited source covers 80 techniques with C + asm + bypass per entry and the local file has 13 prose entries where the "Bypass" column is a noun phrase ("hook to return 0", "dump at OEP"), it's a bibliography.

## Three valid shapes

### 1. Inline distillation, working depth

Each technique gets the detection signal, the bypass code (not the noun phrase), the false-positive notes. Bar: sibling-quality skills like `cspt-xss` at 600+ lines for *one* bug class, with framework-by-framework pipelines and copy-paste payloads.

Use when the source is a small, dense set of techniques and the licensing allows it.

### 2. Local mirror + grep

Snapshot the source into `references/external/<source-slug>/`. Required structure:

- `references/external/<source-slug>/SOURCES.md` — per source: URL, authors, license, posture, snapshot date.
- `references/external/INDEX.md` — topic / technique-term → file map, optimized for `grep -rln`.
- The SKILL inlines the grep pattern at **each phase** that reaches for depth, not once in the top section. A pointer only at the top breaks for any agent that skims to Phase 4.

```sh
# At the point of decision in SKILL.md:
grep -rln <term> references/external/<source-slug>/
```

Use when the source is too large to inline, or the agent reaches into many parts of it during a single run.

### 3. Honest scope-down

The skill covers only what it carries. Unfetched depth is excluded from the description, not promised in prose. A 100-line `windows-anti-debug.md` is fine *if* the SKILL scope says "operational coverage: the four APIs in `install_antidebug_bypass`, UPX unpacking; for everything else, reach for upstream tooling."

## Cold-start discoverability

```
agent body (always in system prompt)
  → SKILL.md (auto-attached via agent skills:)
    → references/INDEX.md (on-demand Read)
      → references/external/<source>/<file>.md (on-demand grep / Read)
```

At each hop: *if the agent stops here, does it know what's at the next hop?* Broken-link signs:

- Agent body never mentions `external/` or the grep pattern → the mirror is invisible.
- Top-section-only pointer in SKILL.md → broken at Phase 4.
- `INDEX.md` that doesn't actually map terms → forces blind grep.

The fix is mechanical: inline `grep references/external/<dir>/ <term>` at each decision point. A 1k-line mirror that's well-surfaced beats a 50k-line mirror that's unreachable.

## License posture for mirrored content

Record per source in `SOURCES.md`:

| Source class | Posture |
|---|---|
| Permissive (MIT / Apache-2.0 / BSD / CC-BY) | Mirror with attribution. |
| Copyleft (GPL-3.0 / AGPL) | Do not embed source in a permissively-licensed capability. Mirror README + technique-to-file map only; clone-on-demand for the source code. |
| Research / blog content without explicit license | Cache for development use under fair use, attribute. Do not redistribute if promoting to a public catalog. |
| CC-BY-NC-SA | Mirror with attribution + per-source license note. NC fits internal-only tools. |

If the capability is in a private repo (`capabilities-internal`, never `--publish`), fair-use caching is broadly defensible. **Before any future promotion to a public catalog**: replace mirrors lacking distribution permission with on-demand fetch, drop GPL content, confirm NC matches the deployment context. A `SOURCES.md` written at snapshot time makes that audit a 30-minute job.

## `SOURCES.md` entry

```markdown
## <source-slug>

- URL: <canonical URL>
- Authors: <names / org>
- License: <SPDX identifier, or "no explicit license — fair use cache only">
- Posture: <mirror-with-attribution | mirror-map-only-clone-on-demand | dev-cache-do-not-redistribute>
- Snapshot date: <YYYY-MM-DD>
- Notes: <coverage, version, etc.>
```

## `INDEX.md` entry

Term → file, grep-friendly:

```markdown
# External references — index

## Anti-debug
- IsDebuggerPresent: check-point/anti-debug/isdebuggerpresent.md
- NtQueryInformationProcess: check-point/anti-debug/ntqueryinformationprocess.md

## Anti-VM
- VMware artifacts: check-point/anti-vm/vmware.md
```
