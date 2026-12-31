# Installing

Source: [https://docs.dreadnode.io/capabilities/installing/](https://docs.dreadnode.io/capabilities/installing/)

<a id="_top"></a>

> Install capabilities from a local directory, the registry, or the TUI capability manager.

Install a capability and the runtime picks up its agents, tools, skills, MCP servers, and workers on the next load. Three paths: a local directory you’re developing, a published registry version, or a click in the TUI.

```bash
# Local development — symlinks for live editing
dn capability install ./capabilities/threat-hunting


# Published version
dn capability install acme/[email protected]
```

<a id="install-from-disk"></a>

## Install from disk

`dn capability install ./path` validates the manifest, then symlinks the source directory into `~/.dreadnode/capabilities/`. Edits to the source appear on the next runtime reload — no re-install needed.

```bash
dn capability install ./capabilities/threat-hunting
```

Two flags change the default:

- `--copy` — snapshot the source instead of symlinking. Use this when you want a frozen install that won’t follow source edits.
- `--force` — replace an existing install. Without it, re-running `install` against the same name fails.

<a id="browse-the-web-catalog"></a>

## Browse the web catalog

The web app has a catalog at `/capabilities` — grid view for scanning, table view for sorting by version or author, and filters for self-declared author, keyword, and license.

Three tabs above the listing decide which capabilities you see, each with a count that reflects your active filters:

| Tab | Shows |
| --- | --- |
| **Mine** | Capabilities you created |
| **Your organization** | Every capability in the organization, whoever created it |
| **Public** | Public capabilities from every organization, including your own |

The middle tab carries your organization’s name and is the default. These are independent lenses, not a hierarchy — everything under **Mine** also sits under your organization, but your organization and **Public** overlap without either containing the other. Your org’s public capabilities appear under both; another org’s appear only under **Public**.

`dn capability list --include-public` is a different cut again: your organization’s capabilities *plus* every organization’s public ones. No CLI flag reproduces the **Public** tab on its own.

![Web capability catalog — table view](../../assets/45e567cfe2ad-web-catalog-table.C1i3A3WS_ZevEV6.webp)

Click a card or table row outside its name to open a quick view with its description, metadata, component inventory, and usage instructions. Select the orange capability name, a component, or **View full details** to open the full capability page.

Copy the `dn capability install` command from the quick view, or paste the `/capabilities → <name>` path into an active TUI session.

<a id="publisher-and-verified-badge"></a>

### Publisher and verified badge

Each capability shows the organization that published it as its **Publisher**, next to its `owner/name`. A **Verified** badge means a platform admin has verified that organization. The manifest `author` appears separately, as **Author (self-declared)**, because the publisher of the manifest can type any name there.

Installing a public capability from an organization that is not yours and not verified is third-party code. The web app warns you before you install it:

> Third-party code from `{key}`. This capability runs in your environment with the credentials the platform gives it. Install it only if you trust `{key}`.

In Web Chat, you must confirm before the install runs. In the catalog quick view, the same warning appears inline. Capabilities from your own organization and from verified organizations install without it.

<a id="install-from-the-registry"></a>

## Install from the registry

```bash
dn capability install acme/[email protected]
```

`install` downloads the bundle, validates it, and registers it for the active project. `pull` downloads without registering — useful when you want to read or fork the bundle.

```bash
dn capability pull acme/[email protected] --output ./forks/
```

<a id="install-from-the-tui"></a>

## Install from the TUI

```bash
dn
```

Press `Ctrl+P` to open the capability manager.

- **Installed** tab — capabilities bound to the active project, with toggles to enable, disable, or edit flags
- **Available** tab — capabilities you can install from your org inventory and the public catalog

![Capability manager — Installed tab](../../assets/c6cc74923352-tui-manager-installed.CsayrV7X_Z4fsV7.webp)

Tab over to **Available** to see what your org and the public catalog expose:

![Capability manager — Available tab](../../assets/101ef39df206-tui-manager-available.Dlzb7BJh_ZMqw2o.webp)

Select an available capability and press **Enter** to install. The manager runs the same validation path as the CLI.

For loading capabilities programmatically from Python, see the [SDK overview](../../sdk/overview/index.md) and [`dreadnode.capabilities`](../../sdk/capabilities/index.md).

<a id="where-the-runtime-looks"></a>

## Where the runtime looks

A **local runtime** searches three sources in order; the first match on a given name wins:

1. Project-local — `.dreadnode/capabilities/` in the project root
2. User-local — `~/.dreadnode/capabilities/` (where `install` puts things)
3. Override — directories listed in `DREADNODE_CAPABILITY_DIRS` (`:` on Unix, `;` on Windows)

A **sandbox runtime** loads only capabilities synced from your workspace — local directories are not consulted. Local and workspace sources never coexist on the same runtime, so there is no shadowing between them.

```bash
export DREADNODE_CAPABILITY_DIRS="/opt/capabilities:$HOME/dev/capabilities"
dn
```

Entries resolve to absolute paths and are searched after project-local and user-local directories.
