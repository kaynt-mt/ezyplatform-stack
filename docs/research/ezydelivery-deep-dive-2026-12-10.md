# EzyDelivery 0.7.9 deep dive — artifact, runtime, migration, security and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact, migration and isolated-runtime evidence integrated; residual unverified items are explicit  
Scope: free `ezydelivery` plugin 0.7.9, compared with 0.7.8, on EzyPlatform core 1.6.3 with ecommerce 1.6.2, ezypayment 0.2.6 and accounting 0.3.9. This report does not implement fixes and is not logistics, customs, transport, tax, accounting, consumer-law or audit certification.

## 1. Executive verdict

EzyDelivery is a cross-border freight-forwarding and consolidation system, not merely a carrier integration. It covers waybill/order-code declaration, warehouse scan lanes, allocation/consolidation, shipping requests, product packages, vehicle loading/fleet history, collaborator commission settlement, customer freight debt, QR-payment generation, OA dunning and carrier callbacks. The breadth is real, but several paths are unsafe to treat as a reliable operational or financial source of truth without compensating controls.

The most important artifact/runtime findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Product declaration is not atomic and can commit real rows while returning HTTP 500. Runtime confirmed `POST /delivery-order-codes/add` created a delivery order and auto-created ecommerce order, then failed with `java.lang.IllegalArgumentException` because warehouse random selection had no positive bound. Replaying the same declaration did not simply duplicate the row; it rewrote the existing row from order id 9 to a fresh order id 10, orphaning lineage while still returning 500. | Runtime-confirmed |
| Critical | Allocation/payment/debt integration is not safe by default. Known-customer allocation calculates freight cost through the accounting Rhino formula bus and writes a pending accounting debit balance change. However accounting 0.3.9 can silently record a pending change against account id `0` when entity accounts do not exist, while net entity balance is zero. If account provisioning is absent/off, freight debt may never affect the customer balance even though allocation succeeds. | Artifact-confirmed cross-plugin hazard; runtime debt path not tested |
| Critical | Customer shipping-rate pricing executes server-side Mozilla Rhino JavaScript formulas named `shipping_rate_calculation` through accounting. EzyDelivery inherits the accounting formula trust boundary: malformed or privileged Java execution can corrupt pricing, throw during allocation, or expose runtime power depending on script contents. Formula administration is therefore production-money administration, not cosmetic configuration. | Artifact-confirmed cross-plugin security boundary |
| High | Carrier callback authentication is weak for GHTK/247Express/ViettelPost: shared-secret equality rather than payload signing. GHTK verifies `hash` query equality to the configured client key; rotating the webhook secret setting does not affect that comparison. Runtime confirmed correct client-key callbacks mutate delivery state, while missing/wrong keys fail only after the service fixture is correctly configured. The endpoint is intentionally public as a webhook ingress, so the shared secret is the sole boundary. | Runtime-confirmed for GHTK; artifact-confirmed for sibling services |
| High | No durable carrier-event idempotency key is visible. Correlation requires parsed delivery order id plus exact tracking id, which is a positive control, and DELIVERED protects entity mutation from regression. However history insertion is still possible even when the entity is terminal; runtime evidence did not capture history rows correctly because the lane SQL probe used a wrong column name. Replay/backfill effects remain only partially settled. | Artifact-confirmed; runtime history evidence inconclusive |
| High | Shipping-request conversion is state-machine fragile. `/user-shipping-requests/{id}/processed` only marks the request processed, while conversion endpoints do not visibly validate the current request state. If conversion finds no matching delivery service, the fallback path marks selected input delivery orders `DELIVERED`. Thus a bogus/unsupported delivery-method value can produce falsely delivered freight lines, subject to runtime confirmation. | Artifact-confirmed strong hypothesis; runtime not tested |
| High | Consolidated-item weight update accepts zero weight while rejecting negative weight. It does not visibly validate that `deleteDeliveryOrderIds` belong to the target item/customer/safe statuses. Its cleanup loop overwrites deletion candidate sets on each iteration, so multiple deleted source orders can leave only the last iteration's cleanup set. Null recipient handling can throw late after earlier writes. | Artifact-confirmed |
| High | The paid-debt payment appender has no effective dedupe. It queries existing balance changes by source order and logs a message when one exists, but does not skip creation; accounting's plain `addBalanceChange` has no source-key dedupe. Repeated PAID history processing can therefore create repeated pending debt-payment effects, depending on appender checkpoint/replay behavior. | Artifact-confirmed; lane correction |
| High | The input-to-item status-propagation appender starts from page token `0`, rewrites all linked delivery orders to every processed history status, writes corresponding histories, and can therefore back-propagate arbitrary/historical statuses across consolidated chains when enabled. Ecommerce arbitrary-status weaknesses feed directly into this propagation. | Artifact-confirmed |
| High | Most automation is off after install. Runtime observed no ezydelivery appender settings rows. Eight normal data appenders inherit the core default-off behavior; the custom new-item notification component is an event-driven handler with its own start/stop setting and first-activation skip-forward behavior, so the lane's original “all nine inherit core FALSE” wording was inaccurate. | Runtime-confirmed install state; artifact-corrected semantics |
| High | Vehicle/package operations are under-validated: assigning a package to a vehicle validates the package label but not vehicle existence or package current state, then marks the package and nested delivery orders `IN_TRANSIT_TO_CUSTOMS`. Vehicle detailed-status updates accept arbitrary strings. Bulk vehicle/package removal can index past shorter lists and throw for mismatched list lengths. | Artifact-confirmed |
| High | Customer-facing web APIs are structurally absent. The six customer API classes carry `@Api` but neither `@Controller` nor `IRequestController`; runtime confirms no customer delivery API surface. This corrects the older corpus inference that absence was primarily caused by transitive accounting web dependencies. | Runtime-confirmed absence; artifact-corrected root cause |
| High | 0.7.9 prefix-collision protection is opt-in and reversed from the first lane wording: when max-days is unset/zero, the cutoff is bypassed and unbounded 0.7.8-like prefix fallback remains. Only a positive configured value filters stale prefix matches. Negative values are rejected by validation, but zero is not a protective value. | Artifact-confirmed; runtime inconclusive |
| Medium | Schema has no foreign keys and migration directly mutates core `ezy_users` by adding `(username,status,id)` index. `alter_tables_1.sql` performs `DROP PRIMARY KEY` rebuilds on three tables and adds unique keys; this is non-destructive but table-rewriting and operationally significant. Lane wording must say zero `DROP TABLE`, not zero drops. | Artifact-confirmed migration evidence |
| Medium | The plugin stores sensitive recipient/contact/vehicle-personnel data: names, phones, emails, addresses, identifiers, license plates, notes and operational history. User shipping requests are hard-deleted; vehicles are soft-deleted but package links are hard-deleted. There is no FK safety net. | Artifact-confirmed privacy/integrity boundary |
| Positive | Admin APIs are authenticated/feature-gated. Runtime confirmed anonymous admin access returns 401. Declaration validation rejects negative quantity and non-positive weight. Exact tracking-id mismatch prevents callback correlation. SPX uses HMAC-style verification, stronger than shared-secret-only services, although timestamp freshness/replay remains unresolved. | Runtime/artifact positive controls |

