"""
AutoHunt capabilities.

Load capability directories that extend agent functionality with agents, tools,
skills, and MCP servers.
"""

from autohunt.capabilities.capability import Capability, DiscoverResult
from autohunt.capabilities.loader import (
    get_default_capabilities_dir,
    list_capabilities,
    load_capabilities,
    load_capabilities_from_search_paths,
    load_capability,
    merge_capabilities,
    resolve_search_paths,
)
from autohunt.capabilities.sync import CapabilitySyncClient, SyncError, SyncResult
from autohunt.capabilities.types import (
    AgentDef,
    AgentLinkDef,
    LoadFailure,
    LoadOptions,
    LoadResult,
    MCPServerDef,
)
from autohunt.capabilities.worker import Worker
from autohunt.packaging.manifest import CapabilityManifest

__all__ = [
    "AgentDef",
    "AgentLinkDef",
    "Capability",
    "CapabilityManifest",
    "CapabilitySyncClient",
    "DiscoverResult",
    "LoadFailure",
    "LoadOptions",
    "LoadResult",
    "MCPServerDef",
    "SyncError",
    "SyncResult",
    "Worker",
    "get_default_capabilities_dir",
    "list_capabilities",
    "load_capabilities",
    "load_capabilities_from_search_paths",
    "load_capability",
    "merge_capabilities",
    "resolve_search_paths",
]
