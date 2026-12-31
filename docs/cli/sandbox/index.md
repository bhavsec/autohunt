# Sandboxes

Source: [https://docs.dreadnode.io/cli/sandbox/](https://docs.dreadnode.io/cli/sandbox/)

<a id="_top"></a>

> Inspect and manage platform sandboxes.

```bash
$ ah sandbox <command>
```

Inspect platform sandboxes.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a AutoHunt platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="list"></a>

## list

```bash
$ ah sandbox list
```

List sandboxes for the active organization.

**Options**

- `--state`, `--status` — Filter by sandbox state (repeatable: running, paused, killed)
- `--limit` *(default `50`)* — Maximum sandboxes to return
- `--cursor` — Pagination cursor from a previous list response
- `--project-id` — Optional explicit project UUID to filter sandboxes
- `--json` *(default `False`)*

<a id="get"></a>

## get

```bash
$ ah sandbox get <sandbox-id>
```

Get sandbox details by provider sandbox ID.

**Options**

- `<sandbox-id>`, `--sandbox-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="logs"></a>

## logs

```bash
$ ah sandbox logs <sandbox-id>
```

Get sandbox server logs by provider sandbox ID.

**Options**

- `<sandbox-id>`, `--sandbox-id` *(**Required**)*

<a id="usage"></a>

## usage

```bash
$ ah sandbox usage
```

Get aggregate sandbox usage for the active organization.

**Options**

- `--json` *(default `False`)*

<a id="delete"></a>

## delete

*Aliases: `rm`*

```bash
$ ah sandbox delete <sandbox-id>
```

Delete (kill) a sandbox by provider sandbox ID.

**Options**

- `<sandbox-id>`, `--sandbox-id` *(**Required**)*
- `--yes`, `-y` *(default `False`)*