## 2. Artifact identity and exact release delta

| Coordinate | ezydelivery 0.7.8 | ezydelivery 0.7.9 |
|---|---:|---:|
| ZIP SHA-256 | `053dac26a097619fe048c1fa6d230cae6a72435ee8dea48734eda38be1cdd1b0` | `a7ee3b95ef548c76875a5abd6c18ef58407f3a57342c9861018c6fd37dcc3c2a` |
| ZIP size | 4,220,296 bytes | 4,222,941 bytes |
| Decompiled Java files sdk/admin/web | 192 / 267 / 98 | 192 / 267 / 98 |
| Marketplace modules | web-plugin, admin-plugin | same |
| SQL scripts | same set | byte-identical set |

The 0.7.8→0.7.9 delta is narrow. The important code change is configurable max-age filtering for delivery-order-code prefix lookup:

```java
DeliveryOrder entity = repository.findByParentIdAndOrderCodePrefixOrderByIdDesc(0L, orderCode);
int maxDays = settingService.getMaxDaysToSearchDeliveryOrderCodeByPrefix();
if (entity != null && maxDays > 0) {
    LocalDateTime validCreatedAt = now.minusDays(maxDays);
    if (entity.getCreatedAt().isBefore(validCreatedAt)) {
        entity = null;
    }
}
```

