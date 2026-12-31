<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/capabilities/overview.mdx -->
<!-- public: https://docs.dreadnode.io/capabilities/overview/ -->
<!-- bundle: dreadnode-concepts.json (regenerate via `just docs sync` or pre-commit) -->

# Capabilities

> Portable bundles of agents, tools, skills, workflows, MCP servers, flags, and workers that extend a Dreadnode runtime.

A capability is a directory that extends a runtime with everything an agent needs to do a job — prompts, tools, skills, MCP servers, background workers, and environment setup. You drop it on disk, push it to the registry, install it from the TUI, and the runtime picks up every piece from one manifest.

```
threat-hunting/
  capability.yaml         # manifest
  agents/triage.md        # agent prompts
  tools/intel.py          # Python tools
  skills/report/SKILL.md  # skill packs
  workflows/review.py     # multi-step pipelines
  .mcp.json               # MCP servers
  workers/bridge.py       # background workers
  scripts/setup.sh        # sandbox setup
```

## What a capability can ship

| Component                                                       | Purpose                                                                |
| --------------------------------------------------------------- | ---------------------------------------------------------------------- |
| [Agents](../../../creating-capabilities/references/capabilities/agents.md)                                 | Markdown prompts with frontmatter — model, tools, skills               |
| [Tools](../../../creating-capabilities/references/capabilities/tools.md)                                   | Python functions callable by any agent in the capability               |
| [Skills](../../../creating-capabilities/references/capabilities/skills.md)                                 | `SKILL.md` instruction packs loaded on demand                          |
| [MCP servers](../../../creating-capabilities/references/capabilities/mcp-servers.md)                       | External tool servers over stdio or HTTP                               |
| [Flags](../../../creating-capabilities/references/capabilities/flags.md)                                   | Boolean toggles that gate MCP servers and workers                      |
| [Workers](../../../creating-capabilities/references/capabilities/workers.md)                               | Long-running background components, in-process or subprocess           |
| [Workflows](../../../creating-capabilities/references/capabilities/workflows.md)                           | Multi-step agent pipelines; the graph is derived from type annotations |
| [Policies](../../../creating-capabilities/references/capabilities/policies.md)                             | Named hook bundles users can swap with `/policy <name>`                |
| [Dependencies & checks](../../../creating-capabilities/references/capabilities/dependencies-and-checks.md) | Sandbox install scripts and preflight verification                     |

## When to reach for one

Ship a capability when the thing you want to reuse is more than a single tool. One Python function belongs in a plain module; a research workflow with prompts, MCP servers, and a journal worker belongs in a capability.

Capabilities are also the only way to bundle setup for managed sandboxes. If your workflow needs `apt install` or a setup script run before it works, `dependencies:` in the manifest is where that lives.

## Two paths through these docs

[Quickstart](../../../creating-capabilities/references/capabilities/quickstart.md)

[Manifest](../../../creating-capabilities/references/capabilities/manifest.md)

[Installing](./installing.md)

[Publishing](../../../creating-capabilities/references/capabilities/publishing.md)

## Where to find them

Capabilities live in two surfaces. The **web catalog** (`/capabilities`) is where you browse what your org has published and what the public directory exposes — grid or table view, filters for author, keyword, and license, and [scope tabs](./installing.md#browse-the-web-catalog) that switch between what you created, your whole organization, and public capabilities:

The **TUI capability manager** (`Ctrl+P` in `dn`) is where you install, enable, and operate them on a running runtime. It shows live component status, flag state, and per-capability actions:

Both surfaces read the same registry, so a capability pushed from the CLI appears in the catalog and is one click away from install.

## How capabilities load

When the runtime starts, it walks the capability search path, parses each `capability.yaml`, runs preflight checks, starts MCP servers and workers, and registers agents and tools. Every component resolves from the same manifest, so changes to one file land consistently everywhere the capability is installed.

```
discover → parse manifest → validate flags → run checks →
start MCP servers → start workers → register agents/tools
```

A local runtime searches project-local (`.dreadnode/capabilities/`) first, then user-local (`~/.dreadnode/capabilities/`), then anything on `DREADNODE_CAPABILITY_DIRS`. The first match wins on name collisions. A sandbox runtime sees only capabilities synced from your workspace — local search paths are not consulted.
