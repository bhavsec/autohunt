"""Filesystem-backed CLI discovery without a platform connection."""

from __future__ import annotations

import getpass
import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import httpx
import yaml

from dreadnode.app.api.client import ApiClient, NotFoundError
from dreadnode.app.config import Profile
from dreadnode.capabilities.capability import read_local_capability_state
from dreadnode.capabilities.loader import resolve_search_paths
from dreadnode.storage import Storage

_RESOURCES = {
    "capabilities": ("capability.yaml", "capability"),
    "tasks": ("task.yaml", "task"),
    "task-sets": ("task-set.yaml", "task_set"),
    "datasets": ("dataset.yaml", "dataset"),
    "models": ("model.yaml", "model"),
}
_SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", "docs"}


class LocalOperationUnavailable(RuntimeError):
    """A requested hosted operation has no local implementation."""


def local_profile() -> Profile:
    profile = Profile(
        url="local",
        username=getpass.getuser(),
        default_organization="local",
        default_workspace="local",
    )
    profile._name = "local"
    return profile


def local_identity() -> dict[str, Any]:
    return {
        "mode": "local",
        "profile": "local",
        "username": getpass.getuser(),
        "server": "local",
        "working_directory": str(Path.cwd()),
        "storage": str(Path.home() / ".dreadnode"),
        "platform_login_required": False,
    }


def _manifests(root: Path, filename: str, depth: int = 3):
    """Search artifact stores, without walking the operator's entire home."""
    if not root.is_dir():
        return
    manifest = root / filename
    if manifest.is_file():
        yield manifest
        return
    if depth <= 0:
        return
    for entry in sorted(root.iterdir()):
        if entry.name not in _SKIP_DIRS and entry.is_dir():
            yield from _manifests(entry, filename, depth - 1)