The precise consequences are:

- prefix fallback queries delivery orders directly; it does **not** depend on the keyword-index appender;
- a positive max-days value filters stale prefix matches;
- zero/unset bypasses the cutoff because the guard is `maxDays > 0`, so it preserves unbounded behavior rather than disabling prefix lookup;
- negative max-days is rejected by settings validation;
- SQL did not change, so there is no 0.7.9 migration delta.

Runtime did not settle the end-to-end max-days behavior because the lane could not discover the full settings payload shape. Treat exact behavior as artifact-verified but runtime-unverified.

## 3. Schema and migration analysis

EzyDelivery owns eight tables:

- `ezydelivery_user_shipping_requests`
- `ezydelivery_user_shipping_rates`
- `ezydelivery_user_shipping_rate_histories`
- `ezydelivery_delivery_order_shipping_rates`
- `ezydelivery_delivery_order_shipping_rate_histories`
- `ezydelivery_shop_vehicles`
- `ezydelivery_shop_vehicle_histories`
- `ezydelivery_shop_vehicle_product_packages`

Important schema facts:

- no foreign keys;
- no `DROP TABLE` in the current scripts;
- `alter_tables_1.sql` executes `DROP PRIMARY KEY` on three tables, adds surrogate auto-increment ids and adds three unique keys;
- the exact script set contains six `UNIQUE KEY` declarations in total: three in `alter_tables_1.sql`, one in `scripts.sql`, and two in `user_shipping_rates.sql`; it is not “one overall unique constraint”;
- the plugin directly alters core `ezy_users` with `INDEX index_username_status_id (username,status,id)`.

The cross-plugin core-table mutation is operationally important. It is additive and probably beneficial for username scans, but it means a plugin migration is modifying core-owned schema. Fresh installs and upgraded installs can diverge depending on whether migration filename state already consumed older scripts.

Data/privacy shape:

- shipping requests store recipient full name, phone, email, geography, detailed address and notes;
- vehicles store owner/driver/renter names, emails, phones, addresses, identifiers, license plate and operational status/history;
- delivery/order data inherits ecommerce recipient and address privacy concerns;
- deletion is application-controlled because there are no FK constraints.

## 4. Route, authorization and privacy surface

Parent method-level scan of exact 0.7.9 admin API controllers found **113 admin API methods** in 21 controller classes, all with class-level `@Authenticated` and feature annotations. The live admin base is `/ezydelivery/api/v1` through plugin mounting. Runtime confirmed anonymous admin access returns `401 {"token":"invalid"}`.

Feature separation exists but is broad:

- `delivery_order_management`
- `user_management`
- `user_shipping_rate_management`
- `vehicle_management`
- `collaborator_management`
- `agency_management`
- `settings_management`
- `customer_management`
- `shop_management`

High-impact operations such as debt adjustment, formula/rate override, shipping-request conversion and vehicle/package state changes should be assigned only to operators who understand their financial/logistics effect; the feature names alone do not express least-privilege money separation.

### 4.1 Customer web API absence

The six web API classes are fully implemented but carry `@Api` without `@Controller` and do not implement `IRequestController`. Runtime confirms no customer delivery API surface. Do not treat `/track-shipment`, customer shipping requests or customer delivery-order-code APIs as available on a stock core 1.6.3 install.

This corrects the older open-question interpretation that the absence was primarily a transitive accounting web-lane dependency problem. Transitive dependencies may exist, but the decisive artifact fact is missing controller eligibility.

### 4.2 Carrier callback ingress

