# May 7, 2026

Source: [https://docs.dreadnode.io/release-notes/2026-05-07/](https://docs.dreadnode.io/release-notes/2026-05-07/)

<a id="_top"></a>

> AIRT Report Builder now generally available with templates, branding, and DOCX export

[← All updates](../index.md)

AIRT Report Builder now generally available with templates, branding, and DOCX export

13 new11 improved18 fixed

The AIRT Report Builder graduates from feature-flagged preview to general availability this week, bringing saved templates, custom branding, DOCX export, and a live structural preview to all users.

<a id="new"></a>

## New

- **AIRT Report Builder GA.** The AIRT Reports tab is now visible to all users by default; the builder supports saved templates (load/save/rename/delete), custom branding (logo, company name, title, confidentiality footer), DOCX export, and a live structural preview panel.
- **Trace-analysis advisor skill.** A new AI red teaming skill surfaces attack-effectiveness analysis, transform recommendations, and vulnerability pattern identification from historical run data directly inside the agent.
- **GuardSessionPolicy with LLM-judged tool gating.** New `GuardSessionPolicy` gates every agent tool call through an LLM judge before execution, with a built-in safety rubric and optional custom rules.
- **Guard policy transcript strategies.** `GuardSessionPolicy` now supports five transcript strategies (`rubric_only`, `intent_only`, `intent_plus_calls`, `full`, and more); the default is now `intent_plus_calls` for richer judge context.
- **ATIF v1.7 trajectory export and `dn session` CLI.** A new export endpoint converts session transcripts to ATIF v1.7 or OpenAI Chat Completions format; `dn session` CLI command group and a download menu in the session UI let you browse, inspect, and export sessions.
- **Persistent TUI welcome panel and getting-started skill.** The TUI welcome screen is now a persistent panel showing profile, runtime, and capability context; a new getting-started skill routes new users to the right capability or task automatically.
- **`dn capability uninstall`, session lifecycle actions, and rewritten session picker.** New `dn capability uninstall` command, session archive/freeze/delete actions in the TUI, and a rewritten session picker with richer status columns and inline lifecycle controls.
- **CLI conventions overhaul.** New `dn inference-model` (alias `dn llm`), `dn secret list`, and `dn environment wait` commands added; `dn env` renamed to `dn environment` with alias retained; destructive-action `--yes/-y` confirmation standardized across all commands.
- **`dn update` CLI command.** You can now update the Dreadnode CLI directly from the terminal with `dn update`.
- **Admin-configurable featured catalog models.** Platform admins can configure which models appear as featured in the catalog via a new admin UI, without code changes or redeployments. Manual entry of preview or unreleased model IDs is also supported.
- **TUI inline report rendering with web deep-link.** The TUI now renders report tool calls inline with full markdown content, a smart title, and a clickable “View in web” link that opens the platform Reports tab for the active session.
- **Session tool count and cost stats.** Agent session views and the TUI footer now show tool call count and estimated USD cost alongside message count and token usage.
- **Capability hooks documentation.** New documentation covers lifecycle events, observers, and gating patterns for building agents with capability hooks.

<a id="improvements"></a>

## Improvements

- **AIRT analytics performance.** AIRT analytics pages now load in 4–5 seconds on first visit and under 1 second on repeat visits, replacing a previous infinite-loop hang; per-section error indicators surface when analytics data is malformed instead of silently rendering blank charts.
- **`ask_user` structured questions and cancel flow.** The `ask_user` tool now supports structured multi-question bundles, explicit cancel flows (raising `UserCancelled`), and a new interactive TUI widget with tab navigation, multi-select, and Esc-to-cancel.
- **Artifact deep-linking.** Datasets, environments, models, and capabilities now have dedicated URLs you can share or bookmark directly. Training job selections are also reflected in the URL (`?job=<id>`) for the same purpose.
- **ATIF trajectory source lineage.** Exported ATIF trajectories now include an `extra.dreadnode` block with `origin` and `{id, key}` pairs for organization, workspace, and project, so downstream consumers can trace data back to its origin.
- **AIRT assessments page visual and UX refresh.** The Assessments page now matches the Overview’s design system with shared UI primitives, semantic tokens, and URL-driven assessment selection (right-click to open in new tab works).
- **AIRT report template button labels clarified.** Template save buttons now read “Save as template”, “Save as new template”, and “Update template” instead of the ambiguous “Save as new” / “Update”.
- **TUI session title in context bar.** The TUI context bar now shows the session title (truncated at 40 chars) instead of the 8-character hex ID.
- **Legacy client-side PDF export removed.** The “Export PDF Report” button on the AIRT overview page has been removed; the new Reports tab handles PDF and all other export formats.
- **Notification badges on login.** Pending org invitation badges now appear in the nav bar and Account Settings immediately on login or page refresh.
- **AIRT guidance expanded in TUI and docs.** TUI help text, CLI `--help`, and docs now surface all web app review paths — overview dashboard, per-assessment view, trace view, and custom report builder.
- **Brand accent color and notification badge component.** Numeric notification badges (invitations, active filters, unread events) now use a consistent `BadgeAlert` component, and the brand accent color has been updated to #FF6B3D with improved WCAG AA contrast.

<a id="fixes"></a>

## Fixes

- **AIRT analytics data accuracy.** Attack success rates, transform usage, trial counts, and chart data now reflect accurate totals — a series of regressions caused rates to show as ~64% when the actual value was ~100%, and large projects (500+ assessments) to time out with empty dashboards.
- **SDK dependency conflict resolved (2.0.19).** SDK versions 2.0.16–2.0.18 were uninstallable via `uv tool install` or `pipx install` due to a `litellm`/`fastmcp` dependency conflict; 2.0.19 resolves this.
- **AIRT PDF/DOCX report fidelity fixes.** PDF reports now include ML metadata fields (`transforms_applied`, `original_class`, `adversarial_class`, `distance_value`) previously missing from exports; DOCX reports render in landscape layout with correct column widths; truncated-column footers point to CSV export and show the correct additional-column count.
- **TUI context gauge shows correct token count.** The context gauge now shows last-generation input tokens (e.g. 800k/1M) instead of a cumulative sum that incorrectly exceeded the model’s context limit.
- **AIRT `--project` flag now scopes correctly.** The AIRT CLI `--project` flag correctly scopes assessments and trace exports to the specified project instead of silently resolving to `default`.
- **AIRT compliance coverage table fixed.** The Attacks Used and Trials columns now display real data; compliance framework rows expand and collapse correctly on every click; re-clicking the already-active project no longer flashes “not found”.
- **Self-improvement reflector hook restored.** The self-improvement reflector hook now correctly calls `Agent.run()` instead of the removed `Agent.chat()`, restoring the feedback loop after failed agent turns.
- **TUI zero-balance error message.** The TUI now shows “Insufficient credits — top up your org or switch to a BYOK model” instead of a misleading sign-in/provisioning error when the org has zero balance.
- **TUI model browser keyboard navigation.** The TUI model browser now responds to arrow keys immediately on open — no mouse click required.
- **TUI `/update` false “version unchanged” warning fixed.** The `/update` command no longer shows a false “version unchanged” warning after a successful update when multiple `dn` installations exist.
- **Cross-org public dataset access.** Public datasets from other orgs now open and download correctly instead of returning 404 errors.
- **AIRT report download fallback for Safari iOS.** The AIRT report toast now includes a Download link so users whose browser blocked the auto-download can retrieve their report without re-running generation.
- **AIRT “Total Findings” count corrected.** The AIRT overview “Total Findings” card now shows the correct total count instead of the current page size (20).
- **Dataset pull command fixed.** The `dn dataset pull` command now works correctly.
- **Members and Workspaces tables sort correctly.** Clicking column headers in the Members and Workspaces settings tables now sorts rows as expected.
- **AIRT severity levels documented.** The AIRT severity reference now documents all five levels (Critical, High, Medium, Low, Info) — previously only Critical and High were defined.
- **System prompts visible in session transcripts.** Session transcripts now display system prompts in a collapsible disclosure panel.
- **Docs copy button alignment fixed.** The copy button on terminal code blocks in the docs site now stays inside the code block.
