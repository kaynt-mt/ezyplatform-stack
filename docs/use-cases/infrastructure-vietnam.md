# Vietnam payment, Zalo, and e-invoice infrastructure for EzyPlatform builders

**Document type:** consulting reference.
**Audience:** anyone building operational software on EzyPlatform for Vietnamese users, whether as SaaS or as a custom application.
**Scope:** payments, bank-transfer reconciliation, Zalo messaging, SMS fallback, and e-invoice compliance.
**Non-scope:** this document does not propose a product, market, or business model.

> **REUSE-FIRST REVISION (2026-11-30):** after this document was written, artifact-level
> inspection of the marketplace plugins (see [../integration-surfaces.md](../integration-surfaces.md))
> established that parts of the integration work estimated here already exist:
>
> - **ezypayment 0.2.5 ships Pay2S, PayFS, and SePay checkout integrations** — checkout
>   pages (`/checkout/pay2s`, `/checkout/sepay`, `/checkout/payfs`) plus order
>   confirmation endpoints `PUT /api/v1/{pay2s,payfs,sepay}/orders/{orderId}/bank-transferred`.
>   Pay2S and SePay are exactly the providers this document recommends. The
>   "implement a gateway SPI from scratch" work items in section 4 are therefore
>   mis-framed: the first question is not "how do we build a SePay integration"
>   but "how complete is the existing one, and what does the bank-transferred
>   confirmation flow assume?" Unverified: how bank-transfer detection/confirmation
>   is meant to be triggered (manual ops action vs provider webhook vs polling
>   integration), and whether renewal automation exists. These are now the pivotal
>   verification items — see the revised section 8 checklist.
> - **ezyoa 0.4.3 ships an Official-Account messaging integration**: OA-service
>   management, send-message/send-notification/extension-message APIs, follower
>   sync, webhook ingress endpoints (`GET/POST /api/v1/oa/{code}/webhook`),
>   notification templates, and even payment-confirmation-notification event
>   handlers. Whether it targets Zalo OA specifically or a generic/FB-shaped OA
>   model must be verified — but the "6-8 dev-weeks Zalo integration" estimate in
>   this document must be re-baselined against configuring/extending what exists
>   rather than greenfield development.
> - The MCP server + data-fetching surface (GraphQL plugin) gives operations teams
>   read-only inspection of reconciliation tables without building admin tooling.
>
> The legal/architectural analysis in this document is unaffected — money-flow law,
> reconciliation techniques, ZNS economics, and e-invoice obligations stand exactly
> as written. What changes is the build-vs-configure boundary. Where a section's
> effort estimate assumed greenfield integration, treat it as an upper bound and
> verify against the existing plugin first.

Read this when you already have an idea and need to answer a harder question:

> For my case, how do payments, Zalo, and e-invoices actually work in Vietnam — legally, technically, and economically — and what must I build versus buy?

The short answer is that Vietnam's infrastructure is strong but different from Western SaaS assumptions.
Bank transfer reconciliation is the dominant payment problem.
Zalo is the dominant customer-communication channel.
E-invoice compliance is becoming an operational requirement, not an optional back-office feature.
None of these can be bolted on naively.

---

## 1. Purpose and how to read this document

This document is reference material, not a proposal.
It does not tell you to build a payment platform, a Zalo CRM, or an invoicing product.
It explains the constraints that will shape whatever operational software you are already planning to build.

Use it in four passes:

| Pass | What to extract | Where |
|---|---|---|
| 1 | The legal boundary around money movement | Section 2 |
| 2 | The payment rail that fits your customer and transaction pattern | Section 3 |
| 3 | What EzyPlatform already provides and what your plugin must own | Section 4 |
| 4 | Messaging and compliance cost architecture | Sections 5-7 |

Before implementation, use Section 8 as a verification checklist.
Provider pricing, legal interpretation, and API behavior change.
Nothing here replaces a Vietnamese lawyer, accountant, bank relationship, or current provider documentation.

### 1.1 Evidence and uncertainty conventions

Numeric claims in this document come from the verified provider and legal research supplied for this reference.
Where a number is a provider-published price, the provider is named beside it.
Where a number is an implementation estimate, it is marked as an estimate, not as a provider fact.
Where the research did not establish an important detail, the gap is stated explicitly.

Uncertainty is not a defect in this document.
In Vietnamese payments and messaging, undocumented commercial terms are normal.
Treating quote-required pricing as fixed would be less honest and less useful.

### 1.2 Capability maturity vocabulary

This document uses the same maturity levels as the other use-case references.

| Level | Meaning | Consequence for you |
|---|---|---|
| L1 — Turnkey | Exists and works after installation and configuration | Mostly configuration and operational validation |
| L2 — API-ready | Exists behind a documented API or SPI | Bounded integration work |
| L3 — Partial | Exists, but important pieces are missing or unverified | Completion work and pilot verification |
| L4 — Absent | Does not exist in the platform in usable form | Genuine product/infrastructure development |

The central EzyPlatform fact is simple: the payment SPI is L2, but Vietnamese bank-transfer reconciliation, Zalo orchestration, and compliant e-invoice submission are L4 capabilities you must build around provider services.

---

## 2. The money-flow legal model: what you may and may not build

### 2.1 The rule that shapes the architecture

A platform serving multiple merchants must not collect money from end customers and then disburse that money to merchants unless it is licensed to operate as a payment intermediary.

Under **Nghị định 52/2024**, operating as a payment intermediary is a licensed activity with a minimum capital requirement of **50 billion VND**.
That requirement makes the Western-style "platform collects everything, deducts fees, and pays out sellers later" model inaccessible to ordinary software startups and most operating businesses.

The compliant pattern used across the Vietnamese market is:

```text
end customer  ──pays directly──>  merchant's own bank account / wallet / acquiring account
platform      ──observes/reconciles──> payment status, order matching, operational records
```

The platform provides detection, matching, reconciliation, notification, and workflow software.
It does not become a party in the flow of funds.

This is the operating model used by bank-transfer reconciliation providers such as **SePay, PayOS, Casso, and Pay2S**.
It is also consistent with how large Vietnamese merchant platforms such as **KiotViet, Haravan, and Sapo** structure payment acceptance: the merchant, not the software platform, is the payment recipient.

### 2.2 What this means architecturally

Your platform must not maintain a ledger that represents real customer money moving through the platform.
It may and usually must maintain a **reconciliation ledger**: a record of payment instructions, detected bank transactions, matching decisions, exceptions, and confirmations.

The distinction matters.

| Concept | What it represents | May a normal unlicensed platform operate it? | Architectural consequence |
|---|---|---:|---|
| Real-money ledger | Obligations and balances backed by funds the platform controls | No, not as a multi-merchant collection/disbursement model | Requires licensing analysis and usually a different business structure |
| Reconciliation ledger | Evidence that a customer paid a merchant directly | Yes, when it only records/matches external transactions | Core custom component of most payment-enabled systems |
| Merchant balance payable by platform | Platform owes merchant part of collected customer funds | High risk; resembles disbursement | Avoid unless designed with counsel and licensed partners |
| Platform service-fee receivable | Merchant owes platform subscription or service fees | Generally different from customer-fund collection | Invoice the merchant separately; do not net it out of customer funds without advice |

