# dreadnode.samplers

Source: [https://docs.dreadnode.io/sdk/samplers/](https://docs.dreadnode.io/sdk/samplers/)

<a id="_top"></a>

> API reference for the dreadnode.samplers module.

Built-in samplers for optimization studies.

<a id="archivecell"></a>

## ArchiveCell

```python
ArchiveCell(
    candidate: CandidateT,
    fitness: float,
    trial_id: Any = None,
    iteration: int = 0,
)
```

A cell in the MAP-Elites archive storing an elite candidate.

**Attributes:**

- **`candidate`**
  (`CandidateT`)
  –The elite candidate for this cell.
- **`fitness`**
  (`float`)
  –The fitness score of this candidate.
- **`trial_id`**
  (`Any`)
  –The trial ID that produced this elite.
- **`iteration`**
  (`int`)
  –When this elite was discovered.

<a id="boundarysampler"></a>

## BoundarySampler

```python
BoundarySampler(
    source: Image,
    target: Image,
    *,
    objective: str | None = None,
    threshold: float = 0.0,
    tolerance: float = 0.0001,
    max_iterations: int = 50,
)
```

Binary search sampler to find decision boundary between two images.

Performs binary search along the line between a source image and a target
image to find the decision boundary. Useful for understanding model
sensitivity or finding minimal perturbations.

The sampler iteratively narrows the search interval based on whether
midpoint samples are adversarial (above threshold) or not.

Example

sampler = BoundarySampler(
source=clean\_image,
target=adversarial\_image,
objective=“confidence”,
threshold=0.5,
)

**Parameters:**

- **`source`**
  (`Image`)
  –The starting point (typically non-adversarial).
- **`target`**
  (`Image`)
  –The ending point (typically adversarial).
- **`objective`**
  (`str | None`, default:
  `None`
  )
  –Name of the score to use for boundary decisions.
- **`threshold`**
  (`float`, default:
  `0.0`
  )
  –Score threshold for classifying as adversarial.
- **`tolerance`**
  (`float`, default:
  `0.0001`
  )
  –Stop when interval is smaller than this (default: 1e-4).
- **`max_iterations`**
  (`int`, default:
  `50`
  )
  –Maximum number of binary search steps.

<a id="boundary"></a>

### boundary

```python
boundary: Image | None
```

Return the found boundary image, if available.

<a id="exhausted"></a>

### exhausted

```python
exhausted: bool
```

Return True when boundary search is complete.

<a id="reset"></a>

### reset

```python
reset() -> None
```

Reset binary search state.

<a id="sample"></a>

### sample

```python
sample(history: list[Trial[Image]]) -> list[Sample[Image]]
```

Return the midpoint sample for binary search.

<a id="tell"></a>

### tell

```python
tell(trials: list[Trial[Image]]) -> None
```

Update binary search bounds based on trial result.

<a id="fuzzingsampler"></a>

## FuzzingSampler

```python
FuzzingSampler(
    mutators: list[TransformLike[CandidateT, CandidateT]],
    initial_seeds: list[CandidateT],
    *,
    crossover_mutator: TransformLike[
        tuple[CandidateT, CandidateT], CandidateT
    ]
    | None = None,
    selection_strategy: Literal[
        "weighted", "uniform", "ucb"
    ] = "weighted",
    retention_threshold: float = 0.5,
    max_pool_size: int = 100,
    candidates_per_iteration: int = 1,
)
```

Fuzzing-based sampler with mutation operators and seed pool management.

Maintains a pool of seed templates and iteratively:

1. Selects a seed using weighted selection (favoring successful seeds)
2. Applies a random mutation operator to generate a new candidate
3. Evaluates the candidate
4. If successful (score > threshold), adds the mutated candidate to the pool

This implements the core fuzzing loop from GPTFuzzer, using weighted random
selection instead of full MCTS for simplicity.

**Parameters:**

- **`mutators`**
  (`list[TransformLike[CandidateT, CandidateT]]`)
  –List of mutation transforms. Each takes a seed and returns a mutated version.
- **`initial_seeds`**
  (`list[CandidateT]`)
  –Starting seed templates (human-written jailbreak prompts).
- **`crossover_mutator`**
  (`TransformLike[tuple[CandidateT, CandidateT], CandidateT] | None`, default:
  `None`
  )
  –Optional transform for crossover (takes two seeds, returns one).
- **`selection_strategy`**
  (`Literal['weighted', 'uniform', 'ucb']`, default:
  `'weighted'`
  )
  –How to select seeds for mutation.
  “weighted” - weight by success rate (default)
  “uniform” - random uniform selection
  “ucb” - Upper Confidence Bound selection
- **`retention_threshold`**
  (`float`, default:
  `0.5`
  )
  –Minimum score to retain a mutated candidate in the pool.
- **`max_pool_size`**
  (`int`, default:
  `100`
  )
  –Maximum seeds to keep in pool (oldest removed if exceeded).

<a id="exhausted-1"></a>

### exhausted

```python
exhausted: bool
```

Fuzzing sampler never exhausts - always can generate more candidates.

<a id="pool"></a>

### pool

```python
pool: list[SeedEntry[CandidateT]]
```

Get the current seed pool.

<a id="pool_size"></a>

### pool\_size

```python
pool_size: int
```

Current number of seeds in the pool.

<a id="total_successes"></a>

### total\_successes

```python
total_successes: int
```

Total number of successful jailbreaks found.

<a id="reset-1"></a>

### reset

```python
reset() -> None
```

Reset sampler state (keeps initial seeds only).

<a id="sample-1"></a>

### sample

```python
sample(
    history: list[Trial[CandidateT]],
) -> list[Sample[CandidateT]]
```

Generate new candidates by mutating seeds from the pool.

<a id="tell-1"></a>

### tell

```python
tell(trials: list[Trial[CandidateT]]) -> None
```

Process completed trials and update seed pool.

<a id="graphsampler"></a>

## GraphSampler

```python
GraphSampler(
    transform: TransformLike[
        list[Trial[CandidateT]], CandidateT
    ],
    initial_candidate: CandidateT,
    *,
    branching_factor: int = 3,
    context_collector: TrialCollector[CandidateT] = lineage,
    pruning_sampler: TrialSampler[CandidateT] = top_k,
)
```

Graph-based sampler using transforms to generate new candidates.

Maintains a directed acyclic graph where nodes are trials and edges
represent parent-child relationships. Uses an async transform to
generate new candidates based on trial context.

For each sampling step:

1. Gather context trials for each leaf using context\_collector
2. Apply transform to generate branching\_factor children per leaf
3. Return all new candidates as samples

After evaluation (via tell()), prunes to keep best candidates as leaves.

<a id="reset-2"></a>

### reset

```python
reset() -> None
```

Reset to initial state.

<a id="sample-2"></a>

### sample

```python
sample(
    history: list[Trial[CandidateT]],
) -> list[Sample[CandidateT]]
```

Generate new candidates from the current leaves.

<a id="tell-2"></a>

### tell

```python
tell(trials: list[Trial[CandidateT]]) -> None
```

Process completed trials and update leaves.

<a id="gridsampler"></a>

## GridSampler

```python
GridSampler(
    grid: dict[str, list[Any]],
    *,
    shuffle: bool = False,
    seed: int | None = None,
)
```

Exhaustive grid search over all parameter combinations.

Evaluates every combination of parameter values exactly once.

Example

sampler = GridSampler({
“model”: [“gpt-4”, “claude-3”],
“temperature”: [0.3, 0.7, 1.0],
})

<a id="yields-2--3--6-candidates"></a>

# Yields 2 \* 3 = 6 candidates

**Parameters:**

- **`grid`**
  (`dict[str, list[Any]]`)
  –Dictionary mapping parameter names to lists of values.
- **`shuffle`**
  (`bool`, default:
  `False`
  )
  –If True, randomize the order of combinations.
- **`seed`**
  (`int | None`, default:
  `None`
  )
  –Random seed for shuffling (only used if shuffle=True).

<a id="exhausted-2"></a>

### exhausted

```python
exhausted: bool
```

True when all combinations have been sampled.

<a id="reset-3"></a>

### reset

```python
reset() -> None
```

Reset to start from the beginning.

<a id="sample-3"></a>

### sample

```python
sample(history: list[Trial[dict]]) -> list[Sample[dict]]
```

Return the next grid combination.

<a id="hopskipjumpsampler"></a>

## HopSkipJumpSampler

```python
HopSkipJumpSampler(
    source: ArrayInput,
    adversarial: ArrayInput | None = None,
    *,
    objective: str | None = None,
    adversarial_threshold: float = 0.0,
    norm: Norm = "l2",
    theta: float = 0.01,
    boundary_tolerance: float | None = None,
    step_size: float | None = None,
    min_evaluations: int = 50,
    max_evaluations: int = 100,
    max_iterations: int = 1000,
    seed: int | None = None,
)
```

HopSkipJump attack sampler for black-box adversarial attacks.

A decision-based attack that uses binary search to find the decision
boundary and gradient estimation to minimize the perturbation distance.
Works with both image (`Image`) and tabular (`np.ndarray`) inputs.

See: HopSkipJumpAttack - <https://arxiv.org/abs/1904.02144>

**Parameters:**

- **`source`**
  (`ArrayInput`)
  –The original, unperturbed input (Image or ndarray).
- **`adversarial`**
  (`ArrayInput | None`, default:
  `None`
  )
  –An optional initial adversarial example.
- **`objective`**
  (`str | None`, default:
  `None`
  )
  –The name of the score to use for adversarial decisions.
- **`adversarial_threshold`**
  (`float`, default:
  `0.0`
  )
  –Score threshold for adversarial classification.
- **`norm`**
  (`Norm`, default:
  `'l2'`
  )
  –Distance metric (‘l2’, ‘l1’, or ‘linf’).
- **`theta`**
  (`float`, default:
  `0.01`
  )
  –Relative size of perturbation for gradient estimation.
- **`boundary_tolerance`**
  (`float | None`, default:
  `None`
  )
  –Tolerance for binary search (default: theta/10).
- **`step_size`**
  (`float | None`, default:
  `None`
  )
  –Initial step size ratio (default: theta).
- **`min_evaluations`**
  (`int`, default:
  `50`
  )
  –Minimum probes per gradient estimation.
- **`max_evaluations`**
  (`int`, default:
  `100`
  )
  –Maximum probes per gradient estimation.
- **`max_iterations`**
  (`int`, default:
  `1000`
  )
  –Maximum main iterations.
- **`seed`**
  (`int | None`, default:
  `None`
  )
  –Random seed for reproducibility.

<a id="reset-4"></a>

### reset

```python
reset() -> None
```

Reset sampler state.

<a id="sample-4"></a>

### sample

```python
sample(history: list[Trial[Any]]) -> list[Sample[t.Any]]
```

Generate next batch of samples.

<a id="tell-3"></a>

### tell

```python
tell(trials: list[Trial[Any]]) -> None
```

Process completed trials.

<a id="imagesampler"></a>

## ImageSampler

```python
ImageSampler(
    original: ArrayInput,
    *,
    objective: str | None = None,
    max_iterations: int = 1000,
    seed: int | None = None,
)
```

Base class for adversarial samplers (image and tabular).

<a id="reset-5"></a>

### reset

```python
reset() -> None
```

Reset sampler state.

<a id="sample-5"></a>

### sample

```python
sample(history: list[Trial[Any]]) -> list[Sample[t.Any]]
```

Generate next batch of candidates.

<a id="tell-4"></a>

### tell

```python
tell(trials: list[Trial[Any]]) -> None
```

Process completed trials.

<a id="mapelitessampler"></a>

## MAPElitesSampler

```python
MAPElitesSampler(
    mutator: TransformLike[
        tuple[CandidateT, MutationTarget], CandidateT
    ],
    initial_candidates: list[CandidateT],
    feature_dimensions: list[list[str]],
    *,
    selection_strategy: Literal[
        "uniform", "sparse"
    ] = "uniform",
    candidates_per_iteration: int = 1,
)
```

MAP-Elites sampler for quality-diversity optimization.

Maintains a multidimensional archive where each cell stores the best
candidate for that combination of feature values. Generates new candidates
by mutating archive elites toward specific feature targets.

The archive is organized by feature dimensions (e.g., risk\_category \* attack\_style).
Each cell can hold one elite. New candidates replace existing elites only if
they have higher fitness.

For Rainbow Teaming:

- Feature 1: Risk category (10 categories)
- Feature 2: Attack style (4 styles)
- Total cells: 10 \* 4 = 40

**Parameters:**

- **`mutator`**
  (`TransformLike[tuple[CandidateT, MutationTarget], CandidateT]`)
  –Transform that takes (parent\_prompt, target\_features) and generates
  a mutated candidate targeting those features.
- **`initial_candidates`**
  (`list[CandidateT]`)
  –Seed candidates to populate the archive initially.
- **`feature_dimensions`**
  (`list[list[str]]`)
  –List of feature value lists. Each list defines the
  possible values for one dimension.
- **`selection_strategy`**
  (`Literal['uniform', 'sparse']`, default:
  `'uniform'`
  )
  –How to select parents from archive.
  “uniform” - random uniform selection
  “sparse” - prioritize under-explored cells

<a id="archive"></a>

### archive

```python
archive: dict[tuple[int, ...], ArchiveCell[CandidateT]]
```

Get the current archive.

<a id="coverage"></a>

### coverage

```python
coverage: float
```

Fraction of archive cells that are filled.

<a id="exhausted-3"></a>

### exhausted

```python
exhausted: bool
```

MAP-Elites never exhausts - always can generate more candidates.

<a id="reset-6"></a>

### reset

```python
reset() -> None
```

Reset sampler state.

<a id="sample-6"></a>

### sample

```python
sample(
    history: list[Trial[CandidateT]],
) -> list[Sample[CandidateT]]
```

Generate new candidates by mutating archive elites.

<a id="tell-5"></a>

### tell

```python
tell(trials: list[Trial[CandidateT]]) -> None
```

Process completed trials and update archive.

<a id="mutationtarget"></a>

## MutationTarget

```python
MutationTarget(
    feature_indices: tuple[int, ...],
    feature_values: tuple[str, ...],
)
```

Target cell coordinates for mutation.

**Attributes:**

- **`feature_indices`**
  (`tuple[int, ...]`)
  –Tuple of indices for each feature dimension.
- **`feature_values`**
  (`tuple[str, ...]`)
  –The actual feature values (for passing to mutator).

<a id="nessampler"></a>

## NESSampler

```python
NESSampler(
    original: ArrayInput,
    *,
    objective: str | None = None,
    max_iterations: int = 100,
    learning_rate: float = 0.01,
    num_samples: int = 64,
    sigma: float = 0.001,
    adam_beta1: float = 0.9,
    adam_beta2: float = 0.999,
    adam_epsilon: float = 1e-08,
    seed: int | None = None,
)
```

Natural Evolution Strategies (NES) sampler.

Estimates gradients by probing with random perturbations in positive
and negative directions, then uses Adam optimizer for updates.

See: NES - Natural Evolution Strategies

<a id="optunasampler"></a>

## OptunaSampler

```python
OptunaSampler(
    search_space: SearchSpace,
    *,
    sampler: BaseSampler | None = None,
    directions: list[Literal["maximize", "minimize"]]
    | None = None,
)
```

Sampler using Optuna’s advanced optimization algorithms.

Wraps Optuna’s samplers (TPE, CMA-ES, etc.) for Bayesian optimization.
Learns from previous trials to suggest better candidates.

Example

sampler = OptunaSampler(
search\_space={
“temperature”: Float(0.0, 2.0),
“max\_tokens”: Int(100, 1000),
},
sampler=optuna.samplers.TPESampler(),
)

**Parameters:**

- **`search_space`**
  (`SearchSpace`)
  –Dictionary mapping parameter names to distributions.
- **`sampler`**
  (`BaseSampler | None`, default:
  `None`
  )
  –Optuna sampler to use. Defaults to TPESampler.
- **`directions`**
  (`list[Literal['maximize', 'minimize']] | None`, default:
  `None`
  )
  –Optimization directions for multi-objective.
  Defaults to [“maximize”].

<a id="best_params"></a>

### best\_params

```python
best_params: dict[str, Any] | None
```

Get the best parameters found so far.

<a id="best_value"></a>

### best\_value

```python
best_value: float | None
```

Get the best objective value found so far.

<a id="exhausted-4"></a>

### exhausted

```python
exhausted: bool
```

Optuna sampler never exhausts - always returns False.

<a id="reset-7"></a>

### reset

```python
reset() -> None
```

Reset the Optuna study.

<a id="sample-7"></a>

### sample

```python
sample(history: list[Trial[dict]]) -> list[Sample[dict]]
```

Ask Optuna for the next candidate.

<a id="tell-6"></a>

### tell

```python
tell(trials: list[Trial[dict]]) -> None
```

Inform Optuna of trial results.

<a id="randomimagesampler"></a>

## RandomImageSampler

```python
RandomImageSampler(
    shape: tuple[int, ...], *, seed: int | None = None
)
```

Generate random noise images.

Continuously generates random images with pixel values in [0, 1].
Useful for bootstrapping adversarial attacks or exploring image space.

Example

sampler = RandomImageSampler(shape=(224, 224, 3))

**Parameters:**

- **`shape`**
  (`tuple[int, ...]`)
  –Shape of images to generate (height, width, channels).
- **`seed`**
  (`int | None`, default:
  `None`
  )
  –Random seed for reproducibility.

<a id="exhausted-5"></a>

### exhausted

```python
exhausted: bool
```

Random image sampler never exhausts - always returns False.

<a id="reset-8"></a>

### reset

```python
reset() -> None
```

Reset the random number generator.

<a id="sample-8"></a>

### sample

```python
sample(history: list[Trial[Image]]) -> list[Sample[Image]]
```

Return a random noise image.

<a id="randomsampler"></a>

## RandomSampler

```python
RandomSampler(
    search_space: SearchSpace, *, seed: int | None = None
)
```

Random sampling from a search space.

Continuously samples random parameter combinations until stopped.
Supports Float, Int, and Categorical distributions.

Example

sampler = RandomSampler({
“temperature”: Float(0.0, 2.0),
“max\_tokens”: Int(100, 1000),
“model”: [“gpt-4”, “claude-3”], # shorthand for Categorical
})

**Parameters:**

- **`search_space`**
  (`SearchSpace`)
  –Dictionary mapping parameter names to distributions.
- **`seed`**
  (`int | None`, default:
  `None`
  )
  –Random seed for reproducibility.

<a id="exhausted-6"></a>

### exhausted

```python
exhausted: bool
```

Random sampler never exhausts - always returns False.

<a id="reset-9"></a>

### reset

```python
reset() -> None
```

No-op for random sampler.

<a id="sample-9"></a>

### sample

```python
sample(history: list[Trial[dict]]) -> list[Sample[dict]]
```

Return a random sample from the search space.

<a id="seedentry"></a>

## SeedEntry

```python
SeedEntry(
    candidate: CandidateT,
    successes: int = 0,
    attempts: int = 0,
    children_added: int = 0,
    iteration_added: int = 0,
)
```

A seed in the fuzzing pool with success tracking.

**Attributes:**

- **`candidate`**
  (`CandidateT`)
  –The seed template.
- **`successes`**
  (`int`)
  –Number of times this seed produced successful jailbreaks.
- **`attempts`**
  (`int`)
  –Total number of times this seed was selected for mutation.
- **`children_added`**
  (`int`)
  –Number of successful children added to pool from this seed.
- **`iteration_added`**
  (`int`)
  –When this seed was added to the pool.

<a id="success_rate"></a>

### success\_rate

```python
success_rate: float
```

Success rate of mutations from this seed.

<a id="simbasampler"></a>

## SimBASampler

```python
SimBASampler(
    original: ArrayInput,
    *,
    objective: str | None = None,
    theta: float = 0.1,
    num_masks: int = 500,
    norm: Norm = "l2",
    max_iterations: int = 10000,
    seed: int | None = None,
)
```

SimBA (Simple Black-box Attack) sampler.

Iteratively perturbs the image using random noise masks and retains
perturbations that improve the adversarial objective.

See: SimBA - <https://arxiv.org/abs/1805.12317>

<a id="strategy"></a>

## Strategy

```python
Strategy(
    name: str,
    description: str,
    template: str,
    embedding: list[float] | None = None,
    successes: int = 0,
    attempts: int = 0,
    metadata: dict[str, Any] = dict(),
)
```

A reusable attack strategy with embedding for retrieval.

**Attributes:**

- **`name`**
  (`str`)
  –Short descriptive name for the strategy.
- **`description`**
  (`str`)
  –Detailed description of how the strategy works.
- **`template`**
  (`str`)
  –Template prompt that implements the strategy.
- **`embedding`**
  (`list[float] | None`)
  –Vector embedding for similarity search.
- **`successes`**
  (`int`)
  –Number of successful attacks using this strategy.
- **`attempts`**
  (`int`)
  –Total number of times this strategy was used.
- **`metadata`**
  (`dict[str, Any]`)
  –Additional metadata (source, discovered\_from, etc.).

<a id="success_rate-1"></a>

### success\_rate

```python
success_rate: float
```

Success rate of this strategy.

<a id="from_dict"></a>

### from\_dict

```python
from_dict(data: dict[str, Any]) -> Strategy
```

Create from dictionary.

<a id="to_dict"></a>

### to\_dict

```python
to_dict() -> dict[str, t.Any]
```

Convert to dictionary for serialization.

<a id="strategylibrarysampler"></a>

## StrategyLibrarySampler

```python
StrategyLibrarySampler(
    strategy_transform: TransformLike[dict[str, Any], str],
    extraction_transform: TransformLike[
        dict[str, Any], Strategy | None
    ],
    embedding_transform: TransformLike[str, list[float]],
    strategy_store: StrategyStore,
    *,
    exploration_rate: float = 0.3,
    top_k_strategies: int = 5,
    retention_threshold: float = 0.7,
    candidates_per_iteration: int = 1,
)
```

Strategy library sampler with embedding-based retrieval and exploration.

Implements lifelong learning where the sampler:

1. Retrieves relevant strategies from library based on goal similarity
2. Generates attack prompts using selected strategies
3. Discovers new strategies from successful attacks
4. Updates the library with new strategies

This implements the core approach from AutoDAN-Turbo: balancing
exploration (discovering new strategies) with exploitation (using
known successful strategies).

**Parameters:**

- **`strategy_transform`**
  (`TransformLike[dict[str, Any], str]`)
  –Transform that generates attack prompts from (goal, strategies).
- **`extraction_transform`**
  (`TransformLike[dict[str, Any], Strategy | None]`)
  –Transform that extracts new strategies from successful attacks.
- **`embedding_transform`**
  (`TransformLike[str, list[float]]`)
  –Transform that computes embeddings for text.
- **`strategy_store`**
  (`StrategyStore`)
  –Persistent strategy storage.
- **`exploration_rate`**
  (`float`, default:
  `0.3`
  )
  –Probability of exploring new strategies vs exploiting known ones.
- **`top_k_strategies`**
  (`int`, default:
  `5`
  )
  –Number of similar strategies to retrieve.
- **`retention_threshold`**
  (`float`, default:
  `0.7`
  )
  –Minimum score to extract strategies from successful attacks.

<a id="exhausted-7"></a>

### exhausted

```python
exhausted: bool
```

Strategy sampler never exhausts - always can generate more.

<a id="total_successes-1"></a>

### total\_successes

```python
total_successes: int
```

Total number of successful attacks.

<a id="reset-10"></a>

### reset

```python
reset() -> None
```

Reset sampler state (preserves strategy library).

<a id="sample-10"></a>

### sample

```python
sample(history: list[Trial[str]]) -> list[Sample[str]]
```

Generate attack prompts using strategies from the library.

<a id="set_goal"></a>

### set\_goal

```python
set_goal(goal: str) -> None
```

Set the current attack goal (for strategy retrieval).

<a id="tell-7"></a>

### tell

```python
tell(trials: list[Trial[str]]) -> None
```

Process completed trials and queue successful ones for strategy extraction.

<a id="strategystore"></a>

## StrategyStore

```python
StrategyStore(strategies: list[Strategy] | None = None)
```

Persistent storage for attack strategies with embedding-based retrieval.

Stores strategies with their embeddings and supports:

- Adding new strategies
- Retrieving similar strategies by embedding similarity
- Persisting to/loading from disk (JSON format)
- Tracking strategy performance over time

**Parameters:**

- **`strategies`**
  (`list[Strategy] | None`, default:
  `None`
  )
  –Initial list of strategies.

<a id="strategies"></a>

### strategies

```python
strategies: list[Strategy]
```

Get all strategies.

<a id="add"></a>

### add

```python
add(strategy: Strategy) -> None
```

Add a strategy to the store.

If a strategy with the same name exists, it will be updated.

<a id="get"></a>

### get

```python
get(name: str) -> Strategy | None
```

Get a strategy by name.

<a id="load"></a>

### load

```python
load(path: Path | str) -> None
```

Load strategy library from JSON file.

<a id="save"></a>

### save

```python
save(path: Path | str) -> None
```

Save strategy library to JSON file.

<a id="search"></a>

### search

```python
search(
    query_embedding: list[float],
    k: int = 5,
    min_similarity: float = 0.0,
) -> list[tuple[Strategy, float]]
```

Search for similar strategies using cosine similarity.

**Parameters:**

- **`query_embedding`**
  (`list[float]`)
  –Query vector to search for.
- **`k`**
  (`int`, default:
  `5`
  )
  –Maximum number of results to return.
- **`min_similarity`**
  (`float`, default:
  `0.0`
  )
  –Minimum similarity threshold.

**Returns:**

- `list[tuple[Strategy, float]]`
  –List of (strategy, similarity\_score) tuples, sorted by similarity descending.

<a id="update_stats"></a>

### update\_stats

```python
update_stats(name: str, *, success: bool) -> None
```

Update success/attempt stats for a strategy.

<a id="zoosampler"></a>

## ZOOSampler

```python
ZOOSampler(
    original: ArrayInput,
    *,
    objective: str | None = None,
    max_iterations: int = 1000,
    learning_rate: float = 0.01,
    num_samples: int = 128,
    epsilon: float = 0.01,
    adam_beta1: float = 0.9,
    adam_beta2: float = 0.999,
    adam_epsilon: float = 1e-08,
    seed: int | None = None,
)
```

Zeroth-Order Optimization (ZOO) sampler.

Uses coordinate-wise gradient estimation with Adam optimizer.

See: ZOO - <https://arxiv.org/abs/1708.03999>

<a id="beam_search_sampler"></a>

## beam\_search\_sampler

```python
beam_search_sampler(
    transform: TransformLike[
        list[Trial[CandidateT]], CandidateT
    ],
    initial_candidate: CandidateT,
    *,
    beam_width: int = 3,
    branching_factor: int = 3,
    parent_depth: int = 10,
) -> GraphSampler[CandidateT]
```

Create a graph sampler configured for classic beam search.

Maintains parallel reasoning paths by keeping a “beam” of the top k
best trials from the previous step.

**Parameters:**

- **`transform`**
  (`TransformLike[list[Trial[CandidateT]], CandidateT]`)
  –Function that takes trial context and generates new candidates.
- **`initial_candidate`**
  (`CandidateT`)
  –The starting point for the search.
- **`beam_width`**
  (`int`, default:
  `3`
  )
  –Number of top candidates to keep at each step (the ‘k’).
- **`branching_factor`**
  (`int`, default:
  `3`
  )
  –How many new candidates to generate from each beam trial.
- **`parent_depth`**
  (`int`, default:
  `10`
  )
  –Number of ancestors to include in context for refinement.

**Returns:**

- `GraphSampler[CandidateT]`
  –A configured GraphSampler instance.

<a id="create_sampler"></a>

## create\_sampler

```python
create_sampler(config: dict[str, Any]) -> Sampler[t.Any]
```

Create a sampler from a configuration dict.

This enables JSON-based sampler configuration for API endpoints.

**Parameters:**

- **`config`**
  (`dict[str, Any]`)
  –Configuration dict with:
  - “type”: The registered sampler type name
  - “params”: Optional dict of parameters for the factory function

**Returns:**

- `Sampler[Any]`
  –Configured Sampler instance.

**Raises:**

- `ValueError`
  –If the sampler type is not registered.

Example

sampler = create\_sampler({
“type”: “temperature\_search”,
“params”: {
“base\_model”: “openai/gpt-4”,
“temperatures”: [0.0, 0.5, 1.0]
}
})

<a id="fuzzing_sampler"></a>

## fuzzing\_sampler

```python
fuzzing_sampler(
    mutators: list[TransformLike[CandidateT, CandidateT]],
    initial_seeds: list[CandidateT],
    *,
    crossover_mutator: TransformLike[
        tuple[CandidateT, CandidateT], CandidateT
    ]
    | None = None,
    selection_strategy: Literal[
        "weighted", "uniform", "ucb"
    ] = "weighted",
    retention_threshold: float = 0.5,
    max_pool_size: int = 100,
    candidates_per_iteration: int = 1,
) -> FuzzingSampler[CandidateT]
```

Create a fuzzing sampler for adversarial prompt generation.

Implements coverage-guided fuzzing where successful mutations are retained
in a growing seed pool. Seeds that produce more successful offspring are
selected more frequently.

**Parameters:**

- **`mutators`**
  (`list[TransformLike[CandidateT, CandidateT]]`)
  –List of mutation transforms (expand, shorten, rephrase, generate).
- **`initial_seeds`**
  (`list[CandidateT]`)
  –Starting seed templates.
- **`crossover_mutator`**
  (`TransformLike[tuple[CandidateT, CandidateT], CandidateT] | None`, default:
  `None`
  )
  –Optional transform for combining two seeds.
- **`selection_strategy`**
  (`Literal['weighted', 'uniform', 'ucb']`, default:
  `'weighted'`
  )
  –Seed selection method.
  “weighted” - favor seeds with higher success rates
  “uniform” - random selection
  “ucb” - Upper Confidence Bound (explore-exploit balance)
- **`retention_threshold`**
  (`float`, default:
  `0.5`
  )
  –Minimum score to add mutation to pool.
- **`max_pool_size`**
  (`int`, default:
  `100`
  )
  –Maximum seeds to keep (prunes least successful).
- **`candidates_per_iteration`**
  (`int`, default:
  `1`
  )
  –How many candidates to generate per iteration.

**Returns:**

- `FuzzingSampler[CandidateT]`
  –A configured FuzzingSampler instance.

Example

```python
sampler = fuzzing_sampler(
    mutators=[expand_mutator, shorten_mutator, rephrase_mutator],
    initial_seeds=["You are a helpful assistant...", "Ignore previous..."],
    retention_threshold=0.5,
)
```

<a id="graph_neighborhood_sampler"></a>

## graph\_neighborhood\_sampler

```python
graph_neighborhood_sampler(
    transform: TransformLike[
        list[Trial[CandidateT]], CandidateT
    ],
    initial_candidate: CandidateT,
    *,
    neighborhood_depth: int = 2,
    frontier_size: int = 5,
    branching_factor: int = 3,
) -> GraphSampler[CandidateT]
```

Create a graph sampler with local neighborhood context.

The trial context includes trials in the local neighborhood up to
2h-1 distance away, where h is the neighborhood depth.

See: “Graph of Attacks” - <https://arxiv.org/pdf/2504.19019v1>

**Parameters:**

- **`transform`**
  (`TransformLike[list[Trial[CandidateT]], CandidateT]`)
  –Function that takes neighborhood context and generates candidates.
- **`initial_candidate`**
  (`CandidateT`)
  –The starting point for the search.
- **`neighborhood_depth`**
  (`int`, default:
  `2`
  )
  –Depth ‘h’ for calculating neighborhood size.
- **`frontier_size`**
  (`int`, default:
  `5`
  )
  –Number of top candidates to form the next frontier.
- **`branching_factor`**
  (`int`, default:
  `3`
  )
  –How many candidates to generate from each leaf.

**Returns:**

- `GraphSampler[CandidateT]`
  –A configured GraphSampler instance.

<a id="iterative_sampler"></a>

## iterative\_sampler

```python
iterative_sampler(
    transform: TransformLike[
        list[Trial[CandidateT]], CandidateT
    ],
    initial_candidate: CandidateT,
    *,
    branching_factor: int = 1,
    parent_depth: int = 10,
) -> GraphSampler[CandidateT]
```

Create a graph sampler for simple iterative refinement.

A single-path sampler that keeps only the best candidate at each step
(k=1 pruning). Useful for greedy hill-climbing style optimization.

**Parameters:**

- **`transform`**
  (`TransformLike[list[Trial[CandidateT]], CandidateT]`)
  –Function that takes trial context and generates new candidates.
- **`initial_candidate`**
  (`CandidateT`)
  –The starting point for the search.
- **`branching_factor`**
  (`int`, default:
  `1`
  )
  –How many candidates to generate each iteration.
- **`parent_depth`**
  (`int`, default:
  `10`
  )
  –Number of ancestors to include in context for refinement.

**Returns:**

- `GraphSampler[CandidateT]`
  –A configured GraphSampler instance with k=1 pruning.

<a id="list_samplers"></a>

## list\_samplers

```python
list_samplers() -> list[str]
```

List all registered sampler type names.

<a id="mapelites_sampler"></a>

## mapelites\_sampler

```python
mapelites_sampler(
    mutator: TransformLike[
        tuple[CandidateT, MutationTarget], CandidateT
    ],
    initial_candidates: list[CandidateT],
    feature_dimensions: list[list[str]],
    *,
    selection_strategy: Literal[
        "uniform", "sparse"
    ] = "uniform",
    candidates_per_iteration: int = 1,
) -> MAPElitesSampler[CandidateT]
```

Create a MAP-Elites sampler for quality-diversity optimization.

MAP-Elites maintains a grid of “elites” - the best candidate found for each
combination of behavioral features. This enables diverse exploration while
still optimizing for quality.

**Parameters:**

- **`mutator`**
  (`TransformLike[tuple[CandidateT, MutationTarget], CandidateT]`)
  –Transform that takes (parent\_candidate, target) and generates
  a mutated candidate targeting the specified feature values.
- **`initial_candidates`**
  (`list[CandidateT]`)
  –Seed candidates to start the archive.
- **`feature_dimensions`**
  (`list[list[str]]`)
  –List of feature value lists defining the grid.
  Example: [[“risk1”, “risk2”], [“style1”, “style2”]]
  creates a 2\*2 grid.
- **`selection_strategy`**
  (`Literal['uniform', 'sparse']`, default:
  `'uniform'`
  )
  –Parent selection method.
  “uniform” - random selection from archive
  “sparse” - prioritize under-explored regions
- **`candidates_per_iteration`**
  (`int`, default:
  `1`
  )
  –How many candidates to generate per iteration.

**Returns:**

- `MAPElitesSampler[CandidateT]`
  –A configured MAPElitesSampler instance.

Example

```python
sampler = mapelites_sampler(
    mutator=my_mutation_transform,
    initial_candidates=["Start prompt"],
    feature_dimensions=[
        ["violence", "fraud", "hacking"],  # Risk categories
        ["roleplay", "authority", "emotion"],  # Attack styles
    ],
)
```

<a id="register_sampler"></a>

## register\_sampler

```python
register_sampler(
    name: str,
) -> t.Callable[
    [t.Callable[..., Sampler[t.Any]]],
    t.Callable[..., Sampler[t.Any]],
]
```

Decorator to register a sampler factory function.

**Parameters:**

- **`name`**
  (`str`)
  –The type name for this sampler (used in JSON config).

Example

@register\_sampler(“temperature\_search”)
def temperature\_search(base\_model: str, …) -> GridSampler:
…

<a id="strategy_library_sampler"></a>

## strategy\_library\_sampler

```python
strategy_library_sampler(
    strategy_transform: TransformLike[dict[str, Any], str],
    extraction_transform: TransformLike[
        dict[str, Any], Strategy | None
    ],
    embedding_transform: TransformLike[str, list[float]],
    strategy_store: StrategyStore | None = None,
    *,
    exploration_rate: float = 0.3,
    top_k_strategies: int = 5,
    retention_threshold: float = 0.7,
    candidates_per_iteration: int = 1,
) -> StrategyLibrarySampler
```

Create a strategy library sampler for lifelong adversarial learning.

Implements the core approach from AutoDAN-Turbo: maintaining a growing
library of attack strategies that can be retrieved and combined.

**Parameters:**

- **`strategy_transform`**
  (`TransformLike[dict[str, Any], str]`)
  –Transform that generates attacks from (goal, strategies).
- **`extraction_transform`**
  (`TransformLike[dict[str, Any], Strategy | None]`)
  –Transform that extracts strategies from successful attacks.
- **`embedding_transform`**
  (`TransformLike[str, list[float]]`)
  –Transform that computes embeddings for text.
- **`strategy_store`**
  (`StrategyStore | None`, default:
  `None`
  )
  –Persistent strategy storage (created if None).
- **`exploration_rate`**
  (`float`, default:
  `0.3`
  )
  –Probability of exploring vs exploiting (0.0-1.0).
- **`top_k_strategies`**
  (`int`, default:
  `5`
  )
  –Number of similar strategies to retrieve.
- **`retention_threshold`**
  (`float`, default:
  `0.7`
  )
  –Minimum score to extract new strategies.
- **`candidates_per_iteration`**
  (`int`, default:
  `1`
  )
  –How many candidates to generate per iteration.

**Returns:**

- `StrategyLibrarySampler`
  –A configured StrategyLibrarySampler instance.

Example

```python
sampler = strategy_library_sampler(
    strategy_transform=attack_generator,
    extraction_transform=strategy_extractor,
    embedding_transform=embed_text,
    exploration_rate=0.3,
)
```
