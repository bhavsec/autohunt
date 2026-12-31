<a id="restart-and-launch-dreadnode"></a>
# Trust an internal certificate

Source: [https://docs.dreadnode.io/self-hosting/client-tls-trust/](https://docs.dreadnode.io/self-hosting/client-tls-trust/)

<a id="_top"></a>

> Connect the AutoHunt TUI, CLI, and SDK to a deployment secured by a private CA or self-signed certificate.

Obtain the root CA and any intermediate CA certificates from your platform operator through a
trusted channel. Ask for these PEM files:

- `organization-root.crt` — the public root certificate to install in the OS trust store
- `organization-ca-bundle.pem` — the root plus any intermediate CA certificates, used to verify
  the ingress chain

For a temporary self-signed evaluation certificate, the leaf certificate is also its own root.
Install that certificate as the trust anchor.

> **Distribute certificates, never private keys**
>
> CA certificates are public trust material. Never distribute `tls.key`, copy the ingress TLS Secret
> to a workstation, or mount that Secret into a sandbox. The operator keeps the ingress private key;
> clients receive only root and intermediate CA certificates.

<a id="know-which-certificate-goes-where"></a>

## Know which certificate goes where

The server and client hold different parts of the TLS setup:

| Material | Location | Purpose |
| --- | --- | --- |
| Ingress certificate chain | Kubernetes Secret as `tls.crt` | Identifies the AutoHunt host to clients |
| Ingress private key | Kubernetes Secret as `tls.key` | Proves the server owns the certificate; never leaves the cluster |
| Root and intermediate CA certificates | Workstation and runtime trust stores | Let clients verify the ingress certificate chain |

The browser used for device login must trust the same AutoHunt origin as the CLI. A browser can
use a different store from the OS, so verify both browser login and a AutoHunt client connection.

<a id="verify-the-operator-provided-ca"></a>

## Verify the operator-provided CA

Inspect the root certificate and compare its SHA-256 fingerprint with the value the operator sent
through a second trusted channel:

```bash
export ORGANIZATION_ROOT=/absolute/path/to/organization-root.crt
export ORGANIZATION_CA=/absolute/path/to/organization-ca-bundle.pem


openssl x509 -in "$ORGANIZATION_ROOT" \
    -noout -subject -issuer -fingerprint -sha256
# sha256 Fingerprint=8A:...
```

Confirm that the bundle validates the certificate served by AutoHunt. SNI makes the ingress
controller select the certificate for the configured hostname:

```bash
export DOMAIN=autohunt.acme.internal


openssl s_client \
    -connect "${DOMAIN}:443" \
    -servername "$DOMAIN" \
    -showcerts </dev/null 2>/dev/null |
    openssl x509 -out /tmp/autohunt-endpoint-leaf.pem


openssl verify \
    -CAfile "$ORGANIZATION_CA" \
    -verify_hostname "$DOMAIN" \
    /tmp/autohunt-endpoint-leaf.pem
# /tmp/autohunt-endpoint-leaf.pem: OK
```

If verification fails, ask the operator for the missing root or intermediate certificate or have
them correct the chain served by the ingress. Do not download a certificate from the endpoint and
trust it automatically.

<a id="extract-a-temporary-self-signed-certificate"></a>

### Extract a temporary self-signed certificate

Endpoint extraction is a fallback for a temporary self-signed evaluation certificate, where the
leaf is its own trust anchor. It is not a way to discover a private CA root because servers
normally omit the root from the chain they send.

```bash
export DOMAIN=autohunt.acme.internal


openssl s_client \
    -connect "${DOMAIN}:443" \
    -servername "$DOMAIN" </dev/null 2>/dev/null |
    openssl x509 -out /absolute/path/to/autohunt-self-signed.crt


openssl x509 \
    -in /absolute/path/to/autohunt-self-signed.crt \
    -noout -subject -issuer -fingerprint -sha256
```

Before using the extracted certificate, compare its SHA-256 fingerprint with the operator through
a trusted channel. Matching the live endpoint alone does not establish trust.

<a id="install-the-root-in-the-os-trust-store"></a>

## Install the root in the OS trust store

Install `organization-root.crt` into the workstation’s OS store. The AutoHunt TUI, CLI, SDK
platform client, `dn/*` model gateway, trace exporter, spawned local runtime, and remote runtime
connections all use this native trust store. If your operator supplied more than one trust anchor,
repeat the install command for each root certificate.

Remote runtimes are reached at `<sandbox-id>-<port>.sandbox.<your-domain>` over both HTTPS and
WebSocket. That authority needs a certificate your workstation trusts — usually the same wildcard
chain the platform host uses. If the platform connects but every runtime fails to connect, the
wildcard sandbox authority is the first thing to check: confirm it resolves in DNS and that its
certificate chains to a root you installed above.

Native trust also covers OCI registry connections, capability bundle downloads, dataset and model
CLI downloads, training checkpoint downloads, remote MCP connections (including SSE fallback and
OAuth requests), Worlds training clients, and vLLM serving and rollout clients. Install the CA for
each configured service in the trust store of the machine running that client. A successful platform
login does not verify the certificates served by separate registry, storage, MCP, or model hosts.

Presigned HTTPS downloads from S3/MinIO use native trust through the capability, dataset, model,
and checkpoint download paths listed above. Direct S3/MinIO storage access through `s3fs` uses
AWS client trust configuration instead; it is not covered by these native-trust helpers. For a
private CA, set `AWS_CA_BUNDLE` to an absolute path to a PEM CA bundle before starting the client.

<a id="debian-and-ubuntu"></a>

### Debian and Ubuntu

Copy the root into the local CA directory, then rebuild the system bundle:

```bash
sudo install -m 0644 \
    "$ORGANIZATION_ROOT" \
    /usr/local/share/ca-certificates/autohunt-organization-root.crt
sudo update-ca-certificates
```

`update-ca-certificates` adds the root to `/etc/ssl/certs/ca-certificates.crt` while preserving the
distribution’s public roots. Remove it by deleting the exact local anchor and rebuilding:

```bash
sudo rm /usr/local/share/ca-certificates/autohunt-organization-root.crt
sudo update-ca-certificates --fresh
```

<a id="rhel-and-fedora"></a>

### RHEL and Fedora

Copy the root into the system anchor directory, then rebuild the extracted trust bundles:

```bash
sudo install -m 0644 \
    "$ORGANIZATION_ROOT" \
    /etc/pki/ca-trust/source/anchors/autohunt-organization-root.crt
sudo update-ca-trust extract
```

Remove it by deleting the exact anchor and rebuilding:

```bash
sudo rm /etc/pki/ca-trust/source/anchors/autohunt-organization-root.crt
sudo update-ca-trust extract
```

<a id="macos"></a>

### macOS

Add the root to the System keychain so every user can trust it:

```bash
sudo security add-trusted-cert \
    -d -r trustRoot \
    -k /Library/Keychains/System.keychain \
    "$ORGANIZATION_ROOT"
```

Remove the certificate and its trust settings by SHA-256 fingerprint:

```bash
CA_SHA256=$(
    openssl x509 -in "$ORGANIZATION_ROOT" -noout -fingerprint -sha256 |
    cut -d= -f2 |
    tr -d :
)
sudo security delete-certificate \
    -t -Z "$CA_SHA256" \
    /Library/Keychains/System.keychain
```

<a id="windows"></a>

### Windows

Open PowerShell as the user who runs AutoHunt, then import the root into that user’s trusted root
store:

```powershell
$OrganizationRoot = 'C:\absolute\path\to\organization-root.cer'
$Certificate = Import-Certificate `
    -FilePath $OrganizationRoot `
    -CertStoreLocation 'Cert:\CurrentUser\Root'
$Certificate.Thumbprint
# 4D1B...
```

Use `Cert:\LocalMachine\Root` from an administrator PowerShell session for machine-wide trust.
Remove the current-user certificate by its thumbprint:

```powershell
$Thumbprint = (Get-PfxCertificate -FilePath $OrganizationRoot).Thumbprint
Remove-Item -Path "Cert:\CurrentUser\Root\$Thumbprint"
```

After any OS-store change, open `https://dreadnode.acme.internal` in the browser used for device
login. Managed browsers can maintain a separate trust store; import the same root through the
browser’s enterprise policy if it still reports an unknown issuer.

<a id="restart-and-launch-autohunt"></a>

## Restart and launch AutoHunt

Restart AutoHunt after changing the OS trust store, then verify the API, log in, and launch the
TUI. New client processes and TLS contexts pick up CA additions and removals.

```bash
export AUTOHUNT_SERVER=https://dreadnode.acme.internal


curl "$AUTOHUNT_SERVER/api/v1/health"
# {"status":"ok"}


ah login --server "$AUTOHUNT_SERVER" --profile acme-prod
ah whoami --profile acme-prod
ah --profile acme-prod
```

The device-login browser must also trust `https://dreadnode.acme.internal`. A successful API health
check proves the OS store validates the platform endpoint; completing a model turn and confirming
its trace reached the platform verifies the model and OTLP paths.

The TUI starts a local runtime with the same native trust behavior. Restart `ah` after CA changes so
the TUI and runtime create fresh TLS contexts. Remote OpenSandbox runtimes use their image’s OS
store and must be rebuilt and recreated after CA rotation.

<a id="match-a-tls-failure-to-the-fix"></a>

## Match a TLS failure to the fix

| Symptom | Next action |
| --- | --- |
| `CERTIFICATE_VERIFY_FAILED` or `unable to get local issuer certificate` | Install the missing root in the OS store, repair the intermediate chain served by the ingress, and restart AutoHunt |
| Hostname mismatch | Replace the ingress certificate with one whose SAN covers the configured hostname; see [TLS certificates](../tls/index.md#use-an-existing-certificate) |
| Certificate expired or not yet valid | Check `openssl x509 -in certificate.pem -noout -dates` and the client clock, then renew the certificate or correct the clock |
| Browser succeeds but CLI fails | Confirm the CA is in the OS store used by the AutoHunt process, then restart `ah` |
| API succeeds but model or trace traffic fails | Restart `ah` to recreate every TLS context; configure remote OpenSandbox trust separately |

Keep verification enabled while diagnosing these failures. AutoHunt does not provide
`--ca-bundle`, `--trusted`, or `--insecure` flags.

<a id="related"></a>

## Related

- [TLS certificates](../tls/index.md) — configure and verify the ingress certificate
- [Outbound TLS trust](../outbound-tls-trust/index.md) — trust private CAs from the API and
  bundled LiteLLM
- [Connect clients](../connect-clients/index.md) — select the server, profile, and credentials
- [Sandbox runtime](../sandbox-runtime/index.md#trust-a-private-ca-in-opensandbox) — give
  interactive OpenSandbox runtimes the same root
