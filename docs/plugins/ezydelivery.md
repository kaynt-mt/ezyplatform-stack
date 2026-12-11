# ezydelivery

Delivery operations — in reality a **cross-border freight-forwarding and consolidation platform**, not a carrier integration: customer delivery-order-code declaration and allocation, barcode-scan warehouse workflows (input/receiving/sensitive/photo-required/rejected), product-package consolidation with cargo-type flags, **shop vehicle fleet management with drivers, renters, border gates and inspection tracking**, collaborator networks with per-customer commission settlement, per-user formula-driven shipping rates, debtor management with QR-payment generation and OA outstanding-balance dunning — the shape of a **Vietnam–China consolidation freight forwarder** (mua hộ / ký gửi) digitized end to end.

- **Marketplace version on core 1.6.3:** `0.7.9` · **Verified:** 2026-11-30 endpoint/schema inventory on sandbox; artifact/runtime deep dive cross-checked on core 1.6.3 on 2026-12-10 (deps ecommerce, accounting, ezyarticle — all active).
- **Controlling deep dive:** [../research/ezydelivery-deep-dive-2026-12-10.md](../research/ezydelivery-deep-dive-2026-12-10.md) — artifact diff, migration evidence, carrier trust boundary, declaration/allocation integrity, formula/debt integration, appenders, vehicle/fleet validation and corrected runtime verdicts.
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); endpoint/schema extraction, isolated sandbox probes, artifact/bytecode comparison and independent-lane cross-checks. **Operational posture: unsafe for production-like freight/money use without compensating controls** — declaration can partial-write then return 500, allocation/debt depends on fragile accounting account provisioning, carrier callbacks are weakly authenticated for several providers, and most automation is off until explicitly enabled.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Scale | measured | **113 admin API methods in exact 0.7.9 artifact scan — 4th-largest admin surface in the ecosystem** (after ecommerce 341, ezyarticle 135, task 119); 39 admin pages; 8 own tables / 178 columns — but see the architecture note: **the delivery-order core entities live in ecommerce tables** |
| **Delivery-order-code lifecycle** | ✅ routes | 14 `delivery-order-codes` routes: declare (`add`, `add-code`), validate, allocate to customers, per-state declaration lanes — **sensitive** (`/sensitive/add`), **photo-required** (`/photo-required/add`), **rejected** (`/rejection/add`), with `change-sensitive-to-normal` reclassification |
| **Barcode-scan warehouse workflow** | ✅ routes + pages | admin pages `/scan-delivery-order-codes` (probe → 200) + `/scan-product-package-codes`; scan lists: `scanned-input-delivery-order-codes`, warehouse movement `PUT /product-packages/{label}/scan-into-receiving-warehouse`; **ships `success.mp3`/`error.mp3` scan-feedback audio** — handheld/barcode-scanner UX confirmed |
| Order-code allocation model | ✅ routes | `POST /delivery-order-codes/allocate` + `DELETE .../allocate/{id}` — codes are declared (by customer or staff) then **allocated/matched to customer accounts**; `order-code-allocation-customers` (4 routes incl. exportable, per-customer code lookup) + `unknown-customer-delivery-order-codes` orphan lane + `customer-delivery-order-codes` per-customer view + `user-allocated-delivery-order-codes` — a **declare-then-match pipeline** for parcels arriving with only a code |
| Multi-state code lanes | ✅ routes | `all-delivery-order-codes`, `mapped-delivery-order-codes`, `rated-delivery-order-codes`, `customer-at-domestic-warehouse-delivery-order-items` — full-funnel views from declaration through rating |
| **Customer weight/billing tracking** | ✅ routes | `customers/{code}/total-delivery-order-item-weight-in-kg`, `delivery-order-items/weight-in-kg`, `delivery-order-codes/total-weight-in-kg` (probe → 200 `0`), `product-packages/total-weight-in-kg`, `shops/{id}/total-product-weight-in-kg` — **weight is the billing unit everywhere**, consistent with the weight-tiered shipping formula |
| **Per-user formula-driven shipping rates** | ✅ probed | `GET/PUT /users/{id}/shipping-rate` (probe → 200 `{"shippingRate":20000,...}`); ezydelivery user records carry `shippingRateCalculationFormulaId`+the actual formula — **rates computed through the accounting plugin's JavaScript formula engine** (verified: `shipping_rate_calculation` = weight-tiered JS seeded with `created_using_plugin='ezydelivery'`); `PUT /users/{id}/calculating-shipping-type` switches calculation mode |
| Shipping-rate tables with discounts | ✅ schema | `ezydelivery_user_shipping_rates` + `ezydelivery_delivery_order_shipping_rates` — `original_shipping_rate`/`shipping_rate`/`discount_amount`/`discount_percent` per currency, both history-audited; per-order overrides `GET/PUT /delivery-orders/{id}/shipping-rate` |
| **VIP customer tiers** | ✅ routes | `PUT /users/vip` + `PUT /users/{id}/vip`; user API exposes `vipCustomer` flag (probe verified in response shape) |
| **Debtor management + QR payment** | ✅ routes | `PUT /users/{id}/debt` + `POST /users/{id}/generate-payment-qr-code` + `POST /shipping-requests/debt-payment-qr-code` (web artifact) — customers run freight **debt balances** settled by QR transfer |
| **OA outstanding-balance dunning** | ✅ routes | `POST /users/sent-oa-outstanding-balance-notice` + `-results` + `/users/{id}/send-oa-outstanding-balance-notice/extension` + `POST .../failed-users/extension` — **bulk dunning campaigns over ezyoa** (Official Account messaging) with per-user retry for failures |
| New-item notifications | ✅ routes | `POST /users/{id}/send-new-delivery-order-item-notification` + **appender control** `PUT /settings/new-delivery-order-item-notification-appender/start|stop|restart` — a **background data-appender** pushes arrival notifications, operator-controllable |
| **Product-package consolidation** | ✅ routes + schema | `product-packages` CRUD + `scan-into-receiving-warehouse` + printable labels + per-package delivery-order-code listing; `ecommerce_product_packages` (26 cols) carries **`weight_in_gram` + dimensions in millimeters + 9 cargo-type flags** (`fragile`, `luxury`, `liquid`, `agricultural`, `food`, `dried_food`, `short_shelf_life`, `requiring_proper_orientation`, `document`) + `current_warehouse_id` + `package_label` — consolidation-shaped parcels |
| **Shop vehicle fleet management** | ✅ schema+routes | `shop-vehicles` 15 routes + **`ezydelivery_shop_vehicles` 48 columns**: owner/driver/renter as three distinct parties (each with name/phone/email/address/identifier), `license_plate_number` indexed, `vehicle_type`/`cargo_type`/`load_capacity_in_kg`/`number_of_seats`, **inspection tracking** `last/next_inspection_at`+`inspection_expiry_months`, packing address with full VN geography — and **`from_border_gate_id`/`to_border_gate_id`: vehicles run cross-border routes** |
| Vehicle loading workflow | ✅ routes | `POST /shop-vehicles/{id}/add-product-package` + package list/remove + `packing-province` update + `detailed-status` — packages load onto vehicles for line-haul; vehicle medias attached (`vehicleId/medias` PUT/GET/DELETE) |
| Vehicle audit | ✅ schema | `ezydelivery_shop_vehicle_histories` 51 cols — **full denormalized snapshot per action** incl. `media_id`, indexed `do_action`; list endpoint `/shop-vehicles/histories` |
| **Collaborator (sales-agent) network** | ✅ routes | `shop-collaborators` CRUD + `collaborators/add` + `collaborator-overviews`; collaborators **own customer portfolios**: `/shop-collaborators/{id}/customers` add/list/update/remove + `customer-weights` — freight volume attribution per collaborator's customers |
| **Collaborator commission settlement** | ✅ routes | `/shop-collaborators/{id}/commissions/{year}` + `/year-list` + `/{year}/{month}/status` PUT + `shop-collaborator-commission-histories` — monthly commission accrual with approval-status lifecycle; commission formula seeded in accounting (`seller_commission_rate_calculation_per_customer_delivery_order_item`) |
| **Shop agencies** | ✅ routes+pages | `shop-agencies` + `all-shop-agencies` + per-agency `members` + `exportable-data-fields-templates` config; pages `/shop-agencies/add` `/{id}/edit` `/{id}/product-packages` — agencies are freight-receiving depots (backed by `ecommerce_shop_agency_members` polymorphic membership) |
| **Shipping-request intake → delivery-order conversion** | ✅ routes+schema | `user-shipping-requests` 4 routes: list + **`create-delivery-order`** + `create-delivery-order-from-delivery-order-ids` (consolidation merge!) + `processed` status; `ezydelivery_user_shipping_requests` 30 cols — full recipient identity + **both id and denormalized name columns for country/province/district/ward** + `recipient_postal_code` + `recipient_customer_code` + `expected_delivery_time` + `delivery_method` |
| Customer validation + receivers | ✅ routes | `POST /customers/{customerCode}/validate`, `POST /delivery-order-codes/{orderCode}/validate` + `GET /receivers/{customerCode}` (probe unknown code → correct 404) — customer-code keyed identity throughout |
| Customer transfer of items | ✅ routes | `PUT /delivery-order-items/{id}/delivery-order-codes/transfer-customer` — reassign items between customers |
| Printable/exportable operations | ✅ routes | `printable` endpoints on delivery-order-codes, created-delivery-orders, codes-in-items, product-packages + `exportable` on codes/allocation-customers — **print-label and spreadsheet-export heavy warehouse ops** |
| Weight correction | ✅ routes | `PUT /delivery-order-items/{id}/weight-in-kg` + `/delivery-orders/{id}/weight-in-kg` — measured-weight correction workflow (billing-accurate weighing at warehouse) |
| Settings surface | ✅ routes | 7 settings routes: `delivery-order-code-input`, `external-shipment-tracking-service`, `order-code-allocation`, `vehicle`, notification-appender lifecycle |
| Extension points (SPI) | 🫙 artifact-only | JAR carries `AccountingUserFormulaBeforeUpdateEventHandler`/`UpdatedEventHandler` — hooks guarding accounting-formula edits; `Express247DeliveryService` — a carrier-service implementation skeleton |
| End-user web surface | 🫙 artifact-only | old-artifact extraction lists 14 web-plugin routes (`/track-shipment`, `/shipping-requests` CRUD, `/user/delivery-order-codes`, customer-commissions) — **none registered in the current sandbox web lane** (see Known gaps) |

