<!-- AUTO-GENERATED — do not hand-edit. -->
<!-- source: packages/docs/src/content/docs/platform/settings.mdx -->
<!-- public: https://docs.dreadnode.io/platform/settings/ -->
<!-- bundle: dreadnode-concepts.json (regenerate via `just docs sync` or pre-commit) -->

# Settings

> Understand what the app settings area controls, who can change it, and how it relates to other administration pages.

Settings is the app’s entry point for organization and user configuration. It is not one single resource — it is the shell that groups the configuration pages for general org settings, members, workspaces, secrets, chat models, and billing.

## How settings maps to the app

| Section     | Route role in the app                           | Primary operator question                                     | Deep-dive page                            |
| ----------- | ----------------------------------------------- | ------------------------------------------------------------- | ----------------------------------------- |
| General     | org identity and top-level configuration        | how should this organization appear and who can manage it?    | [Organizations](./organizations.md) |
| Members     | membership and role management                  | who belongs here and what can they manage?                    | [Organizations](./organizations.md) |
| Workspaces  | workspace creation and sharing                  | where should work happen and who gets access?                 | [Workspaces](./workspaces.md)       |
| Secrets     | personal provider credentials                   | which keys do I want available for my runs and evaluations?   | [Secrets](./secrets.md)             |
| Chat Models | chat UI model availability                      | which inference models should appear in my assistant picker?  | [Chat models](./chat-models.md)     |
| Preferences | navigation, notification and marketing controls | which navigation and communication preferences should I keep? | this page                                 |
| Billing     | SaaS credits and payment controls               | how do we pay for usage and keep workloads running?           | [Credits](./credits.md)             |

## What lives in settings

| Section     | What it controls                                                                                                          |
| ----------- | ------------------------------------------------------------------------------------------------------------------------- |
| General     | organization display name, description, URL key visibility, and max-member visibility                                     |
| Members     | organization membership, invitations, and permission management                                                           |
| Workspaces  | workspace creation, sharing, and per-workspace access management                                                          |
| Secrets     | provider API keys and custom environment variables                                                                        |
| Chat Models | your own BYOK model additions alongside the platform’s configured `dn/*` models                                           |
| Preferences | which navigation Dreadnode opens in, desktop notification toggles, and marketing email subscription (`Dreadnode Updates`) |
| Billing     | credits, auto-refill, transactions, and usage in SaaS mode                                                                |

The settings shell also surfaces an invite banner when an organization appears to be solo and the current user can manage members. In the app, that banner uses the `Invite Team` action to send you directly into membership management.

## Common operator tasks

| If you need to…                                              | Go to         | Why                                                               |
| ------------------------------------------------------------ | ------------- | ----------------------------------------------------------------- |
| rename the org or review org-level limits                    | `General`     | this is the top-level org metadata surface                        |
| invite coworkers and adjust roles                            | `Members`     | org membership and permission changes happen here                 |
| create a shared delivery area for a team or engagement       | `Workspaces`  | workspace creation and access live here                           |
| add your own provider key for future runs                    | `Secrets`     | secrets are user-owned even though they are managed from settings |
| decide which chat models appear in your chat UI              | `Chat Models` | this is a user preference surface, not the artifact registry      |
| subscribe or unsubscribe from product-update marketing email | `Preferences` | this controls `Dreadnode Updates` only, not transactional email   |
| configure payment methods, auto-refill, or usage guardrails  | `Billing`     | this is the SaaS billing and credits surface                      |

## Important distinctions

### Settings versus platform resources

Settings is the place where operators configure the platform. It is not where they execute work.

