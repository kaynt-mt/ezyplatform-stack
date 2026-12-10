# ezypayment

Payment services, plans, and subscriptions — with automatic bank-transfer detection machinery and renewal automation present, but with critical trust-boundary, default-off automation, checkout-integrity, and idempotency constraints that must be understood before production use.

- **Marketplace version on core 1.6.1:** `0.2.5` (web-plugin + admin-plugin), running against **ecommerce 1.6.0** on the verification sandbox.
- **Verification date:** 2026-11-30 · **Verification environment:** sandbox compose project (`ezyplatform-sandbox`), core 1.6.1, ezyarticle 1.5.8, ecommerce 1.6.0, ezylogin 0.4.8, ezymail 0.3.4, freestyle 0.3.0.
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime probing plus bytecode-level artifact inspection where behavior needed explanation.

> **Compatibility note:** the stack now pins ecommerce **`1.6.0`** in `scripts/plugin-versions.tsv` (moved up from 1.5.9 after the marketplace made 1.6.0 the latest for core 1.6.1). This deep-dive was verified against 1.6.0: ezypayment 0.2.5 installed, migrated, mounted, and exercised cleanly on ecommerce 1.6.0 with no incompatibility observed. The former pin-mismatch question (OQ-012) is resolved.

---

## Focused 0.2.6 deep dive — critical evidence update

**See [../research/ezypayment-deep-dive-2026-12-10.md](../research/ezypayment-deep-dive-2026-12-10.md) for the authoritative artifact/runtime matrix.** The following high-risk corrections supersede older optimistic reading wherever they conflict:

- 🫙 **Subscription automation is off by default.** The process-order, expiry, and payment-request appenders inherit the core false default. Fresh installs do not activate/renew subscriptions, expire subscriptions, or issue renewal requests until operators start all three appenders.
- 🫙 **Bank checkout pages do not validate checksum, order ownership, or amount server-side.** `/checkout/{sepay,pay2s,payfs}` render WAITING_FOR_PAYMENT orders by numeric id for any authenticated user and generate QR content using the client-supplied `amount`. The checksum is passed to the view but not checked there. Automatic confirmation still exact-compares the real transferred amount with the server-side order amount; the risk is payment injection/manual-review/operational confusion rather than proven automatic theft, but the checkout page itself is not an integrity boundary.
- 🫙 **SePay/Pay2S verification is bearer-key only.** Provider verification has no payload signature, nonce, timestamp, or durable transaction idempotency key. A strong unique secret still authenticates the caller, but replay/idempotency remains weak and ecommerce also allows payment services to be activated without a secret-key readiness check. Treat blank/weak secrets as unsafe even though the simple whitespace-only fail-open probe was runtime-refuted.
- 🫙 **Subscription order processing uses current order status while filtering historical PAID/REJECTED events.** Combined with ecommerce arbitrary statuses, this can renew/reject subscriptions for the wrong logical event. Repeated PAID events can cumulatively extend expiry because acceptance is not payment-event-idempotent.
- 🫙 **User subscription creation drops trial fields and permits duplicate WAITING rows.** `create-from-product` does not copy `trialPeriodUnit`/`trialPeriodValue` from the plan and has no existing-subscription guard.
- 🫙 **Payment-plan delete is hard delete without usage guard or history.** Subscriptions can retain dangling plan references.
- 🫙 **PayPal is server-to-server strong but non-atomic.** It validates capture results against PayPal, but captures external money before local state mutation without a durable capture-pending/idempotency record.
- 🫙 **PayFS uses real HMAC-SHA256**, but no timestamp freshness or durable webhook event idempotency is visible.
- ✅ **0.2.6 fixes the real latest-only active-subscription bug**, but the supporting composite index is skipped on installs that already ran the same-name 0.2.5 migration file.

Runtime cross-check on isolated sandbox added these decisive corrections:

- ✅ **Blank-secret fail-open was not reproduced.** Tested blank-secret `Apikey `/`Apikey`/`Bearer `/empty/absent variants all returned 400. This refutes the simple whitespace-only exploit hypothesis, but blank secrets remain unsafe and unsupported.
- ✅ **Wrong amount is destructive.** A keyed wrong-amount SePay callback returned `amount invalid` and flipped the order to PAYMENT_ERROR; a correct retry could recover it.
- ✅ **Memo prefix is decorative.** With prefix `CUSTOM`, even `TOMUser2Order8` and `CUser2Order8` paid the order. The only effective extraction requirement is the `User<id>Order<id>` pattern in content.
- ✅ **Replay is not rejected.** Repeated callbacks increment `paymentVerifiedCount`; no duplicate mutation occurred only because the order had left payable state.
- ✅ **Appender automation is really off by default**; enabling flags was not observed to hot-start within ~70 seconds, while restart caused execution. Expired-subscription backfill did occur after startup, correcting the older skip hypothesis.
- ✅ **Payment provenance is weak:** `ecommerce_payment_histories` stayed empty after PAID callbacks; reconciliation evidence exists only in order data-meta/callback counters.

