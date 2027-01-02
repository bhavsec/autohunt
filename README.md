# AutoHunt

Run the local TUI from any directory:

```sh
autohunt
```

`autohunt` opens or reattaches the GNU Screen session named `autohunt` through
`run-local`. Running it from another terminal moves the same TUI to that
terminal. Detach with **Ctrl+G**, then **D**; the TUI keeps running after you
disconnect. Ctrl+A still opens the TUI's agent picker.
Press **Ctrl+Q twice within three seconds** to quit; the first press interrupts
an active turn or asks for the second press. The launcher disables terminal
software flow control while attached so Ctrl+Q reaches the TUI, then restores
your previous terminal settings when you detach or quit.
Press **F6** to cycle reasoning effort. **Ctrl+Shift+K** also works when the
terminal sends a distinct extended key code; legacy SSH terminals may send
the same code as Ctrl+K instead. `/thinking high` sets the effort directly.
The TUI defaults to **Max** reasoning when offered, otherwise the highest
available level. Manual per-model choices are retained when switching models.
Full transcript mode is enabled by default. Press **Ctrl+O** to toggle compact
view, or use `/transcript full` and `/transcript compact`.
Screen uses the `screen-256color` terminal profile, and the TUI clears inherited
`NO_COLOR` settings inside Screen so its colors remain enabled over SSH.
The launchers require GNU Screen 4.7 or newer for
[SGR mouse reporting](https://sources.debian.org/src/screen/5.0.1-3/ChangeLog/).
On macOS, install it with `brew install screen`. Both launchers discover the
Homebrew binary even when SSH's `PATH` only includes the older system Screen.
The bundled macOS Screen 4.00.03 can send binary mouse coordinates that crash
Textual's UTF-8 input reader; the launcher rejects that version.
AutoHunt's input driver also accepts legacy mouse packets separately from
UTF-8 text, so older terminal clients cannot trigger that decoding crash.

New TUI sessions and one-shot commands default to standard DeepSeek through
OpenCode Go (`opencode-go/deepseek-v4.1-flash`). Requests start with the first
configured Go account and switch to the other account when quota is reached.
Platform login is not required. Conversations and traces are
stored locally under `~/.autohunt/`. A new session starts in your current
working directory; reattaching keeps its existing directory and state. Launch
arguments apply when creating a session.

Local launches also discover the capability bundles in this checkout's
`capabilities/` directory, including their nested pipeline agents. `/agents`,
the Ctrl+A picker, and `@` mentions list the agents from enabled capabilities.
Existing project, user, and custom capability directories keep their usual
precedence. Use `/reload` after adding or editing a capability.

Local mode opens **Installed** capabilities and hides the online catalog,
platform navigation, and login-only command suggestions. The message input
receives focus after startup and when reattaching the terminal. Disabled
capabilities remain installed without running their dependency checks.
MCP integrations retain their enabled settings and normal connection behavior,
including when credentials or a backend are not configured. `/mcp` reports
their connection and authentication status.
See [local runtime setup](LOCAL-RUNTIME.md) for installed tools and service checks.

The `huntdeck` service in **Services & MCP** (`/mcp`) connects to the existing
HuntDeck for programs, complete policies/scope, HuntScore, disclosed-report
references, report status and analytics. Set `HUNTDECK_BASE_URL` in the private
`.env` and use `/huntdeck` for the usage skill. See
[HuntDeck setup](capabilities/huntdeck/README.md) and the complete prioritized
[research workflow gap checklist](Gaps.md).

For chat-driven operation, choose **bugbounty** in the agent picker and describe
the program, scope and task in plain language. It inherits the web-security
agent's testing guidance, tools, skills, integrations and selected session model.
Its session-bound tools prepare the plan, start/inspect/pause/resume/stop the
workflow, manage resources and limits, and read reports directly. No slash
commands or workflow buttons are needed. Scope review, evidence and budget
checks remain enforced; final report approval and outgoing actions require the
user's explicit instruction. Selecting the agent alone starts no research.

The manual `/bugbounty` screen (or `/bugbounty <search>`) also remains available.
Select and review a HuntDeck program, keep **entire active program scope** selected
to discover across all permitted web assets, save its plan, then use **Workflow**
to review limits and press **Start**. **Pause**, **Resume**, and **Stop** control
owned specialist sessions. **Resources**, **Coverage**, **Findings & report**,
and **Follow-up** keep account references, testing progress, validation receipts,
report review and HuntDeck lifecycle data together. Submission and outgoing
messages remain human decisions. `/programs` is replaced by `/bugbounty`.

Stage attempt counters increase when execution starts, including continuations;
checkpoint writes do not increase them. Older zero counters are recovered from
saved start events when the workflow is opened. Actor metadata updates preserve
existing origins and credential references. Lab token binding reports actor or
origin mismatches and whether it replaced a previous binding. Separate login
contexts require distinct actor IDs and their own authentication responses.
Changing an actor to another origin clears omitted credential references.
Checkpoint evidence must use exact managed evidence IDs; invalid references are
rejected with instructions for finding valid IDs.

Program recon runs BBOT's passive subdomain-enum preset with durable per-root
checkpoints. Every result still passes the active scope/exclusion guard before
entering the web testing queue. **Tools & skills** shows the registered native
tools, MCP exports, CLIs, scripts and prerequisites alongside actual usage.
See the [program-scope/tool audit](reviews/workflow-audit/PROGRAM-SCOPE-TOOLS.md)
and run `./setup-native-recon --check` to check the macOS native adapter.

See the [workflow guide](BUG-BOUNTY-WORKFLOW.md),
[complete capability/skill inventory](reviews/workflow-audit/CAPABILITY-INVENTORY.md)
and [remaining gap checklist](Gaps.md). Program snapshots and workflow state
stay in the ordinary parent session's private directory. Existing standalone
sessions, model/account preferences and integration settings are preserved.
The managed browser requires `python -P -m playwright install chromium` after
installing project dependencies.

CLI commands launched inside the TUI or through `run-local-model` also run in
local mode. `ah whoami` reports the local user and working directory;
capability list/info/status read installed bundles, and task/dataset/model/
task-set list/info read local manifests. Named capability installs resolve
local bundles. `--include-public` stays within the installed local catalog.
Local authoring, validation, inspection, and artifact builds require no
platform login. Hosted compute, publication, and job commands explain their
local alternative when there is no equivalent local backend.

OpenCode Go models are also available in `/models` (Ctrl+K) when Go API keys
are configured in this checkout's `.env`:

```dotenv
OPENCODE_GO_API_KEY_1=your-first-go-key
OPENCODE_GO_API_KEY_2=your-second-go-key
OPENCODE_GO_ACCOUNTS=1,2
```

Go settings and the supported integration settings listed in
[local runtime setup](LOCAL-RUNTIME.md) are loaded from that file; exported
environment values take precedence. The picker includes standard DeepSeek choices labeled
**Account 1** and **Account 2**, plus **Auto** choices that use account fallback.
Fast entries are removed. Old Fast selections resume on the standard model
while retaining their account preference.
Account choices preserve the selected account as their starting preference,
including after resume. When its quota or rate limit is reached, they switch
to the other configured Go account and keep using the working account.
Select them in the picker, or use:

```text
/model opencode-go/account-1/deepseek-v4.1-flash
/model opencode-go/account-2/deepseek-v4.1-flash
```

The original automatic routes remain available:

```text
/model opencode-go/deepseek-v4.1-flash
```

The [Go catalog](https://opencode.ai/inference/go/v1/models) names the standard
model **DeepSeek V4.1 Flash 1214**. It supports tools, images, a 1,000,000-token
context window, and `low`, `high`, or `max` reasoning effort. Go requests use the OpenCode Go
endpoint with AutoHunt's client identity and a stable conversation header.
On every Go route, only quota or rate-limit responses (HTTP 402/429) try the next
configured account. If all accounts hit their limits, the TUI reports that
Go allowance must reset. Authentication, model, privacy, and server errors are
reported directly. Paid Go models [share one allowance within each account](https://opencode.ai/docs/console/go/#usage-limits);
switching models on an exhausted account does not reset that allowance.
Standard DeepSeek is the default, and no AutoHunt platform login is required.

To explicitly select the automatic DeepSeek route:

```sh
autohunt --model opencode-go/deepseek-v4.1-flash
```

The `web-security:hackerone-recon` skill and HackerOne MCP tools use the
HackerOne credentials in this checkout's `.env`:

```dotenv
HACKERONE_API_USERNAME=your-api-username
HACKERONE_API_TOKEN=your-api-token
```

Use `/hackerone-recon` (or select it in `/skills`) and start with
`hackerone_health`. The connector loads credentials from the checkout even
when Screen runs in another directory. Exported complete credential pairs
take precedence; `H1_USERNAME` / `H1_API_TOKEN` are supported aliases.
Set `HACKERONE_ENV_FILE` to use another credential file. Restart the
`web-security` → `hackerone` service in `/mcp` after changing credentials.

Filesystem tools expand `~` and resolve relative paths against their working
directory. For transcript exports, quote filenames containing spaces, for
example `/export "~/Reports/session notes.md"`. Exports create missing parent
directories. See the [TUI path audit](TUI-PATH-AUDIT.md) for command coverage
and verification limits.

```sh
autohunt --resume <session-id>
```

For one-shot commands without attaching to the running TUI, use the direct
launcher:

```sh
./run-local-model --print --prompt "Reply with hello" --max-steps 1
./run-local-model --help
```

The local `NemoChonk-MXFP4-MOE` model at `http://192.168.2.251:8080/v1` remains
available with a 262,144-token context window. Select it explicitly with
`autohunt --model openai/NemoChonk-MXFP4-MOE` or
`/model openai/NemoChonk-MXFP4-MOE` inside the TUI. The local model server must
be running and reachable when selected. Override its settings with
`AUTOHUNT_LOCAL_BASE_URL`, `AUTOHUNT_LOCAL_MODEL`,
`AUTOHUNT_LOCAL_CONTEXT_WINDOW`, or `AUTOHUNT_LOCAL_API_KEY` (only if the model
server requires a key). `--model` overrides the model name for one launch.

The launcher uses the Python 3.13 environment in `.venv`. A source overlay in
that environment points `autohunt` imports at this workspace so edits apply
immediately. Install or refresh the source package with:

```sh
uv pip install --python .venv/bin/python --editable .
```

Both `ah` and `autohunt` open the shared Screen session when launched without
a subcommand. Commands such as `ah whoami` and `autohunt capability info
web-security` run directly against the local backend. Run the checks with:

```sh
.venv/bin/python -P -m unittest discover -s tests -v
```

The installed `ah`, `autohunt`, and `python -P -m autohunt` entrypoints default
to local operation. Existing user state is available through `~/.autohunt`.
Compatibility preserves older SDK clients and saved sessions.

This fork includes SDK 2.0.53 sources under the Apache 2.0 license;
see [LICENSE](LICENSE). The offline documentation snapshot retains its upstream
attribution in [docs/README.md](docs/README.md).
