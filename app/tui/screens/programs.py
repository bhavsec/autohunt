"""Choose a HuntDeck program and prepare a plan in a normal TUI session."""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from rich.text import Text
from textual import on
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, DataTable, Input, Select, Static, Tab, Tabs, TextArea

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


def plan_text(plan: dict[str, Any]) -> str:
    limits = plan["limits"]
    summary = (
        f"Session: {plan['session_id']}\n"
        f"Selected asset: {plan.get('target', {}).get('identifier', 'unknown')}\n"
        f"Per-turn limits: {limits['max_steps']} steps, {limits.get('turn_timeout_seconds', 'unknown')} seconds\n\n"
        + "\n".join(f"{index}. {stage}" for index, stage in enumerate(plan.get("stages", []), 1))
    )
    return summary + "\n\n" + preview_text({"program": plan["snapshot"], "retrieved_at": plan.get("created_at")})


class ProgramsScreen(AutoHuntScreen):
    BINDINGS = [Binding("escape", "back", "Back", show=False)]
    DEFAULT_CSS = """
    ProgramsScreen { layout: vertical; }
    ProgramsScreen #programs-header { height: auto; padding: 1 2; }
    ProgramsScreen #programs-error { height: auto; color: $error; padding: 0 2; }
    ProgramsScreen #programs-search-row { height: 3; }
    ProgramsScreen #programs-search { width: 1fr; }
    ProgramsScreen #programs-list { height: 1fr; }
    ProgramsScreen #programs-table { height: 1fr; }
    ProgramsScreen #programs-pages { height: 3; }
    ProgramsScreen #programs-page { width: 1fr; padding: 1; }
    ProgramsScreen #programs-preview { height: 1fr; }
    ProgramsScreen #programs-snapshot { height: 1fr; min-height: 8; }
    ProgramsScreen #programs-target { margin: 0 1; }
    ProgramsScreen #programs-limits { height: 3; }
    ProgramsScreen #programs-limits Static { width: auto; padding: 1; }
    ProgramsScreen #programs-limits Input { width: 12; }
    ProgramsScreen #programs-actions { height: 3; }
    ProgramsScreen #programs-tabs { height: 2; }
    ProgramsScreen #programs-saved { height: 1fr; }
    ProgramsScreen #programs-saved-plan { height: 1fr; }
    ProgramsScreen #programs-plan-status { height: auto; padding: 0 2; }
    ProgramsScreen #programs-hint { height: auto; padding: 0 2; }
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
        self.browse_view = "list"

    def compose_content(self):
        yield Static("Programs · HuntDeck\nChoose a program or view the current session’s saved plan.", id="programs-header", markup=False)
        yield Tabs(Tab("Programs", id="programs-browse-tab"), Tab("Session plan", id="programs-plan-tab"), active="programs-browse-tab", id="programs-tabs")
        yield Static("", id="programs-error", markup=False)
        with Vertical(id="programs-list"):
            with Horizontal(id="programs-search-row"):
                yield Input(value=self.initial_query, placeholder="Search HuntDeck programs…", id="programs-search")
                yield Button("Search", id="programs-search-button")
            yield DataTable(id="programs-table", cursor_type="row")
            with Horizontal(id="programs-pages"):
                yield Button("Previous", id="programs-previous")
                yield Static("Loading…", id="programs-page", markup=False)
                yield Button("Next", id="programs-next")
        with VerticalScroll(id="programs-preview"):
            yield TextArea("", read_only=True, show_line_numbers=False, id="programs-snapshot")
            yield Select([], prompt="Choose an active in-scope asset", id="programs-target")
            with Horizontal(id="programs-limits"):
                yield Static("Steps per turn")
                yield Input("100", type="integer", id="programs-steps")
                yield Static("Seconds per turn")
                yield Input("900", type="integer", id="programs-seconds")
            yield Checkbox("Use current session" + (f" ({self.current_session_id[:8]})" if self.current_session_id else " (none selected)"), id="programs-current", disabled=self.current_session_id is None)
            yield Checkbox("I reviewed the policy, exclusions, scope and freshness above", id="programs-reviewed")
            with Horizontal(id="programs-actions"):
                yield Button("Back to programs", id="programs-back")
                yield Button("Save plan and open session", id="programs-save", variant="primary", disabled=True)
        with Vertical(id="programs-saved"):
            yield Static("", id="programs-plan-status", markup=False)
            yield TextArea("", read_only=True, show_line_numbers=False, id="programs-saved-plan")
        yield Static("Esc back · Tab move · Enter search/select · Saving a plan prepares the session", id="programs-hint", markup=False)

    def on_mount(self):
        super().on_mount()
        table = self.query_one("#programs-table", DataTable)
        table.add_columns("Program", "Platform", "Handle")
        self.query_one("#programs-preview").display = False
        self.query_one("#programs-saved").display = False
        self.query_one("#programs-search", Input).focus()
        self.run_worker(self.load_programs(), group="programs-load", exclusive=True)

    def error(self, message: str):
        self.query_one("#programs-error", Static).update(Text(message))

    @on(Tabs.TabActivated, "#programs-tabs")
    def tab_activated(self, event: Tabs.TabActivated):
        saved = event.tab.id == "programs-plan-tab"
        self.query_one("#programs-saved").display = saved
        self.query_one("#programs-error").display = not saved
        self.query_one("#programs-list").display = not saved and self.browse_view == "list"
        self.query_one("#programs-preview").display = not saved and self.browse_view == "preview"
        if saved:
            self.run_worker(self.load_saved_plan(), group="programs-plan-load", exclusive=True)
        elif self.browse_view == "preview":
            self.query_one("#programs-snapshot", TextArea).focus()
        else:
            self.query_one("#programs-search", Input).focus()

    async def load_saved_plan(self):
        status = self.query_one("#programs-plan-status", Static)
        viewer = self.query_one("#programs-saved-plan", TextArea)
        viewer.load_text("")
        if self.current_session_id is None:
            status.update("Select a session with /sessions to view its saved plan.")
            return
        status.update("Loading this session's saved plan…")
        try:
            plan = await self.client.fetch_research_plan(self.current_session_id)
            if plan is None:
                status.update("This session has no saved plan. Choose a program on the Programs tab to prepare one.")
                return
            viewer.load_text(plan_text(plan))
            status.update("Saved with this session · Full snapshot and limits are restored on every turn")
            if self.query_one("#programs-tabs", Tabs).active == "programs-plan-tab":
                viewer.focus()
        except Exception as exc:
            status.update(Text(str(exc)))

    async def load_programs(self):
        try:
            self.error("")
            result = await self.client.research_request("programs/search", {"query": self.query_one("#programs-search", Input).value, "offset": self.page_offset, "limit": 25})
            self.rows = result["data"]["programs"]
            self.total = result["data"]["total"]
            table = self.query_one("#programs-table", DataTable)
            table.clear()
            for index, row in enumerate(self.rows):
                table.add_row(*(Text(str(row.get(key, ""))) for key in ("name", "platform", "handle")), key=str(index))
            self.query_one("#programs-page", Static).update(f"{self.page_offset + 1 if self.rows else 0}–{self.page_offset + len(self.rows)} of {self.total} · HuntScore order")
            self.query_one("#programs-previous", Button).disabled = self.page_offset == 0
            self.query_one("#programs-next", Button).disabled = self.page_offset + 25 >= self.total
        except Exception as exc:
            self.error(str(exc))

    @on(Input.Submitted, "#programs-search")
    def search_submitted(self):
        self.page_offset = 0
        self.run_worker(self.load_programs(), group="programs-load", exclusive=True)
        self.query_one("#programs-table", DataTable).focus()

    @on(DataTable.RowSelected, "#programs-table")
    async def program_selected(self, event: DataTable.RowSelected):
        try:
            row = self.rows[int(event.row_key.value)]
            self.error("")
            self.preview = await self.client.research_request("programs/preview", {"platform": row["platform"], "handle": row["handle"]})
            program = self.preview["program"]
            self.query_one("#programs-snapshot", TextArea).load_text(preview_text(self.preview))
            options = [(Text(str(entry.get("identifier", ""))), str(index)) for index, entry in enumerate(program.get("scope") or []) if entry.get("in_scope") is True and not entry.get("removed_at") and entry.get("identifier")]
            self.query_one("#programs-target", Select).set_options(options)
            self.query_one("#programs-reviewed", Checkbox).value = False
            self.browse_view = "preview"
            self.query_one("#programs-list").display = False
            self.query_one("#programs-preview").display = True
            self.query_one("#programs-snapshot", TextArea).focus()
            self.error(" ".join(self.preview.get("blockers", [])))
        except Exception as exc:
            self.error(str(exc))

    @on(Checkbox.Changed, "#programs-reviewed")
    def review_changed(self, event: Checkbox.Changed):
        self.query_one("#programs-save", Button).disabled = not event.value or bool((self.preview or {}).get("blockers")) or self.saving

    @on(Button.Pressed)
    async def button_pressed(self, event: Button.Pressed):
        button = event.button.id
        if button == "programs-search-button":
            self.search_submitted()
        elif button in {"programs-previous", "programs-next"}:
            self.page_offset = max(0, self.page_offset + (-25 if button == "programs-previous" else 25))
            self.run_worker(self.load_programs(), group="programs-load", exclusive=True)
        elif button == "programs-back":
            self.action_back()
        elif button == "programs-save":
            await self.save()

    async def save(self):
        if not self.preview or self.saving:
            return
        try:
            target = self.query_one("#programs-target", Select).value
            if target is Select.BLANK:
                raise ValueError("Choose an active in-scope asset.")
            self.saving = True
            self.query_one("#programs-save", Button).disabled = True
            program = self.preview["program"]
            use_current = self.query_one("#programs-current", Checkbox).value
            result = await self.client.research_request("sessions/prepare", {
                "platform": program["platform"], "handle": program["handle"],
                "session_id": self.current_session_id if use_current else self.new_session_id,
                "model": self.model, "agent": self.agent,
                "snapshot_sha256": self.preview["snapshot_sha256"], "scope_index": int(target),
                "reviewed": self.query_one("#programs-reviewed", Checkbox).value,
                "limits": {"max_steps": int(self.query_one("#programs-steps", Input).value), "turn_timeout_seconds": int(self.query_one("#programs-seconds", Input).value)},
            })
            self.dismiss(result)
        except Exception as exc:
            self.error(str(exc))
        finally:
            self.saving = False
            if self.is_mounted:
                self.query_one("#programs-save", Button).disabled = not self.query_one("#programs-reviewed", Checkbox).value or bool(self.preview.get("blockers"))

    def action_back(self):
        if self.saving:
            return
        if self.query_one("#programs-tabs", Tabs).active == "programs-plan-tab":
            self.query_one("#programs-tabs", Tabs).active = "programs-browse-tab"
        elif self.query_one("#programs-preview").display:
            self.browse_view = "list"
            self.query_one("#programs-preview").display = False
            self.query_one("#programs-list").display = True
            self.error("")
            self.query_one("#programs-table", DataTable).focus()
        else:
            self.dismiss(None)