A safe mental model is: **you are building evidence and workflow around payments, not custody of payments.**

### 2.3 Merchant-of-record and contractual ownership

For direct-to-merchant payment rails, the merchant normally needs its own relationship with the bank, payment provider, wallet, or acquirer.
Your application stores or uses merchant-specific credentials only to the extent the provider's integration model requires it.

Design implication:

- merchant onboarding is part of product onboarding;
- payment-provider onboarding is not a hidden implementation detail;
- API credentials, webhook secrets, bank-account ownership, and settlement reports belong to the merchant;
- the platform's role must be describable as software services, reconciliation, and automation.

Do not design a monetization model that silently depends on controlling merchant settlement.
That dependency is both a legal and architectural fault line.

### 2.4 The Nghị định 117/2025 withholding gray area

**Nghị định 117/2025** introduces obligations for platforms "with online payment functionality" to withhold and pay taxes on behalf of merchants.
The verified research identified a genuine gray area: it is not clear whether a SaaS product that merely detects QR/bank-transfer payments and reconciles them is treated the same as a platform that operates an online payment function.

This uncertainty matters most when your software:

- presents checkout or payment instructions to end customers;
- generates QR codes or payment links;
- confirms payment status that triggers delivery of goods or services;
- serves many independent merchants;
- charges merchants based on transaction volume or payment success.

These facts do not automatically make you a tax-withholding platform.
They do mean you should not launch monetization, especially transaction-linked monetization, before obtaining Vietnamese legal advice on the exact implementation.

Document the money flow, screenshots, contract language, provider relationships, and payment-trigger logic before the legal consultation.
Small implementation details can change the analysis.

### 2.5 Patterns to avoid without explicit legal sign-off

| Pattern | Why it is dangerous |
|---|---|
| Customer pays platform account; platform transfers to merchant | Directly resembles licensed payment-intermediary operation |
| Platform deducts its commission before forwarding gross customer payment | Combines custody, netting, and disbursement |
| Platform maintains withdrawable merchant balances | Looks like stored value or settlement liability |
| Platform promises guaranteed payment to merchant before funds arrive | Converts reconciliation into credit/payment risk |
| Platform batches many merchants' receipts through one account | Obscures merchant-of-record ownership and increases intermediary risk |

The safe baseline is boring: customer money goes directly to the merchant; your system records, matches, and automates what happened.

---

## 3. Payment rails deep dive

### 3.1 The practical payment landscape

Vietnamese micro-SMEs do not operate like US or European merchants.
Card penetration, acquiring economics, payout infrastructure, and consumer habits differ.
For many small merchants, bank transfer using **VietQR/NAPAS QR** is near-zero cost and is the default way to receive money.

| Rail | Typical role for Vietnamese SMEs | Cost transparency | Main operational problem |
|---|---|---|---|
| Bank transfer / VietQR | Default for micro-SMEs and many service businesses | Relatively transparent for reconciliation providers | Matching incoming transfers to orders |
| MoMo / ZaloPay | Consumer wallet payment where wallet UX matters | Not public; negotiated per merchant contract | Commercial onboarding, fees, callbacks, refunds |
| Cards through VNPay or acquirers | Higher-friction but important for some customer segments | VNPay publishes a maximum cap; actual card economics vary | Fees, chargebacks/refunds, integration complexity |
| Cash | Still operationally important offline | No processor fee | Manual confirmation, shrinkage, no automatic evidence |
| Stripe-style merchant infrastructure | Not available as a baseline assumption | Not applicable | Stripe is not available in Vietnam |

Do not assume Stripe-like primitives exist.
In particular, marketplace split payments, automatic payout routing, and sophisticated payin/payout abstractions barely exist in the Western sense.
If your concept depends on those primitives, the legal model in Section 2 becomes a first-order design problem.

### 3.2 Why bank-transfer reconciliation is the core problem

A Vietnamese bank transfer usually arrives with:

- an amount;
- a bank transaction reference;
- a timestamp;
- a free-text transfer memo;
- sometimes payer-account information, depending on the bank and data channel.

The memo is not a reliable foreign key.
Customers type it incorrectly, omit it, reuse it, add extra text, or let a banking application pre-fill something else.
Banks may truncate or alter content.
Two customers can pay the same amount at nearly the same time.
One customer can pay several orders together.
Another can make a partial payment.

The technical problem is therefore not "receive a webhook."
It is: **turn imperfect bank evidence into a defensible order-payment decision.**

### 3.3 The three matching techniques

| Technique | How it works | Reliability | Main weakness | Best use |
|---|---|---|---|---|
| Virtual Account per order or customer | Provider/bank allocates a unique VA number; transfers to that VA identify the order or customer | Strong | Requires provider support, setup, and sometimes commercial constraints | Serious reconciliation at scale |
| Dynamic VietQR with embedded content | QR pre-fills amount and transfer memo/order code | Strong-ish | Customer can edit memo; bank behavior may strip or alter content | Low-friction SME checkout |
| Memo-matching heuristics | Extract order codes/names/phone numbers from free-text memo | Weak | Collisions, typos, truncation, ambiguous amounts | Fallback and manual-assist only |

These techniques are complementary, not mutually exclusive.

#### Virtual Accounts

A per-order Virtual Account is the strongest form because the destination account number itself is unique to the transaction.
A per-customer Virtual Account strongly identifies the payer but does not necessarily identify which open order is being paid if the customer has several simultaneous obligations.
The verified **SePay** model uses Virtual Accounts per order or customer.

VA-based reconciliation still needs expiry, amount verification, duplicate handling, and lifecycle cleanup.
It is stronger evidence, not magic.

#### Dynamic VietQR

A dynamic QR can embed the amount and desired transfer content.
This greatly reduces customer typing errors compared with asking them to copy a memo manually.
However, the memo is still user-editable in many banking flows, and bank-specific behavior can damage the content.

Treat dynamic QR as a conversion and accuracy optimization, not as proof of matching by itself.

#### Heuristic memo matching

Heuristics are useful for manual review queues and fallback matching.
They are not sufficient as the only automated mechanism for money-critical confirmation.

A defensible heuristic engine normally combines:

- normalized order codes;
- exact and fuzzy memo tokens;
- customer phone-number fragments;
- payer-name similarity where available;
- amount equality;
- time-window proximity;
- customer history;
- uniqueness across open orders.

Every heuristic match needs a confidence decision: auto-confirm, hold for review, or leave unmatched.
The correct threshold depends on the cost of false confirmation in your domain.

### 3.4 Provider comparison for bank-transfer reconciliation

