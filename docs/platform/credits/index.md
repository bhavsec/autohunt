# Credits

Source: [https://docs.dreadnode.io/platform/credits/](https://docs.dreadnode.io/platform/credits/)

<a id="_top"></a>

> Calculate hosted inference costs, track usage, and keep SaaS workloads running with organization credits.

Credits are the shared balance your organization uses for metered workloads on Dreadnode SaaS. A
hosted model call, a running sandbox, or another metered service deducts from the same balance.

> **Credit purchases are closed**
>
> Dreadnode SaaS credit purchases are closed. You cannot buy credits, and auto-refill no longer
> charges your card. Unused purchased credits are refunded to the original payment method. Your
> balance, usage, and receipts stay available.

<a id="what-consumes-credits"></a>

## What consumes credits

| Workload | How usage is measured |
| --- | --- |
| Dreadnode-hosted inference (`dn/*`) | Successful model calls, using their input and output token rates |
| Sandboxes | Runtime while a sandbox is active |
| Hosted web search | Successful search calls |
| Telemetry | Ingested spans and stored telemetry data |

Models that use your own provider key (BYOK), such as `openai/*` or `anthropic/*`, do **not** use
Dreadnode credits. The provider bills those calls to your account instead.

<a id="calculate-an-inference-call"></a>

## Calculate an inference call

Each `dn/*` model has separate rates for input and output tokens. Rates are quoted per 1 million
tokens. Convert both token counts to their dollar cost, add them together, then convert the total at
**1,000 credits per $1 of inference cost**:

```text
input cost  = input tokens  / 1,000,000 × input rate
output cost = output tokens / 1,000,000 × output rate
credits     = round up((input cost + output cost) × 1,000)
```

Every successful hosted inference call costs at least 1 credit.

For example, `dn/claude-sonnet-4-6` is priced at **$3 per 1M input tokens** and **$15 per 1M output
tokens**. A call using 2,000 input tokens and 500 output tokens costs:

```text
input:   2,000 / 1,000,000 × $3  = $0.0060
output:    500 / 1,000,000 × $15 = $0.0075
total:                                $0.0135
credits: round up($0.0135 × 1,000) = 14 credits
```

Use the rate shown for your selected model rather than treating the example rates as a price list.
Hosted inference is charged after a successful call, using its actual input and output token counts.
Failed and zero-cost calls do not consume inference credits.

<a id="find-rates-and-usage"></a>

## Find rates and usage

Use the product surfaces for current rates and recorded usage:

- Open **Account Settings → Chat Models** to compare model input and output rates in dollars per 1
  million tokens.
- Press `Ctrl+K` or run `/models` in the TUI. `dn/*` rows show input/output rates in credits per 1
  million tokens; BYOK rows show provider rates in dollars.
- Open **Settings → Billing** to see your remaining organization balance and low-balance warning.
- In **Inference Usage**, choose a date range to see requests, input tokens, output tokens, credits,
  and cost by model. Organization owners can also inspect each member’s usage.
- Use **Transaction History** for credit purchases, allocations, auto-refills, refunds, and other
  balance changes. The Billing page also summarizes sandbox and hosted web search usage.

The Billing page displays the current sandbox runtime rate. At the default SaaS rate, **1,000 credits
is about 5 hours of sandbox runtime**.

<a id="keep-the-organization-funded"></a>

## Keep the organization funded

Your organization has one credit balance shared by every member. Purchases and signup allocations
add to that balance; metered workloads deduct from it. Purchased credits do not expire.

Signup credits depend on your account’s signup eligibility. An account under review remains active
and can sign in, view billing, and purchase credits, but it receives no signup allocation and cannot
start or restart metered work. Approval or a successful credit purchase makes the account eligible
and claims the current signup allocation once. This restriction applies to the person who starts the
work, so another eligible member can still use the organization’s shared balance.

Organization owners can set one **Org-level member credit cap** under **Settings → Billing**. The
lifetime cap applies automatically to every current and future non-owner member across sandbox
runtime, hosted inference, and hosted web search. The member usage table shows consumed credits and
the remaining allowance. Owners are exempt.

When a cap applies, each capped member sees their own remaining allowance on their **Settings →
Billing** page alongside the shared organization balance, so they know how much of the cap is left
without owner access.

Removing the cap restores access to the shared organization balance without resetting recorded
member usage. Re-enabling the cap resumes from that usage, including when a member leaves and later
rejoins. Usage that would exceed the cap is rejected, and the affected member’s running sandboxes
pause without blocking other members.

<a id="control-credit-defaults"></a>

### Control credit defaults

Platform administrators can change the signup allocation that eligible SaaS users claim under
**Platform Admin → Billing**. Enter a non-negative whole number and a reason, then confirm the
change. Set the allocation to `0` to stop new claims immediately without changing existing balances
or transactions.

Each eligible account can claim this allocation once for its personal organization. Later allocation
changes affect only accounts that have not completed a claim; they do not change existing balances.

The page shows whether the active value comes from deployment configuration or an administrator
override. It also shows the last change, including the administrator, reason, previous value, and
new value. The configured `CREDITS_SIGNUP_ALLOCATION` value applies until the first override is
saved; later changes take effect across API instances without a restart.

Platform administrators can also change the low-balance warning threshold from the same page. The
configured `CREDITS_LOW_BALANCE_THRESHOLD` value applies until the first override is saved. Enter a
non-negative whole number and reason, then confirm the change. New balance checks use the updated
threshold across API instances without a restart; existing balances do not change.

To take back free signup credits that organizations have not spent, platform administrators with
the account remediation scope can use **Remove unused signup credits** in the same **Signup Credit
Allocation** section. The dialog lists how many organizations still hold unused signup credits and
how many credits that is. **Download as CSV** saves the list with each organization’s owner emails.
Type the organization count to confirm the removal.

The action removes only what is left of each organization’s signup grant. Purchased credits and
credits granted by an administrator stay, because free credits count as spent first. Each affected
organization gets one `admin_adjustment` entry in its transaction history. If the list changes
before you confirm, the dialog shows the new count and removes nothing. The removal has no bulk
undo. Grant credits back to a single organization if you remove them by mistake.

<a id="close-credit-purchases"></a>

### Close credit purchases

Platform administrators can turn on **Close credit purchases** under **Platform Admin → Billing**.
The change applies on the next request, with no deploy or restart. While it is on:

- **Settings → Billing** shows a **Credit purchases are closed** note, no **Buy Credits** button,
  and no **Auto-Refill** section. The sidebar credits button reads **Credits** instead of
  **Buy credits**.
- Checkout returns `403` with `Credit purchases are closed.`
- Auto-refill makes no charge. Each organization keeps its saved auto-refill setting.

Balances, usage, the transaction list, and receipts work as before. Turn the switch off to reopen
purchases.

A Stripe checkout page opened before the switch was turned on stays payable for up to 24 hours. If
the buyer pays, Stripe charges the card and the organization still receives the credits.

<a id="control-signup-abuse-decisions"></a>

### Control signup abuse decisions

Platform administrators can edit the active signup abuse policy under **Platform Admin → Security →
Signup Abuse Policy**. The editor controls score thresholds, local signal rules, Account Defender
mappings, fail-safe actions, and the master soft-enforcement switch.

Disabling soft enforcement stops policy-driven scoring and actions. Independent hard blocks, such
as explicit network denies and invalid challenge tokens, continue to apply.

The signup IP policy API also controls the first-party signup-session throttle. SaaS defaults to five
admitted attempts per signed browser session in 15 minutes. Failed admitted attempts count toward
the limit, and a blocked credential or OAuth signup returns `429` with a `Retry-After` header. Shared
office networks and browser families provide review context but do not block signup by themselves.

Use `PUT /api/v1/admin/auth/signup-ip-policy` to change `session_throttle_enabled`,
`max_attempts_per_session`, or `session_window_seconds`. The API accepts 1–100 attempts and windows
from 60–86,400 seconds. These session controls apply only to SaaS. Enterprise signup skips local
signal admission but retains CIDR policy and the rolling 24-hour IP limit.

Enter a publication reason and confirm the complete policy before publishing it. Each successful
publication creates an immutable version and audit entry. If another administrator publishes first,
reload the active policy and review it before applying your changes again; the editor never
overwrites a newer version automatically.

The signup abuse policy editor is available only on Dreadnode SaaS. Enterprise deployments do not
show or apply this policy.

<a id="auto-refill"></a>

### Auto-refill

Enable auto-refill under **Settings → Billing** to add credits when the balance falls below a chosen
threshold. Organization owners choose the threshold, refill quantity, and monthly cap. Auto-refill
requires a saved payment method from an earlier purchase.

If a refill payment fails, auto-refill turns off. Update the payment method and enable it again from
the Billing page.

<a id="when-credits-run-out"></a>

## When credits run out

A zero balance stops new `dn/*` inference requests and prevents sandboxes from starting or resuming.
Running durable sandboxes pause so you can resume them after adding credits; running ephemeral
sandboxes stop. Telemetry ingestion and package uploads also remain blocked until the balance is
positive.

Because the platform calculates hosted inference usage from the completed response, the final call
can cost more credits than remained before it started. The organization balance still stops at zero.

> **Enterprise deployments**
>
> Dreadnode credits apply only to SaaS. Enterprise deployments do not meter workloads against a
> Dreadnode credit balance. BYOK providers still bill calls made with your provider keys.
