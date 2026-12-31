# First model deployment

Source: [https://docs.dreadnode.io/self-hosting/first-model/](https://docs.dreadnode.io/self-hosting/first-model/)

<a id="_top"></a>

> Add the first dn/* model deployment so chat, agents, and evaluations have something to run on.

A fresh install has no model deployments, and every model picker stays empty until you add
one. Do this once, right after you create the platform owner. It is the same on Helm and
Embedded Cluster — model deployments live in the product, not in the chart, so nothing here
requires a redeploy.

Until a deployment exists, the home page says so: a **No model deployments** notice that
links a platform admin straight to the deployment list, and tells everyone else to ask an
admin. It clears on its own once the first deployment is saved.

<a id="save-a-credential"></a>

## Save a credential

Sign in as the platform owner and open **Admin → Credentials → Add credential**.
For a self-hosted OpenAI-compatible endpoint, save:

```text
Name:      gpu-cluster
API Key:   <endpoint-api-key>
API Base:  http://vllm.internal:8000/v1
```

Use the URL reachable from the LiteLLM pod. For a commercial provider such as
OpenAI or Anthropic, save the key but leave API Base empty.

<a id="add-a-deployment"></a>

## Add a deployment

Open **Admin → Model Deployments**, and select
**Add deployment**:

```text
Model Name:     dn/security-model
Provider Model: openai/<model-id>
Credential:     gpu-cluster
```

- **Model Name** must start with `dn/`. A deployment without that prefix is invisible to
  every model surface in the platform.
- Put the provider’s own model identifier in **Provider Model**, prefixed with the provider —
  `openai/…` for any OpenAI-compatible endpoint you host, `bedrock/…`, `azure/…`, and so on.
  LiteLLM’s [provider documentation](https://docs.litellm.ai/docs/providers) is the reference for
  the exact string and any extra parameters your provider needs; [Configure any
  provider](../model-deployments/index.md#configure-any-provider) explains how to map it onto
  these fields.
- Select **Test connection** and confirm it succeeds before choosing **Create deployment**.

For an unsaved connection test, the form’s **API Base** wins over `api_base` in **Advanced
Parameters**, which wins over the selected credential’s **API Base**. When all three are empty,
the test uses the provider’s default endpoint. Testing a saved deployment uses that saved row.

If you are moving between environments, **Actions → Import deployments** loads a previously
exported configuration instead. Exports never include API keys.

> **Note**
>
> Routing changes apply immediately. A model picker served by another API replica can take up to
> about a minute to refresh. If the model still does not appear, check **Admin → Diagnostics** and
> [Model deployment creation returns
> 503](../troubleshooting/index.md#model-deployment-creation-returns-503).

<a id="whats-next"></a>

## What’s next

[Model deployments](../model-deployments/index.md)Configure any provider, credentials, api\_base precedence, custom pricing, and routing.

[Connect clients](../connect-clients/index.md)Point the TUI, CLI, and SDK at your deployment.
