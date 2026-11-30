# Open-questions registry — what we could not verify ourselves

This is the single registry for questions about the platform that could not be
answered through dev-first verification or artifact inspection. It exists so that:

1. **Agents stop guessing.** If a behavior is unverified, it is registered here —
   never papered over with plausible-sounding speculation in other docs.
2. **Maintainer time is spent well.** Questions are batched, evidence-backed, and
   each carries exactly what we tried and what hinges on the answer.
3. **Answers land where they belong.** When a question is answered, the answer
   goes into the deep-dive / doc the question blocks, and the row here is marked
   answered with a pointer. Rows are never deleted — the trail matters.

## How to read the table

- **ID** — stable identifier (`OQ-nnn`); referenced from deep-dives and use-case docs.
- **Question** — the precise unknown, in one sentence.
- **Why it matters** — what decision or estimate hinges on the answer.
- **Cheapest verification path** — what we believe is the lowest-cost way to answer
  it ourselves. If this column says "ask maintainer", we judge self-verification
  impractical (requires non-public information, provider accounts we cannot create,
  or legal interpretation).
- **Status** — `open` / `answered (→ where)` / `obsolete`.
- **Ask maintainer when** — the trigger condition for escalating: batch cadence,
  or immediately when the question blocks committed work.
- **Source** — where the question originates.

## Verification backlog (platform behavior)

