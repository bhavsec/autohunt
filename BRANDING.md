# AutoHunt naming and verification

`ah` and `autohunt` are the supported commands. An interactive launch opens or
reattaches the shared Screen session; CLI subcommands run directly in local mode.
The Python namespace is `autohunt`, with `AutoHunt` as the SDK entry class.

User state lives under `~/.autohunt`. Migration keeps the previous state path
as a compatibility link and retains sessions, capabilities, settings, logs,
and credentials. Older SDK imports resolve through a compatibility boundary.
Historical conversation text and third-party service identifiers remain data.
URLs, link targets, pinned upstream image references, and upstream copyright notices are preserved.

Verification for this migration:

- 95 application and migration checks passed.
- Nine local MCP servers initialized and exported 131 tools.
- The configured local model endpoint returned HTTP 200.
- A live Go account 1 inference request completed through the renamed SDK.
- Both installed command entrypoints passed CLI smoke checks.
- A distributable wheel built without environment files, virtual environments,
  or nested build output.
- 15,838 existing link occurrences were checked; no link targets changed.
- The native agent engine control flow was unchanged.
- No new static undefined-name/import findings were introduced.

External integrations keep their enabled settings. Integrations without their
own credentials or backend retain their normal configuration errors.