| Provider | Integration / operating model | Verified pricing evidence | Onboarding evidence | Where it tends to win | Main caveats |
|---|---|---|---|---|---|
| **PayOS** | Dynamic QR and payment-link style integration; money goes directly to merchant bank | Free tier covering **600 transactions**; then **350 VND/transaction** on Pro plan | Self-serve onboarding described as about **5 minutes**; no business license required in the verified research — personal ID/CCCD sufficient | First integration, fast pilots, merchants without formal business licensing, per-order dynamic QR | Verify whether the 600-transaction free allowance is lifetime, periodic, or promotional; verify current plan limits and webhook behavior |
| **SePay** | Direct bank API connections; Virtual Account model per order/customer | **68-533 VND/transaction** depending on volume | Commercial/onboarding details not established in the verified research | Higher-quality matching, VA-based reconciliation, volume-sensitive cost optimization | Confirm bank coverage, VA availability, setup requirements, webhook/polling semantics, and exact volume tier |
| **Casso** | Same broad category: bank-transaction detection and reconciliation services | Current pricing not established in the verified research | Not established in the verified research | Alternative supplier in the same category; useful for competitive verification | Do not assume feature parity with SePay/PayOS; validate API maturity and bank coverage directly |
| **Pay2S** | Bank-transfer reconciliation under flat subscription model | **150,000-6,000,000 VND/month**, unlimited transactions according to verified research | Not established in the verified research | High transaction volume where per-transaction fees dominate | Validate fair-use limits, bank coverage, feature differences by tier, webhook reliability, and whether "unlimited" has exclusions |

Arithmetic example, clearly labeled as arithmetic rather than provider claims: at **350 VND/transaction**, a **150,000 VND/month** subscription equals roughly **429 transactions/month** before volume tier, feature, and reliability differences are considered.
That break-even does not mean Pay2S is automatically better above 429 transactions.
Virtual Account quality, bank coverage, onboarding friction, webhook quality, support, and merchant eligibility may dominate unit price.

### 3.5 Choosing the rail by transaction pattern

| Your transaction pattern | Primary rail to evaluate first | Reasoning |
|---|---|---|
| Informal seller or micro-SME, low volume, fast onboarding | PayOS dynamic QR | No business-license requirement in verified research; fast self-serve; direct-to-merchant money flow |
| Growing merchant with recurring payment ambiguity | SePay VA model | Stronger matching evidence and lower per-transaction cost at some volumes |
| Very high transaction count with predictable monthly volume | Pay2S subscription | Flat pricing can dominate per-transaction pricing if capabilities are equivalent |
| Consumer use case where wallet payment completion is central | MoMo/ZaloPay, commercially negotiated | Wallet UX may matter more than cost transparency; require contract quotes |
| Card-heavy or higher-value transactions | VNPay/acquiring partner | Card acceptance is separate infrastructure; fees and risk differ materially |
| Offline cash-heavy operation | Cash workflow plus bank transfer | Cash cannot be automatically reconciled; design manual evidence and controls |

This table is not a product recommendation.
It is a shortlisting mechanism for your transaction pattern.

### 3.6 Payment failure modes and required controls

| Failure mode | Why it happens | Required control |
|---|---|---|
| Duplicate webhook delivery | Providers retry callbacks; network acknowledgements can fail | Idempotency key plus raw-event uniqueness constraint |
| Missing webhook | Provider outage, incorrect callback configuration, network failure | Scheduled polling/reconciliation and expiry rules |
| Out-of-order events | Payment status and balance events do not carry a globally ordered business timeline | State machine with monotonic business states, not naive overwrite |
| Memo stripped or truncated | Bank-specific transfer processing | VA/dynamic QR primary path; fallback matching and manual review |
| Customer edits memo | Banking applications allow editing pre-filled content | Do not trust memo alone; verify amount, account, timing, and uniqueness |
| Amount mismatch | Customer typo, partial payment, fee confusion | Never auto-confirm solely because a transaction exists; compare exact expected amount |
| Partial payment | Customer intentionally or accidentally pays less | Explicit partial-payment state and business policy |
| Overpayment | Customer sends too much | Exception workflow; refund/adjustment is operationally manual unless provider supports otherwise |
| Two orders with same amount | Common in low-ticket repeated purchases | Unique order code or VA; otherwise review queue |
| Bank/provider downtime | Bank maintenance and provider incidents are normal | Pending-payment UX, delayed reconciliation, support macros |
| Webhook replay or forgery | Public callback endpoint is attackable | Signature verification, secret rotation, raw payload retention, strict amount/order checks |
| Provider changes schema | API evolution | Contract tests, payload archive, versioned adapters |
| Settlement report differs from webhook data | Different reporting cuts and bank posting times | Separate authorization/payment detection from settlement reconciliation |
| Refund after fulfillment | Customer dispute or cancellation | Refund state machine outside the original payment confirmation |
| Clock skew/time-zone mismatch | Bank timestamps and server timestamps differ | Store provider timestamp and ingestion timestamp; avoid exact-time equality assumptions |

The most important design rule is to persist the raw callback before interpreting it.
If verification or parsing fails later, the raw evidence remains available for debugging and audit.

### 3.7 Recommended payment state machine

The exact states will depend on your domain, but money-critical systems need more than `paid` and `unpaid`.

```text
PAYMENT_INTENT_CREATED
  -> AWAITING_CUSTOMER_TRANSFER
  -> PAYMENT_DETECTED_PENDING_VERIFICATION
  -> PAID_CONFIRMED
  -> PAYMENT_EXCEPTION_REVIEW
  -> EXPIRED_UNPAID
  -> CANCELLED
  -> REFUND_PENDING / REFUNDED / REFUND_FAILED
```

Useful exception substates include `AMOUNT_MISMATCH`, `POSSIBLE_DUPLICATE`, `UNMATCHED_BANK_TRANSACTION`, and `MANUAL_MATCH_REQUIRED`.

Payment confirmation should trigger downstream effects only after the state transition is durable.
In EzyPlatform, do not rely on a transient in-process event for money-critical side effects.

### 3.8 MoMo and ZaloPay economics

**MoMo** and **ZaloPay** merchant fees are not publicly standardized in the way a Western developer may expect.
They are negotiated per contract.
The verified research did not produce a reliable public rate card, so any exact percentage would be false precision.

Treat wallet fees as commercially significant percentages until quoted otherwise.
The evaluation questions are:

- What is the merchant discount rate by transaction type?
- Are there minimum monthly fees or onboarding fees?
- Is the merchant contract direct, or is an aggregator involved?
- Are refunds supported through the API, and at what cost?
- How are success callbacks signed and retried?
- What customer evidence is available for disputes?
- Does the wallet flow support desktop/browser fallback or only mobile handoff?

Integrate wallets when customer completion value justifies the opaque cost and onboarding work.
Do not integrate them merely because they are well-known brands.

### 3.9 Cards and VNPay

**VNPay** publishes a maximum fee cap of **2.5%** in the verified research.
Card processing economics in Vietnam more broadly were assessed at approximately **2.5-4.5%**, depending on method, provider, card type, and commercial agreement.
Those statements are not contradictory: the VNPay cap is provider-specific evidence, while the broader range reflects the wider card-acceptance market.

Card integration introduces concerns that bank-transfer reconciliation does not:

- chargeback/dispute processes;
- authorization versus capture semantics;
- 3-D Secure or issuer authentication behavior where applicable;
- refund timing;
- settlement reconciliation separate from real-time payment status;
- cross-border card acceptance and currency issues.

