"""Choose a HuntDeck program and prepare a plan in a normal TUI session."""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from rich.text import Text
from textual import on
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (
    Button,
    Checkbox,
    DataTable,
    Input,
    Select,
    Static,
    Tab,
    Tabs,
    TextArea,
)

from autohunt.app.tui.screens.base import AutoHuntScreen


def readable(value: Any) -> str:
    return (
        value
        if isinstance(value, str)
        else json.dumps(value, ensure_ascii=False, indent=2)
    )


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
    for name in (
        "testing_rules",
        "requirements",
        "facts",
        "announcements",
        "bounty",
        "program_stats",
    ):
        if program.get(name) is not None:
            sections.extend([name.replace("_", " ").upper(), readable(program[name])])
    sections.append("COMPLETE SCOPE · exclusions take precedence")
    for entry in program.get("scope") or []:
        sections.extend(
            [
                f"{'IN' if entry.get('in_scope') is True else 'OUT'} · {entry.get('identifier', '')}",
                readable(entry),
            ]
        )
    return "\n\n".join(sections)


def plan_text(plan: dict[str, Any]) -> str:
    limits = plan["limits"]
    summary = (
        f"Session: {plan['session_id']}\n"
        f"Scope: {'entire active program' if plan.get('scope_mode') == 'program' else 'selected asset only'}\n"
        f"Selected asset: {plan.get('target', {}).get('identifier', 'unknown')}\n"
        f"Per-turn limits: {limits['max_steps']} steps, {limits.get('turn_timeout_seconds', 'unknown')} seconds\n\n"
        + "\n".join(
            f"{index}. {stage}" for index, stage in enumerate(plan.get("stages", []), 1)
        )
    )
    return (
        summary
        + "\n\n"
        + preview_text(
            {"program": plan["snapshot"], "retrieved_at": plan.get("created_at")}
        )
    )


