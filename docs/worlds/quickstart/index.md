# Worlds quickstart

Source: [https://docs.dreadnode.io/worlds/quickstart/](https://docs.dreadnode.io/worlds/quickstart/)

<a id="_top"></a>

> Generate a small Active Directory manifest, sample a trajectory, and open the replay — end-to-end from the CLI and the app.

You’ll generate a small manifest, wait for it, sample a handful of trajectories against
it, and open the replay in the web app. A few minutes end-to-end.

<a id="prerequisites"></a>

## Prerequisites

- `dn` installed and authenticated. See [Getting started](../../getting-started/overview/index.md).
- A workspace. A manifest is created under your default project unless you pass one.

Export the scope you’re working in so the rest of the commands stay short:

```bash
export DREADNODE_ORGANIZATION=<your-org>
export DREADNODE_WORKSPACE=<your-workspace>
```

<a id="1-generate-a-manifest"></a>

## 1. Generate a manifest

Submit a small manifest job. The `small` preset is the quickest way to get a working graph.

```bash
dn worlds manifest-create --preset small --seed 7 --name quickstart --json
```

The command returns a **job record**, not the finished manifest. Save the job ID from the
output, then wait on it:

```bash
dn worlds job-wait <job-id>
```

`job-wait` polls until the job reaches `completed`, `failed`, or `cancelled` and exits
non-zero on anything but `completed`.

List the resulting manifest and grab its ID:

```bash
dn worlds manifest-list
```

> **Note**
>
> Presets (`small`, `medium`, `large`, `enterprise`) are opaque to the control plane — the Worlds
> backend owns the topology. To set explicit sizes, use `--num-users`, `--num-hosts`, and `--domain`
> instead of `--preset`.

<a id="2-inspect-what-was-generated"></a>

## 2. Inspect what was generated

Open the manifest in the web app under **Worlds → Manifests**. The **Overview** tab
shows the command catalog — the actions the sampler can take against this environment.
The **Graph Explorer** tab renders hosts, principals, and edges with search, filtering,
and subgraph focus.

From the CLI:

```bash
dn worlds principals <manifest-id> --query alice
dn worlds host <manifest-id> <host-id>
dn worlds commands <manifest-id>
```

<a id="3-sample-a-trajectory"></a>

## 3. Sample a trajectory

Run the `kali` sampler against the manifest. `kali` is a deterministic, Kali-flavored
sampler — fast, no agent required.

```bash
dn worlds trajectory-create \
  --manifest-id <manifest-id> \
  --goal "Domain Admins" \
  --count 4 \
  --strategy smart-random \
  --mode kali \
  --json
```

Wait on the trajectory job and list the results:

```bash
dn worlds job-wait <job-id>
dn worlds trajectory-list --manifest-id <manifest-id>
```

Each trajectory record carries `success`, a `termination_reason`, the goal, and a step
count.

<a id="4-replay-the-trajectory"></a>

## 4. Replay the trajectory

In the web app, open **Worlds → Trajectories**, click a completed trajectory, and
select the **Steps** tab. The replay inspector shows each step’s command, output,
target, and state transitions with next/previous navigation. See
[Replay & artifacts](../replay/index.md) for what each field means.

<a id="next"></a>

## Next

- Swap `--mode kali` for [`agent` mode](../agent-mode/index.md) to run your own capability
  against the environment.
- Feed the trajectory dataset into [SFT or RL training](../training/index.md).
- Customize what’s generated with explicit `--num-users`, `--num-hosts`, and `--domain`
  in [Manifests](../manifests/index.md).