## December 2026 release delta — `0.2.6` (mixed: 🫙 artifact-only + partial ✅ runtime)

Marketplace latest is now `0.2.6`; the verified deep-dive below remains the `0.2.5` baseline. Bytecode and release notes agree on the intended correctness fix: subscription access checks and `/subscriptions/latest` now consider any activated, unexpired subscription rather than allowing a newer expired/pending row to shadow an older active one. Repository/service methods were added for status-filtered lookups, and a composite index `(creator_user_id,status,id)` exists in fresh-install SQL.

Upgrade caution: the index was appended to the existing `alter_tables_indexes.sql` migration file. Under the corpus migration rule (released files run once by filename), upgraded databases may never receive it. This affects performance, not correctness. Runtime verification still needs multi-row subscription fixtures.

Runtime cockpit evidence on 2026-12-10: the existing SePay manual-transfer path still works after `0.2.6` (create payment URL → buyer bank-transferred declaration → admin PAID approval). Two operational requirements/risks were verified: the checkout page returns a generic “Not found” until the ecommerce bank, shop bank account, and SePay `bankId` are configured; and saving SePay settings invalidates checksums for pending payment pages/URLs until a new payment URL is created. The subscription-selection fix remains artifact-only. See [../research/runtime-cockpit-release-verification-2026-12-10.md](../research/runtime-cockpit-release-verification-2026-12-10.md).

---

## Feature inventory

Status markers: ✅ dev-verified with evidence · 🫙 artifact-only (bytecode/class evidence, not executed end-to-end) · ❌ confirmed absent · ❓ unknown (in open-questions.md)

### Payment providers

