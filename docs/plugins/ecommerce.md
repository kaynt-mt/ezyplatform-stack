# ecommerce

The commerce core: catalog, shops, orders, checkout, vouchers, warehouses, commissions, affiliates, invoices — and the payment SPI that ezypayment builds on.

- **Version verified:** `1.6.0` (admin-plugin + web-plugin + socket-plugin) on core 1.6.1 — the version the stack manifest pins (moved up from 1.5.9). This deep-dive documents 1.6.0 behavior. **Drift note 2026-12-15:** the marketplace now serves `1.6.4` as latest, so the pinned 1.6.0 is no longer installable through the CLI `latest` download — the issue-48 drift recurring. Pinned 1.6.0 remains the tested version; `1.6.3/1.6.4` are artifact-only until the delivery matrix below passes. See [test-report.md](test-report.md) §pin-drift.
- **Verification date:** 2026-11-30, **re-verified 2026-12-10** (routes re-probed on the 1.6.1 sandbox) · **Environment:** sandbox compose project.
- **Method:** dev-first; route inventory from runtime logs, entity extraction from `information_schema`, selective bytecode analysis.

---

> **Round-2 transactionality correction (artifact cross-review, 2026-12-04):** ecommerce 1.6.0 does have real manual JPA transactions around voucher/affiliate redemption (`VoucherUsageTransactionalRepository`/`AffiliateTokenUsageTransactionalRepository`, including cancellation compensation), so older flat “no transaction boundary” claims are stale. Remaining exposure is narrower: order/order-item/recipient/history writes still appear individually saved outside one transaction, and no pessimistic-lock evidence was found for voucher oversell prevention. Concurrent-checkout race testing remains open. See [../verification/ezyplatform-1.6.3-runtime-runbook.md](../verification/ezyplatform-1.6.3-runtime-runbook.md) §12.

---

## December 2026 release delta — `1.6.1`/`1.6.2` (mixed: 🫙 artifact-only + partial ✅ runtime)

Marketplace latest is now `1.6.2`; the verified deep-dive below remains the `1.6.0` baseline. The artifact diff and official notes indicate:

- inventory-aware checkout now validates available quantity per size/color, and external inventory providers can take over through `InventoryManager` events (`ecommerce_fetch_inventory_manager`, `ecommerce_fetch_available_quantities`, `ecommerce_adjust_product_quantities`);
- expired orders can notify other plugins so reserved stock can be released;
- cart currency validation now rejects unknown or unpriced currencies instead of falling back silently — ✅ runtime-verified in the 2026-12-10 cockpit rehearsal (`currencyId: invalid` for inactive currency, `notFound` for unknown currency);
- product SEO/detail descriptions prefer product summaries and are capped around 160 characters;
- missing order/commission notification templates are skipped/logged instead of failing the whole action, and other plugins can publish through ecommerce's notification service;
- **operational risk:** the two order/warehouse stock appenders no longer override `defaultStarted()` in the 1.6.1+ bytecode. Do not assume native stock decrement jobs are started after upgrade/fresh install until the runtime verification queue confirms it.

A focused cockpit rehearsal verified the existing order → SePay manual-transfer → admin PAID approval path after upgrading to `1.6.2`, but it did **not** verify stock appenders, inventory SPI cutover, expired-order restocking, product rendering, or notification templates. Pin adoption remains blocked on those probes. See [../research/upstream-release-inventory-2026-12-10.md](../research/upstream-release-inventory-2026-12-10.md) and [../research/runtime-cockpit-release-verification-2026-12-10.md](../research/runtime-cockpit-release-verification-2026-12-10.md).

---


---

## Focused 1.6.2 deep dive — critical runtime findings (2026-12-10)

The full evidence report is [../research/ecommerce-deep-dive-2026-12-10.md](../research/ecommerce-deep-dive-2026-12-10.md), with independent artifact/migration and runtime cross-checks linked there. Operators should treat ecommerce 1.6.2 as **unsafe for real customers without compensating controls** until upstream fixes or site-level mitigations exist:

- **Critical — runtime-confirmed unauthenticated account takeover:** public quick checkout reuses an existing account by bare email/phone and, when ezylogin is installed, issues working access-token cookies for that account.
- **Critical — runtime-confirmed quick-order undercharge:** quantity 3 was recorded while total money remained one unit price.
- **Critical — runtime-confirmed admin order free-for-all:** arbitrary nonblank approve statuses write directly into both order `status` and `payment_status`; invalid transitions succeed; deletion is actorless and orphans child rows.
- **High — automation is off by default:** stock decrement/restock, expiry, delivery-order generation, payment-request and commission appenders do not run on fresh installs. The quantity appender does work once enabled with valid `PAID`/`UNPAID` semantics, but meaningless statuses such as `APPROVED` are accepted and never trigger inventory movement.
- **Positive control:** normal cart checkout is much stronger than quick checkout: server-side line price/quantity/discount validation and oversell/cross-user protections were runtime-confirmed. Do not extrapolate the quick-order compromise to the normal cart path.

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown

### Scale (runtime-measured, not estimated)

| Metric | Value | Evidence |
|---|---|---|
| Admin API routes under `/ecommerce/api/v1/` | **341 unique** | counted from admin-server.log route registrations |
| Total ecommerce-prefixed admin routes (incl. UI pages) | 442 | same source |
| Web-lane routes total (all plugins active) | 617 | web-server.log |
| Database tables `ecommerce_*` | **98** | information_schema |

### Domain areas (admin API route families, runtime-counted)

