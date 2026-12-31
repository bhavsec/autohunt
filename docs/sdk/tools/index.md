# dreadnode.tools

Source: [https://docs.dreadnode.io/sdk/tools/](https://docs.dreadnode.io/sdk/tools/)

<a id="_top"></a>

> API reference for the dreadnode.tools module.

<a id="itemreads"></a>

## ItemReads

Compact, project-scoped reads over the durable Agent Output corpus.

<a id="list_items"></a>

### list\_items

```python
list_items(
    *,
    item_type: Annotated[
        str | None, "Exact item type filter."
    ] = None,
    severity: Annotated[
        list[str] | None,
        "Severity values to include (OR semantics).",
    ] = None,
    status: Annotated[
        list[str] | None,
        "Effective status values to include (OR semantics).",
    ] = None,
    min_severity: Annotated[
        str | None,
        "Minimum severity threshold, such as high.",
    ] = None,
    category: Annotated[
        str | None, "Exact category filter."
    ] = None,
    capability: Annotated[
        list[str] | None,
        "Producing capability names to include.",
    ] = None,
    source: Annotated[
        list[str] | None,
        "Provenance values to include: api, runtime, or extracted.",
    ] = None,
    session_id: Annotated[
        str | None, "Exact originating session UUID."
    ] = None,
    sort: Annotated[
        Literal["created_at", "severity", "status"],
        "Sort field.",
    ] = "created_at",
    order: Annotated[
        Literal["asc", "desc"], "Sort direction."
    ] = "desc",
    page: Annotated[int, "Page number, starting at 1."] = 1,
    limit: Annotated[
        int, "Maximum summaries to return (1-200)."
    ] = 50,
    include_facets: Annotated[
        bool,
        "Include filter-aware value counts in the response.",
    ] = False,
) -> dict[str, t.Any]
```

List compact item summaries for iterative traversal.

<a id="read_item"></a>

### read\_item

```python
read_item(
    item: Annotated[
        str,
        "The exact item ref assigned by an agent, or the item's UUID.",
    ],
    *,
    include_links: Annotated[
        bool,
        "Include readable incoming and outgoing item links.",
    ] = True,
) -> dict[str, t.Any]
```

Read one complete structured item and its graph neighborhood.

<a id="search_items"></a>

### search\_items

```python
search_items(
    query: Annotated[
        str,
        "Non-empty full-text query over item metadata and structured payloads.",
    ],
    *,
    item_type: Annotated[
        str | None, "Exact item type filter."
    ] = None,
    severity: Annotated[
        list[str] | None, "Severity values to include."
    ] = None,
    status: Annotated[
        list[str] | None,
        "Effective status values to include.",
    ] = None,
    min_severity: Annotated[
        str | None, "Minimum severity threshold."
    ] = None,
    category: Annotated[
        str | None, "Exact category filter."
    ] = None,
    capability: Annotated[
        list[str] | None,
        "Producing capability names to include.",
    ] = None,
    source: Annotated[
        list[str] | None, "Provenance values to include."
    ] = None,
    session_id: Annotated[
        str | None, "Exact originating session UUID."
    ] = None,
    sort: Annotated[
        Literal[
            "created_at", "severity", "status", "relevance"
        ],
        "Sort field.",
    ] = "relevance",
    order: Annotated[
        Literal["asc", "desc"], "Sort direction."
    ] = "desc",
    page: Annotated[int, "Page number, starting at 1."] = 1,
    limit: Annotated[
        int, "Maximum summaries to return (1-200)."
    ] = 50,
    include_facets: Annotated[
        bool,
        "Include filter-aware value counts in the response.",
    ] = False,
) -> dict[str, t.Any]
```

Search items and return compact summaries with bounded match previews.

<a id="memory"></a>

## Memory

Provides a stateful, in-memory key-value store for the toolset’s lifetime.

This toolset allows the agent to save, retrieve, and manage data, enabling it to
remember information across multiple steps and tool calls.

<a id="clear_memory"></a>

### clear\_memory

```python
clear_memory(
    key: Annotated[
        str | None,
        "The specific key to clear. If not provided, all memory is cleared.",
    ] = None,
) -> str
```

Clears a specific key from memory, or clears all memory if no key is provided.

<a id="dump"></a>

### dump

```python
dump() -> dict[str, str]
```

Return a snapshot of the current memory contents.

Non-tool method — for consumers that need to inspect or persist the
memory state after a toolset’s lifetime (e.g. attaching the contents
to a judgement’s metadata for audit).

<a id="list_memory_keys"></a>

### list\_memory\_keys

```python
list_memory_keys() -> list[str]
```

Lists all keys currently stored in memory.

<a id="retrieve_memory"></a>

### retrieve\_memory

```python
retrieve_memory(
    key: Annotated[
        str, "The key of the value to retrieve."
    ],
) -> str
```

Retrieves a value from memory using the specified key.

<a id="save_memory"></a>

### save\_memory

```python
save_memory(
    key: Annotated[
        str, "The unique key to store the value under."
    ],
    value: Annotated[
        str, "The string value to store in memory."
    ],
) -> str
```

Saves a value to memory with the specified key, overwriting any existing value.

<a id="projectmemory"></a>

## ProjectMemory

Platform-backed durable memory scoped to the active project.

<a id="close_memory"></a>

### close\_memory

```python
close_memory(
    memory_id: Annotated[
        str, "Project memory UUID to close."
    ],
    expected_version: Annotated[
        int, "Current latest version for optimistic close."
    ],
    close_reason: Annotated[
        str,
        "Close reason (resolved, stale, duplicate, etc.).",
    ],
    *,
    note: Annotated[
        str | None, "Optional close note for audit trail."
    ] = None,
) -> dict[str, t.Any]
```

Close a durable project memory record.

<a id="get_memory"></a>

### get\_memory

```python
get_memory(
    memory_id: Annotated[
        str, "Project memory UUID to load."
    ],
    *,
    include_closed: Annotated[
        bool, "Allow loading closed memories."
    ] = False,
) -> dict[str, t.Any]
```

Load one durable project memory by id.

<a id="list_memories"></a>

### list\_memories

```python
list_memories(
    *,
    include_closed: Annotated[
        bool,
        "Include closed memories in results. Defaults to false.",
    ] = False,
    subtype: Annotated[
        str | None, "Optional subtype filter."
    ] = None,
    session_id: Annotated[
        str | None,
        "Only memories created, updated, or closed in this session UUID, such as the session_id on an item. Set include_closed to see the ones it closed.",
    ] = None,
    limit: Annotated[
        int, "Maximum number of records to return (1-200)."
    ] = 50,
    page: Annotated[
        int,
        "1-indexed page of `limit` records, most recently updated first. When the result has `has_more` set, request the next page to see older memories.",
    ] = 1,
) -> dict[str, t.Any]
```

List durable memories for the active project, one page at a time.

<a id="save_memory-1"></a>

### save\_memory

```python
save_memory(
    title: Annotated[str, "Memory title."],
    body: Annotated[str, "Memory body content."],
    *,
    summary: Annotated[
        str | None, "Optional summary."
    ] = None,
    subtype: Annotated[
        str | None, "Optional subtype tag."
    ] = None,
    payload_json: Annotated[
        dict[str, Any] | None,
        "Optional structured payload attached to the memory.",
    ] = None,
    memory_id: Annotated[
        str | None,
        "Memory UUID for updates. Omit to create.",
    ] = None,
    expected_version: Annotated[
        int | None,
        "Required for updates; optimistic concurrency version.",
    ] = None,
) -> dict[str, t.Any]
```

Create or update durable project memory.

<a id="submission"></a>

## Submission

Platform-backed item staging tools scoped to the active project.

Local TUI sessions do not require `DREADNODE_RUNTIME_ID`. Managed sandboxes
supply their runtime identity automatically.

<a id="list_staging_actions"></a>

### list\_staging\_actions

```python
list_staging_actions() -> dict[str, t.Any]
```

List enabled submission actions that allow agent staging.

<a id="stage_item"></a>

### stage\_item

```python
stage_item(
    item_id: Annotated[str, "Item UUID to stage."],
    action_id: Annotated[
        str, "Submission action UUID to stage for."
    ],
) -> dict[str, t.Any]
```

Stage an item for later human review.

The stage records which session, run and capability staged it. With a
runtime the capability is checked against what the runtime has installed;
a local session’s capability is attributed to the caller’s organization,
or to a visible public capability of that name, and marked self-reported
by its empty runtime id.

<a id="usercancelled"></a>

## UserCancelled

Raised inside `ask_user` when the user cancels the prompt.

The `@tool` decorator catches it and surfaces it to the LLM as a
structured tool error. Distinct from `CancelledError` (which
signals turn-abort and must propagate untouched through the asyncio
cancellation machinery).

<a id="ask_user"></a>

## ask\_user

```python
ask_user(
    question: Annotated[
        str | None,
        "The question to ask the user (single-question shorthand).",
    ] = None,
    options: Annotated[
        list[str] | list[HumanPromptOption] | None,
        "Optional list of choices for the single-question shorthand.",
    ] = None,
    *,
    questions: Annotated[
        list[HumanQuestion] | None,
        "Bundle of questions. Mutually exclusive with the ``question`` shorthand.",
    ] = None,
    request_id: Annotated[
        str | None, "Optional request id override."
    ] = None,
) -> str
```

Ask the user one or more questions and wait for their response.

Use this tool when you need:

- Clarification on ambiguous requirements
- User preference between options
- Confirmation before destructive actions
- Additional information to proceed

**Best Practices**

- Ask specific, clear questions
- Provide options when choices are limited
- Don’t ask unnecessary questions (use your judgment first)
- Explain why you’re asking if it’s not obvious

**Examples**

Free-form question:

```python
ask_user("What authentication method should I use?")
```

Multiple choice:

```python
ask_user(
    "Which database should I configure?",
    options=["PostgreSQL", "MySQL", "SQLite"],
)
```

Multi-question bundle:

```python
ask_user(questions=[
    HumanQuestion(kind="choice", prompt="Framework?",
                  options=[HumanPromptOption(label="React"),
                           HumanPromptOption(label="Vue")]),
    HumanQuestion(kind="input", prompt="App name?"),
])
```

**Returns:**

- `str`
  –Selected label / typed text for a single question, or a
- `str`
  –newline-joined `Header: answer` block for bundles.

**Raises:**

- `UserCancelled`
  –when the user cancels the prompt or runs in
  headless mode (where no human is available).

<a id="bash"></a>

## bash

```python
bash(
    cmd: str,
    *,
    timeout: int = 120,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
    input: str | None = None,
) -> str
```

Execute a bash command in a subprocess.

Use for shell commands, scripts, or operations requiring shell features.

**Parameters:**

- **`cmd`**
  (`str`)
  –Bash command to execute.
- **`timeout`**
  (`int`, default:
  `120`
  )
  –Maximum execution time in seconds.
- **`cwd`**
  (`str | None`, default:
  `None`
  )
  –Working directory for the command.
- **`env`**
  (`dict[str, str] | None`, default:
  `None`
  )
  –Additional environment variables.
- **`input`**
  (`str | None`, default:
  `None`
  )
  –Text to send to stdin.

**Returns:**

- `str`
  –Command output.

<a id="confirm"></a>

## confirm

```python
confirm(
    action: Annotated[
        str, "Description of the action to confirm"
    ],
    *,
    default_yes: Annotated[
        bool,
        "Whether to default to yes if the answer is unclear",
    ] = False,
) -> bool
```

Ask user to confirm an action.

Returns True if confirmed, False if rejected. Cancel (Esc, or
headless auto-cancel) is treated as the safe default and returns
`default_yes`.

**Parameters:**

- **`action`**
  (`Annotated[str, 'Description of the action to confirm']`)
  –What you’re asking to confirm.
- **`default_yes`**
  (`Annotated[bool, 'Whether to default to yes if the answer is unclear']`, default:
  `False`
  )
  –Value returned when the user cancels or gives an
  ambiguous response.

**Returns:**

- `bool`
  –True if user confirms, False otherwise.

<a id="default_tools"></a>

## default\_tools

```python
default_tools(
    *,
    additional_toolsets: list[Toolset] | None = None,
    include_items: bool = False,
) -> dict[str, Tool | Toolset]
```

All standard tools, keyed by function name.

Imports are deferred to avoid circular dependencies.

<a id="delete_lines"></a>

## delete\_lines

```python
delete_lines(
    path: Annotated[str, "Path to the file"],
    start_line: Annotated[
        int, "First line to delete (1-indexed)"
    ],
    end_line: Annotated[
        int, "Last line to delete (inclusive)"
    ],
    *,
    cwd: Annotated[str | None, "Working directory"] = None,
) -> str
```

Delete a range of lines from a file.

Line numbers are 1-indexed and inclusive on both ends.

**Parameters:**

- **`path`**
  (`Annotated[str, 'Path to the file']`)
  –Path to the file.
- **`start_line`**
  (`Annotated[int, 'First line to delete (1-indexed)']`)
  –First line to delete (1-indexed).
- **`end_line`**
  (`Annotated[int, 'Last line to delete (inclusive)']`)
  –Last line to delete (1-indexed, inclusive).
- **`cwd`**
  (`Annotated[str | None, 'Working directory']`, default:
  `None`
  )
  –Working directory for relative paths.

**Returns:**

- `str`
  –Success message with deleted line count.

<a id="edit_file"></a>

## edit\_file

```python
edit_file(
    path: Annotated[str, "Path to the file to edit"],
    old_string: Annotated[
        str, "Text to replace (fuzzy matching supported)"
    ],
    new_string: Annotated[str, "Replacement text"],
    *,
    replace_all: Annotated[
        bool, "Replace all occurrences"
    ] = False,
    cwd: Annotated[
        str | None,
        "Working directory (defaults to current)",
    ] = None,
) -> str
```

Perform surgical text replacement in a file with fuzzy matching.

You MUST use the `read` tool at least once before editing a file to
understand the exact content. Preserve the exact indentation
(tabs/spaces) as it appears in the file.

- The edit will FAIL if `old_string` is not found in the file.
- The edit will FAIL if `old_string` matches multiple locations.
  Provide more surrounding context to make the match unique, or use
  `replace_all=True` to change every occurrence.
- For multiple edits to the same file, prefer `multiedit`.
- Use `replace_all=True` for renaming variables/functions across
  the file.

**Parameters:**

- **`path`**
  (`Annotated[str, 'Path to the file to edit']`)
  –Path to the file to edit.
- **`old_string`**
  (`Annotated[str, 'Text to replace (fuzzy matching supported)']`)
  –Text to find (fuzzy matching supported).
- **`new_string`**
  (`Annotated[str, 'Replacement text']`)
  –Replacement text.
- **`replace_all`**
  (`Annotated[bool, 'Replace all occurrences']`, default:
  `False`
  )
  –Replace all occurrences. Default: False.
- **`cwd`**
  (`Annotated[str | None, 'Working directory (defaults to current)']`, default:
  `None`
  )
  –Working directory for relative paths.

**Returns:**

- `str`
  –Success message with edit details.

<a id="insert_lines"></a>

## insert\_lines

```python
insert_lines(
    path: Annotated[str, "Path to the file"],
    line_number: Annotated[
        int, "Line number to insert at (1-indexed)"
    ],
    content: Annotated[str, "Content to insert"],
    *,
    cwd: Annotated[str | None, "Working directory"] = None,
) -> str
```

Insert content at a specific line number.

Line numbers are 1-indexed. Content is inserted BEFORE the specified line.
Use line\_number=1 to insert at the beginning.
Use a line number past the end to append.

**Parameters:**

- **`path`**
  (`Annotated[str, 'Path to the file']`)
  –Path to the file.
- **`line_number`**
  (`Annotated[int, 'Line number to insert at (1-indexed)']`)
  –Line to insert before (1-indexed).
- **`content`**
  (`Annotated[str, 'Content to insert']`)
  –Content to insert.
- **`cwd`**
  (`Annotated[str | None, 'Working directory']`, default:
  `None`
  )
  –Working directory for relative paths.

**Returns:**

- `str`
  –Success message.

<a id="link_items"></a>

## link\_items

```python
link_items(
    source: Annotated[
        str,
        "The item the link starts from — its ref or id.",
    ],
    target: Annotated[
        str, "The item to link to — its ref or id."
    ],
    relationship: Annotated[
        str,
        "Relationship label, e.g. 'affects', 'evidence_of', 'related'.",
    ],
) -> str
```

Create a directed link between two existing items (same project).

E.g. link a finding to the asset it affects. Address items by ref or id.

<a id="multiedit"></a>

## multiedit

```python
multiedit(
    path: Annotated[str, "Path to the file to edit"],
    edits: Annotated[
        list[dict[str, Any]],
        "Array of edits: [{old_string, new_string, replace_all?}, ...]",
    ],
    *,
    cwd: Annotated[
        str | None,
        "Working directory (defaults to current)",
    ] = None,
) -> str
```

Apply multiple edits to a single file in one operation.

Prefer this tool over `edit_file` when you need to make multiple
changes to the same file. Each edit in the array should have:

- `old_string`: text to find (must match file contents)
- `new_string`: replacement text
- `replace_all` (optional): replace all occurrences

All edits are applied **in sequence** — each edit operates on the
result of the previous one. All edits must succeed or none are
applied. Since edits are sequential, ensure earlier edits don’t
affect the text that later edits are trying to find.

**Parameters:**

- **`path`**
  (`Annotated[str, 'Path to the file to edit']`)
  –Path to the file.
- **`edits`**
  (`Annotated[list[dict[str, Any]], 'Array of edits: [{old_string, new_string, replace_all?}, ...]']`)
  –List of edit operations.
- **`cwd`**
  (`Annotated[str | None, 'Working directory (defaults to current)']`, default:
  `None`
  )
  –Working directory for relative paths.

**Returns:**

- `str`
  –Summary of all edits applied.

<a id="python"></a>

## python

```python
python(
    code: str,
    *,
    timeout: int = 120,
    cwd: str | None = None,
    env: dict[str, str] | None = None,
) -> str
```

Execute Python code in a subprocess.

Use for custom logic, data processing, or operations not covered by other tools.
Results must be printed to stdout to be captured.

**Parameters:**

- **`code`**
  (`str`)
  –Python code to execute.
- **`timeout`**
  (`int`, default:
  `120`
  )
  –Maximum execution time in seconds.
- **`cwd`**
  (`str | None`, default:
  `None`
  )
  –Working directory for the command.
- **`env`**
  (`dict[str, str] | None`, default:
  `None`
  )
  –Additional environment variables.

**Returns:**

- `str`
  –Python process output.

<a id="report_item"></a>

## report\_item

```python
report_item(
    item_type: Annotated[
        str,
        "The kind of structured output to report. Use 'finding' for a triageable observation or issue; use 'asset' for a host, service, file, account, endpoint, artifact, or other thing you observed or produced; use a capability-defined type when the capability declares one in produces.",
    ],
    data: Annotated[
        dict[str, Any],
        "The JSON payload for the chosen item_type. Include the required fields for that type; for custom types, follow the Pydantic model and field descriptions exposed in this tool schema.",
    ],
    *,
    ref: Annotated[
        str | None,
        "Optional short name you assign this item (e.g. 'web-1', 'finding-3'), unique within the project. Use it later to link or update this item without tracking its server id — preferred over passing raw ids.",
    ] = None,
    title: Annotated[
        str | None,
        "Optional explicit title for listing/filtering (defaults to data.title).",
    ] = None,
    severity: Annotated[
        ItemSeverity | None,
        "Optional explicit severity for filtering (defaults to data.severity).",
    ] = None,
    links: Annotated[
        list[dict[str, str]] | None,
        "Optional links to existing items, created with this one. Each entry is {'target_ref': <a ref you assigned earlier>, 'relationship': <label e.g. 'affects'>}. You may use 'target_id' instead of 'target_ref'. E.g. report a finding linked to its asset's ref.",
    ] = None,
) -> str
```

Report a structured item back to the platform for the current run.

Items are surfaced in the project UI, filterable by type and severity, and
traceable to this session/span. Emit one call per distinct finding, asset, or
capability-defined record. Do not use this for narrative summaries.

Assign a `ref` so you can link/update this item later by name. Returns the
item’s ref and id.

<a id="update_item"></a>

## update\_item

```python
update_item(
    item: Annotated[
        str,
        "The item to edit — the ref you assigned, or its id, from report_item.",
    ],
    *,
    data: Annotated[
        dict[str, Any] | None,
        "Replacement payload (re-validated against the item's type). Omit to keep.",
    ] = None,
    title: Annotated[str | None, "New title."] = None,
    severity: Annotated[
        ItemSeverity | None,
        "New severity (for findings). Folded into the item's data payload.",
    ] = None,
    status: Annotated[
        Literal[
            "open",
            "triaged",
            "verified",
            "resolved",
            "dismissed",
        ]
        | None,
        "New status: 'verified' (confirmed real), 'dismissed' (false positive), 'triaged' (reviewed), 'resolved' (fixed). Recorded in the disposition overlay.",
    ] = None,
    notes: Annotated[
        str | None,
        "Free-form notes to record on the item — e.g. WHY you dismissed or verified a finding (the evidence and reasoning behind the status). Recorded in the disposition overlay alongside status. Notes alone do not change the status.",
    ] = None,
    clear_status: Annotated[
        bool,
        "Set true to remove a previously-set status, returning the finding to the untriaged 'needs review' queue (undoes a prior triage decision). Cannot be combined with status.",
    ] = False,
) -> str
```

Edit an item you previously reported (correct data, change severity/status).

`status`/`notes` update the triage overlay; `clear_status` un-triages.
Only provided fields change. Address the item by its ref or id.
