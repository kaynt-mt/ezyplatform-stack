# Ecommerce 1.6.2 deep dive — artifact, runtime, migration, security and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact, migration and isolated-runtime evidence integrated; residual unverified items are explicit  
Scope: free `ecommerce` plugin 1.6.2, compared with 1.6.0 and 1.6.1, on EzyPlatform core 1.6.3. This report does not implement fixes and is not legal, tax, accounting, consumer-law or audit certification.

## 1. Executive verdict

Ecommerce 1.6.2 is the commerce kernel: catalog, multi-merchant shops, cart/checkout, orders, payments SPI, delivery orders, vouchers/affiliates, warehouses, commissions, currencies and geography. It is broad and operationally useful, but its money/inventory-critical paths are not hardened enough to treat as a complete source of truth without additional operational controls.

The most important artifact-confirmed findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Public quick-order endpoint `POST /api/v1/products/{productCode}/orders/create` creates/reuses a user by bare email/phone match, then emits `set_user_access_token_cookies` for that user id. The consumer exists in ezylogin 0.4.9 and issues real web/socket access-token cookies. If ezylogin is installed, an unauthenticated attacker who knows a victim email or phone receives the victim's session through this chain. Runtime verification confirmed end-to-end victim-order access with the issued cookie. Without ezylogin the event is a no-op but the order still lands in the victim account history. | Runtime-confirmed |
| Critical | Quick orders with quantity greater than one are undercharged: `WebProductOrderService` passes the unit price into `toOrderEntity`; the converter stores that unit price as `totalAmountMoney` with no multiplication by quantity and no later recalculation. Runtime evidence preserved the orphaned order-product row after deletion: quantity 3 at unit price 100000 while order total remained 100000. | Runtime-confirmed financial defect |
| Critical | Admin order approval accepts any nonblank status string and `approveOrder` has no current-state guard. It can move cancelled/rejected/deleted/already-paid orders into arbitrary status/payment-status combinations. Approval metadata is written for approve/reject, unlike accounting, but the transition itself is unguarded. Runtime confirmed arbitrary `TOTALLY_BOGUS_STATUS` written into both `status` and `payment_status`, plus double-approve/reject-approved/resurrection behavior. | Runtime-confirmed |
| Critical | Fresh 1.6.1+ installs no longer auto-start the product-quantity and warehouse-operation appenders because their explicit `defaultStarted() == true` overrides were removed. Order stock decrement/restock and warehouse stock synchronization therefore do not run unless an operator enables them. Runtime confirmed the product-quantity appender is off on fresh install; a corrected PAID fixture then confirmed the same appender does decrement/restock correctly once enabled. The residual defect is default-off automation plus acceptance of meaningless statuses such as `APPROVED` that never trigger inventory semantics. The expired-order appender had no true override even in 1.6.0, so expiry being off is inherited rather than a 1.6.1 regression. | Runtime-confirmed default-off; enablement behavior runtime-corrected |
| High | Order creation is not atomic. The normal cart path writes order row, order-product rows, cart status and history as separate calls, then writes recipient, voucher usage, affiliate usage and order metadata in further separate calls. The quick-order path likewise writes order, history, recipient and product rows separately. Mid-flow failures can leave partial orders or consumed/unconsumed promotion state inconsistent with the order. | Artifact-confirmed |
| High | Normal cart checkout computes totals server-side, contrary to an intermediate parent/lane hypothesis. `SaveOrderRequest` derives total count, total quantity and total money from product lines; line prices are exact-validated against database prices and quantities exact-validated against cart rows. The direct client-total-tampering claim is therefore **artifact-refuted** for 1.6.2. Residual risks are quick-order pricing, delivery-fee policy, rounding/discount allocation, and invalid cart state. | Runtime-confirmed positive control |
| High | Internal stock validation is asynchronous and incomplete: checkout validates but does not reserve stock; decrement/restock happens later through an appender that is off by default in fresh 1.6.1+ installs. Cart add/update validation uses product-total `amount`, not variant/external availability; order validation is variant-aware only at final checkout. Missing variant quantity rows can fall back to product-total stock in internal validation. | Artifact-confirmed |
| High | External inventory SPI introduced in 1.6.1 is event-driven and fire-and-forget. `InventoryManager` caches the external-manager name for 10 seconds. EzyERP intentionally returns `null` availability when negative stock is allowed, causing validation to skip; accidental provider failure can have the same fail-open effect. Adjustment quantity is absolute desired quantity in the EzyERP consumer, not a delta, despite the ambiguous `adjust` name. | Artifact-confirmed cross-artifact integration semantics |
| High | Admin order deletion writes a DELETED history row with actor ids `0/0`, then hard-deletes only the order row. Runtime confirmed orphaned order-product/recipient/history rows after deletion. Actor attribution is structurally impossible in the deletion chain. | Runtime-confirmed |
| High | Admin shop deletion is also hard delete with no visible usage guard: the shop row and shop details are deleted while products, warehouses, orders, branches and other rows retain dangling shop ids. Product deletion is soft by contrast. | Artifact-confirmed |
| High | Payment/delivery callback endpoints are intentionally unauthenticated or only authenticatable. Security depends entirely on downstream provider plugins implementing signature/amount/idempotency verification. Ecommerce itself only routes callbacks, applies payable-status transitions, and stores metadata. | Artifact-confirmed trust boundary |
| High | Payment verification uses JVM-local per-order locks and exact amount comparison, but there is no database idempotency key or cross-node locking. `paymentVerifiedCount` increments for successful verification callbacks, not only for financial mutations, so it is a callback counter rather than proof of exactly-once payment processing. | Artifact-confirmed |
| Medium | Voucher usage is transactional and its quota boolean logic is basically correct, but redemption is a read-check-write race with no visible pessimistic/optimistic lock. The usage-history dedupe uses `BigDecimal.equals` (scale-sensitive), queries at most one history row, and cannot reliably cancel/replace a different prior voucher for the same order. Affiliate usage has a stronger defect: limited-token acceptance uses OR across global and per-user quotas, so either quota can be exceeded if the other remains within limit. | Artifact-confirmed design defects; runtime race unverified |
| Medium | User-balance primitives are largely unused inside ecommerce 1.6.2. They use manual JPA transactions and prevent negative resulting balances, but have no visible locking/versioning, create history whose `userBalanceId` can be zero on first insert because the merged entity result is ignored, and separate wallet debit from payment-history write. They are integration primitives, not evidence of a complete wallet product. | Artifact-confirmed |
| Medium | Payment-service `client_key` is plaintext in `ecommerce_payment_service_settings`, but the separate `secretKey` is stored through the platform password-setting mechanism and masked in admin responses. The correct claim is not “no secret protection”; it is that client keys and configuration are plaintext while secret keys have a separate encrypted-settings path whose operational strength depends on platform key custody. | Artifact-confirmed with lane overstatement corrected |
| Medium | Order details pages are not a naive IDOR: API order reads are authenticated; the HTML order-detail page is `@Authenticatable` and resolves either the signed-in user or an `orderUserUuid` bearer token. The privacy risk is non-expiring UUID/link leakage and delivery-PII exposure, not simple numeric-id enumeration. By contrast, `GET /api/v1/users/{userId}/orders/{orderId}/qr-code` has no auth annotation and validates only the attacker-supplied path ids. Runtime confirmed unauthenticated processing rather than a 401/403 boundary; successful QR-content retrieval remains unproven. | Artifact-confirmed privacy boundary |
| Medium | Order metadata stores requested domain, IP, user agent and selected cookies. Default selected cookie names are analytics cookies (`_fbp`, `_ga`, `_ttp`), not session cookies; however the setting is configurable and can become a secret/PII capture mechanism if operators add sensitive cookie names. | Artifact-confirmed privacy risk |
| Medium | 1.6.2 notification handling skips missing LETTER/NOTIFICATION template pairs and catches notification-appender exceptions, improving robustness but potentially hiding missing notification configuration. | Artifact-confirmed release behavior |
| Positive | All 331 extracted admin API methods in the scanned admin API controllers are annotated `@Authenticated`; feature annotations are meaningfully split across order/product/shop/voucher/payment/delivery/etc. | Artifact scan |
| Positive | Product price/quantity validation rejects negative prices and quantities; exchange rates must be positive; product deletion is soft; payment-provider secret keys are separate from the plaintext client-key column. | Artifact-confirmed |

