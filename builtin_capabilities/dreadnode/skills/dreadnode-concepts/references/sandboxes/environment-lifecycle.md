<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/sandboxes/environment-lifecycle.mdx -->
<!-- public: https://docs.dreadnode.io/sandboxes/environment-lifecycle/ -->
<!-- bundle: dreadnode-concepts.json (regenerate via `just docs sync` or pre-commit) -->

# Environment lifecycle

> The task-environment state machine — how a `POST /environments` advances from build → provision → ready, and how clients observe it.

`POST /environments` returns immediately with `state="building"` and an id. The platform provisions the task sandbox asynchronously; clients poll `GET /environments/{id}/status` until the state is terminal. The synchronous behavior — HTTP holding open for the full provision — was retired because it broke under fan-out (the `CapabilityEnvAdapter` pattern) and tripped client-side timeouts on cold image pulls.

Terminal window

```
dn env create security-mutillidae-sqli-login-bypass --wait
# state=building   # fast initial response; carries execute_token
# state=provisioning
# state=ready      # service_urls populated
```

## States

| State          | Meaning                                                                                          | `service_urls` | `execute_token`                      | `error`   |
| -------------- | ------------------------------------------------------------------------------------------------ | -------------- | ------------------------------------ | --------- |
| `building`     | Task image isn’t cached; `SandboxBuildsWorker` is compiling it.                                  | `null`         | on the `POST` response               | `null`    |
| `provisioning` | Build is ready; the provider is bringing the sandbox up.                                         | `null`         | `null`                               | `null`    |
| `ready`        | Sandbox is reachable. Run `execute`, read instructions, drive the agent.                         | populated      | not guaranteed; use the `POST` value | `null`    |
| `paused`       | Sandbox is suspended at the provider (cost-saving). Not all providers support pause — see below. | populated      | `null`                               | `null`    |
| `torn_down`    | Sandbox is terminated. Final state after `DELETE`.                                               | `null`         | `null`                               | `null`    |
| `failed`       | Build or provision failed. Inspect `error` and retry.                                            | `null`         | `null`                               | populated |

Transitions are monotonic with one exception: `paused → ready` when a paused sandbox resumes. Everything else flows forward.

Pause is a provider capability, not a universal one. Only E2B-backed sandboxes can be suspended; on self-hosted deployments there is no paused state, and a pause request returns `409 Conflict` rather than silently doing nothing. A sandbox reported as `paused` has genuinely stopped consuming compute.

## Polling contract

`GET /environments/{id}/status` is the cheap polling endpoint — returns just the state snapshot. `GET /environments/{id}` returns the full resource with the same state-aware fields.

Terminal window

```
dn env get <env-id> --json
# Full payload including state, service_urls, instruction, etc.
```

The SDK (`dn.task_env(...)` / `TaskEnvironment.setup()`) and the CLI (`dn env create --wait`, `dn env wait <id>`) both poll transparently with exponential backoff (1s → 5s cap). Client-side deadline is the caller’s `timeout_sec` when set, else 15 minutes. A `failed` state raises `RuntimeError` with the server-provided error.

## Fan-out

Peak concurrent task sandboxes for a `CapabilityEnvAdapter` run is `concurrency × parallel_rows` (candidates in parallel × dataset rows scored concurrently per candidate). The async `POST /environments` is what makes this composable — each provision returns quickly and the SDK handles the polling in the background, so a fan-out of 10 concurrent provisions doesn’t saturate the HTTP connection pool.

## Failure modes

| Symptom                                                 | Where to look                                                                                                              |
| ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `state="failed"` with `error: "task build failed: ..."` | Task image didn’t compile. Inspect `dn task info <ref>` or the task’s build logs.                                          |
| `state="failed"` with `error: "BadGatewayError: ..."`   | Provider rejected the sandbox (resource limits, image missing architecture). Check the host Docker daemon or E2B provider. |
| `state` stuck in `building` past deadline               | The API restarted mid-provision. The in-process tracker is lost; poll returns `404` or stale state. Reprovision.           |
| `execute_token` missing on `ready`                      | The token is returned once, on the `POST /environments` response. Store it from there; status and get reads may omit it.   |

## Related

* [Tasks](https://docs.dreadnode.io/evaluations/tasks/) — how a task becomes a build becomes a sandbox.
* [Sandboxes](./overview.md) — the compute ledger the env sandbox writes to.
