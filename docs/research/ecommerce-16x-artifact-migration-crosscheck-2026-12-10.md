# ecommerce 1.6.0/1.6.1/1.6.2 — artifact, migration and pipeline cross-check (2026-12-10)

Independent lane report. Byte-level comparison of the three versioned marketplace artifacts plus SQL-migration, order/payment/inventory architecture, route/auth surface and integration-boundary analysis for ecommerce (the commerce kernel every downstream plugin builds on). Engineering evidence review, not legal advice.

> **Parent integration corrections (2026-12-10):** this independent lane report is preserved as evidence input, but four lane statements are corrected/superseded here rather than treated as publishable truth: (1) row S1's client-total-tampering claim is artifact-refuted for the normal 1.6.2 cart checkout path because `SaveOrderRequest` computes totals server-side from validated line price/quantity; residual pricing defects are in quick-order and policy/rounding edges; (2) the payment-secret claim must distinguish plaintext `client_key` from the separate encrypted password-setting storage used for `secretKey`; (3) only product-quantity and warehouse-operation appenders lost explicit true overrides in 1.6.1 — expiry was already default-off in 1.6.0; (4) parent analysis resolved the affiliate-quota OR defect exactly, so S10 is not unresolved. Inline corrections below mark these spots.


## 0. Artifact identity

| Version | Zip SHA256 | Size (bytes) |
|---|---|---|
| 1.6.0 | `944e93e20a03687f0b69078c8309b93a1c83c5a9223876474913121a3adedd0c` | 10,992,649 |
| 1.6.1 | `a68ff9d4e6b40041484e8f28502af1d5e3b2cd724aa15267b975c8b11a08b85f` | 11,018,136 |
| 1.6.2 | `2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d` | 11,025,534 |

The 1.6.2 zip freshly downloaded from the versioned marketplace URL is byte-identical (same SHA256) to the artifact used in prior lane analysis — chain of custody confirmed. All three versions are currently downloadable at `/api/v1/released-projects/ecommerce/{version}/download`. Modules per version: admin-plugin + web-plugin + socket-plugin + shared sdk (the socket plugin is a single-class stub in all versions). Top-level class counts: 1.6.0 → admin 863 / sdk 1303 / web 543 / socket 1; 1.6.1 → 864/1305/544/1; 1.6.2 → 865/1307/545/1.

## 1. Exact version deltas (byte-level, inner classes included)

### 1.6.0 → 1.6.1 — the inventory-management release

Added: `InventoryManager` (sdk) + `AdminInventoryManager` + `WebInventoryManager` + `AdjustProductQuantityModel` (+builder). Nothing removed. Changed: exactly 10 admin + 10 sdk + 8 web classes, all in the inventory/orders/pricing cluster — `OrderService`, `OrderValidator`(+admin/web variants), `OrderAction`, `ProductService`/`ProductPriceService`/`ProductSizeColorQuantityService`/`ShopWarehouseProductService` (+web variants), checkout controllers (`WebApiCheckoutController`, `WebCheckoutController`), the three quantity/expiry appenders (`AdminExpiredOrderAppender`, `AdminProductQuantityChangeFromOrderAppender`, `AdminWarehouseProductQuantityFromOperationHistoryAppender`), converters. Everything else byte-identical.

### 1.6.1 → 1.6.2 — the notification/content-template release

Added: `EcommerceContentTemplateRepository` (+admin/web variants) + `HtmlContents` util. Changed: 3 admin + 3 sdk + 8 web classes — notification service (`AdminEcommerceNotificationService`, `WebEcommerceNotificationService`, `EcommerceNotificationService`), `AdminOrderControllerService`, `AdminUserOrderNotificationAppender`, `WebApiCheckoutController`, `WebCheckoutValidator`, `WebProductController` + `WebProductDetailsResponse`(+builder), `WebEcommerceModelToResponseConverter`, `EcommercePostModel`, `EcommerceConstants`. Nothing removed.

**No regression-by-excisectomy in either hop** — unlike accounting 0.3.8→0.3.9, no feature classes were removed; both releases are additive-plus-focused-changes. Defects in unchanged classes are inherited verbatim (most of the codebase is byte-identical across all three versions).

