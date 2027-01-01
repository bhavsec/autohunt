"""Exercise program selection, snapshot persistence, resume and the real TUI picker."""

import asyncio
import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
from uuid import uuid4

import httpx
from autohunt.app.server import research
from autohunt.app.server.app import SessionRuntime
from autohunt.app.server.session_hydrator import SessionHydrator
from autohunt.app.tui.screens.bugbounty import BugBountyScreen
from autohunt.capabilities.huntdeck.mcp.huntdeck import HuntDeckClient
from autohunt.storage import Storage
from fastapi import FastAPI
from textual.app import App
from textual.widgets import Checkbox, DataTable, Select, TextArea


def fixture_program():
    return {
        "platform": "hackerone", "handle": "acme", "name": "Acme", "state": "open",
        "url": "https://example.com/programs/acme", "private": True,
        "brief": {"policy": "Complete policy: " + "x" * 6000, "scope_exclusions": "Do not test excluded.example.com"},
        "testing_rules": {"rate_limit_per_second": 2, "header": "X-Research: acme", "no_automation": False},
        "program_stats": {"rewards": {"high": "Published synthetic reward rule"}},
        "scope_checked_at": "2026-12-31T00:00:00Z", "scope_synced_at": "2026-12-30T23:00:00Z",
        "scope": [
            {"identifier": "app.example.com", "asset_type": "domain", "in_scope": True, "bounty_eligible": True},
            {"identifier": "excluded.example.com", "asset_type": "domain", "in_scope": False},
        ],
        "disclosed_reports": {"reports": [{"title": "Independent feed"}]},
        "numbers": {"value": None},
    }


class FixtureRuntime:
    def __init__(self, storage):
        self.instance = SimpleNamespace(storage=storage, can_sync=False)
        self.capability_registry = SimpleNamespace(capabilities={"huntdeck": object()})
        self.sessions = {}
        self.system_prompt_append = None
        self.ensure_working_directory = Mock()

    def create_session(self, session_id, model=None, agent=None):
        session = SessionRuntime(session_id, model=model, enable_project_memory_preload=False)
        session._agent_name_override = agent
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id):
        if session_id in self.sessions:
            return self.sessions[session_id]
        record = self.instance.storage.session_store.get_session(session_id)
        if record is None:
            return None
        hydrator = SessionHydrator(
            self.sessions, lambda cap, agent: (cap, None, None), lambda: None,
            lambda *args, **kwargs: SessionRuntime(*args, enable_project_memory_preload=False, **kwargs),
        )
        return hydrator.hydrate_record(record)


class ResearchApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.storage = Storage(cache=Path(self.temp.name))
        self.runtime = FixtureRuntime(self.storage)
        self.program = fixture_program()
        self.calls = []
        self.identity = str(uuid4())
        self.patchers = [
            patch("autohunt.app.server.app.get_state", side_effect=lambda: self.runtime),
            patch("autohunt._get_default_instance", side_effect=lambda: self.runtime.instance),
            patch.object(SessionRuntime, "_get_api_context", return_value=None),
            patch.dict(os.environ, {"HUNTDECK_BASE_URL": "http://huntdeck.test"}),
        ]
        for patcher in self.patchers:
            patcher.start(); self.addCleanup(patcher.stop)
        def factory():
            return HuntDeckClient(httpx.AsyncClient(base_url="http://huntdeck.test", transport=httpx.MockTransport(self.respond)))
        patcher = patch("autohunt.capabilities.huntdeck.mcp.huntdeck.HuntDeckClient", side_effect=factory)
        patcher.start(); self.addCleanup(patcher.stop)
        app = FastAPI()
        app.include_router(research.router)
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://runtime.test")
        self.addAsyncCleanup(self.client.aclose)

    def respond(self, request):
        self.calls.append(request)
        if request.url.path == "/healthz":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/api/v1/openapi.json":
            filters = [{"in": "query", "name": key, "schema": {"type": kind}} for key, kind in [("q", "string"), ("state", "string"), ("sort", "string"), ("limit", "integer"), ("offset", "integer")]]
            return httpx.Response(200, json={"paths": {"/api/v1/programs": {"get": {}}, "/api/v2/programs": {"get": {"parameters": filters}}, "/api/v2/programs/{platform}/{handle}": {"get": {}}}})
        if request.url.path == "/api/v2/programs":
            return httpx.Response(200, json={"total": 1, "programs": [self.program]})
        return httpx.Response(200, json=self.program)

    async def preview(self):
        response = await self.client.post('/api/research/programs/preview', json={"platform": "hackerone", "handle": "acme"})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    async def payload(self, **overrides):
        view = await self.preview()
        return {"platform": "hackerone", "handle": "acme", "snapshot_sha256": view["snapshot_sha256"], "session_id": self.identity, "scope_index": 0, "reviewed": True, "model": "opencode-go/account-1/deepseek-v4.1-flash", "agent": "web-security", "limits": {"max_steps": 7, "turn_timeout_seconds": 60}, **overrides}

    async def prepare(self, payload=None):
        return await self.client.post('/api/research/sessions/prepare', json=payload if payload is not None else await self.payload())

    async def test_complete_snapshot_is_saved_in_normal_session_without_starting_work(self):
        response = await self.prepare()
        self.assertEqual(response.status_code, 200, response.text)
        plan = response.json()["plan"]
        path = self.storage.session_path(self.identity)/'research/plan.json'
        self.assertEqual(plan, json.loads(path.read_text()))
        self.assertEqual(plan['snapshot']['brief'], self.program['brief'])
        self.assertEqual(plan['snapshot']['scope'], self.program['scope'])
        self.assertEqual(plan['snapshot']['testing_rules'], self.program['testing_rules'])
        self.assertEqual(plan['snapshot']['program_stats'], self.program['program_stats'])
        self.assertEqual(plan['snapshot']['scope_checked_at'], self.program['scope_checked_at'])
        self.assertNotIn('disclosed_reports', plan['snapshot'])
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)
        self.assertIsNotNone(self.storage.session_store.get_session(self.identity))
        self.assertEqual(len(self.runtime.sessions), 1)
        session = self.runtime.sessions[self.identity]
        self.assertEqual(len(session.trajectory.messages), 0)
        self.assertFalse(session.is_busy)
        self.assertTrue(all(call.method == 'GET' and call.url.host == 'huntdeck.test' for call in self.calls))

    async def test_restart_hydrates_same_session_and_restores_snapshot_and_limits_offline(self):
        self.assertEqual((await self.prepare()).status_code, 200)
        self.runtime = FixtureRuntime(self.storage)
        with patch.object(HuntDeckClient, 'query', side_effect=AssertionError('Offline resume must not query HuntDeck')):
            response = await self.client.get('/api/research/sessions/'+self.identity)
        self.assertEqual(response.status_code, 200, response.text)
        plan = response.json()['plan']
        self.assertEqual(plan['session_id'], self.identity)
        self.assertEqual(plan['limits']['max_steps'], 7)
        self.assertIn(self.program['brief']['policy'], research.context(plan, self.storage.session_path(self.identity)))
        self.assertEqual(self.runtime.sessions[self.identity].model, 'opencode-go/account-1/deepseek-v4.1-flash')

    async def test_retries_are_idempotent_and_cannot_replace_program_or_target(self):
        payload = await self.payload()
        first = await self.prepare(payload)
        second = await self.prepare(payload)
        self.assertEqual(first.json()['plan'], second.json()['plan'])
        self.program['scope'].append({"identifier": "other.example.com", "in_scope": True})
        response = await self.prepare(await self.payload(scope_index=2))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(research.read_plan(self.storage.session_path(self.identity), self.identity), first.json()['plan'])
        self.assertEqual(len(self.runtime.sessions), 1)

    async def test_policy_change_after_preview_rejects_save_before_creating_a_session(self):
        payload = await self.payload()
        self.program['brief']['policy'] += ' A new constraint.'
        response = await self.prepare(payload)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.runtime.sessions, {})

    async def test_poll_metadata_changes_preserve_review_and_idempotent_binding(self):
        payload = await self.payload()
        payload['authorization_sha256'] = research.authorization_digest(research.snapshot(self.program))
        payload['scope_sha256'] = research.scope_digest(self.program['scope'][0])
        self.program['last_seen_at'] = '2027-01-01T01:00:00Z'
        response = await self.prepare(payload)
        self.assertEqual(response.status_code, 200, response.text)
        first = response.json()['plan']
        self.assertEqual(first['snapshot']['last_seen_at'], self.program['last_seen_at'])
        self.assertNotEqual(first['snapshot_sha256'], payload['snapshot_sha256'])
        self.program['last_synced_at'] = '2027-01-01T02:00:00Z'
        response = await self.prepare(payload)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['plan'], first)
        self.assertEqual(len(self.runtime.sessions), 1)

    async def test_scope_reordering_keeps_the_selected_asset_and_legacy_selection_fails_closed(self):
        self.program['scope'].append({'identifier': 'different.example.com', 'in_scope': True})
        payload = await self.payload()
        selected = copy.deepcopy(self.program['scope'][0])
        payload['authorization_sha256'] = research.authorization_digest(research.snapshot(self.program))
        self.program['scope'][0], self.program['scope'][2] = self.program['scope'][2], self.program['scope'][0]
        response = await self.prepare(payload)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(self.runtime.sessions, {})
        payload['scope_sha256'] = research.scope_digest(selected)
        response = await self.prepare(payload)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['plan']['target'], selected)
        self.assertNotEqual(response.json()['plan']['target'], self.program['scope'][0])

    async def test_authorization_review_still_blocks_changed_policy_and_active_scope(self):
        original = copy.deepcopy(self.program)
        for field in ('policy', 'scope', 'instruction', 'testing_rules'):
            self.program = copy.deepcopy(original)
            payload = await self.payload()
            payload['authorization_sha256'] = research.authorization_digest(research.snapshot(self.program))
            self.program['last_seen_at'] = '2027-01-01T01:00:00Z'
            if field == 'policy': self.program['brief']['policy'] += ' New restriction.'
            elif field == 'scope': self.program['scope'][0]['in_scope'] = False
            elif field == 'instruction': self.program['scope'][0]['instruction'] = 'Only approved test accounts.'
            else: self.program['testing_rules'] = {'no_automation': True}
            with self.subTest(field=field):
                response = await self.prepare(payload)
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(self.runtime.sessions, {})

    async def test_selection_review_scope_and_limit_requirements(self):
        for changes in ({'reviewed': False}, {'scope_index': 1}, {'scope_index': 99}, {'limits': {'max_steps': 0}}, {'limits': {'turn_timeout_seconds': 0}}, {'limits': {'max_steps': True}}):
            with self.subTest(changes=changes):
                response = await self.prepare(await self.payload(**changes))
                self.assertEqual(response.status_code, 422, response.text)
                self.assertEqual(self.runtime.sessions, {})

    async def test_current_exclusion_blocks_selection_but_retired_exclusion_does_not(self):
        exclusion = {"identifier": self.program['scope'][0]['identifier'], "in_scope": False}
        self.program['scope'].append(exclusion)
        response = await self.prepare()
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.runtime.sessions, {})
        exclusion['removed_at'] = '2026-12-01T00:00:00Z'
        response = await self.prepare()
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['plan']['target']['identifier'], exclusion['identifier'])

    async def test_incomplete_or_unavailable_policy_scope_and_freshness_are_blocked(self):
        original = copy.deepcopy(self.program)
        for changes in ({'state': 'paused'}, {'scope': None}, {'brief': {}}, {'scope_unavailable_at': '2026-12-31T01:00:00Z'}, {'scope_checked_at': None, 'scope_synced_at': None}):
            self.program = {**copy.deepcopy(original), **changes}
            with self.subTest(changes=changes):
                response = await self.prepare()
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(self.runtime.sessions, {})

    async def test_existing_session_preserves_model_agent_and_messages(self):
        session = self.runtime.create_session(self.identity, model='openai/selected-model', agent='selected-agent')
        session.title = 'Keep this title'
        from autohunt.agents.trajectory import trajectory_from_openai_format
        session._trajectory = trajectory_from_openai_format([{'role':'user','content':'Keep this conversation'}])
        response = await self.prepare()
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(session.model, 'openai/selected-model')
        self.assertEqual(session.agent_name, 'selected-agent')
        self.assertEqual(session.title, 'Keep this title')
        self.assertEqual(session.trajectory.messages[0].content, 'Keep this conversation')

    async def test_busy_session_cannot_be_bound(self):
        session = self.runtime.create_session(self.identity)
        task = asyncio.create_task(asyncio.Event().wait())
        session.turn_coordinator._processing_task = task
        try:
            response = await self.prepare()
            self.assertEqual(response.status_code, 409)
            self.assertFalse((self.storage.session_path(self.identity)/'research/plan.json').exists())
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    async def test_damaged_plan_fails_closed_on_resume(self):
        self.assertEqual((await self.prepare()).status_code, 200)
        path = self.storage.session_path(self.identity)/'research/plan.json'
        data = json.loads(path.read_text()); data['limits']['max_steps'] = 999
        path.write_text(json.dumps(data))
        response = await self.client.get('/api/research/sessions/'+self.identity)
        self.assertEqual(response.status_code, 409)

    async def test_crash_after_manifest_write_still_leaves_a_resumable_session(self):
        original = SessionRuntime._persist_state
        attempts = 0
        def fail_final_metadata(session, **kwargs):
            nonlocal attempts
            attempts += 1
            if attempts == 2:
                raise OSError('Simulated interrupted final metadata update')
            return original(session, **kwargs)
        with patch.object(SessionRuntime, '_persist_state', new=fail_final_metadata):
            with self.assertRaisesRegex(OSError, 'Simulated interrupted'):
                await self.prepare()
        self.runtime = FixtureRuntime(self.storage)
        response = await self.client.get('/api/research/sessions/'+self.identity)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['plan']['limits']['max_steps'], 7)

    async def test_search_is_paged_and_reads_only_the_existing_huntdeck(self):
        response = await self.client.post('/api/research/programs/search', json={'query':'acme','offset':25,'limit':25})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.calls[-1].url.params['q'], 'acme')
        self.assertEqual(self.calls[-1].url.params['offset'], '25')

    async def test_agent_creation_restores_complete_policy_and_clamps_steps(self):
        self.assertEqual((await self.prepare()).status_code, 200)
        session = self.runtime.sessions[self.identity]
        agent = Mock(max_steps=1000)
        agent._resolve_engine.return_value = None
        with patch('autohunt.app.server.app.create_agent', return_value=agent) as create, patch('autohunt.app.server.app.model_resolution.build_turn_generator', return_value='openai/test'), patch.object(session, '_wire_server_tools'), patch.object(session, '_project_memory_toolset', return_value=None):
            session._create_agent()
        self.assertEqual(agent.max_steps, 7)
        self.assertIn(self.program['brief']['policy'], create.call_args.kwargs['background_context'])
        self.assertIn('excluded.example.com', create.call_args.kwargs['background_context'])

    async def test_turn_wall_clock_limit_cancels_work(self):
        from autohunt.app.server.prompt_registry import SessionPromptRegistry
        registry = SessionPromptRegistry()
        response = registry.register_human_prompt(SimpleNamespace(request_id='fixture-prompt'))
        plan = {'limits': {'max_steps': 1, 'turn_timeout_seconds': 1}}
        with self.assertRaisesRegex(RuntimeError, 'time limit reached'):
            async with research.turn_budget(plan, on_timeout=registry.cancel_all_pending):
                await response
        self.assertIsNone(registry.pending_prompt)
        self.assertEqual(registry.turn_phase(None), 'idle')


