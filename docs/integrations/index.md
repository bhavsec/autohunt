# Integrations

Source: [https://docs.dreadnode.io/integrations/](https://docs.dreadnode.io/integrations/)

<a id="_top"></a>

> Run agents from Slack and send reviewed output to HackerOne, Linear, or your own webhook.

Mention the Dreadnode app in Slack to run an agent and follow its progress in the thread.
[Run agents from Slack](slack/index.md) walks through connecting your workspace,
starting a task, and choosing what the channel sees.

<a id="send-reviewed-output-to-external-systems"></a>

## Send reviewed output to external systems

An agent finds a vulnerability. You want it in HackerOne, Linear, or your own system, but you don’t
want to hand the agent a credential and let it send whatever it likes. Integrations give you a
controlled handoff from agent output to an external destination.

You decide where results can go and what each payload looks like. Before anything leaves Dreadnode,
a reviewer can inspect the rendered payload and confirm the submission.

> **Before you begin**
>
> Your deployment must enable submission integrations. You also need permission to manage
> integration connections and submission actions in the target organization and project.

<a id="a-connection-says-where-to-send"></a>

## A connection says where to send

A connection holds the address and credentials for one destination. It might point to your security
team’s HackerOne program, Linear team, or an HTTPS endpoint owned by your SOC. Connections
belong to the organization, so several projects can safely reuse the same destination.

Dreadnode encrypts connection credentials and never shows their full values after you save them.
Testing a connection checks that Dreadnode can use its configuration before you attach it to a
project workflow.

<a id="an-action-says-what-to-send"></a>

## An action says what to send

A submission action connects one type of project output to a connection. For example, an action can
turn a `finding` into a Linear issue payload and offer **Submit to…** when a reviewer opens that
finding.

The action’s JSON template controls the payload. You can pull values such as the finding title,
severity, evidence, and project name from the output. The preview shows the fully rendered result,
not the template, so the reviewer sees exactly what the destination will receive.

Keeping connections and actions separate means you configure a credential once, then choose how
each project uses it.

<a id="set-up-your-first-integration"></a>

## Set up your first integration

1. Open **Org Settings → Integrations**.
2. Use the **+** button in **Connections** to add and test the destination.
3. Select the project that produces the output in **Projects**.
4. Use the **+** button in **Actions** to choose an output type, connection, and payload template.
5. Open **Agents → Output**, select a matching result, and choose **Submit to…**.
6. Review the payload and confirm the submission.

Dreadnode records the payload, result, destination, and submitting user for every attempt. Successful
HackerOne and Linear submissions also link back to the external record.

<a id="let-agents-prepare-the-review-queue"></a>

## Let agents prepare the review queue

Turn on **Allow agents to stage** when you want an agent to prepare submissions for later review.
The agent cannot contact the destination. It can only place matching outputs in
**Staged Findings**, where a person reviews, dismisses, or submits them.

Use **Submit to…** when you are already looking at one result. Use **Staged Findings** when an agent
has collected several results or you want to review them in a batch. Both paths show the rendered
payload before anything is sent.

<a id="choose-where-results-go"></a>

## Choose where results go

[HackerOne](hackerone/index.md)

[Linear](linear/index.md)

[Webhooks](webhooks/index.md)

> **Enterprise networking**
>
> SaaS webhooks require public HTTPS targets. Enterprise and self-hosted operators can allow private
> webhook targets. API workers need outbound access to HackerOne, Linear, or the webhook host you
> configure.

<a id="go-deeper"></a>

## Go deeper

[Connections](connections/index.md)

[Submission actions](actions/index.md)

[Review and submit results](submissions/index.md)