### What ezydelivery does NOT do

| Gap | Status |
|---|---|
| Carrier API booking | 🫙 partial carrier SPI implementations | 0.7.9 ships ViettelPost/GHTK/SPX/247Express-facing service classes and a ViettelPost sync appender, but inbound verification is shared-secret equality for GHTK/ViettelPost/247Express and SPX HMAC freshness/replay is unresolved. Live carrier flow remains unverified because real credentials are required. **The plugin still primarily digitizes the forwarder's own operations** |
| End-user web routes live | ❌ on sandbox — zero ezydelivery web-lane routes in runtime extraction; web module ships them per artifact, so activation/registration differs — see Known gaps |
| GPS/real-time vehicle tracking | ❌ — no location telemetry tables or endpoints; tracking means scan events, not GPS |
| Proof-of-delivery capture | ❓ — media attachments exist on codes/vehicles but no dedicated POD flow verified |

---

## Complete endpoint inventory

Exact artifact scan finds 113 admin API methods + the runtime-extracted admin surface; 39 admin page routes. Earlier “115” was extraction-method-dependent and is corrected by the 0.7.9 deep dive. **No web-lane routes registered on the sandbox** (artifact-only — see Known gaps). Admin mount prefix `/ezydelivery/api/v1/`; admin pages under `/ezydelivery/`.

