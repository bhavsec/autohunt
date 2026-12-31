# TUI command path audit

The audit covers every one of the 47 registered slash commands, the local
launchers, runtime subprocess startup, core filesystem and execution tools,
and paths owned by the 26 project capability manifests.

The focused regression suite passes 38 tests. Its routing test checks all 47
slash-command entries, and its manifest test checks 22 `${CAPABILITY_ROOT}`
script references, with no missing files.

## Command coverage

| Commands | Path handling and verification |
| --- | --- |
| `/help`, `/new`, `/clear`, `/sessions`, `/agents`, `/agent`, `/model`, `/models`, `/thinking`, `/transcript`, `/status`, `/rename`, `/tools`, `/copy`, `/quit` | Registry and dispatcher routes checked. Session and model operations use the selected runtime client. Clipboard fallback uses the host's clipboard command. |
| `/reload`, `/capabilities`, `/skills`, `/mcp`, `/workers`, `/compact`, `/rewind`, `/auto`, `/interactive`, `/policy`, `/background`, `/bg` | Registry routes checked. These operations use runtime APIs and resolved capability metadata. Capability paths are resolved against the runtime working directory; project, user, explicit and environment search precedence is retained. |
| `/export` | Quoted filenames, home expansion, spaces and nested output directories tested. Exports are local to the TUI, relative to its working directory. Multiple or malformed filename arguments are rejected. |
| `/console`, `/report-bug`, `/spans` | Source paths checked: console and diagnostic exports use the central Dreadnode logs directory; spans use the local session store. These commands do not depend on the directory used to reconnect to Screen. |
| `/login`, `/logout`, `/whoami`, `/profile`, `/workspace`, `/workspaces`, `/projects`, `/runtimes`, `/environments`, `/secrets`, `/traces`, `/sandboxes`, `/evaluations`, `/pull` | Registry routes and local profile/cache path construction checked. Platform-dependent operations still require a configured account; no login, credential revocation, download or external job was performed by this audit. |
| `/version`, `/update` | Version resolves through the current SDK installation. Updater selection and post-update verification target the running environment, including when another `dn` is on PATH. No upgrade was performed. `/update` remains the upstream SDK updater; checkout source changes are managed by Git. |

## Path fixes and functional checks

- File reads, writes, edits, patch additions/moves/deletions, searches, report
  source files, and subprocess working directories share home and relative
  path expansion. Paths with spaces work without changing the caller's directory.
- Symlinks are retained when resolving a filename: deleting a link does not
  delete its target.
- `read`, `write`, `edit_file`, `multiedit`, `insert_lines`, `delete_lines`,
  `apply_patch`, `ls`, `glob`, `grep`, `report`, `bash` and `python` are exercised
  against temporary files. Search checks cover ripgrep and Python fallbacks.
- The Python tool prefers the active environment. When executed from this SDK
  source root, it avoids local packages shadowing third-party imports; other
  workspaces retain local-module imports.
- Runtime subprocess startup uses that interpreter directly rather than
  `uv run` in an arbitrary project. Arguments with spaces remain separate,
  capability search directories are forwarded, and API keys are redacted in
  startup logs.
- The raw launcher is exercised from a different directory. Screen reconnects
  retain their existing process and working directory, as documented in README.
- Stale shell startup references to the removed `.dreadnode-cli/bin` directory
  were replaced with `~/.local/bin`. The `autohunt` launcher is also found by a
  minimal noninteractive shell, as used by remote commands.
- References rooted at `${CAPABILITY_ROOT}` in project manifests are checked
  for existence. Optional external executables, credentials, network services,
  platform actions and device-dependent tools are separate prerequisites;
  this audit does not claim those integrations are all operational.

Run the focused checks with:

```sh
.venv/bin/python -P -m unittest discover -s tests -v
```