## 2. SQL migration analysis — decisive facts

1. **All 141 SQL scripts are byte-identical across 1.6.0, 1.6.1 and 1.6.2.** No new scripts, no edits. Schema migration risk *between these three versions* is zero; conversely every schema defect is permanent for existing installs (filename-keyed runner — same mechanism as accounting: scripts tracked by name in `ezy_run_script_histories`, content changes to an existing filename never re-run).
2. **Destructive content exists in the migration history** (all pre-1.6.0, byte-identical since): `alter_warehouse_product.sql` drops three tables — `ecommerce_shop_warehouse_product_size_colors`, `ecommerce_warehouse_product_import_histories`, `ecommerce_warehouse_product_export_histories` — with **no INSERT backfill**. The size/color/material breakdown moves to columns on `ecommerce_shop_warehouse_products` (defaulted to 0), so any per-variant warehouse quantities that lived only in the dropped table are lost, and the warehouse import/export movement history is destroyed outright. Operators upgrading from pre-1.6.0 versions face irrecoverable stock-history loss unless externally backed up. Same severity class as the accounting invoice drop, older vintage.
3. `alter_product_category.sql` carries a `DELETE FROM ecommerce_product_category_parents WHERE parent_id = 0 LIMIT 1000` cleanup — bounded, but note the LIMIT means a large polluted table needs multiple runs (only one run is ever triggered — residual rows possible; low severity).
4. Four files rebuild PKs (`alter_tables_2/10`, `alter_to_add_id`, `alter_shop_agency_commission_upsell_product_display_order`) — surrogate-id conversions, same one-way pattern as accounting; rollback of schema is not possible in-place anywhere in the chain.
5. Quantities are integer units: `amount`/`sold_amount`/`remaining_quantity`/`sold_quantity` are BIGINT (alter_product_quantity.sql widened them); money is `char(85)` decimal-as-string throughout — no float money anywhere, consistent with accounting.
6. Variant identity is unique-enforced in two places: `ecommerce_product_size_color_quantities` has `key_product_size_color_material (product_id, size_id, color_id, material_id)` UNIQUE, and warehouse stock has `key_warehouse_product (warehouse_id, product_id, size_id, color_id, material_id)` UNIQUE. Parent correction: the lane text incorrectly attributed the first key to warehouse stock.

## 3. Order/payment/inventory architecture (1.6.2 artifact-level)

### 3.1 Vocabularies (exact enums)

`OrderStatus`: DRAFT, WAITING_FOR_PAYMENT, WAITING_FOR_CONFIRMATION, UNPAID, PAID, PAYMENT_ERROR, INVALIDATED, EXPIRED, REJECTED, DELETED (+`ExtendedOrderStatus.PAID_DEBT`). `OrderAction` (history events): CREATED, REVIEWING, APPROVED, INVALIDATE, REJECTED, DELETED, PAYMENT_REQUEST, EXPIRED. `OrderRecipientStatus`: UNAPPROVED, APPROVED, REQUEST_DELIVERY_FAILED, DELIVERING, DELIVERED, INVALIDATED, REJECTED. `PaymentServiceType`: PAYMENT_GATEWAY, BALANCE_CHANGE_NOTIFICATION_SERVICE, COMBINED_PAYMENT_SERVICE. `PaymentVerifyStatus`: SUCCESS/FAILED; `SendPaymentRequestStatus`: INCOMPLETE/COMPLETED.

### 3.2 InventoryManager — the 1.6.1 external-inventory handoff (exact mechanism)

`org.youngmonkeys.ecommerce.manager.InventoryManager` is an **event-driven SPI bridge**, not an implementation: it fires three platform events — `ecommerce_fetch_inventory_manager`, `ecommerce_fetch_available_quantities` (payload keys `productKeys`, `warehouseId`), `ecommerce_adjust_product_quantities` (keys `adminId`, `userId`, `reason`, `items`) — through the platform `EventHandlerManager`. `isExternalInventoryManaged()` is true when some plugin answers the fetch event (result cached 10s — `INVENTORY_MANAGER_CACHE_MILLIS=10000` — so a crashing external handler has a stale-positive window). **This is the designed EzyERP integration point**: ecommerce itself guarantees only internal-table bookkeeping when no handler answers; stock authority can be delegated wholesale to an external inventory plugin. What ecommerce does NOT guarantee either way: synchronous reservation at checkout (see 3.4).