### Delivery order codes — declaration + lifecycle (14)

| Method+Path | Purpose |
|---|---|
| `GET /delivery-order-codes` | list/search codes |
| `POST /delivery-order-codes/add` · `/add-code` | declare codes |
| `POST /delivery-order-codes/{orderCode}/validate` | validate before acceptance |
| `DELETE /delivery-order-codes/{id}` | remove |
| `POST /delivery-order-codes/sensitive/add` · `PUT /{id}/change-sensitive-to-normal` | sensitive-goods lane (customs-relevant!) |
| `POST /delivery-order-codes/photo-required/add` | photo-required lane |
| `POST /delivery-order-codes/rejection/add` | rejection lane |
| `GET /delivery-order-codes/exportable` · `/printable` · `/total-weight-in-kg` | ops outputs |
| `GET /scanned-input-delivery-order-codes` | scan-inbox lane |
| `PUT /delivery-order-codes/{deliveryOrderCode}/medias/{mediaId}` | media attachment |

### Allocation + customer matching (9)

`POST /delivery-order-codes/allocate` · `DELETE .../allocate/{id}` · `GET /order-code-allocation-customers` `/exportable` `/total-weight-in-kg` `/delivery-order-code-by-id` · `GET /unknown-customer-delivery-order-codes` · `GET /customer-delivery-order-codes` · `GET /user-allocated-delivery-order-codes` · `GET /all-delivery-order-codes` · `GET /mapped-delivery-order-codes` · `GET /rated-delivery-order-codes`