| ID | Question | Why it matters | Cheapest verification path | Status | Ask maintainer when | Source |
|---|---|---|---|---|---|---|
| OQ-001 | How is ezypayment's `PUT /api/v1/{pay2s,payfs,sepay}/orders/{orderId}/bank-transferred` meant to be triggered — manual ops action, provider webhook, or external reconciliation integration? | Whether "reconciliation integration" is configuration (days) or build (weeks); pivotal for every payment use-case estimate | Install ezypayment on sandbox, create order via web API, inspect endpoint permissions + payment-service admin screens; read jar logic if behavior ambiguous | **answered** (→ [plugins/ezypayment.md](plugins/ezypayment.md)) — 2026-11-30 | — | integration-surfaces.md §5.1; infrastructure-vietnam.md §8.0 |
| OQ-002 | Does ezypayment's SePay integration include webhook/polling detection of incoming bank transfers, or only the checkout + manual-confirm skeleton? | Splits the payments effort estimate in half either way; determines whether a detection component must be built | Create SePay checkout on sandbox against a SePay sandbox account, watch what arrives; inspect jar for webhook controllers/polling appenders | **partially answered** (→ [plugins/ezypayment.md](plugins/ezypayment.md)) — automatic detection machinery exists (`/payment/verify/{code}` + `PaymentInformationExtractor` + full verify pipeline). **Still open:** end-to-end live webhook test needs real provider credentials; exact transfer-memo format the extractor parses is unknown | when provider sandbox credentials are available, or when a payment build is committed | infrastructure-vietnam.md §8.0 |
| OQ-003 | Does payment subscription renewal automation exist in ezypayment (background processors, auto-charge, expiry transitions)? | Membership/subscription product viability without custom dunning logic | Create plan + subscription on sandbox, inspect admin appenders list for renewal processors; watch subscription rows across period boundaries; inspect jar for scheduler/appender classes | **answered** (→ [plugins/ezypayment.md](plugins/ezypayment.md)) — 2026-11-30. Summary: full renewal machinery exists (3 appenders: process-order, expire, request-payment) but is **off by default** — must be started via `PUT /api/v1/settings/data-appenders/{name}/start` (persists across restarts). Automation is payment-**request**-based, not auto-charge. **Residual maintainer question:** is off-by-default deliberate? | batch with next maintainer exchange; low urgency | infrastructure-vietnam.md §8.0 |
| OQ-012 | Marketplace now serves ecommerce **1.6.0** (not the pinned 1.5.9) for core 1.6.1 — should the stack pin move? Any known breaking changes for ezypayment 0.2.5 compatibility? | `install-plugins.py` correctly refuses the version mismatch; every fresh sandbox hits this; determines whether the tested-set pins or the marketplace latest is canonical | Maintainer knows the 1.5.9→1.6.0 changelog; no incompatibility observed in the ezypayment verification on 1.6.0 (2026-11-30) | open | immediately — blocks clean installs for every new sandbox/clone | discovered during ezypayment verification |
| OQ-004 | Which platforms does ezyoa target — is Zalo OA a supported/configurable provider, or is the model Facebook-shaped/abstract? | Whether ZNS/OA messaging is configuration vs greenfield build; re-baselines the "6-8 dev-weeks Zalo integration" estimates | Install ezyoa on sandbox, open OA-service add form, inspect provider options + webhook registration docs in the UI; read jar for provider-specific classes | **answered** (→ [plugins/ezyoa.md](plugins/ezyoa.md)) — 2026-11-30. ZALO + ZALO_SANDBOX are first-class providers with real Open API v3/v4 integration, PKCE OAuth, webhook MAC verification, follower sync | — | integration-surfaces.md §5.2; infrastructure-vietnam.md §8.0 |
| OQ-005 | Can ezyoa's send-notification API deliver ZNS-style templated messages, and how are templates approved/managed? | The notification architecture in every archetype doc (booking reminders, payment confirmations) | Inspect notification-template CRUD in admin; attempt template creation and a send against a sandbox OA | **answered** (→ [plugins/ezyoa.md](plugins/ezyoa.md)) — 2026-11-30. Yes: dedicated ZNS template senders hit `business.openapi.zalo.me/message/template`; template CRUD maps internal ids to provider-side approved `oa_template_id`. Approval itself is external (Zalo OA admin). **Residual:** exact payment-confirmation event wiring needs one more artifact pass; live send needs a real OA (ZALO_SANDBOX provider exists for dev) | when a Zalo build is committed — for the live-send test only | infrastructure-vietnam.md §8.0 |
| OQ-006 | Does `/api/v1/system-event` require an authenticated admin token by default, or is it open when whitelisted? | Security posture of the instance-to-instance event bridge; decides whether runtime-level protection is mandatory before use | POST unauthenticated to the endpoint on sandbox (graphql plugin installed); observe 401/403 vs 200/204 | open | never — self-verifiable on sandbox; escalate only if behavior is inconsistent with docs after testing | integration-surfaces.md §5.3 |
| OQ-007 | How granular is admin role editing per-plugin — can a system account be limited to exactly the features an integration needs? | System-account security posture; whether least-privilege automation is achievable by configuration | Create limited-role admin on sandbox, inspect `/admins/roles` editor feature flags against the APIs intended for automation | open | never — self-verifiable on sandbox | integration-surfaces.md §1, §5.4 |
| OQ-008 | Is public invocation of graphql write-fetchers hardened (rate limits, login-required enforcement) enough for public exposure? | Whether low-code write endpoints can safely face the internet or must stay internal | Publish a test fetcher on sandbox, call unauthenticated, confirm login-required metadata enforcement; probe rate limiting | open | if fetcher invocations prove unhardened and public write-fetchers are needed in a committed build | integration-surfaces.md §2, §5.5 |
| OQ-009 | What is the direct (non-MCP) contract of `POST /api/v1/fetch-data` in the graphql plugin? | Agents/integrations could use controlled read-only SQL without the MCP layer | Call the endpoint on sandbox with a valid token; document request/response shape | open | never — self-verifiable on sandbox | integration-surfaces.md §2e |
| OQ-010 | Does ezymarketing enrollment into automation campaigns happen through a direct "enroll participant" API or only event-driven? | Whether external systems can trigger marketing automation for specific users via API | Inspect ezymarketing admin APIs on sandbox for enrollment endpoints; test event-driven path if no direct API | open | when a marketing-automation integration is committed | integration-surfaces.md §3 |
| OQ-011 | What is the web-user access-token lifecycle for end-user programmatic access (scopes, renewal semantics, revocation)? | Mobile-app/SPA-as-headless-frontend patterns depend on it | Exercise `PUT /ezylogin/api/v1/access-token/renew` and `DELETE /ezylogin/api/v1/access-tokens` on sandbox with a registered user | open | when an end-user programmatic access pattern is committed | integration-surfaces.md §5.7 |