Do not assume card payment success is operationally equivalent to a bank transfer appearing in an account.

### 3.10 Cash

Cash is outside the payment SPI in any meaningful automated sense.
If your domain accepts cash, model it as a payment method requiring manual confirmation.

Useful controls include:

- who received the cash;
- when and where it was received;
- receipt number or external evidence;
- shift/session reconciliation;
- separate cancellation and correction permission;
- end-of-day variance review.

Cash simplicity is deceptive.
The payment rail has no webhook, so the operational process is the control.

---

## 4. Mapping payments to EzyPlatform

### 4.1 What exists and what does not

| Capability | EzyPlatform maturity | What exists | What you build |
|---|---|---|---|
| Product/catalog/cart/checkout foundation | L1/L2 in ecommerce plugin | Cart, checkout links, order statuses, web payment flow | Domain-specific product modeling and UX |
| Payment gateway extension point | L2 | `PaymentService` SPI with callback path conventions | Vietnamese gateway adapter plugin |
| Delivery-provider extension point | L2 | `DeliveryService` SPI | Carrier integration if needed |
| Multi-account payment configuration | L2 | `clone(String newCode)` support in the SPI | Tenant-aware configuration and credential governance |
| Bank-transfer reconciliation ledger | L4 | Nothing turnkey | Custom tables, matching, review, audit |
| Durable payment side effects | L4 as a product capability | In-process event bus only | Outbox table plus checkpointed processor |
| Email notification | L1 if configured | Ezymail templated email pipeline | SMTP configuration, health monitoring, templates |
| Workflow automation | L2 | Ezymarketing automation engine | Processor health operations; do not use as sole money-critical infrastructure |
| Zalo OA/ZNS orchestration | L4 | Nothing turnkey | Custom plugin around Zalo APIs |
| SMS fallback | L4 | Nothing turnkey | Provider integration and failover logic |
| Compliant e-invoice submission | L4 | Nothing turnkey | Provider integration plus invoicing workflow |

EzyLogin solves identity and provides full authentication/OIDC capabilities.
EzyPlatform instances are cryptographically isolated per instance.
Do not confuse that with tenant isolation inside one multi-merchant deployment.
Tenant isolation remains your schema, authorization, credential, and operational-design responsibility.

### 4.2 The `PaymentService` SPI shape

A Vietnamese gateway integration is an implementation of the ecommerce payment SPI, not a fork of ecommerce.

The verified SPI surface includes:

```java
public interface PaymentService {
    String getCode();
    PaymentServiceType getType();
    String createPaymentUrl(...);
    boolean verifyPaymentRequestParameters(...);
    PaymentOrder extractPaymentOrder(...);
    boolean verifyPaymentResult(...);
    PaymentService clone(String newCode);
}
```

Callbacks are routed by service code under the payment callback path, conventionally `/payment/callback/<serviceCode>`.
The `clone` operation matters because one logical gateway may need multiple merchant-specific configurations.
Do not treat cloned configuration as proof of tenant isolation by itself; it is only the SPI mechanism that makes separate configuration possible.

### 4.3 How a PayOS-style implementation would be structured

The following is an integration architecture, not a commitment to build it.

| SPI method | PayOS/dynamic-QR interpretation | Critical implementation detail |
|---|---|---|
| `getCode()` | Unique configured service code, potentially merchant/account-specific | Must be stable because it becomes part of callback routing |
| `getType()` | `PAYMENT_GATEWAY` | Do not misuse balance-notification semantics for merchant checkout |
| `createPaymentUrl(...)` | Create a provider payment link or dynamic QR carrying amount, order reference, expiry, and return metadata | Must be idempotent for a retry of the same order/payment intent |
| `verifyPaymentRequestParameters(...)` | Verify provider signature/checksum and required callback fields | Persist raw payload before parsing; reject invalid signatures |
| `extractPaymentOrder(...)` | Extract order code, provider transaction reference, amount, and status | Normalize provider amount representation before comparison |
| `verifyPaymentResult(...)` | Compare paid amount with expected order amount after currency/unit conversion | Route mismatch to exception state rather than silently confirming or rejecting |
| `clone(newCode)` | Create a separately configured gateway instance | Define ownership of credentials, webhook secret, merchant mapping, and lifecycle |

The payment adapter is only one part of the system.
The harder engineering is the reconciliation lifecycle around it.

### 4.4 Correct end-to-end payment sequence

```text
1. Create domain order in a pending/unpaid state.
2. Create payment intent row with immutable expected amount and expiry.
3. Ask gateway adapter for payment link/QR using an idempotency key.
4. Store provider reference, QR/link, creation response, and service code.
5. Customer pays merchant directly.
6. Provider sends callback/webhook.
7. Persist raw webhook immediately.
8. Verify signature and structural validity.
9. Insert normalized payment event and outbox event in one local transaction.
10. Acknowledge webhook quickly.
11. Checkpointed processor consumes outbox event.
12. Processor matches transaction to order and applies state transition idempotently.
13. Only after durable confirmation trigger fulfillment, ZNS/SMS/email, e-invoice, or loyalty effects.
14. Scheduled reconciliation job polls or imports provider/bank data for missing webhooks.
15. Exceptions enter manual review with evidence attached.
```

This sequence deliberately separates **receiving** evidence from **acting** on it.
That separation is what allows retries without duplicated fulfillment.

### 4.5 Why the outbox is mandatory for money-critical effects

EzyPlatform events are in-process only.
They are useful for loose coupling inside a running application, but they die with the process and do not provide durable cross-server semantics.

For payment-confirmed side effects, use:

- an outbox table written in the same database transaction as the state change;
- a checkpointed background processor;
- idempotency keys at every external effect boundary;
- dead-letter or permanent-failure handling;
- replay tools for operators.

This is consistent with the platform's `AdminDataAppender`-style checkpointed processing pattern, but the business outbox itself is yours to design.

### 4.6 Minimum reconciliation data model

| Table | Purpose | Important fields |
|---|---|---|
| `payment_gateway_account` | Merchant-specific provider configuration metadata | merchant id, provider, service code, credential reference, status |
| `payment_intent` | Expected payment before money arrives | order id, expected amount, currency, expires_at, provider reference, idempotency key |
| `payment_transaction` | Normalized detected transaction | provider transaction id, bank reference, amount, payer data, detected_at, raw_event_id |
| `payment_event_raw` | Immutable callback payload archive | headers, body, signature result, received_at, processing status |
| `payment_match` | Decision linking transaction and intent/order | match method, confidence, actor/system, created_at |
| `payment_exception` | Review queue | reason, evidence pointers, assignee, resolution |
| `payment_outbox` | Durable downstream commands/events | type, payload, idempotency key, state, attempts |
| `payment_processor_checkpoint` | Processor progress and lease state | processor name, checkpoint, locked_until, last_error |

Exact names are illustrative.
The important property is separation of raw evidence, normalized transactions, matching decisions, and side-effect commands.

### 4.7 Operational requirements that are easy to miss