class LocalApiClient(ApiClient):
    """Implement registry reads from local manifests; never create an HTTP client.

    Existing CLI parsing and rendering are shared with the platform CLI. All
    inherited API methods terminate at this request dispatcher, so unsupported
    operations cannot accidentally fall through to the cloud.
    """

    def __init__(self, *, cwd: Path | None = None, storage: Storage | None = None):
        self.cwd = (cwd or Path.cwd()).resolve()
        self.storage = storage or Storage()
        self._base_url = "local"
        self._server_root_url = "local"
        self._api_key = None
        self._default_org = "local"

    def _artifacts(self, collection: str) -> list[dict[str, Any]]:
        filename, kind = _RESOURCES[collection]
        checkout = Path(__file__).resolve().parents[2]
        if collection == "capabilities":
            roots = resolve_search_paths(cwd=self.cwd, user_dir=self.storage.capabilities_path)
            roots.extend([checkout / "capabilities", checkout / "builtin_capabilities"])
        else:
            folder = collection.replace("-", "_")
            project = Path(os.environ.get("DREADNODE_PROJECT_ROOT") or self.cwd).expanduser()
            if not project.is_absolute():
                project = self.cwd / project
            if not os.environ.get("DREADNODE_PROJECT_ROOT"):
                project = next(
                    (p for p in (self.cwd, *self.cwd.parents) if (p / ".git").exists()),
                    self.cwd,
                )
            roots = [
                self.cwd / folder,
                project / folder,
                self.cwd / ".dreadnode" / folder,
                project / ".dreadnode" / folder,
                self.storage.capabilities_path.parent / folder,
                checkout / folder,
            ]
            for var in (f"DREADNODE_{kind.upper()}_DIRS", f"AUTOHUNT_{kind.upper()}_DIRS"):
                for value in os.environ.get(var, "").split(os.pathsep):
                    if value:
                        entry = Path(value).expanduser()
                        roots.append(entry if entry.is_absolute() else self.cwd / entry)
        # A command run inside an artifact directory can inspect that artifact.
        paths = [self.cwd / filename] if (self.cwd / filename).is_file() else []
        seen_roots: set[Path] = set()
        for root in roots:
            root = root.expanduser().resolve()
            if root not in seen_roots:
                seen_roots.add(root)
                paths.extend(_manifests(root, filename))
        state = read_local_capability_state(self.storage.local_capability_state_path)
        found: dict[str, dict[str, Any]] = {}
        for path in paths:
            data = yaml.safe_load(path.read_text())
            if not isinstance(data, dict):
                raise ValueError(f"Local manifest must be a mapping: {path}")
            name = str(data.get("name") or path.parent.name)
            if name in found:
                continue
            version = str(data["version"]) if data.get("version") is not None else None
            found[name] = {
                **data,
                "name": name,
                "version": version,
                "latest_version": version,
                "versions": [version] if version else [],
                "full_name": f"local/{collection}/{name}",
                "summary": data.get("summary") or data.get("description"),
                "source": data.get("source", "local"),
                "storage": "local",
                "local_path": str(path.parent.resolve()),
                "enabled": state.get(name, True),
            }
        return sorted(found.values(), key=lambda row: row["name"])

    def artifact(self, collection: str, name: str, version: str | None = None) -> dict[str, Any]:
        for row in self._artifacts(collection):
            if row["name"] == name and (version is None or row["version"] == version):
                return row
        suffix = f"@{version}" if version else ""
        raise NotFoundError(
            f"No local {collection} artifact named {name}{suffix}. "
            f"Use `dn {_RESOURCES[collection][1].replace('_', '-')} list` to inspect local files."
        )

    def list_system_models(self) -> list[dict[str, Any]]:
        from dreadnode.app.local_model import local_base_url, local_model_id
        from dreadnode.app.opencode_go import go_browser_models, load_go_environment

        load_go_environment()
        return [
            {
                "id": local_model_id(),
                "name": local_model_id().removeprefix("openai/"),
                "provider": "openai",
                "api_base": local_base_url(),
                "required_api_keys": [],
                "is_system_model": False,
            },
            *go_browser_models(),
        ]

    def validate_inference_model(self, model_id: str) -> dict[str, Any]:
        from dreadnode.app.opencode_go import normalize_go_model_id

        normalized = normalize_go_model_id(model_id)
        row = next((row for row in self.list_system_models() if row["id"] == normalized), None)
        return {
            "model_id": normalized,
            "valid": row is not None,
            "provider": row.get("provider") if row else None,
            "required_api_keys": [],
            "source": "local_configuration",
            "error": None if row else "Model is not configured locally; use `dn llm list`.",
        }

    def request(
        self,
        method: str,
        path: str,
        params=None,
        json_data=None,
        data=None,
        headers=None,
        *,
        timeout=None,
    ) -> httpx.Response:
        parts = [unquote(part) for part in path.strip("/").split("/")]
        if (
            method.upper() == "GET"
            and len(parts) >= 3
            and parts[0] == "org"
            and parts[2] in _RESOURCES
        ):
            collection = parts[2]
            tail = parts[3:]
            filters = params or {}
            if not tail:
                rows = self._artifacts(collection)
                search = str(filters.get("search") or "").casefold()
                rows = [
                    r for r in rows if search in f"{r['name']} {r.get('summary') or ''}".casefold()
                ]
                if filters.get("name"):
                    rows = [r for r in rows if r["name"] == filters["name"]]
                limit = max(1, int(filters.get("limit", 50)))
                offset = max(0, int(filters.get("page", 1)) - 1) * limit
                selected = rows[offset : offset + limit]
                result = {
                    "items": selected,
                    collection.replace("-", "_"): selected,
                    "total": len(rows),
                    "source": "local",
                }
            else:
                name = tail[0]
                route = tail[1:]
                version = (
                    route.pop(0)
                    if route and route[0] not in {"versions", "readme", "instruction", "files"}
                    else None
                )
                row = self.artifact(collection, name, version)
                if route == ["versions"]:
                    result = {"versions": row["versions"], "source": "local"}
                elif route == ["readme"]:
                    root = Path(row["local_path"])
                    readme = next(
                        (root / n for n in ("README.md", "readme.md") if (root / n).is_file()), None
                    )
                    if readme is None:
                        raise NotFoundError(f"No local README in {root}")
                    result = {"content": readme.read_text(), "source": "local"}
                elif route == ["instruction"]:
                    result = {"instruction": row.get("instruction", ""), "source": "local"}
                elif route and route[0] == "files":
                    root = Path(row["local_path"])
                    target = root.joinpath(*route[1:]).resolve()
                    if not target.is_relative_to(root.resolve()):
                        raise ValueError("Artifact file path must stay inside the local artifact")
                    return httpx.Response(200, content=target.read_bytes())
                elif not route:
                    result = row
                else:
                    raise self._unsupported(method, path)
            return httpx.Response(
                200,
                content=json.dumps(result, default=str),
                headers={"Content-Type": "application/json"},
            )
        raise self._unsupported(method, path)

    @staticmethod
    def _unsupported(method: str, path: str) -> LocalOperationUnavailable:
        if "environment" in path or "task" in path:
            hint = "Use `dn task list`, `dn task init`, and `dn task validate PATH --smoke` for local tasks."
        elif "runtime" in path or "sandbox" in path:
            hint = "Use `dn serve` for a local runtime and `runtime_info` in the TUI to inspect it."
        elif "session" in path:
            hint = "Use `/sessions` and `/export PATH` in the TUI for local conversations."
        elif "workflow" in path or "evaluation" in path:
            hint = "Use the local Python workflow/evaluation SDK with files on disk."
        else:
            hint = "Use local init/inspect/validate/build commands and files on disk."
        return LocalOperationUnavailable(
            f"No local implementation for {method.upper()} {path}. {hint}"
        )
