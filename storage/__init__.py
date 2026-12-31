from __future__ import annotations

import typing as t

from fsspec import AbstractFileSystem, register_implementation

from autohunt.storage.providers import (
    AzureBlobCredentials,
    GCSCredentials,
    MinioCredentials,
    S3Credentials,
    StorageProvider,
    from_provider,
)
from autohunt.storage.session_store import MessageSearchResult, SessionRecord, SessionStore
from autohunt.storage.storage import Storage


class AutoHuntFS(AbstractFileSystem):
    protocol = ("dn", "autohunt")


register_implementation("autohunt", AutoHuntFS, clobber=True)
register_implementation("dn", AutoHuntFS, clobber=True)


def __getattr__(name: str) -> t.Any:
    if name == "BaseLoader":
        from autohunt.packaging.loader import BaseLoader

        return BaseLoader
    if name == "Package":
        from autohunt.packaging.package import Package

        return Package
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "AzureBlobCredentials",
    "GCSCredentials",
    "MessageSearchResult",
    "MinioCredentials",
    "S3Credentials",
    "SessionRecord",
    "SessionStore",
    "Storage",
    "StorageProvider",
    "from_provider",
]
