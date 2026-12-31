import importlib
import typing as t

__all__ = [
    "AnyTool",
    "BaseTrainer",
    "Environment",
    "EnvironmentContext",
    "FunctionCall",
    "FunctionDefinition",
    "SFTConfig",
    "SFTTrainer",
    "TaskEnvironment",
    "Tool",
    "ToolCall",
    "ToolDefinition",
    "ToolMode",
    "Toolset",
    "TrainingCallback",
    "TrainingConfig",
    "TrainingState",
    "Transform",
    "TransformCallable",
    "TransformLike",
    "TransformWarning",
    "TransformsLike",
    "current_task_environment",
    "discover_tools_on_obj",
    "render_task_instruction",
    "tool",
    "tool_method",
]

__lazy_components__: dict[str, str] = {
    "Environment": "autohunt.core.environment",
    "EnvironmentContext": "autohunt.core.environment",
    "TaskEnvironment": "autohunt.core.environment",
    "current_task_environment": "autohunt.core.environment",
    "render_task_instruction": "autohunt.core.templating",
    "FunctionCall": "autohunt.agents.tools.base",
    "FunctionDefinition": "autohunt.agents.tools.base",
    "Tool": "autohunt.agents.tools.base",
    "ToolCall": "autohunt.agents.tools.base",
    "ToolDefinition": "autohunt.agents.tools.base",
    "ToolMode": "autohunt.agents.tools.base",
    "Toolset": "autohunt.agents.tools.base",
    "discover_tools_on_obj": "autohunt.agents.tools.base",
    "tool": "autohunt.agents.tools.base",
    "tool_method": "autohunt.agents.tools.base",
    "Transform": "autohunt.core.transforms",
    "TransformCallable": "autohunt.core.transforms",
    "TransformLike": "autohunt.core.transforms",
    "TransformsLike": "autohunt.core.transforms",
    "TransformWarning": "autohunt.core.transforms",
}

__lazy_training__: set[str] = {
    "BaseTrainer",
    "SFTConfig",
    "SFTTrainer",
    "TrainingCallback",
    "TrainingConfig",
    "TrainingState",
}


def __getattr__(name: str) -> t.Any:
    if name in __lazy_components__:
        module = importlib.import_module(__lazy_components__[name])
        value = getattr(module, name)
        globals()[name] = value
        return value

    if name in __lazy_training__:
        if name in ("SFTConfig", "SFTTrainer"):
            from autohunt.training import SFTConfig, SFTTrainer

            return SFTConfig if name == "SFTConfig" else SFTTrainer
        from autohunt.training.base import (
            BaseTrainer,
            TrainingCallback,
            TrainingConfig,
            TrainingState,
        )

        return {
            "BaseTrainer": BaseTrainer,
            "TrainingCallback": TrainingCallback,
            "TrainingConfig": TrainingConfig,
            "TrainingState": TrainingState,
        }[name]

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
