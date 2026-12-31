# TLS certificates

Source: [https://docs.dreadnode.io/self-hosting/tls/](https://docs.dreadnode.io/self-hosting/tls/)

<a id="_top"></a>

> Configure and verify HTTPS for Dreadnode on Helm or Embedded Cluster installations.

TLS is **chart configuration**, applied by a redeploy. The certificate itself lives in a
Kubernetes Secret you create either way; the reference to it is a Helm value
(`global.tls.secretName`), an Admin Console field, or the `tls_secret_name` KOTS ConfigValues item.
All three paths are covered below.

Dreadnode uses three client-facing authorities:

- `dreadnode.example.com` for the frontend and API
- `storage.dreadnode.example.com` for the MinIO S3 API
- `*.sandbox.dreadnode.example.com` for OpenSandbox runtime HTTP and WebSocket traffic

The certificate presented by your ingress controller must cover all three in its
Subject Alternative Name (SAN) extension. Use the two exact names plus the one wildcard:
a wildcard matches only a single DNS label, so `*.dreadnode.example.com` covers
`storage.dreadnode.example.com` but neither the apex nor a runtime hostname two labels
deep.

One Secret can carry all three SANs, and the sandbox gateway falls back to
`global.tls.secretName` by default. Keep them separate — with
`global.sandbox.tls.secretName` — when the wildcard comes from a different issuer or
renewal process. Installs running E2B sandboxes need only the first two names.

> **Note**
>
> This page configures HTTPS for Dreadnode on ports 80 and 443. The Embedded Cluster Admin Console
> on port 30000 has separate TLS configuration; changing the Dreadnode TLS Secret does not change
> the Admin Console certificate. To replace the Admin Console certificate later, see Replicated’s
> [Admin Console TLS guide](https://docs.replicated.com/embedded-cluster/v2/embedded-tls-certs).

> **Gateway API installs terminate TLS on the Gateway**
>
> This page applies to Ingress mode. When the platform is exposed through [Gateway API
> HTTPRoutes](../configuration/index.md#gateway-api), TLS terminates on your Gateway’s listener
> and the chart does not read `global.tls.secretName` — configure the certificate on the Gateway
> instead, covering both hostnames above.

<a id="before-you-begin"></a>

## Before you begin

You need:

- DNS records for all three authorities pointing at your ingress IP
- A PEM-encoded certificate chain and matching private key
- Cluster access to the namespace where Dreadnode is installed

Use the full certificate chain, with the leaf certificate first followed by any
intermediate certificates, as `tls.crt`. Use the unencrypted private key as `tls.key`.

<a id="use-an-existing-certificate"></a>

### Use an existing certificate

For production, request a certificate from a public certificate authority or your
organization’s internal certificate authority. Include these SANs:

```text
DNS:dreadnode.example.com
DNS:storage.dreadnode.example.com
DNS:*.sandbox.dreadnode.example.com
```

The SANs, rather than only the certificate’s Common Name, determine which hostnames the
certificate covers. Public certificate authorities issue wildcard SANs only after a DNS-01
challenge, so plan for a DNS provider your issuer can automate against.

<a id="generate-a-self-signed-certificate-for-evaluation"></a>

### Generate a self-signed certificate for evaluation

For a temporary test environment, generate a self-signed certificate:

```bash
openssl req -x509 -nodes -newkey rsa:2048 -sha256 -days 365 \
    -keyout tls.key \
    -out tls.crt \
    -subj "/CN=dreadnode.example.com" \
    -addext "subjectAltName=DNS:dreadnode.example.com,DNS:storage.dreadnode.example.com,DNS:*.sandbox.dreadnode.example.com"
```

Confirm that all three SANs are present:

```bash
openssl x509 -in tls.crt -noout -ext subjectAltName
```

> **Caution**
>
> A self-signed certificate can be loaded and served normally, but browsers do not trust it
> automatically. A self-signed certificate still needs SANs that match both Dreadnode hostnames.
> After the ingress serves it correctly, follow [Trust an internal
> certificate](../client-tls-trust/index.md) to configure browsers and the current Python
> clients. Distribute only the issuing CA certificate, or the self-signed `tls.crt`; never
> distribute `tls.key` or the complete TLS Secret.

<a id="access-the-install-namespace"></a>

## Access the install namespace

The TLS Secret must be in the same namespace as the Dreadnode Ingress resources.

<a id="helm"></a>

### Helm

Set `NAMESPACE` to the namespace used by your Helm release:

```bash
export NAMESPACE=dreadnode
kubectl get namespace "$NAMESPACE"
```

If you installed into another namespace, use that namespace instead.

<a id="embedded-cluster"></a>

### Embedded Cluster

Run the shell command from the directory that contains the `dreadnode` installer:

```bash
sudo ./dreadnode shell
export NAMESPACE=kotsadm
kubectl get namespace "$NAMESPACE"
```

Embedded Cluster installs Dreadnode in `kotsadm`. Run `kubectl` directly inside the
shell — see [Access Kubernetes](../embedded-cluster/index.md#access-kubernetes) if
`kubectl` tries to connect to `127.0.0.1:8080`.

<a id="create-or-update-the-tls-secret"></a>

## Create or update the TLS Secret

Create `dreadnode-tls` from the certificate and key:

```bash
kubectl -n "$NAMESPACE" create secret tls dreadnode-tls \
    --cert=/path/to/tls.crt \
    --key=/path/to/tls.key \
    --dry-run=client -o yaml | kubectl apply -f -
```

The dry-run and apply pattern creates the Secret when it is absent and updates it when
it already exists.

Confirm that Kubernetes stored it as a TLS Secret:

**kubernetes.io/tls**

```bash
kubectl -n "$NAMESPACE" get secret dreadnode-tls \
    -o jsonpath='{.type}{"\n"}'
```

Inspect the certificate stored in the Secret:

```bash
kubectl -n "$NAMESPACE" get secret dreadnode-tls \
    -o jsonpath='{.data.tls\.crt}' |
    base64 -d |
    openssl x509 -noout -subject -issuer -ext subjectAltName
```

<a id="configure-dreadnode"></a>

## Configure Dreadnode

<a id="tab-panel-0-0"></a>

**Helm**

Set the domain, scheme, Secret name, and redirect policy in your values overlay:

```yaml
global:
  domain: dreadnode.example.com
  scheme: https
  tls:
    secretName: dreadnode-tls
  ingress:
    httpsRedirect: auto
  sandbox:
    # Omit to reuse global.tls.secretName for *.sandbox.dreadnode.example.com.
    tls:
      secretName: dreadnode-sandbox-tls
```

Install or upgrade the release with that overlay:

```bash
helm upgrade --install dreadnode \
    oci://registry.replicated.com/dreadnode/dreadnode \
    --version <version> \
    --namespace "$NAMESPACE" \
    --create-namespace \
    -f values.yaml
```

<a id="tab-panel-0-1"></a>

**Admin Console**

You can enable HTTPS on the first deployment; you do not need to deploy over HTTP first.

1. Set **Config → Dreadnode Identity → URL Scheme** to **HTTPS**.
2. Set **Config → Networking & TLS → TLS Certificate Secret Name** to `dreadnode-tls`.
3. Leave **Config → Sandbox Runtime → Sandbox TLS Certificate Secret Name** empty when
   `dreadnode-tls` already covers `*.sandbox.dreadnode.example.com`; otherwise name the
   Secret that does.
4. Keep **HTTP to HTTPS Redirect** set to **Automatic** for Embedded Cluster’s Traefik.
5. Select **Save config**, then **Deploy**.

<a id="tab-panel-0-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    domain:
      value: dreadnode.example.com
    scheme:
      value: https
    tls_secret_name:
      value: dreadnode-tls
    https_redirect:
      value: auto
    # Omit to reuse tls_secret_name for the sandbox wildcard.
    sandbox_tls_secret_name:
      value: dreadnode-sandbox-tls
```

If the application was already deployed, saving is not enough by itself. Select **Deploy** to
apply the updated Ingress configuration.

> **A ConfigValues file does not create the TLS Secret**
>
> On a new Embedded Cluster host, start a ConfigValues-only installation on HTTP. After the cluster
> exists, enter `sudo ./dreadnode shell`, create `dreadnode-tls` in `kotsadm`, then enable HTTPS
> through the Admin Console and deploy. Use the KOTS ConfigValues block above only in an
> installation workflow that creates the Secret before the application chart is deployed.

<a id="redirect-http-to-https"></a>

## Redirect HTTP to HTTPS

`global.scheme` controls the URLs Dreadnode generates — frontend links, OAuth redirect
URIs, and presigned storage endpoints. On its own it does not change what your ingress
controller does on port 80.

Without a redirect, port 80 keeps serving a fully functional application. Because the
frontend makes relative `/api` requests, a bookmark or an open tab on `http://` loads a
working UI whose API traffic, including authentication cookies, crosses the network in
cleartext. Configure a redirect whenever `scheme` is `https`.

<a id="traefik"></a>

### Traefik

Traefik is the tested ingress controller and the one Embedded Cluster installs. When
`global.scheme` is `https` and the ingress class is `traefik`, the chart renders a
redirect automatically:

```yaml
global:
  scheme: https
  ingress:
    className: traefik
```

This creates a Traefik `Middleware` that answers port 80 with HTTP 308 to the
equivalent `https://` URL, and attaches it to the frontend, API, and MinIO Ingresses.
The 308 status preserves the request method, host, path, and query string, so an
in-flight `POST` is replayed as a `POST` rather than downgraded to a `GET`.

Embedded Cluster sets the ingress class to `traefik` and the redirect policy to `auto` by default,
so selecting **HTTPS** in the Admin Console is sufficient.

If Traefik is your cluster’s default IngressClass and you prefer to leave `className`
empty, request the redirect explicitly:

```yaml
global:
  ingress:
    httpsRedirect: traefik
```

<a id="other-ingress-controllers"></a>

### Other ingress controllers

Embedded Cluster uses its bundled Traefik controller. This section applies to Helm installs that
use another ingress controller.

The chart cannot render a portable redirect, and applying a Traefik `Middleware` to a cluster
running a different controller fails the install. Supply the equivalent annotation yourself. For
ingress-nginx:

```yaml
global:
  scheme: https
  ingress:
    className: nginx
    annotations:
      nginx.ingress.kubernetes.io/ssl-redirect: 'true'
```

Annotations set here apply to the frontend, API, and MinIO Ingresses.

If you handle the redirect outside the cluster, record that so the install notes stop
reporting it as unconfigured:

```yaml
global:
  ingress:
    httpsRedirect: none
```

> **Caution**
>
> `global.scheme: http` combined with a `global.tls.secretName` is rejected at install time. That
> combination serves TLS on port 443 while generating `http://` URLs for the same hostname. In the
> Admin Console, the **TLS Certificate Secret Name** field is hidden when the scheme is HTTP. The
> Embedded Cluster mapping omits the retained value, so switching to HTTP does not produce this
> invalid chart combination.

<a id="verify-https"></a>

## Verify HTTPS

First, confirm that every Dreadnode Ingress references the Secret:

```bash
kubectl -n "$NAMESPACE" get ingress \
    -o custom-columns='NAME:.metadata.name,HOSTS:.spec.rules[*].host,TLS_SECRET:.spec.tls[*].secretName'
```

Each Dreadnode Ingress should show `dreadnode-tls` in the `TLS_SECRET` column. The
`dreadnode-sandbox-server-gateway` Ingress shows the sandbox Secret when you set one, and
`dreadnode-tls` otherwise.

Then inspect the certificate selected by the ingress controller:

```bash
export DOMAIN=dreadnode.example.com


echo | openssl s_client \
    -connect "${DOMAIN}:443" \
    -servername "${DOMAIN}" 2>/dev/null |
    openssl x509 -noout -subject -issuer -ext subjectAltName
```

Repeat with `storage.dreadnode.example.com` and with any hostname under the sandbox
wildcard — the name need not belong to a live sandbox, since the certificate is selected
before routing:

```bash
echo | openssl s_client \
    -connect "sandbox-check.sandbox.${DOMAIN}:443" \
    -servername "sandbox-check.sandbox.${DOMAIN}" 2>/dev/null |
    openssl x509 -noout -subject -issuer -ext subjectAltName
```

The `-servername` argument sends Server Name Indication (SNI), which is how the ingress
controller selects a certificate. If the sandbox hostname returns the ingress controller’s
default certificate instead of yours, the wildcard SAN is missing or the sandbox Secret
points somewhere else.

Then confirm that port 80 redirects rather than serving the application:

```bash
curl -sSI http://dreadnode.example.com/ | head -n 1
# HTTP/1.1 308 Permanent Redirect
```

Repeat for `storage.dreadnode.example.com`. A `200` from either hostname means the
redirect is not in place and the application is still reachable over cleartext — see
[Redirect HTTP to HTTPS](#redirect-http-to-https).

Finally, check the API:

```bash
curl https://dreadnode.example.com/api/v1/health
# {"status":"ok"}
```

For a self-signed certificate, pass its trust anchor explicitly:

```bash
curl --cacert tls.crt https://dreadnode.example.com/api/v1/health
```

If DNS is not available yet, preserve the hostname and SNI while directing the request
to the ingress IP:

```bash
curl --cacert tls.crt \
    --resolve dreadnode.example.com:443:<ingress-ip> \
    https://dreadnode.example.com/api/v1/health
```

<a id="understand-the-traefik-default-certificate"></a>

## Understand the Traefik default certificate

Traefik chooses a certificate during the TLS handshake, before it evaluates HTTP
Ingress host and path rules. It uses the requested SNI hostname to make that choice.

If you open `https://<ingress-ip>` directly:

- the IP does not match a DNS-only certificate, so Traefik can present its default certificate
- the HTTP `Host` header does not match the Dreadnode Ingress, so Traefik can return its default 404

Both results are expected for an IP-based request. Test with the configured domain, or
use `curl --resolve` as shown above.

Seeing `TRAEFIK DEFAULT CERT` when requesting the configured domain is not expected.
Check that:

1. The Secret is in the Dreadnode namespace.
2. The Secret type is `kubernetes.io/tls`.
3. Every Ingress references the correct Secret name.
4. The certificate SANs include the exact requested hostname.
5. You deployed the configuration after entering the Secret name.

A self-signed issuer alone does not cause Traefik to use its default certificate. A
missing Secret, invalid certificate, wrong namespace, or hostname mismatch can.

<a id="per-ingress-tls"></a>

## Per-ingress TLS

`global.tls.secretName` covers the common case: one certificate for both hostnames. If
your API and MinIO traffic terminate on different load balancers with different
certificates, leave it empty and set per-subchart values:

- `dreadnode-api.ingress.tls`
- `dreadnode-frontend.ingress.tls`
- `dreadnode-base.minio.apiIngress.tls`
- `dreadnode-litellm.ingress.tls`
- `dreadnode-sandbox-server.gateway.ingress.tlsSecretName`

Subchart-local values always override the global cascade. The sandbox gateway reads
`global.sandbox.tls.secretName` before `global.tls.secretName`, so most installs set the
global rather than the subchart value.

Helm operators set these paths in their values overlay. On Embedded Cluster, put the same
umbrella-chart values under **Advanced Helm Values** or in the `advanced_helm_values` ConfigValues
item. See [Use the full Helm values
surface](../advanced-configuration/index.md#use-the-full-helm-values-surface).

<a id="authentication-cookies"></a>

## Authentication cookies

Cookie transport security follows `global.scheme`, which the chart passes to the API as
`PROTOCOL`. Under `scheme: https` the API sets the `Secure` attribute on the
`access_token` and `refresh_token` cookies, on the matching logout headers, and on the
OAuth session cookie. Browsers then refuse to send any of them over a cleartext
connection.

This is independent of the deployment profile. Self-hosted installs intentionally run
with `ENVIRONMENT=local`, which governs unrelated concerns such as API documentation
exposure and database pooling; it does not affect cookie security.

Under `scheme: http` these cookies are not marked `Secure`, because a browser would
otherwise refuse to store them and every login would fail silently. This is why an HTTPS
install reached over `http://` cannot log in — see
[Login fails silently](../troubleshooting/index.md#login-fails-silently).

There is no separate cookie-security setting to configure. If TLS terminates upstream of
the cluster, keep `scheme: https` and set `global.tls.skipCheck: true` as described in
[TLS terminated outside the cluster](#tls-terminated-outside-the-cluster) — the scheme
still describes how browsers reach you, so cookies are marked `Secure` automatically.

<a id="tls-terminated-outside-the-cluster"></a>

## TLS terminated outside the cluster

If a load balancer or service mesh terminates TLS before traffic reaches the cluster,
you can omit the Kubernetes TLS Secret:

<a id="tab-panel-1-0"></a>

**Helm**

```yaml
global:
  scheme: https
  tls:
    skipCheck: true
  ingress:
    httpsRedirect: none
```

<a id="tab-panel-1-1"></a>

**Admin Console**

Set **Config → Dreadnode Identity → URL Scheme** to **HTTPS** and **Config → Networking & TLS
→ HTTP to HTTPS Redirect** to **None**. Under **Advanced Helm Values**, add:

```yaml
global:
  tls:
    skipCheck: true
```

<a id="tab-panel-1-2"></a>

**KOTS ConfigValues**

```yaml
apiVersion: kots.io/v1beta1
kind: ConfigValues
spec:
  values:
    scheme:
      value: https
    https_redirect:
      value: none
    advanced_helm_values:
      value: |
        global:
          tls:
            skipCheck: true
```

This makes Dreadnode generate `https://` URLs without requiring an in-cluster TLS Secret. Configure
and verify the certificate at the external termination point, and include
`*.sandbox.dreadnode.example.com` in it — Dreadnode still hands browsers `https://` runtime URLs
under that authority. The HTTP-to-HTTPS redirect is also yours to configure there; confirm the
external listener does not proxy port 80 through to the cluster.