class ResearchUiTests(unittest.IsolatedAsyncioTestCase):
    async def test_small_terminal_can_back_out_of_preview_without_dismissing_base(self):
        program = fixture_program()
        client = Mock(research_request=AsyncMock(side_effect=[{'data':{'total':1,'programs':[program]}}, {'program':program,'blockers':[]}]))
        app = App()
        async with app.run_test(size=(80,24)) as pilot:
            screen = BugBountyScreen(client, current_session_id=None, model='openai/test', agent=None)
            await app.push_screen(screen)
            await pilot.pause()
            await screen.workers.wait_for_complete()
            screen.query_one('#programs-table',DataTable).focus()
            await pilot.press('enter')
            await pilot.pause()
            self.assertTrue(screen.query_one('#programs-preview').display)
            await pilot.press('escape')
            self.assertIs(app.screen, screen)
            self.assertTrue(screen.query_one('#programs-list').display)
            await pilot.press('escape', 'escape')
            self.assertEqual(len(app.screen_stack),1)

    def test_local_programs_command_has_no_extra_plan_command(self):
        from autohunt.app.tui.command_dispatcher import (
            CommandActions,
            CommandDispatcher,
        )
        actions = Mock(spec=CommandActions)
        actions.authenticated.return_value = False
        actions.local_runtime_ready.return_value = True
        dispatcher = CommandDispatcher(actions=actions)
        dispatcher.handle_command('/bugbounty acme')
        actions.open_bugbounty.assert_called_once_with('acme')
        from autohunt.app.tui.commands import SLASH_COMMANDS
        commands = {command.name for command in SLASH_COMMANDS}
        self.assertIn('/bugbounty', commands)
        self.assertTrue({'/research', '/plan'}.isdisjoint(commands))
        actions.run_command.assert_not_called()
        actions.send_chat.assert_not_called()

    async def test_picker_requires_review_and_saves_to_chosen_existing_session(self):
        program = fixture_program()
        preview = {'program': program, 'snapshot_sha256': research.digest(research.snapshot(program)), 'blockers': []}
        identity = str(uuid4())
        client = Mock()
        client.research_request = AsyncMock(side_effect=[{'data': {'total':1,'programs':[program]}}, preview, {'session':{'session_id':identity},'plan':{}}])
        screen = BugBountyScreen(client, current_session_id=identity, model='openai/test', agent='web-security')
        app = App()
        async with app.run_test(size=(120,45)) as pilot:
            await app.push_screen(screen)
            await pilot.pause()
            await screen.workers.wait_for_complete()
            table = screen.query_one('#programs-table', DataTable)
            table.focus()
            await pilot.press('enter')
            await pilot.pause()
            self.assertIn(program['brief']['policy'], screen.query_one('#programs-snapshot',TextArea).text)
            self.assertTrue(screen.query_one('#programs-save').disabled)
            screen.query_one('#programs-target', Select).value = '0'
            screen.query_one('#programs-current', Checkbox).value = True
            screen.query_one('#programs-reviewed', Checkbox).value = True
            await pilot.pause()
            self.assertFalse(screen.query_one('#programs-save').disabled)
            await pilot.click('#programs-save')
            await pilot.pause()
            sent = client.research_request.call_args.args
            self.assertEqual(sent[0], 'sessions/prepare')
            self.assertEqual(sent[1]['session_id'], identity)
            self.assertTrue(sent[1]['reviewed'])
            self.assertEqual(sent[1]['scope_index'], 0)
            self.assertEqual(sent[1]['model'], 'openai/test')

    async def test_saved_plan_is_inside_programs_and_works_when_huntdeck_is_offline(self):
        plan = {'session_id':str(uuid4()),'snapshot':fixture_program(),'limits':{'max_steps':7}}
        client = Mock(
            research_request=AsyncMock(side_effect=RuntimeError('HuntDeck is offline')),
            fetch_research_plan=AsyncMock(return_value=plan),
        )
        app = App()
        async with app.run_test(size=(120,40)) as pilot:
            screen = BugBountyScreen(client, current_session_id=plan['session_id'], model='openai/test', agent=None)
            await app.push_screen(screen)
            await pilot.pause()
            await screen.workers.wait_for_complete()
            await pilot.click('#programs-plan-tab')
            await screen.workers.wait_for_complete()
            rendered = screen.query_one('#programs-saved-plan',TextArea).text
            self.assertIn(plan['snapshot']['brief']['policy'], rendered)
            self.assertIn('7 steps', rendered)
            self.assertIn(plan['session_id'], rendered)
            self.assertFalse(screen.query_one('#programs-error').display)
            self.assertTrue(screen.query_one('#programs-saved').display)
            self.assertEqual(len(app.screen_stack), 2)
            client.fetch_research_plan.assert_awaited_once_with(plan['session_id'])
            await pilot.press('escape')
            await pilot.pause()
            self.assertIs(app.screen, screen)
            self.assertTrue(screen.query_one('#programs-list').display)
            await pilot.press('escape')
            self.assertEqual(len(app.screen_stack), 1)

    async def test_plan_tab_explains_missing_session_or_plan(self):
        for identity in (None, str(uuid4())):
            client = Mock(
                research_request=AsyncMock(return_value={'data':{'programs':[],'total':0}}),
                fetch_research_plan=AsyncMock(return_value=None),
            )
            app = App()
            async with app.run_test(size=(80,24)) as pilot:
                screen = BugBountyScreen(client, current_session_id=identity, model='openai/test', agent=None)
                await app.push_screen(screen)
                await pilot.pause()
                await screen.workers.wait_for_complete()
                await pilot.click('#programs-plan-tab')
                await screen.workers.wait_for_complete()
                status = str(screen.query_one('#programs-plan-status').render())
                self.assertIn('Select a session' if identity is None else 'no saved plan', status)
                if identity is None:
                    client.fetch_research_plan.assert_not_called()
                else:
                    client.fetch_research_plan.assert_awaited_once_with(identity)

    async def test_plan_errors_stay_in_programs_and_do_not_reset_catalog_search(self):
        program = fixture_program()
        client = Mock(
            research_request=AsyncMock(return_value={'data':{'programs':[program],'total':1}}),
            fetch_research_plan=AsyncMock(side_effect=ValueError('Saved plan is damaged')),
        )
        app = App()
        async with app.run_test(size=(120,40)) as pilot:
            screen = BugBountyScreen(client, current_session_id=str(uuid4()), model='openai/test', agent=None, query='acme')
            await app.push_screen(screen)
            await pilot.pause()
            await screen.workers.wait_for_complete()
            await pilot.click('#programs-plan-tab')
            await screen.workers.wait_for_complete()
            self.assertIn('Saved plan is damaged', str(screen.query_one('#programs-plan-status').render()))
            await pilot.click('#programs-browse-tab')
            self.assertEqual(screen.query_one('#programs-search').value, 'acme')
            self.assertEqual(screen.query_one('#programs-table',DataTable).row_count, 1)
            client.research_request.assert_awaited_once()
