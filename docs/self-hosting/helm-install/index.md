# Install with Helm

Source: [https://docs.dreadnode.io/self-hosting/helm-install/](https://docs.dreadnode.io/self-hosting/helm-install/)

<a id="_top"></a>

> Install Dreadnode on an existing Kubernetes cluster using the Helm CLI.

```bash
helm registry login registry.replicated.com \
    --username <your-email> \
    --password <license-id>


export NAMESPACE=dreadnode


helm install dreadnode oci://registry.replicated.com/dreadnode/dreadnode \
    --version <version> \
    --namespace "$NAMESPACE" \
    --create-namespace \
    -f values.yaml
```

That’s the full install. The rest of this page covers what goes into `values.yaml`, what
your cluster needs before you run the command, and how to verify the install afterward.

<a id="before-you-install"></a>

## Before you install

Your cluster needs four things.

**Kubernetes 1.28 or later.** The chart gates this in `kubeVersion` — `helm install` will
refuse to run on older clusters.

**A default StorageClass with dynamic provisioning.** PostgreSQL, ClickHouse, and MinIO
each claim a PersistentVolume at install time. Without a class marked default, those PVCs
stay Pending forever, and the install reports a timeout waiting for one of those
components rather than naming storage — so check `kubectl get storageclass` first when a
statefulset never becomes ready.

Managed distributions do not always give you one. On EKS the `aws-ebs-csi-driver` addon
installs a working driver and no StorageClass at all; the stock `gp2` class is neither
marked default nor backed by a provisioner that still exists on Kubernetes 1.34. Create
one before you install:

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
  annotations:
    storageclass.kubernetes.io/is-default-class: 'true'
provisioner: ebs.csi.aws.com
volumeBindingMode: WaitForFirstConsumer
allowVolumeExpansion: true
parameters:
  type: gp3
```

A PVC created while no default exists does not bind retroactively once you add one. If
you get this wrong, delete the release and its PVCs and install again.

**An ingress controller.** The chart emits standard `networking.k8s.io/v1` Ingress resources
and does not install a controller. Traefik is tested and recommended — install it separately
before deploying Dreadnode. Other controllers (ingress-nginx, Contour, ALB) work in
principle but are untested; you may need controller-specific annotations via
`global.ingress.annotations`.

**DNS records** pointing at your ingress controller for three authorities:

- `<your-domain>` — serves the frontend at `/`, the API at `/api`, and this documentation at `/docs`
- `storage.<your-domain>` — serves the MinIO S3 API
- `*.sandbox.<your-domain>` — routes browser HTTP and WebSocket traffic to OpenSandbox runtimes

MinIO needs its own subdomain because S3 SDKs sign requests against host+path.
Path-prefix routing breaks signature validation.

<a id="resource-guidance"></a>

### Resource guidance

With bundled data stores and OpenSandbox enabled, the default `small` preset requests roughly
**1.6 vCPU and 4.8 Gi** across its always-on workloads. Each active sandbox additionally requests
**0.5 CPU and 512 MiB** by default, with 2 CPU / 2 GiB limits available for bursts. Provision
**8 vCPU and 16 Gi** as the supported floor so the platform, ingress controller, Kubernetes
system workloads, and several sandboxes have scheduling headroom.

Preset options: `small` (~10 users), `medium` (~10–40), `large` (40+). Set via
`global.resourcesPreset` in your values overlay. See
[Configuration — Resource sizing](../configuration/index.md#resource-sizing) for the
per-preset numbers.

<a id="registry-credentials"></a>

## Registry credentials

Your license file from Dreadnode contains the license ID. Use it to authenticate with the
Replicated registry:

```bash
helm registry login registry.replicated.com \
    --username <your-email> \
    --password <license-id>
```

Image pulls are proxied through `proxy.enterprise.dreadnode.io` using credentials bound to
your license. No manual `imagePullSecrets` wiring is needed.

A cluster with no outbound access pulls from a registry you mirror into instead, and must
set `replicated.isAirgap: true` so the Replicated SDK stops calling out. See
[Install in an air-gapped environment](../air-gap/index.md#helm-cli).

<a id="values-overlay"></a>

## Values overlay

`global.domain` is the only required field. Enable the bundled LiteLLM proxy in the same overlay
if this install should serve `dn/*` models:

```yaml
global:
  domain: dreadnode.example.com
  sandbox:
    # Empty defaults to sandbox.<global.domain>.
    domain: sandbox.dreadnode.example.com


dreadnode-litellm:
  enabled: true


dreadnode-api:
  config:
    litellm:
      enabled: true
```

The model list starts empty. Save a provider credential, then add a model from **Admin → Model
Deployments** after installation. See [First model deployment](../first-model/index.md).

To start with HTTPS (recommended if you have certificate material ready):

```yaml
global:
  domain: dreadnode.example.com
  scheme: https
  tls:
    secretName: dreadnode-tls
  sandbox:
    tls:
      secretName: dreadnode-sandbox-tls
```

Create the TLS Secret before running `helm install` — see
[TLS certificates](../tls/index.md).

<a id="common-overrides"></a>

### Common overrides

```yaml
global:
  # Ingress class if your controller isn't the cluster default
  ingress:
    className: traefik


  # Scale resources for larger deployments
  resourcesPreset: medium # small (default) | medium | large
```

Inspect the chart’s full values surface with
`helm show values oci://registry.replicated.com/dreadnode/dreadnode --version <version>`.
Most base install and networking choices live under `global.*`; the focused Configure pages show
the subchart values for data stores, sandboxes, authentication, and scaling.

<a id="install"></a>

## Install

```bash
export NAMESPACE=dreadnode


helm install dreadnode oci://registry.replicated.com/dreadnode/dreadnode \
    --version <version> \
    --namespace "$NAMESPACE" \
    --create-namespace \
    -f values.yaml
```

For releases on the **Stable** channel, the URL is
`oci://registry.replicated.com/dreadnode/dreadnode`. Beta and Unstable releases
include the channel: `oci://registry.replicated.com/dreadnode/beta/dreadnode`.

<a id="tls"></a>

## TLS

The chart defaults to HTTP so the first install can complete before certificate material
exists. Production installs should enable TLS. Follow
[TLS certificates](../tls/index.md) to prepare a certificate, create the Secret,
configure the values overlay, and verify the certificate selected by your ingress
controller.

The API, frontend, docs, and MinIO Ingresses pick up
`global.tls.secretName` automatically against their respective hostnames. If your API and
MinIO traffic terminate on different load balancers with different certificates, see
[Per-ingress TLS](../tls/index.md#per-ingress-tls).

The OpenSandbox gateway uses `global.sandbox.tls.secretName` when set, then falls back to
`global.tls.secretName`. The selected certificate must cover `*.sandbox.<your-domain>`.

<a id="verify-the-install"></a>

## Verify the install

<a id="wait-for-pods"></a>

### Wait for pods

```bash
kubectl -n "$NAMESPACE" get pods -l app.kubernetes.io/instance=dreadnode -w
```

All pods should reach Ready within a few minutes. If any stay Pending, check for missing
StorageClass or insufficient resources. If pods crash-loop, check logs:

```bash
kubectl -n "$NAMESPACE" logs deploy/dreadnode-api
```

<a id="check-the-api"></a>

### Check the API

```bash
curl http://dreadnode.example.com/api/v1/health
# {"status":"ok"}
```

<a id="check-the-documentation"></a>

### Check the documentation

The documentation for this release is served by the deployment itself. A `200` here
confirms the third path-routed backend on your domain:

```bash
curl -sI http://dreadnode.example.com/docs/ | head -1
# HTTP/1.1 200 OK
```

> **Caution**
>
> `kubectl port-forward` on the frontend pod does not work. The SvelteKit UI makes relative `/api/*`
> calls that depend on ingress path-routing. Use real DNS or add your domain to `/etc/hosts`
> pointing at the ingress controller’s IP.

<a id="without-dns-port-forward-the-ingress"></a>

### Without DNS (port-forward the ingress)

If DNS isn’t configured yet, port-forward the ingress controller — not individual pods:

```bash
kubectl port-forward -n traefik svc/traefik 8080:80
```

Add an `/etc/hosts` entry mapping your domain, `storage.<domain>`, and the exact hostname of any
runtime you test to `127.0.0.1`,
then open `http://<your-domain>:8080/` in a browser.

File and package transfers fail on this port: presigned storage URLs point at
`http://storage.<domain>/` without a port. To smoke-test uploads and downloads
too, forward port 80 instead (binding it requires root) and open
`http://<your-domain>/`:

```bash
sudo kubectl port-forward -n traefik svc/traefik 80:80
```

<a id="set-up-the-platform"></a>

## Set up the platform

Pods running is not a finished install. Continue with the post-install steps, which are the
same on both install paths:

1. [First admin account](../first-admin/index.md) — sign in and claim platform ownership
2. [First model deployment](../first-model/index.md) — every model picker stays empty until you add one
3. [Connect clients](../connect-clients/index.md) — point the TUI, CLI, and SDK at your deployment

Your Hub starts empty. See [Loading Hub content](../loading-hub-content/index.md) to populate it
with capabilities, task environments, and task sets from another platform.

<a id="auto-generated-credentials"></a>

## Auto-generated credentials

The chart generates random passwords for the bundled data stores. Retrieve them if you
need direct database access:

```bash
# PostgreSQL
kubectl -n "$NAMESPACE" get secret dreadnode-postgresql \
    -o jsonpath='{.data.password}' | base64 -d


# ClickHouse
kubectl -n "$NAMESPACE" get secret dreadnode-clickhouse \
    -o jsonpath='{.data.admin-password}' | base64 -d


# MinIO
kubectl -n "$NAMESPACE" get secret dreadnode-minio \
    -o jsonpath='{.data.rootPassword}' | base64 -d
```

The chart also generates `dreadnode-sandbox-server-api-key`, the key the API and the
OpenSandbox lifecycle server share. Upgrades preserve its existing value; see
[Secret rotation](../operations/index.md#opensandbox-api-key) to replace it.

The data-store secrets are annotated with `helm.sh/resource-policy: keep` — they survive
`helm uninstall` so reinstalls reuse the same credentials. The Fernet encryption key
(`dreadnode-api-encryption`) is also kept; without it, encrypted user secrets in
Postgres are unrecoverable.

<a id="upgrades"></a>

## Upgrades

```bash
helm upgrade dreadnode oci://registry.replicated.com/dreadnode/dreadnode \
    --version <new-version> \
    --namespace "$NAMESPACE" \
    -f values.yaml
```

Review the release notes before changing `<new-version>`. Migrations are forward-only, so
`helm rollback` is disabled — see [Upgrades](../operations/index.md#upgrades) for release
notifications, what runs during an upgrade, and recovery. If an upgrade produces an
unrecoverable state, the supported path is a clean reinstall — see
[Reinstall from scratch](#reinstall-from-scratch).

<a id="reinstall-from-scratch"></a>

## Reinstall from scratch

`helm uninstall` removes workloads but leaves PVCs and keep-annotated Secrets behind.
For a true clean slate:

```bash
helm uninstall dreadnode -n "$NAMESPACE"


# Delete persistent data
kubectl -n "$NAMESPACE" delete pvc \
    data-dreadnode-postgresql-0 \
    data-dreadnode-clickhouse-0 \
    data-dreadnode-minio-0


# Delete keep-annotated secrets
kubectl -n "$NAMESPACE" delete secret \
    dreadnode-postgresql \
    dreadnode-clickhouse \
    dreadnode-minio \
    dreadnode-api-encryption
```

Then run `helm install` again as if starting fresh.

> **Caution**
>
> This destroys all platform data — Postgres rows, ClickHouse traces, MinIO objects, and the Fernet
> encryption key. Snapshot anything you need first.