## 2. Artifact identity and exact release delta

| Coordinate | ecommerce 1.6.0 | ecommerce 1.6.1 | ecommerce 1.6.2 |
|---|---:|---:|---:|
| ZIP SHA-256 | `944e93e20a03687f0b69078c8309b93a1c83c5a9223876474913121a3adedd0c` | `a68ff9d4e6b40041484e8f28502af1d5e3b2cd724aa15267b975c8b11a08b85f` | `2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d` |
| ZIP size | 10,992,649 bytes | 11,018,136 bytes | 11,025,534 bytes |
| ZIP entries | 521 | 521 | 521 |
| Decompiled sdk/admin/web files | 1303 / 863 / 543 | 1305 / 864 / 544 | 1307 / 865 / 545 |
| SQL scripts | 141 | 141 | 141 |
| SQL aggregate checksum over sorted per-file hashes | identical across all three versions: `0333014976dace8750db5a9a8acc4cd6ceae7d1c8ea3c87f6ee4f2ffb8e439a9` | same | same |
| Modules | admin-plugin + web-plugin + socket-plugin | same | same |
| ezyarticle dependency | 1.5.8 | 1.5.8 | 1.5.9 |

Release interpretation:

- **1.6.0 → 1.6.1 is the inventory-management release.** It adds `InventoryManager`, `AdminInventoryManager`, `WebInventoryManager` and `AdjustProductQuantityModel`; changes order validation, quantity services, checkout controllers, price/product services, converters, and the stock/expiry/warehouse appenders; and introduces the variant-quantity-management UI message.
- **1.6.1 → 1.6.2 is the notification/content-template and validation release.** It adds content-template repositories and `HtmlContents`, guards notification sending on the existence of both LETTER and NOTIFICATION templates, catches notification-appender exceptions, adds cart currency/price validation, guards QR username lookup, and changes product SEO/detail summary handling.
- No feature classes were removed in either hop. Most structural defects are inherited verbatim from 1.6.0.
- The socket plugin remains a one-class stub in all three versions. Do not infer realtime commerce behavior from the presence of a socket-plugin module.
- Versioned marketplace artifact downloads exist for all three versions, so exact 1.6.0→1.6.1→1.6.2 rehearsals are technically possible.