## Research backlog (external providers and legal — not platform-verifiable)

These cannot be answered on the sandbox at all. They need provider accounts,
current pricing documents, or legal interpretation. They are tracked here so the
registry is complete, but they are **not** maintainer questions — they are
research/compliance tasks.

| ID | Question | Why it matters | Cheapest verification path | Status | Source |
|---|---|---|---|---|---|
| OQ-101 | PayOS free tier: are the 600 transactions lifetime, periodic, or promotional? | First-integration provider choice | Provider signup + terms reading | open | infrastructure-vietnam.md §8.2 |
| OQ-102 | SePay pricing tiers: which volume produces 68 vs 533 VND/transaction; setup and monthly charges? | Cost model for bank-transfer reconciliation | Provider consultation/pricing page | open | infrastructure-vietnam.md §8.2 |
| OQ-103 | Pay2S unlimited claim: fair-use exclusions, rate limits, bank coverage across the 150k–6M VND/month tiers? | Whether Pay2S can serve as the unlimited-volume default | Provider consultation | open | infrastructure-vietnam.md §8.2 |
| OQ-104 | Does the exact product/checkout/QR flow make the platform "a party to payment acceptance" (Nghị định 52/2024) or a platform "with online payment functionality" (Nghị định 117/2025)? | Determines whether direct-to-merchant architecture is sufficient and withholding obligations | Legal counsel — do not self-interpret | open | infrastructure-vietnam.md §8.1 |
| OQ-105 | Zalo OA pricing/rate limits/message-window counting/ZNS template pricing and approval timing — are the documented figures current? | Notification economics in every archetype | Zalo business consultation | open | infrastructure-vietnam.md §8.4 |
| OQ-106 | E-invoice provider verification: MISA meInvoice pricing, API support matrix, sandbox behavior, numbering control | Compliant invoicing workflow design | Provider sandbox + consultation | open | infrastructure-vietnam.md §8.5 |

## Answered

Answers live in the row itself (status column) plus the target doc. For the audit trail:

- **OQ-001 — answered 2026-11-30** in [plugins/ezypayment.md](plugins/ezypayment.md): the bank-transferred endpoint is a **buyer-side declaration** (user-authenticated, owner-validated, checksum-verified) moving the order `WAITING_FOR_PAYMENT` → `WAITING_FOR_CONFIRM` for merchant review. It is distinct from the automatic provider-webhook detection pipeline, which also exists. Reconciliation integration = configuration + hardening, not greenfield build.
- **OQ-003 — answered 2026-11-30** in [plugins/ezypayment.md](plugins/ezypayment.md): renewal automation exists as three appenders (subscription-order processing, expiry, renewal-payment-request) — **stopped by default**, startable via the data-appenders API with persisted state. Renewal is payment-request-based (user pays each cycle), not auto-charge.
- **OQ-002 — partially answered 2026-11-30**: automatic detection machinery fully exists at bytecode + endpoint-validation level. Remaining: live end-to-end provider webhook test and exact memo-format documentation.

## Housekeeping rules

- **Adding**: any agent that hits an unverifiable behavior adds a row before
  finishing its task. Use the next free ID in the right block (0xx platform,
  1xx external).
- **Answering**: when verification answers a question, write the answer into the
  target doc first, then update the row: status `answered (→ docs/plugins/x.md)` —
  never delete.
- **Asking the maintainer**: batch `open` questions whose "ask maintainer when"
  trigger has fired. The ask message quotes the ID, the question, what we tried,
  and what hinges on it. Do not ask questions whose cheapest path is
  self-verifiable but not yet attempted.
- **Evidence discipline**: a question can only be marked answered with the same
  evidence standard as the verification playbook — observed behavior or artifact
  citation, not inference.