### Customers + receivers (4)

`POST /customers/{customerCode}/validate` · `GET /customers/{customerCode}/delivery-order-item-ids` · `GET /customers/{code}/total-delivery-order-item-weight-in-kg` · `GET /receivers/{customerCode}`

### Delivery order items + orders (8)

`GET /delivery-order-items` · `DELETE /delivery-order-items/{id}` · `PUT .../weight-in-kg` · `GET .../weight-in-kg` · `PUT /delivery-order-items/{id}/delivery-order-codes/transfer-customer` · `GET/PUT /delivery-orders/{id}/shipping-rate` · `PUT /delivery-orders/{id}/weight-in-kg` · `GET /customer-at-domestic-warehouse-delivery-order-items` · `GET /delivery-order-codes-in-items/printable`

### Order creation + shipping requests (6)

`POST /create-delivery-order` · `GET /created-delivery-order/printable` · `GET /user-shipping-requests` · `POST /user-shipping-requests/{id}/create-delivery-order` · `POST .../create-delivery-order-from-delivery-order-ids` · `PUT .../processed`

### Product packages (9)

`POST /product-package/create` · `GET /product-packages` · `DELETE /product-packages` `/{id}` · `GET /product-packages/{id}/delivery-order-codes` · `PUT /product-packages/{label}/scan-into-receiving-warehouse` · `GET /product-packages/printable` `/total-weight-in-kg` · `PUT /product-packages/status`

### Shop vehicles (15)

`POST /shop-vehicles/add` · `GET /shop-vehicles` · `DELETE /shop-vehicles` `/{id}` · `PUT /shop-vehicles/{id}` · `GET /shop-vehicles/histories` · `PUT .../detailed-status` `/packing-province` · `POST /shop-vehicles/{id}/add-product-package` · `GET/DELETE /shop-vehicles/{id}/product-packages[/{packageId}]` · `DELETE /shop-vehicles/product-packages` · `GET/PUT/DELETE /shop-vehicles/{vehicleId}/medias[/{mediaId}]`

### Collaborators + commissions (12)

`POST /collaborators/add` · `GET /collaborators` `/collaborator-overviews` · `PUT/DELETE /shop-collaborators/{id}` · `GET/POST /shop-collaborators/{id}/customers[/add]` · `PUT/DELETE .../customers/{customerId}` · `GET .../customer-weights` · `GET /shop-collaborators/{id}/commissions/{year}` `/year-list` · `PUT .../commissions/{year}/{month}/status` · `GET /shop-collaborator-commission-histories`

### Users (delivery customers) (15)

| Method+Path | Purpose |
|---|---|
| `GET /users` | list (probe → 200, exposes balance + shippingRate + formula + vipCustomer) |
| `PUT /users/vip` · `PUT /users/{id}/vip` | VIP tier management |
| `GET/PUT /users/{id}/shipping-rate` | per-user rate override |
| `PUT /users/{id}/calculating-shipping-type` | rate-calculation mode |
| `PUT /users/{id}/debt` | debt adjustment |
| `POST /users/{id}/generate-payment-qr-code` | QR payment generation |
| `PUT /users/{id}/display-name` `/phone` `/other-phone-numbers` | identity maintenance |
| `POST /users/{id}/send-new-delivery-order-item-notification` | manual arrival notify |
| `POST /users/sent-oa-outstanding-balance-notice` · `GET ...-results` | OA dunning campaign + results |
| `POST /users/sent-oa-outstanding-balance-notice/failed-users/extension` · `/users/{id}/send-oa-outstanding-balance-notice/extension` | dunning retry paths |

