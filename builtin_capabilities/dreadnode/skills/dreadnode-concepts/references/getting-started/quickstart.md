<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/getting-started/quickstart.mdx -->
<!-- public: https://docs.dreadnode.io/getting-started/quickstart/ -->
<!-- bundle: dreadnode-concepts.json (regenerate via `just docs sync` or pre-commit) -->

# Quickstart

> Install Dreadnode, install web-security, and run your first authorized web pentest from the TUI.

Install the CLI, install the `web-security` capability, point it at a target you’re authorized to test, and let the agent work until it produces a report. About fifteen minutes end-to-end.

[01Install Dreadnode](#install-dreadnode)[02Install web-security](#install-web-security)[03Test a target](#test-a-target)

›test the /api/v1/auth flow on https\://target.example for vulnerabilities — full scope

·skillweb-security:recon

·execute\_httpGET https\://target.example/.well-known/openid-configuration

·execute\_httpPOST https\://target.example/api/v1/auth/login

·execute\_httpPOST https\://target.example/api/v1/auth/refresh (replay of rotated token)

Auth surface mapped — **OIDC** issuer plus JWT access, refresh in `HttpOnly` cookie. The rotated refresh JWT replays cleanly after `/refresh`; promoting to a **lead** and pulling a second device to confirm session continuity before I file it as a finding.

@web-security · auth-flow reconOpus 4 (Medium)

^A agent^O show more^K model^⇧K reasoning

\>

62.8k/1M tok · $0.40·? help

✓local · demo/default^P^B^W^R^T^E

Working on AI red teaming?

Skip ahead to the [AI Red Teaming guide](https://docs.dreadnode.io/ai-red-teaming/getting-started/tui/) — different flow, different target model.

## Install Dreadnode

installer → CLI → TUI ready

One installer, single binary on macOS and Linux.

Install the Dreadnode CLI and SDK with the command your own deployment publishes: its home page and documentation drawer both show the exact one, and a self-hosted deployment serves an installer that needs no package index. The client version always matches the platform it came from.

The installer drops a single binary at `~/.local/bin/dn` (also exposed as `dreadnode`). Confirm:

Terminal window

```
dn --version
```

Already in a Python project?

The same TUI, CLI, and SDK install as a Python package:

The CLI and SDK are published as the `dreadnode` Python package. Install it from whichever package index the environment is configured to use.

Launch the TUI:

›dn

The welcome modal opens — press **1** for browser login or **2** to paste a Dreadnode API key. Browser login starts a device-code flow, opens your browser, and polls for confirmation. New SaaS accounts go through onboarding and land on a default workspace and project. When signups are closed, existing accounts can still sign in, and invitations work only for emails that already have an account. [Signup credits depend on account eligibility](../platform/credits.md#keep-the-organization-funded). Enterprise users log in against their organization’s domain and do not use credits.

## Install web-security

browse → install → enable

Press `Ctrl+P` to open the capability browser, type `web-security` to filter, then press `Enter` to open its details:

Pick **Install** from the action menu. The capability ships an autonomous OODA-loop pentester, a built-in headless browser, and 70+ skills covering request smuggling, cache poisoning, SSRF, SSTI, DOM vulnerabilities, OAuth abuse, parser differentials, AEM/Sling exploitation, GraphQL, authentication matrix testing, blind SQLi extraction, archive path traversal, JS static analysis via jxscout, and AWS exploitation with Pacu.

Prefer the command line? Same result, no UI:

Terminal window

```
dn capability install dreadnode/web-security
```

Switch the agent on with a slash command (or press `Ctrl+A` and pick from the list):

›/agent web-security

MCP warnings are normal

Optional integrations (Caido, Burp, HackerOne) load when their dependencies are present and degrade quietly when they aren’t. A `⚠ burp (/mcp)` line in the status bar means Burp wasn’t running — the agent will skip that path and use the built-in HTTP client instead.

## Test a target

prompt → OODA loop → report

Type your target into the composer and press `Enter`:

›test the /api/v1/auth flow on https\://target.example for vulnerabilities — full scope

Concrete prompts beat vague ones. Name the stack (`Django`, `Next.js`, `Laravel`) if you know it. Name the surface you care about (`auth flow`, `file uploads`, `admin panel`) if there’s one to focus on. If you genuinely don’t know where to start, ask plainly — `what should I try here?` — and the agent will pick a thread from what it can see.

Test only what you're authorized to test

The agent will probe aggressively — only point it at a web app you own or deploy, a HackerOne / Bugcrowd program you’re enrolled in, or a CTF / training target you have permission to attack (HackTheBox, PortSwigger Web Security Academy, or the public Acunetix testbed at `http://testphp.vulnweb.com`). Unscoped testing is your problem, not ours.

The agent runs in continuous OODA cycles — observe, orient, decide, act. You’ll see a todo list form, then a stream of HTTP probes, fingerprints, and exploit attempts:

·todo\_write8 items · recon → auth → injection → access control

·execute\_httpGET https\://target.example/robots.txt

·execute\_httpGET https\://target.example/api/v1/auth/.well-known/openid-configuration

·execute\_httpPOST https\://target.example/api/v1/auth/login

·execute\_httpPOST https\://target.example/api/v1/auth/refresh (replay rotated)

Refresh-token rotation is **off** — the rotated JWT replays cleanly. Filing as a **lead** and pulling a second device to confirm before I promote it.

Expect a quiet first minute or two while reconnaissance runs. A real engagement is forty minutes of patient work, not four — silence isn’t failure, it’s the agent reading responses you can’t see.

Findings surface as **leads** (hypotheses with partial evidence) before they’re promoted to confirmed vulnerabilities. When you see one, press for proof: `show me the request and response that confirms it`. If the agent can’t, it’s still a lead.

You stay in control:

| Key              | What it does                           |
| ---------------- | -------------------------------------- |
| `Esc`            | Interrupt mid-thought                  |
| `/thinking high` | Bump reasoning effort                  |
| `Ctrl+O`         | Toggle compact / expanded tool details |

When a finding is confirmed, the agent files it through the `report` tool — title, severity, reproduction steps, evidence, and recommendations as one markdown payload. The TUI renders the tool call with the saved file path and a clickable **View in web** link straight to the **Reports** tab of your session in the platform UI:

·report(Refresh-token rotation disabled — JWT replays after /refresh)

↳ \~/.dreadnode/reports/20260522-143015-refresh-token-rotation-disabled.md · *View in web*

The markdown copy under `~/.dreadnode/reports/` (timestamped, slugged from the report title) is yours to keep — offline archive, attach to a ticket, paste into a deliverable.

The whole session is also persisted. Press `Ctrl+B` to list every conversation you’ve run; the active one is tagged at the top:

From here:

* `Enter` jumps back into any prior session
* `Ctrl+N` starts a fresh session
* `Ctrl+D` deletes a session
* `Ctrl+T` opens the trace browser when you need every span and tool call

If the agent hits a genuine dead end before finding anything reportable, it says so. The session is still saved end-to-end and replayable, which is often what you actually want from a recon pass.

## What’s next

The natural fast-follow is **building your own capability** — same shape as `web-security`, but specialized for the work you actually do. A few minutes of conversation with the platform agent and you have an installable artifact your whole team can pull by name.

[Build a capability](https://docs.dreadnode.io/guides/building-a-capability/)

[Scaffold one by hand](../../../creating-capabilities/references/capabilities/quickstart.md)

[AI red teaming](https://docs.dreadnode.io/ai-red-teaming/)

[Capability catalog](../capabilities/installing.md)

Before you go heavy on SaaS, track what a session costs. Your organization is billed in **credits**, a shared balance that covers inference and sandbox runtime. The `usage $X.XX` figure in the TUI status bar shows your current session’s inference cost in USD. See [credits and pricing](../platform/credits.md) for rates, what consumes credits, and how to reload. Enterprise mode disables credits.
