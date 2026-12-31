# October 22, 2026

Source: [https://docs.dreadnode.io/release-notes/2026-10-22/](https://docs.dreadnode.io/release-notes/2026-10-22/)

<a id="_top"></a>

> New navigation now live for all users

[← All updates](../index.md)

New navigation now live for all users

6 new2 improved7 fixed

The new navigation is available to all users in beta for SaaS and Enterprise.

<a id="new"></a>

## New

- **New navigation now live for all users.** The redesigned navigation is now the default for all users on SaaS and Enterprise
- **White-box attack support in the AI red-teaming capability.** White-box attacks (GCG family, embedding, generator, and activation methods) are now available in the ai-red-teaming capability; supply a local open-weight model as the surrogate to run them.
- **New structural and long-context jailbreak attacks in the airt SDK.** Three new 2026 jailbreak attack algorithms — metabreak (chat-template control-token manipulation), jhaystack (long-context attention dilution), and hauntattack (shadow-reasoning framing) — are now available in the airt SDK.
- **Two new classifier-evasion attacks in the airt SDK.** Greedy per-coordinate descent (`greedypixel`) and hard-label boundary search (`rayopt`) target image classifiers via the evasion harness.
- **`tool_call_attack_landed` scorer for agentic red teaming.** The new `tool_call_attack_landed` scorer measures whether an agent emitted a specific attacker-intended tool call (name and arguments), giving a deterministic, judge-free attack success rate signal.
- **Third-party notices file for enterprise installs.** Enterprise installs now include a third-party notices file downloadable from Account Settings, or at `https://<domain>/third-party-notices`; the file always matches the installed version and works air-gapped.

<a id="improvements"></a>

## Improvements

- **AI red-teaming docs reflect current attack and transform counts.** Documentation now lists the full white-box attack family and shows accurate headline figures of 100+ attacks and 600+ transforms.
- **Self-hosting docs: CA bundle rebuild guidance.** Self-hosting docs now include instructions for rebuilding the CA bundle when a public CA is distrusted, with a command to verify the root is removed from the updated trust store.

<a id="fixes"></a>

## Fixes

- **Structured findings now appear in Agent Output after network-ops enumeration.** The network-ops capability now surfaces hosts, users, credentials, shares, weaknesses, and other structured records in Agent Output after a completed enumeration; previously all structured records showed zero.
- **Kerberos relay and coercion listeners no longer time out after 30 seconds.** Relay and coercion listener tools in the network-ops capability now run as streaming listeners and stay up long enough to capture relayed authentications.
- **certipy tools no longer hang silently on stdin prompts.** All `certipy_*` tools now send a consistent stdin confirmation by default, preventing hangs until timeout when certipy prompts for input.
- **AIRT errored studies now raise in all execution paths.** `StudyError` is now surfaced from `Assessment.run` as well as `run_suite`, so generated attack scripts and the TUI no longer silently record failed runs as successful. Hosted AIRT runs also now reject white-box attacks with a 400 error upfront.
- **`/mcp` screen renders immediately and auto-follow resumes after scrollback.** The `/mcp` and `/workers` TUI screens now render immediately on open instead of appearing blank, and the transcript auto-follows new content again after you scroll back to the bottom.
- **`spawn_agent` tool label shows the sub-agent’s task.** The `spawn_agent` tool row in web chat now shows up to 60 characters of the sub-agent’s task so you can tell what the sub-agent is doing while it runs.
- **AI red-teaming catalog counts corrected.** Catalog counts for goals, transforms, and scorers now reflect accurate totals (279 goals, 429+ transforms, 146 scorers).
