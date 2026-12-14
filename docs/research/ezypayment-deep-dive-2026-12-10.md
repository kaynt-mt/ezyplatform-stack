# EzyPayment 0.2.6 deep dive — artifact, runtime, migration, security and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact, migration and isolated-runtime evidence integrated; residual unverified items are explicit  
Scope: free `ezypayment` plugin 0.2.6, compared with 0.2.5, on EzyPlatform core 1.6.3 with ecommerce 1.6.2. This report does not implement fixes and is not financial, legal, tax, accounting, PCI-DSS or audit certification.

## 1. Executive verdict

EzyPayment is the payment-provider and subscription layer over ecommerce. It implements provider-specific payment services, checkout pages, bank-transfer declaration endpoints, payment plans/subscriptions, renewal/dunning appenders, and a configurable payment-required interceptor. It is narrower than ecommerce but sits directly on the money boundary.

The most important artifact/runtime findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Fresh installs leave all three subscription appenders off: order→subscription processing, expiry sweeping, and renewal payment-request generation do not run until an operator enables them. Even a paid subscription order can remain unprocessed by default. | Artifact+runtime-confirmed release behavior |
| High | Checkout bank-transfer QR pages do **not** validate the checksum they receive, do **not** validate that the order belongs to the signed-in user, and use the client-supplied `amount` query parameter when generating QR content. This is not by itself proof of theft: automatic confirmation still exact-compares real transferred amount with server-side order amount. The demonstrated artifact risk is payment injection/laundering, wrong-order payment, operational/manual-review confusion, and self-inflicted payment failure, especially when order amounts are predictable. | Artifact-confirmed trust-boundary defect |
| High | SePay/Pay2S provider verification is shared-secret-header comparison only, with no payload signature, nonce, timestamp or transaction idempotency key in the provider verification path. A strong unique secret still provides some authentication, so this is not “no verification”; the high risk comes from replay/no-event-idempotency plus blank/weak-secret configurations. Ecommerce payment-service activation has no readiness validation; runtime probes with blank configured secret rejected the tested whitespace/header variants rather than failing open. | Artifact-confirmed trust boundary; blank-secret exploit hypothesis runtime-refuted for tested fixture |
| High | The subscription order-processing appender filters history rows for PAID/REJECTED but then branches on the **current** order status rather than the historical event. Ecommerce arbitrary statuses and state transitions can therefore renew/reject subscriptions for the wrong logical event. Every non-PAID current status follows the reject path. | Artifact-confirmed integration defect |
| High | Repeated PAID history processing is not idempotent: each accepted payment order extends the current expiry by another period. Appender checkpoints reduce normal duplication, but arbitrary ecommerce status oscillation can create repeated PAID events and cumulative over-renewal. | Artifact-confirmed state-machine defect |
| High | Subscription/plan correlation by payment product is ambiguous under duplicates: neither plan nor subscription lookup constrains plan/status/uniqueness. Multiple plans sharing a product or duplicate user subscriptions can attach payment effects to the wrong row. | Artifact-confirmed integrity defect |
| High | The renewal-request appender can regress a reused order from WAITING_FOR_CONFIRMATION/UNPAID/PAYMENT_ERROR back to WAITING_FOR_PAYMENT and writes actorless order history. It can also consume payment-request retry budget without creating any order when plan/product linkage is broken. | Artifact-confirmed operational defect |
| High | User self-service subscription creation drops the plan's trial fields (`trialPeriodUnit`/`trialPeriodValue` are not copied), so trial semantics are lost for subscriptions created through `POST /api/v1/ezypayment/subscriptions/create-from-product`. It also creates unlimited duplicate WAITING rows with no existing-subscription guard. | Artifact-confirmed functional defect |
| High | PayPal verification is server-to-server capture validation, structurally stronger than trusting callback payloads, but the external capture is executed before local order mutation and there is no local capture-pending/idempotency record. Failure after a successful capture can leave money captured while the local order remains unpaid or requires retry that now fails because the order was already captured. | Artifact-confirmed atomicity boundary |
| High | PayFS has real HMAC-SHA256 verification, but timestamp freshness is not validated and no unique webhook transaction id/replay key is visible. Replays are mostly constrained by ecommerce payable-state logic, not by a durable provider-event idempotency key. | Artifact-confirmed; PayFS deep runtime verification unresolved |
| High | Payment-plan deletion is hard delete with no visible usage guard and writes no history row. Subscriptions can retain dangling `to_plan_id`; public plan data and audit lineage are lost. Subscription creation/update validation mostly checks nonblank/negative values, not enum membership or entity existence. | Artifact-confirmed |
| High | Bank-narration parsing validates only that the referenced user exists, not that the user owns the order; runtime confirmed the configured memo prefix is decorative because arbitrary prefixes still pass when `User<id>Order<id>` appears in content. | Runtime-confirmed integrity defect |
| Medium | VNPay implements HMAC-SHA512 secure-hash verification and explicit duplicate-confirmation rejection based on `paymentVerifiedCount`; this is stronger than SePay/Pay2S, but still depends on secret custody and exact parameter canonicalization. | Artifact-confirmed positive control |
| Medium | The payment-required interceptor is configurable and can gate APIs behind active subscriptions, but the 0.2.6 active lookup scans at most 100 ACTIVATED rows and picks the first row passing date/trial logic. Pathological duplicate-subscription states can still hide a valid active row behind 100 newer expired rows. | Artifact-confirmed residual limitation |
| High | Runtime confirmed that a keyed wrong-amount SePay callback returns `amount invalid` **and actively flips the order to PAYMENT_ERROR**. Legitimate partial/mis-entered transfers can therefore kill real customer orders, although a correct-amount retry can recover because PAYMENT_ERROR remains payable. | Runtime-confirmed |
| High | Runtime confirmed the configured bank memo prefix is decorative: with prefix `CUSTOM`, even `TOMUser2Order8` and `CUser2Order8` verified successfully. Extraction effectively needs only `User<id>Order<id>` in content. | Runtime-confirmed |
| High | Runtime confirmed admin payment-plan creation accepts invalid vocabularies/state: non-enum `subscriptionType=USER`, unknown `periodUnit=FOREVER`, and bogus `status=BOGUS` all persisted. Negative-period acceptance in the lane was a consequence of invalid non-RECURRING type, not proof that negative RECURRING periods pass. | Runtime-confirmed |
| Positive | 0.2.6 fixes a real correctness bug in 0.2.5: active subscription detection no longer examines only the newest subscription. It now queries ACTIVATED subscriptions directly and then applies expiry/trial logic. | Artifact-confirmed bug fix |
| Positive | Web subscription read APIs are authenticated and owner-scoped; payment-plan public reads are limited to PUBLISHED plans. | Artifact-confirmed positive control |