## 3. Schema and migration analysis

### 3.1 Shape

The 141 SQL scripts create 98 `ecommerce_*` tables in a fresh install. Parent scan of the exact 1.6.2 scripts found:

- `CREATE TABLE` count: 98;
- `FOREIGN KEY` count: 0;
- `DROP TABLE` count: 3;
- 101 unique-key occurrences;
- 65 `char(85)` decimal-as-string money-ish columns;
- no `DOUBLE`/`FLOAT` money columns.

The absence of foreign keys means deletion behavior is entirely application-controlled. Hard deletion can orphan rows silently.

### 3.2 Destructive warehouse migration inherited from pre-1.6.0 history

`alter_warehouse_product.sql` adds variant columns to `ecommerce_shop_warehouse_products` and then executes exactly:

```sql
DROP TABLE IF EXISTS ecommerce_shop_warehouse_product_size_colors;

DROP TABLE IF EXISTS ecommerce_warehouse_product_import_histories;

DROP TABLE IF EXISTS ecommerce_warehouse_product_export_histories;
```

There is no `INSERT ... SELECT` backfill in the file. Consequences for upgrades from versions old enough to contain those tables:

- variant distribution stored only in `ecommerce_shop_warehouse_product_size_colors` is lost;
- warehouse import/export movement history is destroyed outright;
- the aggregate parent row may survive, so this is not necessarily total stock loss, but it is irreversible loss of variant-level and movement evidence;
- rollback requires an external database backup; there are no down scripts.

This destructive migration is byte-identical across 1.6.0/1.6.1/1.6.2 because the SQL set did not change. It is not introduced by 1.6.2, but it remains in the migration chain for old installs.

`alter_product_category.sql` also runs a bounded cleanup `DELETE FROM ecommerce_product_category_parents WHERE parent_id = 0 LIMIT 1000`. Because migration scripts are filename-keyed and normally run once, a table with more than 1000 polluted rows can retain residue.

### 3.3 Migration runner consequence

The SQL set is byte-identical across the three versions. Therefore:

- upgrading 1.6.0→1.6.1→1.6.2 should not itself run schema-changing ecommerce scripts;
- every schema defect is inherited and persists;
- filename-keyed migration behavior means changing an already-run same-name script would not reapply it on existing installs;
- a fresh install and an upgraded install can differ if old alter scripts depended on data shapes that no longer exist.

### 3.4 Integrity constraints

