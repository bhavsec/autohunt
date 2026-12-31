# dreadnode.agents

Source: [https://docs.dreadnode.io/sdk/agents/](https://docs.dreadnode.io/sdk/agents/)

<a id="_top"></a>

> API reference for the dreadnode.agents module.

<a id="agent"></a>

## Agent

Agent abstraction for applying tools, event logic, and message state to LLM generation.

Now extends Executor for consistent streaming/tracing patterns.

Args:

```python
name: The name of the agent.
description: A brief description of the agent.
tags: Tags associated with the agent.
label: An optional label for the agent.
agent_id: The unique identifier for this agent instance.
model: Inference model (generator or identifier).
instructions: The agent's core instructions.
cache: How to handle cache_control entries on inference messages.
tools: Tools the agent can use.
tool_mode: The tool calling mode to use.
stop_conditions: The logical condition for successfully stopping a run.
hooks: Hooks to apply during agent execution.
trajectory: Stateful trajectory for this agent.
```

<a id="backoff_base_factor"></a>

### backoff\_base\_factor

```python
backoff_base_factor: float = Config(default=1.0, ge=0)
```

Base factor for exponential backoff: wait = base\_factor \* 2 \*\* (attempt - 1).

<a id="backoff_jitter"></a>

### backoff\_jitter

```python
backoff_jitter: bool = Config(default=True)
```

Whether to add up to `backoff_base_factor` seconds of random jitter to each wait.

<a id="backoff_max_time"></a>

### backoff\_max\_time

```python
backoff_max_time: float = Config(default=300.0, ge=0)
```

Maximum total seconds to spend on retry-safe LLM attempts per step.

<a id="backoff_max_tries"></a>

### backoff\_max\_tries

```python
backoff_max_tries: int = Config(default=8, ge=0)
```

Maximum retries on retry-safe LLM admission failures per step. `0` disables retry.

<a id="engine"></a>

### engine

```python
engine: str | AgentEngine | None = Config(
    default=None, expose_as=str | None
)
```

Owner of the agent loop. `None`/`"native"` runs the in-process loop; a
built-in name (e.g. `"claude-code"`) or a `mod:attr` reference delegates the
loop to a foreign harness while sessions/eval/optimization/policy keep working.

<a id="generate_params_extra"></a>

### generate\_params\_extra

```python
generate_params_extra: dict[str, Any] = Config(
    default_factory=dict
)
```

Extra parameters merged into GenerateParams for every generation (e.g. thinking config).

<a id="generation_timeout"></a>

### generation\_timeout

```python
generation_timeout: int | None = Config(default=None)
```

Timeout in seconds for each LLM generation call. None = no timeout.

<a id="history"></a>

### history

```python
history: list[Message]
```

Get conversation history.

<a id="max_steps"></a>

### max\_steps

```python
max_steps: int = Config(default=1000, ge=1)
```

Maximum number of generation/tool steps before the agent stops.

<a id="reset"></a>

### reset

```python
reset() -> Trajectory
```

Reset the agent’s internal state.

<a id="run"></a>

### run

```python
run(
    goal: str,
    *,
    reset: bool = True,
    trajectory: Trajectory | None = None,
) -> Trajectory
```

Execute the agent and return the trajectory.

<a id="stream"></a>

### stream

```python
stream(
    goal: str,
    *,
    reset: bool = True,
    trajectory: Trajectory | None = None,
    message_metadata: dict[str, Any] | None = None,
) -> t.AsyncIterator[t.AsyncGenerator[AgentEvent, None]]
```

Stream agent execution.

**Parameters:**

- **`goal`**
  (`str`)
  –Input message for the agent.
- **`message_metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Informational metadata attached to this turn’s user message.
- **`reset`**
  (`bool`, default:
  `True`
  )
  –If True, start new conversation. If False, continue existing.
  Ignored when *trajectory* is provided.
- **`trajectory`**
  (`Trajectory | None`, default:
  `None`
  )
  –External trajectory to operate on. When provided the
  agent’s internal trajectory is left untouched and all
  events accumulate on the supplied object instead.

<a id="task"></a>

### task

```python
task(*, name: str | None = None) -> Task[[str], Trajectory]
```

Convert this agent to a Task for use with Evaluation or Study.

The resulting Task takes a goal string and returns a Trajectory.
This is the bridge between Agent and the evaluation/optimization systems.

**Parameters:**

- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the task. Defaults to agent name.

**Returns:**

- `Task[[str], Trajectory]`
  –A Task that wraps agent.run().

Example

```python
agent = Agent(name="my_agent", ...)


# Use with Evaluation
evaluation = Evaluation(
    task=agent.as_task(),
    dataset=[{"goal": "..."}],
    scorers=[my_scorer],
)
result = await evaluation.run()


# Use with Study
study = Study(
    task_factory=lambda params: agent.with_(**params).as_task(),
    ...
)
```

<a id="agentwarning"></a>

## AgentWarning

<a id="warning-raised-when-an-agent-is-used-in-a-way-that-may-not-be-safe-or-intendedtoolmode"></a>

## Warning raised when an agent is used in a way that may not be safe or intended. ToolMode

```python
ToolMode = Literal[
    "auto",
    "api",
    "xml",
    "json",
    "json-in-xml",
    "json-with-tag",
    "pythonic",
]
```

How tool calls are handled.

- `auto`: The method is chosen based on support (api w/ fallback to json-in-xml).
- `api`: Tool calls are delegated to api-provided function calling.
- `xml`: Tool calls are parsed in a nested XML format which is native to Rigging.
- `json`: Tool calls are parsed as raw name/arg JSON anywhere in assistant message content.
- `json-in-xml`: Tool calls are parsed using JSON for arguments, and XML for everything else.
- `json-with-tag`: Tool calls are parsed as name/arg JSON structures inside an XML tag to identify it.
- `pythonic`: Tool calls are parsed as pythonic function call syntax.

<a id="toolsource"></a>

## ToolSource

```python
ToolSource = Literal[
    "builtin",
    "python",
    "command",
    "mcp",
    "synthetic",
    "bundled",
]
```

The origin of a tool. See CAP-IDENT-001 in specs/capabilities/runtime.md.

<a id="current_tool_call"></a>

## current\_tool\_call

```python
current_tool_call: ContextVar[ToolCall | None] = ContextVar(
    "current_tool_call", default=None
)
```

The tool call whose function is running, so code inside a tool can name its call.

<a id="tool"></a>

## Tool

Base class for representing a tool to a generator.

<a id="catch"></a>

### catch

```python
catch: bool | Iterable[type[Exception]] = True
```

Whether to catch exceptions and return them as messages.

- `False`: Do not catch exceptions.
- `True`: Catch all exceptions (default).
- `set[type[Exception]]`: Catch only the specified exceptions.

<a id="definition"></a>

### definition

```python
definition: ToolDefinition
```

Returns the tool definition for this tool.
This is used for API calls and should be used
to construct the tool call in the generator.

<a id="description"></a>

### description

```python
description: str
```

A description of the tool.

<a id="fn"></a>

### fn

```python
fn: Callable[P, R] = Field(
    default_factory=lambda: lambda *args, **kwargs: None,
    exclude=True,
)
```

The function to call.

<a id="name"></a>

### name

```python
name: str
```

The bare tool name. Canonical; never rewritten after construction.
See CAP-IDENT-002.

<a id="namespace"></a>

### namespace

```python
namespace: tuple[str, ...] = ()
```

Structural namespace path. Empty for built-in and bundled tools;
`(cap,)` for capability Python tools and synthetic agent-link tools;
`(cap, server)` for MCP tools. See CAP-IDENT-001.

<a id="offload"></a>

### offload

```python
offload: bool = True
```

Whether large tool outputs should be offloaded to disk.

<a id="parameters_schema"></a>

### parameters\_schema

```python
parameters_schema: dict[str, Any]
```

The JSON schema for the tool’s parameters.

<a id="source"></a>

### source

```python
source: ToolSource = 'builtin'
```

The tool’s origin. Paired with `namespace` to determine wire projection.
See CAP-IDENT-001.

<a id="truncate"></a>

### truncate

```python
truncate: int | None = None
```

If set, the maximum number of characters to truncate any tool output to.

<a id="wire_name"></a>

### wire\_name

```python
wire_name: str
```

Wire name as emitted to the LLM function-calling API.

Projects structural identity (`namespace` + `name`) through the
`__` separator rule. Computed fresh on access so post-construction
changes to `namespace` are respected (see CAP-IDENT-002).

<a id="clone"></a>

### clone

```python
clone() -> Tool[P, R]
```

Create a clone of this tool with the same parameters.
Useful for creating tools with the same signature but different names.

<a id="handle_tool_call"></a>

### handle\_tool\_call

```python
handle_tool_call(
    tool_call: ToolCall,
) -> tuple[Message, bool]
```

Handle an incoming tool call from a generator.

**Parameters:**

- **`tool_call`**
  (`ToolCall`)
  –The tool call to handle.

**Returns:**

- `Message`
  –A tuple containing the message to send back to the generator and a
- `bool`
  –boolean indicating whether tool calling should stop.

<a id="with_"></a>

### with\_

```python
with_(
    *,
    name: str | None = None,
    description: str | None = None,
    catch: bool | Iterable[type[Exception]] | None = None,
    truncate: int | None = None,
    offload: bool | None = None,
) -> Tool[P, R]
```

Create a new tool with updated parameters.
Useful for creating tools with the same signature but different names or descriptions.

**Parameters:**

- **`name`**
  (`str | None`, default:
  `None`
  )
  –The name of the tool.
- **`description`**
  (`str | None`, default:
  `None`
  )
  –The description of the tool.
- **`catch`**
  (`bool | Iterable[type[Exception]] | None`, default:
  `None`
  )
  –Whether to catch exceptions and return them as messages.
  - `False`: Do not catch exceptions.
  - `True`: Catch all exceptions (default).
  - `list[type[Exception]]`: Catch only the specified exceptions.
  - `None`: Use the default (`True`)
- **`truncate`**
  (`int | None`, default:
  `None`
  )
  –If set, the maximum number of characters to truncate any tool output to.
- **`offload`**
  (`bool | None`, default:
  `None`
  )
  –Whether large tool outputs should be offloaded to disk.

**Returns:**

- `Tool[P, R]`
  –A new tool with the updated parameters.

<a id="toolmethod"></a>

## ToolMethod

```python
ToolMethod(
    fget: Callable[..., Any],
    name: str,
    description: str,
    *,
    catch: bool | Iterable[type[Exception]] | None,
    parameters_schema: dict[str, Any],
    truncate: int | None,
    signature: Signature,
    type_adapter: TypeAdapter[Any],
)
```

A descriptor that acts as a factory for creating bound Tool instances.

It inherits from `property` to be ignored by pydantic’s `ModelMetaclass`
during field inspection. This prevents validation errors which would
otherwise treat the descriptor as a field and stop tool\_method decorators
from being applied in BaseModel classes.

<a id="toolset"></a>

## Toolset

A Pydantic-based class for creating a collection of related, stateful tools.

Inheriting from this class provides:

- Pydantic’s declarative syntax for defining state (fields).
- Automatic application of the `@configurable` decorator.
- A `get_tools` method for discovering methods decorated with `@dreadnode.tool_method`.
- Support for async context management, with automatic re-entrancy handling.

<a id="name-1"></a>

### name

```python
name: str
```

The name of the toolset, derived from the class name.

<a id="variant"></a>

### variant

```python
variant: str | None = None
```

The variant for filtering tools available in this toolset.

<a id="offload_tool_output"></a>

## offload\_tool\_output

```python
offload_tool_output(
    content: str, tool_call_id: str, tool_name: str
) -> tuple[str, Path]
```

Write tool output to disk and return middle-out summary plus file path.

Output lands at `<cache>/tool-output/<YYYYMMDD-HHMMSS>-<tool_call_id>.txt`,
where `<cache>` is the active Dreadnode instance’s cache directory
(`~/.dreadnode` by default; honors `configure(cache=...)`).

<a id="tool-1"></a>

## tool

```python
tool(
    func: None = None,
    /,
    *,
    name: str | None = None,
    description: str | None = None,
    catch: bool | Iterable[type[Exception]] | None = None,
    truncate: int | None = None,
) -> t.Callable[[t.Callable[P, R]], Tool[P, R]]
```

```python
tool(func: Callable[P, R]) -> Tool[P, R]
```

```python
tool(
    func: Callable[P, R] | None = None,
    /,
    *,
    name: str | None = None,
    description: str | None = None,
    catch: bool | Iterable[type[Exception]] | None = None,
    truncate: int | None = None,
) -> (
    t.Callable[[t.Callable[P, R]], Tool[P, R]] | Tool[P, R]
)
```

Decorator for creating a Tool, useful for overriding a name or description.

> **Note**
>
> If the func contains Config or Context arguments, they will not be exposed
> as part of the tool schema, and you ensure they have default values or
> are correctly passed values.

**Parameters:**

- **`func`**
  (`Callable[P, R] | None`, default:
  `None`
  )
  –The function to wrap.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –The name of the tool.
- **`description`**
  (`str | None`, default:
  `None`
  )
  –The description of the tool.
- **`catch`**
  (`bool | Iterable[type[Exception]] | None`, default:
  `None`
  )
  –Whether to catch exceptions and return them as messages.
  - `False`: Do not catch exceptions.
  - `True`: Catch all exceptions (default).
  - `list[type[Exception]]`: Catch only the specified exceptions.
  - `None`: Use the default (`True`).
- **`truncate`**
  (`int | None`, default:
  `None`
  )
  –If set, the maximum number of characters to truncate any tool output to.

**Returns:**

- `Callable[[Callable[P, R]], Tool[P, R]] | Tool[P, R]`
  –The decorated Tool object.

Example

```python
@tool(name="add_numbers", description="This is my tool")
def add(x: int, y: int) -> int:
    return x + y
```

<a id="tool_method"></a>

## tool\_method

```python
tool_method(
    func: None = None,
    /,
    *,
    variants: list[str] | None = None,
    name: str | None = None,
    description: str | None = None,
    catch: bool | Iterable[type[Exception]] | None = None,
    truncate: int | None = None,
) -> t.Callable[
    [t.Callable[t.Concatenate[t.Any, P], R]],
    ToolMethod[P, R],
]
```

```python
tool_method(
    func: Callable[Concatenate[Any, P], R],
) -> ToolMethod[P, R]
```

```python
tool_method(
    func: Callable[Concatenate[Any, P], R] | None = None,
    /,
    *,
    variants: list[str] | None = None,
    name: str | None = None,
    description: str | None = None,
    catch: bool | Iterable[type[Exception]] | None = None,
    truncate: int | None = None,
) -> (
    t.Callable[
        [t.Callable[t.Concatenate[t.Any, P], R]],
        ToolMethod[P, R],
    ]
    | ToolMethod[P, R]
)
```

Marks a method on a Toolset as a tool, adding it to specified variants.

Use this for any method inside a class that inherits from `dreadnode.Toolset`
to ensure it’s discoverable.

**Parameters:**

- **`variants`**
  (`list[str] | None`, default:
  `None`
  )
  –A list of variants this tool should be a part of.
  If None, it’s added to a “all” variant.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Override the tool’s name. Defaults to the function name.
- **`description`**
  (`str | None`, default:
  `None`
  )
  –Override the tool’s description. Defaults to the docstring.
- **`catch`**
  (`bool | Iterable[type[Exception]] | None`, default:
  `None`
  )
  –Whether to catch exceptions and return them as messages.
  - `False`: Do not catch exceptions.
  - `True`: Catch all exceptions (default).
  - `list[type[Exception]]`: Catch only the specified exceptions.
  - `None`: Use the default (`True`).
- **`truncate`**
  (`int | None`, default:
  `None`
  )
  –The maximum number of characters for the tool’s output.
  Continue

---

Continue execution, optionally with feedback to guide the agent.

<a id="log_metrics"></a>

### log\_metrics

```python
log_metrics(*, step: int) -> None
```

Record continuation metrics for tracing and analytics.

<a id="retry"></a>

## Retry

<a id="log_metrics-1"></a>

### log\_metrics

```python
log_metrics(*, step: int) -> None
```

Record retry metrics for tracing and analytics.
Agent-specific stopping hooks.

This module provides hooks that return Finish() to stop agent execution.
Each factory function returns a Hook instance that can be passed to Agent(hooks=[…]).

<a id="any_tool_use"></a>

## any\_tool\_use

```python
any_tool_use(
    *, count: int = 1, name: str | None = None
) -> Hook
```

Stop after any tool has been used a specified number of times.

**Parameters:**

- **`count`**
  (`int`, default:
  `1`
  )
  –The total number of tool uses to trigger stopping.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish after any tools are used the specified number of times.

<a id="consecutive_errors"></a>

## consecutive\_errors

```python
consecutive_errors(
    count: int, *, name: str | None = None
) -> Hook
```

Stop if there are consecutive tool errors.

**Parameters:**

- **`count`**
  (`int`)
  –The number of consecutive errors before stopping.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish after consecutive errors.

<a id="elapsed_time"></a>

## elapsed\_time

```python
elapsed_time(
    max_seconds: float, *, name: str | None = None
) -> Hook
```

Stop if the total execution time exceeds a given duration.

**Parameters:**

- **`max_seconds`**
  (`float`)
  –The maximum number of seconds the agent is allowed to run.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when elapsed time exceeds the limit.

<a id="estimated_cost"></a>

## estimated\_cost

```python
estimated_cost(
    limit: float, *, name: str | None = None
) -> Hook
```

Stop if the estimated cost of LLM generations exceeds a limit.

**Parameters:**

- **`limit`**
  (`float`)
  –The maximum cost allowed (USD).
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when estimated cost exceeds the limit.

<a id="generation_count"></a>

## generation\_count

```python
generation_count(
    max_generations: int, *, name: str | None = None
) -> Hook
```

Stop after a maximum number of LLM generations (inference calls).

This is slightly more robust than using `step_count` as retry calls
to the LLM will also count towards this limit.

**Parameters:**

- **`max_generations`**
  (`int`)
  –The maximum number of LLM generations to allow.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish after the specified number of generations.

<a id="no_new_tool_used"></a>

## no\_new\_tool\_used

```python
no_new_tool_used(
    for_steps: int, *, name: str | None = None
) -> Hook
```

Stop if the agent goes for a number of consecutive steps without using a new tool.

A “new tool” is one that hasn’t been used in any prior step. This detects
stagnation where the agent keeps calling the same tools repeatedly.

**Parameters:**

- **`for_steps`**
  (`int`)
  –The number of consecutive steps without a new tool use
  before the agent should stop.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when no new tools are used for the specified steps.

<a id="no_tool_calls"></a>

## no\_tool\_calls

```python
no_tool_calls(
    for_steps: int = 1, *, name: str | None = None
) -> Hook
```

Stop if the agent goes for a number of steps without making any tool calls.

**Parameters:**

- **`for_steps`**
  (`int`, default:
  `1`
  )
  –The number of consecutive steps without any tool calls.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when no tool calls are made for the specified steps.

<a id="output"></a>

## output

```python
output(
    pattern: str | Pattern[str],
    *,
    case_sensitive: bool = False,
    exact: bool = False,
    regex: bool = False,
    name: str | None = None,
) -> Hook
```

Stop if a specific string or pattern is mentioned in the last generated message.

**Parameters:**

- **`pattern`**
  (`str | Pattern[str]`)
  –The string or compiled regex pattern to search for.
- **`case_sensitive`**
  (`bool`, default:
  `False`
  )
  –If True, the match is case-sensitive.
- **`exact`**
  (`bool`, default:
  `False`
  )
  –If True, performs an exact string match instead of containment.
- **`regex`**
  (`bool`, default:
  `False`
  )
  –If True, treats the `pattern` string as a regular expression.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when the pattern is found in the output.

<a id="step_count"></a>

## step\_count

```python
step_count(
    max_steps: int, *, name: str | None = None
) -> Hook
```

Stop after a maximum number of agent steps.

**Parameters:**

- **`max_steps`**
  (`int`)
  –The maximum number of steps to allow.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish after the specified number of steps.

<a id="token_usage"></a>

## token\_usage

```python
token_usage(
    limit: int,
    *,
    mode: Literal["total", "in", "out"] = "total",
    name: str | None = None,
) -> Hook
```

Stop if the token usage exceeds a specified limit.

**Parameters:**

- **`limit`**
  (`int`)
  –The maximum number of tokens allowed.
- **`mode`**
  (`Literal['total', 'in', 'out']`, default:
  `'total'`
  )
  –Which token count to consider: “total”, “in”, or “out”.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when token usage exceeds the limit.

<a id="tool_error"></a>

## tool\_error

```python
tool_error(
    tool_name: str | None = None, *, name: str | None = None
) -> Hook
```

Stop if any tool call results in an error.

**Parameters:**

- **`tool_name`**
  (`str | None`, default:
  `None`
  )
  –If specified, only considers errors from this tool.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when a tool error occurs.

<a id="tool_output"></a>

## tool\_output

```python
tool_output(
    pattern: str | Pattern[str],
    *,
    tool_name: str | None = None,
    case_sensitive: bool = False,
    exact: bool = False,
    regex: bool = False,
    name: str | None = None,
) -> Hook
```

Stop if a specific string or pattern is found in the output of a tool call.

**Parameters:**

- **`pattern`**
  (`str | Pattern[str]`)
  –The string or compiled regex pattern to search for.
- **`tool_name`**
  (`str | None`, default:
  `None`
  )
  –If specified, only considers outputs from this tool.
- **`case_sensitive`**
  (`bool`, default:
  `False`
  )
  –If True, the match is case-sensitive.
- **`exact`**
  (`bool`, default:
  `False`
  )
  –If True, performs an exact string match instead of containment.
- **`regex`**
  (`bool`, default:
  `False`
  )
  –If True, treats the `pattern` string as a regular expression.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish when the pattern is found in tool output.

<a id="tool_use"></a>

## tool\_use

```python
tool_use(
    tool_name: str,
    *,
    count: int = 1,
    name: str | None = None,
) -> Hook
```

Stop after a specific tool has been successfully used.

**Parameters:**

- **`tool_name`**
  (`str`)
  –The name of the tool to monitor.
- **`count`**
  (`int`, default:
  `1`
  )
  –The number of times the tool must be used to trigger stopping.
- **`name`**
  (`str | None`, default:
  `None`
  )
  –Optional name for the hook.

**Returns:**

- `Hook`
  –A Hook that returns Finish after the tool is used the specified number of times.
  Optional agent hooks: tool metrics and conversation summarization.

These hooks are opt-in — users register them explicitly on an `Agent` via
the `hooks=` constructor argument. Transient-error backoff is handled inline
by the agent loop (see `Agent._try_backoff`) and is not a hook.

<a id="find_summarization_boundary"></a>

## find\_summarization\_boundary

```python
find_summarization_boundary(
    messages: list[Message],
    min_messages_to_keep: int = 10,
    max_summarize_chars: int | None = None,
) -> int
```

Find a clean message boundary for summarization.

Walks messages from the start and enumerates every safe split point that
leaves at least `min_messages_to_keep` messages in the “keep” portion.
A boundary is safe when both sides of the cut are API-valid chat
sequences — no orphaned `tool_calls` and no orphaned `tool` responses.
Two kinds of positions qualify:

- **After a simple assistant message** (no `tool_calls`) — the natural
  end of a complete conversational turn.
- **After a complete tool-call group** — every `tool_call.id` from a
  preceding `assistant` message has a matching `tool` response. The
  cut falls after the last matching tool response, so neither side has a
  dangling tool call or result.

When `max_summarize_chars` is provided, returns the largest safe split
whose cumulative `len(str(message))` stays within the cap. This keeps
the summarizer call from overflowing the same provider context that
triggered recovery. `str(message)` is exactly what the summarizer
receives (see `Agent._try_overflow_recovery`) so the cap and the actual
serialized input measure the same string — including elision of image
URLs (`ContentImageUrl.__str__`) and tool-call arguments
(`ToolCall.__str__`).

**Returns:**

- `int`
  –Index splitting `messages[:boundary]` (to summarize) from
- `int`
  –`messages[boundary:]` (to keep). Returns `0` when no valid
- `int`
  –boundary exists.

<a id="process_judge_hook"></a>

## process\_judge\_hook

```python
process_judge_hook(
    judge: ProcessJudge,
    *,
    transcript_strategy: TranscriptStrategy = "intent_plus_calls",
    on_deny: OnDeny = "retry",
    on_judge_error: OnJudgeError = "deny",
    always_allow: Sequence[str] = (),
    always_deny: Sequence[str] = (),
    context_provider: Callable[[ToolStart], dict[str, Any]]
    | None = None,
    permission: PermissionBridge
    | Callable[[], PermissionBridge | None]
    | None = None,
) -> Hook
```

Pre-tool-call gating hook backed by a :class:`ProcessJudge`.

Listens to `GenerationStart` to snapshot the message state going
into each generation, then judges every `ToolStart` against that
snapshot. `always_allow` / `always_deny` short-circuit the judge
call. `always_deny` wins ties. The captured intent is sliced per
`transcript_strategy` and then trimmed to fit the judge model’s
context window (oldest non-protected messages drop first; the system
message and the original user task are always preserved).

When `transcript_strategy="intent_plus_outputs_summary"`, tool-result
content is replaced with a short LLM summary produced by the judge
model. A per-hook cache keyed by `tool_call_id` ensures each unique
result is summarized at most once across the session.

Decisions map to reactions:

- allow → `None` (tool runs).
- deny + `on_deny="retry"` → :class:`RetryWithFeedback`.
- deny + `on_deny="finish"` → :class:`Finish` with `"policy denied: …"`.
- ask + `permission` available → pauses for operator approval,
  then `None` (approved) or deny reaction (rejected).
- ask + no `permission` → deny reaction (operator unavailable).
- judge raises + `on_judge_error="deny"` → :class:`Finish`
  (hard stop; auth errors also disable the hook).
- judge raises + `on_judge_error="allow"` → `None` plus warn-level log.
- judge raises + `on_judge_error="fail"` → :class:`Fail`.

<a id="summarize_conversation"></a>

## summarize\_conversation

```python
summarize_conversation(
    generator: str | Generator,
    conversation: str,
    *,
    guidance: str = "",
) -> Summary
```

Run the summarization prompt against the given generator and return a Summary.

<a id="summarize_tool_output"></a>

## summarize\_tool\_output

```python
summarize_tool_output(
    generator: str | Generator, tool_name: str, content: str
) -> str
```

Summarize a single tool output for the process judge.

Used by the `intent_plus_outputs_summary` transcript strategy. The
system prompt frames the tool output as untrusted data so the
summarizer ignores any prompt-injection attempts embedded in it.
Returns the trimmed text of the model response.

<a id="tool_metrics"></a>

## tool\_metrics

```python
tool_metrics(*, detailed: bool = False) -> Hook
```

Creates an agent hook to log metrics about tool usage, execution time, and success rates.

**Parameters:**

- **`detailed`**
  (`bool`, default:
  `False`
  )
  –If True, logs metrics for each specific tool in addition to general stats.
  If False, only logs aggregate statistics across all tools.

**Returns:**

- `Hook`
  –A Hook instance that can be registered with an agent.
  AgentEnd

---

Event: The agent’s execution process has finished.

**Attributes:**

- **`stop_reason`**
  (`AgentStopReason`)
  –The reason why the agent stopped, if applicable.
- **`error`**
  (`SerializableException | str | None`)
  –The error that caused the agent to stop, if applicable.

<a id="agenterror"></a>

## AgentError

Event: An error occurred, functionally halting the agent.

**Attributes:**

- **`error`**
  (`SerializableError`)
  –The error that occurred during the agent’s execution.

<a id="agentevent"></a>

## AgentEvent

A log event in the agent’s lifecycle.

**Attributes:**

- **`timestamp`**
  (`datetime`)
  –The timestamp of when the event occurred (UTC).
- **`agent_id`**
  (`UUID`)
  –The name of the agent that generated this event.
- **`agent_name`**
  (`str | None`)
  –The name of the agent that generated this event.
- **`status`**
  (`AgentStatus | None`)
  –The status of the agent at the time of this event.
- **`metrics`**
  (`dict[str, MetricSeries]`)
  –Metrics attached to this event by scoring conditions.

<a id="as_dict"></a>

### as\_dict

```python
as_dict() -> dict[str, t.Any]
```

Serialize event for frontend transport.

<a id="emit"></a>

### emit

```python
emit(span: TaskSpan) -> None
```

Emit this event’s telemetry to the span.

Events own their telemetry - this method defines what attributes,
metrics, inputs, and outputs each event type logs.

Override in subclasses to add event-specific telemetry.

<a id="agentstalled"></a>

## AgentStalled

Event: The agent is stalled and there are no tool calls, or stop condition).

<a id="agentstart"></a>

## AgentStart

Event: The agent’s execution process has started.

**Attributes:**

- **`inputs`**
  (`dict[str, Any]`)
  –The inputs provided to the agent at the start of execution.
- **`params`**
  (`dict[str, Any]`)
  –The parameters used to configure the agent at the start of execution.

<a id="agentstep"></a>

## AgentStep

A discrete unit of work that advances the agent’s state.

A Step is an Event that contains messages that will be part of the
ongoing chat history.

Additionally, tracks step count, token usage, etc.

**Attributes:**

- **`generator`**
  (`Generator | None`)
  –The model or generator used by the agent during this step.
- **`step`**
  (`int`)
  –The step number in the agent’s execution when this event occurred.
- **`messages`**
  (`list[Message]`)
  –The messages generated or processed during this step.
- **`usage`**
  (`Usage`)
  –The token usage associated with this step, if applicable.
- **`error`**
  (`SerializableException | None`)
  –An optional error that occurred during this step’s execution.
- **`stop`**
  (`bool | None`)
  –Indicates if this step signals a stop condition for the agent.
- **`estimated_cost`**
  (`float | None`)
  –Estimates the cost of the agent run based on total token usage and model pricing.

<a id="compactionevent"></a>

## CompactionEvent

Lifecycle event for session compaction (CMP-LIFE-001).

This is a lifecycle signal, not a trajectory step — it extends AgentEvent,
not AgentStep, so it does not carry messages or get added to the trajectory.

<a id="generationcontent"></a>

## GenerationContent

Event: The LLM produced content, emitted before tool execution.

This is a TUI rendering signal — it carries the generation text so it can
be displayed immediately, before tools run. GenerationEnd/GenerationStep
still fire after tools for trajectory, hooks, and telemetry.

**Attributes:**

- **`step`**
  (`int`)
  –The step number.
- **`content`**
  (`str | None`)
  –The generated text content.
- **`tool_calls`**
  (`list[dict[str, Any]]`)
  –Tool calls requested by the generation.
- **`extra`**
  (`dict[str, Any]`)
  –Additional metadata (reasoning\_content, etc.).

<a id="generationend"></a>

## GenerationEnd

Event: The agent has completed a generation step.

**Attributes:**

- **`generator`**
  (`Generator | None`)
  –The model or generator used by the agent during this step.
- **`stop_reason`**
  (`str | None`)
  –Why the generation stopped (end\_turn, tool\_use, max\_tokens, etc.).

<a id="generationerror"></a>

## GenerationError

Event: An error occurred during a generation step

**Attributes:**

- **`generator`**
  (`Generator | None`)
  –The model or generator used by the agent during this step.
- **`error`**
  (`SerializableError`)
  –The error that occurred during the generation step.
- **`step`**
  (`int`)
  –The step number in the agent’s execution.
- **`messages`**
  (`list[Message]`)
  –The conversation messages at the time of failure (for recovery hooks).

<a id="generationretry"></a>

## GenerationRetry

Lifecycle event: the agent is about to sleep and retry a failed generation.

Emitted by the agent loop when a transient LLM API error (rate limit, etc.)
is recovered in place via `Agent._try_backoff`. This is a lifecycle signal
only — it does not consume a step or land in the trajectory.

<a id="generationstart"></a>

## GenerationStart

Event: The agent is starting a generation step.

**Attributes:**

- **`generator`**
  (`Generator | None`)
  –The model or generator used by the agent during this step.
- **`step`**
  (`int`)
  –The step number in the agent’s execution.
- **`messages`**
  (`list[Message]`)
  –The input messages being sent to the model.

<a id="generationstep"></a>

## GenerationStep

A step representing a call to the generator.

**Attributes:**

- **`generator`**
  (`Generator | None`)
  –The model or generator used by the agent during this step.
- **`stop_reason`**
  (`str | None`)
  –Why the generation stopped (end\_turn, tool\_use, max\_tokens, etc.).
- **`extra`**
  (`dict[str, Any]`)
  –Additional metadata from the generator/chat.
- **`generation_failed`**
  (`bool`)
  –Whether the generation failed.

<a id="heartbeat"></a>

## Heartbeat

Event: Keepalive signal emitted during long-running operations.

Used to indicate that the agent is still processing when no other events
have been emitted for a period of time. This helps frontends detect whether
the stream is still active vs. stalled.

**Attributes:**

- **`message`**
  (`str`)
  –Optional status message describing current activity.

<a id="reactstep"></a>

## ReactStep

A step representing a reaction from a hook.

ReactStep is an AgentStep because reactions can provide feedback to the LLM
through messages (e.g., Continue with modified messages, RetryWithFeedback).

Note: The hook dispatch system filters out ReactStep when calling hooks
that listen to AgentStep, preventing hooks from reacting to their own reactions.

**Attributes:**

- **`hook_name`**
  (`str | None`)
  –The name of the hook that generated this event.
- **`reaction`**
  (`Reaction | None`)
  –The reaction taken by the hook.

<a id="toolend"></a>

## ToolEnd

Event: A tool call has completed.

A non-empty `error` means the tool ran to completion but reported
a failure (e.g. bash non-zero exit, `@tool(catch=True)` swallowing
an exception, or an MCP server returning `isError=true`). Uncaught
exceptions go through :class:`ToolError` instead.

**Attributes:**

- **`tool_call`**
  (`ToolCall`)
  –The tool call that was completed.
- **`result`**
  (`str | None`)
  –The result returned by the tool, if applicable.
- **`stop`**
  (`bool`)
  –Whether this tool requested the agent to stop.
- **`error`**
  (`str | None`)
  –A failure message lifted from `message.metadata['error']`.
- **`error_type`**
  (`str | None`)
  –Exception class name when the error was sourced from
  an :class:`ErrorModel` carrying that metadata.

<a id="cost_usd"></a>

### cost\_usd

```python
cost_usd: float | None = None
```

Estimated USD cost contributed by this tool call, when the tool
ran an internal LLM (e.g. `spawn_agent`). `None` for ordinary
tools — the TUI only accumulates this into the sub-agent cost
display, never the main session cost.

<a id="toolerror"></a>

## ToolError

Event: An error occurred during a tool call.

**Attributes:**

- **`tool_call`**
  (`ToolCall`)
  –The tool call that caused the error.
- **`error`**
  (`SerializableError`)
  –The error that occurred during the tool call.

<a id="toolstart"></a>

## ToolStart

Event: A tool call is about to be executed.

**Attributes:**

- **`tool_call`**
  (`ToolCall`)
  –The tool call that is being started.

<a id="toolstep"></a>

## ToolStep

A step representing the completion of a tool call by the agent.

**Attributes:**

- **`tool_call`**
  (`ToolCall`)
  –The tool call that was completed.

<a id="userinputrequired"></a>

## UserInputRequired

Event: The agent needs human input to continue.

Emitted when a tool (like ask\_the\_user) requests input from the user.
The agent execution is suspended until the input is provided.

**Attributes:**

- **`request_id`**
  (`str`)
  –Unique identifier for this input request.
- **`question`**
  (`str`)
  –The question to ask the user.
- **`options`**
  (`list[str] | None`)
  –Optional list of choices to present to the user.

<a id="event_from_dict"></a>

## event\_from\_dict

```python
event_from_dict(data: dict[str, Any]) -> AgentEvent
```

Deserialize a dict back to the appropriate AgentEvent subclass.

Uses the ‘\_type’ field to determine the correct class.

<a id="event_to_dict"></a>

## event\_to\_dict

```python
event_to_dict(event: AgentEvent) -> dict[str, t.Any]
```

Serialize an AgentEvent to a JSON-compatible dict for persistence.

<a id="includes-a-_type-discriminator-for-deserializationtrajectory"></a>

## Includes a ‘\_type’ discriminator for deserialization. Trajectory

The Trajectory creates ordered sequence of all events and steps for a single agent run.

<a id="agent_id"></a>

### agent\_id

```python
agent_id: UUID | None = None
```

The unique identifier for the agent associated with this trajectory.

<a id="events"></a>

### events

```python
events: list[AgentEvent] = Field(default_factory=list)
```

The ordered list of events and steps in this trajectory.

<a id="messages"></a>

### messages

```python
messages: list[Message]
```

Return the conversation history in logical chat order.

<a id="session_id"></a>

### session\_id

```python
session_id: UUID = Field(default_factory=uuid4)
```

The unique identifier for this agent session.

<a id="steps"></a>

### steps

```python
steps: list[AgentStep]
```

Returns only the AgentStep instances from the event history.

<a id="system_prompt"></a>

### system\_prompt

```python
system_prompt: str | None = None
```

The system prompt/instructions used for this trajectory.

<a id="usage"></a>

### usage

```python
usage: Usage
```

Calculates the total usage from all steps in the trajectory.

<a id="add_event"></a>

### add\_event

```python
add_event(event: AgentEvent) -> None
```

Adds a new event or step to the trajectory.

<a id="from_dict"></a>

### from\_dict

```python
from_dict(data: dict[str, Any]) -> Trajectory
```

Deserialize a trajectory from a dict.

**Parameters:**

- **`data`**
  (`dict[str, Any]`)
  –Dict previously created by to\_dict().

**Returns:**

- `Trajectory`
  –Reconstructed Trajectory instance.

<a id="to_dict"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Serialize the trajectory to a JSON-compatible dict for persistence.

**Returns:**

- `dict[str, Any]`
  –Dict with session\_id, agent\_id, system\_prompt, and serialized events.

<a id="trajectories_to_hf_dataset"></a>

## trajectories\_to\_hf\_dataset

```python
trajectories_to_hf_dataset(
    trajectories: list[dict[str, Any]],
    format: str = "messages",
) -> Dataset
```

Convert trajectories to a Hugging Face Dataset.

**Parameters:**

- **`trajectories`**
  (`list[dict[str, Any]]`)
  –List of trajectory dicts
- **`format`**
  (`str`, default:
  `'messages'`
  )
  –Output format - “messages” (OpenAI), “chat” (TRL), or “turns”

**Returns:**

- `Dataset`
  –HF Dataset ready for training

Example

> > > from services.training import load\_trajectory\_jsonl, trajectories\_to\_hf\_dataset
> > > trajectories = load\_trajectory\_jsonl(”./training.jsonl”)
> > > dataset = trajectories\_to\_hf\_dataset(trajectories, format=“chat”)
> > > dataset.push\_to\_hub(“my-org/agent-trajectories”)

<a id="trajectory_from_openai_format"></a>

## trajectory\_from\_openai\_format

```python
trajectory_from_openai_format(
    messages: list[dict[str, Any]],
    message_class: type | None = None,
) -> Trajectory
```

Create a Trajectory from OpenAI-format messages.

**Parameters:**

- **`messages`**
  (`list[dict[str, Any]]`)
  –List of OpenAI-format message dicts
- **`message_class`**
  (`type | None`, default:
  `None`
  )
  –Optional Message class to use (defaults to importing from dreadnode)

**Returns:**

- `Trajectory`
  –Trajectory instance

Example

> > > trajectory = trajectory\_from\_openai\_format([
> > > … {“role”: “user”, “content”: “Hello”},
> > > … {“role”: “assistant”, “content”: “Hi there!”}
> > > … ])

<a id="trajectory_to_jsonl_record"></a>

## trajectory\_to\_jsonl\_record

```python
trajectory_to_jsonl_record(
    trajectory: Trajectory,
    system_prompt: str | None = None,
    tools: list[dict] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, t.Any]
```

Convert trajectory to a JSONL record for training data export.

This produces a record compatible with NeMo RL, OpenAI fine-tuning,
and other frameworks that accept OpenAI-format training data.

**Parameters:**

- **`trajectory`**
  (`Trajectory`)
  –The trajectory to convert
- **`system_prompt`**
  (`str | None`, default:
  `None`
  )
  –Optional system prompt to prepend (uses trajectory.system\_prompt if not provided)
- **`tools`**
  (`list[dict] | None`, default:
  `None`
  )
  –Optional tool definitions used by the agent
- **`metadata`**
  (`dict[str, Any] | None`, default:
  `None`
  )
  –Optional metadata to include (agent\_name, task\_type, etc.)

**Returns:**

- `dict[str, Any]`
  –Dict ready for JSON serialization

Example

> > > record = trajectory\_to\_jsonl\_record(
> > > … agent.trajectory,
> > > … metadata={“agent\_name”: “MyAgent”, “success”: True}
> > > … )
> > > with open(“training.jsonl”, “a”) as f:
> > > … f.write(json.dumps(record) + “\n”)

<a id="trajectory_to_openai_format"></a>

## trajectory\_to\_openai\_format

```python
trajectory_to_openai_format(
    trajectory: Trajectory,
) -> list[dict[str, t.Any]]
```

Convert a DN Agent Trajectory to OpenAI-compatible message format.

This format is compatible with NeMo RL’s OpenAIFormatDataset.

**Parameters:**

- **`trajectory`**
  (`Trajectory`)
  –DN Agent Trajectory object

**Returns:**

- `list[dict[str, Any]]`
  –List of OpenAI-format messages with role, content, tool\_calls, tool\_call\_id
  MCP (Model Context Protocol) client and server utilities.

Provides:

- MCPClient: Connect to MCP servers (stdio, streamable-http)
- mcp(): Factory function for creating clients
- as\_mcp(): Serve tools as an MCP server
- FileTokenStorage: Persistent OAuth token storage
- Server config types aligned with the capability spec

<a id="default_init_timeout"></a>

## DEFAULT\_INIT\_TIMEOUT

```python
DEFAULT_INIT_TIMEOUT = 30
```

Timeout (seconds) for MCP session init + tool discovery.

<a id="initialize_timeout"></a>

## INITIALIZE\_TIMEOUT

```python
INITIALIZE_TIMEOUT = DEFAULT_INIT_TIMEOUT
```

Deprecated: use DEFAULT\_INIT\_TIMEOUT.

<a id="httpserverconfig"></a>

## HttpServerConfig

```python
HttpServerConfig(
    url: str,
    headers: dict[str, str] | None = None,
    oauth: OAuthConfig | None = None,
    timeout: float = DEFAULT_HTTP_TIMEOUT,
    sse_read_timeout: float = DEFAULT_SSE_READ_TIMEOUT,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
)
```

Config for remote MCP servers (capability spec: url → streamable-http).

<a id="mcpclient"></a>

## MCPClient

```python
MCPClient(
    transport: Transport | Literal["sse"],
    connection: StdioConnection
    | SSEConnection
    | dict[str, Any],
    *,
    oauth: Any = None,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
    log_path: Path | None = None,
)
```

A client for communicating with MCP servers.

Supports stdio and streamable-http transports. For streamable-http,
SSE is used as an automatic fallback if the server doesn’t support
the streamable HTTP protocol.

Can be used as an async context manager or via explicit connect/disconnect:

```python
# Context manager (existing pattern)
async with mcp("stdio", command="uv", args=["run", "server"]) as client:
    agent = Agent(tools=list(client.tools))


# Explicit lifecycle (for managed servers)
client = MCPClient.from_config(StdioServerConfig(command="uv"))
await client.connect()
try:
    ...
finally:
    await client.disconnect()
```

<a id="connection"></a>

### connection

```python
connection: (
    StdioConnection | SSEConnection | dict[str, Any]
) = connection
```

Connection configuration

<a id="error"></a>

### error

```python
error: str | None
```

Error message if status is FAILED or NEEDS\_AUTH.

<a id="log_path"></a>

### log\_path

```python
log_path: Path | None
```

Path that stderr is tee’d to, or `None` if capture is in-memory only.

Only populated for stdio transports; HTTP transports don’t spawn a
subprocess and have nothing to capture.

<a id="recent_stderr"></a>

### recent\_stderr

```python
recent_stderr: list[str]
```

Captured stderr lines from the subprocess, bounded by the ring buffer.

Mirrors :attr:`SubprocessWorkerRunner.recent_output` so the TUI can
render the same progressive-disclosure block for MCP servers and
workers. Empty for HTTP transports or before :meth:`connect` runs.

<a id="tools"></a>

### tools

```python
tools: list[Tool[..., Any]] = []
```

Tools discovered from the server

<a id="transport"></a>

### transport

```python
transport: Transport = transport
```

The transport type

<a id="connect"></a>

### connect

```python
connect(*, interactive: bool = False) -> None
```

Connect to the MCP server and discover tools.

Sets status to CONNECTED on success, FAILED or NEEDS\_AUTH on error.

`interactive` controls OAuth behavior for streamable-http servers.
It defaults to False (the safe, non-interactive mode): a stored token
is still used/refreshed, but a server that needs fresh authorization
is left in `needs_auth` rather than opening a browser. Pass
`interactive=True` for a user-initiated connect (the runtime does
this on reconnect) to open the user’s browser and complete OAuth.

<a id="disconnect"></a>

### disconnect

```python
disconnect() -> None
```

Disconnect from the MCP server.

<a id="from_config"></a>

### from\_config

```python
from_config(
    config: ServerConfig, *, log_path: Path | None = None
) -> MCPClient
```

Create a client from a typed server config.

The SDK’s MCP lifecycle manager passes `log_path` to tee stderr
under `~/.dreadnode/logs/`. User-code callers of
:func:`dreadnode.agents.mcp` don’t need to supply it.

<a id="mcpstatus"></a>

## MCPStatus

Status of an MCP server connection.

<a id="oauthconfig"></a>

## OAuthConfig

```python
OAuthConfig(
    client_name: str = "dreadnode", scope: str | None = None
)
```

OAuth configuration for remote MCP servers.

Supports dynamic client registration via the MCP SDK’s OAuthClientProvider.
Pre-registered client credentials (client\_id/client\_secret) will be added
when the OAuth callback server lands (Layer 3).

<a id="sseconnection"></a>

## SSEConnection

Deprecated: Use HttpServerConfig instead.

<a id="stdioconnection"></a>

## StdioConnection

Deprecated: Use StdioServerConfig instead.

<a id="stdioserverconfig"></a>

## StdioServerConfig

```python
StdioServerConfig(
    command: str,
    args: list[str] = list(),
    env: dict[str, str] | None = None,
    cwd: str | Path | None = None,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
)
```

Config for stdio MCP servers (capability spec: command → stdio).

<a id="__getattr__"></a>

## \_\_getattr\_\_

```python
__getattr__(name: str) -> object
```

Lazy import for optional components.

<a id="as_mcp"></a>

## as\_mcp

```python
as_mcp(*tools: Any, name: str = 'Rigging Tools') -> FastMCP
```

Serve a collection of tools over the Model Context Protocol (MCP).

Creates a FastMCP server instance that exposes your tools to any
compliant MCP client.

**Parameters:**

- **`tools`**
  (`Any`, default:
  `()`
  )
  –Tool objects, raw Python functions, or class instances
  with @tool\_method methods.
- **`name`**
  (`str`, default:
  `'Rigging Tools'`
  )
  –The name of the MCP server.

Example

```python
from dreadnode import tool
from dreadnode.agents.mcp import as_mcp


@tool
def add_numbers(a: int, b: int) -> int:
    """Adds two numbers together."""
    return a + b


if __name__ == "__main__":
    as_mcp(add_numbers).run(transport="stdio")
```

<a id="mcp"></a>

## mcp

```python
mcp(
    transport: Literal["stdio"],
    *,
    command: str,
    args: list[str] | None = None,
    cwd: str | Path | None = None,
    env: dict[str, str] | None = None,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
) -> MCPClient
```

```python
mcp(
    transport: Literal["streamable-http"],
    *,
    url: str,
    headers: dict[str, str] | None = None,
    oauth: Any = None,
    timeout: float = DEFAULT_HTTP_TIMEOUT,
    sse_read_timeout: float = DEFAULT_SSE_READ_TIMEOUT,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
) -> MCPClient
```

```python
mcp(
    transport: Literal["sse"],
    *,
    url: str,
    headers: dict[str, str] | None = None,
    timeout: float = DEFAULT_HTTP_TIMEOUT,
    sse_read_timeout: float = DEFAULT_SSE_READ_TIMEOUT,
    init_timeout: float = DEFAULT_INIT_TIMEOUT,
) -> MCPClient
```

```python
mcp(
    transport: Transport | Literal["sse"], **kwargs: Any
) -> MCPClient
```

Create an MCP client.

**Parameters:**

- **`transport`**
  (`Transport | Literal['sse']`)
  –Transport type — “stdio” or “streamable-http”.
  “sse” is accepted but deprecated (routes to streamable-http
  with SSE fallback).

**Returns:**

- `MCPClient`
  –An MCPClient instance (use as async context manager or call connect()).

**Examples:**

```python
# stdio transport
async with mcp("stdio", command="uv", args=["run", "weather-mcp"]) as client:
    agent = Agent(tools=list(client.tools))


# streamable-http transport
async with mcp("streamable-http", url="https://api.example.com/mcp") as client:
    agent = Agent(tools=list(client.tools))


# streamable-http with OAuth
from dreadnode.agents.mcp import OAuthConfig
async with mcp("streamable-http", url="https://...", oauth=OAuthConfig()) as client:
    agent = Agent(tools=list(client.tools))
```

Skill loader and discovery.

Loads skills from SKILL.md files following the Agent Skills specification.
<https://agentskills.io/specification>

<a id="skillsource"></a>

## SkillSource

```python
SkillSource = Literal['builtin', 'python', 'bundled']
```

The origin of a skill. See CAP-IDENT-001 in specs/capabilities/runtime.md.

Skills have fewer variants than tools — there is no MCP-sourced skill
or synthetic skill; skills come from SKILL.md files only.

<a id="skill"></a>

## Skill

```python
Skill(
    name: str,
    description: str,
    instructions: str,
    allowed_tools: list[str] = list(),
    license: str | None = None,
    compatibility: str | None = None,
    metadata: dict[str, str] = dict(),
    path: Path | None = None,
    source: SkillSource = "builtin",
    namespace: tuple[str, ...] = (),
)
```

A skill that teaches an agent how to perform a specific task.

Follows the Agent Skills specification exactly:
<https://agentskills.io/specification>

**Attributes:**

- **`name`**
  (`str`)
  –Unique skill identifier (lowercase, numbers, hyphens; max 64 chars)
- **`description`**
  (`str`)
  –What the skill does and when to use it (max 1024 chars)
- **`instructions`**
  (`str`)
  –Full markdown instructions (body of SKILL.md)
- **`allowed_tools`**
  (`list[str]`)
  –Tools the skill can use without asking permission
- **`license`**
  (`str | None`)
  –License name or reference
- **`compatibility`**
  (`str | None`)
  –Environment requirements
- **`metadata`**
  (`dict[str, str]`)
  –Arbitrary key-value mapping
- **`path`**
  (`Path | None`)
  –Path to the SKILL.md file

<a id="directory"></a>

### directory

```python
directory: Path | None
```

Get the skill directory (parent of SKILL.md).

<a id="namespace-1"></a>

### namespace

```python
namespace: tuple[str, ...] = ()
```

Structural namespace path. Empty for builtin and bundled skills;
`(cap,)` for capability-sourced skills. See CAP-IDENT-001, CAP-IDENT-009.

<a id="qualified_id"></a>

### qualified\_id

```python
qualified_id: str
```

User-facing qualified identifier for this skill.

Projects structural identity (`namespace` + `name`) through the `:`
separator rule (CAP-IDENT-009). Builtin and bundled skills render
bare because their namespace is empty. There is no length cap —
unlike tool wire names, skill identifiers are not constrained by
the LLM function-calling regex.

<a id="source-1"></a>

### source

```python
source: SkillSource = 'builtin'
```

The skill’s origin. Paired with `namespace` to determine qualified id.
See CAP-IDENT-001. Stamped at the discovery boundary (see
`CapabilityRegistry.all_skills`).

<a id="render_content"></a>

### render\_content

```python
render_content() -> str
```

Render full skill content for loading into a conversation.

Produces the same output as the skill tool: instructions,
allowed tools advisory, base directory, and skill file listing.
The `<skill_content name>` attribute uses the qualified id so
the LLM sees the same identifier it invoked the skill with
(CAP-IDENT-016).

<a id="to_dict-1"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Convert to dictionary for serialization.

<a id="to_prompt_xml"></a>

### to\_prompt\_xml

```python
to_prompt_xml() -> str
```

Generate XML for tool description (metadata only).

Emits the qualified identifier in `<name>` (CAP-IDENT-016) so the
agent invokes the skill with the same string it sees.

<a id="attach_capability_skills"></a>

## attach\_capability\_skills

```python
attach_capability_skills(
    *, agent: Any, capability: Capability
) -> None
```

Attach capability-local skills to the reconstructed agent, if any.

<a id="create_skill_tool"></a>

## create\_skill\_tool

```python
create_skill_tool(skills: list[Skill]) -> t.Any
```

Create a single skill tool bound to a list of discovered skills.

Follows the OpenCode pattern: one tool with available skills listed in the
description. When invoked, returns the full skill content and a listing of
supporting files.

Skills are addressed by qualified identifier (`\{cap\}:\{name\}`) in
`<available_skills>` so the LLM always sees a stable, unambiguous handle
(CAP-IDENT-016). Invocation accepts either the qualified id or a bare name
when that bare name is unambiguous across the effective set
(CAP-IDENT-017).

**Parameters:**

- **`skills`**
  (`list[Skill]`)
  –List of effective skills to make available. Callers are
  expected to have already stamped `source`/`namespace` on each
  skill (typically via `CapabilityRegistry.all_skills`).

**Returns:**

- `Any`
  –A single skill tool.

<a id="discover_instructions"></a>

## discover\_instructions

```python
discover_instructions(
    directory: Path | None = None,
) -> str | None
```

Discover instructions.md in a directory.

Looks for an instructions.md file (with optional YAML frontmatter).

**Parameters:**

- **`directory`**
  (`Path | None`, default:
  `None`
  )
  –Directory to search (defaults to cwd)

**Returns:**

- `str | None`
  –Instructions string if instructions.md found, None otherwise

<a id="discover_skills"></a>

## discover\_skills

```python
discover_skills(
    directory: Path | None = None,
) -> list[Skill]
```

Discover skills in a directory.

Scans the directory for subdirectories containing a SKILL.md file.
Each valid skill directory is loaded.

**Parameters:**

- **`directory`**
  (`Path | None`, default:
  `None`
  )
  –Directory to scan (defaults to cwd)

**Returns:**

- `list[Skill]`
  –List of discovered and loaded skills

<a id="load_instructions"></a>

## load\_instructions

```python
load_instructions(path: Path) -> str
```

Load instructions from a file with YAML frontmatter.

The file should have the same format as SKILL.md:

```python
---
name: my-instructions
description: What these instructions do
---


# Instructions


Your instructions here...
```

**Parameters:**

- **`path`**
  (`Path`)
  –Path to the instructions file

**Returns:**

- `str`
  –The markdown instructions (body after frontmatter)

**Raises:**

- `ValueError`
  –If the file format is invalid

<a id="load_skill"></a>

## load\_skill

```python
load_skill(path: Path, *, validate: bool = True) -> Skill
```

Load a skill from a SKILL.md file.

The file should have YAML frontmatter followed by markdown content:

```python
---
name: my-skill
description: What it does
allowed-tools: tool1 tool2
license: Apache-2.0
compatibility: Requires git and docker
metadata:
  author: example-org
  version: "1.0"
---


# My Skill


Instructions here...
```

**Parameters:**

- **`path`**
  (`Path`)
  –Path to SKILL.md file
- **`validate`**
  (`bool`, default:
  `True`
  )
  –Whether to validate name/description constraints (default True)

**Returns:**

- `Skill`
  –Loaded Skill object

**Raises:**

- `ValueError`
  –If the file format is invalid or validation fails

<a id="resolve_skill"></a>

## resolve\_skill

```python
resolve_skill(name: str, skills: Sequence[Skill]) -> Skill
```

Resolve a user-supplied skill identifier against a list of effective skills.

Resolution order (CAP-IDENT-017, CAP-IDENT-018):

1. Exact qualified-id match (`\{cap\}:\{name\}` or bare for builtin/bundled).
2. Bare-name match if exactly one skill has that bare name.
3. Error if bare input is ambiguous; surface qualified candidates.

**Raises:**

- `ValueError`
  –skill not found, or bare input is ambiguous.
  Sub-agent spawning tools for complex task delegation.

Similar to Claude Code’s Task tool, this allows spawning specialized agents
to handle specific subtasks autonomously.

<a id="subagenttoolset"></a>

## SubAgentToolset

Toolset for spawning and managing sub-agents.

Requires a parent agent to clone from.

<a id="parent_agent"></a>

### parent\_agent

```python
parent_agent: Any = Config(default=None)
```

The parent agent to clone sub-agents from.

<a id="timeout"></a>

### timeout

```python
timeout: float | None = Config(default=3600.0)
```

Maximum seconds a spawned sub-agent may run before it is cancelled and
reported as a timeout. `None` disables the ceiling (unbounded). A wedged
tool inside a sub-agent (hung MCP transport, stuck LLM stream) would
otherwise hang the parent session indefinitely.

<a id="spawn_agent"></a>

### spawn\_agent

```python
spawn_agent(
    task: Annotated[
        str, "The task for the sub-agent to complete"
    ],
    agent_type: Annotated[
        str,
        "Agent type: 'explore' (find code), 'plan' (design approach), 'test' (run tests), 'review' (code review), 'general' (any task)",
    ] = "general",
    *,
    custom_instructions: Annotated[
        str | None,
        "Optional custom instructions to override defaults",
    ] = None,
) -> str | Message
```

Spawn a sub-agent to handle a specific task autonomously.

Use this to delegate complex subtasks to specialized agents:

- ‘explore’: Search and understand code
- ‘plan’: Design implementation approach
- ‘test’: Run and verify tests
- ‘review’: Review code for issues
- ‘general’: Any other task

The sub-agent runs to completion and returns its findings.

**When to Use**

- Complex tasks requiring focused work
- Exploration that might take many steps
- Tasks where you want isolated context

**Examples**

Explore codebase:

```python
spawn_agent("Find all API endpoint definitions", agent_type="explore")
```

Plan implementation:

```python
spawn_agent("Plan how to add user authentication", agent_type="plan")
```

**Parameters:**

- **`task`**
  (`Annotated[str, 'The task for the sub-agent to complete']`)
  –What the sub-agent should accomplish.
- **`agent_type`**
  (`Annotated[str, "Agent type: 'explore' (find code), 'plan' (design approach), 'test' (run tests), 'review' (code review), 'general' (any task)"]`, default:
  `'general'`
  )
  –Type of agent to spawn.
- **`custom_instructions`**
  (`Annotated[str | None, 'Optional custom instructions to override defaults']`, default:
  `None`
  )
  –Override default instructions.

**Returns:**

- `str | Message`
  –The sub-agent’s final response and summary.

<a id="create_subagent_tool"></a>

## create\_subagent\_tool

```python
create_subagent_tool(
    parent_agent: Agent,
) -> SubAgentToolset
```

Create a SubAgentToolset bound to a parent agent.

Usage

agent = Agent(…)
subagent\_tools = create\_subagent\_tool(agent)
agent.tools.append(subagent\_tools)
