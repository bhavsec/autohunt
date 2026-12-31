import importlib
import typing as t

if t.TYPE_CHECKING:
    from autohunt.agents.tools import Tool, Toolset
    from autohunt.tools.apply_patch import apply_patch
    from autohunt.tools.autohunt_cli import autohunt_cli
    from autohunt.tools.editing import delete_lines, edit_file, insert_lines, multiedit
    from autohunt.tools.execute import bash, python
    from autohunt.tools.fetch import fetch
    from autohunt.tools.glob import glob
    from autohunt.tools.grep import grep
    from autohunt.tools.interaction import UserCancelled, ask_user, confirm
    from autohunt.tools.ls import ls
    from autohunt.tools.memory import Memory
    from autohunt.tools.project_memory import ProjectMemory
    from autohunt.tools.read import read
    from autohunt.tools.report import report
    from autohunt.tools.report_items import ItemReads, link_items, report_item, update_item
    from autohunt.tools.submission import Submission
    from autohunt.tools.think import think
    from autohunt.tools.todo import todo
    from autohunt.tools.web_extract import web_extract
    from autohunt.tools.web_search import web_search
    from autohunt.tools.write import write

# Lazy attribute access via __getattr__ — submodules are loaded on demand
# to avoid circular imports. Each public name maps to a submodule that
# defines an attribute of the same name.

__all__ = [
    "ItemReads",
    "Memory",
    "ProjectMemory",
    "Submission",
    "UserCancelled",
    "apply_patch",
    "ask_user",
    "bash",
    "confirm",
    "delete_lines",
    "autohunt_cli",
    "edit_file",
    "fetch",
    "glob",
    "grep",
    "insert_lines",
    "link_items",
    "ls",
    "multiedit",
    "python",
    "read",
    "report",
    "report_item",
    "think",
    "todo",
    "update_item",
    "web_extract",
    "web_search",
    "write",
]

# Names whose submodule has a different filename than the public attribute.
_SUBMODULE_OVERRIDES: dict[str, str] = {
    "Memory": "memory",
    "ProjectMemory": "project_memory",
    "Submission": "submission",
    "delete_lines": "editing",
    "edit_file": "editing",
    "insert_lines": "editing",
    "multiedit": "editing",
    "bash": "execute",
    "python": "execute",
    "ask_user": "interaction",
    "confirm": "interaction",
    "UserCancelled": "interaction",
    "report_item": "report_items",
    "ItemReads": "report_items",
    "update_item": "report_items",
    "link_items": "report_items",
}


def __getattr__(name: str) -> t.Any:
    if name in __all__:
        submodule_name = _SUBMODULE_OVERRIDES.get(name, name)
        module = importlib.import_module(f".{submodule_name}", __name__)
        attr = getattr(module, name)
        globals()[name] = attr
        return attr

    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


def default_tools(
    *,
    additional_toolsets: list["Toolset"] | None = None,
    include_items: bool = False,
) -> dict[str, "Tool | Toolset"]:
    """All standard tools, keyed by function name.

    Imports are deferred to avoid circular dependencies.
    """
    from autohunt.tools.apply_patch import apply_patch
    from autohunt.tools.editing import delete_lines, edit_file, insert_lines, multiedit
    from autohunt.tools.execute import bash, python
    from autohunt.tools.fetch import fetch
    from autohunt.tools.glob import glob
    from autohunt.tools.grep import grep
    from autohunt.tools.interaction import ask_user, confirm
    from autohunt.tools.ls import ls
    from autohunt.tools.memory import Memory
    from autohunt.tools.read import read
    from autohunt.tools.report import report
    from autohunt.tools.think import think
    from autohunt.tools.todo import todo
    from autohunt.tools.web_extract import web_extract
    from autohunt.tools.web_search import web_search
    from autohunt.tools.write import write

    tools: list[Tool | Toolset] = [
        read,
        write,
        glob,
        grep,
        ls,
        edit_file,
        multiedit,
        delete_lines,
        insert_lines,
        apply_patch,
        bash,
        python,
        fetch,
        web_extract,
        web_search,
        report,
        think,
        todo,
        ask_user,
        confirm,
        Memory(),
    ]
    if include_items:
        from autohunt.tools.report_items import link_items, report_item, update_item

        tools.extend([report_item, update_item, link_items])
    if additional_toolsets:
        tools.extend(additional_toolsets)
    return {tool.name: tool for tool in tools}
