# Export your data

Source: [https://docs.dreadnode.io/platform/export-your-data/](https://docs.dreadnode.io/platform/export-your-data/)

<a id="_top"></a>

> Download your capabilities, task environments, datasets, models, chat sessions, evaluations, and AI red teaming findings.

Each kind of data has its own export path. This page shows one representative command or action for
each, and links to the page that has the details.

<a id="before-you-start"></a>

## Before you start

[Install the CLI and run `ah login`](../../getting-started/quickstart/index.md). For sign-in options, see
[Authentication](../../getting-started/authentication/index.md).

<a id="capabilities-and-task-environments"></a>

## Capabilities and task environments

Pull every capability and task environment in your organization into local directories:

```bash
ah capability sync https://app.dreadnode.io ./capabilities
ah task sync https://app.dreadnode.io ./tasks
```

If you self-host AutoHunt, use your own platform URL.

Export a task set with its member task environments:

```bash
ah task-set pull <ref> ./task-sets --with-members
```

See [Loading Hub content](../../self-hosting/loading-hub-content/index.md), [`ah capability`](../../cli/capability/index.md),
[`ah task`](../../cli/task/index.md), and [`ah task-set`](../../cli/task-set/index.md).

<a id="datasets"></a>

## Datasets

```bash
ah dataset list
ah dataset pull <ref> --output <path>
```

Datasets have no bulk export. Pull them one at a time. See [`ah dataset`](../../cli/dataset/index.md).

<a id="models"></a>

## Models

```bash
ah model list
ah model pull <ref> --output <path>
```

Models have no bulk export. Pull them one at a time. See [`ah model`](../../cli/model/index.md).

<a id="chat-sessions"></a>

## Chat sessions

In the App, open the session, choose **More actions**, then copy or download the transcript. From
the CLI:

```bash
ah session export <id>
```

Sessions export one at a time. See [Sessions](../../chat/sessions/index.md) and
[`ah session`](../../cli/session/index.md).

<a id="evaluations"></a>

## Evaluations

In the App, open the evaluation and click **Download all logs**. From the CLI:

```bash
ah evaluation export <id>
```

Evaluations export one at a time. See [Running evaluations](../../evaluations/running/index.md) and
[`ah evaluation`](../../cli/evaluation/index.md).

<a id="ai-red-teaming"></a>

## AI red teaming

In the App, click **Download Parquet** on the findings table. For PDF and CSV reports, open
**AI Red Teaming > Reports**.

Findings export one project at a time. See [Export](../../ai-red-teaming/platform/export/index.md) and
[Reports](../../ai-red-teaming/platform/reports/index.md).

<a id="secrets"></a>

## Secrets

Secret values can’t be exported. See [Secrets](../secrets/index.md).
