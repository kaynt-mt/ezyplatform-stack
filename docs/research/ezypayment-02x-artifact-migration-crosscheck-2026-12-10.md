# ezypayment 0.2.5 → 0.2.6 — independent artifact/migration cross-check

> **Parent integration correction banner (2026-12-10):** this independent artifact report is preserved as evidence input, not publishable truth without the corrections in the central deep-dive. In particular: (1) the `/api/v1/{sepay,pay2s,payfs}` controllers it calls webhook controllers are authenticated buyer bank-transfer declaration endpoints; actual provider verification enters ecommerce `/payment/verify/{service}` and then the SPI implementation; (2) its checksum formula omits that the configured secret key is part of the hash input for URL/checkout checksums; (3) PayPal does not perform a separate order lookup before capture in the inspected implementation — it captures server-to-server and validates the capture result; (4) the blank-key `Apikey `/`Bearer ` edge is a hypothesis requiring runtime header-whitespace verification, not yet a proven exploit; (5) CRUD validation/actor attribution items marked insufficient are supplemented by parent artifact analysis in the central report.

Date: 2026-12-10 · Lane: independent cross-check · Method: artifact-only (bytecode/SQL), no runtime rehearsal

## 1. Artifact identity
| version | sha256 | size (bytes) |
|---|---|---|
| 0.2.5 | 96c46c4e3529727a80de291942161c9eaca6f6b7d37d22db127a8c1a086f5cd6 | 535,749 |
| 0.2.6 | 4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea | 536,831 |

Modules: sdk + admin-plugin + web-plugin jars; no socket module. Top-level class counts IDENTICAL in both versions (83 sdk / 84 admin / 67 web). Nothing added or removed at class granularity.

## 2. Exact release delta (0.2.5 → 0.2.6)
Changed non-META-INF classes, complete list:
- sdk `PaymentSubscriptionRepository` — new method `findByCreatorUserIdAndStatusOrderByIdDesc(long userId, String status, Next next)` (paged)
- sdk `PaymentSubscriptionService` — new `getPaymentSubscriptionsByCreatorUserIdAndStatus(long, String, int)`
- web `WebPaymentSubscriptionControllerService` — now calls `WebPaymentRequiredValidator.getActivePaymentSubscription(userId)` instead of `isActiveSubscription(subscription)`
- web `WebPaymentRequiredValidator` — new method `getActivePaymentSubscription(long)`; `validatePaymentRequired` reimplemented to use it
- SQL: `alter_tables_indexes.sql` gained `ADD INDEX index_creator_user_id_status_id (creator_user_id, status, id)`; `scripts.sql` gained the same index in the CREATE TABLE. `alter_tables_1.sql` byte-identical.

**The active-subscription lookup bug fix, precisely:** in 0.2.5 `validatePaymentRequired` fetched `getLatestPaymentSubscriptionByCreatorUserId(userId)` and checked `isActiveSubscription` on that single row — only the *latest* subscription was examined, so a user whose latest subscription was expired/cancelled/inactivated was locked out with HTTP 402 even while holding an older still-active subscription (and conversely the check ignored every non-latest row). In 0.2.6 the lookup queries subscriptions filtered by ACTIVE-typed status directly (`findByCreatorUserIdAndStatusOrderByIdDesc`), so any active subscription satisfies the gate. The new composite index exactly matches the new query's (creator_user_id, status, id-desc) access pattern. **CONFIRMED as a genuine correctness fix.**

**Migration hazard CONFIRMED:** the fix's supporting index rides in the *same filename* `alter_tables_indexes.sql` whose content changed between versions. Under the filename-keyed migration runner (runtime-proven mechanism in the accounting lane), any install that already executed `alter_tables_indexes.sql` under 0.2.5 will **never receive the new index** — the fix works functionally but the query runs unindexed on upgraded installs, silently. New installs get it via `scripts.sql`. No rollback concern (additive index) but no remediation path either short of manual DDL.

## 3. Payment-provider trust boundary (artifact-confirmed)
All four webhook controllers (`WebApiEzyPayment{SePay,Pay2s,Paypal,PayFs}Controller`) mount under `/api/v1/{sepay,pay2s,paypal,payfs}`. Annotation scan found no `DoNotAuthentication` strings in the constant pools — but webhook endpoints must be unauthenticated to function; the exact auth annotation state is **INSUFFICIENT** (constant-pool scan inconclusive for annotation presence; treat as unauthenticated-by-design consistent with the ecommerce lane findings).

