from ._compat import bootstrap as _bootstrap

_bootstrap()

import importlib
import typing as t

from loguru import logger

# First so the startup anchor lands before the rest of the import chain.
from autohunt.core import startup_clock as _startup_clock  # noqa: F401
from autohunt.version import VERSION

if t.TYPE_CHECKING:
    from autohunt.agents import Agent
    from autohunt.app.main import DEFAULT_INSTANCE, AutoHunt
    from autohunt.core import log as logging
    from autohunt.core import meta
    from autohunt.core.log import configure_logging, configure_server_logging
    from autohunt.core.meta import (
        AgentInput,
        AgentOutput,
        AgentParam,
        Config,
        CurrentRun,
        CurrentTask,
        CurrentTrial,
        DatasetField,
        EnvVar,
        EvalInput,
        EvalOutput,
        EvalParam,
        ParentTask,
        StudyInput,
        StudyOutput,
        StudyParam,
        TaskInput,
        TaskOutput,
        TrialCandidate,
        TrialOutput,
        TrialScore,
    )
    from autohunt.core.metric import Metric, MetricSeries
    from autohunt.core.object import Object
    from autohunt.core.scorer import Scorer
    from autohunt.core.task import Task
    from autohunt.core.transforms import Transform
    from autohunt.core.types import Audio, Code, Image, Markdown, Object3D, Table, Text, Video
    from autohunt.datasets.dataset import Dataset
    from autohunt.evaluations import Evaluation
    from autohunt.optimization import (
        AutoHuntAgentAdapter,
        Optimization,
        OptimizationConfig,
        OptimizationResult,
    )
    from autohunt.tracing import convert
    from autohunt.tracing.exporters import TraceBackend
    from autohunt.tracing.span import Span, TaskSpan
    from autohunt.tracing.spans import (
        study_span,
        trial_span,
    )


def get_default_instance() -> "AutoHunt":
    """Get the default AutoHunt instance (lazy import to avoid circular dependency)."""
    from autohunt.app.main import DEFAULT_INSTANCE

    return DEFAULT_INSTANCE


def _get_default_instance() -> "AutoHunt":
    """Internal lazy getter for DEFAULT_INSTANCE."""
    from autohunt.app.main import DEFAULT_INSTANCE

    return DEFAULT_INSTANCE


logger.disable("autohunt")

__version__ = VERSION

__all__ = [
    "DEFAULT_INSTANCE",
    "Agent",
    "AgentInput",
    "AgentOutput",
    "AgentParam",
    "Audio",
    "Code",
    "Config",
    "CurrentRun",
    "CurrentTask",
    "CurrentTrial",
    "Dataset",
    "DatasetField",
    "AutoHunt",
    "AutoHuntAgentAdapter",
    "EnvVar",
    "EvalInput",
    "EvalOutput",
    "EvalParam",
    "Evaluation",
    "Image",
    "Markdown",
    "Metric",
    "MetricSeries",
    "Object",
    "Object3D",
    "Optimization",
    "OptimizationConfig",
    "OptimizationResult",
    "ParentTask",
    "Scorer",
    "Span",
    "StudyInput",
    "StudyOutput",
    "StudyParam",
    "Table",
    "Task",
    "TaskInput",
    "TaskOutput",
    "TaskSpan",
    "Text",
    "TraceBackend",
    "Transform",
    "TrialCandidate",
    "TrialOutput",
    "TrialScore",
    "Video",
    "__version__",
    "airt",
    "configure",
    "configure_logging",
    "configure_server_logging",
    "convert",
    "evaluation",
    "get_current_run",
    "get_current_task",
    "get_default_instance",
    "link_objects",
    "load_dataset",
    "load_model",
    "load_package",
    "log_artifact",
    "log_input",
    "log_inputs",
    "log_metric",
    "log_metrics",
    "log_output",
    "log_outputs",
    "log_param",
    "log_params",
    "log_sample",
    "log_samples",
    "logging",
    "meta",
    "optimize_anything",
    "push_capability",
    "push_dataset",
    "push_environment",
    "push_hf_dataset",
    "push_model",
    "push_update",
    "run",
    "scorer",
    "scorers",
    "shutdown",
    "span",
    "study",
    "study_span",
    "tag",
    "task",
    "task_and_run",
    "task_env",
    "task_span",
    "tool",
    "tool_method",
    "train",
    "training",
    "transforms",
    "trial_span",
]

__lazy_submodules__: list[str] = ["scorers", "agents", "airt", "eval", "transforms", "training"]

# Lazy module imports - these return the entire module
__lazy_modules__: dict[str, str] = {
    "convert": "autohunt.tracing.convert",
    "logging": "autohunt.core.log",
    "meta": "autohunt.core.meta",
}

