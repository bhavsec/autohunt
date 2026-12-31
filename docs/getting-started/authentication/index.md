# Authentication

Source: [https://docs.dreadnode.io/getting-started/authentication/](https://docs.dreadnode.io/getting-started/authentication/)

<a id="_top"></a>

> Sign in with optional authenticator-app MFA, manage saved profiles, and configure machine credentials for the Dreadnode platform.

The first-time login flow is covered in the [Quickstart](../quickstart/index.md). This page covers everything else: switching profiles, BYOK provider keys, machine credentials, and the precedence rules that decide which org and workspace a command runs against.

<a id="protect-web-sign-in-with-mfa"></a>

## Protect web sign-in with MFA

Open **Account Settings → Security** and select **Set up authenticator app**. Scan the QR code with any RFC 6238 authenticator app, or enter the displayed secret manually, then enter the current six-digit code to activate MFA. Setup first asks for your current password. If you sign in with Google, GitHub, or OpenID Connect and have no password, setup needs a sign-in from the last 10 minutes and prompts you to sign in again when it is older.

Activation shows 10 recovery codes once. Store them outside Dreadnode. Each recovery code can replace an authenticator code for one sign-in and stops working after use.

After activation, password, Google, GitHub, and OpenID Connect sign-ins stop at a second-factor screen before Dreadnode creates an authenticated session. The same fresh challenge protects CLI device approval. Existing API keys and service credentials keep working unchanged.

To turn MFA off, return to **Account Settings → Security** and enter a current authenticator code or unused recovery code. Enabling or disabling MFA revokes your existing refresh sessions, though an already-issued access token remains valid for up to its configured lifetime.

<a id="profiles"></a>

## Profiles

A profile is a saved bundle of platform URL, API key, and default org/workspace/project. Profiles live under `~/.dreadnode/`, and the most recent successful login becomes active.

Inside the TUI:

- `/login` re-authenticates or switches to a different platform profile
- `/logout` disconnects the active profile
- `/profile` opens the saved-profile picker
- `/workspace <key>` switches the active workspace and restarts the runtime
- `/workspaces` lists available workspaces
- `/projects [workspace]` lists projects in the current or named workspace

`Ctrl+W` opens the workspace and project browser if you’d rather click than type.

<a id="connection-failures-during-scope-validation"></a>

### Connection failures during scope validation

Commands that connect to the platform validate your organization, workspace,
project, and user before proceeding. Independent checks run concurrently, and
transient connection failures are retried within an eight-second validation
budget. If that budget expires, the CLI reports a timeout; check your platform
URL and network connection before retrying. Other connection and command work
is outside this budget.

Runtime startup can continue without validated scope after a transient network
failure or validation timeout and logs a warning. Authentication and invalid-scope
errors still fail validation.

<a id="cli-login"></a>

## CLI login

Use `dn login` when you want a profile saved before launching the TUI, or when you’re driving the CLI from automation.

<a id="save-the-default-profile"></a>

### Save the default profile

```bash
# Browser device-code flow (recommended)
dn login


# Paste an existing API key non-interactively
dn login dn_key_abc123
```

Either form saves a profile under `~/.dreadnode/` and becomes active for later commands.

<a id="name-a-second-profile"></a>

### Name a second profile

You can keep multiple accounts or deployments side-by-side. Pass `--profile` at login to create a named slot, then select it on later commands with the same flag:

```bash
dn login --profile work
dn login --profile personal dn_key_xyz789


# Run against a specific profile without switching the active one
dn evaluation list --profile work
```

Profile names default to your username when `--profile` is omitted.

<a id="self-hosted-platform"></a>

### Self-hosted platform

Point the CLI at a custom platform URL with `--server`. Combine with `--profile` to keep the self-hosted profile separate from your SaaS one:

```bash
dn login --server https://dreadnode.acme.internal --profile acme-prod
```

[Connect clients](../../self-hosting/connect-clients/index.md) covers this in full — URL shape, TLS trust, running two deployments side by side, and air-gapped login.

<a id="pin-defaults-at-login-time"></a>

### Pin defaults at login time

`--organization`, `--workspace`, and `--project` set the saved profile’s defaults so later commands don’t need them:

```bash
dn login --profile lab --organization acme --workspace research --project webapp-audit
```

<a id="check-current-context"></a>

### Check current context

`dn whoami` prints the active profile, user, org, workspace, and project — useful for confirming which account a command is about to run against:

```bash
$ dn whoami
work  profile
  user       alice
  email      [email protected]
  org        acme
  workspace  research
  project    webapp-audit
  server     https://app.dreadnode.io
```

Add `--json` for scripting.

<a id="log-out"></a>

### Log out

The CLI does not ship a standalone `dn logout`. Disconnect from inside the TUI with `/logout`, or overwrite the saved profile by running `dn login --profile <name>` again.

<a id="suspended-account-and-organization-access"></a>

## Suspended account and organization access

The web app and login redirect flow now show explicit recovery screens for suspended access states instead of generic auth errors:

- **Account suspended**: shown when the user account itself is suspended.
- **Organization suspended**: shown when a user deep-links into an inactive organization while still having at least one active org.
- **No active organizations**: shown when the user can authenticate but has no active organizations available.

Each state includes direct actions to contact support and sign out. When an alternate active organization exists, the UI also offers a switch-organization action.

<a id="provider-presets-and-byok"></a>

## Provider presets and BYOK

`/secrets` is the quickest way to verify whether provider-backed models are ready to use. Provider presets show whether you have stored the canonical environment variable a provider expects.

Supported providers: `anthropic`, `openai`, `google`, `mistral`, `groq`, `custom`.

| Provider | Typical credential shape |
| --- | --- |
| anthropic | `sk-ant-...` |
| openai | `sk-...` |
| google | `AIza...` |
| mistral | `mistral-...` |
| groq | `gsk_...` |
| custom | custom provider key |

Seeing a preset as configured means the secret exists in your user secret library. It does **not** mean every runtime has already injected it — secret injection happens when a runtime or evaluation is created with specific `secret_ids`.

<a id="scope-resolution"></a>

## Scope resolution

[Connect clients](../../self-hosting/connect-clients/index.md#which-one-wins) owns the
precedence rules and mutually exclusive flag combinations for every client.

If you don’t pass any scope flags, the CLI resolves them from the active profile:

- it picks an organization you can access
- it prefers the workspace marked as the default workspace
- it uses the workspace’s default project when the platform can provide one

That’s why later commands often work without `--organization`, `--workspace`, or `--project` every time.

<a id="environment-variables"></a>

### Environment variables

`DREADNODE_SERVER`, `DREADNODE_API_KEY`, `DREADNODE_ORGANIZATION`, `DREADNODE_WORKSPACE`, and `DREADNODE_PROJECT` are documented in [Connect clients](../../self-hosting/connect-clients/index.md#environment-variables).

A shell that exports these values behaves like a disposable profile:

```bash
export DREADNODE_SERVER=https://app.dreadnode.io
export DREADNODE_API_KEY=dn_key_...
export DREADNODE_ORGANIZATION=acme
export DREADNODE_WORKSPACE=main


dn evaluation list
```

<a id="raw-credentials-for-ci"></a>

### Raw credentials for CI

CI and short-lived shells should skip saved profiles and pass `--server` with `--api-key`:

```bash
dn task sync ./tasks \
  --server https://app.dreadnode.io \
  --api-key "$DREADNODE_API_KEY" \
  --organization acme \
  --workspace main
```

Raw-credential commands never touch `~/.dreadnode/`, so parallel CI jobs don’t race on profile writes.

<a id="machine-api-keys"></a>

## Machine API keys

For CI, trace exporters, or other machine users, create scoped user API keys instead of sharing your interactive one. Scoped keys can be restricted to one organization, one workspace, or a subset of scopes.