## 2. Artifact identity and exact release delta

| Coordinate | ezypayment 0.2.5 | ezypayment 0.2.6 |
|---|---:|---:|
| ZIP SHA-256 | `96c46c4e3529727a80de291942161c9eaca6f6b7d37d22db127a8c1a086f5cd6` | `4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea` |
| ZIP size | 535,749 bytes | 536,831 bytes |
| Top-level files | 41 | 41 |
| Decompiled class count sdk/admin/web | 83 / 84 / 67 | 83 / 84 / 67 |
| Modules | admin-plugin + web-plugin | same |
| Socket module | absent | absent |

Changed non-summary classes are exactly:

- sdk `PaymentSubscriptionRepository` — adds `findByCreatorUserIdAndStatusOrderByIdDesc(long, String, Next)`;
- sdk `PaymentSubscriptionService` — adds `getPaymentSubscriptionsByCreatorUserIdAndStatus(long, String, int)`;
- web `WebPaymentSubscriptionControllerService` — uses `WebPaymentRequiredValidator.getActivePaymentSubscription`;
- web `WebPaymentRequiredValidator` — adds `getActivePaymentSubscription` and uses it for payment-required validation.

SQL delta:

- fresh-install `scripts.sql` adds `INDEX index_creator_user_id_status_id (creator_user_id, status, id)`;
- upgrade `alter_tables_indexes.sql` adds the same index;
- `alter_tables_1.sql` is byte-identical.