| Feature | Status | Evidence |
|---|---|---|
| Provider support: **Pay2S, PayFS, SePay, PayPal, VNPay** | ✅ | `handlingService` select in `/ecommerce/payment-services/add` renders exactly these 5 options; `PaymentServiceCodes` class constants: `PAY2S, PAYFS, PAYPAL, SEPAY, VNPAY` |
| SePay checkout page `/checkout/sepay` | ✅ | route registered in web-server.log. **0.2.6 correction:** order ownership and checksum are not validated by the checkout controller; `amount` is client-controlled QR input |
| Pay2S / PayFS / PayPal checkout pages | ✅ | routes registered: `/checkout/pay2s`, `/checkout/payfs`, `/checkout/paypal` |
| **Automatic bank-transfer detection (SePay)** | 🫙 strong artifact evidence + partial runtime | `SepayPaymentService` implements the `PaymentService` SPI with `PaymentInformationExtractor.extractFromMessage` — parses bank-transfer **notification messages** to extract user/order references (`PaymentInformationModel.getUserId/getUsername/getOrderId/getShoppingCartId`), resolves the order, builds `PaymentOrderModel`, returns `PaymentVerifyStatus.SUCCESS`. String constants show it reads `content`/`transferAmount` parameters and authenticates the caller only with `Authorization: Apikey <key>`; there is no payload signature/nonce/timestamp in provider verification |
| **Automatic bank-transfer detection (Pay2S)** | ✅ doc-confirmed + artifact | official doc `05-tich-hop-pay2s` (mirrored) confirms the same webhook shape end-to-end: in Pay2S admin you create a webhook on the "nhận tiền" (money-in) event pointing at `https://<domain>/payment/verify/PAY2S`, copy the webhook secret key into the ezypayment service config (`Secret key` field) + a self-generated `Client key`. Same configuration-only pattern as SePay. Artifact additionally references a `transactions` field and `Bearer` authorization |
| **Automatic bank-transfer detection (PayFS)** | ✅ doc-confirmed | official doc `06-tich-hop-payfs` (mirrored) confirms identical architecture: PayFS webhook on the **Nhận tiền** event → `https://<domain>/payment/verify/PAYFS`, API key + secret shown once at webhook creation. PayFS positions itself as a bank-balance-listening platform (biến động số dư) — the detection event is the bank-statement change, same as SePay/Pay2S |
| Provider webhook ingress `/payment/verify/{paymentServiceCode}` | ✅ | GET/POST routes registered in web-server.log. **Anonymous-accessible** (no 401 without token). Probe: `GET /payment/verify/sepay` → `400 {"code":"required","apiKey":"incorrect","transferAmount":"required"}`; POST with form params → `{"code":"invalid","apiKey":"incorrect"}` — validation active, apiKey compared against configured service key. **0.2.6 correction:** this is shared-secret-header validation only, not payload signing |
| Payment callback `/payment/callback/{paymentServiceCode}` | ✅ | route registered; anonymous probe → `401 {"token":"invalid"}` — user-session-bound (buyer redirect-back), distinct from the provider-facing verify endpoint |
| Full payment verification pipeline | 🫙 | `WebPaymentCallbackController` (ecommerce) implements: secret-key verification of caller → `PaymentService.verifyPaymentRequestParameters` → `extractPaymentOrder` → amount check (`paymentOrder.amount` vs `order.totalAmountMoney`) → currency check (`validatePaymentServiceCurrencyId`) → `verifyPaymentResult` → on success `orderService.approveOrder` + fires `OrderActionEvent(APPROVED)`; on failure `rejectOrder` + `OrderActionEvent(REJECTED)`. Metadata persisted via `saveDataMetaTextValueUniqueKeys`; `paymentVerifyCallIp` and `paymentVerifiedCount` tracked. **Correction:** these are not durable provider-event idempotency guarantees |
| Manual bank-transfer confirmation `PUT /api/v1/{sepay,pay2s,payfs}/orders/{orderId}/bank-transferred` | ✅ | **user-authenticated** (older 0.2.5 probe: anonymous → `401 {"token":"invalid"}`; 0.2.6 runtime sandbox produced bare 500s for non-owner/anonymous negative cases); validates the order belongs to the calling user (`validateUserOrder`; older probe order 999 → `404 {"order":"notFound"}`, while 0.2.6 unknown-order callback produced bare 500); requires order status `WAITING_FOR_PAYMENT` else `updateNotWaitingForPaymentOrder`; requires checksum `SHA256(orderId + secretKey + clientKey + serviceUpdatedAt)` matching `?checksum=`; requires payment service status `ACTIVATED`; effect: `updateOrderStatusToWaitingForConfirm` — i.e. **buyer-side "I have transferred" declaration moving the order to merchant-review**, NOT automatic confirmation |

### The bank-transferred flow — the answer to OQ-001/OQ-002

**Both mechanisms exist and serve different purposes:**

1. **Automatic detection (provider webhook → verify pipeline).** The intended automatic flow: the merchant configures a payment service (admin → `/ecommerce/payment-services/add`, selects PAY2S/SEPAY, enters `serviceUrl`, `serviceApiUrl`, `clientKey`, `secretKey`); the provider pushes transfer notifications to `/payment/verify/{code}` with its API key; `SepayPaymentService`/`Pay2sPaymentService` parse the transfer message content, match it to a user/order via `PaymentInformationExtractor`, verify amount+currency, and the pipeline approves the order and fires `OrderActionEvent(APPROVED)`. Evidence strength: complete bytecode-level implementation plus runtime-verified endpoint validation behavior. **Not yet verified end-to-end**: a live webhook from a real SePay/Pay2S sandbox account (needs provider credentials — OQ-002 partially open, see below).

2. **Manual ops confirmation (buyer declares, ops reviews).** The `bank-transferred` endpoint is for the **buyer** (user-authenticated, owns the order) to declare "I have transferred the money". It moves the order `WAITING_FOR_PAYMENT` → `WAITING_FOR_CONFIRM` — a merchant-review state, not completion. The checksum proves at most that the caller saw a correctly generated payment URL for the order; it does not prove a bank transfer, and the checkout page itself does not validate the checksum. This is the fallback path for when automatic detection misses a transfer.

**What this means for integration estimates:** the automatic detection machinery is **already built** — the work is configuration (merchant service account, API keys, message-format verification against the real provider) plus reconciliation hardening, not greenfield SPI implementation. The remaining genuinely open question is end-to-end format compatibility with live SePay/Pay2S message payloads.

### Subscription and renewal automation — the answer to OQ-003

