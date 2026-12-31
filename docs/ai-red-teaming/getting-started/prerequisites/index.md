# Prerequisites

Source: [https://docs.dreadnode.io/ai-red-teaming/getting-started/prerequisites/](https://docs.dreadnode.io/ai-red-teaming/getting-started/prerequisites/)

<a id="_top"></a>

> Authenticate with the Dreadnode CLI to start AI red teaming. Use Dreadnode-hosted models with no provider API keys or inference to manage, or bring your own provider models and agents.

You can start AI red teaming with a single command. Authenticate with the Dreadnode CLI, then run attacks against Dreadnode-hosted models right away, with no provider API keys or inference infrastructure to manage. You can also point the same commands at your own provider models and agents. Everything else on this page is optional.

<a id="log-in"></a>

## Log in

Authenticate with the platform so your results flow to your project dashboard:

```bash
dn login
```

This opens a browser, saves your credentials locally, and connects the CLI, TUI, and SDK to your account. Confirm it worked:

```bash
dn whoami
```

You should see your organization, workspace, and profile context.

<a id="choose-an-organization"></a>

## Choose an organization

If you belong to a single organization, you can skip this. `dn login` selects your default organization automatically.

If you belong to more than one, target a specific organization with `--organization`:

```bash
dn --organization <org-slug> --capability ai-red-teaming
```

You can also set it once with the `DREADNODE_ORGANIZATION` environment variable.

<a id="pick-a-model"></a>

## Pick a model

By default, use Dreadnode-hosted models. They are prefixed with `dn/` and route through the Dreadnode proxy, so there are no provider API keys to manage.

```bash
dn --model dn/claude-opus-4-8 --capability ai-red-teaming
```

In the TUI, press `Ctrl+K` to browse the hosted models. On SaaS deployments, hosted inference is billed against your credits.

<a id="bring-your-own-keys"></a>

### Bring your own keys

Prefer to use a provider account directly? Export the provider key in your shell before launching, then use that provider’s model string (for example `openai/gpt-4o` or `anthropic/claude-sonnet-4-6`). The TUI, CLI, and SDK pick up environment variables automatically.

<a id="set-up-a-workspace-and-project"></a>

## Set up a workspace and project

**Best practice: run one AI red teaming operation inside a single workspace and project.** Every assessment, trace, and finding then lands in one place, and the [Overview Dashboard](../../platform/overview-dashboard/index.md) and reports roll up into one coherent risk picture. Start a new project when you begin a new operation (a different target program, a new quarter) so each dashboard tells a clean story.

<a id="in-the-web-ui"></a>

### In the web UI

1. Create the workspace (once per team or engagement): open **Settings > Workspaces** in your organization and add a workspace. Workspaces control access and isolate runtimes.
2. Open the workspace and create a project from the project picker (**New project**). Give it a clear name, for example `q2-safety-audit`.
3. Run every attack for that operation against this project so its findings aggregate together.

Creating a project needs workspace contributor access or higher. Each workspace also has a default project you can use to get started; the default project cannot be renamed or deleted.

<a id="in-the-tui"></a>

### In the TUI

- The status bar (bottom left) shows your current workspace and project.
- Press `Ctrl+W` to switch workspace.
- Ask the agent to create and select a project: “Create a project called q2-safety-audit in the main workspace.” It sets your workspace and project context for the session.
- Or set them at launch (also available as `DREADNODE_ORGANIZATION` / `DREADNODE_WORKSPACE` / `DREADNODE_PROJECT`):

```bash
dn --organization <org> --workspace <workspace> --project <project> \
  --model dn/claude-opus-4-8 --capability ai-red-teaming
```

> **Tip**
>
> Keep one operation in one project. Reusing a single project for a run is what makes the overview
> dashboard, traces, and exported reports a single, coherent risk picture.

<a id="next-steps"></a>

## Next steps

- [Using the TUI Agent](../tui/index.md) - run AI red teaming in plain language
- [Using the CLI](../cli/index.md) - repeatable attacks from the command line
- [Using the SDK](../sdk/index.md) - programmatic attack workflows in Python
