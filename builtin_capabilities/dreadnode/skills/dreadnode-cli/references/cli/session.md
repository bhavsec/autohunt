<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/cli/session.mdx -->
<!-- public: https://docs.dreadnode.io/cli/session/ -->
<!-- bundle: dreadnode-cli.json (regenerate via `just docs sync` or pre-commit) -->

# Sessions

> Browse, inspect, and export agent session trajectories.

Terminal window

```
$ dn session <command>
```

Browse, inspect, and export agent session trajectories — the record of what an agent did during a run.

Shared options

Commands that hit the platform or a runtime server accept these flags:

* `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../getting-started/authentication.md).

## list

*Aliases: `ls`*

Terminal window

```
$ dn session list
```

Show sessions in your workspace.

**Options**

* `--search`, `--query` — Free-text match across title, first-message preview, model, agent, and label values.
* `--origin` — Filter by session origin (`user`, `eval`, `worker`). Repeatable. *\[choices: user, eval, worker]*
* `--label` — `key:value` filter, repeatable. Same key combines with OR; different keys combine with AND.
* `--include-archived` *(default `False`)* — Include archived sessions. Default hides them.
* `--limit` *(default `50`)* — Maximum results to show.
* `--json` *(default `False`)* — Output as JSON.

## get

Terminal window

```
$ dn session get <session-id>
```

Show session metadata, identity, and rollup usage in a single panel.

For the actual trajectory data (messages, tool calls, observations) use `dn session export`.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--json` *(default `False`)* — Output as JSON.

## export

Terminal window

```
$ dn session export <session-id>
```

Export the session’s trajectory in a portable format.

By default writes an ATIF v1.7 JSON document to `./session-<id>.<format>.json`. Pass `--format openai` for a Chat Completions `messages` array, `--format native` for a Dreadnode-native bundle that includes session metadata, transcript messages, and ClickHouse events, `--output -` (or `--json`) to stream to stdout.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--format` *(default `atif`)* — Export format. `atif` (default), `openai`, or `native`. *\[choices: atif, openai, native]*
* `--output`, `-o` — Output path. `-` writes to stdout.
* `--include-compacted` *(default `False`)* — Include compacted history. Default excludes it.
* `--json` *(default `False`)* — Stream the result to stdout as JSON.

## archive

Terminal window

```
$ dn session archive <session-id>
```

Archive a session. Idempotent — re-archiving is a no-op.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--json` *(default `False`)* — Output as JSON.

## unarchive

Terminal window

```
$ dn session unarchive <session-id>
```

Restore an archived session. Idempotent.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--json` *(default `False`)* — Output as JSON.

## freeze

Terminal window

```
$ dn session freeze <session-id>
```

Freeze a session. No new messages can be appended; there is no thaw.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.
* `--json` *(default `False`)* — Output as JSON.

## share

Terminal window

```
$ dn session share <session-id>
```

Show an unlisted session in workspace lists. Cannot be undone.

Workspace members can already read the session by ID; this changes discovery.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.
* `--json` *(default `False`)* — Output as JSON.

## rename

Terminal window

```
$ dn session rename <session-id> <title>
```

Rename a session.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `<title>`, `--title` *(**Required**)* — New session title (max 255 chars).
* `--json` *(default `False`)* — Output as JSON.

## delete

*Aliases: `rm`*

Terminal window

```
$ dn session delete <session-id>
```

Permanently delete a session and its transcript.

Sessions referenced by evaluations cannot be deleted.

**Options**

* `<session-id>`, `--session-id` *(**Required**)* — Session UUID, or a unique prefix (e.g. the 8-char id shown by `dn session list`).
* `--yes`, `-y` *(default `False`)* — Skip the confirmation prompt.