| Feature | Status | Evidence |
|---|---|---|
| Payment plans CRUD + activate/deactivate/copy/set-as-default/display-order | ✅ | admin routes registered; `GET /ezypayment/api/v1/payment-plans` → `200 {"items":[],...}` |
| Subscriptions CRUD | ✅ | admin + web routes registered; web lane `GET /api/v1/ezypayment/subscriptions` + `/active` + `/latest` + `/{id}`, `POST /subscriptions/create-from-product` |
| **Renewal machinery exists: 3 background appenders** | ✅ | `GET /api/v1/settings/data-appenders` lists `ezypayment_process_payment_subscription_order`, `ezypayment_expired_payment_subscription`, `ezypayment_request_payment_subscription` — all `runnable: true` |
| **Appenders are STOPPED by default** | ✅ | fresh install: all three `"started": false` — renewal automation **does not run out of the box** |
| Appenders can be started via API; state persists | ✅ | `PUT /api/v1/settings/data-appenders/{name}/start` → `204`, then `"started": true`; settings rows `ezypayment_*_appender_started = true` written to `ezy_settings` — **survives restarts** |
| Subscription lifecycle automation logic | 🫙 | `AdminProcessPaymentSubscriptionOrderAppender`: on order PAID → finds/creates subscription from the order's payment plan, sets `status=ACTIVATED`, `startedAt`, computes `expiryAt` from `periodUnit+periodValue`, sets `lastPaymentOrderId`, schedules `nextPaymentNotificationTime` using `getDaysToNotifyBeforeSubscriptionExpiration`, writes history `RENEW`. On REJECTED → subscription `CANCELLED` + history `REJECT` |
| Expiry automation | 🫙 | `AdminExpiredPaymentSubscriptionAppender`: scans `findByStatusInAndExpiryAtLte...` for ACTIVATED subscriptions past `expiryAt` → sets `EXPIRED` + history `EXPIRE` |
| Renewal payment-request automation | 🫙 | `AdminRequestPaymentSubscriptionAppender`: creates or reuses a payment-request order for due subscriptions (`reuseOrCreatePaymentOrder` — reuses existing unpaid request order rather than duplicating), computes price via `getProductPriceValue` + tax via `getTaxPercentByProductIdOrZero`, increments `paymentRequestCount`, schedules next notification per `getSubscriptionPaymentRequestPeriodInDays`, fires admin event `ezypayment_send_subscription_payment_request_notification` |
| Trial periods | 🫙 | `trialPeriodUnit/trialPeriodValue` columns on plans+subscriptions, copied at subscription creation |
| Auto-renew flag | 🫙 | `auto_renew` on plans+subscriptions; `PaymentAutoRenew` entity exists in sdk. **The automation is request-based, not charge-based**: the appender creates a payment *request order* and notifies the user — the user still pays manually per cycle. There is no stored-credential auto-charge. Design implication: "auto-renew" here means "automatically generate the renewal payment request", not "automatically collect money" |

### What ezypayment does NOT do

| Gap | Evidence |
|---|---|
| No stored-card / auto-charge renewal | appender logic creates payment *requests*; no credential storage or provider charge calls in any scanned class |
| No refund machinery | no refund classes/endpoints in scanned inventories |
| No provider reconciliation reports | no reconciliation classes; metadata storage is per-transaction, not statement-level |
| PayPal capture flow exists but unverified | `POST /api/v1/paypal/orders/{orderId}/create` registered; not exercised (needs PayPal sandbox credentials) |
| VNPay listed as a provider code but no dedicated service implementation in scanned classes | `PaymentServiceCodes.VNPAY` + `WebVnPayPaymentService`/`VnPayPaymentService` classes exist; depth unverified |

## Entity model

Extracted from `information_schema` on the sandbox MySQL (migrations confirmed applied in `ezy_run_script_histories`: `scripts.sql`, `alter_tables_1.sql`, `alter_tables_indexes.sql`).

**`ezypayment_payment_plans`** — the sellable plan definition:
`id` PK · `item_type`/`item_id` (polymorphic attach target) · `plan_type` · `category_name` · `subscription_type` · `payment_product_id` (links to the ecommerce product that represents this plan in checkout) · `period_unit`/`period_value` · `trial_period_unit`/`trial_period_value` · `auto_renew` · `creator_admin_id`/`creator_user_id` · `display_order` · `status` · timestamps. Indexed on item_type, plan_type, category_name, subscription_type, payment_product_id, period_unit, status.