*Approximate family table from the first pass — superseded by the exact 47-family enumeration in the Complete endpoint inventory below (products 62, shops 37, product-categories 32, orders 20, vouchers 12, delivery-orders+services 17, affiliate-tokens 9, shop-sellers+agencies 17, geography 32, currencies+exchange-rates+banks 19, warehouses+price-lists 18, payment-services 5). Kept for the narrative shape; trust the inventory for numbers.*

| Family | Routes | What it covers |
|---|---|---|
| products | 62 | catalog CRUD, media, colors, materials, sizes, prices, inventory |
| shops | 37 | multi-merchant shops, branches, agencies, sellers |
| product-categories | 32 | taxonomy incl. i18n |
| orders | 20 | order lifecycle, histories, recipients |
| vouchers | 12 | discount vouchers incl. commission-type vouchers |
| delivery-orders + delivery-services | 17 | fulfillment/delivery pipeline |
| affiliate-tokens | 9 | affiliate tracking |
| shop-sellers + shop-agencies | 17 | seller commissions, agency hierarchy |
| countries/provinces/districts/wards/administrative-units | 32 | Vietnam-shaped administrative geography built in |
| currencies + exchange-rates + banks | 19 | multi-currency + bank directory |
| warehouses + price-lists (+products) | 18 | inventory warehousing, wholesale price lists |
| payment-services | 5 | payment provider configuration (see ezypayment deep-dive) |

### Key behaviors

| Feature | Status | Evidence |
|---|---|---|
| Order status machine: `DRAFT → WAITING_FOR_PAYMENT → WAITING_FOR_CONFIRMATION → PAID` + `UNPAID/PAYMENT_ERROR/EXPIRED/REJECTED/INVALIDATED/DELETED` | 🫙 | `OrderStatus` enum constants + `APPROVED_STATUSES`/`PAYABLE_STATUSES` groupings (ecommerce-sdk 1.6.0) |
| Payment SPI (`org.youngmonkeys.ecommerce.service.PaymentService`) | 🫙 | interface with `verifyPaymentRequestParameters`, `extractPaymentOrder`, `verifyPaymentResult`, `getCode`, `convertVerifyExceptionToResponse`, `getPaymentOrderNotFoundResponse` — the extension point ezypayment's SePay/Pay2S/etc. implement |
| Payment verification pipeline | 🫙 | `WebPaymentCallbackController` — full analysis in [ezypayment deep-dive](ezypayment.md); idempotency-aware metadata storage, approve/reject order + `OrderActionEvent` |
| QR-code generation for orders | ✅ route registered | `POST /ecommerce/api/v1/orders/{orderId}/generate-payment-qr-code`; ZXing jars (`core-3.5.3`, `javase-3.5.3`) ship in the web plugin — QR rendering built in |
| Admin APIs live and correct | ✅ | probed `orders/products/shops/vouchers/warehouses` list endpoints — all `200` with proper pagination envelope `{"items":[],"pageToken":{"next","prev"},"continuation":{"hasNext","hasPrevious"},"count","total"}` |
| Vietnam geography masterdata | ✅ | tables `ecommerce_countries/provinces/districts/wards/administrative_units` exist; 36 admin routes for them |
| **Web-lane storefront APIs mount via the graphql plugin's scan — automatic** | ✅ | **Verified end-to-end 2026-11-30:** without graphql installed, the web lane shows only product detail + payment routes. **After installing graphql 0.3.2, the complete storefront API surface mounted automatically** — `POST /api/v1/checkout`, shopping-cart products add/update/delete, `POST /api/v1/orders/create`, `create-payment-url`, `create-waiting-to-confirm`, order status/delivery/QR endpoints, full product catalog APIs, shop/branch endpoints, account order pages. Zero configuration — the default `packages_to_scan` in graphql covers ecommerce controllers (see [graphql deep-dive](graphql.md), OQ-013) |

### Integration fact: storefront REST exposure requires the graphql plugin

The ecommerce web plugin ships cart/checkout/order controllers, but they only mount when the **graphql plugin is installed** — its `WebGraphQLControllerConfig` scans `org.youngmonkeys.ecommerce.web.controller.{view,api}` by default at startup and registers the routes. Verified sequence on the sandbox: ecommerce-only → no storefront APIs; +graphql → full storefront APIs. No properties editing needed for the default case; custom controller packages can be added via `graphql.packages_to_scan` override in `web/plugins/graphql/resources/graphql.properties`.

### What ecommerce does NOT do

| Gap | Evidence |
|---|---|
| No payment provider implementations itself | providers live in ezypayment; ecommerce defines only the SPI + settings storage |
| No shipping-carrier API integrations in scanned inventories | delivery pipeline is internal tracking (statuses, warehouses), not carrier-booked shipping |

## Complete endpoint inventory