### Agencies + shops + settings (13)

`GET /shop-agencies` `/all-shop-agencies` · `GET /shop-agencies/{id}/members` · `PUT .../exportable-data-fields-templates` · `GET /shops/{id}/total-product-packages` `/total-product-weight-in-kg` · `PUT /settings/delivery-order-code-input` `/external-shipment-tracking-service` `/order-code-allocation` `/vehicle` · `PUT /settings/new-delivery-order-item-notification-appender/start` `/stop` `/restart`

### Admin pages (39)

`/scan-delivery-order-codes` (probe → 200) `/scan-product-package-codes` · `/delivery-order-codes` `/{id}` `/all-delivery-order-codes` `/allocate-delivery-order-codes` `/order-code-allocation-customers/delivery-order-codes` `/unknown-customer-delivery-order-codes` `/rejected-` `/photo-required-` `/sensitive-delivery-order-codes` · `/delivery-order-items` `/{id}` · `/shipping-requests` `/{id}` `/{id}/create-delivery-order` · `/product-packages` `/{id}` · `/shop-vehicles` `/add` `/{id}` `/{id}/edit` `/{id}/add-product-packages` `/{vehicleId}/histories/{historyId}` · `/collaborators` `/{id}` · `/shop-agencies` `/add` `/{id}` `/{id}/edit` `/{id}/product-packages` · `/users` `/{username}` `/{username}/delivery-orders/{deliveryOrderId}` `/users/sent-oa-outstanding-balance-notice-results` · `/delivery-services` `/settings` — plus scan-feedback audio assets.

---

## Entity model — 8 own tables (178 cols) + the ecommerce core it operates on

Extracted from sandbox `information_schema`. **Architectural key: the delivery orders, order items, packages, agencies and warehouses this plugin manipulates are ecommerce tables** (`ecommerce_delivery_orders`, `ecommerce_product_packages`, ...); ezydelivery's own 8 tables carry only what ecommerce lacks — vehicles, shipping rates, shipping requests.

**Fleet (the biggest entity):**
- **`ezydelivery_shop_vehicles`** (48 cols) — PK `id`; `shop_id` (MUL) + `agency_id` + `warehouse_id` scoping. **Three distinct parties per vehicle**: owner (`owner_user_id`/`owner_admin_id` polymorphic + denormalized `owner_name/email/phone_number/address/identifier`), driver (same shape + `main_driver_admin_id`/`main_driver_user_id` MUL), renter (full third set) — vehicles can be owned, driven and rented by different people. `license_plate_number` varchar(12) MUL. **`from_border_gate_id`/`to_border_gate_id` — cross-border route endpoints.** Packing origin: full geography `packing_country_id` (MUL)/`province/district/ward_id` + `packing_address_number`/`packing_address`. Cargo: `vehicle_type` MUL, `cargo_type`, `load_capacity_in_kg`, `number_of_seats`. Compliance: `inspection_expiry_months`, `last_inspection_at`/`next_inspection_at`. Dual status: `status` + `detailed_status` (route `PUT .../detailed-status` implies a sub-state machine).
- `ezydelivery_shop_vehicle_histories` (51) — full-row snapshot per `do_action` (MUL) incl. `media_id` and actor columns — among the widest audit rows in the ecosystem.
- `ezydelivery_shop_vehicle_product_packages` (10) — vehicle↔package loading manifest with own `status` per loaded package + full actor audit (`added_by`/`updated_by` admin+user each indexed).

**Shipping rates:**
- `ezydelivery_user_shipping_rates` (11) — per-`user_id`+`currency_id`: `original_shipping_rate`/`shipping_rate`/`discount_amount`/`discount_percent decimal(10,2)` — negotiated-rate model with discounting; audited in `ezydelivery_user_shipping_rate_histories`.
- `ezydelivery_delivery_order_shipping_rates` (11) — same shape per-`delivery_order_id` — order-level rate overrides after weighing; audited likewise. **Money columns again `char(85)` decimal-as-string, matching accounting.**

