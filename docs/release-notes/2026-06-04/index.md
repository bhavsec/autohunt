# June 4, 2026

Source: [https://docs.dreadnode.io/release-notes/2026-06-04/](https://docs.dreadnode.io/release-notes/2026-06-04/)

<a id="_top"></a>

> Binary analysis capability replaces windows-reversing with cross-platform PE/ELF/Mach-O support

[← All updates](../index.md)

Binary analysis capability replaces windows-reversing with cross-platform PE/ELF/Mach-O support

7 new5 improved10 fixed

The binary-analysis capability lands this week with cross-platform support for PE, ELF, and Mach-O — replacing the older windows-reversing bundle.

<a id="new"></a>

## New

- **Binary analysis capability (cross-platform).** A new `binary-analysis` capability replaces `windows-reversing` with PE/ELF/Mach-O support, an expanded Ghidra MCP server, and a consolidated 8-phase analysis skill.
- **Bulk evaluation log download.** You can now download all sample logs from an evaluation as a single ZIP bundle instead of exporting one sample at a time.
- **Dashboard workspace toggle.** The dashboard now has a toggle to filter activity between your personal workspace and the full organization view.
- **Billing purchase receipt downloads.** Org owners and admins can now download receipts for individual credit purchases from the billing settings page.
- **Conditional MCP header omission.** MCP server headers can now be marked `optional: true` so unset env vars omit the header entirely, letting OAuth run as the default without a separate wrapper capability.
- **New end-to-end guides.** Two structured guides — “Building a Capability” and “Red Teaming a Model” — replace several older scattered deep-dive docs.
- **Automated Web-Security Testing Now Covers Adobe Experience Manager and Apache Sling** Security teams can now run automated assessments against Adobe Experience Manager and Apache Sling applications, surfacing the selector-abuse, dispatcher-bypass, and cross-site scripting weaknesses specific to those platforms. Existing coverage for blind SSRF chains and DOM-based vulnerabilities has also been sharpened for more reliable detection.

<a id="improvements"></a>

## Improvements

- **Server-side transcript search.** “Find in transcript” now searches all messages in a session server-side, so you can find matches in long sessions without paging through the entire transcript first.
- **Web-security skill quality pass.** 28 web-security skills were updated with improved tooling, executable commands, and validation checkpoints — average skill score raised from 86% to 92% across all 58 skills.
- **Credits and pricing explained inline.** Credits and pricing are now explained across the signup page, TUI status bar, TUI help panel, and docs Quickstart — each surface links to the canonical Credits docs.
- **Task verification method now visible in the UI.** Task verification method (script, flag, judge, or compound) is now shown in both the environment task detail view and evaluation sample detail view.
- **Consistent activity awareness across views.** Status indicators, severity tags, and activity awareness are now more consistent across assessments, evaluations, training, and optimization views.

<a id="fixes"></a>

## Fixes

- **AI red-teaming attack workflows no longer fail with an SDK config error.** Analytics results are now persisted correctly, and tool errors surface as clean messages instead of raw tracebacks.
- **Multi-study AIRT runs now export all traces.** In multi-study workflows (transform comparisons, campaigns, category sweeps), all study traces are now exported — not just the first study’s. Applying a single transform no longer adds an unwanted baseline run.
- **TUI login no longer gets stuck in a LiteLLM key provisioning loop.** Connecting to the platform no longer fails with a repeated “Failed to provision LiteLLM Key” error.
- **SDK and platform now enforce the same task-validation rules.** Tasks that pass `dn task validate` locally will no longer be rejected with an opaque 400 error on upload.
- **`generate_category_attack` no longer fails with “Unknown attack: ‘t’” errors.** All input formats for attack names — string, list, or comma-separated — now work correctly.
- **Session headers now show accurate message counts and reports.** Active vs. total message counts are shown for compacted sessions, and the Reports tab correctly surfaces all reports from the full transcript.
- **TUI model browser now shows context and credit cost for hosted models.** `dn/*` model rows no longer display `-` for context window size and price when catalog metadata is available.
- **Evaluation tool-use lists now show the actual skill name.** The literal word `skill` no longer appears in place of the loaded skill name (e.g. `agent-browser`).
- **Running and failed status dots are now visually distinct.** Running tasks in the evaluations view show a blue dot instead of orange-red, making them clearly distinguishable from failed (red) at a glance.
- **Selected items in sidebar panels now show a visible highlight.** Evaluations, AIRT assessments, training runs, and trace-viewer runs now display a brand-tinted highlight on the active selection instead of blending into the background.
