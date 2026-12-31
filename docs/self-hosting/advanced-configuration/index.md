# Chart overrides and tuning

Source: [https://docs.dreadnode.io/self-hosting/advanced-configuration/](https://docs.dreadnode.io/self-hosting/advanced-configuration/)

<a id="_top"></a>

> Configure logging, worker concurrency, API environment variables, restricted security contexts, pod disruption budgets, and extra manifests for self-hosted Dreadnode.

Everything on this page is **chart configuration**, applied by a redeploy. Helm operators set
values in an overlay. Embedded Cluster operators use dedicated Admin Console fields or their
matching KOTS ConfigValues items. **Advanced Helm Values** is the escape hatch for everything
without a dedicated Embedded Cluster field.

<a id="use-the-full-helm-values-surface"></a>

## Use the full Helm values surface

The same umbrella-chart values document works on all three configuration paths:

<a id="tab-panel-0-0"></a>

**Helm**

Put the values in your Helm overlay:

```yaml
dreadnode-api:
  config:
    workers:
      concurrency:
        evaluation: 2
```

<a id="tab-panel-0-1"></a>

**Admin Console**

Open **Config → Advanced Helm Values → Helm Values** and paste the umbrella-chart document:

```yaml
dreadnode-api:
  config:
    workers:
      concurrency:
        evaluation: 2
```

Select **Save config**, run the preflight checks, then select **Deploy**. The installer merges
this document after the dedicated fields, so an advanced value wins when both interfaces set
the same chart key.

<a id="tab-panel-0-2"></a>

**KOTS ConfigValues**

Put the same document in the `advanced_helm_values` item:

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    advanced_helm_values:
      value: |
        dreadnode-api:
          config:
            workers:
              concurrency:
                evaluation: 2
```

The values persist across configuration changes and upgrades. Paste the values document without a
leading `---` separator; Embedded Cluster indents it into a larger document during deployment.

Chart schemas validate the settings they cover. For example, a misspelled
`dreadnode-api.config.loging` key is rejected, and an unsupported logging level is rejected with
the allowed values. Not every subchart has a complete schema, so preflight success does not prove
every advanced key is valid. Verify the rendered workload after changing an advanced setting.

> **Do not store secrets in Advanced Helm Values**
>
> Advanced Helm Values is plain text in both the Admin Console and ConfigValues file. Create a
> Kubernetes Secret and reference it from the values document instead of pasting passwords, tokens,
> or private keys.

<a id="open-the-shell-for-kubernetes-resources"></a>

## Open the shell for Kubernetes resources

SSH to an Embedded Cluster controller node, then start the shell shipped with the installer:

```bash
sudo ./dreadnode shell
```

The shell puts `kubectl` and `helm` on `PATH` and configures access to the cluster. Dreadnode runs
in the `kotsadm` namespace. Use it for Kubernetes resources such as Secrets that the values document
references, not for chart-value overrides. Run commands inside this shell without `sudo`, then type
`exit` when you finish.

<a id="logging"></a>

## Logging

<a id="tab-panel-1-0"></a>

**Helm**

```yaml
dreadnode-api:
  config:
    logging:
      level: info
      structured: false
```

<a id="tab-panel-1-1"></a>

**Admin Console**

Open **Config → Logging**. Set **Log Level** and **Emit structured JSON logs**. The UI offers
`debug`, `info`, `warning`, and `error`.

<a id="tab-panel-1-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    log_level:
      value: "info"
    log_structured:
      value: "0"
```

Supported levels are `trace`, `debug`, `info`, `success`, `warning`, `error`,
and `critical`. Use `debug` while investigating an incident. `trace` is much
more verbose and is intended for framework-level diagnosis.

The Admin Console offers the four common levels. To use `trace`, `success`, or `critical` on
Embedded Cluster, set `dreadnode-api.config.logging.level` through
[Advanced Helm Values](#use-the-full-helm-values-surface).

<a id="worker-concurrency"></a>

## Worker concurrency

Each API pod runs workers for evaluations, Worlds jobs, training, and
optimization. The default concurrency is one worker of each type per API pod.

<a id="tab-panel-2-0"></a>

**Helm**

```yaml
dreadnode-api:
  replicaCount: 2
  config:
    workers:
      concurrency:
        evaluation: 2
        worlds: 2
        training: 1
        optimization: 1
```

<a id="tab-panel-2-1"></a>

**Admin Console**

Open **Config → Scaling & Resources**, enable **Set API replicas and worker concurrency**, then
set **API Replicas** and each **Concurrent … per Pod** field.

<a id="tab-panel-2-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    scaling_customize:
      value: "1"
    api_replicas:
      value: "2"
    worker_concurrency_evaluation:
      value: "2"
    worker_concurrency_worlds:
      value: "2"
    worker_concurrency_training:
      value: "1"
    worker_concurrency_optimization:
      value: "1"
```

Increase a value when its queue is backing up and the API pod has available CPU
and memory. Every API replica runs its own set of workers, so adding replicas
raises total concurrency as well. The resource preset controls how much CPU and memory each pod
gets; these settings control how much of it runs in parallel. Check the pods have headroom against
the preset before raising either.

<a id="additional-environment-variables"></a>

## Additional environment variables

Use `extraEnv` or `extraEnvFrom` only for API settings that do not have a
first-class chart value:

<a id="tab-panel-3-0"></a>

**Helm**

```yaml
dreadnode-api:
  extraEnv:
    - name: SOME_FEATURE_FLAG
      value: 'true'
  extraEnvFrom:
    - secretRef:
        name: my-extra-secrets
```

<a id="tab-panel-3-1"></a>

**Admin Console**

Open **Config → Advanced Helm Values → Helm Values** and paste the Helm block shown in the
preceding tab.

<a id="tab-panel-3-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    advanced_helm_values:
      value: |
        dreadnode-api:
          extraEnv:
            - name: SOME_FEATURE_FLAG
              value: "true"
          extraEnvFrom:
            - secretRef:
                name: my-extra-secrets
```

Prefer `extraEnvFrom` for credentials so they remain in Kubernetes Secrets.
For Embedded Cluster, create the referenced Secret from the
[cluster shell](#open-the-shell-for-kubernetes-resources):

```bash
kubectl -n kotsadm create secret generic my-extra-secrets \
  --from-literal=SOME_API_TOKEN='<api-token>' \
  --dry-run=client -o yaml | kubectl apply -f -
```

Deploy the configuration, then inspect the effective Deployment if you need to verify the
rendered environment:

```bash
kubectl -n kotsadm get deployment dreadnode-api -o yaml
```

For supported chart settings and defaults, pull the chart’s values file — API
settings live under the `dreadnode-api` key:

```bash
helm show values oci://registry.replicated.com/dreadnode/dreadnode --version <version>
```

<a id="restrict-container-security-contexts"></a>

## Restrict container security contexts

Clusters with a restrictive admission policy (Pod Security Admission `restricted`, Kyverno, Gatekeeper) often reject containers that don’t declare `allowPrivilegeEscalation: false`, a capability drop and a seccomp profile. Dreadnode’s own service containers already disallow privilege escalation and drop all capabilities. The rest is off by default, so upgrades leave running workloads unchanged: the bundled data stores, the API’s wait-for init containers, the sandbox pod’s init container and egress sidecar, and a seccomp profile on the API, frontend and docs pods. Turn them on together:

<a id="tab-panel-4-0"></a>

**Helm**

```yaml
dreadnode-base:
  postgresql:
    containerSecurityContext: &restricted
      allowPrivilegeEscalation: false
      capabilities:
        drop: [ALL]
      seccompProfile:
        type: RuntimeDefault
  clickhouse:
    initContainerSecurityContext: *restricted
    containerSecurityContext: *restricted
  minio:
    containerSecurityContext: *restricted
dreadnode-api:
  podSecurityContext:
    seccompProfile:
      type: RuntimeDefault
  initContainers:
    waitFor:
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: [ALL]
dreadnode-frontend:
  podSecurityContext:
    seccompProfile:
      type: RuntimeDefault
dreadnode-docs:
  podSecurityContext:
    seccompProfile:
      type: RuntimeDefault
dreadnode-sandbox-server:
  execdInstallerSecurityContext: *restricted
  egress:
    securityContext:
      allowPrivilegeEscalation: false
      capabilities:
        drop: [ALL]
```

<a id="tab-panel-4-1"></a>

**Admin Console**

Open **Config → Pod Security & Disruption Budgets**, select **Restrict container security contexts**, save the configuration, and deploy.

<a id="tab-panel-4-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    restricted_security_contexts:
      value: '1'
```

`minio.containerSecurityContext` also covers the Job that creates the MinIO buckets, and the ClickHouse init container keeps its `runAsUser: 101`. The sandbox egress sidecar still runs as root with `NET_ADMIN`, which it needs to install its packet filter, so a policy that forbids either needs an exception scoped to the `egress` container. The agent’s own `sandbox` container isn’t changed, because restricting it blocks `sudo`; see [Tighten sandbox pod security contexts](../sandbox-runtime/index.md#tighten-sandbox-pod-security-contexts).

Each `containerSecurityContext` replaces the container’s securityContext as a whole, so you can add fields such as `readOnlyRootFilesystem` per data store. Check each workload after you add one, since the data stores write outside their volumes.

<a id="create-pod-disruption-budgets"></a>

## Create pod disruption budgets

<a id="tab-panel-5-0"></a>

**Helm**

```yaml
dreadnode-api:
  podDisruptionBudget:
    enabled: true
dreadnode-base:
  postgresql:
    podDisruptionBudget:
      enabled: true
```

<a id="tab-panel-5-1"></a>

**Admin Console**

Open **Config → Pod Security & Disruption Budgets**, select **Create PodDisruptionBudgets**, save the configuration, and deploy. This creates a budget for every workload.

<a id="tab-panel-5-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    pod_disruption_budgets:
      value: '1'
```

On the Helm path each workload has its own `podDisruptionBudget` block, all off by default: `dreadnode-api`, `dreadnode-frontend`, `dreadnode-docs`, `dreadnode-litellm`, `dreadnode-sandbox-controller`, `dreadnode-sandbox-server` and `dreadnode-sandbox-server.gateway`, plus `postgresql`, `clickhouse` and `minio` under `dreadnode-base`. A budget defaults to `maxUnavailable: 1`, so a single-replica workload can still be drained from its node. Set `minAvailable` instead (an integer or a percentage) to hold pods up during a drain; it takes precedence over `maxUnavailable`.

<a id="add-extra-manifests"></a>

## Add extra manifests

Use `extraObjects` for resources your cluster policy requires that the chart doesn’t ship, such as a LimitRange or a NetworkPolicy. Helm renders each entry with the release, through `tpl`, so it can reference `.Release` and `.Values`:

```yaml
extraObjects:
  - apiVersion: v1
    kind: LimitRange
    metadata:
      name: '{{ .Release.Name }}-container-defaults'
    spec:
      limits:
        - type: Container
          default:
            cpu: 500m
            memory: 512Mi
```