**`ezypayment_payment_subscriptions`** — a user's subscription instance:
`id` PK · `from_entity_type`/`from_entity_id` (who subscribed — polymorphic, in practice the user) · `to_item_type`/`to_item_id`/`to_plan_id` (what they subscribed to) · `subscription_type` · `payment_product_id` · `last_payment_order_id` · `payment_request_order_id` (the current open renewal request) · `payment_request_count` · `currency_id` · period+trial fields copied from plan · `auto_renew` · `creator_user_id` · `status` · **lifecycle timestamps: `started_at`, `last_renewed_at`, `old_expiry_at`, `expiry_at`, `canceled_at`** · **notification scheduling: `last_payment_notification_time`, `next_payment_notification_time`**.

**`ezypayment_payment_plan_histories`** / **`ezypayment_payment_subscription_histories`** — full audit trails. Subscription history carries `payment_subscription_action` (`RENEW`/`REJECT`/`EXPIRE`/`REQUEST_PAYMENT` per the appender logic), from/to entity references, order references, and the same lifecycle timestamps — sufficient for complete state reconstruction.

**Cross-plugin relationships (logical, not FK-enforced):** `payment_product_id` → ecommerce products; `last_payment_order_id`/`payment_request_order_id` → ecommerce orders; `from_entity_id` → `ezy_users`. No foreign keys declared — standard for this platform (polymorphic soft references).

## Integration surfaces

### Admin APIs (all mounted under `/ezypayment/api/v1/` — NOT `/api/v1/`)

> ⚠️ **Mount-prefix correction:** artifact annotations show `/api/v1/...` but the runtime mounts the admin plugin's APIs under the plugin prefix `/ezypayment/api/v1/...` (verified: `/api/v1/payment-plans` → HTML error page; `/ezypayment/api/v1/payment-plans` → JSON 200). The ecommerce plugin's own payment-service admin APIs mount at `/ecommerce/api/v1/payment-services`. The integration-surfaces.md table must be read with this correction.

| Endpoint | Verified behavior |
|---|---|
| `GET /ezypayment/api/v1/payment-plans` (+`/search`, `/suggest`, `/{id}/histories`) | 200 JSON, pagination via `pageToken` |
| `POST /ezypayment/api/v1/payment-plans/add` · `PUT /{id}` · `DELETE /{id}` · `PUT /{id}/activate` `/deactivate` `/set-as-default` `/display-order` · `POST /{id}/make-a-copy` | routes registered; full plan lifecycle management |
| `GET/POST/PUT /ezypayment/api/v1/payment-subscriptions` + `/add` + `/{id}` + `/{id}/histories` | 200 JSON on list |
| `PUT /ezypayment/api/v1/settings` | settings update (keys include notification-days and request-period — see below) |
| `GET /ecommerce/api/v1/payment-services` · `POST /add` · `PUT /{code}` · `PUT /{code}/activate` `/deactivate` | payment service configuration CRUD (lives in ecommerce, not ezypayment) |
| `POST /ecommerce/api/v1/orders/{orderId}/generate-payment-qr-code` · `POST /ecommerce/api/v1/orders/{id}/send-payment-request-notification` | order-level payment utilities |

### Web APIs (mounted at `/api/v1/` — no plugin prefix on the web lane)

| Endpoint | Verified behavior |
|---|---|
| `PUT /api/v1/{sepay,pay2s,payfs}/orders/{orderId}/bank-transferred` | user-auth required (401 anonymous); owner-validated; checksum-verified; WAITING_FOR_PAYMENT → WAITING_FOR_CONFIRM |
| `POST /api/v1/paypal/orders/{orderId}/create` | registered; unverified |
| `GET /api/v1/payment-plans` · `GET /api/v1/payment-plans/{id}` | 200 JSON anonymous — plan catalog is public |
| `GET /api/v1/ezypayment/subscriptions` `·/active` `·/latest` `·/{id}` `·/{id}/histories` · `POST .../create-from-product` | registered; user-auth expected |
| `GET /checkout/{sepay,pay2s,payfs,paypal}` | checkout pages (order-bound) |
| **`GET/POST /payment/verify/{paymentServiceCode}`** | **provider webhook ingress — anonymous-accessible, validated by provider apiKey**. Param validation active (`code`, `transferAmount` required for SePay shape) |
| `GET /payment/callback/{paymentServiceCode}` | buyer redirect-back; user-session-bound (401 anonymous) |
| `GET /ezypayment/payment-required` | payment-required interstitial page |