**Shipping requests:**
- **`ezydelivery_user_shipping_requests`** (30) — end-user delivery instructions: `shop_id` MUL, polymorphic `creator_admin/user`, **`for_entity_type`/`for_entity_id` — requests can attach to any plugin entity**; `delivery_method` MUL; recipient block = `recipient_customer_code` (the forwarder customer-code identity!) + names + phone + **full geography in both id and denormalized-name columns** (country→ward + `city_name` + `postal_code` + `detailed_address`) — built for international destinations where platform geography masters may not reach; `expected_delivery_time` MUL + `processed_at` intake pipeline.

**The ecommerce core it operates on** (extracted for relationship mapping — not ezydelivery-owned):
- `ecommerce_delivery_orders` (23) — `order_id` MUL → commerce order; `order_code` + `order_id_text_8`/`order_id_text_12` short-scan keys; `tracking_id`; `from_warehouse_id`; sender block; `delivery_service_code` MUL; `delivery_order_type`; **`cod_amount` + `goods_amount_money` + `shipping_fee_payer` default `SENDER`** — COD-shaped freight; `parent_id` for split/consolidation hierarchies.
- `ecommerce_product_packages` (26) — the consolidation unit: `package_label` scan key, `current_warehouse_id` MUL, `weight_in_gram`+mm dimensions, **9 cargo-classification flags** (`fragile`/`luxury`/`liquid`/`food`/`agricultural`/`dried_food`/`short_shelf_life`/`requiring_proper_orientation`/`document`), `delivery_required` — customs/handling-relevant typing matching the sensitive/photo-required scan lanes.
- `ecommerce_delivery_order_histories` (16) — tracking events: `delivery_service_code`+`tracking_id`+`warehouse_id`+`shipper_name/phone`+`location`+`shipping_status`+`issued_at` — **scan-event sourcing**.
- `ecommerce_delivery_service_settings` (18) — carrier registry: `delivery_service_code` UNI, `api_url`, `callback_url`, `client_key`, `min_delivery_fee`, `handling_service` — where external carriers plug in (the `/delivery/callback/{deliveryServiceCode}` web routes verified in the web lane belong to this ecommerce surface).
- `ecommerce_shop_warehouses` (15) + `ecommerce_shop_agency_members` (7) — warehouse/agency scaffolding with VN geography.

**Relationship style:** platform standard — no FK constraints; logical references. The plugin reads/writes ecommerce entities by id; its own tables reference `delivery_order_id`, `user_id`, `vehicle_id`, `package_id` logically.

## Integration surfaces

- **Admin APIs:** the complete inventory above — automation-complete for warehouse ops, fleet ops, collaborator settlement, customer finance.
- **Admin pages:** 39 pages incl. two scan stations with audio feedback — a full operations back-office.
- **Web APIs:** none live on sandbox (artifact-only 14 routes — see Known gaps).
- **Data appenders:** `new-delivery-order-item-notification-appender` with start/stop/restart operator control — a verified background-processor surface.
- **Settings keys:** `delivery-order-code-input`, `external-shipment-tracking-service` (the hook point for carrier tracking integration!), `order-code-allocation`, `vehicle` — exact value shapes unverified (OQ-54).

## Composable behaviors

- **Depends on** ecommerce (orders, delivery-orders, packages, warehouses, agencies — the entire operational core), **accounting** (verified live: shipping-rate/commission/fixed-cost **formulas registered into `accounting_formulas`**; per-user rate overrides ride `accounting_user_formulas`; user balances are accounting accounts — the `balance` field in the delivery-users API), ezyarticle (artifact-declared; presumably for notification content templates).
- **Consumes** ezyoa for outstanding-balance dunning campaigns (OA message pushing with per-user retry) and arrival notifications.
- **Provides** the fulfillment layer for ecommerce orders: `POST /create-delivery-order` + shipping-request conversion bridge commerce checkout → physical freight. The `for_entity_type/id` polymorphism on shipping requests means any plugin can attach delivery instructions to its entities.
- **Extends** accounting's formula engine with domain pricing — the reference example of the cross-plugin pricing bus (see [accounting](accounting.md)).
- The old artifact ships `AccountingUserFormulaBeforeUpdateEventHandler` — ezydelivery **hooks accounting's formula-update events**, presumably to protect/validate its registered formulas (artifact-only).

