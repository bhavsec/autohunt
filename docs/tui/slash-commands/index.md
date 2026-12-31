# Slash commands

Source: [https://docs.dreadnode.io/tui/slash-commands/](https://docs.dreadnode.io/tui/slash-commands/)

<a id="_top"></a>

> Every command the TUI accepts in the composer, grouped by what they do.

Type `/` in the composer to open the command overlay. Start typing to filter; `Up`/`Down` to highlight; `Tab` or `Enter` to run. Every command below is also runnable by typing the full name.

<a id="sessions"></a>

## Sessions

| Command | Arguments | Effect |
| --- | --- | --- |
| `/new` |  | Start a fresh session with the current agent |
| `/clear` |  | Alias for `/new` — start a fresh session |
| `/sessions` |  | Open the session browser (same as `Ctrl+B`) |
| `/rename` | `<title>` | Set the current session’s title |
| `/export` | `[filename]` | Write the transcript to `session-<id>.md` or the filename you pass |
| `/compact` | `[guidance]` | Summarize older history to shrink context — see [Compaction](../compaction/index.md) |

<a id="agent-and-model"></a>

## Agent and model

| Command | Arguments | Effect |
| --- | --- | --- |
| `/agents` |  | Print the loaded agent list into the conversation |
| `/agent` | `<name>` | Switch to `<name>`, or start a session with it if none |
| `/model` | `[provider/model]` | Print the active model, or switch to the named one |
| `/models` |  | Open the full-screen model browser |
| `/thinking` | `[on|off|low|medium|high|max|show|hide]` | Toggle or set reasoning effort |

<a id="autonomy"></a>

## Autonomy

| Command | Arguments | Effect |
| --- | --- | --- |
| `/interactive` |  | Return to interactive mode (default) |
| `/auto` | `[max_steps]` | Engage autonomous mode. Default cap is 100 steps |
| `/policy` | `<name> [k=v ...]` | Swap to a registered session policy |
| `/background` | `<task>` | Spin up a new 100-step autonomous session |
| `/bg` | `<task>` | Alias for `/background` |

See [Autonomy](../autonomy/index.md) for the full policy mechanics.

<a id="workspace-and-identity"></a>

## Workspace and identity

| Command | Arguments | Effect |
| --- | --- | --- |
| `/login` | `[api-key] [--server <url>]` | Authenticate with the platform and restart the runtime |
| `/logout` |  | Disconnect and revoke credentials server-side |
| `/whoami` |  | Show the current identity |
| `/status` |  | Show session, model, and context details |
| `/profile` |  | Switch profiles (opens the profile dialog) |
| `/workspace` | `[key]` | View or switch workspace — restarts the runtime |
| `/workspaces` |  | List workspaces |
| `/projects` | `[workspace]` | List projects for the current or named workspace |
| `/reload` |  | Re-discover capabilities and rebuild the tool registry |

<a id="screens-and-browsers"></a>

## Screens and browsers

Each of these opens a full-screen view inside the TUI.

| Command | Effect |
| --- | --- |
| `/capabilities` | Manage runtime capabilities (same as `Ctrl+P`) |
| `/runtimes` | View workspace interactive runtimes (same as `Ctrl+R`) |
| `/environments` | Browse available environments |
| `/skills` | Browse and load skills |
| `/mcp` | View background services — MCP servers and workers |
| `/workers` | Alias for `/mcp` |
| `/secrets` | View configured secrets and provider presets |
| `/sandboxes` | Monitor your sandboxes |
| `/evaluations` | View workspace evaluation jobs (same as `Ctrl+E`) |
| `/traces` | Browse traces for the current project (same as `Ctrl+T`) |
| `/spans` | Browse raw local spans for the active session |
| `/console` | View backend logs (same as `F5`) |
| `/report-bug` | Review diagnostics, then save or send a bug report |

<a id="conversation-view"></a>

## Conversation view

| Command | Arguments | Effect |
| --- | --- | --- |
| `/copy` |  | Copy the last assistant message (or press `y`) |
| `/tools` | `<compact|expanded>` | Set tool-detail density (same as `Ctrl+O` toggle) |

<a id="meta"></a>

## Meta

| Command | Arguments | Effect |
| --- | --- | --- |
| `/help` |  | Show the keybinding and command hints |
| `/pull` | `<type://[org/]name[@version]>` | Pull a Hub artifact into local cache |
| `/version` |  | Show installed Dreadnode version |
| `/update` |  | Update Dreadnode CLI to latest |
| `/quit` |  | Exit the TUI |
