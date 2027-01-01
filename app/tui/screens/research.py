"""Choose a HuntDeck program and prepare a plan in a normal TUI session."""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from rich.text import Text
from textual import on
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, DataTable, Input, Select, Static, TextArea

from autohunt.app.tui.screens.base import AutoHuntScreen


def readable(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)


def preview_text(preview: dict[str, Any]) -> str:
    """Keep the complete policy/scope readable without showing protocol fields."""
    program = preview["program"]
    sections = [
        f"{program.get('name', '')} · {program.get('platform', '')}/{program.get('handle', '')}",
        f"Program state: {program.get('state', 'unknown')}",
        f"Retrieved: {preview.get('retrieved_at', 'unknown')}",
        f"Scope checked: {program.get('scope_checked_at') or 'unknown'}",
        f"Scope synchronized: {program.get('scope_synced_at') or 'unknown'}",
        "POLICY AND EXCLUSIONS",
    ]
    for name, value in (program.get("brief") or {}).items():
        sections.extend([name.replace("_", " ").title(), readable(value)])
    for name in ("testing_rules", "requirements", "facts", "announcements", "bounty", "program_stats"):
        if program.get(name) is not None:
            sections.extend([name.replace("_", " ").upper(), readable(program[name])])
    sections.append("COMPLETE SCOPE · exclusions take precedence")
    for entry in program.get("scope") or []:
        sections.extend([
            f"{'IN' if entry.get('in_scope') is True else 'OUT'} · {entry.get('identifier', '')}",
            readable(entry),
        ])
    return "\n\n".join(sections)


