# Worlds

Source: [https://docs.dreadnode.io/cli/worlds/](https://docs.dreadnode.io/cli/worlds/)

<a id="_top"></a>

> Work with simulated network environments.

```bash
$ dn worlds <command>
```

Work with simulated network environments.

> **Shared options**
>
> Commands that hit the platform or a runtime server accept these flags:
>
> - `--profile`, `--server`, `--api-key`, `--organization`, `--workspace`, `--project` — authenticate and scope against a Dreadnode platform. See [Authentication](../../getting-started/authentication/index.md).

<a id="manifest-create"></a>

## manifest-create

```bash
$ dn worlds manifest-create
```

Create a new world manifest.

**Options**

- `--name` — Manifest name
- `--project-id` — Project ID to associate
- `--preset` — *[choices: small, medium, large, enterprise]*
- `--seed` — Random seed for reproducibility
- `--num-users` — Number of users to generate
- `--num-hosts` — Number of hosts to generate
- `--domain` — Domain name (repeatable)
- `--json` *(default `False`)*

<a id="manifest-list"></a>

## manifest-list

```bash
$ dn worlds manifest-list
```

List world manifests.

**Options**

- `--project-id` — Project ID filter
- `--created-by` — Filter by creator
- `--limit` *(default `50`)*
- `--json` *(default `False`)*

<a id="manifest-get"></a>

## manifest-get

```bash
$ dn worlds manifest-get <manifest-id>
```

Get a world manifest by ID.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="graph-nodes"></a>

## graph-nodes

```bash
$ dn worlds graph-nodes <manifest-id>
```

Get graph nodes for a world manifest.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--limit` *(default `1000`)*
- `--offset` *(default `0`)*
- `--json` *(default `False`)*

<a id="graph-edges"></a>

## graph-edges

```bash
$ dn worlds graph-edges <manifest-id>
```

Get graph edges for a world manifest.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--limit` *(default `5000`)*
- `--offset` *(default `0`)*
- `--json` *(default `False`)*

<a id="subgraph"></a>

## subgraph

```bash
$ dn worlds subgraph <manifest-id> <center>
```

Get a subgraph centered on a node.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `<center>`, `--center` *(**Required**)*
- `--depth` *(default `2`)*
- `--json` *(default `False`)*

<a id="principals"></a>

## principals

```bash
$ dn worlds principals <manifest-id>
```

Search principals in a world manifest.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--query`, `--search` — Search query
- `--principal-type` — Filter by principal type
- `--limit` *(default `50`)*
- `--json` *(default `False`)*

<a id="principal"></a>

## principal

```bash
$ dn worlds principal <manifest-id> <principal-id>
```

Get a principal by ID.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `<principal-id>`, `--principal-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="principal-details"></a>

## principal-details

```bash
$ dn worlds principal-details <manifest-id> <principal-id>
```

Get detailed info for a principal.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `<principal-id>`, `--principal-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="host"></a>

## host

```bash
$ dn worlds host <manifest-id> <host-id>
```

Get a host by ID.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `<host-id>`, `--host-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="host-details"></a>

## host-details

```bash
$ dn worlds host-details <manifest-id> <host-id>
```

Get detailed info for a host.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `<host-id>`, `--host-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="commands"></a>

## commands

```bash
$ dn worlds commands <manifest-id>
```

List commands for a world manifest.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="manifest-trajectories"></a>

## manifest-trajectories

```bash
$ dn worlds manifest-trajectories <manifest-id>
```

List trajectories for a world manifest.

**Options**

- `<manifest-id>`, `--manifest-id` *(**Required**)*
- `--limit` *(default `50`)*
- `--json` *(default `False`)*

<a id="trajectory-create"></a>

## trajectory-create

```bash
$ dn worlds trajectory-create --manifest-id <str>
```

Create a new world trajectory.

**Options**

- `--manifest-id` *(**Required**)*
- `--name` — Trajectory name
- `--project-id` — Project ID to associate
- `--goal` *(default `Domain Admins`)* — Target goal for trajectory
- `--count` *(default `1`)* — Number of trajectories to generate
- `--strategy` *(default `random`)* — *[choices: random, greedy, recon-first, smart-random]*
- `--max-steps` *(default `100`)* — Maximum steps per trajectory
- `--seed` *(default `42`)* — Random seed for reproducibility
- `--threads` *(default `1`)* — Number of parallel threads
- `--only-successful` *(default `False`)*
- `--mode` *(default `kali`)* — *[choices: kali, c2, agent]*
- `--runtime-id` — Runtime environment ID
- `--capability-name` — Capability to use
- `--agent-name` — Agent name within capability
- `--agent-model` — Model for the agent
- `--json` *(default `False`)*

<a id="trajectory-list"></a>

## trajectory-list

```bash
$ dn worlds trajectory-list
```

List world trajectories.

**Options**

- `--manifest-id` — Filter by manifest ID
- `--project-id` — Project ID filter
- `--created-by` — Filter by creator
- `--limit` *(default `50`)*
- `--json` *(default `False`)*

<a id="trajectory-get"></a>

## trajectory-get

```bash
$ dn worlds trajectory-get <trajectory-id>
```

Get a world trajectory by ID.

**Options**

- `<trajectory-id>`, `--trajectory-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="job-list"></a>

## job-list

```bash
$ dn worlds job-list
```

List world jobs.

**Options**

- `--project-id` — Project ID filter
- `--created-by` — Filter by creator
- `--kind` — *[choices: manifest\_generation, trajectory\_generation]*
- `--status`, `--state` — *[choices: queued, running, completed, failed, cancelled]*
- `--limit` *(default `50`)*
- `--json` *(default `False`)*

<a id="job-get"></a>

## job-get

```bash
$ dn worlds job-get <job-id>
```

Get a world job by ID.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*

<a id="job-wait"></a>

## job-wait

```bash
$ dn worlds job-wait <job-id>
```

Wait for a world job to complete.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--poll-interval-sec` *(default `5.0`)* — Polling interval in seconds
- `--timeout-sec` — Timeout in seconds for waiting
- `--json` *(default `False`)*

<a id="job-cancel"></a>

## job-cancel

```bash
$ dn worlds job-cancel <job-id>
```

Cancel a world job.

**Options**

- `<job-id>`, `--job-id` *(**Required**)*
- `--json` *(default `False`)*
