# Organizations

Source: [https://docs.dreadnode.io/platform/organizations/](https://docs.dreadnode.io/platform/organizations/)

<a id="_top"></a>

> Understand how organizations group users, workspaces, and billing on Dreadnode.

Organizations are the top-level ownership boundary on Dreadnode. Everything else starts here:
membership, workspaces, credits, billing, and most platform URLs.

If you only need the hierarchy and boundary model, start with the [Manage
overview](../overview/index.md). This page is the organization deep dive.

<a id="what-an-organization-is"></a>

## What an organization is

An organization represents a team, company, or group that shares access to the platform. Each organization has:

- A unique `key` (URL slug) used in API paths and URLs
- A display `name`
- A member list with role-based access
- Workspaces that contain projects
- Billing and usage context in SaaS mode

In practice, the organization is the answer to “who owns this work?” The workspace then answers
“who inside that owner should collaborate on it?”

<a id="workflow-how-organizations-enter-daily-work"></a>

## Workflow: how organizations enter daily work

Organizations show up earlier in the product than many users realize.

1. During onboarding, Dreadnode validates your username and, in SaaS mode, your organization name.
2. The app redirects you into an organization-scoped URL.
3. Settings, membership, workspaces, registry pages, and billing all use that active organization
   context.
4. TUI and CLI profiles carry a default organization so later commands can resolve workspaces and
   projects underneath it.

If you are debugging a context mismatch, the organization is the first thing to verify.

<a id="membership-and-roles"></a>

## Membership and roles

Users are added to an organization as members. Each member has a role that determines their permissions:

| Role | What they can do |
| --- | --- |
| Owner | Full access — manage members, workspaces, billing, keys |
| Contributor | Create and manage workspaces and projects |
| Reader | View workspaces, projects, and traces |

Organization role is not the same thing as workspace permission. A user can be a broad org-level
member and still have limited access inside a specific shared workspace.

<a id="invitations"></a>

### Invitations

Organization owners can invite users by email. By default, Dreadnode sends an invite email with an acceptance link in the format `/accept/:inviteId`. Recipients can use the same link whether they already have an account or need to sign up first. New users are prompted to create an account and verify their email before accepting the invitation. When signups are closed, existing accounts can still sign in, and invitations work only for emails that already have an account.

Invitations have an expiration window and can be accepted or rejected by the recipient. API callers can disable email delivery (`send_email=false`) when they only need to generate or copy an invite link. External invites can be toggled on or off per organization.

Organization invitations and member management (role updates, removals) are available on all plans and require the **Owner** role.

Removing a member revokes their access to the organization and its workspaces, and deletes the
workspaces they solely own in that organization. Their Dreadnode account and completed onboarding
state remain intact. If they have no other organization memberships, the app shows **No active
organizations** until an owner invites them to another organization.

<a id="member-status"></a>

### Member status

Each row on the **Members** page carries a status. Members you have invited show as **invited**
until they accept, and as **expired** or **declined** if they never do.

A member marked **suspended** has had their Dreadnode account suspended by a platform
administrator. They keep their membership and role, but they cannot sign in, and their API keys
have been revoked. Suspension is account-wide rather than per organization, so it is not something
an organization owner can lift — contact your platform administrator. You can still remove a
suspended member from the organization if you no longer want them on the roster.

<a id="member-model-access"></a>

### Member model access

Organization owners can also set per-member access to platform-hosted `dn/*` models from the **Members** page.

- Use the **Model access** action on a member row.
- Leave **Allow all platform models** on for unrestricted access (`null` allowlist).
- Turn it off to choose a specific allowlist.
- Saving an empty allowlist denies all platform-hosted models for that member.

Owners always have access to all platform models, so owner rows (and your own row) are read-only for model-access editing.

<a id="teams"></a>

### Teams

Teams are the bridge between organization membership and workspace access.

- You organize members into reusable groups at the organization level.
- You grant those teams access to shared workspaces.
- Workspace access then flows from that team assignment instead of having to be managed user by
  user every time.

<a id="organization-limits"></a>

## Organization limits

Each organization has a configurable maximum member count (default: 500).

<a id="managing-organizations"></a>

## Managing organizations

- **Display name:** Update the organization display name from Settings (owner role required).
- **Avatar:** Owners can choose one of five fixed colors or upload a PNG, JPEG, or SVG up to 2 MB. An uploaded image appears alongside the color swatches as one more option, and the option you pick is marked with a check. Whatever is marked is what the avatar shows; the preview beside the options reflects it. After selecting a file, the crop opens fitted to the whole image — move the square selection and drag its corners to crop in, then select **Apply crop**. SVG crops stay in vector format; PNG and JPEG crops are saved as 512 × 512 PNGs. Select **Save** to upload the crop, apply a color, or confirm image removal. Canceling keeps the current avatar. The organization selector updates as soon as the save succeeds. Switching between a color and an image only changes which one is shown — the other is kept, so you can switch back at any time without re-picking or re-uploading. Select **Remove image** to delete the image, which leaves the avatar on your chosen color, or on the organization-name initial if you have none.
- **Default sandbox runtime:** Owners can set or clear an organization default runtime for new sandbox sessions. Leaving it empty inherits the org maximum.
- **Members:** Manage members, update roles, adjust per-member model access, and remove members from the organization settings page.
- **Teams:** Organize members into teams for workspace access control.
- **Workspaces:** Create and manage workspaces within the organization.

The App settings shell is the main operator surface here:

- `General` for org identity and default sandbox runtime
- `Members` to Manage members
- `Workspaces` to shape collaboration boundaries
- `Billing` for SaaS credit-backed usage

<a id="availability-checks"></a>

### Availability checks

During onboarding, the platform validates usernames and organization keys in real time. Organization keys only need to be unique among other organization keys (they can overlap with usernames).

The organization key `beta` is reserved and cannot be selected during onboarding. Keys such as `beta-team` are allowed.

<a id="hub-pages"></a>

### Hub pages

The org sidebar includes a **Hub** section for org-scoped package types:

- [Capabilities](../../capabilities/overview/index.md) for published agent, tool, skill, and MCP bundles
- [Security Tasks](../../evaluations/tasks/index.md) for reusable execution environments and verification logic
- [Datasets](../../datasets/overview/index.md) for versioned dataset artifacts
- [Models](../../models/overview/index.md) for versioned model artifacts

These pages are scoped to the active organization URL and show the versions currently published into that org.

<a id="relationship-to-other-concepts"></a>

## Relationship to other concepts

```plaintext
Organization
  ├── Members (users with roles)
  ├── Invitations (pending)
  ├── Workspaces
  │     ├── Projects
  │     │     ├── Sessions
  │     │     └── Traces
  │     └── Permissions (user + team)
  ├── Sandboxes (org-scoped)
  └── Credits (SaaS mode)
```
