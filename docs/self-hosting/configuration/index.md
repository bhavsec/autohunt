# Configuration overview

Source: [https://docs.dreadnode.io/self-hosting/configuration/](https://docs.dreadnode.io/self-hosting/configuration/)

<a id="_top"></a>

> Choose how to configure networking, data stores, sandboxes, authentication, and advanced settings for self-hosted Dreadnode.

Everything in the Configure group is **chart configuration**. It is declarative, it is applied
by a redeploy, and it rolls pods. Dreadnode exposes the same chart settings through three
configuration interfaces:

| Interface | Use it for | Configuration shape |
| --- | --- | --- |
| **Helm** | Existing Kubernetes clusters | Umbrella-chart values overlay |
| **Admin Console** | Interactive Embedded Cluster installs and edits | Labeled fields under **Config** |
| **KOTS ConfigValues** | Automated Embedded Cluster installation | Replicated `ConfigValues` YAML |

Settings that live in the running product instead — model deployments, credentials, users,
organizations, signup rules — are not here. See
[Model deployments](../model-deployments/index.md) and
[Users and organizations](../users-and-organizations/index.md).

Every configuration section below uses the same three tabs. Your selection follows you across
this section. A KOTS ConfigValues file uses the Admin Console field’s internal item name, not the
Helm value path. Every ConfigValues scalar is a string, including numbers and booleans; password
items use `valuePlaintext` so KOTS encrypts them during installation.

> **ConfigValues automates the initial installation**
>
> Embedded Cluster accepts a ConfigValues file during the initial install. Update an existing
> Embedded Cluster deployment through the Admin Console; headless updates are not supported.

Start with the domain, scheme, ingress class, and resource preset on this page.
Use the focused guides for settings that need additional infrastructure or
verification.

[TLS certificates](../tls/index.md)Prepare a certificate, create the Kubernetes Secret, and verify HTTPS.

[Outbound TLS trust](../outbound-tls-trust/index.md)Trust private CAs when the API or bundled LiteLLM connects to HTTPS services.

[External data stores](../external-data-stores/index.md)Replace bundled PostgreSQL, ClickHouse, or MinIO with managed services.

[Sandbox runtime](../sandbox-runtime/index.md)Choose on-cluster OpenSandbox or E2B cloud sandboxes, and route browsers to runtimes.

[Authentication and email](../authentication-and-email/index.md)Configure SMTP, OAuth providers, and signup policy.

[Chart overrides and tuning](../advanced-configuration/index.md)Tune logging and worker concurrency or inject additional environment variables.

<a id="domain-and-scheme"></a>

## Domain and scheme

The domain appears in every URL Dreadnode generates, including OAuth redirects,
presigned S3 URLs, and password reset links.

<a id="tab-panel-0-0"></a>

**Helm**

Set both values in your Helm overlay:

```yaml
global:
  domain: dreadnode.example.com
  scheme: https # http (default) or https
```

<a id="tab-panel-0-1"></a>

**Admin Console**

Open **Config → Dreadnode Identity**. Set **Domain** to `dreadnode.example.com` and **URL
Scheme** to **HTTPS**.

<a id="tab-panel-0-2"></a>

**KOTS ConfigValues**

A ConfigValues-only Embedded Cluster installation should start on HTTP because the TLS Secret
does not exist in the new cluster yet:

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    domain:
      value: dreadnode.example.com
    scheme:
      value: http
```

Set both values correctly before first use. When you change either value, redeploy the release and
access Dreadnode through the newly configured URL. Before changing an Embedded Cluster install
from HTTP to HTTPS, create the TLS Secret and follow [TLS certificates](../tls/index.md).

The domain also seeds the OpenSandbox runtime authority: leaving the sandbox domain empty derives
`sandbox.<domain>`, so changing the platform domain moves the wildcard that browsers use to reach
runtimes. Update DNS and the certificate alongside it — see [Route browsers to OpenSandbox
runtimes](../sandbox-runtime/index.md#route-browsers-to-opensandbox-runtimes).

<a id="ingress"></a>

## Ingress

The chart emits standard Kubernetes Ingress resources. Set the class to the
controller that should reconcile them:

<a id="tab-panel-1-0"></a>

**Helm**

```yaml
global:
  ingress:
    className: traefik
    annotations: {}
    httpsRedirect: auto # auto | traefik | none
```

<a id="tab-panel-1-1"></a>

**Admin Console**

Open **Config → Networking & TLS**. Set **Ingress Class Name**, **Ingress Annotations**, and
**HTTP to HTTPS Redirect**. Keep the default class, `traefik`, for Embedded Cluster.

<a id="tab-panel-1-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    ingress_class_name:
      value: traefik
    https_redirect:
      value: auto
```

Add `ingress_annotations` to the same document only when your controller requires them:

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    ingress_class_name:
      value: traefik
    https_redirect:
      value: auto
    ingress_annotations:
      value: |
        nginx.ingress.kubernetes.io/ssl-redirect: "true"
```

Global annotations cascade to the API, frontend, docs, and MinIO Ingress resources.
Use subchart-specific annotations only when one route needs different
controller behavior.

Choosing `https` decides what URLs Dreadnode generates. It does not by itself
stop the ingress controller answering on port 80, so a bookmarked `http://`
link still loads a working UI whose API calls travel in cleartext. The
`httpsRedirect` setting is what closes that:

| Value | Behavior |
| --- | --- |
| `auto` | Default. Renders a Traefik redirect Middleware when an enabled Ingress resolves to class `traefik`. Covers Embedded Cluster, which bundles Traefik. |
| `traefik` | Always renders it. Use when Traefik is the cluster’s default class and you left `className` empty. |
| `none` | Renders nothing. Use only when a load balancer or proxy ahead of the cluster already redirects. |

On a Helm install using another controller, the chart cannot render a portable redirect, so you
own it through annotations. For ingress-nginx:

```yaml
global:
  ingress:
    className: nginx
    annotations:
      nginx.ingress.kubernetes.io/ssl-redirect: 'true'
```

<a id="gateway-api"></a>

## Gateway API

If your cluster routes traffic through the Kubernetes Gateway API — Istio, Envoy
Gateway, Cilium, or Traefik’s gateway provider — the chart can expose the
platform as `HTTPRoute` resources attached to your existing Gateway instead of
Ingress:

<a id="tab-panel-2-0"></a>

**Helm**

```yaml
global:
  httproute:
    parentRefs:
      - name: main-gateway
        namespace: gateway-system


dreadnode-api:
  ingress:
    enabled: false
  httproute:
    enabled: true


dreadnode-frontend:
  ingress:
    enabled: false
  httproute:
    enabled: true


dreadnode-base:
  minio:
    apiIngress:
      enabled: false
    httproute:
      enabled: true


dreadnode-sandbox-server:
  gateway:
    ingress:
      enabled: false
    httproute:
      enabled: true
```

If the LiteLLM proxy is enabled, switch `dreadnode-litellm` the same way.
Each service accepts its own `httproute.parentRefs`, `hostnames`, `matches`,
and `filters` when the shared cascade is not enough — see the chart README
for the full key reference.

<a id="tab-panel-2-1"></a>

**Admin Console**

Open **Config → Networking & TLS**. Set **Traffic Routing** to **Gateway API
(HTTPRoute)**, then set **Gateway Name**, and optionally **Gateway
Namespace** and **Gateway Listener Name**. The ingress-only fields (TLS
Secret, class, annotations, redirect) disappear — they do not apply in this
mode.

Embedded Cluster does not show this option: it bundles Traefik serving
Ingress, and ships no Gateway API CRDs.

<a id="tab-panel-2-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    exposure_mode:
      value: exposure_gateway
    gateway_name:
      value: main-gateway
    gateway_namespace:
      value: gateway-system
```

The chart never creates the Gateway — your cluster operator owns it, along with
its listeners and certificates. Ingress and HTTPRoute are mutually exclusive per
service, and the chart fails the render with a pointed error if both are
enabled.

Requirements on the Gateway side:

- The Gateway API CRDs and a controller must be installed, and the Gateway you
  reference must exist. Cross-namespace attachment requires the Gateway’s
  `allowedRoutes` to admit the install namespace.
- Listeners must cover `<domain>`, `storage.<domain>` (the MinIO S3 endpoint),
  and the wildcard sandbox authority `*.sandbox.<domain>` used for per-sandbox
  URLs — a wildcard `*.<domain>` listener alongside the `<domain>` one covers
  storage, but the sandbox authority nests one level deeper and needs its own
  `*.sandbox.<domain>` listener with a matching wildcard certificate.
- Under `scheme: https`, TLS terminates on the Gateway’s listener
  (`mode: Terminate` with `certificateRefs`), so the chart does not require
  `global.tls.secretName`. The HTTP-to-HTTPS redirect is also the Gateway’s
  job — an HTTP listener answering with a `RequestRedirect` filter, or your
  controller’s equivalent.

After deploying, confirm the routes attached:

```bash
kubectl -n <namespace> get httproute
# NAME                 HOSTNAMES                     AGE
# dreadnode-api        ["dreadnode.example.com"]     1m
# dreadnode-frontend   ["dreadnode.example.com"]     1m
# dreadnode-docs       ["dreadnode.example.com"]     1m
# dreadnode-minio      ["storage.dreadnode.example.com"]   1m
# dreadnode-sandbox-server-gateway   ["*.sandbox.dreadnode.example.com"]   1m
```

A route that never becomes `Accepted` in its status conditions usually means no
listener matches its hostname, or the Gateway’s `allowedRoutes` rejects the
namespace.

<a id="documentation"></a>

## Documentation

**Plane: chart values / Admin Console.** The documentation you are reading ships inside the
release and is served by the deployment at `/docs` on your domain, so every help link in the
application resolves without leaving your network. The same workload serves the offline CLI and
SDK install at `/docs/clients`, which is where the install command shown in the application
points. The default `installUrl` is `/docs/clients`; the frontend resolves that path against the
browser’s current origin, so copied commands keep working through split DNS or a secondary
ingress. Both are on by default and need nothing from you.

Disable it only if your users should read documentation and install clients somewhere else, and
name both places at the same time. Help links resolve against `docsUrl` and the install command
is built from `installUrl`, so the chart refuses to render with the bundled workload turned off
and either one left empty. Naming a documentation mirror alone does not give anyone a way to
install a client.

<a id="tab-panel-3-0"></a>

**Helm**

```yaml
dreadnode-docs:
  enabled: false
dreadnode-api:
  config:
    docsUrl: https://docs.internal.example.com/
    installUrl: https://dreadnode.io
```

<a id="tab-panel-3-1"></a>

**Admin Console**

There is no dedicated field. Set both keys under **Advanced Helm Values**; this overrides
dedicated fields.

```yaml
dreadnode-docs:
  enabled: false
dreadnode-api:
  config:
    docsUrl: https://docs.internal.example.com/
    installUrl: https://dreadnode.io
```

<a id="tab-panel-3-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    advanced_helm_values:
      value: |
        dreadnode-docs:
          enabled: false
        dreadnode-api:
          config:
            docsUrl: https://docs.internal.example.com/
            installUrl: https://dreadnode.io
```

If you run your own ingress with the chart’s disabled, route `/docs` to the `dreadnode-docs`
Service the way you already route `/api`. In Gateway API mode the route is created for you.
What the bundled copy leaves out on an isolated network is described under
[Air-gapped installation](../air-gap/index.md#documentation).

<a id="client-ip-resolution"></a>

## Client IP resolution

<a id="tab-panel-4-0"></a>

**Helm**

```yaml
dreadnode-api:
  config:
    network:
      trustedProxyHops: 1
```

<a id="tab-panel-4-1"></a>

**Admin Console**

Open **Config → Networking & TLS** and set **Trusted Proxy Hops**.

<a id="tab-panel-4-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    trusted_proxy_hops:
      value: "1"
```

Dreadnode reads the client address this many hops from the right of
`X-Forwarded-For`. The default of `1` is correct when your ingress controller
is the only thing in front of the platform. Add one for each additional load
balancer or CDN. Setting it too low attributes activity to your load balancer
instead of the user; setting it too high lets a client spoof its own address in
the audit trail.

<a id="outbound-finding-submissions"></a>

## Outbound finding submissions

Item submission integrations deliver findings to external systems — Linear,
Jira, bug bounty platforms, and arbitrary webhooks. Turn them off if findings
must not leave your network:

<a id="tab-panel-5-0"></a>

**Helm**

```yaml
dreadnode-api:
  config:
    integrations:
      enabled: false
```

<a id="tab-panel-5-1"></a>

**Admin Console**

There is no dedicated field. Open **Config → Advanced → Advanced Helm
Values** and add:

```yaml
dreadnode-api:
  config:
    integrations:
      enabled: false
```

<a id="tab-panel-5-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    advanced_helm_values:
      value: |
        dreadnode-api:
          config:
            integrations:
              enabled: false
```

This is a hard stop rather than a display preference. The integrations API
refuses every request while it is off, so a user driving the API directly
cannot submit either, and a submission already in progress when you apply the
change is recorded as failed instead of being delivered.

Existing connections and submission history are kept. Turning integrations back
on makes them reachable again with nothing to reconfigure — but read the audit
trail first if you switched off in response to an incident, because the history
is unreachable through the product while the switch is off.

<a id="agents-in-slack"></a>

## Agents in Slack

Set `dreadnode-api.config.slack.enabled: false` to disable Slack for the deployment.
This chart setting takes effect after redeploying the API pods. For Embedded Cluster,
use **Config → Advanced → Advanced Helm Values**; there is no dedicated Slack field.
Advanced Helm Values overrides dedicated fields when they overlap.

<a id="tab-panel-6-0"></a>

**Helm**

```yaml
dreadnode-api:
  config:
    slack:
      enabled: false
```

<a id="tab-panel-6-1"></a>

**Admin Console**

Add to **Config → Advanced → Advanced Helm Values**:

```yaml
dreadnode-api:
  config:
    slack:
      enabled: false
```

<a id="tab-panel-6-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    advanced_helm_values:
      value: |
        dreadnode-api:
          config:
            slack:
              enabled: false
```

Slack defaults to enabled, independently of `config.integrations.enabled`.
The API subchart accepts `config.slack.enabled`; the umbrella prefixes it with
`dreadnode-api`. Both render the API environment variable `SLACK_ENABLED`.
Disabling Slack closes its connections and refuses Slack integration API requests.
Saved credentials and sessions remain, so re-enabling it lets saved connections resume.

When enabled, API pods need outbound HTTPS to `slack.com` and secure WebSocket
access to `wss-primary.slack.com` on port 443. Allow the Socket Mode WebSocket
hosts returned by Slack through your firewall or proxy. The Slack client honors
`HTTPS_PROXY` in the API environment. No inbound Slack route, request URL, or
public hostname is required: events arrive over the outbound Socket Mode connection.

Slack requires access to Slack’s public service and is unavailable on air-gapped
installations; set the switch to `false` on those deployments. Once networking is
ready, an organization owner can [connect a Slack workspace](../../integrations/slack/index.md)
from **Org Settings → Integrations**.

<a id="agent-policies"></a>

## Agent Policies

Agent Policies is under construction and its pages are hidden by default. To
preview them, set `config.agentPolicies.enabled: true` on the API subchart
(`dreadnode-api.config.agentPolicies.enabled` on the umbrella). Both render the
API environment variable `AGENT_POLICIES_ENABLED`.

<a id="storage-volumes"></a>

## Storage volumes

Bundled PostgreSQL, ClickHouse, and object storage each get their own volume:

<a id="tab-panel-7-0"></a>

**Helm**

```yaml
dreadnode-base:
  postgresql:
    primary:
      persistence:
        size: 8Gi
        storageClass: '' # empty uses the cluster default
  clickhouse:
    persistence:
      size: 10Gi
  minio:
    persistence:
      size: 10Gi
```

<a id="tab-panel-7-1"></a>

**Admin Console**

Open **Config → Data Stores**. Set **PostgreSQL Volume Size**, **ClickHouse Volume Size**, and
**Object Storage Volume Size** while each store remains in its in-cluster mode. Embedded
Cluster manages the StorageClass.

<a id="tab-panel-7-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    postgres_storage_size:
      value: 8Gi
    clickhouse_storage_size:
      value: 10Gi
    minio_storage_size:
      value: 10Gi
```

Size these before the first deploy. Growing a volume afterward requires a
StorageClass with `allowVolumeExpansion` plus a manual edit, and shrinking one
is not possible at all.

ClickHouse is the volume that fills first, because every agent run writes trace
spans to it. If you would rather cap growth than add disk, see the retention
settings in [Operations](../operations/index.md).

<a id="resource-sizing"></a>

## Resource sizing

<a id="tab-panel-8-0"></a>

**Helm**

```yaml
global:
  resourcesPreset: small # small | medium | large
```

<a id="tab-panel-8-1"></a>

**Admin Console**

Open **Config → Scaling & Resources** and set **Resource Preset**.

<a id="tab-panel-8-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    resources_preset:
      value: small # small | medium | large
```

The preset applies a component-specific resource profile across the release:

| Preset | Suggested deployment size | API requests | API limits | PostgreSQL requests | PostgreSQL limits |
| --- | --- | --- | --- | --- | --- |
| `small` | Up to about 10 users | 250m, 1536Mi | 1000m, 2Gi | 100m, 256Mi | 1000m, 512Mi |
| `medium` | About 10–40 users | 500m, 2Gi | 1000m, 3Gi | 250m, 512Mi | 1000m, 1Gi |
| `large` | More than 40 users | 1000m, 3Gi | 4000m, 8Gi | 500m, 1Gi | 2000m, 4Gi |

The `small` preset is the default. See
[Install with Helm — Resource guidance](../helm-install/index.md#resource-guidance) for cluster
capacity guidance. Resource presets do not size dynamically created OpenSandbox pods. Configure
their scheduling requests separately under **Sandbox Runtime**; see [Size OpenSandbox
pods](../sandbox-runtime/index.md#size-opensandbox-pods).

<a id="apply-changes"></a>

## Apply changes

<a id="tab-panel-9-0"></a>

**Helm**

Keep your overlay in source control and apply it with `helm upgrade`:

```bash
helm upgrade dreadnode oci://registry.replicated.com/dreadnode/dreadnode \
    --version <version> \
    --namespace <namespace> \
    -f values.yaml
```

<a id="tab-panel-9-1"></a>

**Admin Console**

Select **Save config**, review the pending changes, then select **Deploy**. Saving without
deploying does not update the running application.

<a id="tab-panel-9-2"></a>

**KOTS ConfigValues**

Pass the complete ConfigValues document during the initial Embedded Cluster installation:

```bash
sudo ./dreadnode install \
    --license license.yaml \
    --config-values dreadnode-config.yaml \
    --admin-console-password '<admin-console-password>'
```

Preflight checks run as part of the command. After installation, make configuration changes
through the Admin Console.

For settings without a dedicated Admin Console field or ConfigValues item, use
[Advanced Helm Values](../advanced-configuration/index.md#use-the-full-helm-values-surface).
For every available Helm value and its default, pull the chart’s values file:

```bash
helm show values oci://registry.replicated.com/dreadnode/dreadnode --version <version>
```