### 3.3 Stock decrement/restock mechanics

`AdminProductQuantityChangeFromOrderAppender` consumes order-history rows through the checkpointed appender pipeline (each history row processed exactly once by checkpoint discipline). Non-cancelled transitions decrement; transitions into `CANCELLED_ORDER_STATUSES = {DELETED, EXPIRED, INVALIDATED, REJECTED}` restock. Product-level counters use atomic SQL (`updateToChangeProductAmountAndSoldAmount` — direct UPDATE increment, good). `AdminExpiredOrderAppender` independently sweeps orders past `expiryTime` in payment-pending statuses, transactionally cancels voucher/affiliate usage (`cancelVoucherUsageIfExists`/`cancelAffiliateTokenUsageIfExists`), marks EXPIRED and fires `ecommerce_expired_order` — restock then happens via the history pipeline. Missing-piece note: there is no evidence of compensating logic when an order is approved/paid *after* its stock was restocked by a race with expiry — the pipeline has no reconciliation pass (inference, medium confidence).

### 3.4 Transactionality and concurrency — cross-checking corpus round-2 claims

- **CONFIRMED still true in 1.6.2:** order placement is not one transaction. `OrderService.createOrderAndGetEntity` performs independent saves — order row, then `OrderProductRepository.save(iterable)`, then cart status update, then history row — no wrapping transactional repository for orders. A mid-sequence failure yields partial orders. (Corpus round-2 said exactly this; unchanged.)
- **CONFIRMED still true in 1.6.2:** voucher redemption is transactional (`VoucherUsageTransactionalRepository` wraps usage+history writes) but has **no pessimistic locking** — `doAddVoucherUsage` reads `getUsedQuantity()`, compares, then `setUsedQuantity()` (error token `vouchersExhausted`). No `SELECT … FOR UPDATE`/LockMode anywhere in the class. Concurrent checkouts can oversell a limited voucher (classic read-check-write race, only transaction-isolation dependent). Same pattern for affiliate tokens.
- **No synchronous stock reservation at checkout**: `WebCheckoutValidator` (1.6.2) validates availability (`notEnough`, `notPurchasable`, `canNotUpdateOrRemoveProduct`) but decrements happen only later via the history appender. Between validation and asynchronous decrement, concurrent buyers can both pass — oversell window by design, mitigated only when an external inventory manager implements its own discipline (the SPI gives it the chance; ecommerce itself provides none).
- Checkout math/money rounding: not fully verified in this pass — money columns are decimal-strings and arithmetic uses BigDecimal, but exact rounding modes in price computation are **INSUFFICIENT** (time-boxed).

### 3.5 Payment SPI boundary

`PaymentService` is a pure interface: `createPaymentUrl`, `verifyPaymentRequestParameters`, `extractPaymentOrder`, `verifyPaymentResult`, `getDefaultCallbackUrl`, `getCode/getType`, plus `clone(String)` — every gateway behavior is downstream-implemented (ezypayment). Ecommerce itself guarantees: the settings registry (unique per service code/name), the callback routing surface, and order payment-status transitions. Parent correction: normal payment callback flow does not write `PaymentHistoryService` rows; the only discovered internal caller is the user-balance purchase helper. It does **not** guarantee amount verification, signature validation, or idempotent callback processing — all downstream duties. `PaymentVerifyStatus`/`SendPaymentRequestStatus` show the expected semantics but enforcement is implementer-defined.

**Secrets handling — parent-corrected:** `ecommerce_payment_service_settings` stores `client_key varchar(300)` plaintext, but the separate `secretKey` is stored through the platform password-setting mechanism and masked in admin responses. The correct finding is mixed custody: plaintext client keys/configuration plus encrypted-settings handling for secret keys. It is inaccurate to claim there is no separate secret field or no secret protection.