class BugBountyScreen(AutoHuntScreen):
    BINDINGS = [Binding("escape", "back", "Back", show=False)]
    DEFAULT_CSS = """
    BugBountyScreen { layout: vertical; }
    BugBountyScreen #programs-header { height: auto; padding: 1 2; }
    BugBountyScreen #programs-error { height: auto; color: $error; padding: 0 2; }
    BugBountyScreen #programs-search-row { height: 3; }
    BugBountyScreen #programs-search { width: 1fr; }
    BugBountyScreen #programs-list { height: 1fr; }
    BugBountyScreen #programs-table { height: 1fr; }
    BugBountyScreen #programs-pages { height: 3; }
    BugBountyScreen #programs-page { width: 1fr; padding: 1; }
    BugBountyScreen #programs-preview { height: 1fr; }
    BugBountyScreen #programs-snapshot { height: 1fr; min-height: 8; }
    BugBountyScreen #programs-target { margin: 0 1; }
    BugBountyScreen #programs-limits { height: 3; }
    BugBountyScreen #programs-limits Static { width: auto; padding: 1; }
    BugBountyScreen #programs-limits Input { width: 12; }
    BugBountyScreen #programs-actions { height: 3; }
    BugBountyScreen #programs-tabs { height: 2; }
    BugBountyScreen #programs-saved { height: 1fr; }
    BugBountyScreen #programs-saved-plan { height: 1fr; }
    BugBountyScreen #programs-plan-status { height: auto; padding: 0 2; }
    BugBountyScreen #programs-hint { height: auto; padding: 0 2; }
    BugBountyScreen .bounty-pane { height: 1fr; padding: 0 1; }
    BugBountyScreen .bounty-pane TextArea { min-height: 8; height: 1fr; }
    BugBountyScreen .bounty-pane Horizontal { height: auto; min-height: 3; }
    BugBountyScreen .bounty-pane Input { width: 1fr; }
    BugBountyScreen .bounty-pane Button { min-width: 10; width: auto; }
    BugBountyScreen .bounty-pane Static { height: auto; }
    BugBountyScreen #bounty-summary { height: auto; padding: 1; }
    BugBountyScreen #bounty-workflow-log { min-height: 8; height: 18; }
    BugBountyScreen #bounty-record-data { height: 12; }
    BugBountyScreen #bounty-report-text { height: 24; }
    """

    def __init__(
        self,
        client,
        *,
        current_session_id: str | None,
        model: str,
        agent: str | None,
        query: str = "",
        show_workflow: bool = False,
    ):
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
        self.show_workflow = show_workflow
        self.workflow = {}
        self.workflow_loading = False
        self.displayed_config = None

    def compose_content(self):
        yield Static(
            "Bug bounty · HuntDeck\nChoose a program or view the current session’s saved plan.",
            id="programs-header",
            markup=False,
        )
        yield Tabs(
            Tab("Programs", id="programs-browse-tab"),
            Tab("Session plan", id="programs-plan-tab"),
            Tab("Workflow", id="bounty-workflow-tab"),
            Tab("Resources", id="bounty-resources-tab"),
            Tab("Coverage", id="bounty-coverage-tab"),
            Tab("Findings & report", id="bounty-report-tab"),
            Tab("Follow-up", id="bounty-followup-tab"),
            Tab("Tools & skills", id="bounty-components-tab"),
            active="programs-browse-tab",
            id="programs-tabs",
        )
        yield Static("", id="programs-error", markup=False)
        with Vertical(id="programs-list"):
            with Horizontal(id="programs-search-row"):
                yield Input(
                    value=self.initial_query,
                    placeholder="Search HuntDeck programs…",
                    id="programs-search",
                )
                yield Button("Search", id="programs-search-button")
            yield DataTable(id="programs-table", cursor_type="row")
            with Horizontal(id="programs-pages"):
                yield Button("Previous", id="programs-previous")
                yield Static("Loading…", id="programs-page", markup=False)
                yield Button("Next", id="programs-next")
        with VerticalScroll(id="programs-preview"):
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="programs-snapshot"
            )
            yield Select(
                [], prompt="Choose an initial reference (optional for full-program scope)", id="programs-target"
            )
            yield Checkbox(
                "Recon and test the entire active program scope (selected asset is the initial reference)",
                value=True, id="programs-full-scope",
            )
            with Horizontal(id="programs-limits"):
                yield Static("Steps per turn")
                yield Input("100", type="integer", id="programs-steps")
                yield Static("Seconds per turn")
                yield Input("900", type="integer", id="programs-seconds")
            yield Checkbox(
                "Use current session"
                + (
                    f" ({self.current_session_id[:8]})"
                    if self.current_session_id
                    else " (none selected)"
                ),
                id="programs-current",
                disabled=self.current_session_id is None,
            )
            yield Checkbox(
                "I reviewed the policy, exclusions, scope and freshness above",
                id="programs-reviewed",
            )
            with Horizontal(id="programs-actions"):
                yield Button("Back to programs", id="programs-back")
                yield Button(
                    "Save plan and open session",
                    id="programs-save",
                    variant="primary",
                    disabled=True,
                )
        with Vertical(id="programs-saved"):
            yield Static("", id="programs-plan-status", markup=False)
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="programs-saved-plan"
            )
        with VerticalScroll(id="bounty-workflow", classes="bounty-pane"):
            yield Static(
                "Prepare a plan on Programs, then review these limits and start.",
                id="bounty-summary",
                markup=False,
            )
            with Horizontal():
                yield Button("Start", id="bounty-start", variant="primary")
                yield Button("Pause", id="bounty-pause")
                yield Button("Resume", id="bounty-resume")
                yield Button("Stop", id="bounty-stop", variant="error")
                yield Button("Apply limits", id="bounty-limits")
                yield Button("Refresh", id="bounty-refresh")
            yield Static(
                "Campaign limits: total model steps · target requests · seconds · maximum assets"
            )
            with Horizontal():
                yield Input("600", type="integer", id="bounty-total-steps")
                yield Input("1000", type="integer", id="bounty-requests")
                yield Input("14400", type="integer", id="bounty-duration")
                yield Input("1000", type="integer", id="bounty-assets")
            yield Static(
                "Requests per second · steps per stage · seconds per stage (also capped by the saved plan)"
            )
            with Horizontal():
                yield Input("1", type="number", id="bounty-rate")
                yield Input("50", type="integer", id="bounty-stage-steps")
                yield Input("900", type="integer", id="bounty-stage-seconds")
            yield Input(
                "",
                placeholder="Optional branches: source, packages, android, binary, dotnet, ai",
                id="bounty-branches",
            )
            yield Input(
                "authentication,authorization,input-handling,business-logic,client-side",
                placeholder="Required coverage classes",
                id="bounty-tests",
            )
            yield Input(
                "{}",
                placeholder='Required program headers, e.g. {"X-Research":"name"}',
                id="bounty-headers",
            )
            yield Checkbox(
                "Permit state-changing requests using my owned test accounts/data",
                id="bounty-mutations",
            )
            yield Checkbox(
                "I reviewed the saved policy, scope, allowed tests and workflow limits",
                id="bounty-reviewed",
            )
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="bounty-workflow-log"
            )
        with VerticalScroll(id="bounty-resources", classes="bounty-pane"):
            yield Static(
                "Pause before editing. Actors use private .env variable references; never paste passwords here. Artifacts must be authorized local files/directories."
            )
            yield Select(
                [
                    (x, x)
                    for x in (
                        "actor",
                        "asset",
                        "artifact",
                        "object",
                        "operation",
                        "coverage",
                        "finding",
                        "report_link",
                        "execution-reconciliation",
                    )
                ],
                value="actor",
                allow_blank=False,
                id="bounty-record-kind",
            )
            yield TextArea(
                '{"id":"account-a","role":"user","origin":"https://app.example.com","headers_env":{"Authorization":"TARGET_TOKEN_A"}}',
                show_line_numbers=False,
                id="bounty-record-data",
            )
            yield Button("Save resource", id="bounty-record-save")
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="bounty-resources-text"
            )
        with Vertical(id="bounty-coverage", classes="bounty-pane"):
            yield Static(
                "Operations × actors × required tests. Blocked and untested work prevents full completion."
            )
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="bounty-coverage-text"
            )
        with VerticalScroll(id="bounty-report", classes="bounty-pane"):
            yield Static(
                "Review the exact report and evidence manifest. Approval is local; nothing is submitted automatically."
            )
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="bounty-report-text"
            )
            yield Checkbox(
                "I reviewed this exact report version and its execution evidence",
                id="bounty-report-reviewed",
            )
            yield Button(
                "Approve report bundle", id="bounty-approve", variant="primary"
            )
        with Vertical(id="bounty-followup", classes="bounty-pane"):
            yield Static(
                "Link a manually submitted report in Resources using platform and report_id. HuntDeck owns synchronization; follow-ups stay drafts."
            )
            yield Button("Refresh HuntDeck report status", id="bounty-sync")
            yield TextArea(
                "", read_only=True, show_line_numbers=False, id="bounty-followup-text"
            )
        with Vertical(id="bounty-components", classes="bounty-pane"):
            yield Input(placeholder="Filter capabilities, tools, skills or blockers…", id="bounty-component-filter")
            yield Button("Refresh tool coverage", id="bounty-components-refresh")
            yield TextArea("Open this tab to load registered components and their prerequisites.", read_only=True, show_line_numbers=False, id="bounty-components-text")
        yield Static(
            "Esc back · Tab move · Enter search/select · Saving a plan prepares the session",
            id="programs-hint",
            markup=False,
        )

    def on_mount(self):
        super().on_mount()
        table = self.query_one("#programs-table", DataTable)
        table.add_columns("Program", "Platform", "Handle")
        self.query_one("#programs-preview").display = False
        self.query_one("#programs-saved").display = False
        for name in ("workflow", "resources", "coverage", "report", "followup", "components"):
            self.query_one("#bounty-" + name).display = False
        self.set_interval(3, self.poll_workflow)
        if self.show_workflow:
            self.query_one("#programs-tabs", Tabs).active = "bounty-workflow-tab"
        if self.show_workflow:
            self.query_one("#bounty-start", Button).focus()
        else:
            self.query_one("#programs-search", Input).focus()
        self.run_worker(self.load_programs(), group="programs-load", exclusive=True)

    def error(self, message: str):
        self.query_one("#programs-error", Static).update(Text(message))

    @on(Tabs.TabActivated, "#programs-tabs")
    def tab_activated(self, event: Tabs.TabActivated):
        workflow_tab = (event.tab.id or "").startswith("bounty-")
        for name in ("workflow", "resources", "coverage", "report", "followup", "components"):
            self.query_one("#bounty-" + name).display = (
                event.tab.id == "bounty-" + name + "-tab"
            )
        if workflow_tab:
            for name in ("list", "preview", "saved"):
                self.query_one("#programs-" + name).display = False
            self.query_one("#programs-error").display = True
            components = event.tab.id == "bounty-components-tab"
            self.run_worker(self.load_components() if components else self.load_workflow(), group="bounty-components" if components else "bounty-refresh", exclusive=True)
            return
        saved = event.tab.id == "programs-plan-tab"
        self.query_one("#programs-saved").display = saved
        self.query_one("#programs-error").display = not saved
        self.query_one("#programs-list").display = (
            not saved and self.browse_view == "list"
        )
        self.query_one("#programs-preview").display = (
            not saved and self.browse_view == "preview"
        )
        if saved:
            self.run_worker(
                self.load_saved_plan(), group="programs-plan-load", exclusive=True
            )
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
                status.update(
                    "This session has no saved plan. Choose a program on the Programs tab to prepare one."
                )
                return
            viewer.load_text(plan_text(plan))
            status.update(
                "Saved with this session · Full snapshot and limits are restored on every turn"
            )
            if self.query_one("#programs-tabs", Tabs).active == "programs-plan-tab":
                viewer.focus()
        except Exception as exc:
            status.update(Text(str(exc)))

    @on(Input.Submitted, "#bounty-component-filter")
    async def component_filter(self):
        await self.load_components()

    async def load_components(self):
        if not self.current_session_id:
            self.error("Prepare a program session first.")
            return
        try:
            result = await self.client.bugbounty_request(self.current_session_id, "components")
            query = self.query_one("#bounty-component-filter", Input).value.casefold()
            rows = [r for r in result["components"] if not query or query in json.dumps(r).casefold()]
            lines = ["Component availability is not proof of execution.", "Totals: " + json.dumps(result["totals"], sort_keys=True), "MCP exports fully enumerated: " + str(result["enumeration_complete"]), ""]
            lines += [f"{r['kind']} · {r['id']} · {r['status']} · {r.get('route') or '—'} · {r.get('reason', '')}" for r in rows]
            lines += ["", "BBOT module setup (per root)"]
            lines += [f"{', '.join(r.get('roots', []))} · {r['name']} · {r['status']} · {r.get('reason', '')}" for r in result.get("recon_modules", []) if not query or query in json.dumps(r).casefold()]
            lines += ["", "BBOT discoveries (observation is not testing permission)"]
            lines += [f"{r['value']} · {r['authorization']} · {r['resolution']} · {r['module']}" for r in result.get("discoveries", []) if not query or query in json.dumps(r).casefold()]
            lines += ["", f"Recorded native/skill executions: {len(result.get('usage', []))}", f"Scope entries: {len(result.get('scope', []))}", f"Saved discoveries: {len(result.get('deferred_discoveries', []))}"]
            self.query_one("#bounty-components-text", TextArea).load_text("\n".join(lines))
        except Exception as exc:
            self.error(str(exc))

    async def load_programs(self):
        try:
            self.error("")
            result = await self.client.research_request(
                "programs/search",
                {
                    "query": self.query_one("#programs-search", Input).value,
                    "offset": self.page_offset,
                    "limit": 25,
                },
            )
            self.rows = result["data"]["programs"]
            self.total = result["data"]["total"]
            table = self.query_one("#programs-table", DataTable)
            table.clear()
            for index, row in enumerate(self.rows):
                table.add_row(
                    *(
                        Text(str(row.get(key, "")))
                        for key in ("name", "platform", "handle")
                    ),
                    key=str(index),
                )
            self.query_one("#programs-page", Static).update(
                f"{self.page_offset + 1 if self.rows else 0}–{self.page_offset + len(self.rows)} of {self.total} · HuntScore order"
            )
            self.query_one("#programs-previous", Button).disabled = (
                self.page_offset == 0
            )
            self.query_one("#programs-next", Button).disabled = (
                self.page_offset + 25 >= self.total
            )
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
            self.preview = await self.client.research_request(
                "programs/preview",
                {"platform": row["platform"], "handle": row["handle"]},
            )
            program = self.preview["program"]
            self.query_one("#programs-snapshot", TextArea).load_text(
                preview_text(self.preview)
            )
            options = [
                (Text(str(entry.get("identifier", ""))), str(index))
                for index, entry in enumerate(program.get("scope") or [])
                if entry.get("in_scope") is True
                and not entry.get("removed_at")
                and entry.get("identifier")
            ]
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
        self.query_one("#programs-save", Button).disabled = (
            not event.value or bool((self.preview or {}).get("blockers")) or self.saving
        )

    @on(Button.Pressed)
    async def button_pressed(self, event: Button.Pressed):
        button = event.button.id
        if button == "bounty-components-refresh":
            await self.load_components()
            return
        if button and button.startswith("bounty-"):
            await self.workflow_action(button)
            return
        if button == "programs-search-button":
            self.search_submitted()
        elif button in {"programs-previous", "programs-next"}:
            self.page_offset = max(
                0, self.page_offset + (-25 if button == "programs-previous" else 25)
            )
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
                if self.query_one("#programs-full-scope", Checkbox).value:
                    target = next((str(i) for i, row in enumerate(self.preview["program"].get("scope") or []) if row.get("in_scope") is True and not row.get("removed_at") and row.get("identifier")), Select.BLANK)
                if target is Select.BLANK:
                    raise ValueError("Choose an active in-scope asset.")
            self.saving = True
            self.query_one("#programs-save", Button).disabled = True
            program = self.preview["program"]
            use_current = self.query_one("#programs-current", Checkbox).value
            result = await self.client.research_request(
                "sessions/prepare",
                {
                    "platform": program["platform"],
                    "handle": program["handle"],
                    "session_id": self.current_session_id
                    if use_current
                    else self.new_session_id,
                    "model": self.model,
                    "agent": self.agent,
                    "snapshot_sha256": self.preview["snapshot_sha256"],
                    "authorization_sha256": self.preview.get("authorization_sha256"),
                    "scope_sha256": self.preview["scope_bindings"][int(target)]
                    if self.preview.get("scope_bindings")
                    else None,
                    "scope_index": int(target),
                    "scope_mode": "program" if self.query_one("#programs-full-scope", Checkbox).value else "asset",
                    "reviewed": self.query_one("#programs-reviewed", Checkbox).value,
                    "limits": {
                        "max_steps": int(
                            self.query_one("#programs-steps", Input).value
                        ),
                        "turn_timeout_seconds": int(
                            self.query_one("#programs-seconds", Input).value
                        ),
                    },
                },
            )
            self.dismiss(result)
        except Exception as exc:
            self.error(str(exc))
        finally:
            self.saving = False
            if self.is_mounted:
                self.query_one("#programs-save", Button).disabled = not self.query_one(
                    "#programs-reviewed", Checkbox
                ).value or bool(self.preview.get("blockers"))

    @on(Select.Changed, "#bounty-record-kind")
    def resource_kind_changed(self, event: Select.Changed):
        examples = {
            "actor": {
                "id": "account-a",
                "role": "user",
                "origin": "https://app.example.com",
                "headers_env": {"Authorization": "TARGET_TOKEN_A"},
            },
            "asset": {"url": "https://app.example.com/", "source": "operator-reviewed"},
            "artifact": {
                "path": "/absolute/path/to/authorized/source",
                "description": "Authorized source or artifact",
            },
            "object": {
                "actor": "account-a",
                "creation_evidence": "execution-evidence-id",
                "description": "Owned test object",
            },
            "operation": {
                "url": "https://app.example.com/",
                "method": "GET",
                "description": "Business operation",
                "auth_required": True,
                "actors": ["account-a"],
            },
            "coverage": {
                "operation": "operation-id",
                "actor": "anonymous",
                "test": "authentication",
                "status": "excluded",
                "reason": "State the actual program rule here",
            },
            "finding": {
                "url": "https://app.example.com/",
                "title": "Finding title",
                "description": "Observed behavior",
                "impact": "Demonstrated impact",
                "prerequisites": "Realistic attacker access",
                "reproduction_steps": ["Exact reproducible step"],
                "evidence": ["execution-evidence-id"],
            },
            "report_link": {
                "platform": "hackerone",
                "report_id": "platform-report-key",
                "finding_ids": ["report-ready-finding-id"],
            },
            "execution-reconciliation": {
                "execution": "execution-id",
                "outcome": "completed",
                "reason": "How the outcome was verified",
                "evidence": ["execution-evidence-id"],
            },
        }
        if event.value in examples:
            self.query_one("#bounty-record-data", TextArea).load_text(
                json.dumps(examples[event.value], indent=2)
            )

    def poll_workflow(self):
        active = self.query_one("#programs-tabs", Tabs).active or ""
        if active.startswith("bounty-") and active != "bounty-components-tab" and not self.workflow_loading:
            self.run_worker(
                self.load_workflow(), group="bounty-refresh", exclusive=True
            )

    async def load_workflow(self):
        if not self.current_session_id:
            self.error("Save a selected program plan before starting the workflow.")
            return
        self.workflow_loading = True
        try:
            view = await self.client.bugbounty_request(self.current_session_id)
            displayed_digest = self.workflow.get("displayed_digest")
            self.workflow = view
            self.current_session_id = view.get(
                "parent_session_id", self.current_session_id
            )
            self.workflow["displayed_digest"] = displayed_digest
            campaign = view.get("campaign") or {}
            config = campaign.get("config")
            config_key = json.dumps(config, sort_keys=True) if config else None
            if config and config_key != self.displayed_config:
                for field, name in {
                    "max_steps": "total-steps",
                    "max_requests": "requests",
                    "duration_seconds": "duration",
                    "max_assets": "assets",
                    "requests_per_second": "rate",
                    "stage_steps": "stage-steps",
                    "stage_seconds": "stage-seconds",
                }.items():
                    self.query_one("#bounty-" + name, Input).value = str(
                        config["limits"][field]
                    )
                for name, value in {
                    "branches": ",".join(config["branches"]),
                    "tests": ",".join(config["required_tests"]),
                    "headers": json.dumps(config["required_headers"]),
                }.items():
                    widget = self.query_one("#bounty-" + name, Input)
                    widget.value, widget.disabled = value, True
                mutations = self.query_one("#bounty-mutations", Checkbox)
                mutations.value, mutations.disabled = config["allow_mutations"], True
                self.query_one("#bounty-reviewed", Checkbox).value = False
                self.displayed_config = config_key
            summary = (
                "Ready to start"
                if not campaign
                else f"{campaign['status'].upper()} · {campaign.get('model', self.model)} · {campaign.get('steps', 0)} model steps · {campaign.get('requests', 0)} requests · {campaign.get('reason', '')}"
            )
            if campaign.get("ctf"):
                count = len(view.get("records", {}).get("ctf_flag", []))
                summary += f" · {campaign['ctf']['lab']} · {count}/4 flags verified in this evaluation"
            self.query_one("#bounty-summary", Static).update(Text(summary))
            lines = [
                f"{j['stage']} · {j['status']} · {j.get('asset', '')}"
                + (
                    f" · {len(j['operations'])} operations"
                    if j.get("operations")
                    else ""
                )
                + f" · child {j.get('child') or '—'}"
                for j in view.get("jobs", [])
            ]
            lines += [
                f"{e['at']} · {e['kind']} · {json.dumps(e['data'], ensure_ascii=False)}"
                for e in view.get("events", [])
            ]
            self.query_one("#bounty-workflow-log", TextArea).load_text("\n".join(lines))
            records = view.get("records", {})
            for pane, data in {
                "resources": {
                    k: records.get(k, [])
                    for k in ("actor", "asset", "artifact", "object", "execution")
                },
                "coverage": {
                    "operations": records.get("operation", []),
                    "coverage": records.get("coverage", []),
                    "unresolved": view.get("coverage_gaps", []),
                },
                "followup": {
                    k: records.get(k, []) for k in ("report_link", "followup", "lesson")
                },
            }.items():
                self.query_one("#bounty-" + pane + "-text", TextArea).load_text(
                    json.dumps(data, ensure_ascii=False, indent=2)
                )
            report = {k: records.get(k, []) for k in ("finding", "receipt", "evidence")}
            if campaign.get("bundle"):
                bundle = await self.client.bugbounty_request(
                    self.current_session_id, "bundle"
                )
                report_text = (
                    bundle["report_text"]
                    + "\n\nCOMPLETE MANIFEST\n"
                    + json.dumps(bundle["manifest"], ensure_ascii=False, indent=2)
                )
                if self.workflow.get("displayed_digest") != bundle["digest"]:
                    self.query_one("#bounty-report-reviewed", Checkbox).value = False
                self.workflow["displayed_digest"] = bundle["digest"]
            else:
                report_text = json.dumps(report, ensure_ascii=False, indent=2)
            self.query_one("#bounty-report-text", TextArea).load_text(report_text)
            for action, enabled in {
                "start": not campaign,
                "pause": campaign.get("status") == "running",
                "resume": campaign.get("status") in {"paused", "blocked", "cancelled"},
                "stop": campaign.get("status") == "running",
                "limits": campaign.get("status") in {"paused", "blocked", "cancelled"}
                and not campaign.get("approval")
                and not records.get("report_link"),
                "approve": campaign.get("status") == "review",
            }.items():
                self.query_one("#bounty-" + action, Button).disabled = not enabled
        except Exception as exc:
            self.error(str(exc))
        finally:
            self.workflow_loading = False

    def requested_limits(self):
        value = lambda name: self.query_one("#bounty-" + name, Input).value
        return {
            "max_steps": int(value("total-steps")),
            "max_requests": int(value("requests")),
            "duration_seconds": int(value("duration")),
            "max_assets": int(value("assets")),
            "requests_per_second": float(value("rate")),
            "stage_steps": int(value("stage-steps")),
            "stage_seconds": int(value("stage-seconds")),
        }

    async def workflow_action(self, button):
        if not self.current_session_id:
            self.error("Prepare a program plan first.")
            return
        try:
            self.error("")
            if button == "bounty-refresh":
                await self.load_workflow()
                return
            action = button.removeprefix("bounty-")
            payload = {}
            if action == "start":
                value = lambda name: self.query_one("#bounty-" + name, Input).value
                payload = {
                    "reviewed": self.query_one("#bounty-reviewed", Checkbox).value,
                    "allow_mutations": self.query_one(
                        "#bounty-mutations", Checkbox
                    ).value,
                    "branches": [
                        v.strip() for v in value("branches").split(",") if v.strip()
                    ],
                    "required_tests": [
                        v.strip() for v in value("tests").split(",") if v.strip()
                    ],
                    "required_headers": json.loads(value("headers")),
                    "limits": self.requested_limits(),
                }
            elif action == "limits":
                payload = {
                    "reviewed": self.query_one("#bounty-reviewed", Checkbox).value,
                    "limits": self.requested_limits(),
                }
            elif action in {"pause", "resume", "stop"}:
                action = "control/" + action
            elif action == "record-save":
                action = "records"
                payload = {
                    "kind": self.query_one("#bounty-record-kind", Select).value,
                    "data": json.loads(
                        self.query_one("#bounty-record-data", TextArea).text
                    ),
                }
                if payload["kind"] == "execution-reconciliation":
                    action, payload = "reconcile", payload["data"]
            elif action == "approve":
                action = "review"
                payload = {
                    "reviewed": self.query_one(
                        "#bounty-report-reviewed", Checkbox
                    ).value,
                    "bundle_digest": (self.workflow.get("campaign") or {})
                    .get("bundle", {})
                    .get("digest", ""),
                }
            await self.client.bugbounty_request(
                self.current_session_id, action, payload
            )
            await self.load_workflow()
        except Exception as exc:
            self.error(str(exc))

    def action_back(self):
        if self.saving:
            return
        if (self.query_one("#programs-tabs", Tabs).active or "").startswith("bounty-"):
            self.dismiss(None)
        elif self.query_one("#programs-tabs", Tabs).active == "programs-plan-tab":
            self.query_one("#programs-tabs", Tabs).active = "programs-browse-tab"
        elif self.query_one("#programs-preview").display:
            self.browse_view = "list"
            self.query_one("#programs-preview").display = False
            self.query_one("#programs-list").display = True
            self.error("")
            self.query_one("#programs-table", DataTable).focus()
        else:
            self.dismiss(None)
