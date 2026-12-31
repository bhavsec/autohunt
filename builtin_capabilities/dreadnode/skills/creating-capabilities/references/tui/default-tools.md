<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/tui/default-tools.mdx -->
<!-- public: https://docs.dreadnode.io/tui/default-tools/ -->
<!-- bundle: capability-authoring.json (regenerate via `just docs sync` or pre-commit) -->

# Default tools

> The default tools every Dreadnode agent ships with — file ops, execution, web research, session state, and memory.

Every agent runs on top of a fixed tool pool. Capabilities add to it — they never remove from it. The tools below are available in every session, for every agent, regardless of which capabilities are installed.

Note

None of these tools prompt for approval by default. In interactive mode, the session policy can still pause a tool call before it runs (see [Autonomy](https://docs.dreadnode.io/tui/autonomy/)) — but the tool itself does not classify any of its calls as dangerous. If you need stricter gating, register a custom policy.

## File operations

| Tool    | Parameters                                                 | Does                                                                       |
| ------- | ---------------------------------------------------------- | -------------------------------------------------------------------------- |
| `read`  | `file_path: str`, `offset: int?`, `limit: int?`            | Read a file with line numbers, pagination, binary detection                |
| `write` | `file_path: str`, `content: str`, `cwd: str?`              | Write or overwrite a file, creating parent directories                     |
| `ls`    | `path: str?`, `ignore: list[str]?`, `cwd: str?`            | Tree-style listing with sensible ignores (`.git`, `node_modules`, `.venv`) |
| `glob`  | `pattern: str`, `path: str?`, `cwd: str?`                  | Find files by glob — ripgrep-backed, `pathlib` fallback                    |
| `grep`  | `pattern: str`, `path: str?`, `include: str?`, `cwd: str?` | Regex content search — ripgrep-backed                                      |

## Edits

Edits are surgical by design — they fail rather than produce wrong output when the expected state doesn’t match.

| Tool           | Parameters                                                                                  | Does                                                      |
| -------------- | ------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| `edit_file`    | `path: str`, `old_string: str`, `new_string: str`, `replace_all: bool = False`, `cwd: str?` | Fuzzy-matched text replacement in one file                |
| `multiedit`    | `path: str`, `edits: list[dict]`, `cwd: str?`                                               | Apply several sequential edits to one file atomically     |
| `delete_lines` | `path: str`, `start_line: int`, `end_line: int`, `cwd: str?`                                | Delete an inclusive line range                            |
| `insert_lines` | `path: str`, `line_number: int`, `content: str`, `cwd: str?`                                | Insert content before a 1-indexed line                    |
| `apply_patch`  | `patch_text: str`, `cwd: str?`                                                              | Apply a multi-file `Add`/`Update`/`Delete` patch envelope |

## Execution

| Tool     | Parameters                                                                 | Does                                                   |
| -------- | -------------------------------------------------------------------------- | ------------------------------------------------------ |
| `bash`   | `cmd: str`, `timeout: int = 120`, `cwd: str?`, `env: dict?`, `input: str?` | Run a shell command via `bash -c` with timeout control |
| `python` | `code: str`, `timeout: int = 120`, `cwd: str?`, `env: dict?`               | Execute a Python snippet in a subprocess (stdout only) |

## Network

The web toolchain is intentionally split by job: use `web_search` to discover candidate sources, `web_extract` to turn selected URLs into comparable evidence, and `fetch` when you need direct single-page retrieval.

| Tool          | Parameters                                                                                                  | Does                                                                                                                                                                                                         |
| ------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `fetch`       | `url: str`, `format: "markdown"\|"text"\|"html" = "markdown"`, `timeout: int = 30`, `headers: dict?`        | HTTP `GET` for a single URL. Returns structured metadata (`final_url`, `content_type`, `title`, `truncated`) plus fetched content. 5 MB download cap, 50 KB output cap. Optional HTML → markdown             |
| `web_search`  | `query: str`, `num_results: int = 5`, `allowed_domains: list[str]?`, `blocked_domains: list[str]?`          | Web search. Returns structured result metadata (`title`, `url`, `snippet`, `domain`, `rank`, plus `backend` and `warnings`). Provider selection is runtime-controlled (see below); the agent does not choose |
| `web_extract` | `urls: list[str]`, `format: "markdown"\|"text"\|"html" = "markdown"`, `timeout: int = 30`, `headers: dict?` | Research-oriented multi-page extraction. Accepts up to 5 unique URLs, deduplicates repeats, and returns one structured page record per URL with success/error state                                          |

`web_search` is backend-pluggable but selection is runtime-controlled, not agent-controlled. When the SDK is signed in to a Dreadnode profile (CLI args, env vars, or `~/.dreadnode/config.yaml`), it gets a hosted, Brave-backed search by default — no per-user provider key required. The auto chain is `platform → firecrawl → exa → google → duckduckgo`; the SDK picks the first configured option. Set `FIRECRAWL_API_KEY` (with optional `FIRECRAWL_API_URL`), `EXA_API_KEY`, or `GOOGLE_API_KEY` + `GOOGLE_CSE_ID` to override the platform default with your own provider. `DREADNODE_WEB_SEARCH_BACKEND` pins a preferred backend globally; if the pinned backend isn’t configured the resolver warns and falls through to the auto chain. If the platform backend is transiently unavailable (5xx), the SDK silently falls through to the next configured backend; the answering provider is always reported in the response’s `backend` field.

The hosted backend requires the `tools:execute` scope, which every user role holds. An agent running inside a hosted evaluation, optimization or training sandbox is issued a credential without it, because those sandboxes have no public egress and the hosted search would otherwise reach the web on their behalf. There, `web_search` returns `success: false` with the rejection in `warnings` rather than falling through to another provider. Interactive runtimes keep the hosted backend.

## Session state

These tools don’t touch the outside world — they manipulate session-visible state the agent uses to stay organized.

| Tool     | Parameters                                                                                                       | Does                                                                                                                                                                                                                                                                        |
| -------- | ---------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `report` | `content: str?`, `source_path: str?`, `title: str?`, `filename: str?`, `format: "markdown"\|"text" = "markdown"` | Persist a named report under `~/.dreadnode/reports/` (honors `configure(cache=...)`) and log it as an artifact. Pass exactly one of `content` (full body) or `source_path` (existing file on disk) — agents must not use this tool to point at a file they wrote elsewhere. |
| `think`  | `thought: str`                                                                                                   | Record a reasoning step as a no-op log entry — a scratchpad                                                                                                                                                                                                                 |
| `todo`   | `todos: list[TodoItem]`                                                                                          | Replace the session’s todo list and emit progress metrics                                                                                                                                                                                                                   |

A `TodoItem` is `{id: str, content: str, status: "pending" | "in_progress" | "completed" | "cancelled", priority: "high" | "medium" | "low"}`.

## Human-in-the-loop

`ask_user` is the tool agents call when they genuinely need input. In interactive mode it pauses the turn and surfaces a prompt above the composer; under autonomous mode (`HeadlessSessionPolicy`) it raises `UserCancelled` immediately so the agent sees a clean cancellation and keeps moving.

| Tool       | Parameters                                                                                | Does                                    |
| ---------- | ----------------------------------------------------------------------------------------- | --------------------------------------- |
| `ask_user` | `question: str?`, `options: list?`, `questions: list[HumanQuestion]?`, `request_id: str?` | Pause and prompt the user for an answer |
| `confirm`  | `action: str`, `default_yes: bool = False`                                                | Yes/No wrapper around `ask_user`        |

`ask_user` accepts either `question` (with optional `options`) for a single-question prompt, or `questions=[HumanQuestion(...), ...]` for a multi-question bundle. Each `HumanQuestion` has `kind: "choice" | "input"`, `prompt`, an optional `header` (for the bundle tab bar), `options` (required for choice), `multiple: bool` (multi-select), and `custom: bool` (default true; appends a “Type something.” escape hatch to the option list).

The return value is the selected label, the typed text, or — for bundles — a per-question summary string. Cancellation raises `UserCancelled`, which the `@tool` wrapper catches and surfaces to the LLM as a structured tool error.

See [Prompts and approvals](https://docs.dreadnode.io/tui/prompts-and-approvals/) for what the reader sees when these fire.

## Project output (connected sessions)

When platform sync is enabled, the session has an active project, and the current credential has effective `items:read` access, agents receive three read tools for the project’s [Agent Output](../capabilities/agent-output.md):

| Tool           | Does                                                                    |
| -------------- | ----------------------------------------------------------------------- |
| `read_item`    | Load one complete record and its readable links by exact ref or UUID    |
| `list_items`   | Page through compact summaries with type, severity, status, and filters |
| `search_items` | Search record metadata and structured payload keys and scalar values    |

These reads do not require a capability to declare `produces`. The runtime uses a platform-computed grant rather than guessing from the session kind, and the API rechecks every call. `search_items` defaults to relevance ordering. `list_items` and `search_items` return `next_page` when more summaries remain; use `read_item` to load the full structured payload and graph neighborhood for a selected result.

## Memory

The `Memory` toolset exposes a per-session key/value store through four methods:

| Method             | Parameters               | Does                                  |
| ------------------ | ------------------------ | ------------------------------------- |
| `save_memory`      | `key: str`, `value: str` | Store a value under `key`             |
| `retrieve_memory`  | `key: str`               | Read the value stored under `key`     |
| `list_memory_keys` |                          | List every key the session has stored |
| `clear_memory`     | `key: str?`              | Clear one key, or the entire store    |

Memory is per-session and in-memory — a `/new` session starts empty, and the store doesn’t survive across runtime restarts.

### Project Memory (durable, project-scoped)

When platform sync is enabled and the session is running against a project, agents also get the `ProjectMemory` toolset for cross-run memory (`list_memories`, `get_memory`, `save_memory`, `close_memory`). Pass `session_id` to `list_memories`, such as the session on an item, to see the memories that session created, updated, or closed. Closed memories only appear when you also pass `include_closed=True`.

`list_memories` returns one page of up to `limit` memories (default 50, at most 200), most recently updated first. The result’s `total` counts every memory matching the filters, and `has_more` is set when there is another page; pass `page=2` and so on to read older memories.

Each new CLI session preloads 20 open project memories as background context. Set a count from 1 to 200 for every foreground and background session created during the launch:

Terminal window

```
dn --project-memory-preload-limit 50
dn --print --prompt "Summarize the project constraints" --project-memory-preload-limit 50
```

Resumed sessions keep their original preload context. Start a new session to use a different limit.

Use Project Memory for durable, reusable context that should survive beyond one session:

* Stable project constraints and guardrails
* Long-lived decisions and rationale
* Known facts that future runs should preload as background context

Avoid saving transient or sensitive content:

* Temporary scratch notes for a single turn/session
* Secrets or credentials
* Large raw transcripts that don’t add durable value

Caution

Reports are not automatically converted into Project Memory. If a report contains durable context, explicitly call `ProjectMemory.save_memory` with the distilled takeaway.

Note

Open **Agents → Memories** in the app to review and edit project memories. Use a memory’s status badge in the table or detail pane to close or reopen it. Closing requires a reason and excludes the memory from future agent context by default. To close or reopen several at once, tick their checkboxes and choose **Close** or **Reopen** in the bar that appears. A memory an agent changed after the table loaded is skipped, and stays selected while the current filter still shows it. Adding, editing, closing, and reopening memories needs contributor access to the workspace, for people and for agents running on their behalf. The Open, Closed, and All controls filter the table without changing the active project. Open the changelog and select a version to inspect its additions and deletions by field.

## What isn’t on this list

* **Capability tools.** Anything from a loaded capability (e.g. `dreadnode_cli` from the bundled `dreadnode` capability, or tools from a capability you install). Browse the capabilities screen (`Ctrl+P`) to see what’s loaded.
* **MCP tools.** Tools exposed by MCP servers the runtime has connected to.
* **Subagent delegation.** A capability can declare `links` that synthesize delegate tools; none are present by default.

The active runtime’s full tool list is visible from the tools dialog.