## Known gaps + open questions

- **Web-lane absence root-cause corrected:** zero customer ezydelivery routes register because the six customer-facing API classes in `ezydelivery-web-plugin-0.7.9` carry `@Api` but neither `@Controller` nor `IRequestController`; they are dead unwired code. Treat end-user tracking/shipping-request APIs as absent until upstream fixes the annotations/interfaces. This is stronger evidence than the older transitive-accounting-dependency hypothesis.
- **Declaration/lineage integrity:** runtime confirmed declaration can persist rows and return HTTP 500 when random warehouse selection fails; exact replay can rewrite the delivery order to a fresh ecommerce order and orphan the original lineage. See the deep dive before building any automated declaration client.
- **Allocation/debt correctness:** allocation replay is not idempotent and nonexistent/blank customer codes can become unknown-customer user flows. Known-customer debt depends on accounting CREDIT/DEBIT account provisioning; missing accounts can make pending debt rows ineffective. QR/debt/dunning end-to-end remains untested.
- **Carrier trust boundary:** GHTK/ViettelPost/247Express inbound verification is shared-secret equality, not payload signing; SPX is stronger but timestamp freshness/replay remains unresolved. Callback history duplication is unresolved even though DELIVERED entity mutation is protected.
- **Shipping-request conversion:** artifact strongly indicates bogus/unsupported delivery-method handling can fall into a non-express path that marks input delivery orders DELIVERED, with weak current-state/reuse validation. Runtime confirmation is still open.
- **Weight correction:** artifact shows zero-weight acceptance and incomplete multi-delete cleanup loops; runtime confirmation is still open.
- End-to-end flow never executed: no complete scan→allocate→consolidate→load→deliver cycle run on the sandbox (empty tables, no seed data) — state machine vocabularies (`status`/`detailed_status` values, package status flow) remain partially unverified.
- `external-shipment-tracking-service` setting exists but what implements it (and whether carrier callbacks at `/delivery/callback/{code}` feed ezydelivery or only ecommerce) unverified.
- Border-gate master data: `from/to_border_gate_id` reference something — but no border-gate tables exist in either plugin's schema; presumably ecommerce or core geography-adjacent entities — unverified where gates are administered.
- Commission calculation inputs (weight? revenue? per-item?) — the formula `seller_commission_rate_calculation_per_customer_delivery_order_item` takes `weightInKg,price,defaultCommissionRate` but settlement math unverified end-to-end.
- QR-payment generation target (which bank/payment rail renders the QR) unverified — Vietnam VietQR-shaped but unconfirmed.
- Currency formatting anomaly: sandbox renders shipping rates as `20,000 USD` for value 20000 — formula outputs are VND-shaped (23,000/kg tiers) while the platform default currency is USD; **deployments must configure currency correctly or rates display wrong**.

## Evidence log — 2026-11-30

1. Complete route extraction: 115 admin API routes + 39 admin page routes from live route registrations (deduplicated, listed in full above); zero web-lane routes in the web extraction.
2. Schema extraction: 8 own tables / 178 columns + 9 related ecommerce tables cross-extracted from sandbox `information_schema` — details above.
3. `GET /ezydelivery/api/v1/users` → 200 live data: seeded `unknown_customer` carrying `shippingRate:20000`, `shippingRateCalculationFormulaId:1` + the full weight-tiered JavaScript formula inline, `vipCustomer:false`, `balance` — confirming the accounting-formula integration at runtime.
4. `GET /users/3/shipping-rate` → 200 `{"shippingRate":20000,...}`; `/delivery-order-codes/total-weight-in-kg` → 200 `0`; `/receivers/TEST` → correct 404; `/delivery-order-codes`, `/shop-vehicles`, `/product-packages`, `/collaborators`, `/user-shipping-requests`, `/shop-agencies`, `/all-delivery-order-codes`, `/order-code-allocation-customers`, `/shop-collaborator-commission-histories`, `/users/sent-oa-outstanding-balance-notice-results` all → 200 pagination envelopes.
5. Admin pages `/ezydelivery/scan-delivery-order-codes` → 200 authenticated.
6. Accounting cross-check: `GET /accounting/api/v1/formulas` shows `shipping_rate_calculation` (weight-tiered JS), `delivery_order_fixed_cost` (`weightInKg*11000`), `seller_commission_rate_calculation_per_customer_delivery_order_item` — all with `createdUsingPlugin='ezydelivery'`.
7. Web-lane ecommerce delivery surface (`/api/v1/delivery/calculate-fee`, `/delivery/callback/{serviceCode}`) probed — responds 200 but belongs to ecommerce, not ezydelivery.
8. Old artifact merge: web-plugin route annotations, SPI handler classes (`AccountingUserFormula*EventHandler`, `Express247DeliveryService`), menu keys and template counts merged from `6ed8dd6` artifact extraction.

