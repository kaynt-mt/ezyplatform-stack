# ezypayment 0.2.6 — Runtime/Security/Trust-Boundary Cross-Check

> **Parent integration correction banner (2026-12-10):** this runtime report is preserved as evidence input, not publishable truth without the corrections in the central deep-dive. Parent review notes: (1) P11 checkout ownership is not clean evidence because the order may already have left WAITING_FOR_PAYMENT; treat checkout ownership/amount behavior as inconclusive unless separately proven; (2) P12 proves only that appenders were not observed to hot-start within the probe window and did run after restart, not necessarily an absolute restart requirement; (3) P15 exact payloads must be inspected because bytecode rejects negative recurring period values only when subscriptionType is RECURRING; (4) P13 is a correct runtime refutation of the parent's earlier skip-historical wording for the expiry appender.


**Status: DONE_WITH_CONCERNS**

Sandbox: `sandbox-acc` compose, core 1.6.3, ezypayment 0.2.6 (sha256 `4911680c…c3ea`), ecommerce 1.6.2, graphql 0.3.3, ezylogin 0.4.9. All probes local fixtures/fake callbacks; no real providers contacted; no secrets brute-forced. Evidence: `runtime/evidence-*.json`; machine-readable verdicts in `ezypayment-0.2.6-crosscheck-matrix.json`.

## Verdict summary

21 probes: 16 runtime-confirmed (incl. 5 positive controls), 1 runtime-refuted (correcting my own artifact-influenced assumption), 1 inconclusive, 2 not-tested, 1 correction note.

## High-severity findings

**P02 — Wrong-amount keyed callback cancels the customer's order.**
`POST /payment/verify/SEPAY` with valid API key but `transferAmount` ≠ order total returns 400 `{amount:invalid}` **and flips the order to PAYMENT_ERROR** (status+payment_status+history, fixture order 7). The failure path actively mutates state instead of failing harmlessly. Consequences: legitimate partial/mis-typed bank transfers kill real orders; anyone who learns the SEPAY secret can mass-cancel orders by spraying keyed wrong-amount callbacks at enumerable order ids (memo format `User<n>Order<n>` is trivially enumerable). Mitigating factor: secret required; PAYMENT_ERROR is recoverable by a correct-amount retry (P07).

**P06 — Memo prefix provides zero validation.**
With `ecommerce_payment_message_prefix=CUSTOM` configured, callbacks with memos `CUSTOMUser2Order8`, `TOMUser2Order8` **and even `CUser2Order8`** all verified `{"success":true}` and paid the order. `PaymentInformationModel.extractFromMessage` only requires the substring `User<id>Order<id>` anywhere in the transfer content — the configured prefix is decorative (artifact skip-3 quirk confirmed but practically irrelevant since any garbage prefix passes). Implication: no namespacing against collisions with unrelated transfers containing the pattern; social-engineering a victim to paste a memo is the only control, and it is weak.

**P15 — Payment-plan CRUD accepts invalid domain values.**
Negative `periodValue` (-5), unknown `periodUnit` FOREVER, bogus `status` BOGUS all created rows (ids 2–4) via `POST /ezypayment/api/v1/payment-plans/add`. Deleting a nonexistent plan returns 204 (no existence check). `set-as-default` repurposes status PUBLISHED. Positive: empty body rejected, creator admin attribution recorded.

## Medium/low findings

- **P08** — Cross-plugin hazard: orders in arbitrary non-enum statuses (ecommerce arbitrary-approve defect) are permanently non-payable; callbacks never transition them. Order completion depends on statuses being enum-valid.
- **P12** — All 3 renewal appenders OFF by default; enabling via settings did **not** hot-start them — a container restart was required. Fresh installs silently never expire/renew subscriptions.
- **P13 (correction)** — My artifact-influenced expectation was wrong: pre-existing expired subscriptions are **not** skipped after enablement; the expired-subscription scan token is expiry-time based (fixture sub 1 ACTIVATED→EXPIRED post-restart, provenance `AdminExpiredPaymentSubscriptionAppender` in history notes).
- **P14** — Request-payment flow works as notification-only: count increments, next notification pushed +3 days, `payment_request_order_id` stays 0 in a zero-product fixture; renewal order creation end-to-end unresolved (P19).
- **P16** — Admin can create ACTIVATED subscriptions with no expiry/period/started_at — invalid derived state entering the renewal machinery.
- **P17** — Zero foreign keys on ezypayment tables; appender-written history rows actorless (0/0) but carry `method_call` provenance in notes.
- **P21** — `ecommerce_payment_histories` EMPTY after real PAID callbacks; provenance limited to order data-meta (code/amount/ip) + `paymentVerifiedCount`. No rail transaction reconciliation possible.
- **P10** — Bare 500s where 401/403/404 belong (non-owner/anon bank-transferred, unknown-order callback, unconfigured PAYFS/VNPAY).
- **P04** — Callback replay returns success repeatedly (count increments) but no state corruption — benign idempotency only because replay lands on non-payable state.

## Positive controls (runtime-confirmed)

- **P01** API-key enforcement strict; blank secret does not fail open (5 header variants × blank secret all 400).
- **P03** Correct key+amount memo pays order atomically with audit metadata.
- **P07** PAYMENT_ERROR orders are recoverable via correct-amount retry.
- **P09** Bank-transferred checksum enforced (sha256 of orderId+secret+clientKey+epoch-ms updatedAt, query-param); wrong checksums 400.
- **P20** Malformed input validation: non-numeric amount, missing code, missing provider-specific fields all 400 without state damage.

## Inconclusive / not tested

- **P11** Checkout-page integrity: cross-user access correctly 404s; owner flow with client-controlled amount/QR generation not reproducible with bearer tokens (view controllers need cookie session; order had transitioned). Neither confirmed nor refuted — recommend browser-session follow-up.
- **P18** Duplicate-subscription correlation ambiguity — fixture not built in budget.
- **P19** Renewal order reuse/reset — process-order appender produced nothing in zero-product fixture.
- PAY2S/PAYFS/PAYPAL deep verification paths (would need provider-API fakes; only reachability/validation surface probed).

## Exact versions
core 1.6.3 · ezypayment 0.2.6 · ecommerce 1.6.2 · graphql 0.3.3 · ezylogin 0.4.9 · ezyarticle 1.5.9 · MySQL 8 · artifact sha256 `4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea`.