* Use registry pages such as [Capabilities](../capabilities/overview.md), [Datasets](https://docs.dreadnode.io/datasets/overview/), and [Models](https://docs.dreadnode.io/models/overview/) when you are browsing shared artifacts.
* Use execution pages such as [Evaluations](https://docs.dreadnode.io/evaluations/overview/) or [Runtimes](../runtimes/overview.md) when you are running work.
* Use settings when you are changing who can use the platform, what credentials exist, or what defaults appear in the UI.

### Chat models versus model artifacts

`Chat Models` inside settings is about which inference models appear in your chat UI and whether the required provider keys are configured — see [Chat models](./chat-models.md) for the full mechanic.

That is different from [Models](https://docs.dreadnode.io/models/overview/), which is the registry for stored versioned model artifacts.

Note

If a user says “models” ambiguously, clarify whether they mean chat inference models or stored model artifacts.

## Section-by-section workflows

### General

Use `General` when you are changing organization identity and operator-facing defaults.

* update the display name and descriptive metadata people see in the app
* review the stable organization key used in URLs and API paths
* review organization-level limits that affect collaboration and membership growth
* note that the current app exposes the key for reference, but does not let you rename it here
* treat this as the top-level org control surface, not a place to manage projects or runtime state

### Members

Use `Members` when you are changing who belongs to the organization and what they can do.

* invite teammates by email and manage pending invitations
* change organization roles when responsibilities change
* remove members who should no longer have access
* expect the UI to encourage invites when the org looks like a solo workspace and the current user can manage membership

### Workspaces

Use `Workspaces` when you are deciding where work should live and who can collaborate on it.

* create a workspace for a client, team, or engagement
* grant direct user access or share through teams
* use default workspaces for private individual work and shared workspaces for collaborative work
* in SaaS mode, expect plan checks around workspace creation and updates

### Secrets

Use `Secrets` when you are storing credentials that you personally want to inject into runs.

* add provider keys with canonical preset names such as `OPENAI_API_KEY`
* rotate or delete credentials without exposing plaintext values in API responses
* remember that secrets remain **user-owned**, even though settings is where they are managed
* choose `secret_ids` when you start a runtime or create an evaluation because settings does not automatically inject every saved secret everywhere

### Chat Models

Use `Chat Models` when you are adding your own BYOK models to the interactive assistant UI — available platform models appear alongside your additions. See [Chat models](./chat-models.md) for the full mechanic, including which provider key each BYOK model needs.

### Preferences

Use `Preferences` when you are managing account-level navigation and communication controls.

* choose which navigation Dreadnode opens in with `Use the new navigation`; see [New navigation (beta)](./new-navigation.md)
* toggle desktop notifications for long-running task completion alerts
* subscribe or unsubscribe from the `Dreadnode Updates` marketing list
* note that transactional emails (verification, password reset, operational notices) are independent from marketing preference

### Billing

Use `Billing` when you are managing credits-backed usage in SaaS deployments.

* review the current balance, warning state, and transaction history
* configure auto-refill thresholds and monthly caps
* inspect saved payment method details
* follow the Enterprise link when the deployment uses invoicing or custom reporting instead of credits-backed self-serve billing

## Permissions and deployment behavior

* Organization owners can edit general settings and membership-related configuration.
* Secrets remain user-owned even though the settings shell is where they are managed.
* Billing is available only when credits are enabled. On Enterprise installs, opening an organization billing URL redirects you to that organization’s General settings, including from a saved bookmark.
* The Enterprise link appears only when credits are enabled.

## Permission guide

| Section     | Scope                              | Safe default assumption                                            |
| ----------- | ---------------------------------- | ------------------------------------------------------------------ |
| General     | organization                       | org-admin action                                                   |
| Members     | organization                       | org-admin action with invite and role management                   |
| Workspaces  | organization plus workspace access | org-level creation plus workspace-sharing controls                 |
| Secrets     | user                               | each user manages their own credentials                            |
| Chat Models | user                               | treat as a per-user model-picker preference, not a registry write  |
| Preferences | user                               | per-user communication preferences for notifications and marketing |
| Billing     | organization, SaaS only            | owner-level billing action                                         |

## SaaS versus Enterprise

| Deployment mode | What to expect in settings                                                                       |
| --------------- | ------------------------------------------------------------------------------------------------ |
| SaaS            | `Billing` is visible, credits are active, and auto-refill or payment-method workflows may appear |
| Enterprise      | Billing is hidden; direct organization billing links redirect to General settings                |

## What agents should assume

* Settings is a grouping surface, not one API object.
* Different sections have different permission checks.
* `Chat Models` and registry `Models` are separate concepts.
* `Chat Models` is user-scoped even though it is presented inside the settings shell.
* Billing visibility depends on deployment configuration, so do not assume it exists everywhere.
* Settings tells you where configuration is managed, but execution-time choices such as `secret_ids` still happen when a runtime or evaluation is created.