### 2.1 Real 0.2.6 bug fix

In 0.2.5 `validatePaymentRequired` fetched only `getLatestPaymentSubscriptionByCreatorUserId(userId)` and applied `isActiveSubscription` to that row. A user with an expired/cancelled newest subscription and an older still-active subscription was wrongly rejected with payment-required.

In 0.2.6 the validator queries up to 100 rows with status `ACTIVATED` and applies `isActiveSubscription` to each until one passes. This is a genuine correctness fix. It is not perfect because of the hardcoded 100-row scan and duplicate-subscription states, but it is directionally correct.

### 2.2 Migration hazard

The supporting composite index was added by editing the existing filename `alter_tables_indexes.sql`. The migration runner is filename-keyed: once a script filename has run, changed content under the same filename does not run again. Therefore:

- fresh 0.2.6 installs receive the index through `scripts.sql`;
- installs that already ran 0.2.5 `alter_tables_indexes.sql` silently never receive `index_creator_user_id_status_id`;
- the bug fix still functions but its new query is unindexed on upgraded installations;
- no automatic remediation/down script exists; manual DDL verification is required.

This is an upgrade correctness/performance hazard, not a destructive migration.

## 3. Schema and migration analysis

`ezypayment` creates four core tables:

- `ezypayment_payment_subscriptions`
- `ezypayment_payment_subscription_histories`
- `ezypayment_payment_plans`
- `ezypayment_payment_plan_histories`

Parent scan of exact 0.2.6 SQL found:

- no foreign keys;
- no unique constraints;
- additive indexes only;
- no destructive drops in 0.2.5/0.2.6;
- extensive status/type/entity linkage fields as varchar strings with no database-level vocabulary constraint.

Consequences:

- user/plan/order deletion can orphan subscription rows;
- application validation is the only integrity layer for entity types, statuses, subscription types, period units, and plan references;
- history tables preserve plan/subscription snapshots but cannot prevent deletion of the live plan/subscription rows they reference.

## 4. Route/auth/privacy surface

### 4.1 Web authenticated endpoints

The bank-transfer declaration controllers are authenticated and owner-scoped:

- `PUT /api/v1/sepay/orders/{orderId}/bank-transferred`
- `PUT /api/v1/pay2s/orders/{orderId}/bank-transferred`
- `PUT /api/v1/payfs/orders/{orderId}/bank-transferred`
- `POST /api/v1/paypal/orders/{orderId}/create`

These are buyer-side endpoints, not the provider webhook ingress. Provider verification enters ecommerce's `/payment/verify/{service}` path and dispatches to the provider SPI implementation.

The subscription APIs under `/api/v1/ezypayment` are authenticated. Detail reads validate `creatorUserId == userId`; history reads validate subscription ownership before pagination.

### 4.2 Public/published plan reads

`GET /api/v1/payment-plans` and `/{id}` are public-by-shape but filter to `PaymentPlanStatus.PUBLISHED`; unpublished plan details throw not-found. This is appropriate for sellable plan catalog exposure.

### 4.3 Checkout privacy defect

`GET /checkout/sepay`, `/checkout/pay2s`, `/checkout/payfs` are authenticated but do not validate order ownership. They load the order by id, require only `WAITING_FOR_PAYMENT`, then use the current signed-in user id in `PAYUser{userId}Order{orderId}` while generating QR for the attacker-supplied order id. The checksum parameter is passed through to the view but never validated.

The checksum therefore does not prevent:

- cross-user QR/payment-page access by numeric order id;
- amount manipulation in the QR display/content;
- fabricated checksum use on the checkout page.

Automatic confirmation still compares actual transferred amount with server-side order amount, so a one-dong QR does not automatically confirm a full order. The remaining risks are operational confusion, intentional wrong-order payment injection, social-engineering/manual-approval error, and privacy/integrity misuse. This is still a serious design defect because the visible checksum creates false assurance, but evidence does not yet show direct financial theft from this defect alone.