class ResearchScreen(AutoHuntScreen):
    BINDINGS = [Binding("escape", "back", "Back", show=False)]
    DEFAULT_CSS = """
    ResearchScreen { layout: vertical; }
    ResearchScreen #research-header { height: auto; padding: 1 2; }
    ResearchScreen #research-error { height: auto; color: $error; padding: 0 2; }
    ResearchScreen #research-search-row { height: 3; }
    ResearchScreen #research-search { width: 1fr; }
    ResearchScreen #research-list { height: 1fr; }
    ResearchScreen #research-programs { height: 1fr; }
    ResearchScreen #research-pages { height: 3; }
    ResearchScreen #research-page { width: 1fr; padding: 1; }
    ResearchScreen #research-preview { height: 1fr; }
    ResearchScreen #research-snapshot { height: 1fr; min-height: 8; }
    ResearchScreen #research-target { margin: 0 1; }
    ResearchScreen #research-limits { height: 3; }
    ResearchScreen #research-limits Static { width: auto; padding: 1; }
    ResearchScreen #research-limits Input { width: 12; }
    ResearchScreen #research-actions { height: 3; }
    ResearchScreen #research-hint { height: auto; padding: 0 2; }
    """

    def __init__(self, client, *, current_session_id: str | None, model: str, agent: str | None, query: str = ""):
        super().__init__()
        self.client = client
        self.current_session_id = current_session_id
        self.new_session_id = str(uuid4())
        self.model = model
        self.agent = agent
        self.initial_query = query
        self.page_offset = 0
        self.total = 0
        self.rows: list[dict[str, Any]] = []
        self.preview: dict[str, Any] | None = None
        self.saving = False

    def compose_content(self):
        yield Static("Research · HuntDeck\nChoose a program, review its complete policy and scope, then save a session plan.", id="research-header", markup=False)
        yield Static("", id="research-error", markup=False)
        with Vertical(id="research-list"):
            with Horizontal(id="research-search-row"):
                yield Input(value=self.initial_query, placeholder="Search HuntDeck programs…", id="research-search")
                yield Button("Search", id="research-search-button")
            yield DataTable(id="research-programs", cursor_type="row")
            with Horizontal(id="research-pages"):
                yield Button("Previous", id="research-previous")
                yield Static("Loading…", id="research-page", markup=False)
                yield Button("Next", id="research-next")
        with VerticalScroll(id="research-preview"):
            yield TextArea("", read_only=True, show_line_numbers=False, id="research-snapshot")
            yield Select([], prompt="Choose an active in-scope asset", id="research-target")
            with Horizontal(id="research-limits"):
                yield Static("Steps per turn")
                yield Input("100", type="integer", id="research-steps")
                yield Static("Seconds per turn")
                yield Input("900", type="integer", id="research-seconds")
            yield Checkbox("Use current session" + (f" ({self.current_session_id[:8]})" if self.current_session_id else " (none selected)"), id="research-current", disabled=self.current_session_id is None)
            yield Checkbox("I reviewed the policy, exclusions, scope and freshness above", id="research-reviewed")
            with Horizontal(id="research-actions"):
                yield Button("Back to programs", id="research-back")
                yield Button("Save plan and open session", id="research-save", variant="primary", disabled=True)
        yield Static("Esc back · Tab move · Enter search/select · Saving a plan keeps research idle", id="research-hint", markup=False)

    def on_mount(self):
        super().on_mount()
        table = self.query_one("#research-programs", DataTable)
        table.add_columns("Program", "Platform", "Handle")
        self.query_one("#research-preview").display = False
        self.query_one("#research-search", Input).focus()
        self.run_worker(self.load_programs(), group="research-load", exclusive=True)

    def error(self, message: str):
        self.query_one("#research-error", Static).update(Text(message))

    async def load_programs(self):
        try:
            self.error("")
            result = await self.client.research_request("programs/search", {"query": self.query_one("#research-search", Input).value, "offset": self.page_offset, "limit": 25})
            self.rows = result["data"]["programs"]
            self.total = result["data"]["total"]
            table = self.query_one("#research-programs", DataTable)
            table.clear()
            for index, row in enumerate(self.rows):
                table.add_row(*(Text(str(row.get(key, ""))) for key in ("name", "platform", "handle")), key=str(index))
            self.query_one("#research-page", Static).update(f"{self.page_offset + 1 if self.rows else 0}–{self.page_offset + len(self.rows)} of {self.total} · HuntScore order")
            self.query_one("#research-previous", Button).disabled = self.page_offset == 0
            self.query_one("#research-next", Button).disabled = self.page_offset + 25 >= self.total
        except Exception as exc:
            self.error(str(exc))

    @on(Input.Submitted, "#research-search")
    def search_submitted(self):
        self.page_offset = 0
        self.run_worker(self.load_programs(), group="research-load", exclusive=True)
        self.query_one("#research-programs", DataTable).focus()

    @on(DataTable.RowSelected, "#research-programs")
    async def program_selected(self, event: DataTable.RowSelected):
        try:
            row = self.rows[int(event.row_key.value)]
            self.error("")
            self.preview = await self.client.research_request("programs/preview", {"platform": row["platform"], "handle": row["handle"]})
            program = self.preview["program"]
            self.query_one("#research-snapshot", TextArea).load_text(preview_text(self.preview))
            options = [(Text(str(entry.get("identifier", ""))), str(index)) for index, entry in enumerate(program.get("scope") or []) if entry.get("in_scope") is True and not entry.get("removed_at") and entry.get("identifier")]
            self.query_one("#research-target", Select).set_options(options)
            self.query_one("#research-reviewed", Checkbox).value = False
            self.query_one("#research-list").display = False
            self.query_one("#research-preview").display = True
            self.query_one("#research-snapshot", TextArea).focus()
            self.error(" ".join(self.preview.get("blockers", [])))
        except Exception as exc:
            self.error(str(exc))

    @on(Checkbox.Changed, "#research-reviewed")
    def review_changed(self, event: Checkbox.Changed):
        self.query_one("#research-save", Button).disabled = not event.value or bool((self.preview or {}).get("blockers")) or self.saving

    @on(Button.Pressed)
    async def button_pressed(self, event: Button.Pressed):
        button = event.button.id
        if button == "research-search-button":
            self.search_submitted()
        elif button in {"research-previous", "research-next"}:
            self.page_offset = max(0, self.page_offset + (-25 if button == "research-previous" else 25))
            self.run_worker(self.load_programs(), group="research-load", exclusive=True)
        elif button == "research-back":
            self.action_back()
        elif button == "research-save":
            await self.save()

    async def save(self):
        if not self.preview or self.saving:
            return
        try:
            target = self.query_one("#research-target", Select).value
            if target is Select.BLANK:
                raise ValueError("Choose an active in-scope asset.")
            self.saving = True
            self.query_one("#research-save", Button).disabled = True
            program = self.preview["program"]
            use_current = self.query_one("#research-current", Checkbox).value
            result = await self.client.research_request("sessions/prepare", {
                "platform": program["platform"], "handle": program["handle"],
                "session_id": self.current_session_id if use_current else self.new_session_id,
                "model": self.model, "agent": self.agent,
                "snapshot_sha256": self.preview["snapshot_sha256"], "scope_index": int(target),
                "reviewed": self.query_one("#research-reviewed", Checkbox).value,
                "limits": {"max_steps": int(self.query_one("#research-steps", Input).value), "turn_timeout_seconds": int(self.query_one("#research-seconds", Input).value)},
            })
            self.dismiss(result)
        except Exception as exc:
            self.error(str(exc))
        finally:
            self.saving = False
            if self.is_mounted:
                self.query_one("#research-save", Button).disabled = not self.query_one("#research-reviewed", Checkbox).value or bool(self.preview.get("blockers"))

    def action_back(self):
        if self.saving:
            return
        if self.query_one("#research-preview").display:
            self.query_one("#research-preview").display = False
            self.query_one("#research-list").display = True
            self.error("")
            self.query_one("#research-programs", DataTable).focus()
        else:
            self.dismiss(None)


class ResearchPlanScreen(AutoHuntScreen):
    BINDINGS = [Binding("escape", "dismiss", "Back", show=False)]
    DEFAULT_CSS = """
    ResearchPlanScreen { layout: vertical; }
    ResearchPlanScreen Static { height: auto; padding: 1 2; }
    ResearchPlanScreen TextArea { height: 1fr; }
    """

    def __init__(self, plan: dict[str, Any]):
        super().__init__()
        self.plan = plan

    def compose_content(self):
        yield Static("Research plan · saved with this session\nThe complete snapshot and limits are restored on each turn. Esc returns to the message input.", markup=False)
        limits = self.plan["limits"]
        summary = (
            f"Session: {self.plan['session_id']}\n"
            f"Selected asset: {self.plan.get('target', {}).get('identifier', 'unknown')}\n"
            f"Per-turn limits: {limits['max_steps']} steps, {limits.get('turn_timeout_seconds', 'unknown')} seconds\n\n"
            + "\n".join(f"{index}. {stage}" for index, stage in enumerate(self.plan.get("stages", []), 1))
        )
        detail = preview_text({"program": self.plan["snapshot"], "retrieved_at": self.plan.get("created_at")})
        yield TextArea(summary + "\n\n" + detail, read_only=True, id="saved-research-plan")
