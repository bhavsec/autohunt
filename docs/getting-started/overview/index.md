# Overview

Source: [https://docs.dreadnode.io/getting-started/overview/](https://docs.dreadnode.io/getting-started/overview/)

<a id="_top"></a>

> Dreadnode is a terminal-native platform for offensive security agents — install once, drop into a TUI, run your first authorized pentest from the same place you write code.

Dreadnode is a terminal-native platform for offensive security agents. You install one binary, drop into a TUI in any project, and drive the whole workflow — running pentests, building capabilities, evaluating models, inspecting traces — from the same terminal you already work in.

> **Using an enterprise deployment?**
>
> This section follows the Dreadnode SaaS path. For enterprise, connect to your organization’s
> domain with [`dn login --server`](../authentication/index.md#self-hosted-platform). Credits
> are disabled, and model or capability availability depends on what your platform operator has
> configured. Start with [Self-hosting](../../self-hosting/index.md) if you are installing the platform.

<a id="what-youll-end-up-with"></a>

## What you’ll end up with

After the [Quickstart](../quickstart/index.md), you have:

- a logged-in TUI attached to your default workspace and project
- the `web-security` capability installed and runnable against any target you’re authorized to test
- a session you can replay end-to-end via `/sessions`
- a markdown vulnerability report in `reports/` for any confirmed findings the agent produced

That’s the first-value path. Everything below extends it.

<a id="start-here"></a>

## Start here

- **[Quickstart](../quickstart/index.md)** — install, log in, install `web-security`, run your first pentest.
- **[Authentication](../authentication/index.md)** — profiles, workspaces, BYOK provider keys, machine credentials for CI.
- **[Pricing & credits](../../platform/credits/index.md)** — what credits are, what consumes them, and how to reload before you run your first heavy session.
- **[AI Red Teaming](../../ai-red-teaming/getting-started/tui/index.md)** — different audience, different flow. If you’re testing model targets, start there.
- **[Self-hosting](../../self-hosting/index.md)** — deploy the platform on your own Kubernetes cluster.

<a id="what-the-tui-gives-you-on-day-one"></a>

## What the TUI gives you on day one

A fresh TUI has everything needed for a useful first conversation. You can map an unfamiliar target, draft a test plan, or run a tool call against a local repo without installing anything else.

- **[Default tools](../../tui/default-tools/index.md)** — file read/write, shell, web search, multi-page extraction, direct fetch, and the rest of the standard pool.
- **[Capabilities](../../capabilities/overview/index.md)** — bundles of agents, tools, skills, and MCP servers that specialize the TUI for web pentesting, AI red teaming, network ops, or vuln research.
- **[Chat models](../../platform/chat-models/index.md)** — platform-configured models plus BYOK access to Anthropic, OpenAI, Google, and others.
- **[Traces & analysis](../../tui/analysis/index.md)** — replay every tool call, span, and model turn for any session.

Press `?` inside the TUI for live keybindings and slash-command help.

> **Tip**
>
> `dn` is installed as an alias for `dreadnode` — both run the same binary. The rest of these docs
> use `dn` for brevity.
