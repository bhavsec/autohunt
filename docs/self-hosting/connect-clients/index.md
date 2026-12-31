# Connect clients

Source: [https://docs.dreadnode.io/self-hosting/connect-clients/](https://docs.dreadnode.io/self-hosting/connect-clients/)

<a id="_top"></a>

> Point the AutoHunt TUI, CLI, and SDK at a self-hosted deployment — profiles, environment variables, flags, and which one wins.

Every AutoHunt client defaults to the hosted platform at `https://app.dreadnode.io`. Pointing one
at your own deployment means supplying two things: a **server URL** and an **API key**. This page
is the canonical explanation of how they are supplied and which source wins — the TUI, CLI, and
SDK all resolve them identically.

Each user does this once, on their own machine.

> **Caution**
>
> If your deployment uses a certificate clients do not trust yet, sort that out first — see [Trust
> an internal certificate](../client-tls-trust/index.md). TLS failures happen before any of the
> settings below are consulted.

<a id="three-ways-to-set-a-server"></a>

## Three ways to set a server

| Way | Persists | Use it for |
| --- | --- | --- |
| **Saved profile** | Yes, in `~/.autohunt/` | Anyone working against the deployment day to day |
| **Environment variables** | No, only the shell | CI, containers, disposable shells |
| **Per-invocation flags** | No | One-off commands, and automation that must not touch `~/.autohunt/` |

<a id="a-saved-profile"></a>

### A saved profile

The normal path. Log in once, naming the profile so it does not collide with a hosted-platform
login:

```bash
ah login --server https://dreadnode.acme.internal --profile acme-prod
```

That opens the browser device-code flow and saves the resulting key. To skip the browser — for a
machine account, or when the browser cannot reach the deployment — pass an existing API key
instead:

```bash
ah login --server https://dreadnode.acme.internal --profile acme-prod dn_key_abc123
```

The TUI, CLI, and SDK all read the same saved profiles, so one login covers all three.

<a id="environment-variables"></a>

### Environment variables

A shell that exports these behaves like a disposable profile, and never writes to `~/.autohunt/`:

| Variable | Meaning |
| --- | --- |
| `AUTOHUNT_SERVER` | Platform API URL |
| `AUTOHUNT_API_KEY` | Platform API key |
| `AUTOHUNT_ORGANIZATION` | Default organization |
| `AUTOHUNT_WORKSPACE` | Default workspace |
| `AUTOHUNT_PROJECT` | Default project |

```bash
export AUTOHUNT_SERVER=https://dreadnode.acme.internal
export AUTOHUNT_API_KEY=dn_key_...
export AUTOHUNT_ORGANIZATION=acme
export AUTOHUNT_WORKSPACE=main
ah evaluation list
```

<a id="per-invocation-flags"></a>

### Per-invocation flags

`--server` with `--api-key` bypasses saved profiles entirely. This is the right shape for CI,
where parallel jobs would otherwise race on profile writes:

```bash
ah task sync ./tasks \
  --server https://dreadnode.acme.internal \
  --api-key "$AUTOHUNT_API_KEY" \
  --organization acme
```

<a id="network-context"></a>

## Network context

The SDK and CLI carry a network context on each API connection. It selects which
server-configured storage endpoint appears in download URLs and workspace storage
credentials; it does not change permissions or the API server URL.

- `public` (default): use the browser-facing storage endpoint.
- `cluster`: use the internal storage endpoint. Choose this only when the client can
  resolve and reach that endpoint.

```bash
export AUTOHUNT_NETWORK=cluster
```

In Python, an explicit connection setting overrides the environment:

```python
import autohunt as dn


dn.configure(network="cluster")
```

The setting is fixed when the API client is constructed. It is not saved in login
profiles. Browsers default to `public`. The API does not infer storage reachability
from `Host` or forwarded headers. Raw API clients send
`X-Dreadnode-Network: cluster` or `X-Dreadnode-Network: public`; other values are
rejected by storage download endpoints. Clients cannot supply arbitrary storage hosts.

OpenSandbox provisioning sets `cluster` before startup. Remote sandbox deployments
can override that default using [SANDBOX\_NETWORK](../external-data-stores/index.md).
A request authenticated with a sandbox’s own API key that carries no network header
is routed by that same setting, so tools inside a sandbox that do not send the header
(curl, older SDK pins) still receive storage URLs the sandbox can reach. An explicit
header always wins.
Async exports and reports are signed when retrieved, so clients on different networks
can download the same completed job without changing each other’s URLs.

<a id="which-one-wins"></a>

## Which one wins

Resolution is the same for every client:

**Explicit flag → environment variable → saved profile → built-in default.**

The built-in server default is the hosted platform. A machine with no
configuration resolves `app.dreadnode.io`, but platform commands still fail
locally until an API key is available.

Operational commands reject three explicit-flag combinations rather than
silently resolving them:

| Combination | Error |
| --- | --- |
| `--profile` with `--server` | `--profile and --server are mutually exclusive` |
| `--profile` with `--api-key` | `--profile and --api-key are mutually exclusive` |
| `--api-key` without `--server` | `--api-key requires --server` |

The reasoning is the same in all three: a profile already carries a URL and a key, so pairing it
with either would leave which value applies ambiguous. `ah login` is the
exception: combining `--server` with `--profile` names the profile where that
server login will be saved.

<a id="what-to-put-in-the-url"></a>

## What to put in the URL

Give the **root** URL of your deployment — the same host users open in a browser:

```text
https://dreadnode.acme.internal
```

Clients append the API path themselves. URLs ending in `/api` or `/api/v1` are
also accepted and normalized.

The scheme must match the deployment’s own scheme setting. A deployment configured for HTTPS does
not behave correctly when addressed over HTTP, and the failure surfaces as redirect or cookie
errors rather than a clear message.

<a id="running-more-than-one-deployment"></a>

## Running more than one deployment

Profiles are how you keep a hosted account and an on-prem deployment side by side:

```bash
ah login --profile saas                                              # hosted
ah login --server https://dreadnode.acme.internal --profile acme     # on-prem


ah evaluation list --profile acme
```

Inside the TUI, `/profile` opens the saved-profile picker and `/login` switches deployments.

Before anything consequential, confirm which one you are pointed at:

```bash
ah whoami
```

It prints the active profile, user, org, workspace, project, and server URL. Add `--json` for
scripting.

<a id="--server-is-not---runtime-server"></a>

## `--server` is not `--runtime-server`

Two different things, and the names invite confusion:

| Flag | Points at |
| --- | --- |
| `--server` | The **platform** API — your AutoHunt deployment |
| `--runtime-server` | An already-running local **agent runtime** started by `ah serve` |

Self-hosting changes `--server`. It has no bearing on `--runtime-server`, which stays local to the
operator’s machine unless you deliberately share a runtime.

<a id="internal-dns-and-air-gapped-networks"></a>

## Internal DNS and air-gapped networks

On a disconnected network, install the client from the deployment before pointing it anywhere —
the published install command reaches two public hosts and cannot complete. See [Installing the
CLI and SDK](../air-gap/index.md#installing-the-cli-and-sdk).

The device-code login flow completes in a browser, and that browser must reach the same platform
URL the CLI is using. On a laptop with VPN or split-horizon DNS this is usually fine.

When it is not — a jump host, a headless CI runner, or a network where the browser and the shell
resolve different things — skip the flow and pass a machine API key to `ah login`, or use
`--server` with `--api-key` per invocation. Create scoped machine keys rather than sharing an
interactive user’s key.

<a id="when-it-does-not-connect"></a>

## When it does not connect

| Symptom | Cause |
| --- | --- |
| Certificate verification failure | The client does not trust your CA — see [Trust an internal certificate](../client-tls-trust/index.md) |
| Connection refused or timeout | DNS resolves elsewhere, or the host is not reachable from this network |
| Redirect loops, or cookies not sticking | Scheme mismatch — a client using HTTP against an HTTPS deployment, or the reverse |
| `401 Unauthorized` | The key is wrong, revoked, or belongs to a different deployment |
| Commands reach the wrong platform | A `AUTOHUNT_SERVER` in the shell is overriding the profile — check `ah whoami` |
| `--profile and --server are mutually exclusive` | Pass one or the other; the profile already carries a URL |

<a id="related"></a>

## Related

[Authentication](../../getting-started/authentication/index.md)Profiles, scope resolution, BYOK provider keys, and machine API keys.

[CLI](../../cli/overview/index.md)Shared flags and conventions every subcommand inherits.

[Launch flags](../../tui/launch/index.md)Every flag that shapes a TUI session at startup.

[TUI environment variables](../../tui/env-vars/index.md)Logging, LLM proxy, runtime transport, and capability overrides.
