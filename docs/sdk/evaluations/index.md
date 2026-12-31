# dreadnode.evaluations

Source: [https://docs.dreadnode.io/sdk/evaluations/](https://docs.dreadnode.io/sdk/evaluations/)

<a id="_top"></a>

> API reference for the dreadnode.evaluations module.

<a id="evalend"></a>

## EvalEnd

Signals the end of an evaluation.

<a id="evalevent"></a>

## EvalEvent

Base class for all evaluation events.

<a id="type"></a>

### type

```python
type: str
```

Event type discriminator for serialization.

<a id="as_dict"></a>

### as\_dict

```python
as_dict() -> dict[str, t.Any]
```

Serialize event to a dictionary.

<a id="emit"></a>

### emit

```python
emit(span: TaskSpan) -> None
```

Emit telemetry to the span.

<a id="evalresult"></a>

## EvalResult

```python
EvalResult(
    samples: list[Sample[In, Out]] = list(),
    stop_reason: EvalStopReason | None = None,
)
```

Result of an evaluation run.

<a id="assertions_summary"></a>

### assertions\_summary

```python
assertions_summary: dict[str, dict[str, float | int]]
```

Calculates and returns a summary for each assertion across all samples.

<a id="error_count"></a>

### error\_count

```python
error_count: int
```

The number of samples that encountered an error during processing.

<a id="error_samples"></a>

### error\_samples

```python
error_samples: list[Sample[In, Out]]
```

A list of all samples that encountered an error during processing.

<a id="failed_count"></a>

### failed\_count

```python
failed_count: int
```

The number of samples that failed any assertions.

<a id="failed_samples"></a>

### failed\_samples

```python
failed_samples: list[Sample[In, Out]]
```

A list of all samples that failed at least one assertion.

<a id="metrics"></a>

### metrics

```python
metrics: dict[str, list[float]]
```

Returns a breakdown of all metric values across all samples.

<a id="metrics_aggregated"></a>

### metrics\_aggregated

```python
metrics_aggregated: dict[str, float]
```

Aggregates metrics by calculating the mean for each metric.

<a id="metrics_summary"></a>

### metrics\_summary

```python
metrics_summary: dict[str, dict[str, float]]
```

Calculates and returns a summary of statistics for each metric.

<a id="pass_rate"></a>

### pass\_rate

```python
pass_rate: float
```

The overall pass rate of the evaluation, from 0.0 to 1.0.

<a id="passed_count"></a>

### passed\_count

```python
passed_count: int
```

The number of samples that passed all assertions.

<a id="passed_samples"></a>

### passed\_samples

```python
passed_samples: list[Sample[In, Out]]
```

A list of all samples that passed all assertions.

<a id="samples"></a>

### samples

```python
samples: list[Sample[In, Out]] = field(default_factory=list)
```

All samples from this evaluation.

<a id="stop_reason"></a>

### stop\_reason

```python
stop_reason: EvalStopReason | None = None
```

The reason the evaluation stopped.

<a id="to_dataframe"></a>

### to\_dataframe

```python
to_dataframe() -> pd.DataFrame
```

Converts the results into a pandas DataFrame for analysis.

<a id="to_dicts"></a>

### to\_dicts

```python
to_dicts() -> list[dict[str, t.Any]]
```

Flattens the results into a list of dictionaries.

<a id="to_jsonl"></a>

### to\_jsonl

```python
to_jsonl(path: str | Path) -> None
```

Saves the results to a JSON Lines (JSONL) file.

<a id="evalsample"></a>

## EvalSample

A single sample in the evaluation.

<a id="evalstart"></a>

## EvalStart

Signals the beginning of an evaluation.

<a id="evaluation"></a>

## Evaluation

Evaluation of a task against a dataset.

**Attributes:**

- **`task`**
  (`Task[..., Out] | str`)
  –The task to evaluate.
- **`dataset`**
  (`Any | None`)
  –The dataset to use for the evaluation.
- **`dataset_file`**
  (`FilePath | str | None`)
  –File path of a JSONL, CSV, JSON, or YAML dataset.
- **`name`**
  (`str`)
  –The name of the evaluation.
- **`dataset_input_mapping`**
  (`list[str] | dict[str, str] | None`)
  –Mapping from dataset keys to task parameter names.
- **`preprocessor`**
  (`InputDatasetProcessor | None`)
  –Optional preprocessor for the dataset.
- **`scorers`**
  (`ScorersLike[Out]`)
  –Scorers to evaluate task output.
- **`assert_scores`**
  (`list[str] | Literal[True]`)
  –Scores to assert are truthy.
- **`trace`**
  (`bool`)
  –Whether to produce trace contexts.

<a id="max_consecutive_errors"></a>

### max\_consecutive\_errors

```python
max_consecutive_errors: int | None = Config(default=10)
```

Maximum consecutive errors before stopping the evaluation.

<a id="max_errors"></a>

### max\_errors

```python
max_errors: int | None = Config(default=None)
```

Maximum total errors before stopping the evaluation.

<a id="console"></a>

### console

```python
console() -> EvalResult[In, Out]
```

Run the evaluation with a live display in the console.

<a id="with_"></a>

### with\_

```python
with_(
    *,
    name: str | None = None,
    description: str | None = None,
    tags: list[str] | None = None,
    label: str | None = None,
    task: Task[..., Out] | str | None = None,
    dataset: Any | None = None,
    concurrency: int | None = None,
    iterations: int | None = None,
    max_errors: int | None = None,
    max_consecutive_errors: int | None = None,
    parameters: dict[str, list[Any]] | None = None,
    scorers: ScorersLike[Out] | None = None,
    assert_scores: list[str] | Literal[True] | None = None,
    append: bool = False,
) -> te.Self
```

Create a modified clone of the evaluation.

<a id="sample"></a>

## Sample

Represents a single input-output sample processed by a task.

**Attributes:**

- **`id`**
  (`UUID`)
  –Unique identifier for the sample.
- **`input`**
  (`In`)
  –The sample input value.
- **`output`**
  (`Out | None`)
  –The sample output value.
- **`index`**
  (`int`)
  –The index of the sample in the dataset.
- **`metrics`**
  (`dict[str, MetricSeries]`)
  –Metrics from scorers and execution.
- **`assertions`**
  (`dict[str, bool]`)
  –Pass/fail status for asserted scorers.
- **`context`**
  (`dict[str, Any] | None`)
  –Contextual information about the sample.
- **`error`**
  (`ErrorField | None`)
  –Any error that occurred.
- **`task`**
  (`TaskSpan[Out] | None`)
  –Associated task span.
- **`created_at`**
  (`datetime`)
  –The creation timestamp of the sample.

<a id="failed"></a>

### failed

```python
failed: bool
```

Whether the underlying task failed for reasons other than score assertions.

<a id="passed"></a>

### passed

```python
passed: bool
```

Whether all assertions have passed.

<a id="get_average_metric_value"></a>

### get\_average\_metric\_value

```python
get_average_metric_value(key: str) -> float
```

Compute the average value of the specified metric.

<a id="to_dict"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Flatten the sample’s data for DataFrame conversion.