## 4. Route/auth/privacy surface

500 route-like annotations total in 1.6.2 by the lane extraction (413 admin + 87 web). Parent caution: parent method-level API scans counted 331 admin API methods and 70 web API methods, while prior runtime logs counted 341 admin API routes and about 74 storefront routes. These are different extraction units; use runtime logs for runtime route truth.

- **45 of 87 web routes are unauthenticated.** Most are legitimately public: product/catalog/geo/price reads, guest checkout posts, payment callbacks (`GET/POST /verify/{paymentServiceCode}`), delivery callbacks (`/callback/{deliveryServiceCode}`), referral landing.
- **Order detail access (`GET /orders/{id}`, `/account/orders/{id}`) is unauthenticated at the annotation level but capability-guarded inside**: the controller resolves via `getUserOrderByUserIdOrUuidAndOrderId(sessionUserId, orderUserUuid, orderId)` — a guest must present the order's `orderUserUuid` (a random bearer token issued at checkout), logged-in users are matched by user id. Not a naive IDOR; the residual risk is UUID leakage (URLs, emails, browser history) since the token never expires — classify as accepted-risk design, artifact-evident.
- **Callback endpoints have no annotation-level auth by design** — their security depends entirely on the downstream plugin's signature verification (e.g. HMAC in ezypayment). If a payment-service implementation verifies weakly, forged callbacks can mark orders PAID. Boundary risk: ecommerce provides the unauthenticated surface; ezypayment must provide the verification.
- PII: orders carry recipient names/phones/addresses; the guest-UUID pattern means anyone with the link reads full delivery PII. No masking in evidence (not deep-verified — medium confidence).
- File/QR/template surfaces: 1.6.2 adds `HtmlContents` util + content-template repositories (too new to assess use; not verified).

## 5. Integration boundaries — what ecommerce guarantees downstream plugins

| Boundary | Ecommerce guarantees | Downstream must implement |
|---|---|---|
| ezypayment | SPI contract, settings registry, callback routing, payment-history write-only log, order payment statuses | signature verification, amount matching, idempotency, secrets custody |
| ezydelivery | delivery-order entities/status machine, delivery callback surface | carrier integration, tracking verification, callback auth |
| accounting | nothing directly — accounting observes ecommerce events/appender outputs (orders, balance changes) and builds its own ledger | all financial interpretation |
| EzyERP / external inventory | `InventoryManager` event SPI + internal fallback tables | registering handlers for `ecommerce_fetch_inventory_manager`/quantities/adjustments; own consistency discipline |
| affiliates/vouchers | transactional usage cancellation on expiry, usage history | — (self-contained) |

## 6. Release-regression and inherited-defect summary

- No feature excision in either hop; regression surface is confined to the changed classes. The 1.6.2 checkout-path changes (`WebApiCheckoutController`, `WebCheckoutValidator`, `WebProductController`) deserve runtime smoke before production upgrades — inventory validation logic moved in both releases.
- All structural defects (order-write non-atomicity, voucher oversell race, plaintext client_key, async-only stock) are inherited verbatim from 1.6.0 — none introduced, none fixed.
- Socket plugin is a single-class stub in all three versions — the socket lane carries no ecommerce logic (corpus claims of realtime commerce features should not be assumed).

## 7. Corpus cross-check verdicts (machine-readable matrix in JSON)

Key cross-checks of existing corpus claims: round-2 transactionality correction CONFIRM (both parts); no-pessimistic-lock CONFIRM; order UUID access pattern REFINE (capability-token design, not naive IDOR — corpus did not misstate but did not explain); pin-drift note REFINE (versioned downloads exist — the "no longer installable" framing in the 1.6.0 note is outdated given the versioned-URL discovery, though CLI latest-pin behavior is unchanged); inventory-manager external events CONFIRM as the designed handoff.

## 8. Not verified / INSUFFICIENT