- **SePay**: verification = `Authorization: Apikey {apiKey}` `String.equals` comparison ONLY. No payload signature/checksum verification exists in the verify path. Order/user correlation is extracted by parsing the bank-transfer narration (`PaymentInformationExtractor.extractFromMessage(content)`), amount taken from `transferAmount`/amount fields. If apiKey is blank, the expected header degrades to the literal string `Apikey ` — forgeable. Even with a correct key, the payload itself is unauthenticated beyond the bearer-equivalent header: anyone with the key (or a blank-key install) can inject arbitrary payment confirmations with attacker-chosen user/order correlation.
- **Pay2s**: identical structure — `Authorization: Bearer {apiKey}` equals-check, then unauthenticated extraction from `content`/`transferAmount`/`transactions`. No payload signature in the verify path. The payment-URL-creation checksum is `SHA256(orderId + amount + clientKey + settingsUpdatedAt)` — note it uses the *clientKey* (public-side) plus the settings row's updatedAt as a salt-like component, and it protects URL generation, not the webhook.
- **PayFs**: uses `HmacSHA256` via `Mac`/`MessageDigest` — a real keyed HMAC exists in this provider's path (strongest of the direct-webhook providers); exact payload coverage/comparison sequence not fully traced — partial verification only.
- **PayPal**: server-to-server verification shape — OAuth2 token flow (`/v1/oauth2/token`), order lookup `/v2/checkout/orders/{id}` and `/capture` — order state verified against PayPal's API rather than trusting callback payload. Structurally the strongest.
- **VnPay**: `vnp_SecureHash` parameter verification present.

**Boundary verdict:** webhook trust reduces to the secrecy and non-emptiness of the configured apiKey for SePay/Pay2s. No replay protection/idempotency keys were found in the verify paths (no nonce/timestamp validation visible); duplicate webhook delivery handling depends on downstream order-state semantics — exact dedupe behavior **INSUFFICIENT** within time budget.

## 4. Subscription renewal state machine
Enums (exact): statuses `WAITING_FOR_PAYMENT, ACTIVATED, INACTIVATED, CANCELLED, EXPIRED`; actions `CREATE, UPDATE, REQUEST_PAYMENT, RENEW, REJECT, CANCEL, EXPIRE`; plan statuses `DRAFT, PUBLISHED, ARCHIVED`; period units `MINUTE..YEAR`; types `RECURRING, LIFETIME`; entity `PaymentAutoRenew` exists.
Automation = three appenders: `AdminExpiredPaymentSubscriptionAppender` (EXPIRE sweep), `AdminRequestPaymentSubscriptionAppender` (re-dunning/renewal payment requests), `AdminProcessPaymentSubscriptionOrderAppender` (consumes ecommerce orders → activates/renews subscriptions). **All three lack `defaultStarted` overrides → inherit core FALSE: subscription automation is fully OFF on fresh installs** (expiry never sweeps, renewal payment requests never issue, order→subscription processing never runs) until an operator enables each appender. This confirms the corpus "automation default-off" claim — with the sharpened consequence that even *paid* ecommerce orders for subscriptions sit unprocessed by default. Order-processing appender evidence: logs "found existed subscription", "accept payment order for subscription" — reuse of existing subscription rows on renewal is visible, but exact renewal-approval/idempotency interleaving **partially verified** — race/concurrency assumptions INSUFFICIENT.

## 5. Schema privacy/integrity
Tables: `ezypayment_payment_subscriptions(+_histories)`, `ezypayment_payment_plans(+_histories)` — plus indexes from alter scripts. **Zero foreign keys, zero UNIQUE constraints** in scripts.sql — integrity entirely application-level. Subscriptions carry PII-adjacent linkage (creator_user_id, from/to entity) with no DB-level referential protection; deletes of users/plans leave orphans. Migration style is purely additive ALTERs — no destructive drops in either version.

## 6. Corpus corrections cross-check
- subscription automation default-off: **CONFIRM** (all three appenders inherit false)
- SePay webhook checksum: **REFINE** — there is no checksum salt in the *verification* path at all; verification is bearer-key-only. The salt-like `updatedAt` checksum exists only in URL creation.
- bank-transferred endpoint checksum: **INSUFFICIENT** (not separately located within budget)
- webhook idempotency: **INSUFFICIENT** — no dedupe visible in verify path; downstream semantics untraced
- mount prefixes: **CONFIRM** `/api/v1/{sepay,pay2s,payfs,paypal}` + plan/subscription CRUD under `/api/v1/ezypayment`

## 7. Integration boundary with ecommerce/accounting
ezypayment implements the ecommerce `PaymentService` SPI (`implements org.youngmonkeys.ecommerce.service.PaymentService` — createPaymentUrl + verifyPaymentRequestParameters) and consumes ecommerce orders via the order-history appender checkpoint mechanism. ezypayment therefore *guarantees* only: URL generation, webhook verification of its four providers, and subscription lifecycle automation when enabled. It does NOT guarantee: payload-level authenticity for SePay/Pay2s beyond the API key, any idempotent webhook processing (unverified), or any GL/accounting reflection — the accounting integration remains downstream duty exactly as established in the accounting lane. Actor attribution/CRUD validation detail for plans/subscriptions: **INSUFFICIENT** within budget (not traced).

## Evidence classification summary
Artifact-confirmed: release delta, bug-fix semantics, index-skip hazard, trust-boundary verification structures, enum vocabularies, appender default-off, schema constraint absence. Inference: none load-bearing. Unverified/INSUFFICIENT: webhook idempotency, PayFs HMAC exact coverage, CRUD validation/actor attribution, race assumptions, bank-transferred checksum, exact auth annotation state of webhook controllers.
