"""Compatibility at the boundary with existing SDK clients and operator data."""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.util
import os
import sys
import types
from pathlib import Path

# These legacy identifiers are intentionally confined to compatibility code.
LEGACY_PACKAGE = "dreadnode"
LEGACY_ENV_PREFIX = "DREADNODE_"
LEGACY_STATE_DIRECTORY = ".dreadnode"


def migrate_environment() -> None:
    for name, value in list(os.environ.items()):
        if name.startswith(LEGACY_ENV_PREFIX):
            os.environ.setdefault("AUTOHUNT_" + name[len(LEGACY_ENV_PREFIX) :], value)
    previous = Path.home() / LEGACY_STATE_DIRECTORY
    current = Path.home() / ".autohunt"
    if previous.is_dir() and not current.exists() and not current.is_symlink():
        current.symlink_to(previous.name, target_is_directory=True)
    elif current.is_dir() and not previous.exists() and not previous.is_symlink():
        previous.symlink_to(current.name, target_is_directory=True)


class _LegacyModuleLoader(importlib.abc.Loader):
    def __init__(self, canonical: str):
        self.canonical = canonical

    def create_module(self, spec):
        return None

    def exec_module(self, module: types.ModuleType) -> None:
        target = importlib.import_module(self.canonical)
        for name, value in vars(target).items():
            if name not in {"__name__", "__spec__", "__loader__", "__package__"}:
                module.__dict__[name] = value

        def resolve(name):
            canonical_name = name.replace("Dreadnode", "AutoHunt").replace("dreadnode", "autohunt")
            return getattr(target, canonical_name)

        module.__getattr__ = resolve


class _LegacyModuleFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "dreadnode_workflow_core" or fullname.startswith("dreadnode_workflow_core."):
            canonical = fullname.replace("dreadnode_workflow_core", "autohunt.workflow_core", 1)
        elif fullname == LEGACY_PACKAGE or fullname.startswith(LEGACY_PACKAGE + "."):
            canonical = fullname.replace(LEGACY_PACKAGE, "autohunt")
        else:
            return None
        spec = importlib.util.find_spec(canonical)
        if spec is None:
            return None
        return importlib.util.spec_from_loader(
            fullname,
            _LegacyModuleLoader(canonical),
            is_package=spec.submodule_search_locations is not None,
        )


def bootstrap() -> None:
    migrate_environment()
    if not any(isinstance(finder, _LegacyModuleFinder) for finder in sys.meta_path):
        sys.meta_path.insert(0, _LegacyModuleFinder())


def canonical_attribute_name(name: str) -> str:
    return (
        name.replace("DREADNODE", "AUTOHUNT")
        .replace("Dreadnode", "AutoHunt")
        .replace("dreadnode", "autohunt")
    )


def is_legacy_asset_alias(path: Path) -> bool:
    """Keep old link targets without loading the same bundled asset twice."""
    names = {
        LEGACY_PACKAGE: "autohunt",
        LEGACY_PACKAGE + ".md": "autohunt.md",
        LEGACY_PACKAGE + "-cli": "autohunt-cli",
        LEGACY_PACKAGE + "-concepts": "autohunt-concepts",
    }
    target_name = names.get(path.name)
    if target_name is None:
        return False
    target = path.with_name(target_name)
    if not target.exists():
        return False
    if path.resolve() == target.resolve():
        return True
    if path.is_file() and target.is_file():
        return path.read_bytes() == target.read_bytes()
    for marker in ("SKILL.md", "capability.yaml"):
        old, new = path / marker, target / marker
        if old.is_file() and new.is_file():
            return old.read_bytes() == new.read_bytes()
    return False