| Requirement | Reason |
|---|---|
| Processor health monitoring | Silent absence of processing is worse than a loud error |
| Webhook endpoint availability monitoring | Providers cannot deliver callbacks to a down endpoint |
| Clock and timestamp logging | Bank/provider timestamps and server ingestion time must be distinguishable |
| Credential rotation procedure | Merchant/provider secrets are operational assets |
| Manual review interface | Heuristic reconciliation always produces exceptions |
| Replay mechanism | Payment events must be reprocessable after bugs or downtime |
| Bank-specific test matrix | Memo and transaction formats differ across banks |
| Audit trail | Payment decisions affect revenue, fulfillment, tax, and customer support |

### 4.8 Payment integration effort estimate

The verified estimate for payment integration overall is **11-17 dev-weeks**.
That is a combined estimate for gateway implementation, webhook handling, reconciliation, administration, and testing — not merely implementing the Java interface.

| Component | Estimated dev-weeks | Why it takes time |
|---|---:|---|
| PaymentService SPI adapter for first provider | 2-3 | Signature verification, amount normalization, idempotent payment creation, callback routing |
| Webhook ingestion and raw-event handling | 1.5-2.5 | Security, retries, deduplication, replay, monitoring |
| Reconciliation state machine and tables | 2.5-4 | Matching rules, exceptions, partial/mismatched payments, expiry, audit |
| Admin and support UI | 2-3 | Operators need visibility into transactions, matches, exceptions, and replay |
| Multi-merchant configuration handling | 1-2 | Cloned service configuration, credential lifecycle, tenant mapping |
| Bank/provider behavior testing | 2-2.5 | Memo differences, duplicate callbacks, downtime, polling fallback, edge cases |
| **Total** | **11-17** | Assumes experienced implementation and reuse of ecommerce foundations |

A dev-week here means one experienced engineer-week of focused implementation and verification.
It excludes legal onboarding, merchant contract negotiation, provider approval delays, Zalo, e-invoice, wallet/card integrations, and production hardening beyond the listed scope.
Treat the estimate as uncertain by at least 30-50% until a provider sandbox spike validates the exact API behavior.

---

## 5. Zalo deep dive

### 5.1 Why Zalo is operationally central

Zalo has approximately **77.6 million monthly active users** according to the verified Zalo ecosystem research.
For Vietnamese SMEs, it is not merely another chat application.
It is often the primary customer-communication channel, and word-of-mouth in Zalo and Facebook groups is a dominant sales mechanism.

That does not mean every Zalo surface should be integrated.
Zalo has distinct surfaces with different economics and implementation costs:

| Surface | What it is | Primary use | Integration consequence |
|---|---|---|---|
| Zalo OA | Official Account for a business/brand | Customer service, followers, messaging | Merchant-specific account and API credentials |
| ZNS/ZBS messaging | Template-based notification messaging | Transactional notifications such as OTP, payment, order updates | Per-message cost, template approval, strict immutability |
| Customer-service window messages | Replies inside an interaction window | Conversational support | Limited number free, then per-message fee |
| Zalo Mini App | Application distribution inside Zalo | Lightweight customer-facing experiences | Separate substantial product effort |
| Personal Zalo messaging | Human-to-human communication | Informal sales/support | Not a compliant substitute for business API automation |

### 5.2 Zalo OA API economics

Verified Zalo pricing research for the period from **June 2026** shows:

| Plan | Annual cost | API rate limit | Practical meaning |
|---|---:|---:|---|
| **Tăng trưởng** | **2,500,000 VND/year** | **100 requests/minute** | Minimum paid API-access tier for ordinary business automation |
| **Toàn diện** | **6,000,000 VND/year** | **2,000 requests/minute** | Higher-volume operations and larger merchants |

These are Zalo plan prices attributed to Zalo's published pricing research.
Confirm current taxes, renewal terms, exact feature entitlements, and enforcement details before relying on them in a customer-facing price sheet.

### 5.3 Customer-service window economics

The verified Zalo customer-service messaging rules are:

| Message position | Cost |
|---|---:|
| First **8 messages** per user per **48-hour** customer-service window | Free |
| Additional messages in that window | **55 VND/message** |

This makes conversation design economically meaningful.
A chatty automated flow can convert a nominally free support interaction into repeated paid messages.
Keep conversational replies concise, batch information into fewer messages, and use transactional templates only when their cost is justified.

### 5.4 ZNS/ZBS pricing and the immutable-template trap

ZNS and ZBS were merged in **January 2026** according to the verified research.
Template-based notification pricing is:

| Template/message feature | Verified Zalo cost |
|---|---:|
| Basic template message | **200 VND/message** |
| OTP, voucher, or payment-request template | **300 VND/message** |
| Image attachment | **+200 VND/message** |
| CTA button | **0-700 VND extra**, depending on button/type |
| Volume discount | None identified in verified research |

Template approval takes **2-7 days**.
Approved template content is **immutable**.

That immutability is an operational trap.
You cannot casually edit wording after approval.
If a template contains a brand name, URL structure, legal wording, or variable ordering mistake, the correction path is a new approval cycle.

Before submitting templates, decide:

- exact variable order and meaning;
- brand naming;
- whether amounts include currency symbols;
- date/time formatting;
- payment-link expiry language;
- support-contact wording;
- whether CTA destination URLs are fixed or variable;
- Vietnamese spelling and tone;
- fallback text when a variable is missing.

Maintain a template registry in your own system.
Store provider template id, version, approval status, variable schema, purpose, cost class, owner merchant, and deprecation state.

### 5.5 ZNS versus SMS economics

| Channel | Verified cost evidence | Reach characteristic | Operational implication |
|---|---|---|---|
| ZNS basic | **200 VND/message** | Reaches Zalo users only | Cheapest for approved transactional notifications to reachable Zalo users |
| ZNS OTP/voucher/payment-request | **300 VND/message** | Reaches Zalo users only | Higher cost, but still materially below SMS in many cases |
| SMS brandname | **650-900 VND/message** in verified market research | Universal phone reach | Expensive but necessary fallback when Zalo delivery is unavailable or inappropriate |
| Email | Marginal provider cost once Ezymail/SMSP is configured | Depends on email usage and deliverability | Good for detailed, non-urgent, archival content; not a replacement for instant mobile notification |

The recommended pattern is **ZNS-primary with SMS fallback**, not ZNS-only.
Zalo has very large reach, but not every phone number is reachable as a Zalo user in every context.
OTP and payment-critical flows need fallback logic based on delivery failure, timeout, or customer reachability.

### 5.6 Why each merchant needs its own OA

A multi-merchant platform should not send all merchant notifications through one platform-owned OA.
The verified architecture implication is that each merchant needs its own OA.

The reasons are practical as well as commercial:

- messages carry the merchant's brand, not the platform's;
- template approval belongs in the merchant's business context;
- prior-interaction and follower relationships attach to an OA;
- API quotas apply per OA/plan;
- merchant-specific support identity becomes confused if one OA represents many unrelated businesses;
- merchant churn/offboarding requires clean ownership transfer or revocation.

This creates a real cost floor per active merchant.
The verified modeled comparison was approximately **330,000 VND/month per merchant** for OA subscription plus typical ZNS usage, versus approximately **450,000 VND/month** for equivalent SMS-heavy notification volume.
Treat this as a modeled comparison from prior research, not a universal provider quote.
Actual cost depends on message mix, images, CTA buttons, plan tier, and fallback rate.

