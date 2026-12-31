"""Built-in samplers for optimization studies."""

import importlib
import typing as t

from autohunt.samplers.boundary import BoundarySampler
from autohunt.samplers.fuzzing import (
    FuzzingSampler,
    SeedEntry,
    fuzzing_sampler,
)
from autohunt.samplers.graph import (
    GraphSampler,
    beam_search_sampler,
    graph_neighborhood_sampler,
    iterative_sampler,
)
from autohunt.samplers.grid import GridSampler
from autohunt.samplers.image import (
    HopSkipJumpSampler,
    ImageSampler,
    NESSampler,
    SimBASampler,
    ZOOSampler,
)
from autohunt.samplers.mapelites import (
    ArchiveCell,
    MAPElitesSampler,
    MutationTarget,
    mapelites_sampler,
)
from autohunt.samplers.random import RandomImageSampler, RandomSampler
from autohunt.samplers.registry import (
    SAMPLER_REGISTRY,
    create_sampler,
    list_samplers,
    register_sampler,
)
from autohunt.samplers.strategy import (
    Strategy,
    StrategyLibrarySampler,
    StrategyStore,
    strategy_library_sampler,
)

if t.TYPE_CHECKING:
    from autohunt.samplers.optuna import OptunaSampler

__all__ = [
    "SAMPLER_REGISTRY",
    "ArchiveCell",
    "BoundarySampler",
    "FuzzingSampler",
    "GraphSampler",
    "GridSampler",
    "HopSkipJumpSampler",
    "ImageSampler",
    "MAPElitesSampler",
    "MutationTarget",
    "NESSampler",
    "OptunaSampler",
    "RandomImageSampler",
    "RandomSampler",
    "SeedEntry",
    "SimBASampler",
    "Strategy",
    "StrategyLibrarySampler",
    "StrategyStore",
    "ZOOSampler",
    "beam_search_sampler",
    "create_sampler",
    "fuzzing_sampler",
    "graph_neighborhood_sampler",
    "iterative_sampler",
    "list_samplers",
    "mapelites_sampler",
    "register_sampler",
    "strategy_library_sampler",
]


def __getattr__(name: str) -> t.Any:
    if name == "OptunaSampler":
        component = importlib.import_module("autohunt.samplers.optuna").OptunaSampler
        globals()[name] = component
        return component
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