Positive constraints include unique variant keys for order products, product-size/color quantities, warehouse stock rows and payment-service codes/names. However there is no database-level idempotency key for payment callbacks, no foreign key graph, and no unique constraint preventing repeated equivalent order-history transitions. Those gaps push correctness into appenders and application code.

## 4. Route, authorization and privacy surface

Parent method-level scan of 1.6.2 API controllers found:

| Lane | Method-level scan result |
|---|---|
| admin API | 331 extracted API methods, all `@Authenticated` |
| web API | 70 extracted API methods: 34 authenticated, 4 authenticatable, 32 with no auth annotation |

The exact count is extraction-method-dependent because some commerce callback/page routes live under `controller/view` rather than `controller/api`; use it as a surface estimate, not a runtime route census.

Admin feature separation is broad but meaningful: order management, product management, shop management, voucher management, affiliate management, payment management, delivery management, exchange-rate management, user management and settings management are distinct feature annotations. `@Authenticated` alone is not proof of correct role assignment, but the feature split exists.

Important public or weakly authenticated surfaces:

| Surface | Annotation/behavior | Risk |
|---|---|---|
| `POST /api/v1/products/{productCode}/orders/create` | no auth annotation | quick-order account-correlation/session chain, public order creation |
| `POST /api/v1/products/checkout` and `/products/{code}/checkout` | `@Authenticatable` | guest cart creation through anonymous users; not itself a victim-account reuse chain in inspected code |
| `GET/POST /verify/{paymentServiceCode}` | `@Authenticatable` | provider verification must authenticate the callback; unauthenticated callers can reach the order boundary when user id is absent |
| `/callback/{deliveryServiceCode}` | public callback design | delivery-provider verification is downstream-owned |
| HTML `/orders/{id}` | `@Authenticatable` + user/uuid check | bearer-uuid privacy design; UUID leakage exposes order/PII |
| `GET /api/v1/users/{userId}/orders/{orderId}/qr-code` | no auth annotation | unauthenticated QR processing is runtime-confirmed, but successful QR-content retrieval remains unproven |
| `POST /api/v1/qr-code` | no auth annotation | public arbitrary QR generation, lower severity but abuse/spam surface |

Privacy observations:

- Orders carry recipient full name, phone, email and address.
- The order HTML page can expose that data to anyone holding the non-expiring order-user UUID link.
- Order creation stores requested domain, client IP, user agent and configured cookies into order metadata. Default configured cookie names are analytics identifiers, not session cookies, but operators can misconfigure sensitive names into persistent order metadata.
- Payment callback request parameters and bodies are merged into order metadata after verification processing. Depending on provider payload contents, this can persist provider identifiers, signatures or customer/payment metadata.

## 5. Cart/checkout/order pipeline

### 5.1 Normal cart checkout — corrected totals analysis

The normal cart-order request type does **not** carry client-supplied order totals. Exact artifact facts:

- `SaveOrderRequest.getTotalProducts()` returns `products.size()`;
- `getTotalProductAmount()` sums line quantities;
- `getTotalAmountMoney()` sums `SaveOrderProductRequest.getTotalAmountMoney()`;
- `SaveOrderProductRequest.getTotalAmountMoney()` multiplies line price by line quantity;
- `OrderValidator` requires every requested line quantity to exactly equal the cart-row quantity;
- `OrderValidator` requires every line price to compare exactly equal to the database price for the product/variant/currency;
- discount amount is compared to the server-computed voucher discount;
- delivery fee is checked against a calculated minimum when required.

Therefore the earlier “client controls totalAmountMoney” hypothesis is artifact-refuted for the normal 1.6.2 cart path. A client cannot simply write an arbitrary total field. Residual integrity risks are:

1. invalid cart state created through endpoints with weaker validation;
2. delivery-fee policy edge cases;
3. discount allocation/rounding behavior;
4. payment currency conversion and provider-side verification;
5. quick-order pricing, which is separate and genuinely defective;
6. non-atomic persistence after validation succeeds.

### 5.2 Quantity validation inconsistency

Single-product cart add clamps missing/nonpositive quantity to one in the controller service. Normal cart add/update validation compares requested quantity to `ProductModel.amount` — a product-level total, not variant-specific stock and not external inventory. Bulk `POST /api/v1/products/checkout` passes raw per-item quantities into `addProducts` without the explicit positive fallback used by the single-product controller path. Runtime probing returned HTTP 200 for negative/zero inputs but stored amount `1`; huge quantities were stored verbatim and later blocked by stock validation. Because the negative/zero requests may have been normalized or misparsed downstream, treat silent acceptance/rewriting as runtime-confirmed but do not claim a confirmed negative-cart exploit.