## 5. Provider trust boundaries

### 5.1 Shared boundary in ecommerce

Ecommerce owns callback routing and payable-state mutation. It asks the provider SPI to:

1. verify request parameters;
2. extract order id/amount;
3. verify result against order amount/provider-specific evidence.

Ecommerce then applies success/failure transitions if current order status is payable. It uses JVM-local per-order locking and exact amount comparison but no cross-node/database idempotency key. `paymentVerifiedCount` is a callback counter, not proof of exactly-once financial mutation.

### 5.2 SePay

`SepayPaymentService.verifyPaymentRequestParameters` requires:

```text
Authorization == "Apikey " + secretKey
```

using ordinary `String.equals`. It validates that transfer narration parses to an existing user and that `transferAmount` parses as decimal. It does not verify a payload signature, timestamp, nonce, or unique transaction id.

`extractPaymentOrder` trusts the parsed narration for user/order/cart correlation. It validates that the referenced user exists but does not validate that the user matches the order owner. Amount exact-match is later enforced against the order.

Parser correctness defect: when a custom payment-message prefix is configured, extraction still advances only three characters (`startIndex + 3`) regardless of the actual prefix length. A prefix longer or shorter than three characters can therefore corrupt parsing even though admin validation accepts any nonblank prefix.

### 5.3 Pay2S

Pay2S mirrors SePay with:

```text
Authorization == "Bearer " + secretKey
```

and reads the first transaction in the `transactions` list. It likewise has no payload signature or transaction id dedupe in the verification path.

### 5.4 Blank/misconfigured secret boundary

Ecommerce payment-service validation does not require a secret key, and activation performs no readiness validation. Therefore a SePay/Pay2S service can be activated with no effective secret. Runtime probes with blank configured secret rejected the tested `Apikey `, `Apikey`, `Bearer `, empty and absent header variants rather than failing open. This refutes the simple whitespace-only exploit hypothesis in the tested fixture. Blank-secret configuration remains unsafe operationally because it provides no meaningful shared-secret authentication and activation performs no readiness validation.

### 5.5 PayFS

PayFS is stronger:

- requires configured service and nonblank secret;
- compares `x-client-api-key` with configured client key;
- verifies `x-payfs-signature` as hex HMAC-SHA256 over `timestamp + "." + sortedTopLevelJson(payload)` using `MessageDigest.isEqual`.

Limits:

- timestamp is not freshness-checked;
- no unique transaction/event id is durably consumed;
- malformed signature encoding can produce errors rather than clean validation failures;
- canonicalization is artifact-specific and only sorts the top-level map before JSON serialization.

### 5.6 PayPal

PayPal verification captures the provider order server-to-server and validates the capture result:

- capture response id equals supplied PayPal order id;
- capture status is COMPLETED;
- purchase-unit `reference_id` equals local order id;
- first capture status is COMPLETED;
- capture amount exactly equals expected amount;
- capture currency maps to the local order currency.

This is structurally strong because callback parameters alone do not prove payment. However the flow captures money before local order state is mutated. There is no durable capture-pending state or provider-event idempotency key. A crash/local failure after capture can create money captured without a corresponding local paid order, and retries may fail because PayPal already captured the order.

Also, the verify path does not compare the supplied `paypalOrderId` with the `paypalOrderId` metadata stored by the authenticated create endpoint. Capture-result reference/amount/currency checks still constrain the capture to the local order id and amount.

### 5.7 VNPay

VNPay implements HMAC-SHA512 over sorted encoded fields, validates `vnp_TransactionStatus == "00"`, exact amount, and rejects repeat confirmation when `paymentVerifiedCount >= 1`. This is stronger provider-side verification than SePay/Pay2S. Residual verification needed: exact VNPay canonicalization compatibility, blank-secret activation behavior, and whether `paymentVerifiedCount` blocks only repeat mutation or also legitimate retry after local failure.

## 6. Subscription state machine and automation

### 6.1 Vocabulary