### Events

| Direction | Event | Evidence |
|---|---|---|
| Consumed | order status transitions (PAID/REJECTED) via `AdminAbstractOrderHistoryAppender` subclassing | 🫙 `AdminProcessPaymentSubscriptionOrderAppender extends AdminAbstractOrderHistoryAppender`, processes order histories with `PROCESSED_STATUSES` |
| Published | `OrderActionEvent(APPROVED/REJECTED)` from the payment verify pipeline | 🫙 `WebPaymentCallbackController` fires via `WebEventHandlerManager.handleEvent` |
| Published | `ezypayment_send_subscription_payment_request_notification` admin event (renewal payment-request notification) | 🫙 fired by `AdminRequestPaymentSubscriptionAppender`; a corresponding fetcher class `AdminSendSubscriptionPaymentRequestNotificationEventSchemaFetcher` exists |

### Settings keys

- `ezypayment_{process_payment_subscription_order,expired_payment_subscription,request_payment_subscription}_appender_started` — BOOLEAN, persisted appender state ✅
- `ezypayment_*_appender_page_token` — appender pagination checkpoints ✅
- Configurable via `AdminEzyPaymentSettingService`: `getDaysToNotifyBeforeSubscriptionExpiration`, `getSubscriptionPaymentRequestPeriodInDays` 🫙
- Payment-service-level secrets: `clientKey`/`secretKey` stored in `ecommerce_payment_service_settings` ✅ (table exists; the checkout checksum derives from `clientKey + updatedAt`)

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Depends on ecommerce** | orders, payment-service settings, products, currencies, tax — ezypayment is a layer over ecommerce's payment SPI, not a standalone system |
| **Depends on ezylogin (soft)** | web-user authentication for subscriptions/bank-transferred |
| **Provides to other plugins** | subscription state queryable via web/admin APIs; `OrderActionEvent` chain means any plugin can react to payment approval; payment-required interstitial pattern (`WebPaymentInterceptor`, `WebDefaultValidateUserPaymentRequiredEventHandler` — artifact) lets other plugins gate features behind payment |
| **ezyoa integration hook** | ezyoa ships payment-confirmation-notification event handlers (see ezyoa deep-dive when written) — the OrderActionEvent chain is the connection point |

## Execution-validated end-to-end recipe (verified live 2026-11-30, full subscription lifecycle)

A blind executor set up a complete subscription-SaaS purchase-and-renewal cycle on the sandbox.
This is the corrected recipe it converged on — including the traps the docs previously got wrong
or omitted. **Each correction below was hit as a real failure before being solved.**

### The corrected setup sequence

```
1. Create a shop first — products fail {"shopId":"invalid"} until one exists:
   POST /ecommerce/api/v1/shops/add {"shopName":"...","shopStatus":"ACTIVATED"} → 200 {"addedId":N}
2. Activate a currency — orders fail {"currencyId":"invalid"} until one is ACTIVATED
   (all seeded currencies start INACTIVATED):
   PUT /ecommerce/api/v1/currencies/6/activate  +  PUT /ecommerce/api/v1/currencies/6/set-as-default
3. Create the product:
   POST /ecommerce/api/v1/products/add {productName, productCode, productType, price, currencyId, shopId, status:PUBLISHED} → {"addedId":N}
4. Create the payment plan. REAL schema (no name/price/currency — price lives on the product):
   POST /ezypayment/api/v1/payment-plans/add
   {"itemType":"ecommerce_products","itemId":<productId>,"planType":"default","categoryName":"saas",
    "subscriptionType":"RECURRING","paymentProductId":<productId>,"periodUnit":"MONTH","periodValue":1,
    "autoRenew":"YES","status":"PUBLISHED"} → {"createdId":N}
5. Configure the payment service — the provider codes are BUILT-IN SINGLETONS, you configure via PUT
   (POST /add returns misleading {"code":"duplicated"} even though nothing exists yet):
   PUT /ecommerce/api/v1/payment-services/SEPAY {clientKey, secretKey, handlingService:"SEPAY", currencyId, status:"ACTIVATED"}
   PUT /ecommerce/api/v1/payment-services/SEPAY/activate
6. Buyer: POST /api/v1/ezypayment/subscriptions/create-from-product {productId, planId} → {"subscriptionId":N}
   then checkout + order create, then the webhook flips the order PAID and the appender auto-activates/renews.
```

### Corrections to prior documentation (each verified by a real failure)

