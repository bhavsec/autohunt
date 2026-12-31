"""User file uploads into the runtime workspace.

Files land under ``<working dir>/uploads/<batch>/<relative path>`` so an agent
can open them with its ordinary file tools. A batch is one user send: the
client picks the batch id and uploads each file in its own request, and the
limits below are enforced per file and per batch directory.
"""

import os
import re
import typing as t
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from uuid import uuid4

from pydantic import BaseModel

UPLOADS_DIRNAME = "uploads"
MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_BATCH_BYTES = 200 * 1024 * 1024
MAX_BATCH_FILES = 500
MAX_PATH_DEPTH = 32
MAX_SEGMENT_BYTES = 255
BATCH_ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"

_BATCH_ID_RE = re.compile(BATCH_ID_PATTERN)
_TEMP_PREFIX = ".upload-"
_TEMP_SUFFIX = ".part"


@dataclass
class _InFlight:
    """Uploads into one batch that have passed the limit check but not finished."""

    files: int = 0
    reserved_bytes: int = 0
    paths: set[Path] = field(default_factory=set)


# Uploads that are still streaming, by batch, so a check made while they are
# under way counts them. The check, the reservation and the final rename each
# run without awaiting, so on the event loop no other upload can interleave
# with one; only the transfer itself, which may be slow, overlaps with others.
_in_flight: dict[str, _InFlight] = {}


class FileUploadResponse(BaseModel):
    """A file written into the runtime workspace."""

    path: str
    """Location relative to the runtime working directory."""
    size: int


class UploadError(Exception):
    """An upload rejected before or while writing; ``status_code`` is the HTTP status."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def validate_relative_path(raw: str) -> PurePosixPath:
    """Return ``raw`` as a safe relative POSIX path, or raise ``UploadError`` (400)."""
    if not raw or "\x00" in raw or "\\" in raw:
        raise UploadError(400, "Invalid upload path.")
    path = PurePosixPath(raw)
    if path.is_absolute():
        raise UploadError(400, "Upload path must be relative.")
    parts = raw.split("/")
    if len(parts) > MAX_PATH_DEPTH:
        raise UploadError(400, "Upload path is nested too deeply.")
    for part in parts:
        if part in ("", ".", ".."):
            raise UploadError(400, "Invalid upload path.")
        if len(part.encode()) > MAX_SEGMENT_BYTES:
            raise UploadError(
                400, f"A file or folder name is longer than {MAX_SEGMENT_BYTES} bytes."
            )
    return path


def _batch_usage(batch_root: Path) -> tuple[int, int]:
    """Return (file count, total bytes) of finished files in a batch directory."""
    count = 0
    total = 0
    for dirpath, _dirnames, filenames in os.walk(batch_root):
        for name in filenames:
            if name.startswith(_TEMP_PREFIX) and name.endswith(_TEMP_SUFFIX):
                continue
            count += 1
            total += (Path(dirpath) / name).lstat().st_size
    return count, total


def _too_large(written: int) -> UploadError:
    if written > MAX_FILE_BYTES:
        return UploadError(413, f"File exceeds the {MAX_FILE_BYTES // (1024 * 1024)} MB limit.")
    return UploadError(
        413, f"An upload is limited to {MAX_BATCH_BYTES // (1024 * 1024)} MB in total."
    )


async def write_upload(
    working_dir: Path,
    batch: str,
    relative_path: str,
    chunks: t.AsyncIterator[bytes],
    declared_size: int | None = None,
) -> FileUploadResponse:
    """Stream one uploaded file into ``uploads/<batch>/<relative_path>``.

    The file is written to a temporary name and renamed into place only once
    it is complete, so a rejected or interrupted upload leaves nothing behind.
    Existing files are never overwritten.
    """
    if not _BATCH_ID_RE.match(batch):
        raise UploadError(400, "Invalid upload batch id.")
    rel = validate_relative_path(relative_path)
    if declared_size is not None and declared_size > MAX_FILE_BYTES:
        raise UploadError(413, f"File exceeds the {MAX_FILE_BYTES // (1024 * 1024)} MB limit.")

    workspace = working_dir.resolve()
    batch_root = workspace / UPLOADS_DIRNAME / batch
    target = batch_root / rel

    # A symlink anywhere along the way could point the write outside the
    # batch, so containment is checked before any directory is created.
    if not batch_root.resolve().is_relative_to(workspace):
        raise UploadError(400, "Invalid upload path.")
    if not target.parent.resolve().is_relative_to(batch_root.resolve()):
        raise UploadError(400, "Invalid upload path.")
    in_flight = _in_flight.get(batch) or _InFlight()
    if target.exists() or target.is_symlink() or target in in_flight.paths:
        raise UploadError(409, "A file already exists at that path.")
    count, used = _batch_usage(batch_root)
    if count + in_flight.files >= MAX_BATCH_FILES:
        raise UploadError(413, f"An upload is limited to {MAX_BATCH_FILES} files.")
    budget = max(0, min(MAX_FILE_BYTES, MAX_BATCH_BYTES - used - in_flight.reserved_bytes))
    target.parent.mkdir(parents=True, exist_ok=True)
    _in_flight[batch] = in_flight
    in_flight.files += 1
    in_flight.reserved_bytes += budget
    in_flight.paths.add(target)

    temp = target.parent / f"{_TEMP_PREFIX}{uuid4().hex}{_TEMP_SUFFIX}"
    written = 0
    try:
        with temp.open("xb") as handle:
            async for chunk in chunks:
                written += len(chunk)
                if written > budget:
                    raise _too_large(written)
                handle.write(chunk)
        if target.exists() or target.is_symlink():
            raise UploadError(409, "A file already exists at that path.")
        temp.rename(target)
    finally:
        temp.unlink(missing_ok=True)
        in_flight.files -= 1
        in_flight.reserved_bytes -= budget
        in_flight.paths.discard(target)
        if in_flight.files == 0:
            _in_flight.pop(batch, None)

    return FileUploadResponse(path=target.relative_to(workspace).as_posix(), size=written)