Exact enums:

- subscription statuses: `WAITING_FOR_PAYMENT`, `ACTIVATED`, `INACTIVATED`, `CANCELLED`, `EXPIRED`;
- actions: `CREATE`, `UPDATE`, `REQUEST_PAYMENT`, `RENEW`, `REJECT`, `CANCEL`, `EXPIRE`;
- plan statuses: `DRAFT`, `PUBLISHED`, `ARCHIVED`;
- subscription types: `RECURRING`, `LIFETIME`;
- auto-renew entity exists as vocabulary but is not evidence of automatic card charging.

### 6.2 Automation default-off

All three appenders lack `defaultStarted` overrides and therefore inherit the core false default:

- `ezypayment_process_payment_subscription_order`
- `ezypayment_expired_payment_subscription`
- `ezypayment_request_payment_subscription`

Consequences on fresh installs:

- PAID orders do not activate/renew subscriptions;
- ACTIVATED subscriptions do not transition to EXPIRED automatically;
- renewal payment requests/dunning notifications do not issue.

Runtime confirmed the settings rows are absent/false on a fresh install. Setting them was not observed to hot-start processing within about 70 seconds; after a container restart the appenders ran. Treat restart/longer polling as an operational uncertainty, not a proven invariant.

For the order-history appender, the inherited default page token is the latest existing order-history id. Artifact-level consequence: enabling it later intentionally skips historical PAID/REJECTED rows that existed before enablement; those payments do not retroactively activate/renew subscriptions.

### 6.3 Order-processing appender defects

`AdminProcessPaymentSubscriptionOrderAppender` consumes ecommerce order-history rows whose **history row status** is PAID or REJECTED. It then loads the current order and branches on the current order status:

```pseudo
if currentStatus == PAID -> accept/renew
else -> reject
```

This creates stale-event/current-state confusion:

- a PAID history row processed after the order is mutated to REJECTED/arbitrary text follows rejection logic;
- a REJECTED history row processed after resurrection to PAID follows renewal logic;
- arbitrary non-PAID ecommerce statuses are treated as rejection even when they are not legitimate REJECTED events.

`acceptPaymentOrder` extends expiry from the later of current expiry and now. It resets payment-request fields and writes actorless history (`by_admin_id=0`, `by_user_id=0`). It does not dedupe the same logical payment event. Multiple PAID events can extend expiry repeatedly.

Subscription correlation is also ambiguous. The fallback lookup joins order products to subscriptions only by `paymentProductId` and `creatorUserId`, with no plan match, no status preference, no uniqueness constraint and no deterministic ordering. Because duplicate subscriptions are permitted, a payment can activate/reject an arbitrary matching subscription. Similarly, plan lookup joins order products to plans only by `paymentProductId` with no uniqueness/status constraint; multiple plans sharing a payment product are ambiguous.

`rejectPaymentOrder` restores old expiry when present. If expiry is absent or already past, it marks the subscription CANCELLED. It too writes actorless history.

### 6.4 Expiry appender

`AdminExpiredPaymentSubscriptionAppender` scans ACTIVATED subscriptions whose expiry is due, sets EXPIRED, and writes actorless EXPIRE history. It uses a time/id page token. Its default token is “now”, but because the scan predicate is expiry time less than that token, runtime verification confirmed that a subscription already past expiry before enablement was still processed after the appender started. Do not treat expiry backfill as skipped; the order-history appender has the different skip-historical behavior described below.

### 6.5 Payment-request appender

`AdminRequestPaymentSubscriptionAppender` scans ACTIVATED/EXPIRED subscriptions by default, increments `paymentRequestCount`, creates or reuses a payment-request order, writes actorless REQUEST_PAYMENT history, and emits `ezypayment_send_subscription_payment_request_notification`.

Important details:

