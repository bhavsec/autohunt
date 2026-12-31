# dreadnode.tracing

Source: [https://docs.dreadnode.io/sdk/tracing/](https://docs.dreadnode.io/sdk/tracing/)

<a id="_top"></a>

> API reference for the dreadnode.tracing module.

<a id="span"></a>

## Span

```python
Span(
    name: str,
    tracer: Tracer,
    *,
    attributes: AnyDict | None = None,
    label: str | None = None,
    type: SpanType = "span",
    tags: Sequence[str] | None = None,
)
```

<a id="active"></a>

### active

```python
active: bool
```

Check if the span is currently active (recording).

<a id="duration"></a>

### duration

```python
duration: float
```

Get the duration of the span in seconds.

<a id="exception"></a>

### exception

```python
exception: BaseException | None
```

Get the exception recorded in the span, if any.

<a id="failed"></a>

### failed

```python
failed: bool
```

Check if the span has failed.

<a id="is_recording"></a>

### is\_recording

```python
is_recording: bool
```

Check if the span is currently recording.

<a id="label"></a>

### label

```python
label: str
```

Get the label of the span.

<a id="taskcontext"></a>

## TaskContext

Context for transferring and continuing tasks across processes.

<a id="taskspan"></a>

## TaskSpan

```python
TaskSpan(
    name: str,
    tracer: Tracer,
    *,
    storage: Storage | None = None,
    project: str = "default",
    task_id: str | UUID | None = None,
    type: SpanType = "task",
    attributes: AnyDict | None = None,
    label: str | None = None,
    params: AnyDict | None = None,
    metrics: MetricsDict | None = None,
    tags: Sequence[str] | None = None,
    arguments: Arguments | None = None,
)
```

Self-sufficient task span with object storage, metrics, params, and artifacts.

TaskSpan is the primary span type for all operations. It manages its own:

- Object storage (inputs, outputs, arbitrary objects)
- Metrics tracking
- Parameters
- Artifacts
- Child tasks

TaskSpans can be nested - a TaskSpan can contain child TaskSpans.

<a id="agent_id"></a>

### agent\_id

```python
agent_id: str | None
```

Get the ID of the nearest agent span in the parent chain.

<a id="all_tasks"></a>

### all\_tasks

```python
all_tasks: list[TaskSpan[Any]]
```

Get all tasks, including nested subtasks.

<a id="arguments"></a>

### arguments

```python
arguments: Arguments | None
```

Get the arguments used for this task if created from a function.

<a id="eval_id"></a>

### eval\_id

```python
eval_id: str | None
```

Get the ID of the nearest evaluation span in the parent chain.

<a id="inputs"></a>

### inputs

```python
inputs: AnyDict
```

Get all logged inputs.

<a id="metrics"></a>

### metrics

```python
metrics: MetricsDict
```

Get all metrics.

<a id="output"></a>

### output

```python
output: R
```

Get the output of this task if created from a function.

<a id="outputs"></a>

### outputs

```python
outputs: AnyDict
```

Get all logged outputs.

<a id="params"></a>

### params

```python
params: AnyDict
```

Get all parameters.

<a id="parent_task"></a>

### parent\_task

```python
parent_task: TaskSpan[Any] | None
```

Get the parent task if it exists.

<a id="parent_task_id"></a>

### parent\_task\_id

```python
parent_task_id: str
```

Get the parent task ID if it exists.

<a id="root_id"></a>

### root\_id

```python
root_id: str
```

Get the root task’s ID (for span grouping/routing).

<a id="run_id"></a>

### run\_id

```python
run_id: str
```

Alias for root\_id (backwards compatibility).

<a id="study_id"></a>

### study\_id

```python
study_id: str | None
```

Get the ID of the nearest study span in the parent chain.

<a id="task_id"></a>

### task\_id

```python
task_id: str
```

Get this task’s unique ID.

<a id="tasks"></a>

### tasks

```python
tasks: list[TaskSpan[Any]]
```

Get the list of child tasks.

<a id="from_context"></a>

### from\_context

```python
from_context(
    context: TaskContext,
    tracer: Tracer,
    storage: Storage | None = None,
) -> TaskSpan[t.Any]
```

Continue a task from captured context on a remote host.

<a id="get_average_metric_value"></a>

### get\_average\_metric\_value

```python
get_average_metric_value(key: str) -> float
```

Get the mean of a metric series.

<a id="get_object"></a>

### get\_object

```python
get_object(hash_: str) -> Object
```

Get an object by its hash.

<a id="link_objects"></a>

### link\_objects

```python
link_objects(
    object_hash: str,
    link_hash: str,
    attributes: AnyDict | None = None,
) -> None
```

Link two objects together.

<a id="log_artifact"></a>

### log\_artifact

```python
log_artifact(
    local_uri: str | Path, *, name: str | None = None
) -> dict[str, t.Any] | None
```

Log a file as an artifact.

<a id="log_input"></a>

### log\_input

```python
log_input(
    name: str,
    value: Any,
    *,
    label: str | None = None,
    attributes: AnyDict | None = None,
) -> str
```

Log an input value.

<a id="log_metric"></a>

### log\_metric

```python
log_metric(
    name: str,
    value: float | bool,
    *,
    step: int = 0,
    origin: Any | None = None,
    timestamp: datetime | None = None,
    aggregation: MetricAggMode | None = None,
    prefix: str | None = None,
    attributes: JsonDict | None = None,
) -> Metric
```

```python
log_metric(
    name: str,
    value: Metric,
    *,
    origin: Any | None = None,
    aggregation: MetricAggMode | None = None,
    prefix: str | None = None,
) -> Metric
```

```python
log_metric(
    name: str,
    value: float | bool | Metric,
    *,
    step: int = 0,
    origin: Any | None = None,
    timestamp: datetime | None = None,
    aggregation: MetricAggMode | None = None,
    prefix: str | None = None,
    attributes: JsonDict | None = None,
) -> Metric
```

Log a metric value.

<a id="log_object"></a>

### log\_object

```python
log_object(
    value: Any,
    *,
    label: str | None = None,
    event_name: str = EVENT_NAME_OBJECT,
    attributes: AnyDict | None = None,
) -> str
```

Store an object and return its hash. Objects are stored but not logged as span events.

<a id="log_output"></a>

### log\_output

```python
log_output(
    name: str,
    value: Any,
    *,
    label: str | None = None,
    attributes: AnyDict | None = None,
) -> str
```

Log an output value.

<a id="log_param"></a>

### log\_param

```python
log_param(key: str, value: Any) -> None
```

Log a single parameter.

<a id="log_params"></a>

### log\_params

```python
log_params(**params: Any) -> None
```

Log multiple parameters.

<a id="bind_capability"></a>

## bind\_capability

```python
bind_capability(
    capability: tuple[str, str] | None,
) -> t.Iterator[None]
```

Scope `current_capability` to a block, resetting it on exit.

Use the token pattern so capability attribution can’t leak from one agent
run into a later agent that shares the same async context (e.g. a later
capability-less agent inheriting a stale value).

<a id="bind_object_storage_timing"></a>

## bind\_object\_storage\_timing

```python
bind_object_storage_timing(
    callback: Callable[[str], None],
) -> t.Iterator[None]
```

Attribute background storage stages to the turn that queued the object.

<a id="bind_session_id"></a>

## bind\_session\_id

```python
bind_session_id(session_id: str) -> t.Iterator[None]
```

Bind a session ID to all spans created in the current context.

<a id="bind_workflow"></a>

## bind\_workflow

```python
bind_workflow(
    run_id: str | None, unit: str | None
) -> t.Iterator[None]
```

Bind workflow attribution to all spans created in the current context.

A no-op when either value is absent, which is the common case — most sessions
are not part of a workflow, and binding empty attributes onto every span in
the product would be noise.

<a id="find_span_by_type"></a>

## find\_span\_by\_type

```python
find_span_by_type(span_type: str) -> TaskSpan[t.Any] | None
```

Find the nearest ancestor span with the given type.

Walks up the parent chain from the current task span to find
a span matching the specified type (e.g., “agent”, “evaluation”, “study”).

**Parameters:**

- **`span_type`**
  (`str`)
  –The span type to search for (e.g., “agent”, “evaluation”, “study”).

**Returns:**

- `TaskSpan[Any] | None`
  –The matching TaskSpan or None if not found.

<a id="get_current_run_span"></a>

## get\_current\_run\_span

```python
get_current_run_span() -> TaskSpan[t.Any] | None
```

Get the current task span (backwards compatibility).

<a id="get_current_task_span"></a>

## get\_current\_task\_span

```python
get_current_task_span() -> TaskSpan[t.Any] | None
```

Get the current task span.

<a id="get_default_tracer"></a>

## get\_default\_tracer

```python
get_default_tracer() -> Tracer
```

Get the default tracer from the default Dreadnode instance.
Span factories for type-safe tracing.

Only study\_span and trial\_span are actively used by Study.
All other span creation should use dreadnode.task\_span() directly.

<a id="study_span"></a>

## study\_span

```python
study_span(
    name: str,
    *,
    label: str | None = None,
    tags: list[str] | None = None,
    airt_assessment_id: str | None = None,
    airt_attack_name: str | None = None,
    airt_goal: str | None = None,
    airt_goal_category: str | None = None,
    airt_category: str | None = None,
    airt_sub_category: str | None = None,
    airt_transforms: list[str] | None = None,
    airt_target_model: str | None = None,
    airt_attacker_model: str | None = None,
    airt_evaluator_model: str | None = None,
    airt_attack_domain: str | None = None,
    airt_distance_norm: str | None = None,
    airt_input_modality: str | None = None,
    airt_perturbation_budget: float | None = None,
    airt_original_class: str | None = None,
) -> TaskSpan[t.Any]
```

Create a bare span for optimization study execution.

Events populate all attributes via emit().

**Parameters:**

- **`name`**
  (`str`)
  –The study name.
- **`label`**
  (`str | None`, default:
  `None`
  )
  –Human-readable label.
- **`tags`**
  (`list[str] | None`, default:
  `None`
  )
  –Additional tags.
- **`airt_assessment_id`**
  (`str | None`, default:
  `None`
  )
  –AIRT assessment ID (for platform linking).
- **`airt_attack_name`**
  (`str | None`, default:
  `None`
  )
  –AIRT attack name.
- **`airt_goal`**
  (`str | None`, default:
  `None`
  )
  –AIRT attack goal.
- **`airt_goal_category`**
  (`str | None`, default:
  `None`
  )
  –AIRT goal category.
- **`airt_transforms`**
  (`list[str] | None`, default:
  `None`
  )
  –AIRT transforms applied.
- **`airt_target_model`**
  (`str | None`, default:
  `None`
  )
  –Target model identifier.
- **`airt_attacker_model`**
  (`str | None`, default:
  `None`
  )
  –Attacker model identifier.
- **`airt_evaluator_model`**
  (`str | None`, default:
  `None`
  )
  –Evaluator model identifier.

**Returns:**

- `TaskSpan[Any]`
  –A bare TaskSpan for study execution.

<a id="trial_span"></a>

## trial\_span

```python
trial_span(
    trial_id: str,
    *,
    step: int,
    task_name: str | None = None,
    label: str | None = None,
    tags: list[str] | None = None,
    airt_assessment_id: str | None = None,
    airt_trial_index: int | None = None,
    airt_attack_name: str | None = None,
    airt_goal: str | None = None,
    airt_goal_category: str | None = None,
    airt_category: str | None = None,
    airt_sub_category: str | None = None,
    airt_transforms: list[str] | None = None,
    airt_target_model: str | None = None,
    airt_attacker_model: str | None = None,
    airt_evaluator_model: str | None = None,
    airt_attack_domain: str | None = None,
    airt_distance_norm: str | None = None,
    airt_input_modality: str | None = None,
) -> TaskSpan[t.Any]
```

Create a bare span for optimization trial.

Events populate all attributes via emit().

**Parameters:**

- **`trial_id`**
  (`str`)
  –Unique trial identifier.
- **`step`**
  (`int`)
  –Trial number in the study.
- **`task_name`**
  (`str | None`, default:
  `None`
  )
  –Name of the task being evaluated (for label).
- **`label`**
  (`str | None`, default:
  `None`
  )
  –Human-readable label.
- **`tags`**
  (`list[str] | None`, default:
  `None`
  )
  –Additional tags.
- **`airt_assessment_id`**
  (`str | None`, default:
  `None`
  )
  –AIRT assessment ID (for linking trial to assessment).
- **`airt_trial_index`**
  (`int | None`, default:
  `None`
  )
  –AIRT trial index within the attack.
- **`airt_attack_name`**
  (`str | None`, default:
  `None`
  )
  –AIRT attack name.
- **`airt_goal`**
  (`str | None`, default:
  `None`
  )
  –AIRT attack goal.
- **`airt_goal_category`**
  (`str | None`, default:
  `None`
  )
  –AIRT goal category.
- **`airt_transforms`**
  (`list[str] | None`, default:
  `None`
  )
  –AIRT transforms applied.
- **`airt_target_model`**
  (`str | None`, default:
  `None`
  )
  –Target model identifier.
- **`airt_attacker_model`**
  (`str | None`, default:
  `None`
  )
  –Attacker model identifier.
- **`airt_evaluator_model`**
  (`str | None`, default:
  `None`
  )
  –Evaluator/judge model identifier.

**Returns:**

- `TaskSpan[Any]`
  –A bare TaskSpan for trial execution.
  TraceBackend

---

```python
TraceBackend = Literal['local', 'remote']
```

Controls remote OTLP streaming.

- `"local"` — local JSONL only. No OTLP streaming.
- `"remote"` — local JSONL and OTLP streaming.
- `None` (default) — Auto-detect: stream if credentials exist.

Local JSONL is **always** populated regardless of this setting.

<a id="jsonlspanexporter"></a>

## JsonlSpanExporter

```python
JsonlSpanExporter(storage: Storage)
```

SpanExporter that writes spans to session or run-scoped JSONL files.

<a id="localstoragespanexporter"></a>

## LocalStorageSpanExporter

```python
LocalStorageSpanExporter(storage: Storage)
```

SpanExporter that writes spans to local JSONL files.

<a id="traceexportconfig"></a>

## TraceExportConfig

```python
TraceExportConfig(
    storage: Storage,
    run_id: str,
    _artifacts_file: IO[str] | None = None,
    _lock: Lock = threading.Lock(),
)
```

Configuration for trace exports to Storage.

Used by log\_artifact() to write artifact metadata to JSONL.

<a id="get_path"></a>

### get\_path

```python
get_path(signal: str, ext: str = 'jsonl') -> Path
```

Get the file path for a specific signal type.

<a id="shutdown"></a>

### shutdown

```python
shutdown() -> None
```

Close any open file handles.

<a id="write_artifact"></a>

### write\_artifact

```python
write_artifact(artifact: dict[str, Any]) -> None
```

Write artifact metadata to artifacts.jsonl.

<a id="websocketspanexporter"></a>

## WebSocketSpanExporter

```python
WebSocketSpanExporter(
    run_id: str,
    host: str = "127.0.0.1",
    port: int = DEFAULT_MCP_PORT,
    *,
    auto_start: bool = True,
)
```

SpanExporter that sends spans to dreadnode serve via WebSocket.

Used by agents to stream spans in real-time to the serve endpoint
for immediate visibility in Armada.

Create a WebSocket span exporter.

**Parameters:**

- **`run_id`**
  (`str`)
  –The run identifier.
- **`host`**
  (`str`, default:
  `'127.0.0.1'`
  )
  –Server host address.
- **`port`**
  (`int`, default:
  `DEFAULT_MCP_PORT`
  )
  –Server port (default from MCP\_SERVER\_PORT env var or 8787).
- **`auto_start`**
  (`bool`, default:
  `True`
  )
  –Whether to auto-start the server if not running.

<a id="export"></a>

### export

```python
export(spans: Sequence[ReadableSpan]) -> SpanExportResult
```

Export spans to WebSocket server.

<a id="force_flush"></a>

### force\_flush

```python
force_flush(timeout_millis: int = 30000) -> bool
```

Force flush any pending spans.

<a id="shutdown-1"></a>

### shutdown

```python
shutdown() -> None
```

Close the WebSocket connection.

<a id="span_to_flat_dict"></a>

## span\_to\_flat\_dict

```python
span_to_flat_dict(span: ReadableSpan) -> dict
```

Convert an OTEL ReadableSpan to a flat dict for JSON serialization.

<a id="this-is-the-canonical-span-serialization-used-by-all-local-exportersjsonl-websockettask_span_to_graph"></a>

## This is the canonical span serialization used by all local exporters (JSONL, WebSocket). task\_span\_to\_graph

```python
task_span_to_graph(task: TaskSpan[Any]) -> nx.DiGraph
```

Convert a TaskSpan hierarchy to a networkx directed graph.

**Parameters:**

- **`task`**
  (`TaskSpan[Any]`)
  –The root TaskSpan to convert.

**Returns:**

- `DiGraph`
  –A networkx DiGraph representing the task hierarchy.