Internal final-order stock validation uses variant rows when present, but `getAvailableQuantityMap` starts from product-total quantities and only overwrites keys found in variant rows. A missing variant-inventory row can therefore fall back to product-total stock. External inventory behavior depends entirely on the provider.

### 5.3 Non-atomic order creation

Normal cart order creation performs these as separate persistence operations:

1. save order row;
2. save order-product rows;
3. update cart status;
4. save order history;
5. save recipient if delivery information exists;
6. redeem voucher;
7. redeem affiliate token;
8. write order metadata.

Quick order similarly writes order, history, recipient and product separately. There is no surrounding transaction. A failure after step 1 can leave partial orders; a voucher exhaustion error after order creation can leave a created order without the requested discount state. This is not merely theoretical structure; it is the exact artifact design.

### 5.4 Order lifecycle

Exact status set: `DRAFT`, `WAITING_FOR_PAYMENT`, `WAITING_FOR_CONFIRMATION`, `UNPAID`, `PAID`, `PAYMENT_ERROR`, `INVALIDATED`, `EXPIRED`, `REJECTED`, `DELETED`; `ExtendedOrderStatus` adds `PAID_DEBT`.

Positive guard: user confirmation `updateOrderStatusToWaitingForConfirm` requires current `WAITING_FOR_PAYMENT` and throws otherwise.

Negative guard: admin approval does not. `validateApproveOrderStatus` rejects only blank input. `OrderService.approveOrder` does not validate current state and accepts the caller-supplied status. It uses current status only to decide cart update and recipient type. If the target status differs, it writes approval metadata and history. Rejection only rejects duplicate identical rejection, not invalid prior states.

Admin `complete-draft` uses the same approval machinery with `WAITING_FOR_PAYMENT`, meaning the method name “approve” is overloaded as a generic transition primitive.

### 5.5 Deletion and orphaning

`deleteOrderById` writes a DELETED history row through `toDeletedOrderHistory`, whose actor ids are hardcoded `0/0`, then deletes only the order row. It does not delete order products, recipients, metadata, voucher/affiliate histories or delivery rows. Because no foreign keys exist, those children remain as dangling operational records. The controller has the admin id available but does not pass it into the service call.

## 6. Quick-order public path

The quick-order endpoint is separate from normal cart checkout and is the highest-risk public surface in the artifact.

Exact chain:

1. endpoint has no auth annotation;
2. validator requires recipient fields and positive quantity, but checks only product-total `amount`;
3. unknown or inactive currency ids can fall back to default because `getCurrencyIdByIdOrDefault` does not check activation and silently defaults unknown ids;
4. `createCheckoutUser` looks up an existing user by email, then phone, with no credential proof;
5. if no user exists, it creates an activated `CHECKOUT` user;
6. order creation uses the unit price as total without multiplying by quantity;
7. controller emits `set_user_access_token_cookies` with the resulting user id;
8. ezylogin 0.4.9 consumes that event by calling `getOrCreateAccessTokenByUserId` and setting web/socket access-token cookies.

This means two independent issues combine:

- account correlation/order injection exists even without ezylogin;
- runtime verification now confirms session issuance end-to-end when the ezylogin consumer is installed.

The quick-order price defect is independent of session behavior and is exact: quantity is stored as product amount/count, but total money remains one unit price.

## 7. Payment boundary

### 7.1 SPI ownership

`PaymentService` is only an interface. Ecommerce provides service registration/settings, callback routing, order payable-status transition logic and metadata persistence. Provider plugins must implement payment URL creation, signature verification, order extraction, amount verification, exception mapping and their own operational idempotency.

`/callback/{paymentServiceCode}` is authenticated and intended for browser return. `/verify/{paymentServiceCode}` GET/POST is `@Authenticatable` so provider/webhook calls can arrive without a user session. When no user id exists, `validateUserOrder` deliberately fetches the order by id without user scoping. That is necessary for server-to-server webhooks but makes provider verification the only meaningful trust boundary.

### 7.2 Verification and idempotency

The verification flow:

1. asks provider to verify request parameters using the configured secret key;
2. asks provider to extract order id and amount;
3. locks a JVM-local per-order lock;
4. loads order;
5. computes expected amount as order total multiplied by exchange rate;
6. asks provider to verify result;
7. forces failure if amounts differ by `compareTo`;
8. if current order status is payable, success approves as PAID and failure rejects as PAYMENT_ERROR;
9. stores provider result properties plus all request parameters/body into order metadata.

Positive properties: exact amount comparison and per-order serialization on one node.

Limits:

- JVM-local locking does not coordinate multiple nodes;
- no database idempotency key exists;
- repeated successful callbacks still increment `paymentVerifiedCount` even when the order is no longer payable;
- metadata capture is broad and may persist sensitive provider payload fields;
- payment history rows are not written by this callback path. `PaymentHistoryService` is effectively a write-only service currently called only by the user-balance purchase helper. Existing corpus language implying payment history is the callback ledger must be narrowed.

## 8. Inventory and appenders

### 8.1 Internal stock pipeline

`AdminProductQuantityChangeFromOrderAppender` consumes order-history rows. It compares each row's status with the immediately previous order-history status. Approved transitions decrement stock; transitions into `REJECTED`, `DELETED`, `INVALIDATED` or `EXPIRED` after an approved state restock. Product-level counters use atomic increment SQL. Variant rows are created lazily only when variant quantity management already exists.

This design is better than accounting's current-status confusion because it uses the previous history row, but it is still asynchronous and dependent on the appender running.

`AdminExpiredOrderAppender` scans payment-pending/expired orders, writes EXPIRED history, cancels voucher/affiliate usage transactionally and emits an event. In all inspected versions it lacks a `defaultStarted` override, so there is no evidence it was ever auto-started by default.

`AdminWarehouseProductQuantityFromOperationHistoryAppender` applies import/export operation histories to warehouse stock. It permits negative resulting warehouse quantities and has no validation guard.

### 8.2 1.6.1 appender regression — corrected scope

In 1.6.0 these two appenders explicitly returned true from `defaultStarted()`:

- `AdminProductQuantityChangeFromOrderAppender`
- `AdminWarehouseProductQuantityFromOperationHistoryAppender`

In 1.6.1/1.6.2 those overrides are absent. Core default behavior is false. Thus fresh installs using 1.6.1+ do not automatically decrement/restock product stock or apply warehouse operation history. The exact 1.6.2 true-by-default set found in decompiled code is limited to several index appenders plus `AdminUserOrderStatusAppender`.

Important correction: `AdminExpiredOrderAppender` does **not** have a true override even in 1.6.0. Expiry being off is therefore inherited default-off behavior, not part of the 1.6.1 regression.

The setting persists across upgrades. Sites that explicitly enabled these appenders before upgrading should keep them enabled; fresh installs are the primary victims.

### 8.3 External inventory SPI

`InventoryManager` is not an implementation. It emits:

- `ecommerce_fetch_inventory_manager`
- `ecommerce_fetch_available_quantities`
- `ecommerce_adjust_product_quantities`

`isExternalInventoryManaged` is true when the fetched manager name is nonblank. The manager name is cached for 10 seconds.

When external inventory is active:

- internal product amount/sold amount is preserved rather than updated in product save;
- product and variant quantity changes are emitted as adjustment events;
- local stock appenders return immediately;
- order validation asks the external provider for availability.

EzyERP intentionally returns null availability when negative stock is allowed. Null means “skip validation” in ecommerce. This is deliberate unlimited/negative-stock semantics in the designed integration, but accidental provider failure or an event-handler exception can produce the same fail-open effect with no distinct signal.

EzyERP treats adjustment quantity as desired absolute quantity and computes a stock-take delta internally. Therefore ecommerce passing the full product amount is not itself a double-adjustment bug. The SPI contract is nevertheless fragile because the event name says `adjust` but does not encode set-vs-delta semantics.

## 9. Voucher, affiliate and user-balance behavior

### 9.1 Vouchers

Voucher redemption is transactional inside `VoucherUsageTransactionalRepository`. Quota logic is close to correct: zero quantity means unlimited, positive global/per-user quantities must not be exceeded, and violation throws `vouchersExhausted`.

Remaining defects:

- no row lock/version guard around read-check-write, so concurrent redemptions can overshoot limited quantities depending on transaction isolation;
- idempotency comparison uses `BigDecimal.equals`, so scale differences can fail dedupe;
- usage-history queries use `setMaxResults(1)` even though replacement/cancellation logic appears written for multiple rows;
- if the latest history row is a different voucher/amount, the previous usage is not cancelled because the list is truncated to at most one and then `subList(1, size)` becomes empty;
- voucher redemption occurs after order creation and outside the order transaction.

### 9.2 Affiliate tokens

Affiliate redemption uses the same basic transactional structure but the quota condition is genuinely defective:

```java
if (!affiliateToken.isLimited()
    || newUsedQuantity <= quantity
    || newUserUsedQuantity <= quantityPerUser) {
    // consume
}
```

For a limited token, passing either the global or per-user quota check is enough. The correct expected business behavior is normally both constraints must hold. This is artifact-confirmed; runtime confirmation is pending.

Affiliate cancellation has the same one-row/`IN` weaknesses as voucher cancellation.

### 9.3 User balance

`UserBalanceTransactionalRepository` manually transactions balance plus history rows and rejects negative resulting balances. `updateUserBalanceWhenPurchasing` then writes payment history outside that transaction. In ecommerce 1.6.2 no internal caller of this purchase helper was found, so these are integration primitives rather than an active wallet checkout product.

Artifact risks:

- no visible locking/versioning around read-modify-write balance updates;
- on first insert the code ignores the managed entity returned by `merge`, so the balance-history row can receive `userBalanceId=0` depending on JPA id assignment behavior;
- wallet debit and payment-history write are not atomic;
- `increaseUserBalance` performs no positive-amount validation because it is an internal service primitive;
- initial `setUserBalance` history writes zero change amount even if the initial balance is nonzero.

## 10. Release-specific behavior in 1.6.2

1.6.2 improves robustness in several ways:

- missing notification templates are skipped unless both LETTER and NOTIFICATION templates exist;
- notification-appender exceptions are caught and logged instead of breaking the appender pipeline;
- cart currency validation rejects unknown currency ids and currencies without variant prices;
- product detail metadata uses summaries/meta descriptions more carefully;
- QR generation handles missing username explicitly.

These are positive changes, but they do not fix the order lifecycle, quick-order, inventory or transactionality defects. Silent skipping of notifications can also mask misconfiguration; operators need log monitoring.

## 11. Integration boundaries

| Boundary | What ecommerce provides | What downstream must provide |
|---|---|---|
| ezypayment | payment SPI, settings registry, callback route, payable-status transitions, metadata capture | signature verification, amount/currency correctness, idempotency, secrets custody, provider-specific callback semantics |
| ezydelivery | delivery orders/statuses/history and callback surface | carrier authentication, tracking verification, provider integration, fulfillment correctness |
| accounting | no direct financial accounting guarantee; accounting observes commerce events/data | all ledger interpretation and statutory separation |
| EzyERP/external inventory | event SPI plus internal fallback tables | manager registration, correct availability semantics, atomic stock discipline, absolute/delta interpretation, failure signaling |
| ezylogin | consumes checkout token-cookie events | must not blindly issue sessions for correlated existing users without proof of possession/authorization |
| GraphQL/storefront | route mounting/exposure depends on platform package scanning | operators must treat GraphQL installation as attack-surface expansion |

## 12. Legal/compliance boundary

Ecommerce is operational commerce software, not statutory accounting, tax, invoice or consumer-protection certification. Order histories, warehouse movements and payment metadata may become business evidence, but this artifact does not provide the retention immutability, complete audit attribution, signed invoice lifecycle or statutory reporting controls needed to treat it as legal evidence by itself.

The hard-deletion and orphaning behaviors are especially important for operators in jurisdictions with transaction-record retention duties. Vietnamese statutory accounting/tax analysis remains in the EzyERP/accounting documents; this ecommerce report does not reclassify ecommerce as a statutory accounting system.

## 13. Runtime cross-check results

Runtime/security verification ran in an isolated disposable sandbox with core 1.6.3, ecommerce 1.6.2, graphql 0.3.3, ezypayment 0.2.6, ezylogin 0.4.9 and ezyarticle 1.5.9. No real payment provider was contacted. Evidence is preserved in [runtime-evidence-ecommerce-2026-12-10/lane-c](runtime-evidence-ecommerce-2026-12-10/lane-c/) with tokens/secrets redacted; exact non-secret numeric rows and payloads are in `evidence-supplement.json`.

Runtime-confirmed decisive results:

1. **Unauthenticated account takeover through quick checkout.** A quick-order request using the victim fixture email/phone returned `200` plus `Set-Cookie: accessToken=...`; the issued cookie then read the victim's orders. This is the runtime end-to-end confirmation of the artifact chain.
2. **Quick-order undercharge.** The qty=3 order-product row survived as an orphan after the order-delete probe and records quantity `3` at price `100000`; the order total remained `100000`, not `300000`.
3. **Admin arbitrary status mutation.** `PUT /ecommerce/api/v1/orders/1/approve?status=TOTALLY_BOGUS_STATUS` returned `204`; both `status` and `payment_status` became `TOTALLY_BOGUS_STATUS`. Double approve, reject after approval and resurrection after rejection returned `204` in the probe sequences.
4. **Actorless hard delete and orphan rows.** Deleting order 3 returned `204`; its product, recipient and history rows remained. The DELETED history row has admin/user actor ids `0/0`.
5. **Default automation is mostly off.** Fresh-install appender state shows only indexers plus user-order-status started. Expired-order, delivery-order generation, payment-request, commission, product-quantity and warehouse-related appenders are off.
6. **Quantity appender correction.** The initial no-decrement probe used `APPROVED`, which is not an inventory-approved status. A corrected `status=PAID` approval decremented variant quantity `10→9` within seconds and rejection restocked `9→10`. The appender works when enabled with valid statuses; the severe release issue is that it is off by default. A secondary runtime observation is that variant quantity rows moved while denormalized product/size/color sold counters did not; exact scope needs follow-up.
7. **Cart checkout positive controls.** Price mismatch, quantity mismatch, absent/unknown/mismatched discount, oversell and cross-user order access were rejected. This independently confirms that normal cart totals are server-validated.
8. **Order reuse semantics.** Repeated order creation for the same waiting-payment cart returned the existing order id even when delivery-fee payload fields changed; changed input was silently ignored.
9. **Delivery-fee configuration dependence.** With no shipment-cost settings in the sandbox, nonnegative client `deliveryFee` passed through verbatim (`1` produced total `100001` on a `100000` item). Negative fees were rejected. Whether positive configured minimum-fee enforcement works end-to-end remains untested.
10. **Payment provenance/manual flow weakness.** Manual orders retain `payment_service_code=UNKNOWN`; `payment_status` mirrors arbitrary order status; no payment-history rows exist for the manual/QR flows.
11. **QR boundary.** Unauthenticated QR requests were processed into backend lookup rather than rejected with 401/403. Successful QR-content retrieval was not proven because fixture bank-account shape was incomplete.
12. **Cross-plugin identity context.** The sandbox also observed INACTIVATED users logging in and static per-user tokens. Those are ezylogin/core identity-boundary findings, not ecommerce-owned root causes, but they increase the impact of the ecommerce quick-order chain.

Runtime-inconclusive or untested: external-inventory null-provider fail-open, affiliate OR-quota exploitation, configured shipment-cost enforcement, QR image content retrieval, GraphQL fetcher-level exposure, payment-provider callbacks, concurrency/race behavior, and bulk negative quantity parse/normalization mechanics.

## 14. Parent corrections to independent artifact cross-check

The independent artifact lane was useful but three decisive claims required correction before integration:

1. its client-total-tampering row is refuted because normal cart totals are server-computed from lines;
2. its payment-secret row overstated the defect because secret keys are separate encrypted settings even though client keys are plaintext;
3. its appender wording implied expiry regression, but only product-quantity and warehouse-operation appenders lost explicit true overrides; expiry was already default-off.

This is exactly why lane outputs are evidence inputs, not publishable truth until parent spot-checking.

## 15. Open questions and unverified items

- Exact parse/normalization mechanics for negative/zero bulk-cart quantities; runtime observed silent acceptance with stored amount `1`, but not whether this is explicit clamping or parameter-binding fallout.
- Whether denormalized product/size/color sold/remaining counters are intended to move with variant stock or are stale by design; runtime saw variant rows move while those counters did not.
- Concurrent voucher oversell and concurrent balance-update lost writes.
- Exact behavior of external-inventory provider failure/exception at runtime.
- Whether the expired-order appender paging logic eventually processes every expired order once enabled.
- Whether payment providers in ezypayment implement sufficient signature verification and idempotency for each provider.
- Full old-version install→upgrade rehearsal for the destructive warehouse migration.