**Counting convention:** runtime-extracted route registrations, deduplicated by exact method+path. **341 admin API routes** under `/ecommerce/api/v1/`, grouped below into 47 first-segment families (rolled up into 10 domain sections) — **every one of the 341 is accounted for**. Large families list all routes in compact notation (a row like `PUT .../activate` `/deactivate` counts as 2 routes; `(n)` gives exact route counts). **Web lane:** ~74 core ecommerce storefront routes at root-mounted `/api/v1/` (no plugin prefix — they mount through the graphql plugin's controller scan, see the activation section).

### Admin lane — `/ecommerce/api/v1/` (341)

#### Catalog — products family + variant companions (76)

**`/products` family proper — 62 routes.** Compact notation below; `X/Y` on one path counts as 2 routes, `(n)` marks exact route counts per row-group.

| Method+Path | Purpose |
|---|---|
| `POST /products/add` · `GET /products` `/search` `/suggest` `/export` · `PUT/DELETE /products/{id}` · `DELETE /products` (bulk) — **8 routes** (there is no `GET /products/{id}` — single-product read is absent; the matrix/description/media GETs serve that role) | product CRUD, bulk delete, export |
| `PUT /products/publish` `/draft` `/archive` `/coming-soon` `/stop-selling` `/update-status` `/update-type` (7) | lifecycle status machine |
| `PUT /products/discount` `/cancel-discount` `/prices` `/quantities` (4) | bulk pricing/inventory ops |
| `GET /products/{id}/histories` · `POST .../make-a-copy` · `PUT .../display-order` · `GET .../price` (4) | audit, duplication, ordering |
| `GET/PUT /products/{productId}/description` (2) | rich description |
| `GET/PUT /products/{productId}/medias` + `PUT/DELETE .../medias/{mediaId}` (4) | media attachments |
| `PUT /products/{productId}/metadata` + `GET .../metadata-list` (2) | key-value metadata |
| `GET/POST .../sizes[/add]` · `PUT .../sizes/{sizeId}` · `PUT .../size-names` (4) — sizes variant axis | variant dimensions |
| `GET/POST .../colors[/add]` · `PUT .../colors/{colorId}` (3) · `GET/POST .../materials[/add]` · `PUT .../materials/{materialId}` (3) | colors + materials axes |
| `GET/PUT .../size-color-price[s]` · `GET/PUT .../size-color-quantit[y/ies]` (4) · `GET /products/{id}/size-color-materials` (1) | per-variant price/stock matrix |
| `GET/POST/DELETE .../set-products[/add]` (3) · `POST .../set-product/save` · `DELETE /products/{productIdA}/set-products/{productIdB}` (5) | product sets/bundles |
| `GET/POST/DELETE .../upsell-products[/add]` (3) · `POST .../upsell-product/save` · `DELETE /products/{mainProductId}/upsell-products/{upsellProductId}` (5) | upsell linking |
| `GET .../category-names` `/tag-names` `/agency-names` `/warehouses` (4) | naming/lookup helpers |
| `PUT/DELETE /products/{id}/book` (2) | book-type product flag |

(8+7+4+4+2+4+2+4+3+3+5+5+5+4+2 = 62 ✓ — matrix row is the 5 size-color routes counted together)

**Companion singleton families — 14 routes:** `DELETE /product-sizes/{sizeId}` (1) · `DELETE /product-colors/{colorId}` + `GET/PUT .../medias` + `PUT/DELETE .../medias/{mediaId}` (5) · same shape for `product-materials` (5) · `DELETE /product-metadata/{metadataId}` (1) · `DELETE /product-size-color-prices/{id}` (1) · `DELETE /product-size-color-quantities/{id}` (1) — deletion of variant axes and matrix cells happens at top level while creation/update hangs off the product.

#### Catalog — product-categories (32)

`POST /product-categories/add` · `GET /product-categories` `/search` `/suggest` · `GET/PUT/DELETE .../{categoryId}` · `PUT .../activate` `/deactivate` · `PUT .../{id}/display-order` · `POST .../{id}/make-a-copy` · `GET .../child-names` `/parent-names` · `PUT/DELETE .../children/{childId}` · `PUT/DELETE .../parents/{parentId}` (tree wiring, 4) · `GET/PUT .../i18n` (2) · `GET/PUT .../medias` + `PUT/DELETE .../medias/{mediaId}` (4) · `GET/PUT .../product-medias` (2) · products-in-category (7): `GET/POST/DELETE .../products[/add]` (3) + `POST/DELETE .../products/{productId}[/add]` (2) + `PUT .../products/{productId}/display-order` + `DELETE .../products/{productId}/medias/{mediaId}`. Reconciliation: 1+3+3+2+1+1+2+4+2+4+2+7 = 32 ✓ (add, list-trio, id-trio, activate-pair, display-order, copy, names-pair, tree, i18n, medias, product-medias, products-in-category).

#### Catalog — product-tags (12) + books/authors (3)

**product-tags (12):** `POST /product-tags/add` `/add-tag-product` (2) · `GET /product-tags` `/search` `/suggest` (3) · `DELETE /product-tags` (bulk) · `PUT/DELETE .../{tagId}` (2) · `POST/DELETE .../{tagId}/products[/add]` (2) · `POST/DELETE .../{tagId}/products/{productId}[/add]` (2) — reconciliation 2+3+1+2+2+2 = 12 ✓. **Books/authors (3):** `GET /product-books/{id}/user-authors` · `POST /product-books/{productId}/user-authors/{userId}/add` · `DELETE /product-book-user-author-meta/{id}` — book products carry user-author attribution.

#### Multi-merchant — shops (37)

`POST /shops/add` · `GET /shops` `/search` `/suggest` · `PUT/DELETE /shops/{id}` · `PUT .../set-as-default` (shop CRUD, **7** — there is no `GET /shops/{id}`) · **branches** `POST .../branches/add` · `GET .../branches` · `PUT/DELETE .../branches/{branchId}` · `PUT .../activate` `/deactivate` `/set-as-headquarters` (7) · **bank accounts** `GET/POST .../bank-accounts[/add]` · `PUT/DELETE .../{bankAccountId}` · `PUT .../activate` `/deactivate` (6) · **agencies** `POST .../agencies/add` · `PUT/DELETE .../agencies/{agencyId}` · `PUT .../activate` `/deactivate` (5) · **warehouses** `POST .../warehouses/add` · `GET .../warehouses` · `PUT/DELETE .../{warehouseId}` · `PUT .../activate` `/deactivate` `/set-as-main` (7) · **sellers + per-shop catalog lookups** `POST .../sellers/add` · `GET .../product-colors/search` `/suggest` + `.../product-materials/search` `/suggest` (5). Reconciliation: 7+7+6+5+7+5 = 37 ✓.

#### Multi-merchant — sellers/agencies/branches (25)

**shop-sellers (9):** `PUT/DELETE /shop-sellers/{id}` · `GET/POST .../customers[/add]` + `PUT/DELETE .../customers/{customerId}` (seller-customer assignment) · `GET .../commissions/year-list` · `GET .../commissions/{year}` · `PUT .../commissions/{year}/{month}/status` — **monthly commission tracking with status workflow**. **shop-agencies (8):** `DELETE /shop-agencies` `/{agencyId}` · `POST/DELETE .../{agencyId}/products[/add]` + `POST/DELETE .../products/{productId}[/add]` (agency product scope) · `GET/POST .../{id}/members[/add]`. **Companion singleton families (8):** `GET /sellers` (1) · `GET /shop-branches/search` `/suggest` (2) · `DELETE /shop-agency-members/{id}` (1) · `GET /shop-seller-commission-histories` (1) · `GET /agencies` `/search` `/suggest` — cross-shop agency lookup (3).

#### Orders + fulfillment (49)

**orders (20):** `POST /orders/create` · `GET /orders` `/export` · `GET/PUT/DELETE /orders/{id}` · `PUT .../approve` `/reject` `/complete-draft` · `GET .../histories` · `POST/GET .../products[/add]` + `POST .../products/save` · `GET .../invoice-information` · `POST .../generate-invoice-number` · `PUT .../invoice-file` · `POST .../send-payment-request-notification` · `GET .../affiliate-token-usage-histories` `.../voucher-usage-histories` · `POST /orders/{orderId}/generate-payment-qr-code` — full back-office order lifecycle incl. invoice issuance and payment chasing.
**order-recipients (8):** `GET /order-recipients` · `PUT .../{id}` `/address` `/full-name` `/phone-number` · `POST .../deliver` · `PUT .../delivered` `/reject` — per-recipient fulfillment workflow.
**delivery-orders (11):** `GET /delivery-orders` · `PUT /delivery-orders/status` (bulk) · per-order `PUT .../{id}` + `PUT .../status` `/notes` `/tracking-id` `/delivered` `/reject` (7) · `POST .../deliver` · `GET .../products` `/histories` (2). **delivery-services (6):** `POST /delivery-services/add` · `GET /delivery-services` · `PUT .../{code}` `/activate` `/deactivate` `/set-as-default`. **delivery-order-histories (1):** `GET /delivery-order-histories/{id}/metadata-text-value-map`.
**order-products (2) + invoices (1):** `PUT/DELETE /order-products/{id}` · `GET /invoices`.

#### Vouchers + affiliates (23)

**vouchers (12):** `POST /vouchers/add` · `GET /vouchers` `/search` `/suggest` (4) · `PUT/DELETE .../{id}` (2) · `PUT .../activate` `/deactivate` (2) · `POST .../make-a-copy` · `GET/POST .../targets[/save]` (2) · `GET .../usage-histories`. **affiliate-tokens (9):** same shape minus search/suggest/make-a-copy — `add` + list + `PUT/DELETE {id}` + activate/deactivate + targets GET/save + usage-histories. **singleton targets (2):** `DELETE /voucher-targets/{id}` · `DELETE /affiliate-token-targets/{id}`.

#### Geography — Vietnam-shaped administrative masterdata (32)

**countries (14):** `POST /countries/add` · `GET /countries` · `PUT/DELETE .../{countryId}` · `PUT .../set-as-default` · nested provinces `GET/POST .../provinces[/add]` · `PUT .../provinces/{provinceId}` · `GET/PUT .../provinces/{provinceId}/nearby` (**nearby-province curation — delivery-zone logic**) · `GET .../provinces-and-number-of-nearby` · **fetcher integration** `GET /countries/{countryCode}/fetcher-names` · `POST .../fetchers/{fetcherName}/fetch` · `POST /countries/{code}/fetch-banks` — geography data can be pulled through pluggable fetchers.
**provinces (7):** `DELETE /provinces/{provinceId}` · nested districts `GET/POST .../districts[/add]` + `PUT .../{districtId}` · nested wards `GET/POST .../wards[/add]` + `PUT .../{wardId}`.
**districts (4):** `DELETE .../{districtId}` · `GET/POST .../wards[/add]` + `PUT .../wards/{wardId}` · **wards (1):** `DELETE /wards/{wardId}` · **administrative-units (6):** full CRUD + `/search` `/suggest` — the 2025 Vietnam administrative-reform unit layer.

#### Money — currencies/exchange-rates/banks/payment-services (24)

**currencies (8):** CRUD + `activate`/`deactivate`/`set-as-default` — multi-currency with one default. **exchange-rates (5):** CRUD list. **banks (6):** CRUD + activate/deactivate — bank directory (feeds bank-transfer payment). **payment-services (5):** `POST /payment-services/add` · `GET` · `PUT .../{code}` `/activate` `/deactivate` — provider registration/config (the SPI surface ezypayment implements).

#### Pricing/inventory extras (18)

**price-lists (5) + price-list-products (3) + product-price-lists (2):** wholesale price-list CRUD, product assignment (`save`/delete), per-list product add/remove. **warehouses (5) + warehouse-products (3):** cross-shop warehouse list/delete, product stocking `save`/delete, per-warehouse product add/remove.

#### Settings/users/misc (10)

**settings (4):** `PUT /settings` + controllable appender `PUT /settings/product-price-list-apply-appender/start|stop|restart` — price-list application is a background appender. **users (3):** `GET /users/fetch-by-username-or-email-or-phone-number` · `GET .../{userId}/balance` (**user balance/wallet exists**) · `GET .../orders/{orderId}/qr-code`. **posts (2):** `POST/DELETE /posts/{id}/related-products/{relatedProductId}[/add]` — ezyarticle post ↔ product cross-linking. **qr-code (1):** `POST /qr-code` generic QR generation.

**Reconciliation — all 47 first-segment families, no overlap, no remainder:**

| Domain section | First-segment families (count) | Section total |
|---|---|---|
| Catalog — products + companions | products(62) product-sizes(1) product-colors(5) product-materials(5) product-metadata(1) product-size-color-prices(1) product-size-color-quantities(1) | 76 |
| Catalog — categories/tags/books | product-categories(32) product-tags(12) product-books(2) product-book-user-author-meta(1) | 47 |
| Multi-merchant — shops | shops(37) | 37 |
| Multi-merchant — sellers/agencies | shop-sellers(9) shop-agencies(8) sellers(1) shop-branches(2) shop-agency-members(1) shop-seller-commission-histories(1) agencies(3) | 25 |
| Orders + fulfillment | orders(20) order-recipients(8) delivery-orders(11) delivery-services(6) delivery-order-histories(1) order-products(2) invoices(1) | 49 |
| Vouchers + affiliates | vouchers(12) affiliate-tokens(9) voucher-targets(1) affiliate-token-targets(1) | 23 |
| Geography | countries(14) provinces(7) districts(4) wards(1) administrative-units(6) | 32 |
| Money | currencies(8) exchange-rates(5) banks(6) payment-services(5) | 24 |
| Pricing/inventory extras | price-lists(5) price-list-products(3) product-price-lists(2) warehouses(5) warehouse-products(3) | 18 |
| Settings/users/misc | settings(4) users(3) posts(2) qr-code(1) | 10 |

76+47+37+25+49+23+32+24+18+10 = **341** ✓ — matches the runtime extraction exactly.

### Web lane — root-mounted storefront (~74 core routes, via graphql scan)

Not plugin-prefixed: these register at `/api/v1/…` because graphql's `packages_to_scan` mounts ecommerce's web controllers. Core commerce families counted from web-server.log (deduped method+path):

| Family | Routes | Concrete routes / examples |
|---|---|---|
| checkout | 11 | `POST /api/v1/checkout` · `GET .../context` `/selected-delivery-information` `/receive-at-shop-branches` `/allow-user-received-stock-branch-ids` · `POST/PUT/DELETE .../shopping-cart-products[/add|/{id}]` · `DELETE .../shopping-carts/{cartId}/products/{productId}` · `GET .../shopping-cart/qr-codes` `.../orders/{id}/qr-codes` |
| orders | 10 | `POST /api/v1/orders/create` `/create-payment-url` `/create-waiting-to-confirm` · `GET /api/v1/orders` `/{id}` `/{id}/status` `/{id}/delivery-orders` · `PUT .../waiting-to-confirm` `/waiting-to-confirm-in-duration` · `POST .../{id}/create-payment-url` |
| products | 9 | `GET /api/v1/products` `/{id}` `/{code}/details` `/min-published-price` `/max-published-price` `/{productId}/size-color-price` · quick-checkout `POST /products/checkout` `/{code}/checkout` `/{productCode}/orders/create` |
| geography | 14 | `GET /api/v1/countries` `/search` `/suggest` + province-children (5) · provinces `/search` `/suggest` `/districts` `/wards` (4) · districts `/search` `/suggest` `/wards` (3) · wards `/search` `/suggest` (2) |
| shopping-cart | 3 | `GET /api/v1/shopping-cart` `/product-count` · `GET /shopping-cart-products/{id}` |
| payment-provider callbacks | 4 | `PUT /api/v1/sepay/orders/{orderId}/bank-transferred` · same for `pay2s`, `payfs` · `POST /api/v1/paypal/orders/{orderId}/create` |
| delivery | 4 | `GET /api/v1/delivery/calculate-fee` `/min-fee` · `GET /api/v1/delivery-orders/{id}` `/{id}/histories` |
| currencies | 3 | `GET /api/v1/currencies/default` `/exchange-amount` `/{id}/format-amount` |
| vouchers/affiliates | 6 | `GET /api/v1/vouchers/{code}/discount-amount` · `GET /user-vouchers` `/{id}/used` · `POST /affiliate-tokens/{token}/create-affiliate-url` · `GET /user-affiliate-tokens` `/voucher` |
| commissions | 2 | `GET /api/v1/commissions/{year}` · `GET /commission-histories/{year}/{month}` — seller self-service commission view |
| catalog browsing | 3 | `GET /api/v1/product-categories` · `GET /product-collections` `/{id}/product-medias` |
| shops/misc | 5 | `GET /api/v1/default-shop/branches` `/default-shop-bank-accounts` `/shops/{shopId}/branches` `/shop-branch-addresses` · `GET /users/{userId}/orders/{orderId}/qr-code` |

Core total: 74. Borderline families that may belong to ezypayment or core rather than ecommerce proper (not counted in the 74): `available-payment-services` (1), `payment-plans` (2), `qr-code`/`qr-images` (2), `me/balance` (1). Plus page routes `/checkout/shopping-cart`, `/orders[/{id}]`, `/account/orders[/{id}]`, `/products/{code}/checkout` and per-provider checkout return pages `/checkout/{sepay,pay2s,payfs,paypal}`.

## Order/payment state machine — bytecode-verified internals (2026-12-03)

Deep `javap -p -c` of `ecommerce-web/admin-plugin-1.6.0` + sdk + `ezypayment-sdk/web-plugin-0.2.5`.
This is the layer a builder most needs to understand before trusting the hot path. Full citations in
`<sandbox>/core-dive/w-plugin-eco/REPORT.md`.

### The lifecycle machinery that IS solid ✅

- **Imperative transitions are only partially guarded** — `updateOrderStatusToWaitingForConfirm` has a
  current-state guard, but 1.6.2 runtime evidence refutes the older generalized claim for `approveOrder`/
  `rejectOrder`: arbitrary nonblank approve statuses and cross-state transitions succeed. Every mutation
  still writes an `OrderHistory` row tagged with a `method_call: [...]` provenance string, so history is
  useful forensically even though it is not a correctness guard. `approveOrder` only writes history when
  status text actually changed — a weak dedupe detail, not lifecycle validation.
- **Webhook processing has useful but limited idempotency controls** — `WebPaymentCallbackController` uses a
  per-order JVM-local in-memory lock, an `isPayableOrderStatus` gate, exact-amount comparison, and
  `paymentVerifiedCount`/`paymentVerifyCallIp` forensic metadata. Do not overstate this as exactly-once
  payment processing: there is no database idempotency key, the lock does not coordinate multiple nodes, and
  `paymentVerifiedCount` counts successful verification callbacks even when no financial mutation occurs.
- **Scan-and-fire appenders as the retry/housekeeping engine** — `AdminExpiredOrderAppender` (flips expired
  `WAITING_FOR_PAYMENT`/`PAYMENT_ERROR` orders to `EXPIRED` + **transactionally rolls back voucher/affiliate**),
  `AdminAutoApproveFreeOrderAppender` (zero-cost orders auto-approve). All extend `AdminDataAppender` — a paged
  `LastUpdatedAtPageToken`-durable scanner. This is the platform's answer to "no message queue": durable,
  resumable, DB-backed batch workers.
- **SePay checksum salted by `setting.updatedAt`** — payment URLs self-invalidate when the merchant reconfigures
  the gateway (subtle anti-tamper). Bank-narration parsing (`PaymentInformationExtractor`, configurable prefix,
  order→cart→unpaid-order fallback) reconciles unstructured transfer text without a real acquiring API.

### Atomicity — how it is actually achieved (and where it is NOT) ⚠️

`@EzyTransactional` is a **dead annotation** platform-wide (zero references — see core-architecture §4.3). Real
atomicity is **hand-rolled per-operation** in dedicated `*TransactionalRepository` classes using manual JPA
`EntityTransaction` (begin/commit/rollback/finally-close). This pattern exists for the money-adjacent operations:
`VoucherUsage`, `AffiliateTokenUsage`, `UserBalance`, `ShopSellerMonthlyCommission`, `ShopAgencyMember`, `ProductMeta`.

**But the coverage is partial — confirmed gaps (OQ-95):**

1. **Order creation is NOT atomic** — `createOrderAndGetEntity` does `orderRepository.save` →
   `orderProductRepository.save(iterable)` → `shoppingCartRepository.updateStatus` → `orderHistoryRepository.save`
   as four independent calls, no surrounding transaction. A mid-way failure leaves a partial order.
2. **Voucher race: check-then-increment without locking** — `doAddVoucherUsage` reads `usedQuantity`, adds, compares
   to `voucher.quantity`, writes — no `SELECT…FOR UPDATE`, no optimistic version, no unique constraint. Two concurrent
   checkouts on the same voucher both pass the gate → **oversell**. Not eliminated by single-node (concurrent web
   threads still race). Same for `VoucherUserUsage`.
3. **Stock adjustment is asynchronous** — `AdminProductQuantityChangeFromOrderAppender` adjusts quantities *after the
   fact* as an appender, so there is a window where stock is overstated and overselling is possible.
4. **Partial reject possible** — `rejectOrder` rolls back voucher/affiliate transactionally per-repository, but the
   order update, cart update, recipient update, and history are separate non-transactional calls; the two transactional
   repos are atomic internally but **not** with each other or with the order save.
5. **SePay webhook shared secret compared with `String.equals`** — not constant-time (contrasts with the constant-time
   compare in ezylogin CLI). Low practical risk over network but inconsistent care.

**Builder takeaway:** reuse the hand-rolled `*TransactionalRepository` pattern + the `AdminDataAppender` framework —
do not trust `@EzyTransactional`. Build your own atomicity/idempotency at the hot path; never copy the voucher
check-then-act pattern for inventory-critical stock without adding your own locking. Treat gateway webhooks as
untrusted input and layer your own verification.

### Subscription renewal — automation EXISTS but is OFF by default ✅ (OQ-97 SETTLED 2026-12-03)

ezypayment-sdk has `PaymentSubscription`/`PaymentSubscriptionHistory`/`PaymentPlan`/`PaymentAutoRenew` +
`PaymentSubscriptionService` (CRUD + lookup). **OQ-97 is settled — the renewal automation is real.** The three
appenders (`AdminProcessPaymentSubscriptionOrderAppender`/`AdminExpiredPaymentSubscriptionAppender`/
`AdminRequestPaymentSubscriptionAppender`) live in **`ezypayment-admin-plugin-0.2.5`** (the admin lane — which is why
they are absent from the web plugin and the ecommerce jars, as an earlier reading of this section correctly noted but
mis-framed as "automation unverified"). Verified live: `GET /api/v1/settings/data-appenders` lists all three;
they are **STOPPED by default** (`"started": false`) and must be started on the master node.

Key behavioral facts (bytecode + live): renewal is **request-based, NOT auto-charge** — the appender creates or reuses
a payment-*request* order; there is no card-on-file or provider charge call. Expiry **stacks** (`max(expiryAt, now)`).
EXPIRED subscriptions are re-dunned by default (`{ACTIVATED, EXPIRED}`). Reject cancels only when no paid time
remains. See [ezypayment.md](ezypayment.md) §"Subscription and renewal automation" for the full verified matrix.
**Builder takeaway:** automatic renewal exists but requires explicitly starting the appenders, and it is a
payment-*request* flow (the customer must still pay) — not a stored-card auto-debit.

## Entity model highlights

98 tables — full extraction impractical here; the key clusters (all verified present in `information_schema`):

- **Catalog:** `ecommerce_products`, `product_categories` (+i18n, media), `product_colors/sizes/materials`, `product_price(s)`, `product_meta` key-value extension
- **Orders:** `ecommerce_orders` (with payment columns — `alter_order_add_payment_columns`), `order_histories` (full audit + `added_by`), `order_recipients` (fulfillment recipients), `user_order_statuses` (per-user order state)
- **Payments:** `ecommerce_payment_service_settings` (provider config incl. secret keys), `ecommerce_payment_histories`
- **Multi-merchant:** `ecommerce_shops`, `shop_branches`, `shop_agencies` (hierarchy), `shop_sellers` + seller commission tables (`shop_seller_commission_history` with `from_source_id` — commission provenance)
- **Inventory:** `ecommerce_warehouses`, `warehouse_products` (+action history), `product_packages` (bundles)
- **Commerce mechanics:** `ecommerce_vouchers` (+commission vouchers), `affiliate_tokens`, `upsell_products`, `shopping_carts` (+cart products), `exchange_rates`, `invoice_orders/invoice_products` (invoice-ready structure)
- **Geography:** `countries/provinces/districts/wards/administrative_units` — Vietnam-shaped, seeded (see `alter_country.sql` etc.)

Relationship style: no FK enforcement (platform standard); soft references by id with service-layer validation.

## Integration surfaces

- **Admin APIs:** 341 routes under `/ecommerce/api/v1/` — the largest integration surface in the ecosystem. All probed list endpoints return the standard pagination envelope.
- **Web lane (default):** product detail page + payment flow routes only. Full storefront API requires graphql packages-to-scan activation.
- **Events:** `OrderActionEvent` (APPROVED/REJECTED fired by payment verification); order-history appenders chain (`AdminAbstractOrderHistoryAppender` is the extension point ezypayment's subscription processor subclasses — verified in ezypayment deep-dive).
- **SPI:** `PaymentService` — implement to add a payment provider; register in payment-service settings with a code.
- **Socket plugin:** ships a socket-plugin lane, but in 1.6.0–1.6.2 it is only a one-class stub; do not infer realtime commerce behavior from it.

## Composable behaviors

- **ezypayment depends on ecommerce** — orders, payment settings, products, currencies, tax.
- **ezyoa consumes order events** for payment-confirmation notifications (see ezyoa deep-dive).
- **ezycrm/ezymarketing** can segment/automate against order+customer data (verification pending in their deep-dives).
- **Payment QR generation** exists at order level — composable into any checkout UX.

## Known gaps + open questions

- ~~Exact end-to-end `graphql.packages_to_scan` activation for storefront APIs~~ — **resolved in-file 2026-11-30:** verified above — zero configuration needed, the default scan covers ecommerce controllers and storefront APIs self-register (see the activation section).
- Migration chain is very long (100+ scripts in history) — upgrade verification must check the full chain applies on existing volumes (input for maintenance-playbook).
- ecommerce 1.5.9→1.6.0 changelog unknown (OQ-012, pin now moved — residual unknown only).

## Evidence log — 2026-11-30

1. Route counts measured from live `admin-server.log`/`web-server.log` registrations.
2. Admin list endpoints probed with bearer token: orders/products/shops/vouchers/warehouses → all 200 JSON pagination envelope.
3. Table count + geography/payment/commission table presence verified in `information_schema`.
4. Web-lane absence of cart/checkout/order APIs verified by route-log inspection (only product detail + payment routes registered).
5. `OrderStatus` enum + `PaymentService` SPI extracted from ecommerce-sdk-1.6.0.jar constant pools.
6. QR library presence confirmed in web plugin lib (`core-3.5.3.jar`, `javase-3.5.3.jar` — ZXing).
7. Full route enumeration 2026-11-30: all 341 admin API routes extracted and grouped into 47 first-segment families (76+47+37+25+49+23+32+24+18+10 per domain section = 341 ✓); web lane storefront inventory (~74 core ecommerce routes at root-mounted `/api/v1/`) extracted from web-server.log — both in the inventory section above.

## Evidence log — 2026-12-10 (re-verification + drift scan)

1. Re-probed the pinned 1.6.0 install on the 1.6.1 sandbox: `GET /ecommerce/orders` and `GET /ecommerce/products` (bearer token) → both **200**; `GET /api/v1/admins/me` → 200; Web `/` → 200.
2. Schema census on the sandbox: **98** `ecommerce_*` tables in `information_schema`; **141** ecommerce migration scripts recorded in `ezy_run_script_histories`.
3. Log review: zero ecommerce ERROR entries in `admin-server.log` after restart — only the known unrelated `data-backup` realtime-snapshot WARN (the container lacks the MySQL client, pre-existing and not ecommerce-related).
4. **Drift scan** (`scripts/scan-pin-drift.py`, HEAD-only): the marketplace now serves **ecommerce-1.6.2.zip** as latest, so the pinned 1.6.0 fails `check_release` today — the issue-48 drift recurring. ezyarticle/ezypayment/accounting drifted in the same scan (see [test-report.md](test-report.md) §pin-drift). The newer 1.6.2 ZIP is untested; the pin was deliberately **not** bumped, per the documented how-to-proceed procedure.
5. Improved `check_release` in `scripts/install-plugins.py` to print the how-to-proceed guidance when a pin drifts (verified: message renders correctly against the live 1.6.2 drift).

[Back to the plugin index](README.md)

## Payment provenance boundary — 2026-12-07

Live DB plus bytecode evidence shows a structural attribution boundary:

- Web order creation hardcodes `payment_service_code` to `UNKNOWN`.
- Core order approval (`OrderService.approveOrder`) updates approval/payment status and writes an order history row, but does not infer/backfill a payment service or write `ecommerce_payment_histories`.
- Consequently PAID orders can remain `UNKNOWN` and `ecommerce_payment_histories` can remain empty. In the operations-hub sandbox this resulted from manual/mock approval bypassing normal payment-service selection; it is not proof that a real selected SePay flow loses its code. It is nevertheless a reconciliation weakness because the order row alone cannot prove which rail paid it.

## Correct payment-service flow verification — 2026-12-07

The payment boundary is now verified with a real order mutation chain:

- Payment services were absent from checkout because the row status was `ACTIVE` while the ecommerce enum/query expects `ACTIVATED`. The supported activation endpoint changed `SEPAY` to `ACTIVATED`, after which `/api/v1/available-payment-services` returned it.
- `POST /api/v1/orders/create-payment-url` with `paymentServiceCode:SEPAY` creates the order and returns a `text/plain` internal `/checkout/sepay?orderId=...&checksum=...` URL. The order is persisted with `payment_service_code=SEPAY`; older `UNKNOWN` orders were artifacts of bypassing this flow, not proof that correct gateway creation loses provenance.
- The manual bank-transfer flow is two-stage: correct checksum confirmation moves order status to `WAITING_FOR_CONFIRMATION` while payment status remains `WAITING_FOR_PAYMENT`; staff approval is the step that marks both `PAID`.
- Wrong checksum on a fresh unpaid order returns `400 {"checksum":"invalid"}` and does not mutate state.
- `ecommerce_payment_histories` remains empty even in this correct manual SePay flow. The selected rail is durable on the order, but there is no separate payment transaction/history row for audit; treat this as a reconciliation limitation or upstream gap, not as absence of payment-service provenance.

## Checkout invalidation semantics — 2026-12-07

`GET /api/v1/checkout/context` is not just a read-only configuration endpoint. Bytecode and its own description state that checkout entry invalidates any previously unpaid order; the `invalidateUnpaidOrder` request parameter defaults to `true`. Verified live in the sandbox: a fresh unpaid order moved from `WAITING_FOR_PAYMENT` to `INVALIDATED` after this endpoint was called, while its payment status remained `WAITING_FOR_PAYMENT` and the order-history row recorded `invalidateUnpaidOrderByShoppingCartIdIfExists`.

Operational consequence: clients must distinguish order status from payment status. `INVALIDATED + WAITING_FOR_PAYMENT` is a valid state meaning the unpaid order was superseded by checkout re-entry, not that a payment attempt is still actionable. Custom UIs must not collapse these fields into a single badge.

## Payment history table boundary — 2026-12-07

`ecommerce_payment_histories` is easy to misread as a gateway transaction audit table, but artifact evidence shows it is a user-balance ledger surface instead:

- `SavePaymentHistoryModel` contains only `userType`, `userId`, `currencyId`, `payAmount`, `remainingBalance`, and `notes`; it has no `orderId`, `paymentServiceCode`, external transaction id, payment status, actor, checksum, or gateway reference.
- `PaymentHistoryService.addPaymentHistory` exists in the ecommerce SDK and is visibly used by `UserBalanceService` balance-mutation logic (`method_call: updateUserBalanceWhenPurchasing`); web/admin/ezypayment artifacts do not directly write it in the normal order approval flow.
- Therefore the empty table after correct manual SePay orders is consistent with current design, not proof of a lost payment-history write.
- The durable audit evidence that does exist is `ecommerce_order_histories`: buyer creation/confirmation rows carry `added_by_user_id`, staff approval rows carry `added_by_admin_id`, and `payment_service_code` remains on the order/history rows.
- Remaining reconciliation gap: there is no durable bank transaction reference, external transaction id, or checksum stored for manual transfer confirmation. Treat that as a feature/audit gap requiring upstream clarification or an explicit extension, not as a proven defect in the existing manual flow.

## Release delta 1.6.3/1.6.4 — delivery validation risk (artifact-only, 2026-12-15)

`ecommerce-1.6.4.zip` is 11,036,304 bytes, 521 entries, SHA-256 `5af9f1a42bd73fb956b6de0c47a8760ae8ec9ac8652546d250309c9eeb43f2d7`. Release notes and artifacts show two post-1.6.2 changes:

- `1.6.3` normalizes agency membership recognition across admin/user account entity types through canonical `ezy_users`/`ezy_admins` mapping.
- `1.6.4` creates a delivery order when an admin delivers a recipient if none exists, but first rejects non-deliverable products and products absent from every activated warehouse. `AdminOrderRecipientValidator.validateDeliverableOrderRecipient` can reject with product-name detail; changed delivery classes include the appender, recipient controller/service, delivery service and validator.

This is not a narrow UI patch: it changes order acceptance/rejection behavior. Do not adopt 1.6.4 until a live warehouse/delivery matrix covers active/inactive warehouses, deliverable/non-deliverable products, mixed recipients, repeated delivery, partial failure and rollback/idempotency. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).
