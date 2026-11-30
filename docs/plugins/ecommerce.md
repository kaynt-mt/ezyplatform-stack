# ecommerce

The commerce core: catalog, shops, orders, checkout, vouchers, warehouses, commissions, affiliates, invoices — and the payment SPI that ezypayment builds on.

- **Version verified:** `1.6.0` (admin-plugin + web-plugin + socket-plugin) on core 1.6.1. **Note:** the stack manifest pins `1.5.9`; the marketplace now serves 1.6.0 as latest (pin drift tracked in OQ-012). This deep-dive documents 1.6.0 behavior.
- **Verification date:** 2026-11-30 · **Environment:** sandbox compose project.
- **Method:** dev-first; route inventory from runtime logs, entity extraction from `information_schema`, selective bytecode analysis.

---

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

| Family | Routes | What it covers |
|---|---|---|
| products | 60 | catalog CRUD, media, colors, materials, sizes, prices, inventory |
| shops | 36 | multi-merchant shops, branches, agencies, sellers |
| product-categories | 31 | taxonomy incl. i18n |
| orders | 19 | order lifecycle, histories, recipients |
| vouchers | 11 | discount vouchers incl. commission-type vouchers |
| delivery-orders + delivery-services | 15 | fulfillment/delivery pipeline |
| affiliate-tokens | 8 | affiliate tracking |
| shop-sellers + shop-agencies | 16 | seller commissions, agency hierarchy |
| countries/provinces/districts/wards/administrative-units | 36 | Vietnam-shaped administrative geography built in |
| currencies + exchange-rates + banks | 16 | multi-currency + bank directory |
| warehouses + price-lists | 8 | inventory warehousing, wholesale price lists |
| payment-services | 4+ | payment provider configuration (see ezypayment deep-dive) |

### Key behaviors

| Feature | Status | Evidence |
|---|---|---|
| Order status machine: `DRAFT → WAITING_FOR_PAYMENT → WAITING_FOR_CONFIRMATION → PAID` + `UNPAID/PAYMENT_ERROR/EXPIRED/REJECTED/INVALIDATED/DELETED` | 🫙 | `OrderStatus` enum constants + `APPROVED_STATUSES`/`PAYABLE_STATUSES` groupings (ecommerce-sdk 1.6.0) |
| Payment SPI (`org.youngmonkeys.ecommerce.service.PaymentService`) | 🫙 | interface with `verifyPaymentRequestParameters`, `extractPaymentOrder`, `verifyPaymentResult`, `getCode`, `convertVerifyExceptionToResponse`, `getPaymentOrderNotFoundResponse` — the extension point ezypayment's SePay/Pay2S/etc. implement |
| Payment verification pipeline | 🫙 | `WebPaymentCallbackController` — full analysis in [ezypayment deep-dive](ezypayment.md); idempotency-aware metadata storage, approve/reject order + `OrderActionEvent` |
| QR-code generation for orders | ✅ route registered | `POST /ecommerce/api/v1/orders/{orderId}/generate-payment-qr-code`; ZXing jars (`core-3.5.3`, `javase-3.5.3`) ship in the web plugin — QR rendering built in |
| Admin APIs live and correct | ✅ | probed `orders/products/shops/vouchers/warehouses` list endpoints — all `200` with proper pagination envelope `{"items":[],"pageToken":{"next","prev"},"continuation":{"hasNext","hasPrevious"},"count","total"}` |
| Vietnam geography masterdata | ✅ | tables `ecommerce_countries/provinces/districts/wards/administrative_units` exist; 36 admin routes for them |
| **Web-lane storefront APIs are NOT mounted by default** | ✅ | web-server.log shows only `/ecommerce/products/{code}` + payment-provider routes on the web lane. The 83 web endpoints from the artifact scan (cart, checkout, order creation) are **not registered** out of the box — see the critical note below |

### ⚠️ Critical integration fact: web-lane REST exposure is opt-in

The ecommerce web plugin ships cart/checkout/order controllers (artifact-verified in the original scan), but they do **not** mount on a default install. Verified on the sandbox: after install + activate + restart, the web lane exposes only the product-detail page and the payment-provider routes. The platform's documented mechanism for exposing them is the **graphql plugin's `graphql.packages_to_scan`** configuration (see integration-surfaces.md §2 — the low-code REST-exposure mechanism). 

**Consequence for every use-case doc:** a headless storefront or mobile app driving purchases through the web API requires either (a) installing the graphql plugin and configuring `packages_to_scan` to include ecommerce web controllers, or (b) driving the flow through admin APIs with a system account. The "web lane already has POST /checkout" claim in integration-surfaces.md is artifact-true but runtime-false on a default install — it must be read with this activation step. ❓ exact `packages_to_scan` configuration steps end-to-end are unverified (graphql plugin deep-dive will cover it).

### What ecommerce does NOT do

| Gap | Evidence |
|---|---|
| No payment provider implementations itself | providers live in ezypayment; ecommerce defines only the SPI + settings storage |
| No shipping-carrier API integrations in scanned inventories | delivery pipeline is internal tracking (statuses, warehouses), not carrier-booked shipping |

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
- **Socket plugin:** ships a socket-plugin lane (not started by this compose service — unverified).

## Composable behaviors

- **ezypayment depends on ecommerce** — orders, payment settings, products, currencies, tax.
- **ezyoa consumes order events** for payment-confirmation notifications (see ezyoa deep-dive).
- **ezycrm/ezymarketing** can segment/automate against order+customer data (verification pending in their deep-dives).
- **Payment QR generation** exists at order level — composable into any checkout UX.

## Known gaps + open questions

- Exact end-to-end `graphql.packages_to_scan` activation for storefront APIs — deferred to graphql deep-dive (registered here for cross-reference).
- Migration chain is very long (100+ scripts in history) — upgrade verification must check the full chain applies on existing volumes (input for maintenance-playbook).
- ecommerce 1.5.9→1.6.0 changelog unknown (OQ-012).

## Evidence log — 2026-11-30

1. Route counts measured from live `admin-server.log`/`web-server.log` registrations.
2. Admin list endpoints probed with bearer token: orders/products/shops/vouchers/warehouses → all 200 JSON pagination envelope.
3. Table count + geography/payment/commission table presence verified in `information_schema`.
4. Web-lane absence of cart/checkout/order APIs verified by route-log inspection (only product detail + payment routes registered).
5. `OrderStatus` enum + `PaymentService` SPI extracted from ecommerce-sdk-1.6.0.jar constant pools.
6. QR library presence confirmed in web plugin lib (`core-3.5.3.jar`, `javase-3.5.3.jar` — ZXing).

[Back to the plugin index](README.md)