The important consulting point is psychological and commercial: **this cost sits on the merchant.**
Even if your software orchestrates everything, the merchant may see a separate Zalo bill.
That affects willingness to pay, onboarding friction, and how you explain automation savings.
Do not hide it inside vague "free notification" language.

### 5.7 Multi-tenant Zalo architecture implications

| Design area | Required decision | Risk if ignored |
|---|---|---|
| OA credential storage | How merchant OA tokens/secrets are encrypted, rotated, and revoked | Credential leakage or cross-merchant misuse |
| Webhook routing | Which OA and merchant an incoming event belongs to | Misfiled customer conversations or wrong-tenant notifications |
| Token refresh | Refresh lifecycle and failure handling | Messaging silently stops when tokens expire |
| Rate limiting | Per-OA quota budgets and burst controls | API throttling and delayed notifications |
| Template registry | Merchant-specific approved templates and variable schemas | Sending with stale/unapproved templates |
| Consent/interaction state | Whether the user is in a free service window or requires ZNS | Unexpected per-message charges |
| Delivery-status processing | Track sent/delivered/failed states | Cannot trigger reliable SMS fallback |
| Cost ledger | Record cost class per message | Cannot explain merchant cost or price your service |
| Tenant isolation | Merchant cannot read or trigger another merchant's OA messages | Severe trust and compliance failure |
| Offboarding | Disconnect OA, revoke credentials, preserve history lawfully | Merchant data and messaging continuity problems |

EzyPlatform instance-level cryptographic isolation does not solve these intra-instance tenant-isolation problems.
They are application-design obligations.

### 5.8 Notification matrix design guidance

The correct channel depends on urgency, value, cost, and evidence requirements.

| Message type | Suggested primary channel | Fallback | Reasoning |
|---|---|---|---|
| OTP | ZNS OTP template if reachable | SMS | Time-critical; Zalo's OTP template cost is 300 VND versus 650-900 VND SMS evidence |
| Payment request | ZNS payment-request template with appropriate CTA | SMS or direct bank app copy flow | High value; cost is justified when it increases completion |
| Payment success | ZNS basic template or OA window message | Email/SMS only if critical | Confirmation is important but often less time-critical than OTP |
| Order confirmation | ZNS basic or email | SMS only for high-value cases | Cost-sensitive; detailed content may fit email better |
| Booking/order reminder | ZNS basic | SMS for high no-show cost | Reminder value depends on prevented no-show, not message vanity |
| Support response inside active conversation | OA customer-service window | None needed immediately | First 8 messages per 48-hour window are free under verified rules |
| Long invoice/receipt details | Email plus link | ZNS notification pointing to it | ZNS is a notification channel, not a document archive |
| Marketing/promotional content | Do not assume transactional ZNS is appropriate | Owned email/content channels where lawful | Template approval and platform policy constraints must be checked |

Use cost-aware routing.
A system that sends every event as ZNS plus SMS plus email is not redundant; it is wasteful and noisy.

### 5.9 Zalo implementation architecture on EzyPlatform

Zalo orchestration is L4 custom work.
A bounded implementation normally contains:

| Component | Responsibility |
|---|---|
| OA connection service | Merchant onboarding, credential reference, token refresh, OA metadata |
| Template registry | Provider template ids, variable schemas, approval state, cost class |
| Notification policy engine | Decide OA window, ZNS, SMS, email, or no send |
| Message composer | Render variables safely into approved immutable templates |
| Delivery tracker | Persist send attempt, provider id, callback status, failure reason |
| Fallback processor | Trigger SMS when ZNS is impossible/failed/too slow according to policy |
| Cost ledger | Estimate or record per-message merchant cost |
| Admin/support screens | Inspect delivery, resend safely, manage templates, diagnose failures |
| Outbox integration | Ensure notification commands are durable and idempotent |

The verified implementation estimate is **6-8 dev-weeks**, excluding Zalo Mini App work.

| Component | Estimated dev-weeks |
|---|---:|
| OA connection, credential lifecycle, token refresh | 1-1.5 |
| Template registry, composer, send pipeline | 1.5-2 |
| Delivery webhooks/status tracking/fallback triggers | 1-1.5 |
| Multi-merchant administration and support tooling | 1-1.5 |
| SMS fallback integration and end-to-end testing | 1-1.5 |
| **Total** | **6-8** |

This estimate excludes Mini App design and development, merchant OA approval delays, template approval waiting time, and any customer-facing conversational AI or advanced inbox product.

### 5.10 Zalo Mini Apps

Zalo Mini Apps are a potential distribution channel, but they are not a small extension of OA messaging.
They are a separate application surface with their own UX, review, distribution, and technical constraints.

Do not include Mini Apps in a payment/OA integration estimate.
Treat them as a separate discovery and design effort if your use case needs consumer distribution inside Zalo.

---

## 6. E-invoice compliance in Vietnam

### 6.1 The mandate wave

Under **Nghị định 70/2025**, household businesses (**hộ kinh doanh**) with annual revenue of at least **1 billion VND** must use cash-register e-invoices from **June 2025**.

The broader **2025-2027 e-invoice mandate wave** is a once-in-a-decade compliance tailwind pushing large numbers of Vietnamese household businesses and SMEs toward compliant operational software.
That is market context, not a reason by itself to build invoicing features.
Your own use case determines whether invoicing is core, adjacent, or irrelevant.

Legal scopes, transition rules, and enforcement details must be checked against current tax guidance and the customer's exact business form.
Do not infer obligations solely from revenue or from the fact that software can produce a receipt.

### 6.2 What "cash-register e-invoice" means operationally

Operationally, compliant invoicing is not the same as rendering a nice PDF receipt.
A cash-register e-invoice flow is connected to the moment of sale and to tax-authority-facing evidence.

At minimum, implementation planning must account for:

- seller tax identity and invoice-series configuration;
- creation of invoice data at the correct transactional moment;
- provider signing/transmission status;
- customer receipt delivery;
- cancellation, adjustment, or correction flows;
- long-term storage and retrieval;
- reconciliation between orders, payments, invoices, and tax reports;
- handling failed submission when the sale has already occurred.

The exact legal sequence and document types must be confirmed with the merchant's accountant or tax adviser.
Software should expose status truthfully rather than pretending that a generated document equals a compliant invoice.

### 6.3 Provider landscape and cost

Verified market research places e-invoice provider pricing broadly at **100-600 VND/invoice**.
**MISA meInvoice** was identified as the recommended first integration target in that research.

Provider selection should evaluate more than invoice unit price:

| Evaluation area | Questions to ask |
|---|---|
| API capability | Can invoices be created, queried, cancelled/adjusted, and retrieved programmatically? |
| Compliance workflow | Which steps are provider-handled and which remain merchant responsibilities? |
| Sandbox quality | Is the sandbox behavior close enough to production for automated testing? |
| Status semantics | Are submission, signing, tax-authority acceptance, and customer delivery distinguishable? |
| Retry behavior | How are duplicate invoice requests prevented after timeout? |
| Document access | Are PDF/XML or legally relevant representations retrievable? |
| Merchant onboarding | Who signs the provider contract and configures tax credentials? |
| Support quality | How are rejected invoices and schema changes handled? |
| Pricing | Per-invoice cost, minimum package, expiry of prepaid volume, implementation fees, taxes |

