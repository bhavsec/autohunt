# HuntDeck for AutoHunt

Connect AutoHunt to an existing [HuntDeck](https://github.com/mdpsec/huntdeck).
The `huntdeck` service appears in **Services & MCP** (`/mcp`) with the standard
connection status, tool list and reconnect controls. Use `/huntdeck` to load the
companion skill.

## Configure

Add the service origin to the checkout's private `.env`, without `/api/v1`:

```dotenv
HUNTDECK_BASE_URL=http://127.0.0.1:8080
HUNTDECK_TIMEOUT=30
```

Use the reachable LAN address when HuntDeck is on another interface/host.
Exported environment values take precedence. The existing HuntDeck instance
needs no additional AutoHunt login or bounty-platform API keys. Timeout is
between 1 and 120 seconds. The bridge checks `/healthz` and reads the live
`/api/v1/openapi.json` before connecting.

Install from disk, then reload capabilities or restart the local runtime after
editing `.env`:

```sh
./run-local-model capability install ./capabilities/huntdeck
```

The launcher already discovers bundles in this checkout; installing also makes
the bundle available through the normal user capability directory. Runtime
dependencies (`fastmcp`, `httpx`) are managed by the existing `uv` MCP launcher.

## Tools

| Tool | Existing HuntDeck data |
| --- | --- |
| `huntdeck_api` | Allowed endpoint keys and supported filters from the live API contract |
| `huntdeck_health` | Service and stored platform/poll status |
| `huntdeck_board` | Dashboard/board summary |
| `huntdeck_programs` | Programs, HuntScore, rewards and freshness; try `sort=huntscore` |
| `huntdeck_program` | Program overview, **complete policy**, paged scope/report records, or full data |
| `huntdeck_targets` | Stored scope targets, always JSON |
| `huntdeck_match` | Host matching against stored scope/exclusions |
| `huntdeck_changes` | Scope, policy and reward changes |
| `huntdeck_disclosed` | Disclosed records, source links, weakness/severity and optional summaries |
| `huntdeck_reports` | Own-report lifecycle/payment metadata, including `status=you` or `status=stale` |
| `huntdeck_analytics` | Report/earnings analytics |
| `huntdeck_stats` | Program statistics |
| `huntdeck_platform_stats` | All-platform summary or a platform's statistics/program page |
| `huntdeck_paid` | Existing paid-report feed |
| `huntdeck_invites` | Invitation metadata |

List tools take a `filters` object. Ask `huntdeck_api` for the endpoint's current
filter names and values rather than guessing. Lists default to 25 rows and allow
at most 100; follow the returned pagination. Platform names include `hackerone`,
`bugcrowd`, `intigriti`, `yeswehack` and `independent`.
Target queries default to `kind=all` and always return JSON.

Read `huntdeck_program` with `section=policy`, then all relevant `section=scope`
pages before research. Overview explicitly omits large scope/report sections.
Policy text is never silently truncated; an oversized result asks for a narrower
section/page. Keep exclusions, rate limits, no-automation rules, freshness and
unknown numbers intact. A scope match is not permission to start testing.

Disclosed records do not guarantee full write-ups or a curated personal findings
corpus. Own-report data deliberately excludes write-ups and comment text. The
bridge uses **GET only** and does not start polls, accept invitations, claim test
credentials, submit reports or send messages. Private API data stays out of source
and logs. HuntDeck's existing synchronization remains responsible for freshness.

The remaining program-to-session planning, storage, verification and follow-up
work is prioritized in [Gaps.md](../../Gaps.md).

## Check

```sh
.venv/bin/python -P -m unittest discover -s tests -p 'test_huntdeck.py' -v
```

The tests use synthetic programs and HTTP fixtures; they make no platform writes.
