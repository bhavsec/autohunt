# Quality bar

What "good" looks like per surface, plus the self-checks that catch the failures that ship most often.

## Premise sentence — before any file gets written

Say this out loud:

> *"This capability serves user X doing workflow Y, wraps tool Z (canonical / acceptable / questionable), structured as W (skill / MCP / Python toolset / agent), grounded in methodology M (current / dated / N-A)."*

If you can't, scope isn't decided. Common smells the sentence catches:

- "Could be useful for…" — no concrete user. Downscope or drop.
- "wraps `<side-tool>` because I happened to know it" — practitioners reach for something else. Wrap the canonical tool, or have a real reason at decision time (license, gap, speed).
- "Python toolset" when bash + a CLI is enough. Cheapest valid shape wins.
- "methodology: none" in a domain with ATT&CK / OWASP / CIS / NIST — see `methodology-grounding.md`.

## MCP servers

- Action-verb tool names. `dump_process` reads cleanly; `volatility_pslist` doesn't. Disambiguate siblings (`dump_process` / `dump_module` / `dump_handle`, not three `download_*`).
- Uniform return shapes within a family. All `str`, or all `dict[str, Any]`. Unions force pattern-matching.
- Raise for failures. No `{"error": "..."}` unions — FastMCP surfaces exceptions cleanly.
- Plain dicts, null-omitted. Drop `None`/`""`/`[]`/`{}`; keep `0` and `False`.
- Long-running operations have an extendable timeout with a documented failure mode.
- `mcp/test_server.py` exists and exercises tool registration plus pure helpers. Pattern: sibling MCPs in the repo.
- If a public MCP wraps the same tool above the maturity floor, the bespoke version needs a defensible reason at decision time — license, missing surface, different semantics. See `prior-art-audit.md`.

## Agents

- Frontmatter matches body. Skills the body names by reference live in `skills:`. The runtime surfaces skills via `skills:` only — prose mentions don't load anything.
- `model: inherit` + no `tools:` gate + no `skills:` list = the body is effectively a skill. Either lean in (bind, gate, pin, write rules only an agent expresses — operating posture, evidence rules, tool-priority order) or drop it.
- Use `tools:` to gate when posture is restricted (DFIR, recon, audit).

## Skills

- Description triggers, body teaches. ~200 chars. Front-load the verbs and nouns the user types. Cover formal and casual phrasings.
- Body shape matches the work: research (hypotheses + how-to-test), integration (workflow + invocations + interpretation), process (recipe + validation gates).
- Explain *why*. Heavy MUST/ALWAYS/NEVER undertriggers — the model adapts to context when you give it the reason.
- Bundle reference detail and scripts beside `SKILL.md`. Don't inline everything; don't cite depth you don't carry (`references-and-depth.md`).
- Cite domain standards by URL at points of decision (`methodology-grounding.md`).
- Every tool name in the skill prose appears in the MCP's `tools/list`. Names the MCP never exposed aren't drift — they were invented at authoring time.
- For multi-phase skills, the grep/load pointer to `references/external/` lives at *each* phase that reaches for depth, not just the top section.

## Tools (Python)

- Type-annotated public functions. `Annotated` descriptions only when they inform.
- Async for I/O-bound, sync for pure-CPU.
- `truncate=` on tools with long output (default offload ~30k chars).
- `catch=` only when the model can recover; otherwise let exceptions abort.
- No mutable default args.

## Workflows

- Use a workflow for a bounded pipeline with a start, typed stages, and a result. Use a worker for a
  long-lived runtime event reactor.
- One module-level `Workflow` per file, listed explicitly under `workflows:` in the manifest.
- Every step is `async def`, accepts `(ctx, event)`, and has a concrete return annotation.
- Exactly one step consumes `StartEvent`; every branch reaches `StopEvent`.
- Fan-out producers set `materialization_cap`; consumers set `max_concurrency`.
- Fan-out joins use `Collect`; never read a fan-out step through `ctx.result()`.
- Literal `ctx.agent()` names resolve to files in `agents/`.
- V1 workflows contain no approval gates and do not promise recovery or active-step cancellation.
- Plain-step retries are bounded and safe to repeat; agent steps remain single-attempt in V1.
- `dn capability validate . --strict` checks structure; `dn capability push . --skip-upload` performs the
  workflow compile without publishing. Both must pass.
- Execute plain-step control flow through `WorkflowHost`, asserting results for success, empty input,
  failure, and each branch. Use the examples in `assets/workflows/` as small, runnable references.

## Manifest

- `description` — concrete; what the capability *does*.
- `name` — matches `^[a-z0-9][a-z0-9-]*$`. Honest scope: `forensics` that only does memory forensics is `memory-forensics`.
- `checks:` for hard prerequisites — surface failures in the TUI, not mid-tool-call.
- `dependencies.python:` only for sandbox installs; PEP 723 inline scripts handle local.
- `dn capability validate ./<path> --strict` is necessary, not sufficient. Green is syntax-clean, not quality-clean.

## Self-verify — before declaring done

The single most under-done step. Drift accumulates in three places at once after refactors: docstrings, SKILL tool-name vocabulary, reference-file kwargs. Boot the surface and verify.

**1. Boot the MCP, list its tools** (stdio JSON-RPC). Tool count matches the docs and skills.

**2. Grep SKILL prose for tool names, diff against `tools/list`**:

```sh
grep -oE '\b[a-z_][a-z0-9_]*\b' skills/<x>/SKILL.md | sort -u
```

Real failure: a `binary-analysis` SKILL cited `ghidra_analyze` / `ghidra_list_functions` / `ghidra_decompile` / `ghidra_strings`; the actual `pyghidra-mcp` surface had `import_binary` / `list_project_binaries` / `search_symbols_by_name` / `decompile_function` / `search_strings`. Zero overlap — every agent following Phase 5 issued invalid tool calls.

**3. Exercise one tool against the real CLI / API.** A `status` / `info` / `list_*` call plus one side-effecting tool. Catches schema drift and broken arg plumbing.

**4. Verify side effects honor their kwargs.** `output_dir` arg that silently dumps to cwd is the canonical bug.

**5. Run the fallback path.** A docstring promising `python -m foo` when `foo` isn't on PATH is dead code if the package has no `__main__`.

## Post-rename grep — after every refactor

Markdown callers don't fail a build. Deleted names rot quietly in SKILL prose, agent bodies, reference files, and test fixtures. For each deleted name:

```sh
git grep -n 'mcp/qiling\.py\|qiling_' -- '*.md' '*.py'        # module + tool prefix
git grep -nE '\bqiling_(emulate|dump_at_api|api_trace)\b'     # specific tools
git grep -n 'bypass_antidebug='                               # specific kwargs
```

Real failure: a commit deleted `mcp/qiling.py`; six `bypass_antidebug=True` references survived in a reference file, one `qiling_api_trace` reference in another, and a test fixture still importing the deleted module — caught only via explicit grep, not at any earlier stage.