- Exact price/rounding arithmetic in checkout computation; promo/discount stacking rules.
- Whether `InventoryManager` adjust events are actually consumed by any free plugin (EzyERP side not re-analyzed here — see EzyERP lane).
- Content-template/HtmlContents usage surface (new in 1.6.2).
- Runtime confirmation of the 1.6.0→1.6.2 upgrade path on a live sandbox (artifact evidence is strong — identical SQL — but no runtime rehearsal was in scope time-wise).
- Quantity appender behavior when external inventory manager is present vs absent (branch exists in bytecode — `inventoryManager` field — but exact fallback logic not fully traced).

## Addendum — parent supplemental spot-check verification (20:30–20:35 UTC+7)

Seven-plus-three parent-supplied high-risk items independently verified against bytecode. Verdicts: 7 CONFIRM, 2 REFINE, 1 INSUFFICIENT (full detail in matrix rows S1–S10).

**Critical findings confirmed:**

- **S4 (release regression, severity high):** core `AdminDataAppender.defaultStarted()` returns `Boolean.FALSE`; 1.6.1 removed the explicit `iconst_1` override from both `AdminProductQuantityChangeFromOrderAppender` and `AdminWarehouseProductQuantityFromOperationHistoryAppender`. In 1.6.2 only index appenders + `AdminUserOrderStatusAppender` still override true. Fresh 1.6.1+ installs therefore start with stock decrement/restock and warehouse sync appenders **stopped** — inventory never moves unless an operator enables each appender in admin settings. Parent correction: expiry sweep had no true override even in 1.6.0, so expiry default-off is inherited rather than part of this regression. Mitigating: the setting persists, so pre-1.6.1 sites that had them enabled keep running.
- **S9 (financial defect, quick-order path only):** `WebProductOrderService.createProductOrder` passes unit `ProductPriceModel.getPrice()` into `toOrderEntity`, which runs `setTotalAmountMoney(formatEntityPrice(price))` with zero `multiply` instructions anywhere in the class; no `setTotalAmountMoney`/recalculation exists anywhere afterward. Quantity>1 quick orders are charged one unit's price.
- **S8 (account correlation, artifact chain complete):** `createCheckoutUser` reuses existing accounts by bare email/phone match (no credential verification), the controller emits `set_user_access_token_cookies` with that userId, and the consumer — verified present only in ezylogin 0.4.9 (`WebSetUserAccessTokenCookiesEventHandler` → `getOrCreateAccessTokenByUserId` → `setWebAndSocketAccessTokenToResponse`) — issues real session cookies. Exploitability requires ezylogin; runtime exploitation not tested, no runtime claim made. Without ezylogin, orders still land in the victim's account history.
- **S1 — parent-refuted:** normal cart checkout does not expose client-controlled order total fields. `SaveOrderRequest` computes totals from product lines; line prices and quantities are exact-validated against database/cart state. The converter then stores those computed values. Residual defects are quick-order unit-price multiplication, discount/delivery policy, rounding and cart-state integrity — not direct totalAmountMoney tampering.
- **S2:** `approveOrder` has zero `athrow` instructions; status reads serve only PAID/COD recipient-type branching — any state transitionable to approved.
- **S3:** `deleteOrderById` receives no actor ids anywhere in the chain (attribution structurally impossible) and deletes only the order row — child products/recipients orphan (no FKs in schema).
- **S5:** cart add/update validation is variant-blind (`ProductModel.getAmount` product-total) while order validation is inventory-aware — inconsistent two-tier validation.
- **S6/S7 (REFINE per coordinator nuance):** null external quantity map skipping validation is deliberate negative-stock semantics (fail-open residual risk on provider failure); full-amount input is not a delta bug because EzyERP interprets it as absolute desired quantity — but the `adjust`-named contract is ambiguous and fragile for future consumers.
- **S10 — parent-resolved:** voucher quota boolean logic is close to correct, but affiliate usage acceptance uses OR across global and per-user quota checks (`newUsedQuantity <= quantity || newUserUsedQuantity <= quantityPerUser`), so a limited affiliate token can exceed either quota when the other still passes. Runtime confirmation remains useful, but the artifact defect is exact.
