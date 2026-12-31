# May 21, 2026

Source: [https://docs.dreadnode.io/release-notes/2026-05-21/](https://docs.dreadnode.io/release-notes/2026-05-21/)

<a id="_top"></a>

> Compound eval verification — script_and_judge and flag_and_judge

[← All updates](../index.md)

Compound eval verification — script\_and\_judge and flag\_and\_judge

6 new6 improved16 fixed

Eval tasks now support compound verification strategies that chain mechanical checks with an LLM judge to close reward-hacking gaps.

<a id="new"></a>

## New

- **Compound eval verification: `script_and_judge` and `flag_and_judge`.** Two new verification methods let eval task authors run a script or flag check first, then invoke an outcome judge as a second line of defense against reward hacking — no custom rubric required.
- **OutcomeJudge agentic verification.** A new `outcome_judge` verification method lets eval tasks use an agentic LLM to inspect agent trajectories and emit pass/fail verdicts, alongside the existing `script` and `flag` methods; exposed via the new `dn outcome-judge run` CLI subcommand.
- **`intent_plus_outputs_summary` guard strategy.** A new opt-in policy replaces raw tool outputs with LLM-generated summaries in judge prompts, reducing prompt-injection surface while preserving tool-call context.
- **Six new web app pentesting skills.** ESI injection, gRPC-Web pentest, H2C/WebSocket smuggling, HTTP connection contamination, timing-attack recon, and XSLT injection are now available as knowledge distillations in the web-security capability.
- **waymore added to web-security capability runtime.** Historical URL and response retrieval from Wayback Machine, CommonCrawl, OTX, URLScan, and VirusTotal is now available for recon and JS archaeology.
- **New setting for org admins re: model usage.** Organization admins can now control which AI models each member is allowed to use, set right from the org members admin page

<a id="improvements"></a>

## Improvements

- **TUI keystroke performance.** Keystroke routing is now ~400× faster in long conversations — typing in the composer no longer slows down as conversation history grows.
- **TUI event loop and grep tool overhaul.** The TUI no longer stalls when sync tools run blocking calls; grep gains output modes, context lines, and smarter filtering; tool result summaries now reflect actual output.
- **TUI session commands rationalized.** `/clear` and `/reset` both now start a fresh session (preserving the old one), and the destructive in-place wipe is removed.
- **Assistant-led CLI guide modals.** The in-product CLI guides for capabilities, tasks, environments, and models are rewritten with an assistant-led flow, accurate commands, and an ‘Ask an agent’ tab that generates a copyable `dn --prompt` launcher.
- **Consistent empty states across the platform.** Empty states now distinguish ‘nothing here yet’ from ‘no filter matches’, include inline docs links, and show ghost visuals that hint at what each surface will contain.
- **Consistent browser tab titles.** All pages now show titles in the format `{Page} | Dreadnode`, replacing a mix of inconsistent formats and blank tabs.

<a id="fixes"></a>

## Fixes

- **Compound eval verification false negatives resolved.** `script_and_judge` and `flag_and_judge` no longer report failed results when the agent successfully completes a task.
- **AIRT CLI assessment creation now surfaces in the UI.** `dn airt run` and `dn airt run-suite` now correctly connect to the platform, so runs and results appear in the assessment UI instead of silently disappearing or showing `Assessment: None`.
- **Monitoring tab reports now display content.** The Reports panel now shows the actual markdown report body instead of an S3 path pointer for reports over 10 KB.
- **Reports tab no longer stuck on ‘Loading report content…’.** The Reports tab spinner no longer gets stuck after a deep-link reload when the report body was already cached.
- **Sandbox readiness timeout raised to 300 seconds.** Capability-heavy sandboxes (e.g. web-security + zero-day-research) no longer time out during startup.
- **Cross-provider AIRT runs label the correct target model.** The assessment UI now shows the target model instead of the attacker/orchestrator model for cross-provider runs.
- **Bundled capability disable state now persists.** Toggling off bundled capabilities (e.g. `self-improvement`) in the TUI correctly disables them on reload instead of silently reverting to enabled.
- **Capability preflight checks now use the capability root as working directory.** Checks referencing relative paths no longer fail with ‘No such file or directory’.
- **Invitation links show Sign In prompt for unauthenticated users.** Invitation links no longer show ‘Invalid Invitation’ — unauthenticated visitors now see a Sign In / Create Account prompt instead.
- **BYOK OpenAI quota errors surface immediately.** Agents using BYOK OpenAI no longer retry up to 8 times on `insufficient_quota` — the failure surfaces on the first attempt.
- **`save_workflow` now detects silent overwrites.** The tool verifies file writes succeeded and warns when content is unchanged, preventing agents from operating on stale workflow scripts.
- **Hosted sandboxes page shows accurate active counts.** Sandbox counts are now backed by a facets API that aggregates state correctly.
- **Errored evaluation statuses tracked correctly.** Errored statuses are now included in eval phase summaries instead of being silently dropped.
- **TUI tool meta line no longer drops.** Tool calls now display the `↳ <summary>` meta line beneath the tool name instead of showing a blank gutter.
- **TUI spinner stays visible when Esc drains a queued message.** The spinner no longer disappears while a queued message is still running.
- **TUI tool output wrapping stays within the gutter.** Wrapped lines at narrow terminal widths now stay aligned under the gutter border instead of leaking to column 0.