Do not treat the 100-600 VND range as a guaranteed marginal cost.
Packaging, minimum purchase quantities, onboarding fees, and support terms can dominate unit pricing for small merchants.

### 6.4 Integration surface

A provider integration typically needs these operations:

| Operation | Why it matters |
|---|---|
| Create invoice from confirmed order/payment | Links operational sale to tax document workflow |
| Query invoice status | Creation APIs can timeout after the provider accepted the request |
| Retrieve customer-facing document | Customers need evidence even if your system is not the archive of record |
| Cancel or adjust invoice | Real sales get cancelled, refunded, or corrected |
| Store provider identifiers | Needed for support, audit, and later reconciliation |
| Handle rejection | Tax data, buyer data, or configuration may be invalid |
| Export/reconcile | Merchant accounting does not end inside your application |

Invoice creation should usually be an outbox-backed side effect of durable payment/order confirmation, not an inline side effect of a webhook handler.
That prevents duplicate invoice issuance when callbacks retry.

### 6.5 EzyPlatform mapping

The ecommerce plugin has document/invoice-template-related customization, but that is not equivalent to compliant Vietnamese e-invoice submission.
An internal rendered invoice or receipt is at most a partial document layer.

| Capability | Maturity | Interpretation |
|---|---|---|
| Internal invoice/receipt rendering | L3 | Template/document generation exists in the commerce ecosystem, but verify exact PDF/output pipeline |
| Vietnamese compliant e-invoice provider integration | L4 | Must be built as a custom provider adapter and workflow |
| Invoice-payment-order reconciliation | L4 | Domain-specific custom tables and exception workflows |
| Invoice delivery notification | L1/L2 building blocks exist | Ezymail can deliver email if configured; ZNS/SMS require custom integrations |

Keep tax-document status separate from payment status.
`PAID` does not mean `INVOICED`, and `INVOICE_CREATED` does not necessarily mean every downstream authority or customer-delivery step is complete.

---

## 7. Build-versus-buy decision matrix

The correct default is usually: **buy regulated/provider connectivity; build domain reconciliation, workflow, and merchant experience.**
Do not build financial infrastructure merely because an API is missing.
Conversely, do not buy a provider and assume the reconciliation problem is solved inside your application semantics.

| Capability | Buy/use provider? | Build on EzyPlatform? | Effort evidence/estimate | Decision reasoning |
|---|---|---|---|---|
| Vietnamese bank connectivity and transaction detection | Yes — PayOS, SePay, Casso, Pay2S category | Thin adapter plus reconciliation integration | Included in 11-17 dev-week payment estimate | Direct bank-by-bank integration is disproportionate unless scale and partnerships justify it |
| Virtual Account infrastructure | Yes | No, apart from consuming provider data | Provider-dependent | Requires bank/provider arrangements; not a normal SaaS build item |
| PaymentService adapter | Provider supplies API; you still implement adapter | Yes | 2-3 dev-weeks within payment estimate | SPI is L2 and deliberately bounded |
| Reconciliation ledger and exception queue | No provider can fully own your order semantics | Yes | 2.5-4 dev-weeks within payment estimate | This is where your domain rules live |
| Durable outbox and checkpointed processing | No external purchase required | Yes | Included in webhook/reconciliation work | In-process Ezy events are insufficient for money-critical effects |
| MoMo/ZaloPay acceptance | Yes, direct or through approved commercial channel | Adapter only if economically justified | Not independently verified; expect incremental gateway work after first payment foundation | Fees are negotiated and opaque; integrate when customer completion value justifies cost |
| Card acceptance | Yes — VNPay/acquirer/PSP | Adapter and payment operations | Not independently verified | Fees, refunds, disputes, and settlement are materially different from transfers |
| Zalo OA/ZNS sending | Yes, only Zalo operates the platform | Multi-tenant orchestration plugin | 6-8 dev-weeks verified estimate excluding Mini Apps | Provider is unavoidable, but tenant routing, fallback, templates, and cost logic are yours |
| SMS brandname delivery | Yes, SMS aggregator/carrier channel | Fallback orchestration | Not independently verified | SMS is universal but expensive at 650-900 VND/message evidence |
| E-invoice compliance | Yes — MISA meInvoice first target in verified research | Provider adapter plus order/payment/invoice workflow | Not independently verified; treat as a separate multi-week integration until scoped | Legal/tax semantics and provider status handling are non-trivial |
| Email notifications | Use Ezymail | Templates and monitoring only | Low when SMTP is correct | Empty SMTP host can fail silently as SEND_ERROR |
| Drip/customer automation | Use Ezymarketing where appropriate | Domain triggers/content | Depends on use case | Approximately 11 background processors must run or automation silently does nothing |
| Marketplace split payments/payout ledger | Do not build as normal software feature | No, unless legal structure changes | Not applicable | Triggers the licensed-intermediary problem under the Section 2 model |

### 7.1 Estimation assumptions

Implementation estimates in this document assume:

- experienced Java/EzyPlatform engineers;
- reuse of ecommerce's payment/order foundation where appropriate;
- one payment provider first, not parallel integration of all providers;
- production-minded idempotency, monitoring, and admin support tooling;
- no custom mobile application unless explicitly included;
- provider sandbox access is available;
- merchant/provider/legal onboarding time is outside engineering estimates.

If your implementation requires a consumer-grade checkout UX, multiple payment providers at launch, sophisticated dispute workflows, or high-volume load testing, the estimates increase.

### 7.2 The reasoning behind "buy the rail, build the reconciliation"

Provider APIs solve regulated connectivity and access to bank/payment networks.
They do not know your order lifecycle, customer support policy, fulfillment risk, invoice timing, or tenant model.
Those are product semantics.

Therefore:

- use PayOS/SePay/Casso/Pay2S-style services for detection and connectivity;
- implement `PaymentService` rather than forking commerce;
- own the reconciliation state machine and audit trail;
- use provider evidence as input, not as unquestionable truth;
- make manual review a first-class operational feature;
- keep legal money flow direct from customer to merchant.

---

## 8. Open questions and verify-before-building checklist

Do not treat this section as optional.
It is the difference between a defensible implementation plan and a demo that fails in production.

### 8.0 Reuse-first verification — do these FIRST (added 2026-11-30)

Before any payment or Zalo development work, verify what the installed plugins
already do. Each item is a same-day check on a dev instance, not a research project:

