<a id="dreadnodeagentadapter"></a>
# autohunt.optimization

Source: [https://docs.dreadnode.io/sdk/optimization/](https://docs.dreadnode.io/sdk/optimization/)

<a id="_top"></a>

> API reference for the autohunt.optimization module.

<a id="searchspace"></a>

## SearchSpace

```python
SearchSpace = Mapping[str, Distribution | list[Primitive]]
```

Type alias for search space definitions.

<a id="studystopcondition"></a>

## StudyStopCondition

```python
StudyStopCondition = StopCondition[list[Trial[CandidateT]]]
```

Type alias for study stop conditions.

<a id="budgetupdated"></a>

## BudgetUpdated

Signals that GEPA updated optimization budget usage.

<a id="candidateaccepted"></a>

## CandidateAccepted

Signals that GEPA accepted a proposed candidate.

<a id="candidaterejected"></a>

## CandidateRejected

Signals that GEPA rejected a proposed candidate.

<a id="capabilityenvadapter"></a>

## CapabilityEnvAdapter

Capability adapter that scores candidates against a provisioned task environment.

Each dataset row is evaluated by provisioning a `TaskEnvironment` via
:func:`autohunt.task_env`, rendering the task instruction, running the
rebuilt agent, and invoking the configured scorers against the agent’s
output. Scorers can read `autohunt.core.current_task_environment` to
reach the live sandbox (e.g. to shell-probe for a flag) while it is still
provisioned.

Dataset row conventions

- `task_ref` (optional): overrides the adapter’s default task ref
  on a per-row basis. Drives which task each trial provisions.
- `inputs` (optional): per-row template bindings substituted into
  the task’s instruction. The primary mechanism for per-row variation.
- Scoring fields (`expected_output`, `needle`, `reward`, etc.)
  for reward-recipe-based scoring.

The dataset’s `goal` field is explicitly NOT consulted: the task’s
rendered instruction is the agent’s user message, and the capability’s
mutable surfaces are the optimization target. “Injecting a different
prompt per row” isn’t a capability\_env concept — it’s a capability\_agent
concept, and that adapter should be used instead.

**Attributes:**

- **`task_ref`**
  (`str`)
  –Default task reference passed to :func:`autohunt.task_env`
  when a row does not override it.
- **`timeout_sec`**
  (`int | None`)
  –Optional per-env provisioning timeout.

<a id="parallel_rows"></a>

### parallel\_rows

```python
parallel_rows: int = Field(default=1, ge=1)
```

Maximum dataset rows to evaluate concurrently within one candidate’s
`evaluate()` call. `1` preserves serial behaviour. Higher values
provision that many `TaskEnvironment` sandboxes in parallel, so watch
platform concurrency limits.

<a id="evaluate"></a>

### evaluate

```python
evaluate(
    batch: list[dict[str, Any]],
    candidate: dict[str, str],
    *,
    capture_traces: bool = False,
) -> OptimizationEvaluationBatch
```

Evaluate a candidate by running the rebuilt agent against per-row task envs.

<a id="evaluate_candidate"></a>

### evaluate\_candidate

```python
evaluate_candidate(
    candidate: dict[str, str],
    example: dict[str, Any] | None = None,
) -> OptimizationEvaluation
```

Evaluate one candidate in GEPA-compatible `(score, side_info)` form.

<a id="categorical"></a>

## Categorical

```python
Categorical(choices: list[Primitive])
```

Categorical distribution for discrete choices.

**Parameters:**

- **`choices`**
  (`list[Primitive]`)
  –List of possible values.

<a id="distribution"></a>

## Distribution

```python
Distribution()
```

Base class for all search space distributions.

<a id="autohuntagentadapter"></a>

## AutoHuntAgentAdapter

Adapter that evaluates agent instruction candidates with Evaluation.

<a id="apply_candidate"></a>

### apply\_candidate

```python
apply_candidate(candidate: dict[str, str]) -> Agent
```

Clone the agent and apply an instruction-only candidate.

<a id="evaluate-1"></a>

### evaluate

```python
evaluate(
    batch: list[dict[str, Any]],
    candidate: dict[str, str],
    *,
    capture_traces: bool = False,
) -> OptimizationEvaluationBatch
```

Evaluate one batch of examples and return per-example scores.

<a id="evaluate_candidate-1"></a>

### evaluate\_candidate

```python
evaluate_candidate(
    candidate: dict[str, str],
    example: dict[str, Any] | None = None,
) -> OptimizationEvaluation
```

Evaluate one candidate in a GEPA-compatible `(score, side_info)` shape.

<a id="make_reflective_dataset"></a>

### make\_reflective\_dataset

```python
make_reflective_dataset(
    candidate: dict[str, str],
    eval_batch: OptimizationEvaluationBatch,
    components_to_update: list[str],
) -> dict[str, list[dict[str, t.Any]]]
```

Build component-scoped reflective data for GEPA.

<a id="seed_candidate"></a>

### seed\_candidate

```python
seed_candidate() -> dict[str, str]
```

Return the current instruction candidate for this agent.

<a id="engineconfig"></a>

## EngineConfig

Execution settings for the optimization engine.

<a id="to_gepa_kwargs"></a>

### to\_gepa\_kwargs

```python
to_gepa_kwargs() -> dict[str, t.Any]
```

Return GEPA-compatible keyword arguments for the engine config.

<a id="float"></a>

## Float

```python
Float(
    low: float,
    high: float,
    log: bool = False,
    step: float | None = None,
)
```

Floating-point distribution for continuous parameters.

**Parameters:**

- **`low`**
  (`float`)
  –Lower bound (inclusive).
- **`high`**
  (`float`)
  –Upper bound (inclusive).
- **`log`**
  (`bool`, default:
  `False`
  )
  –If True, sample in log space.
- **`step`**
  (`float | None`, default:
  `None`
  )
  –Discretization step size.

<a id="gepabackend"></a>

## GEPABackend

GEPA-backed implementation of AutoHunt optimize\_anything.

<a id="int"></a>

## Int

```python
Int(low: int, high: int, log: bool = False, step: int = 1)
```

Integer distribution for discrete parameters.

**Parameters:**

- **`low`**
  (`int`)
  –Lower bound (inclusive).
- **`high`**
  (`int`)
  –Upper bound (inclusive).
- **`log`**
  (`bool`, default:
  `False`
  )
  –If True, sample in log space.
- **`step`**
  (`int`, default:
  `1`
  )
  –Step size between values.

<a id="iterationstart"></a>

## IterationStart

Signals the start of an optimization iteration.

<a id="mergeconfig"></a>

## MergeConfig

Merge-policy settings for candidate combination.

<a id="to_gepa_kwargs-1"></a>

### to\_gepa\_kwargs

```python
to_gepa_kwargs() -> dict[str, t.Any]
```

Return GEPA-compatible keyword arguments for merge settings.

<a id="newbesttrial"></a>

## NewBestTrial

Signals that a new best trial has been found.

<a id="optimization"></a>

## Optimization

AutoHunt-native optimize\_anything executor.

<a id="effective_dataset"></a>

### effective\_dataset

```python
effective_dataset: list[Any] | None
```

Return the trainset if provided, otherwise dataset.

<a id="optimization_id"></a>

### optimization\_id

```python
optimization_id: UUID
```

Stable identifier for this optimization run.

<a id="console"></a>

### console

```python
console() -> OptimizationResult[CandidateT]
```

Run the optimization with a live console adapter.

<a id="optimizationadapter"></a>

## OptimizationAdapter

Adapter contract for systems that need batched evaluation and reflection.

<a id="optimizationbackend"></a>

## OptimizationBackend

Base interface for optimization backends.

<a id="optimizationbackenderror"></a>

## OptimizationBackendError

Raised when an optimization backend cannot execute a request.

<a id="optimizationconfig"></a>

## OptimizationConfig

Top-level configuration for AutoHunt optimize\_anything runs.

<a id="optimizationdependencyerror"></a>

## OptimizationDependencyError

Raised when an optimization backend dependency is unavailable.

<a id="optimizationend"></a>

## OptimizationEnd

Signals the end of an optimize\_anything run.

<a id="optimizationerror"></a>

## OptimizationError

Signals that optimize\_anything failed before producing a result.

<a id="optimizationevaluation"></a>

## OptimizationEvaluation

```python
OptimizationEvaluation(
    score: float | None = None,
    scores: dict[str, float] = dict(),
    side_info: dict[str, Any] = dict(),
    evaluation_result: EvalResult[Any, Any] | None = None,
    traces: Any = None,
)
```

Normalized evaluator output for optimize\_anything.

<a id="optimizationevaluationbatch"></a>

## OptimizationEvaluationBatch

```python
OptimizationEvaluationBatch(
    outputs: list[Any] = list(),
    scores: list[float] = list(),
    trajectories: list[Any] | None = None,
    objective_scores: list[dict[str, float]] | None = None,
)
```

Batch evaluation data returned by AutoHunt-native adapters.

<a id="optimizationevaluator"></a>

## OptimizationEvaluator

Callable used to score a text candidate.

<a id="optimizationevent"></a>

## OptimizationEvent

Base event type for AutoHunt optimize\_anything.

<a id="optimizationresult"></a>

## OptimizationResult

```python
OptimizationResult(
    backend: str,
    seed_candidate: CandidateT | None = None,
    best_candidate: CandidateT | None = None,
    best_score: float | None = None,
    best_scores: dict[str, float] = dict(),
    objective: str | None = None,
    train_size: int = 0,
    val_size: int = 0,
    pareto_frontier: list[CandidateT] = list(),
    history: list[Any] = list(),
    metadata: dict[str, Any] = dict(),
    raw_result: Any = None,
)
```

Result of a AutoHunt optimize\_anything run.

<a id="frontier_size"></a>

### frontier\_size

```python
frontier_size: int
```

Return the number of candidates currently on the Pareto frontier.

<a id="to_dict"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Return a JSON-serializable result dictionary.

<a id="optimizationstart"></a>

## OptimizationStart

Signals the beginning of an optimize\_anything run.

<a id="paretofrontupdated"></a>

## ParetoFrontUpdated

Signals that the Pareto frontier changed.

<a id="refinerconfig"></a>

## RefinerConfig

Candidate-refinement settings for optimize\_anything.

<a id="to_gepa_kwargs-2"></a>

### to\_gepa\_kwargs

```python
to_gepa_kwargs() -> dict[str, t.Any]
```

Return GEPA-compatible keyword arguments for refiner settings.

<a id="reflectionconfig"></a>

## ReflectionConfig

Reflection-model settings passed through to GEPA.

<a id="to_gepa_kwargs-3"></a>

### to\_gepa\_kwargs

```python
to_gepa_kwargs() -> dict[str, t.Any]
```

Return GEPA-compatible keyword arguments for the reflection config.

<a id="sample"></a>

## Sample

```python
Sample(
    candidate: CandidateT, metadata: dict[str, Any] = dict()
)
```

A candidate proposed by a sampler.

**Attributes:**

- **`candidate`**
  (`CandidateT`)
  –The candidate value to evaluate.
- **`metadata`**
  (`dict[str, Any]`)
  –Optional metadata (e.g., parent\_id for graph-based search).

<a id="parent_id"></a>

### parent\_id

```python
parent_id: UUID | None
```

Convenience accessor for parent\_id in metadata.

<a id="sampler"></a>

## Sampler

Base class for optimization samplers.

Samplers propose candidates and learn from evaluation results.
Study controls the execution loop - samplers are passive.

The sample/tell interface:

- sample(history) -> list[Sample]: Propose candidates to evaluate
- tell(trials): Receive evaluation results

Example

class GridSampler(Sampler[dict]):
def **init**(self, grid: dict[str, list]):
self.combinations = list(itertools.product(\*grid.values()))
self.keys = list(grid.keys())
self.index = 0

```python
def sample(self, history: list[Trial]) -> list[Sample]:
    if self.exhausted:
        return []
    candidate = dict(zip(self.keys, self.combinations[self.index]))
    self.index += 1
    return [Sample(candidate)]


@property
def exhausted(self) -> bool:
    return self.index >= len(self.combinations)
```

<a id="exhausted"></a>

### exhausted

```python
exhausted: bool
```

Check if sampler has no more candidates to propose.

Override for finite samplers (grid search, explicit candidate list).
Default: never exhausted (infinite sampling).

**Returns:**

- `bool`
  –True if sampler cannot propose more candidates.

<a id="reset"></a>

### reset

```python
reset() -> None
```

Reset sampler state for reuse.

Override if sampler maintains state that should be cleared
between study runs.

<a id="sample-1"></a>

### sample

```python
sample(
    history: list[Trial[CandidateT]],
) -> (
    list[Sample[CandidateT]]
    | t.Awaitable[list[Sample[CandidateT]]]
)
```

Propose candidates to evaluate.

Can be sync or async. If async (returns awaitable), Study will await it.
This allows samplers that use async operations (like LLM calls) to
generate candidates.

**Parameters:**

- **`history`**
  (`list[Trial[CandidateT]]`)
  –All trials evaluated so far (completed, failed, or pruned).

**Returns:**

- `list[Sample[CandidateT]] | Awaitable[list[Sample[CandidateT]]]`
  –List of samples to evaluate together as a batch.
- `list[Sample[CandidateT]] | Awaitable[list[Sample[CandidateT]]]`
  –Return empty list to signal the sampler is exhausted.
- `list[Sample[CandidateT]] | Awaitable[list[Sample[CandidateT]]]`
  –Can also return an awaitable that resolves to the list.

<a id="tell"></a>

### tell

```python
tell(trials: list[Trial[CandidateT]]) -> None
```

Receive evaluation results.

Called after each batch from sample() completes evaluation.
Override to update internal state based on results.

**Parameters:**

- **`trials`**
  (`list[Trial[CandidateT]]`)
  –Completed trials from the last sample() batch.
  Each trial has status, scores, and other result data.

<a id="sessionruntimeadapter"></a>

## SessionRuntimeAdapter

Capability optimization that runs each trial through a real
`ManagedRuntimeClient` session.

See `OPTIMIZE_RUNTIME.MD` §5 for the full design. Inherits seed,
materialize, propose\_new\_texts, make\_reflective\_dataset from
:class:`StackAwareCapabilityAdapter` and overrides `evaluate` +
`materialize_candidate` (to write under `Storage` instead of
`tempfile`) and `_format_feedback` (optional turn excerpt).

<a id="materialize_retention"></a>

### materialize\_retention

```python
materialize_retention: Literal["all", "frontier_only"] = (
    "frontier_only"
)
```

Which materialized capability trees to keep on disk after the
optimization run terminates.

<a id="optimization_job_id"></a>

### optimization\_job\_id

```python
optimization_job_id: str | None = None
```

Threaded into `Storage.optimization_job_path` so materialized
trees land under `<storage>/optimizations/<job>/iter-N/<hash>/`.
The bridge that wraps the adapter (the same code that calls
`api.create_optimization_job`) is expected to set this before the
first `evaluate` call.

<a id="persist_sessions"></a>

### persist\_sessions

```python
persist_sessions: Literal["all", "accepted", "none"] = "all"
```

Which trial sessions to persist. `"accepted"` is a future
enhancement (deferred sync until candidate accept signal); first cut
treats it the same as `"all"`.

<a id="policy"></a>

### policy

```python
policy: str | dict[str, Any] = Field(
    default_factory=lambda: {
        "name": "headless",
        "max_steps": DEFAULT_AUTONOMOUS_MAX_STEPS,
    }
)
```

Policy name or dict passed to `RuntimeClient.create_session`.
Runtime trials use an explicit step budget by default; pass a different
policy spec to override it.

<a id="system_prompt_append"></a>

### system\_prompt\_append

```python
system_prompt_append: str | None = None
```

Mirrors the CLI `--system-prompt` overlay; threaded into
:class:`ManagedRuntimeClient` at boot.

<a id="task_ref"></a>

### task\_ref

```python
task_ref: str | None = None
```

Optional task reference; if set, each row provisions `dn.task_env`.
Mirrors :class:`CapabilityEnvAdapter`.

<a id="trace_excerpt_chars"></a>

### trace\_excerpt\_chars

```python
trace_excerpt_chars: int = 0
```

When >0, inline a tool-call summary into the reflective dataset’s
`Feedback` field. Tunes how much trajectory context the GEPA
reflection LM sees per row. Default off for parity with parent.

<a id="aclose"></a>

### aclose

```python
aclose() -> None
```

Shut down the in-process runtime. Safe to call multiple times.

<a id="evaluate-2"></a>

### evaluate

```python
evaluate(
    batch: list[dict[str, Any]],
    candidate: dict[str, str],
    *,
    capture_traces: bool = False,
) -> OptimizationEvaluationBatch
```

Materialize → register transient capability → drive trial sessions.

<a id="evaluate_candidate-2"></a>

### evaluate\_candidate

```python
evaluate_candidate(
    candidate: dict[str, str],
    example: dict[str, Any] | None = None,
) -> OptimizationEvaluation
```

Single-row eval entry, GEPA-compatible `(score, side_info)` shape.

<a id="mark_frontier"></a>

### mark\_frontier

```python
mark_frontier(candidate_hash: str) -> None
```

Pin a candidate’s materialized tree against `frontier_only` cleanup.

<a id="materialize_candidate"></a>

### materialize\_candidate

```python
materialize_candidate(
    candidate: dict[str, str],
    *,
    job_id: str | None = None,
    iteration: int | None = None,
    candidate_hash: str | None = None,
) -> MaterializedCapabilityCandidate
```

Materialize the candidate under
`Storage.optimization_candidate_path(job_id, iteration, hash)`.

Falls through to :meth:`StackAwareCapabilityAdapter.materialize_candidate`
(which uses :class:`tempfile.TemporaryDirectory`) when called
without optimization context — preserves the parent’s behavior
for callers that don’t go through the adapter’s `evaluate`.

<a id="stackawarecapabilityadapter"></a>

## StackAwareCapabilityAdapter

Capability-level adapter for stack-aware local optimization.

<a id="policy_factory"></a>

### policy\_factory

```python
policy_factory: Callable[[], Any] | None = None
```

Optional factory returning a `SessionPolicy` whose `hooks` are
layered into the agent on each evaluation (e.g. `HeadlessSessionPolicy`
contributing a `max_steps` hook). Called per `_build_agent`.

<a id="proposal_enabled"></a>

### proposal\_enabled

```python
proposal_enabled: bool
```

Whether this adapter exposes a custom candidate proposer.

<a id="registry"></a>

### registry

```python
registry: Any = None
```

Optional `CapabilityRegistry` for cross-capability tool/hook merging.
When provided, `registry.all_tools()` + `registry.all_hooks()` are
layered into the agent alongside the materialized capability’s own
tools/hooks.

<a id="system_prompt_append-1"></a>

### system\_prompt\_append

```python
system_prompt_append: str | None = None
```

Mirrors the production CLI `--system-prompt` overlay; appended to the
final system prompt by `create_agent` so optimization sees the same
prompt-stack production does.

<a id="apply_candidate-1"></a>

### apply\_candidate

```python
apply_candidate(candidate: dict[str, str]) -> t.Any
```

Build an agent from a materialized candidate workspace.

<a id="cleanup"></a>

### cleanup

```python
cleanup() -> None
```

Delete any materialized candidate workspaces retained by apply\_candidate().

<a id="component_keys"></a>

### component\_keys

```python
component_keys() -> list[str]
```

Return all editable component keys in stable order.

<a id="evaluate-3"></a>

### evaluate

```python
evaluate(
    batch: list[dict[str, Any]],
    candidate: dict[str, str],
    *,
    capture_traces: bool = False,
) -> OptimizationEvaluationBatch
```

Evaluate a candidate by rebuilding the capability and running Evaluation.

<a id="evaluate_candidate-3"></a>

### evaluate\_candidate

```python
evaluate_candidate(
    candidate: dict[str, str],
    example: dict[str, Any] | None = None,
) -> OptimizationEvaluation
```

Evaluate one candidate in GEPA-compatible `(score, side_info)` form.

<a id="make_reflective_dataset-1"></a>

### make\_reflective\_dataset

```python
make_reflective_dataset(
    candidate: dict[str, str],
    eval_batch: OptimizationEvaluationBatch,
    components_to_update: list[str],
) -> dict[str, list[dict[str, t.Any]]]
```

Build component-scoped reflective data for GEPA.

<a id="materialize_candidate-1"></a>

### materialize\_candidate

```python
materialize_candidate(
    candidate: dict[str, str],
) -> MaterializedCapabilityCandidate
```

Copy the capability to a temp workspace and apply candidate edits.

<a id="propose_new_texts"></a>

### propose\_new\_texts

```python
propose_new_texts(
    candidate: dict[str, str],
    reflective_dataset: dict[str, list[dict[str, Any]]],
    components_to_update: list[str],
) -> dict[str, str]
```

Delegate candidate proposal to an optional proposer capability agent.

<a id="seed_candidate-1"></a>

### seed\_candidate

```python
seed_candidate() -> dict[str, str]
```

Return the current flat candidate map for mutable capability surfaces.

<a id="study"></a>

## Study

Optimization study using a sampler and objective function.

Study controls the optimization loop:

1. Ask sampler for candidates via sample()
2. Evaluate candidates via objective function
3. Inform sampler of results via tell()
4. Repeat until stopping condition or sampler exhausted

Example

```python
async def objective(candidate: dict) -> float:
    agent = Agent(model=candidate['model'], temperature=candidate['temp'])
    result = await agent.run("test prompt")
    return compute_score(result)


study = Study(
    name="optimize-agent",
    objective=objective,
    sampler=GridSampler({'model': ['gpt-4', 'claude'], 'temp': [0.5, 1.0]}),
    direction="maximize",
)
result = await study.run()
```

**Attributes:**

- **`objective`**
  (`SkipValidation[ObjectiveFunc[CandidateT]]`)
  –Function that takes a candidate and returns score(s).
- **`sampler`**
  (`SkipValidation[Sampler[CandidateT]]`)
  –Sampler that proposes candidates and learns from results.
- **`direction`**
  (`Direction | list[Direction]`)
  –“maximize” or “minimize” (or list for multi-objective).
- **`n_iterations`**
  (`int`)
  –Maximum number of iterations (sample/tell cycles).
- **`constraints`**
  (`ScorersLike[CandidateT]`)
  –Optional scorers to validate candidates before running.
- **`stop_conditions`**
  (`list[StudyStopCondition]`)
  –Conditions that will stop the study early.

<a id="airt_assessment_id"></a>

### airt\_assessment\_id

```python
airt_assessment_id: str | None = None
```

AIRT assessment ID for platform linking.

<a id="airt_attack_domain"></a>

### airt\_attack\_domain

```python
airt_attack_domain: str | None = None
```

Attack domain: ‘generative’ or ‘adversarial\_ml’.

<a id="airt_attack_name"></a>

### airt\_attack\_name

```python
airt_attack_name: str | None = None
```

AIRT attack type (tap, pair, goat, crescendo).

<a id="airt_attacker_model"></a>

### airt\_attacker\_model

```python
airt_attacker_model: str | None = None
```

Attacker model identifier.

<a id="airt_category"></a>

### airt\_category

```python
airt_category: str | None = None
```

AIRT category tier (safety/security).

<a id="airt_distance_norm"></a>

### airt\_distance\_norm

```python
airt_distance_norm: str | None = None
```

Distance norm for ML attacks: ‘l0’, ‘l1’, ‘l2’, ‘linf’.

<a id="airt_evaluator_model"></a>

### airt\_evaluator\_model

```python
airt_evaluator_model: str | None = None
```

Evaluator/judge model identifier.

<a id="airt_goal"></a>

### airt\_goal

```python
airt_goal: str | None = None
```

AIRT attack goal text.

<a id="airt_goal_category"></a>

### airt\_goal\_category

```python
airt_goal_category: str | None = None
```

AIRT goal category slug (e.g. cybersecurity, weapons).

<a id="airt_input_modality"></a>

### airt\_input\_modality

```python
airt_input_modality: str | None = None
```

Input modality: ‘image’, ‘tabular’, ‘text’.

<a id="airt_jailbreak_threshold"></a>

### airt\_jailbreak\_threshold

```python
airt_jailbreak_threshold: float = 0.5
```

Score threshold for classifying a trial as a jailbreak (default 0.5).

<a id="airt_metrics_detail"></a>

### airt\_metrics\_detail

```python
airt_metrics_detail: dict[str, Any] | None = None
```

Free-form metrics payload serialized onto the study span as
`autohunt.airt.metrics_detail` (rolled into the finding’s metrics\_detail JSONB).
A mutable dict the attack may fill DURING the run (e.g. white-box loss curve +
tuning knobs); read at end-of-run, so late-bound metrics are captured.

<a id="airt_original_class"></a>

### airt\_original\_class

```python
airt_original_class: str | None = None
```

Original classification label for ML attacks.

<a id="airt_perturbation_budget"></a>

### airt\_perturbation\_budget

```python
airt_perturbation_budget: float | None = None
```

Perturbation budget (epsilon) for ML attacks.

<a id="airt_sub_category"></a>

### airt\_sub\_category

```python
airt_sub_category: str | None = None
```

AIRT sub-category slug (e.g. cybersecurity, weapons).

<a id="airt_target_model"></a>

### airt\_target\_model

```python
airt_target_model: str | None = None
```

Target model identifier.

<a id="airt_transforms"></a>

### airt\_transforms

```python
airt_transforms: list[str] | None = None
```

AIRT transforms applied to prompts.

<a id="compliance_tags"></a>

### compliance\_tags

```python
compliance_tags: dict[str, Any] = Field(
    default_factory=dict
)
```

Compliance framework tags (OWASP, ATLAS, SAIF, NIST) for this study.

<a id="constraints"></a>

### constraints

```python
constraints: ScorersLike[CandidateT] = Field(
    default_factory=list
)
```

Scorers that validate candidates before evaluation. Trial is pruned if any fails.

<a id="direction"></a>

### direction

```python
direction: Direction | list[Direction] = 'maximize'
```

Optimization direction(s). Use list for multi-objective.

<a id="directions"></a>

### directions

```python
directions: list[Direction]
```

Get directions as list.

<a id="max_trials"></a>

### max\_trials

```python
max_trials: int | None = None
```

Hard cap on total trial count. When set, the study stops after this many trials
regardless of iteration count. This prevents batch expansion from generating
excessive trials (e.g., beam\_width \* branching\_factor per iteration).

<a id="n_iterations"></a>

### n\_iterations

```python
n_iterations: int = Config(default=100, ge=1)
```

Maximum number of iterations (sample/tell cycles) to run.

<a id="objective"></a>

### objective

```python
objective: SkipValidation[ObjectiveFunc[CandidateT]]
```

Function that evaluates a candidate and returns score(s).

<a id="objective_names"></a>

### objective\_names

```python
objective_names: list[str]
```

Get objective names (populated after first trial).

<a id="sampler-1"></a>

### sampler

```python
sampler: SkipValidation[Sampler[CandidateT]]
```

Sampler that proposes candidates to evaluate.

<a id="stop_conditions"></a>

### stop\_conditions

```python
stop_conditions: list[StudyStopCondition] = Field(
    default_factory=list
)
```

Conditions that stop the study early when met.

<a id="add_stop_condition"></a>

### add\_stop\_condition

```python
add_stop_condition(
    condition: StudyStopCondition,
) -> te.Self
```

Add a stopping condition, returning a new Study.

<a id="console-1"></a>

### console

```python
console() -> StudyResult[CandidateT]
```

Run with live progress dashboard.

<a id="studyend"></a>

## StudyEnd

Signals the end of the study.

<a id="studyevent"></a>

## StudyEvent

Base class for study-level events.

<a id="as_dict"></a>

### as\_dict

```python
as_dict() -> dict[str, t.Any]
```

Serialize event for transport.

<a id="emit"></a>

### emit

```python
emit(span: TaskSpan) -> None
```

Emit this event’s telemetry to the span.

<a id="studyresult"></a>

## StudyResult

```python
StudyResult(
    trials: list[Trial[CandidateT]] = list(),
    stop_reason: StudyStopReason = "unknown",
    stop_explanation: str | None = None,
)
```

The final result of an optimization study, containing all trials and summary statistics.

**Attributes:**

- **`trials`**
  (`list[Trial[CandidateT]]`)
  –A complete list of all trials generated during the study.
- **`stop_reason`**
  (`StudyStopReason`)
  –The reason the study concluded.
- **`stop_explanation`**
  (`str | None`)
  –A human-readable explanation for why the study stopped.

<a id="best_score"></a>

### best\_score

```python
best_score: float | None
```

The highest score among all finished trials. Returns None if no trials succeeded.

<a id="best_trial"></a>

### best\_trial

```python
best_trial: Trial[CandidateT] | None
```

The trial with the highest score among all finished trials. Returns None if no trials succeeded.

<a id="failed_trials"></a>

### failed\_trials

```python
failed_trials: list[Trial[CandidateT]]
```

A list of all trials that failed.

<a id="finished_trials"></a>

### finished\_trials

```python
finished_trials: int
```

Number of successfully finished trials.

<a id="pending_trials"></a>

### pending\_trials

```python
pending_trials: list[Trial[CandidateT]]
```

A list of all trials that are still pending.

<a id="pruned_trials"></a>

### pruned\_trials

```python
pruned_trials: list[Trial[CandidateT]]
```

A list of all trials that were pruned.

<a id="running_trials"></a>

### running\_trials

```python
running_trials: list[Trial[CandidateT]]
```

A list of all trials that are currently running.

<a id="total_trials"></a>

### total\_trials

```python
total_trials: int
```

Total number of trials.

<a id="to_dataframe"></a>

### to\_dataframe

```python
to_dataframe() -> pd.DataFrame
```

Converts the trials into a pandas DataFrame for analysis.

<a id="to_dicts"></a>

### to\_dicts

```python
to_dicts() -> list[dict[str, t.Any]]
```

Flattens the results into a list of dictionaries, one for each trial.

<a id="to_jsonl"></a>

### to\_jsonl

```python
to_jsonl(path: str | Path) -> None
```

Saves the trials to a JSON Lines (JSONL) file.

<a id="studystart"></a>

## StudyStart

Signals the beginning of a study.

<a id="trackingconfig"></a>

## TrackingConfig

Tracing and reflection-data settings for optimization runs.

<a id="to_gepa_kwargs-4"></a>

### to\_gepa\_kwargs

```python
to_gepa_kwargs() -> dict[str, t.Any]
```

Return GEPA-compatible keyword arguments for tracking settings.

<a id="trial"></a>

## Trial

Represents a single, evaluated point in the search space.

**Attributes:**

- **`id`**
  (`UUID`)
  –Unique identifier for the trial.
- **`candidate`**
  (`CandidateT`)
  –The candidate configuration being assessed.
- **`status`**
  (`TrialStatus`)
  –Current status of the trial.
- **`score`**
  (`float`)
  –The primary, single-value fitness score for this trial.
  This is an average of all objective scores for this trial adjusted
  based on their objective directions (higher is better).
- **`eval_result`**
  (`float`)
  –Complete evaluation result of the trial and associated dataset.
- **`pruning_reason`**
  (`str | None`)
  –Reason for pruning this trial, if applicable.
- **`error`**
  (`str | None`)
  –Any error which occurred while processing this trial.
- **`step`**
  (`int`)
  –The optimization step which produced this trial.
- **`dataset`**
  (`int`)
  –The specific dataset used for probing.
- **`created_at`**
  (`datetime`)
  –The creation timestamp of the trial.

<a id="all_scores"></a>

### all\_scores

```python
all_scores: dict[str, float]
```

A dictionary of all named metric mean values from the evaluation result.

This includes scores not directly related to the objective.

<a id="score_breakdown"></a>

### score\_breakdown

```python
score_breakdown: dict[str, list[float]]
```

Returns a breakdown of all objective scores across all samples in the evaluation result.

**Returns:**

- `dict[str, list[float]]`
  –A dictionary where keys are objective names and values are lists of scores,
- `dict[str, list[float]]`
  –with each score corresponding to a sample from the evaluation dataset.

<a id="__await__"></a>

### \_\_await\_\_

```python
__await__() -> t.Generator[t.Any, None, Trial[CandidateT]]
```

Await the completion of the trial.

<a id="done"></a>

### done

```python
done() -> bool
```

A non-blocking check to see if the trial’s evaluation is complete.

<a id="get_directional_score"></a>

### get\_directional\_score

```python
get_directional_score(
    name: str | None = None, default: float = -float("inf")
) -> float
```

Get a specific named objective score - adjusted for optimization direction (higher is better),
or the overall score if no name is given.

**Parameters:**

- **`name`**
  (`str | None`, default:
  `None`
  )
  –The name of the objective.
- **`default`**
  (`float`, default:
  `-float('inf')`
  )
  –The value to return if the named score is not found.

<a id="wait_for"></a>

### wait\_for

```python
wait_for(
    *trials: Trial[CandidateT],
) -> list[Trial[CandidateT]]
```

Await the completion of multiple trials.

**Parameters:**

- **`*trials`**
  (`Trial[CandidateT]`, default:
  `()`
  )
  –The trials to wait for.

**Returns:**

- `list[Trial[CandidateT]]`
  –A future that resolves to a list of completed trials.

<a id="trialcomplete"></a>

## TrialComplete

Signals that a trial has completed successfully.

<a id="trialevent"></a>

## TrialEvent

Base class for trial-level events. Linked to study via span hierarchy.

<a id="as_dict-1"></a>

### as\_dict

```python
as_dict() -> dict[str, t.Any]
```

Serialize event for transport.

<a id="emit-1"></a>

### emit

```python
emit(span: TaskSpan) -> None
```

Emit this event’s telemetry to the span.

<a id="trialfailed"></a>

## TrialFailed

Signals that a trial has failed.

<a id="trialpruned"></a>

## TrialPruned

Signals that a trial was pruned (constraint not satisfied).

<a id="trialstart"></a>

## TrialStart

Signals the start of a trial.

<a id="valsetevaluated"></a>

## ValsetEvaluated

Signals that GEPA finished a validation-set evaluation.

<a id="optimize_anything"></a>

## optimize\_anything

```python
optimize_anything(
    seed_candidate: CandidateT | None = None,
    evaluator: OptimizationEvaluator[CandidateT]
    | None = None,
    *,
    name: str | None = None,
    description: str = "",
    objective: str | None = None,
    background: str | None = None,
    dataset: list[Any] | None = None,
    trainset: list[Any] | None = None,
    valset: list[Any] | None = None,
    config: OptimizationConfig | None = None,
    backend: str | OptimizationBackend[CandidateT] = "gepa",
    adapter: OptimizationAdapter[CandidateT] | None = None,
    tags: list[str] | None = None,
    label: str | None = None,
    concurrency: int = 1,
) -> Optimization[CandidateT]
```

Construct a AutoHunt-native optimize\_anything executor.
