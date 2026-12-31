# Secrets

Source: [https://docs.dreadnode.io/cli/secret/](https://docs.dreadnode.io/cli/secret/)

<a id="_top"></a>

> Discover user secrets for selector-based injection.

```bash
$ dn secret <command>
```

Discover user secrets (read-only).

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="list"></a>

## list

*Aliases: `ls`*

```bash
$ dn secret list
```

List configured user secrets.

Names returned here are the values accepted by `--secret` selectors.
Glob selectors (`*`, `?`) are matched best-effort by the API; exact
names are strict. Manage secret values via the TUI secrets screen or
the platform web app.

**Options**

- `--json` *(default `False`)* — Output as JSON (list-row projection).