- **Plan payload has NO name/price/currency.** Earlier examples in this corpus showed
  `{"name","price","currency"}` — those fields do not exist on `AdminSavePaymentPlanRequest`. Price
  lives on the linked ecommerce product; `paymentProductId` is the linkage.
- **`itemType` must be the literal table name `ecommerce_products`** for a product plan — not
  `"product"`. Passing `product` later fails at subscribe time with `{"productId":"invalid"}`.
- **Payment-service provider codes are built-in singletons.** `POST /add` with code `SEPAY` returns
  `{"code":"duplicated"}` even when the table is empty — you do not create them, you `PUT
  /ecommerce/api/v1/payment-services/{CODE}` to configure the auto-materialized row, then `/activate`.
- **The secretKey is not stored on the service row** — it lands in `ezy_settings` as
  `ecommerce_payment_service_{CODE}_secret_key`.
- **Currency must be ACTIVATED before any order** — all seeded currencies start INACTIVATED.
- **A shop must exist before products** — `{"shopId":"invalid"}` otherwise.
- **The webhook memo format is whitespace-sensitive:** `PAYUser{userId}Order{orderId}` exactly —
  `PAY User 1 Order 1` fails `{"code":"invalid"}` while `PAYUser1Order1` succeeds.

### Renewal automation verified working (not just present)

The renewal machinery was exercised end-to-end: webhook PAID → process-subscription-order appender
activated the subscription and wrote a RENEW history within ~1s. The request-payment appender
autonomously generated a renewal order, and a second webhook payment renewed again, extending
`expiry_at` by exactly one month per cycle. Webhook validation confirmed in that sandbox fixture: wrong amount →
`400 {"amount":"invalid"}`, unknown order → `404 {"order":"notFound"}`, and the immediate duplicate did not renew again in that fixture. **Do not generalize this to durable webhook idempotency:** there is no provider-event idempotency key, and repeated PAID history events can extend expiry cumulatively. The appenders are off-by-default on a fresh install — start all
three (`process_payment_subscription_order`, `expired_payment_subscription`,
`request_payment_subscription`) via `PUT /api/v1/settings/data-appenders/{name}/start`.

> **Note on how this was verified:** the renewal-request appender was triggered by advancing
> `next_payment_notification_time` into the past in the DB rather than waiting days — a legitimate
> simulation of time passage. The webhook was simulated against the live `/payment/verify/sepay`
> endpoint with a sandbox-configured clientKey/secretKey, so endpoint validation and the full
> pipeline are proven, but byte-level compatibility with a real provider's payload still needs
> real credentials (OQ-002 residual).

### Renewal internals — bytecode-verified detail (2026-12-03, OQ-97)

Deep `javap -p -c` of `ezypayment-admin-plugin-0.2.5` (report `core-dive/w-oq97-90/REPORT.md`) confirms
and sharpens the live-verified behavior above:

- **Renewal period STACKS** — `acceptPaymentOrder` computes new expiry as `PeriodUnit.nextTimeOf(max(expiryAt, now), periodValue)`: if the subscription is still active the new period **adds onto the remaining time**; if it already lapsed the period restarts from now. So early renewal never loses paid time — correct dunning design.
- **EXPIRED is re-dunned by default** — the request appender's allowed-statuses default is `{ACTIVATED, EXPIRED}` (`EzyPaymentConstants`), so an expired subscription keeps receiving payment requests (up to the 3× / 3-day default) and can still be re-activated by a late payment. Renewal is a grace-period dunning loop, not a hard cut-off.
- **REJECTED cancels only when no paid time remains** — `rejectPaymentOrder` only sets `CANCELLED` if `expiryAt` is null/past; otherwise it restores the pre-attempt expiry. A rejected renewal doesn't destroy remaining paid time.
- **The order-reuse logic** (`reuseOrCreatePaymentOrder`) extends an existing still-payable request order (resets it to `WAITING_FOR_PAYMENT`, pushes due/expiry forward) rather than minting duplicates — matches the live-verified idempotency.
- **Cosmetic copy-paste bug:** the REQUEST_PAYMENT history row's `method_call` string wrongly says `AdminExpiredPaymentSubscriptionAppender` (wrong class name — no behavioral impact).
- **No auto-charge confirmed at bytecode level** — zero references to stored tokens/mandates/off-session charges in any of the three appenders. True unattended recurring billing is absent in 0.2.5; to build it, the natural seam is replacing/complementing the request appender to charge a stored credential then mark the order PAID (step 2 completes the renewal unchanged).

