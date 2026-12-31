# Self-Hosting

Source: [https://docs.dreadnode.io/self-hosting/](https://docs.dreadnode.io/self-hosting/)

<a id="_top"></a>

> Deploy Dreadnode on your own infrastructure with a Replicated enterprise license.

Dreadnode ships as a Helm chart distributed through the [Replicated](https://www.replicated.com/)
vendor platform. You install it on your own Kubernetes cluster or on a fresh VM — the platform,
data stores, and sandbox runtime all run inside your infrastructure.

![The platform control plane launches portable runtimes — managed cluster sandboxes, the operator TUI, or remote-deployed — which reach targets through their tools. In an air-gapped deployment, platform, runtimes, and targets all sit inside your enclave.](../assets/ae846c310a61-platform-runtimes-targets.YZrSt0p4_Z7h4VI.webp)

> **Note**
>
> Self-hosted deployment requires an enterprise license from Dreadnode, Inc. If you don’t have one,
> [reach out to us](https://dreadnode.io).

<a id="licensing"></a>

## Licensing

Dreadnode, Inc. licenses the platform images (`api`, `frontend`, `docs`) and the Helm charts under
your enterprise license agreement. Some components are open source and keep their own license:

| Component | License |
| --- | --- |
| Dreadnode SDK (`dreadnode` on PyPI) and the agent runtime image | Apache-2.0 |
| OpenSandbox server and egress images | Apache-2.0 |
| LiteLLM image (upstream LiteLLM, enterprise package removed) | MIT |

Each image states its license in the `org.opencontainers.image.licenses` label. The agent runtime
image ships third-party tool licenses in `/usr/share/licenses/`.

Every release also ships `THIRD_PARTY_NOTICES.md`. It lists each third-party component with its
version, license, and source location, and ends with the full text of each license. The file
matches the version you installed and works on air-gapped installs, because your install serves it.

To save it, sign in and select **Account Settings → Support → Download third-party notices**, or
go to `https://<your-domain>/third-party-notices`. Your browser downloads `THIRD_PARTY_NOTICES.md`.
Admin Console installs also show a “Download third-party notices” link on the dashboard.

<a id="how-this-section-is-organized"></a>

## How this section is organized

The work splits into six phases. The middle three matter most, because each one is a different
**plane** — a setting changed on one plane does not change the others.

| Phase | What it covers | Where the change lands |
| --- | --- | --- |
| **Plan** | Topology, ports, network requirements, install-path choice | Nothing yet |
| **Install** | Getting a running cluster | Your cluster |
| **Set up** | Run-once steps after pods are Ready | Mixed — mostly in-product |
| **Configure** | Domain, TLS, data stores, sandboxes, auth, logging | Helm values, Admin Console, or KOTS ConfigValues; restarts pods |
| **Administer** | Model deployments, credentials, users, organizations, signup rules | The running product; no redeploy |
| **Operate** | Health, backups, rotation, scaling, upgrades, troubleshooting | Day-2 runbooks |

Read that table as the answer to “where does this setting live?” — the question that costs
operators the most time. **Configure** is declarative and rolls pods. **Administer** is
in-product and takes effect immediately. **Operate** is what you do to a deployment that is
already correct.

<a id="plan"></a>

## Plan

[Architecture](architecture/index.md)Service topology, ingress routing, ports, and network requirements.

[Network trust boundaries](network-trust-boundaries/index.md)What the platform assumes about your cluster network, which credentials cross it in the clear, and how to segment it yourself.

Start here if a security review or a network change has to happen before the install does.

<a id="install"></a>

## Install

[Install with Helm](helm-install/index.md)Install on an existing Kubernetes cluster using the Helm CLI.

[Install with Embedded Cluster](embedded-cluster/index.md)One-command install on a fresh VM. Bundles Kubernetes, ingress, and the admin console.

[Install in an air-gapped environment](air-gap/index.md)Install, update, and support a cluster with no outbound internet access, on any path.

**Helm CLI** is the right choice when you already run Kubernetes and manage your own ingress
controller, DNS, and TLS. You pull the chart from the Replicated registry, pass a values overlay,
and run `helm install`.

**Embedded Cluster** is the right choice when you want a single VM with everything bundled — k0s,
Traefik, storage, and the Admin Console for configuration and updates. One curl, one install
command, done.

Both paths use the same chart and produce the same running platform. The difference is who manages
the cluster: you (Helm) or the installer (Embedded Cluster). Both require three DNS records — the
main hostname, its `storage` subdomain, and the `*.sandbox` wildcard that browsers use to reach
sandbox runtimes — and for HTTPS, one certificate covering all three.

**Air gap** is a variation on both rather than a third path. Images arrive ahead of the install
instead of being pulled during it, which changes the prerequisites and adds an entitlement to
arrange with us first.

<a id="set-up"></a>

## Set up

Pods running is not a finished install. These steps run once, and are identical on both install
paths.

[First admin account](first-admin/index.md)Sign in, claim platform ownership, and invite your team.

[First model deployment](first-model/index.md)Add the dn/\* model that every chat, agent, and evaluation surface reads from.

[Connect clients](connect-clients/index.md)Point the TUI, CLI, and SDK at your deployment instead of the hosted platform.

[Trust an internal certificate](client-tls-trust/index.md)What clients need before they will talk to a private-CA or self-signed deployment.

[Load Hub content](loading-hub-content/index.md)Copy capabilities, task environments, and task sets into a new deployment.

<a id="configure"></a>

## Configure

Use a Helm values overlay, Admin Console fields, or a KOTS ConfigValues file. Changing any of
these rolls pods. The configuration tabs stay synchronized as you move between pages.

[Configuration overview](configuration/index.md)Domain, scheme, ingress class, and resource sizing — plus how to apply changes.

[TLS certificates](tls/index.md)Prepare a certificate, create the Kubernetes Secret, and verify HTTPS.

[External data stores](external-data-stores/index.md)Replace bundled PostgreSQL, ClickHouse, or MinIO with managed services.

[Sandbox runtime](sandbox-runtime/index.md)Choose between on-cluster OpenSandbox and E2B cloud sandboxes.

[Authentication and email](authentication-and-email/index.md)SMTP delivery, GitHub, Google, and generic OIDC providers, and signup policy.

[Chart overrides and tuning](advanced-configuration/index.md)Logging, worker concurrency, and additional API environment variables.

<a id="administer"></a>

## Administer

In-product settings under **Admin**. They take effect on the running platform — no chart change,
no redeploy, same on both install paths.

[Model deployments](model-deployments/index.md)Shared dn/\* deployments, provider credentials, and the model catalog.

[Users and organizations](users-and-organizations/index.md)Organizations, user accounts, platform roles, and signup protection.

<a id="operate"></a>

## Operate

[Operations](operations/index.md)Health checks, database access, backups, secret rotation, scaling, and upgrades.

[Troubleshooting](troubleshooting/index.md)Symptom-first fixes for stuck pods, TLS, storage, and login failures.