| Question | How to verify | What hinges on it |
|---|---|---|
| How does ezypayment's `PUT /api/v1/{pay2s,payfs,sepay}/orders/{orderId}/bank-transferred` get triggered in the intended design — manual ops action, provider webhook, or external reconciliation system? | Install ezypayment on dev, create an order via web API, inspect the endpoint (permissions in role editor), read the payment-service admin screens | Whether "reconciliation integration" means configuring existing machinery (days) or building it (weeks) |
| Does ezypayment's SePay integration include webhook/polling detection, or only the checkout+manual-confirm skeleton? | Create a SePay checkout on dev against a sandbox account, watch what arrives | Same as above — the answer splits the payments effort estimate in half either way |
| Does payment subscription renewal automation exist? | Create a plan+subscription on dev, inspect for renewal processors in admin appenders list | Membership/subscription product viability without custom dunning |
| Which platforms does ezyoa target — is Zalo OA a supported/configurable provider? | Install ezyoa, open the OA-service add form, inspect provider options and webhook registration docs in the UI | Whether ZNS/OA messaging is configuration vs greenfield build |
| Can ezyoa's send-notification API deliver ZNS-style templated messages, and how are templates approved/managed? | Inspect the notification-template CRUD in admin | The notification architecture in every archetype doc |

### 8.1 Legal and tax verification

| Question | Why it matters |
|---|---|
| Does the exact product make the platform a party to payment acceptance under Nghị định 52/2024? | Determines whether the direct-to-merchant architecture is sufficient |
| Does the exact checkout/QR/payment-confirmation flow make it a platform "with online payment functionality" under Nghị định 117/2025? | Determines withholding and tax-payment obligations for merchants |
| Are transaction-linked platform fees compatible with the chosen legal model? | Monetization can change regulatory interpretation |
| Who is merchant of record in contracts, customer-facing screens, invoices, and support scripts? | Documentation consistency affects legal analysis |
| Which e-invoice obligations apply to each target merchant type and revenue level? | Hộ kinh doanh, enterprises, and different tax regimes may differ |
| What records must be retained, for how long, and in what form? | Affects data retention and audit design |

### 8.2 Payment-provider verification

| Provider area | Verify before committing |
|---|---|
| PayOS free tier | Whether 600 transactions are lifetime, periodic, promotional, or otherwise limited |
| PayOS Pro | Current 350 VND/transaction price, taxes, minimums, feature limits |
| SePay pricing | Which volume produces 68 versus 533 VND/transaction; setup and monthly charges |
| SePay VA support | Per-order versus per-customer VA availability, bank coverage, cleanup behavior |
| Casso | Current pricing, API maturity, bank coverage, webhook/polling model |
| Pay2S unlimited claim | Fair-use exclusions, rate limits, bank coverage, tier differences from 150k to 6M VND/month |
| All providers | Sandbox parity, signature scheme, retry policy, duplicate delivery behavior, polling API, incident history |
| All providers | Exact data returned: payer account, bank reference, memo, timestamp, balance, transaction uniqueness |
| Refunds | Whether bank-transfer refunds are API-supported or operationally manual |
| Merchant eligibility | Personal ID versus business registration requirements and bank-account constraints |

### 8.3 Payment-system technical verification

- Confirm webhook signature verification with negative tests.
- Confirm repeated delivery of the same callback.
- Confirm behavior when the callback arrives before the payment-intent write completes.
- Confirm timeout behavior when creating a payment link.
- Confirm whether provider transaction ids are globally unique or only unique per merchant/account.
- Test memo preservation across the merchant's actual banks, not only one demo bank.
- Test identical amounts across simultaneous orders.
- Test partial payment, overpayment, expired payment, and payment after cancellation.
- Verify amount units and rounding; never infer units from one sandbox response.
- Verify reconciliation behavior during bank maintenance windows.
- Verify webhook replay and reprocessing after application deployment.
- Verify that fulfillment cannot occur before durable payment confirmation.

### 8.4 Zalo verification

| Area | Questions |
|---|---|
| OA pricing | Are the 2.5M/6M VND annual figures current, tax-inclusive or exclusive, and exactly what do they include? |
| Rate limits | Are 100/2000 requests-per-minute limits per OA, per app, per endpoint, or otherwise scoped? |
| Customer-service window | How exactly are the 8 messages and 48-hour window counted? |
| ZNS/ZBS pricing | Are 200/300 VND template charges current; how images and CTA buttons are billed; whether VAT applies |
| Template policy | What content categories are allowed; what causes rejection; how variables are represented |
| Approval timing | Is 2-7 days typical, maximum, or dependent on business type? |
| Reachability | Can your system determine whether a phone/Zalo user is reachable before sending? |
| Delivery events | Which statuses are available and how quickly do they arrive? |
| Fallback | What failure/timeout should trigger SMS without duplicating customer notifications? |
| Merchant onboarding | Who pays Zalo, who owns the OA, what happens at churn? |

### 8.5 E-invoice verification

- Confirm whether MISA meInvoice remains the best first target for your merchant segment.
- Confirm current per-invoice pricing within the 100-600 VND market range and all package minimums.
- Confirm exact API support for creation, status query, cancellation, adjustment, correction, and document retrieval.
- Confirm sandbox behavior and test data.
- Confirm how invoice numbering/series are configured and who controls them.
- Confirm tax-authority acceptance status semantics versus provider-internal status.
- Confirm data retention and export obligations.
- Confirm invoice timing relative to payment, delivery, and order completion for your domain.
- Confirm how cancellations/refunds interact with already issued invoices.

### 8.6 Operational verification before launch

| Operational control | Minimum evidence |
|---|---|
| Background processor health | Dashboard/alert proving payment, outbox, notification, and automation processors are alive |
| Ezymail health | Test proving SMTP is configured; empty host does not silently strand customer communication |
| Ezymarketing health | Verification that required processors, approximately 11 in the verified research, are running if automation is used |
| Support tooling | Operator can find order, payment intent, raw webhook, match decision, notification attempts, and invoice status |
| Manual review | Unmatched/ambiguous payments do not auto-confirm |
| Incident response | Provider outage playbook and customer communication templates exist |
| Access control | Merchant A cannot access merchant B's payment, OA, customer, or invoice data |
| Secret handling | Provider and OA credentials are encrypted/restricted and rotation is tested |
| Reconciliation audit | Every automatic match can be explained from stored evidence |

---

## 9. Bottom-line guidance

For Vietnamese operational software on EzyPlatform, the safe baseline architecture is:

1. Keep customer money flowing directly to the merchant.
2. Use a payment provider for bank/payment connectivity.
3. Implement the EzyPlatform `PaymentService` SPI rather than modifying commerce internals.
4. Build your own reconciliation ledger, exception handling, and audit trail.
5. Use an outbox plus checkpointed processors for money-critical side effects.
6. Treat Zalo as merchant-owned infrastructure, not as a platform-owned broadcast channel.
7. Use ZNS-primary and SMS-fallback only where message value justifies cost.
8. Treat compliant e-invoice creation as a provider-backed workflow, not as PDF generation.
9. Verify the Nghị định 117/2025 withholding question before transaction-linked monetization.
10. Instrument everything: silent processor failure is a bigger operational risk than visible API errors.

The platform gives you strong composable foundations — identity, checkout/order primitives, payment SPI, email, and workflow automation.
It does not remove the need to understand Vietnamese money flow, Zalo economics, or tax-invoice operations.
That understanding is the difference between software that demonstrates well and software that merchants can run on.