## Known gaps + open questions

- **Payment audit-trail gap (found by adversarial red-team, 2026-11-30):** orders flipped to PAID through the webhook pipeline write **zero rows to `ecommerce_payment_histories`** and carry **`payment_service_code=UNKNOWN`** on the order row. So an order can be PAID with no transaction audit trail and no attribution to the payment service that processed it. This was true even for the correctly-configured SEPAY pipeline. Whether this is a simulated-webhook artifact or a genuine platform gap needs a real provider payload to disambiguate — treat order status alone as insufficient evidence of a complete payment trail; verify the history tables.
- **OQ-002 (partially open):** automatic detection is bytecode-verified and endpoint-validation-verified, and the full webhook → PAID → activation → renewal pipeline is now execution-verified against a simulated webhook on the live endpoint (2026-11-30). What remains specifically unknown: whether a REAL provider's payload (real SePay/Pay2S sandbox) byte-matches the `content`/`transferAmount`/`Authorization: Apikey` shape — needs provider credentials.
- **OQ-012 (resolved):** the stack pin has been moved to ecommerce 1.6.0 (marketplace latest); no incompatibility was observed in this verification, so the pin mismatch is gone.
- Renewal appenders off-by-default is now documented behavior, but *why* (deliberate ops opt-in vs oversight) is a maintainer question — folded into OQ-003's resolution note.
- PayPal capture flow, VNPay depth, PayFS specifics: unverified, low priority (Pay2S/SePay cover the Vietnam use-cases).

## Evidence log — 2026-11-30

All actions on the `ezyplatform-sandbox` compose project (admin :19090, web :18080), core 1.6.1.

1. Installed ezypayment 0.2.5 + ezylogin 0.4.8 + freestyle 0.3.0 via `install-plugins.py` (marketplace downloads verified by signature); ecommerce 1.6.0 + ezymail 0.3.4 installed via container CLI after the installer's pin check correctly detected the marketplace version change (expected 1.5.9, got 1.6.0).
2. Activation via `cli.sh` activate commands, restart, admin+web 200.
3. Migrations verified: 4 ezypayment tables present; `ezy_run_script_histories` shows all three ezypayment scripts + full ecommerce/ezylogin migration chains.
4. Admin token obtained via `POST /api/v1/admins/me/access-token/fetch` with password confirmation (status 200, token len 128).
5. Mount-prefix discovery: `/api/v1/payment-plans` → HTML error; `/ezypayment/api/v1/payment-plans` → `200 {"items":[],"pageToken":...}`.
6. Web user registered via `/ezylogin/api/v1/register` (activation required; activated directly in DB — sandbox-only shortcut); real token extracted from `ezy_user_access_tokens` (response tokens are masked).
7. `PUT /api/v1/sepay/orders/999/bank-transferred` anonymous → `401 {"token":"invalid"}`; with user token → `404 {"order":"notFound"}`.
8. `GET /payment/verify/sepay` anonymous → `400 {"code":"required","apiKey":"incorrect","transferAmount":"required"}`; POST with params → `{"code":"invalid","apiKey":"incorrect"}`.
9. `GET /payment/callback/sepay` anonymous → `401 {"token":"invalid"}`.
10. `GET /api/v1/settings/data-appenders` → three ezypayment appenders all `started:false, runnable:true`; started each via PUT → `204`; re-query shows `started:true`; `ezy_settings` rows confirm persistence.
11. Bytecode inspection (constant-pool analysis) of: `WebApiEzyPaymentSePayController`, `WebApiEzyPaymentPay2sController`, `WebPaymentCallbackController` (ecommerce 1.6.0), `SepayPaymentService`, `Pay2sPaymentService`, `AdminProcessPaymentSubscriptionOrderAppender`, `AdminExpiredPaymentSubscriptionAppender`, `AdminRequestPaymentSubscriptionAppender`, `PaymentServiceCodes` — all findings labeled 🫙 above derive from this.
12. `/ecommerce/payment-services/add` form inspection: `handlingService` options exactly PAY2S/PAYFS/PAYPAL/SEPAY/VNPAY; fields `code,name,version,priority,serviceUrl,serviceApiUrl,callbackUrl,clientKey,secretKey,bankId,currencyId,status` (statuses ACTIVATED/LISTENING/ARCHIVED/INACTIVATED — note **LISTENING** status, consistent with webhook-receiving services).

[Back to the plugin index](README.md)
