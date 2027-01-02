"""Private transactional workflow state anchored to an ordinary TUI session."""

from __future__ import annotations

import fnmatch
import hashlib
import ipaddress
import json
import os
import sqlite3
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit, urlunsplit
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from autohunt.app.server.research import canonical, digest, plan_path


def now() -> str:
    return datetime.now(UTC).isoformat()


def active_seconds(campaign: dict, until: str | None = None) -> float:
    elapsed = campaign.get("active_seconds", 0.0)
    if campaign.get("status") == "running" and campaign.get("resumed_at"):
        end = datetime.fromisoformat(until) if until else datetime.now(UTC)
        elapsed += max(
            0, (end - datetime.fromisoformat(campaign["resumed_at"])).total_seconds()
        )
    return elapsed


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid")
    max_steps: int = Field(600, ge=10, le=10000)
    max_requests: int = Field(1000, ge=1, le=100000)
    duration_seconds: int = Field(14400, ge=30, le=86400)
    requests_per_second: float = Field(1, gt=0, le=10)
    max_assets: int = Field(1000, ge=1, le=10000)
    stage_steps: int = Field(50, ge=5, le=1000)
    stage_seconds: int = Field(900, ge=10, le=14400)


class Start(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reviewed: bool = False
    limits: Limits = Field(default_factory=Limits)
    branches: list[
        Literal["source", "packages", "android", "binary", "dotnet", "ai"]
    ] = Field(default_factory=list)
    required_tests: list[str] = Field(
        default_factory=lambda: [
            "authentication",
            "authorization",
            "input-handling",
            "business-logic",
            "client-side",
        ]
    )
    required_headers: dict[str, str] = Field(default_factory=dict)
    allow_mutations: bool = False


class StageResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["completed", "blocked", "partial"]
    summary: str = Field(min_length=1, max_length=50000)
    blocker: str = Field(default="", max_length=5000)
    evidence: list[str] = Field(default_factory=list)


def normalize_url(value: str) -> str:
    p = urlsplit(value if "://" in value else "https://" + value)
    if (
        p.scheme not in {"http", "https"}
        or not p.hostname
        or p.username
        or p.password
        or p.fragment
    ):
        raise ValueError("Use an HTTP(S) asset without credentials or fragments")
    host = p.hostname.encode("idna").decode().lower().rstrip(".")
    if any(c in host for c in "* ?\\\n\r"):
        raise ValueError("An asset must be a concrete host")
    port = p.port
    netloc = f"[{host}]" if ":" in host else host
    if port and port != (443 if p.scheme == "https" else 80):
        netloc += f":{port}"
    import httpx

    return str(httpx.URL(urlunsplit((p.scheme, netloc, p.path or "/", p.query, ""))))


def matches(identifier: str, url: str) -> bool:
    """Host wildcards never authorize siblings of a narrow selection or other ports."""
    try:
        u = urlsplit(normalize_url(url))
        raw = identifier.strip()
        if "://" not in raw and "/" in raw:
            try:
                network = ipaddress.ip_network(raw, strict=False)
            except ValueError:
                pass
            else:
                try:
                    return ipaddress.ip_address(u.hostname or "") in network
                except ValueError:
                    return False
        p = urlsplit(raw if "://" in raw else "https://" + raw)
        host = (p.hostname or "").lower().rstrip(".")
        candidate = (u.hostname or "").lower().rstrip(".")
        if host.startswith("*."):
            host_ok = candidate.endswith(host[1:]) and candidate != host[2:]
        else:
            host_ok = candidate == host
        if not host_ok:
            return False
        if "://" in raw and u.scheme != p.scheme:
            return False
        if p.port is not None:
            if (u.port or (443 if u.scheme == "https" else 80)) != p.port:
                return False
        elif u.port not in (None, 80, 443):
            return False
        import posixpath
        from urllib.parse import unquote

        path = p.path.rstrip("/")
        candidate_path = u.path
        if path:
            for _ in range(4):
                decoded = unquote(candidate_path)
                if decoded == candidate_path:
                    break
                candidate_path = decoded
            candidate_path = candidate_path.replace("\\", "/")
            trailing_slash = candidate_path.endswith("/")
            candidate_path = posixpath.normpath(candidate_path)
            if trailing_slash and not candidate_path.endswith("/"):
                candidate_path += "/"
        if "*" in path:
            return fnmatch.fnmatchcase(candidate_path, path)
        return (
            not path or candidate_path == path or candidate_path.startswith(path + "/")
        )
    except (ValueError, UnicodeError):
        return False


def require_scope(plan: dict, url: str) -> str:
    url = normalize_url(url)
    if plan.get("scope_mode", "asset") != "program" and not matches(plan["target"]["identifier"], url):
        raise ValueError("Outside the selected asset")
    # HuntDeck retains retired rows for its change history. A withdrawn wildcard
    # is neither current permission nor a current exclusion of a narrower asset.
    rows = [r for r in plan["snapshot"].get("scope") or [] if not r.get("removed_at")]
    if any(
        matches(r.get("identifier", ""), url)
        for r in rows
        if r.get("in_scope") is False
    ):
        raise ValueError("Excluded by the reviewed scope")
    if not any(
        matches(r.get("identifier", ""), url) for r in rows if r.get("in_scope") is True and str(r.get("asset_type") or r.get("type") or r.get("platform_asset_type") or "").lower() in WEB_KINDS
    ):
        raise ValueError("No active in-scope asset covers this URL")
    return url


WEB_KINDS = {"", "url", "domain", "wildcard", "hostname", "ip", "ip_address"}


def scope_inventory(plan: dict) -> list[dict]:
    """Account for every row without treating non-web identifiers as domains."""
    inventory = []
    for row in plan["snapshot"].get("scope") or []:
        identifier = str(row.get("identifier") or "").strip()
        kind = str(row.get("asset_type") or row.get("type") or row.get("platform_asset_type") or "").lower()
        entry = {"id": digest([identifier, kind, row.get("removed_at"), row.get("in_scope")])[:32], "identifier": identifier, "asset_type": kind, "seed": None, "root": None}
        if row.get("removed_at"):
            entry.update(status="retired", reason="Historical scope is not current authorization")
        elif row.get("in_scope") is not True:
            entry.update(status="excluded", reason="Explicit program exclusion")
        elif kind not in WEB_KINDS:
            entry.update(status="requires-resource", reason="Requires its dedicated artifact, device, repository or network contract")
        elif "*" in identifier:
            host = (urlsplit(identifier if "://" in identifier else "https://" + identifier).hostname or "")
            if host.startswith("*.") and "*" not in host[2:]:
                entry.update(status="enumerate", root=host[2:], reason="Enumerate this wildcard; each concrete result must pass current scope")
            elif host and "*" not in host:
                entry.update(status="enumerate", root=host, reason="Discover concrete URLs within the declared path pattern")
            else:
                entry.update(status="requires-resource", reason="This scope pattern requires a dedicated adapter")
        else:
            try:
                url = require_scope(plan, identifier)
            except ValueError as exc:
                entry.update(status="excluded", reason=str(exc))
            else:
                entry.update(status="seed", seed=url, root=urlsplit(url).hostname, reason="Concrete approved web seed")
        inventory.append(entry)
    return inventory


class Store:
    def __init__(self, session_dir: Path, session_id: str):
        UUID(session_id)
        self.root = plan_path(session_dir, session_id).parent
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.root.chmod(0o700)
        self.path = self.root / "bugbounty.sqlite3"
        if self.path.is_symlink():
            raise ValueError("Workflow storage cannot be a symlink")
        fd = os.open(
            self.path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600
        )
        os.close(fd)
        self.path.chmod(0o600)
        with self.db() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS campaign(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS records(kind TEXT NOT NULL, id TEXT NOT NULL, body TEXT NOT NULL, PRIMARY KEY(kind,id));
            CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, stage TEXT NOT NULL, asset TEXT NOT NULL, finding TEXT NOT NULL, status TEXT NOT NULL, child TEXT, attempt INTEGER NOT NULL DEFAULT 0, body TEXT NOT NULL, operations TEXT NOT NULL DEFAULT '[]');
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, kind TEXT NOT NULL, body TEXT NOT NULL);
            """)
            columns = {r["name"] for r in db.execute("PRAGMA table_info(jobs)")}
            if "operations" not in columns:
                db.execute(
                    "ALTER TABLE jobs ADD COLUMN operations TEXT NOT NULL DEFAULT '[]'"
                )
            self._restore_attempts(db)

    @staticmethod
    def _restore_attempts(db):
        """Recover counters left at zero by runtimes that only recorded start events."""
        jobs = {
            row["id"]: row
            for row in db.execute("SELECT * FROM jobs WHERE attempt=0")
        }
        if not jobs:
            return
        identities = {
            (
                row["stage"], row["asset"], row["finding"],
                tuple(sorted(json.loads(row["operations"]))),
            ): identity
            for identity, row in jobs.items()
        }
        counts = Counter()
        for row in db.execute("SELECT body FROM events WHERE kind='stage.started'"):
            event = json.loads(row["body"])
            identity = event.get("job") or identities.get(
                (
                    event.get("stage", ""), event.get("asset", ""),
                    event.get("finding", ""),
                    tuple(sorted(event.get("operations") or [])),
                )
            )
            if identity in jobs:
                counts[identity] += 1
        db.executemany(
            "UPDATE jobs SET attempt=? WHERE id=? AND attempt=0",
            [(count, identity) for identity, count in counts.items()],
        )

    @contextmanager
    def db(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def campaign(self) -> dict | None:
        with self.db() as db:
            r = db.execute("SELECT body FROM campaign WHERE id=1").fetchone()
            return json.loads(r[0]) if r else None

    def update(self, **values) -> dict:
        with self.db() as db:
            r = db.execute("SELECT body FROM campaign WHERE id=1").fetchone()
            previous = json.loads(r[0]) if r else {}
            if "status" in values and previous.get("status") != values["status"]:
                previous["active_seconds"] = active_seconds(previous)
                previous["resumed_at"] = (
                    now() if values["status"] == "running" else None
                )
            body = {**previous, **values, "updated_at": now()}
            db.execute(
                "INSERT OR REPLACE INTO campaign VALUES(1,?)",
                (canonical(body).decode(),),
            )
            return body

    def charge(self, key: str, amount: int = 1) -> None:
        with self.db() as db:
            body = json.loads(
                db.execute("SELECT body FROM campaign WHERE id=1").fetchone()[0]
            )
            if body["status"] != "running":
                raise ValueError("Workflow is paused or stopped")
            if active_seconds(body) >= body["config"]["limits"]["duration_seconds"]:
                raise ValueError("Campaign time budget exhausted")
            value = body.get(key, 0) + amount
            if value > body["config"]["limits"]["max_" + key]:
                raise ValueError(f"Campaign {key} budget exhausted")
            body[key] = value
            body["heartbeat_at"] = now()
            db.execute(
                "UPDATE campaign SET body=? WHERE id=1", (canonical(body).decode(),)
            )

    def event(self, kind: str, body: dict) -> None:
        with self.db() as db:
            db.execute(
                "INSERT INTO events(at,kind,body) VALUES(?,?,?)",
                (now(), kind, canonical(body).decode()),
            )

    def events(self) -> list[dict]:
        with self.db() as db:
            return [
                {"seq": r[0], "at": r[1], "kind": r[2], "data": json.loads(r[3])}
                for r in db.execute(
                    "SELECT seq,at,kind,body FROM events ORDER BY seq DESC LIMIT 100"
                )
            ][::-1]

    def records(self, kind: str) -> list[dict]:
        with self.db() as db:
            return [
                json.loads(r[0])
                for r in db.execute(
                    "SELECT body FROM records WHERE kind=? ORDER BY id", (kind,)
                )
            ]

    def get(self, kind: str, identity: str) -> dict:
        with self.db() as db:
            r = db.execute(
                "SELECT body FROM records WHERE kind=? AND id=?", (kind, identity)
            ).fetchone()
        if not r:
            hint = {
                "actor": (
                    "Use an actor ID from bounty_state(kind='actor'). Record a named actor "
                    "with id and its in-scope origin before making its login request."
                ),
                "evidence": (
                    "Use the exact evidence ID returned by a managed tool, or call "
                    "bounty_state(kind='evidence') and copy records[].id. "
                    "Resource IDs, execution IDs, digests and paths are not evidence IDs; "
                    "an execution record's evidence field contains its proof ID."
                ),
            }.get(kind, "")
            raise ValueError(f"Unknown session-owned {kind}: {identity}. {hint}".rstrip())
        return json.loads(r[0])

    def put(self, kind: str, data: dict, identity: str | None = None) -> dict:
        identity = identity or data.get("id") or str(uuid4())
        body = {**data, "id": identity, "updated_at": now()}
        with self.db() as db:
            db.execute(
                "INSERT OR REPLACE INTO records VALUES(?,?,?)",
                (kind, identity, canonical(body).decode()),
            )
        return body

    def job(
        self,
        stage: str,
        asset: str = "",
        finding: str = "",
        operations: list[str] | None = None,
    ) -> dict:
        operations = sorted(set(operations or []))
        identity = digest(
            [stage, asset, finding, operations]
            if operations
            else [stage, asset, finding]
        )[:32]
        with self.db() as db:
            db.execute(
                "INSERT OR IGNORE INTO jobs(id,stage,asset,finding,status,body,operations) VALUES(?,?,?,?,?,?,?)",
                (
                    identity,
                    stage,
                    asset,
                    finding,
                    "queued",
                    "{}",
                    canonical(operations).decode(),
                ),
            )
            r = dict(
                db.execute("SELECT * FROM jobs WHERE id=?", (identity,)).fetchone()
            )
        r["body"] = json.loads(r["body"])
        r["operations"] = json.loads(r["operations"])
        return r

    def jobs(self) -> list[dict]:
        with self.db() as db:
            rows = [dict(r) for r in db.execute("SELECT * FROM jobs ORDER BY rowid")]
        for r in rows:
            r["body"] = json.loads(r["body"])
            r["operations"] = json.loads(r["operations"])
        return rows

    def set_job(
        self,
        identity: str,
        status: str,
        *,
        child: str | None = None,
        body: dict | None = None,
    ) -> None:
        with self.db() as db:
            db.execute(
                "UPDATE jobs SET status=?,child=COALESCE(?,child),body=? WHERE id=?",
                (status, child, canonical(body or {}).decode(), identity),
            )

    def start_job(self, identity: str, *, child: str, body: dict | None = None) -> int:
        """Count a real execution attempt, independently of checkpoint/status writes."""
        with self.db() as db:
            changed = db.execute(
                "UPDATE jobs SET status='running',child=?,body=?,attempt=attempt+1 WHERE id=?",
                (child, canonical(body or {}).decode(), identity),
            )
            if not changed.rowcount:
                raise ValueError(f"Unknown session-owned job: {identity}")
            return db.execute("SELECT attempt FROM jobs WHERE id=?", (identity,)).fetchone()[0]

    def artifact(self, data: bytes, suffix: str = ".json") -> dict:
        root = self.root / "evidence"
        if root.is_symlink():
            raise ValueError("Evidence directory cannot be a symlink")
        root.mkdir(mode=0o700, exist_ok=True)
        checksum = hashlib.sha256(data).hexdigest()
        path = root / (checksum + suffix)
        fd = (
            os.open(
                path,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
                0o600,
            )
            if not path.exists()
            else None
        )
        if path.is_symlink():
            raise ValueError("Evidence cannot be a symlink")
        if fd is not None:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError("Evidence content changed")
        return {"path": str(path.relative_to(self.root)), "sha256": checksum}

    def evidence(
        self, identities: list[str], *, child: str | None = None
    ) -> list[dict]:
        records = []
        for identity in identities:
            row = self.get("evidence", identity)
            path = self.root / row["path"]
            if (
                path.is_symlink()
                or not path.resolve().is_relative_to(self.root.resolve())
                or digest_bytes(path.read_bytes()) != row["sha256"]
            ):
                raise ValueError("Evidence is missing, changed or outside this session")
            if child and row.get("child") != child:
                raise ValueError(
                    "Replay evidence must come from this independent child"
                )
            records.append(row)
        return records

    def view(self) -> dict:
        return {
            "campaign": self.campaign(),
            "jobs": self.jobs(),
            "records": {
                kind: self.records(kind)
                for kind in (
                    "asset",
                    "artifact",
                    "operation",
                    "actor",
                    "object",
                    "coverage",
                    "finding",
                    "receipt",
                    "evidence",
                    "report_link",
                    "followup",
                    "lesson",
                    "usage",
                    "execution",
                    "scope_entry",
                    "discovery_lead",
                    "discovery_observation",
                    "recon_module",
                    "tool_usage",
                    "ctf_flag",
                    "ctf_submission",
                    "auth_binding",
                )
            },
            "events": self.events(),
        }


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()
