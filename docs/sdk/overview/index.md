# SDK

Source: [https://docs.dreadnode.io/sdk/overview/](https://docs.dreadnode.io/sdk/overview/)

<a id="_top"></a>

> The Dreadnode Python SDK — install, configure, and the module layout every reference page assumes.

The `dreadnode` package is the Python surface for everything the platform does: agents, datasets, evaluations, scorers, optimization, training, tracing, and capability authoring. Every reference page in this section is auto-generated from the SDK source, so signatures and docstrings track the code.

```python
import dreadnode as dn


dn.configure(
    server="https://app.dreadnode.io",
    api_key="dn_...",
    organization="acme",
    workspace="research",
)
```

For account setup and installation, see [Getting Started](../../getting-started/overview/index.md) and [Authentication](../../getting-started/authentication/index.md). This page covers the shape of the SDK itself — modules, idioms, and the conventions each reference page assumes.

<a id="the-module-map"></a>

## The module map

The SDK splits into one module per concern. Each row points at the reference page for that module.

| Module | What it gives you |
| --- | --- |
| [`dreadnode`](../main/index.md) | Top-level API: `configure`, `task`, `run`, `log_*`, types, meta annotations |
| [`dreadnode.agents`](../agents/index.md) | `Agent`, `Tool`, `Toolset`, reactions, hooks, stopping conditions, MCP |
| [`dreadnode.airt`](../airt/index.md) | Prebuilt attack studies for AI red teaming |
| [`dreadnode.capabilities`](../capabilities/index.md) | `Capability`, `Worker`, loader, sync client, manifest types |
| [`dreadnode.datasets`](../datasets/index.md) | `Dataset`, `LocalDataset`, `load_dataset` |
| [`dreadnode.evaluations`](../evaluations/index.md) | `Evaluation`, sample events, the `@evaluation` decorator |
| [`dreadnode.generators`](../generators/index.md) | `Chat`, `Message`, `Generator` (LiteLLM, HTTP, vLLM, Transformers) |
| [`dreadnode.models`](../models/index.md) | `Model`, `LocalModel`, `load_model` |
| [`dreadnode.optimization`](../optimization/index.md) | `Optimization`, backends, agent adapter, events |
| [`dreadnode.samplers`](../samplers/index.md) | Sampling strategies for studies (Random, Grid, MAP-Elites, ZOO, Optuna…) |
| [`dreadnode.scorers`](../scorers/index.md) | 100+ reusable scoring functions (safety, bias, format, security) |
| [`dreadnode.storage`](../storage/index.md) | S3 / GCS / Azure / MinIO credentials, session store |
| [`dreadnode.tools`](../tools/index.md) | Standard agent tools: `bash`, `python`, `read`, `write`, `fetch`, `grep`… |
| [`dreadnode.tracing`](../tracing/index.md) | `Span`, `TaskSpan`, `study_span`, `trial_span`, OTLP exporters |
| [`dreadnode.training`](../training/index.md) | Trainers (SFT, DPO, PPO) for Ray, Anyscale, Azure ML, Prime Intellect |
| [`dreadnode.transforms`](../transforms/index.md) | 35+ transform families for prompt rewriting and attack construction |

Most real code starts on `dreadnode.*` directly — `dn.task`, `dn.log_metric`, `dn.Agent` — and only reaches into submodules when you need something specific like `dn.scorers.exact_match` or `dn.transforms.cipher`.

<a id="idioms"></a>

## Idioms

<a id="dn-is-the-default-instance"></a>

### `dn.*` is the default instance

Every top-level function on `dreadnode` is bound to a lazily-created `Dreadnode` instance. `dn.configure(...)`, `dn.run(...)`, and `dn.log_metric(...)` all operate on the same default. Construct your own `Dreadnode(...)` only when you need multiple isolated configurations in the same process.

<a id="decorate-functions-to-track-them"></a>

### Decorate functions to track them

Tasks, evaluations, and scorers are created by decorating a plain async function. The decorated object remembers the function and can be composed, executed, or logged without further setup.

```python
import dreadnode as dn


@dn.task
async def triage(alert: str) -> str:
    # Your logic here.
    return classify(alert)


@dn.scorer
async def is_high_priority(output: str) -> float:
    return 1.0 if output == "urgent" else 0.0


result = await triage("Unusual login from new IP")
```

<a id="runs-group-tasks-spans-group-anything"></a>

### Runs group tasks; spans group anything

Wrap related work in `dn.run(...)` to give it a project, tags, and a top-level trace. Inside a run, every `@dn.task` call creates a nested `TaskSpan`. Use `dn.span(...)` when you want a labeled section of trace without the task decorator overhead.

```python
with dn.run("triage-batch", project="soc", tags=["prod"]):
    for alert in alerts:
        await triage(alert)
```

<a id="async-where-it-counts"></a>

### Async where it counts

Task execution, agent runs, and evaluations are all `async`. `dn.configure(...)` and the `dn.run(...)` context manager are sync, so the common shape is a sync `with` block around `await` calls. Wrap scripts in `asyncio.run(main())` at the top; notebooks and agent loops can `await` directly.

<a id="load-and-publish-artifacts"></a>

## Load and publish artifacts

The SDK can pull published datasets, models, capabilities, and environments into local storage, and can publish new ones back to the registry.

| Goal | API |
| --- | --- |
| Pull a published package locally | `dn.pull_package(["dataset://org/name:version"])` |
| Load a pulled package | `dn.load_package("dataset://org/name@version")` |
| Load a local capability directory | `dn.load_capability("./capabilities/recon-kit")` |
| Publish a capability | `dn.push_capability("./capabilities/recon-kit", publish=True)` |
| Publish a dataset, model, or environment | `dn.push_dataset(...)`, `dn.push_model(...)`, `dn.push_environment(...)` |
| List locally-cached or remote packages | `dn.list_registry("capabilities")` (or `"datasets"`, `"models"`, `"environments"`) |

Reference formats differ slightly: `pull_package` takes OCI-style `scheme://org/name:version`, while `load_package` takes `scheme://org/name@version`. Pin versions in benchmarks and training jobs — a moving `latest` makes runs hard to reproduce.

For the full narrative on each artifact type — manifest shape, publishing lifecycle, catalog browsing, and loading patterns — see [Datasets](../../datasets/overview/index.md), [Models](../../models/overview/index.md), [Capabilities](../../capabilities/overview/index.md), and [Tasks](../../evaluations/tasks/index.md) (“environments” in the SDK).

<a id="sdk-vs-cli"></a>

## SDK vs CLI

The SDK and CLI are complementary. Reach for the SDK when your workflow belongs in code — agent definitions, evaluations, custom scorers, training loops, CI jobs. Reach for the [CLI](../../cli/overview/index.md) for login, profile switching, registry operations, and quick platform inspection from a shell.

A typical loop is “build and test in Python, publish with the CLI, pin the published version in the next SDK run.”

<a id="examples"></a>

## Examples

Runnable scripts and notebooks ship in the SDK repo:

- Scripts: `packages/sdk/examples/scripts/` — run from `packages/sdk` with `uv run python examples/scripts/<name>.py`
- Notebooks: `packages/sdk/examples/notebooks/`

Good entry points: `agent_with_tools.py`, `evaluation_with_scorers.py`, `optimization_study.py`, and `airt_pair.py`.

<a id="common-confusion-points"></a>

## Common confusion points

- **Top-level re-exports duplicate domain pages.** `dn.Task`, `dn.Scorer`, `dn.Agent`, etc. render on [`dreadnode`](../main/index.md) *and* on the domain page. They’re the same class, just reached through different paths.
- **Capabilities are loaded, not `load_package`’d.** Use `dn.load_capability("./path")` for local directories and `dn pull` + `dn install` from the CLI for published bundles.
- **“Environments” in the SDK are “tasks” everywhere else.** `dn.push_environment(...)` publishes what the app and CLI call a task; the registry URI is `environment://org/name:version`.
- **`ApiClient` is the escape hatch.** When an endpoint doesn’t have a first-class SDK wrapper — billing, device-code login, hosted job submission, raw world control — drop to `from dreadnode.app.api.client import ApiClient`.
- **Tracing needs a run or span.** Calling `dn.log_metric(...)` outside of `dn.run(...)`, a `@dn.task`, or `dn.span(...)` warns and no-ops.