__lazy_components__: dict[str, str] = {
    # Types
    "Audio": "autohunt.core.types",
    "Image": "autohunt.core.types",
    "Table": "autohunt.core.types",
    "Video": "autohunt.core.types",
    "Code": "autohunt.core.types",
    "Markdown": "autohunt.core.types",
    "Object3D": "autohunt.core.types",
    "Text": "autohunt.core.types",
    # Core classes
    "Agent": "autohunt.agents",
    "Dataset": "autohunt.datasets.dataset",
    "AutoHunt": "autohunt.app.main",
    "DEFAULT_INSTANCE": "autohunt.app.main",
    "Evaluation": "autohunt.evaluations",
    "Metric": "autohunt.core.metric",
    "MetricSeries": "autohunt.core.metric",
    "Object": "autohunt.core.object",
    "AutoHuntAgentAdapter": "autohunt.optimization",
    "Optimization": "autohunt.optimization",
    "OptimizationConfig": "autohunt.optimization",
    "OptimizationResult": "autohunt.optimization",
    "Scorer": "autohunt.core.scorer",
    "Span": "autohunt.tracing.span",
    "Task": "autohunt.core.task",
    "TaskSpan": "autohunt.tracing.span",
    "TraceBackend": "autohunt.tracing.exporters",
    "Transform": "autohunt.core.transforms",
    # Meta/annotations
    "AgentInput": "autohunt.core.meta",
    "AgentOutput": "autohunt.core.meta",
    "AgentParam": "autohunt.core.meta",
    "Config": "autohunt.core.meta",
    "CurrentRun": "autohunt.core.meta",
    "CurrentTask": "autohunt.core.meta",
    "CurrentTrial": "autohunt.core.meta",
    "DatasetField": "autohunt.core.meta",
    "EnvVar": "autohunt.core.meta",
    "EvalInput": "autohunt.core.meta",
    "EvalOutput": "autohunt.core.meta",
    "EvalParam": "autohunt.core.meta",
    "ParentTask": "autohunt.core.meta",
    "StudyInput": "autohunt.core.meta",
    "StudyOutput": "autohunt.core.meta",
    "StudyParam": "autohunt.core.meta",
    "TaskInput": "autohunt.core.meta",
    "TaskOutput": "autohunt.core.meta",
    "TrialCandidate": "autohunt.core.meta",
    "TrialOutput": "autohunt.core.meta",
    "TrialScore": "autohunt.core.meta",
    # Span factories
    "study_span": "autohunt.tracing.spans",
    "trial_span": "autohunt.tracing.spans",
    # Tools
    "tool": "autohunt.core.tools",
    "tool_method": "autohunt.core.tools",
    # Functions from modules
    "configure_logging": "autohunt.core.log",
    "configure_server_logging": "autohunt.core.log",
}

# AutoHunt instance method/property aliases - these use lazy getters
__instance_methods__: list[str] = [
    "configure",
    "shutdown",
    "serve",
    "storage",
    "change_workspace",
    "list_workspaces",
    "list_registry",
    "span",
    "task",
    "task_span",
    "run",
    "task_and_run",
    "task_env",
    "scorer",
    "evaluation",
    "optimize_anything",
    "study",
    "push_update",
    "tag",
    "log_metric",
    "log_metrics",
    "log_param",
    "log_params",
    "log_input",
    "log_inputs",
    "log_output",
    "log_outputs",
    "log_sample",
    "log_samples",
    "link_objects",
    "log_artifact",
    "get_current_run",
    "get_current_task",
    "train",
    "load_package",
    "load_dataset",
    "load_model",
    "load_capability",
    "push_capability",
    "push_dataset",
    "push_environment",
    "push_hf_dataset",
    "push_model",
]

# Aliases with different names
__instance_aliases__: dict[str, str] = {
    "push_repo": "push_package",
    "pull_repo": "pull_package",
    "build_repo": "build_package",
    "push_package": "push_package",
    "pull_package": "pull_package",
    "build_package": "build_package",
}


def __getattr__(name: str) -> t.Any:
    from ._compat import canonical_attribute_name

    canonical_name = canonical_attribute_name(name)
    if canonical_name != name:
        return __getattr__(canonical_name)
    # Lazy submodules
    if name in __lazy_submodules__:
        module = importlib.import_module(f".{name}", __name__)
        globals()[name] = module
        return module

    # Lazy module imports (return entire module)
    if name in __lazy_modules__:
        module_path = __lazy_modules__[name]
        module = importlib.import_module(module_path)
        globals()[name] = module
        return module

    # Lazy components (return specific attribute from module)
    if name in __lazy_components__:
        module_name = __lazy_components__[name]
        module = importlib.import_module(module_name)
        component = getattr(module, name)
        globals()[name] = component
        return component

    # Instance methods (delegate to DEFAULT_INSTANCE)
    if name in __instance_methods__:
        return getattr(_get_default_instance(), name)

    # Instance method aliases
    if name in __instance_aliases__:
        method_name = __instance_aliases__[name]
        return getattr(_get_default_instance(), method_name)

    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