Carrier callbacks are live through ecommerce's public callback design, subclassed by ezydelivery. Public ingress is normal for webhooks; it is not itself a defect. The defect is the strength of provider verification.

Runtime reachability facts:

- unknown delivery service returns 404;
- malformed requests can produce bare 500s;
- GHTK/SPX routes are reachable;
- wrong tracking id prevents correlation with the delivery order.

## 5. Carrier trust boundary

### 5.1 GHTK

GHTK outbound requests use `deliveryOrder.id + "-" + currentTimeMillis` as partner id. Inbound verification compares the `hash` query parameter to configured client key by plain equality. Extraction parses `partner_id`, `label_id` and `status_id`, then `DeliveryOrderIdExtractors` parses the numeric prefix before `-`.

Runtime confirmed after fixing lane fixture configuration:

- missing hash → 400 required;
- wrong hash → 400 invalid;
- correct client-key hash → 200 and state mutation;
- wrong tracking id → 404.

This is bearer-equivalent shared-secret authentication, not payload signing. It is misleading to call it “no verification,” but equally misleading to call it signed webhook verification. Anyone who learns the configured client key can forge delivery-state transitions; there is no timestamp, nonce, payload signature or durable event id in the verification path. Rotating the unrelated webhook secret setting does not affect GHTK verification.

### 5.2 ViettelPost and 247Express

Artifact shows similar exact-equality shared-token verification:

- ViettelPost compares `Token` header or body token to configured client key;
- 247Express compares payload `ApiKey` to configured key.

Neither has visible payload signing/timestamp/nonce in the inspected verification methods.

### 5.3 SPX

SPX computes an HMAC-style check sign using app id, timestamp, random number and serialized payload. This is structurally stronger. The inspected method does not visibly enforce timestamp freshness or store a durable replay key. Deep SPX runtime behavior remains untested.

### 5.4 State mutation and idempotency

Ecommerce callback processing requires both parsed delivery order id and exact tracking id. That is a useful correlation control. Once current entity status is DELIVERED, entity mutation is protected. Runtime confirmed a DELIVERED fixture did not regress to CANCELLED or mutate to unknown status.

However pre-DELIVERED valid backward transitions are possible, terminal-state protection does not stop history insertion, and no unique callback transaction key is visible. The runtime lane's history query failed with an SQL column error, so history duplication/regression evidence is inconclusive. Do not overclaim exact replay safety.

## 6. Declaration and warehouse scan pipeline

### 6.1 Declaration partial-write and retry corruption

`saveDeliveryOrderProduct` writes product, warehouse-product, deliverable-product, price, order, order history, order-product, delivery-order, recipient, delivery-order-product and delivery-order-history rows in separate repository calls. There is no visible transaction boundary.

Runtime confirmed:

1. valid declaration returned HTTP 500 `java.lang.IllegalArgumentException`;
2. delivery order row persisted as `DECLARED_AT_INPUT_WAREHOUSE` and an ecommerce order was created;
3. replaying the same payload rewrote the existing row's `order_id` from 9 to 10;
4. the first order lineage was orphaned;
5. the response remained 500.

The observed exception root cause was `ThreadLocalRandom` bound-positive failure in random input-warehouse selection. This is partly a master-data readiness failure, but the product defect is real: missing/empty operational configuration can produce partial commits and a false failure response after writes. Operators must reconcile by order code/database state, not by HTTP status alone.

### 6.2 Scan lanes

Barcode-scan endpoints can create or mutate delivery orders for rejected/photo-required/sensitive lanes. Sensitive normalization writes a false metadata flag but, when already normalized, still writes a history row and saves the entity. These are operational history-noise risks rather than critical defects by themselves.

### 6.3 Allocation

Allocation has two modes:

- scan allocation with no explicit weight updates the existing input delivery order and customer recipient linkage;
- weighted allocation creates a consolidated delivery-order item order, copies products, computes freight cost, writes history and, for known customers, creates a pending accounting debit balance change.

Important artifact facts:

- repeated allocation is not naturally idempotent because the weighted path creates a new output order/item on each invocation;
- blank/nonexistent customer codes are interpreted as unknown-customer cases and `createCustomerIfNotExits` can create a user rather than reject;
- known-customer allocation uses formula-calculated shipping cost;
- `shippingCost` is embedded as order total and also used to create the debt balance change;
- allocation failure messages are opaque bare 404s in runtime probes.

### 6.4 Accounting balance semantics

Accounting entity net balance is `creditBalance - debitBalance`. Therefore:

- `ADD` to a DEBIT account increases debit and lowers net balance — this correctly represents customer freight debt in ezydelivery's negative-is-debt convention;
- `SUBTRACT` from a DEBIT account reduces debit and raises net balance — this correctly represents debt payment.

The lane's initial sign concern should not be treated as a defect. The real defect is account existence/provisioning: accounting can save a pending balance change against account id `0` when no DEBIT/CREDIT account rows exist for the user, while `getEntityBalanceByTypeAndId` returns zero because no entity accounts exist. Thus allocation can appear successful while the debt never affects the customer-visible/net balance. This cross-plugin hazard inherits the accounting 0.3.9 phantom-account defect.

## 7. Shipping-rate formula boundary

Shipping cost is calculated as:

```java
shippingRate = executeUserFormulaByName(..., "shipping_rate_calculation", ...);
shippingCost = weightInKg.multiply(shippingRate).setScale(scale, RoundingMode.UP);
```

The default parameters include `weightInKg`, `price` and `shippingRate`. A user-specific formula row overrides the global formula for the same formula id/name. Before/after update event handlers optionally lock previously calculated delivery-order debt or recalculate user shipping costs.

Consequences:

- pricing is server-computed, a positive control;
- formula correctness is financial correctness;
- malformed formulas can break allocation or produce wrong prices;
- formula contents execute in accounting's Mozilla Rhino engine and therefore inherit the Rhino privilege/security boundary;
- per-user formula overrides are powerful money configuration and must be audited.

Runtime lane did not exercise shipping-rate execution or debt/QR/dunning. These remain explicit gaps.

## 8. Shipping-request conversion

Shipping requests capture recipient details and delivery-method preference. The state vocabulary visible in artifact is effectively two-state (`CREATED`, `PROCESSED`), which is too coarse to express validation failure, cancellation, partial fulfillment or conversion errors.

The admin endpoint `/user-shipping-requests/{id}/processed` only marks the request processed. Actual conversion is separate. The conversion endpoint validates weight and debt/VIP constraints but does not visibly validate:

- current shipping-request status;
- whether the request was already converted;
- whether the requested delivery method enum is supported;
- whether selected delivery-order items are in safe statuses.

If a delivery service is resolved, conversion creates a delivery order and delegates dispatch. If no service is resolved, the fallback path maps linkage and then updates selected input delivery orders to `DELIVERED`. A bogus/unknown delivery-method value may therefore falsely mark items delivered. This is artifact-strong but not runtime-confirmed; it is a priority rehearsal fixture.

## 9. Consolidation, weight update and transfer

`PUT /delivery-order-items/{id}/weight-in-kg` updates consolidated shipment weight and can delete/reallocate source delivery-order lines.

Artifact validation rejects negative weight but not zero weight. Zero weight can drive zero shipping cost and zero weight propagation while preserving products. The validator requires non-empty `deleteDeliveryOrderIds` in some paths but does not visibly prove ownership/state membership.

The cleanup loop in `updateDeliveryOrderItemWeight` overwrites `deleteProductIds`, `deleteOrderProductIds`, `deleteDeliveryOrderIds` and related variables per iteration instead of unioning them. Multiple delete ids can therefore leave cleanup only for the last iteration. `deleteOrderRecipient` is dereferenced without a visible null check after earlier writes. These defects can create partial cleanup/orphaned product/order lineage.

Runtime did not test this path. Treat as artifact-confirmed code defect with operational impact dependent on real multi-delete usage.

## 10. Appenders and automation

Runtime observed no ezydelivery appender settings rows after install. This supports the default-off operational posture. Important distinctions:

- eight normal data appenders inherit core default-off behavior;
- the custom new-item notification component is event-driven and has its own start/stop/restart controls;
- the custom notification handler initializes its token to the latest existing delivery-order id on first activation, so it skips historical rows rather than backfilling them;
- the keyword-index appender starts from token 0 and can backfill keyword state, but prefix fallback does not depend on it.

High-risk appenders:

### 10.1 Input-and-item status propagation

This appender consumes input delivery-order histories, maps old input orders to new item orders, sets every linked item order to the consumed status, copies tracking id/delivered timestamp when present, saves entities and writes histories. Its default page token is zero.

This can propagate arbitrary statuses produced by ecommerce/admin defects. It is useful for synchronization but unsafe without strict state validation and actor provenance. Histories are actorless/system-attributed.

### 10.2 Paid-debt processing

The appender filters payment-order histories, maps payment order ids to delivery-order item ids and creates accounting `SUBTRACT` DEBIT changes for `user_paid_delivery_order_shipping_cost`. Sign semantics are correct under accounting's credit-minus-debit net balance.

But dedupe is ineffective: existing source lookup is used only for logging; processing continues. Repeated PAID histories can therefore repeat pending payment effects unless checkpointing or downstream state prevents them. This is a financial integrity defect even though exact runtime replay was not tested.

### 10.3 Seller commission

The commission appender consumes delivery-order item history but reads current order status rather than the history event in key branches. This is the same current-vs-history mismatch pattern seen in ezypayment. Under arbitrary status oscillation, commission ledger entries can be wrong-signed, duplicated or thrown depending on current state. Existing ecommerce repository behavior reduces exact duplicates but does not provide a complete financial idempotency model.

### 10.4 Accounting ledger expense appenders

Package weight/ledger appenders directly construct accounting ledger entries. They depend on accounting appender ordering and formula/account setup. Incorrect enablement order or missing account metadata can create inconsistent operational expense evidence. Exact runtime ordering remains untested.

## 11. Vehicle, fleet and package operations

Vehicle records are soft-deleted by status, preserving vehicle rows and histories. That is a positive audit behavior. However:

- vehicle input validation is minimal: exact artifact validator requires license plate and max length; other operational vocabularies are not strongly validated there;
- detailed-status update accepts arbitrary strings rather than enforcing configured vehicle detailed statuses;
- package assignment validates the package label but not vehicle existence or package current state;
- assignment updates package and nested delivery-order statuses to `IN_TRANSIT_TO_CUSTOMS` immediately;
- bulk removal pairs vehicle/package lists positionally and can throw index errors when lengths differ;
- removing a package/vehicle resets package statuses toward `PACKED_AT_INPUT_WAREHOUSE` regardless of richer real-world state.

Runtime evidence did not provide exact vehicle junk payloads, so the lane's “junk status/type validation strict” positive claim is not integrated as proven. Artifact evidence points toward weak vocabulary validation.

## 12. Collaborator commissions, debt, QR and dunning

The plugin includes collaborator customer assignment, monthly commission statuses and settlement history surfaces. It also includes manual debt adjustment, QR-payment generation and OA outstanding-balance notification/retry surfaces.

Artifact facts:

- manual debt increment/decrement validation rejects negative values and requires at least one nonzero amount;
- manual debt operations create positive-only `ADD`/`SUBTRACT` pending balance changes;
- payment-order generation reads net balance and creates a payment order only when balance is negative;
- payment-order creation is not atomic: products/order/mappings are separate writes, and failure can leave partial rows;
- QR/dunning flows were not runtime-tested in this deep dive.

Do not treat debt collection as reliable until account provisioning, payment processing and replay behavior are rehearsed end-to-end.

## 13. Positive controls that matter

The evidence is not uniformly negative. Important positive controls are:

- admin APIs are authenticated and feature-gated;
- web customer API absence reduces direct public attack surface;
- shipping prices are server-computed through formulas rather than client-submitted;
- exact tracking-id match is required before callback mutation;
- DELIVERED entity mutation is protected in runtime;
- declaration input validation rejects negative quantity and non-positive weight;
- manual debt adjustment rejects negative increment/decrement;
- vehicles are soft-deleted with history rather than hard-erased;
- SPX uses stronger HMAC-style verification than the shared-secret-only services.