- it reuses an existing payable payment-request order and resets it to WAITING_FOR_PAYMENT; because ecommerce payable statuses include WAITING_FOR_CONFIRMATION/UNPAID/PAYMENT_ERROR, this can regress an order already awaiting merchant review back to waiting-payment;
- if the plan/product linkage is missing or the subscriber entity is not `ezy_users`, it still increments `paymentRequestCount` and writes REQUEST_PAYMENT history while creating no order — consuming retry budget without a payable request;
- it computes order totals server-side from product price and tax;
- history provenance incorrectly says `AdminExpiredPaymentSubscriptionAppender addDataRecord` even though the writer is the request-payment appender — copy/paste provenance pollution;
- local order/history/subscription/history writes are separate non-transactional calls;
- notification delivery depends on an event consumer outside this plugin's core guarantee.

## 7. CRUD validation and lifecycle integrity

Admin payment-plan validation requires nonblank subscription type/status. It validates period positivity only when `subscriptionType` exactly equals RECURRING, but it does not enforce enum membership for subscription type/period unit/status or validate payment product existence; runtime confirmed non-enum `USER`, unknown `FOREVER`, and bogus statuses persist. Admin subscription validation similarly does not validate entity type/entity existence or enum membership.

Admin create/update writes actor-attributed history correctly. In contrast:

- `DELETE /payment-plans/{id}` hard-deletes the plan row;
- no actor id is accepted for deletion;
- no history row is written;
- no usage guard checks subscriptions depending on the plan.

User subscription creation through `create-from-product` validates that the plan is PUBLISHED and that item binding matches the requested product when itemType is set. It does not validate payment-product purchasability/status/price and does not copy trial fields. It also has no duplicate-subscription guard.

## 8. Payment-required interceptor

`WebPaymentInterceptor` can require payment for configured API URI templates. It is enabled by default but the default explicit required-API set is empty. For protected requests it emits `validate_user_payment_required`; the default handler validates active subscription state when `use_default_payment_validator` is enabled.

This is a useful coarse monetization boundary but has limits:

- it is URI-template/string configuration dependent;
- unauthenticated users are rejected before payment validation;
- event overrides can replace validation behavior entirely;
- active subscription lookup has the 100-row limitation described above.

## 9. Corrections to older corpus claims

1. Older language suggesting SePay webhook checksum/signature strength must be narrowed: the `updatedAt`-salted checksum exists in generated checkout/declaration URLs, not in provider webhook verification. Provider verification for SePay/Pay2S is shared-secret header comparison.
2. Older language saying payment webhook idempotency is “genuinely well-built” must remain narrowed: per-order JVM locking and exact amount validation are useful, but there is no durable provider-event idempotency key or cross-node coordination.
3. Older language implying payment-subscription automation is merely present must include the operational fact that all automation is off by default and requires explicit operator enablement.
4. The `/api/v1/{sepay,pay2s,payfs}` endpoints are authenticated buyer declaration endpoints, not anonymous provider webhook ingress.

## 10. Runtime cross-check evidence (isolated sandbox)

Runtime lane: core 1.6.3, ecommerce 1.6.2, ezypayment 0.2.6, graphql 0.3.3, ezylogin 0.4.9. No real payment providers or credentials were contacted. Raw redacted evidence is preserved under `runtime-evidence-ezypayment-2026-12-10/lane-c/`; independent reports: [artifact/migration cross-check](ezypayment-02x-artifact-migration-crosscheck-2026-12-10.md) and [runtime/security cross-check](ezypayment-0.2.6-runtime-crosscheck-2026-12-10.md).

### 10.1 Runtime-confirmed high/medium behaviors and positive controls

