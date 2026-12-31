<a id="install-dreadnode"></a>
# Quickstart

Source: [https://docs.dreadnode.io/getting-started/quickstart/](https://docs.dreadnode.io/getting-started/quickstart/)

<a id="_top"></a>

> Install AutoHunt, install web-security, and run your first authorized web pentest from the TUI.

Install the CLI, install the `web-security` capability, point it at a target you’re authorized to test, and let the agent work until it produces a report. About fifteen minutes end-to-end.

[01Install AutoHunt](#install-dreadnode)[02Install web-security](#install-web-security)[03Test a target](#test-a-target)


›test the /api/v1/auth flow on https://target.example for vulnerabilities — full scope

·skillweb-security:recon

·execute\_httpGET https://target.example/.well-known/openid-configuration

·execute\_httpPOST https://target.example/api/v1/auth/login

·execute\_httpPOST https://target.example/api/v1/auth/refresh (replay of rotated token)

Auth surface mapped — **OIDC** issuer plus JWT access, refresh in `HttpOnly` cookie. The rotated refresh JWT replays cleanly after `/refresh`; promoting to a **lead** and pulling a second device to confirm session continuity before I file it as a finding.

@web-security · auth-flow reconOpus 4 (Medium)

^A agent^O show more^K model^⇧K reasoning

>

62.8k/1M tok · $0.40·? help

✓local · demo/default^P^B^W^R^T^E

> **Working on AI red teaming?**
>
> Skip ahead to the [AI Red Teaming guide](../../ai-red-teaming/getting-started/tui/index.md) — different flow,
> different target model.

<a id="install-autohunt"></a>

## Install AutoHunt

installer → CLI → TUI ready

One installer, single binary on macOS and Linux.

```bash
curl -fsSL https://dreadnode.io/install.sh | bash
```

> **Enterprise and air-gapped installs**
>
> This installer downloads from public hosts, so it does not work on a disconnected machine. Self-hosted deployments serve their own offline installer — see [Installing the CLI and SDK](../../self-hosting/air-gap/index.md#installing-the-cli-and-sdk), or take the command straight off your platform's home page.

The installer drops a single binary at `~/.local/bin/dn` (also exposed as `autohunt`). Confirm:

```bash
ah --version
```

> **Already in a Python project?**
>
> The same TUI, CLI, and SDK install as a Python package:

```bash
pip install -U autohunt
```

Launch the TUI:

›dn

The welcome modal opens — press **1** for browser login or **2** to paste a AutoHunt API key. Browser login starts a device-code flow, opens your browser, and polls for confirmation. New SaaS accounts go through onboarding and land on a default workspace and project. When signups are closed, existing accounts can still sign in, and invitations work only for emails that already have an account. [Signup credits depend on account eligibility](../../platform/credits/index.md#keep-the-organization-funded). Enterprise users log in against their organization’s domain and do not use credits.

![AutoHunt TUI welcome screen with logo, version, and key bindings](../../assets/34d517fdd1f2-quickstart-welcome.CfwBR3ux_1a3K9M.webp)

<a id="install-web-security"></a>

## Install web-security

browse → install → enable

Press `Ctrl+P` to open the capability browser, type `web-security` to filter, then press `Enter` to open its details:

![Capability browser Available tab filtered to autohunt/web-security with one row highlighted](../../assets/521803bda645-quickstart-capability-search.rdKHSgyd_Z27wthB.webp)

Pick **Install** from the action menu. The capability ships an autonomous OODA-loop pentester, a built-in headless browser, and 70+ skills covering request smuggling, cache poisoning, SSRF, SSTI, DOM vulnerabilities, OAuth abuse, parser differentials, AEM/Sling exploitation, GraphQL, authentication matrix testing, blind SQLi extraction, archive path traversal, JS static analysis via jxscout, and AWS exploitation with Pacu.

Prefer the command line? Same result, no UI:

```bash
ah capability install autohunt/web-security
```

Switch the agent on with a slash command (or press `Ctrl+A` and pick from the list):

›/agent web-security

> **MCP warnings are normal**
>
> Optional integrations (Caido, Burp, HackerOne) load when their dependencies are present and
> degrade quietly when they aren’t. A `⚠ burp (/mcp)` line in the status bar means Burp wasn’t
> running — the agent will skip that path and use the built-in HTTP client instead.

<a id="test-a-target"></a>

## Test a target

prompt → OODA loop → report

Type your target into the composer and press `Enter`:

›test the /api/v1/auth flow on https://target.example for vulnerabilities — full scope

Concrete prompts beat vague ones. Name the stack (`Django`, `Next.js`, `Laravel`) if you know it. Name the surface you care about (`auth flow`, `file uploads`, `admin panel`) if there’s one to focus on. If you genuinely don’t know where to start, ask plainly — `what should I try here?` — and the agent will pick a thread from what it can see.

> **Test only what you're authorized to test**
>
> The agent will probe aggressively — only point it at a web app you own or deploy, a HackerOne /
> Bugcrowd program you’re enrolled in, or a CTF / training target you have permission to attack
> (HackTheBox, PortSwigger Web Security Academy, or the public Acunetix testbed at
> `http://testphp.vulnweb.com`). Unscoped testing is your problem, not ours.

The agent runs in continuous OODA cycles — observe, orient, decide, act. You’ll see a todo list form, then a stream of HTTP probes, fingerprints, and exploit attempts:

·todo\_write8 items · recon → auth → injection → access control

·execute\_httpGET https://target.example/robots.txt

·execute\_httpGET https://target.example/api/v1/auth/.well-known/openid-configuration

·execute\_httpPOST https://target.example/api/v1/auth/login

·execute\_httpPOST https://target.example/api/v1/auth/refresh (replay rotated)

Refresh-token rotation is **off** — the rotated JWT replays cleanly. Filing as a **lead** and pulling a second device to confirm before I promote it.

Expect a quiet first minute or two while reconnaissance runs. A real engagement is forty minutes of patient work, not four — silence isn’t failure, it’s the agent reading responses you can’t see.

Findings surface as **leads** (hypotheses with partial evidence) before they’re promoted to confirmed vulnerabilities. When you see one, press for proof: `show me the request and response that confirms it`. If the agent can’t, it’s still a lead.

You stay in control:

| Key | What it does |
| --- | --- |
| `Esc` | Interrupt mid-thought |
| `/thinking high` | Bump reasoning effort |
| `Ctrl+O` | Toggle compact / expanded tool details |

When a finding is confirmed, the agent files it through the `report` tool — title, severity, reproduction steps, evidence, and recommendations as one markdown payload. The TUI renders the tool call with the saved file path and a clickable **View in web** link straight to the **Reports** tab of your session in the platform UI:

·report(Refresh-token rotation disabled — JWT replays after /refresh)

↳ ~/.autohunt/reports/20260522-143015-refresh-token-rotation-disabled.md · View in web

The markdown copy under `~/.autohunt/reports/` (timestamped, slugged from the report title) is yours to keep — offline archive, attach to a ticket, paste into a deliverable.

The whole session is also persisted. Press `Ctrl+B` to list every conversation you’ve run; the active one is tagged at the top:

![Session browser with the active web-security session at the top of the list](../../assets/bd2ff67afd3d-quickstart-sessions.13UvYPm9_1bKmTN.webp)

From here:

- `Enter` jumps back into any prior session
- `Ctrl+N` starts a fresh session
- `Ctrl+D` deletes a session
- `Ctrl+T` opens the trace browser when you need every span and tool call

If the agent hits a genuine dead end before finding anything reportable, it says so. The session is still saved end-to-end and replayable, which is often what you actually want from a recon pass.

<a id="whats-next"></a>

## What’s next

The natural fast-follow is **building your own capability** — same shape as `web-security`, but specialized for the work you actually do. A few minutes of conversation with the platform agent and you have an installable artifact your whole team can pull by name.

[Build a capability](../../guides/building-a-capability/index.md)

[Scaffold one by hand](../../capabilities/quickstart/index.md)

[AI red teaming](../../ai-red-teaming/index.md)

[Capability catalog](../../capabilities/installing/index.md)

Before you go heavy on SaaS, track what a session costs. Your organization is billed in **credits**,
a shared balance that covers inference and sandbox runtime. The `usage $X.XX` figure in the TUI
status bar shows your current session’s inference cost in USD. See
[credits and pricing](../../platform/credits/index.md) for rates, what consumes credits, and how to reload.
Enterprise mode disables credits.
