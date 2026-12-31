# AutoHunt

Run the local TUI from any directory:

```sh
autohunt
```

`autohunt` launches this workspace's TUI through `run-local`, using
`NemoChonk-MXFP4-MOE` at `http://192.168.2.251:8080/v1` with a 262,144-token
context window. Platform login is not required. Conversations and traces are
stored locally under `~/.dreadnode/`. The command keeps your current working
directory and forwards all CLI arguments.

```sh
autohunt --resume <session-id>
autohunt --print --prompt "Reply with hello" --max-steps 1
autohunt --help
```

The model server must be running and reachable. Local mode uses only the
configured endpoint for inference. Override its settings with
`AUTOHUNT_LOCAL_BASE_URL`, `AUTOHUNT_LOCAL_MODEL`,
`AUTOHUNT_LOCAL_CONTEXT_WINDOW`, or `AUTOHUNT_LOCAL_API_KEY` (only if the model
server requires a key). `--model` overrides the model name for one launch.

The launcher uses the Python 3.13 environment in `.venv`. A source overlay in
that environment points `dreadnode` imports at this workspace so edits apply
immediately. The environment was installed from the existing
`../dreadnode-2.0.53.tar.gz` archive. Run focused local-mode checks with:

```sh
.venv/bin/python -P -m unittest discover -s tests -v
```

The unwrapped `.venv/bin/dreadnode` retains the normal platform login flow;
pass `--local` to select the same local mode explicitly.

This project includes Dreadnode SDK 2.0.53 sources under the Apache 2.0 license;
see [LICENSE](LICENSE). The offline documentation snapshot retains its upstream
attribution in [docs/README.md](docs/README.md).