[Back to the plugin index](README.md)

## Warehouse scan mutation verification — 2026-12-07

A minimal warehouse mutation is now live-verified on the operations-hub sandbox:

- `POST /ezydelivery/api/v1/delivery-order-codes/add-code` with a fresh probe code returned `200 {"status":"SCANNED_AT_INPUT_WAREHOUSE"}`.
- The same code immediately appeared in `GET /delivery-order-codes`, `/scanned-input-delivery-order-codes`, and `/unknown-customer-delivery-order-codes`, proving scan → delivery-order row persistence → unknown-customer lane placement.
- A fuller product declaration using guessed `customerCode:"buyer442146"` failed `500 IllegalArgumentException`; customer-code semantics and allocation remain unresolved. This is not yet an end-to-end allocate→consolidate→load→deliver loop, and carrier integration remains credential/upstream-boundary work.

### Product-declaration dependency boundary — 2026-12-07

The earlier `500 IllegalArgumentException` for product declaration is now root-caused from runtime logs: `ThreadLocalRandom.nextInt` fails with `bound must be positive` inside `AdminEzyDeliveryShopWarehouseService.randomInputDeliveryOrderFromWarehouseId`. The service randomly chooses from configured input warehouses; the sandbox has none, so declaration fails before customer-code validation/allocation semantics are exercised. A deep end-to-end declaration test must first create/configure a warehouse through supported admin APIs. Do not interpret the 500 as proof that the customer code was wrong.

### Deep declaration dependency chain — 2026-12-07

The declaration path has a hidden master-data dependency chain, verified by runtime logs and DB state:

1. A country-matched warehouse is required. Warehouse creation itself requires non-null phone/email at DB level even though the initial API error is only a generic persistence failure.
2. `inputDeliveryOrderCountryId` must be configured explicitly. The settings UI visually shows Vietnam as the first option but does not mark it selected when the actual value is unset.
3. The shop must be explicitly set as default; merely having shop id `1` is insufficient.
4. After those dependencies, declaration persists rows as `DECLARED_AT_INPUT_WAREHOUSE`, but still fails later if receiver master data is empty (`randomFakeDeliveryOrderReceiver`).

This exposes a serious upstream partial-write behavior: `POST /delivery-order-codes/add` can return HTTP `500` **after** creating the delivery-order row. Clients must reconcile by order code/id rather than assuming failure means no write.

### Declaration/allocation mutation verification — 2026-12-07

Once the dependency chain is satisfied, the mutation path is real:

- Declaration succeeds with `POST /delivery-order-codes/add` → `200 {"deliveryOrderIds":[4]}` and persists the declared row with customer code, quantity/weight and randomized amount.
- Allocation requires `deliveryOrderCodes`; passing only `deliveryOrderIds` returns `400 {"deliveryOrderCodes":"required"}` even though the field exists in the request model.
- Allocation succeeds with `POST /delivery-order-codes/allocate` → `200 {"deliveryOrderId":5}`; the source code moves to `DELIVERED_TO_RECEIVING_WAREHOUSE` and the unknown-customer lane links it to the new output delivery order.

However deep negative-path verification exposed major integrity defects:

- Replaying the exact same allocation returned `200 {"deliveryOrderId":6}` and created another output delivery order — allocation is not idempotent.
- Allocating with a nonexistent customer code also returned `200 {"deliveryOrderId":7}` and persisted an `UNALLOCATED_AT_WAREHOUSE` row rather than rejecting input.
- Earlier failures can return `500` after persisting declared rows. Therefore ezydelivery clients must reconcile state by order code/DB and cannot treat HTTP failure or success as a reliable boundary by itself.