1. **Strict key enforcement positive control:** missing/wrong/empty Authorization was rejected. With blank configured secret, the tested `Apikey `, `Apikey`, `Bearer `, empty and absent header variants all returned 400 rather than failing open.
2. **Correct keyed callback positive control:** `YMSUser2Order6` with correct amount 100000 moved order 6 to PAID/PAID, wrote actorless PAID history, stored metadata (`code`, `transferAmount`, `paymentVerifyCallIp`, user agent) and incremented `paymentVerifiedCount`.
3. **Wrong-amount destructive failure path:** valid-key wrong amount returned 400 `{amount:invalid}` and flipped order 7 to PAYMENT_ERROR/PAYMENT_ERROR with actorless history. Correct-amount retry later restored it to PAID, proving recovery but not removing the destructive intermediate state.
4. **Replay is not rejected:** identical callback returned success again and incremented `paymentVerifiedCount` from 1 to 2. No state corruption occurred because the order was no longer payable; this is benign only by downstream state accident, not provider-event idempotency.
5. **Memo prefix bypass:** with configured prefix `CUSTOM`, callbacks using `CUSTOMUser2Order8`, `TOMUser2Order8` and `CUser2Order8` all succeeded and order 8 became PAID. The parser only needs the user/order pattern in content.
6. **Arbitrary ecommerce statuses brick completion:** an order placed into `TOTALLY_BOGUS_STATUS` never transitioned on callback because it is not payable. This is a cross-plugin compounding consequence of ecommerce arbitrary status mutation.
7. **Appender default state:** all three ezypayment appenders were off on fresh install. Setting their started flags was not observed to hot-start them within about 70 seconds; after a container restart they ran within about one poll cycle. Do not overclaim this as a proven absolute restart requirement.
8. **Expiry backfill correction:** a subscription already past expiry before enablement was processed after restart and moved ACTIVATED→EXPIRED with actorless appender history. This refutes the earlier artifact inference that expiry-time backfill would be skipped.
9. **Broken payment-request linkage consumes budget:** in a zero-product fixture the request-payment appender incremented `paymentRequestCount` 0→1, wrote REQUEST_PAYMENT history, and pushed the next notification +3 days while `payment_request_order_id` remained 0. Runtime confirms the artifact defect that invalid linkage consumes retry budget without creating a payable order.
10. **Invalid admin master data:** plan creation accepted non-enum `subscriptionType=USER`, unknown `periodUnit=FOREVER`, and bogus `status=BOGUS`. Empty bodies were correctly rejected. Admin subscription creation accepted ACTIVATED with no expiry/period/started-at.
11. **Payment provenance gap:** `ecommerce_payment_histories` remained empty after real fake-keyed PAID callbacks. Provenance exists only in order data-meta plus the callback counter, so rail transaction reconciliation is impossible from the tested tables.
12. **Bare 500 boundary:** non-owner/anonymous bank-transferred probes, unknown-order callback, unconfigured PAYFS/VNPAY callback and anonymous checkout probe produced bare 500 responses in the sandbox rather than clean 401/403/404 responses.

### 10.2 Runtime positive controls

- wrong/missing checksum on bank-transferred endpoint returned 400 `{checksum:invalid}`;
- correct checksum moved the owner order to WAITING_FOR_CONFIRMATION;
- malformed amount/missing memo/provider-specific required fields returned validation errors without state damage;
- correct keyed correct-amount callback paid the order;
- correct retry recovered PAYMENT_ERROR to PAID.

### 10.3 Runtime-inconclusive/not-tested

- Checkout ownership/client-controlled amount/QR generation remains **artifact-only/inconclusive**. The lane's 404 responses are fully explained by the order no longer being WAITING_FOR_PAYMENT; they do not prove ownership validation.
- Duplicate-subscription correlation ambiguity was not fixture-tested.
- Renewal order reuse/regression was not fixture-tested because the zero-product fixture created no order.
- Pay2S/PayFS/PayPal deep provider paths were not fully exercised; only validation/reachability surfaces were probed.

## 11. Open questions and unverified items

- Broader blank-secret operational behavior beyond the tested header matrix; the simple whitespace-only exploit hypothesis was runtime-refuted in the sandbox fixture.
- PayFS malformed-signature error behavior and replay behavior.
- VNPay canonicalization against real provider examples and blank-secret behavior.
- PayPal capture-after-success/local-failure recovery behavior.
- Whether any runtime setting or reverse proxy blocks unauthenticated `/payment/verify/*` in front of provider verification.
- Concurrency behavior under parallel duplicate payment callbacks and parallel renewal appenders.
- Real 0.2.5-install→0.2.6-upgrade verification of missing index in migration history.