## 14. Independent cross-check corrections

Independent lanes were used as inputs, not publishable truth. Parent spot-checks corrected these decisive points before integration:

1. The 0.7.9 max-days cutoff is bypassed when value is zero/unset; it does not disable prefix lookup.
2. Prefix lookup queries delivery orders directly; keyword indexing is separate.
3. Migration drops primary keys but no tables; unique-key counts must be stated precisely by script scope.
4. The custom new-item notification handler is not a normal core data appender and does not simply inherit the same default-off semantics.
5. Paid-debt dedupe is not effective: existence lookup logs but does not skip.
6. Runtime vehicle “junk validation” evidence lacked exact payloads and is not integrated as a positive control.
7. Runtime callback history evidence is inconclusive because the SQL history probe failed; terminal entity protection is confirmed, history safety is not.
8. GHTK shared-key comparison is weak bearer-equivalent verification, not “no verification,” but it is also not payload signing.

Lane reports are preserved with the raw evidence under:

- [ezydelivery-07x-artifact-migration-crosscheck-2026-12-10.md](ezydelivery-07x-artifact-migration-crosscheck-2026-12-10.md)
- [ezydelivery-07x-crosscheck-matrix.json](ezydelivery-07x-crosscheck-matrix.json)
- [ezydelivery-07x-supplemental-delta-2026-12-10.md](ezydelivery-07x-supplemental-delta-2026-12-10.md)
- [ezydelivery-0.7.9-runtime-crosscheck-2026-12-10.md](ezydelivery-0.7.9-runtime-crosscheck-2026-12-10.md)
- [ezydelivery-0.7.9-runtime-crosscheck-matrix.json](ezydelivery-0.7.9-runtime-crosscheck-matrix.json)
- [runtime-evidence-ezydelivery-2026-12-10/](runtime-evidence-ezydelivery-2026-12-10/)

## 15. Operational guidance before production-like use

Minimum compensating controls before any real freight operation:

1. Configure all master data before accepting declarations: default shop, country, warehouses, receivers, currencies and delivery services.
2. Treat HTTP 500 as ambiguous and reconcile declarations by delivery order code/database state.
3. Configure a positive max-days prefix lookup value explicitly; do not rely on zero/unset for collision protection.
4. Use strong random carrier callback keys; restrict ingress by network/IP allowlist where carrier support permits; monitor callback history.
5. Do not enable status/financial appenders blindly. Enable them in a controlled order after confirming accounting accounts, formulas and test fixtures.
6. Verify that every customer has proper accounting CREDIT/DEBIT accounts before allocation; audit zero-account pending changes.
7. Treat formula editing as privileged financial administration; audit Rhino script contents and restrict admin access.
8. Disable or reverse-proxy-protect shipping-request conversion paths until delivery-method/state validation is understood.
9. Back up before migration because primary-key rebuilds and cross-plugin core-table alteration are operationally significant.
10. Run a full scan→declare→allocate→weight-update→shipping-request→callback→payment→dunning rehearsal before production use.

## 16. Explicitly unresolved

The following remain open rather than guessed:

- runtime behavior of positive/zero max-days prefix filtering end-to-end;
- callback history duplication/regression behavior;
- shipping-rate formula execution and debt effects in a correct account-provisioned fixture;
- missing-account phantom debt behavior in ezydelivery allocation specifically;
- bogus delivery-method conversion causing false DELIVERED states;
- PROCESSED shipping-request reuse/conversion idempotency;
- multi-delete weight-update cleanup corruption end-to-end;
- SPX/ViettelPost/247Express deep runtime verification;
- collaborator commission settlement correctness under arbitrary status oscillation;
- QR payment generation content/rail and OA dunning behavior;
- border-gate master-data ownership;
- real carrier integration behavior — no real provider credentials or external calls were used.
