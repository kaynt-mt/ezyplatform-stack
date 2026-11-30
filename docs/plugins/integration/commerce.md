# Deep integration — Ecommerce

How to reuse and extend the ecommerce foundation when building plugins that sell,
fulfill, or integrate with commerce. Covers both directions. Distilled from the
marketplace docs (ecommerce 1.5.9, `org.youngmonkeys.ecommerce`, free).

> The ecommerce SDK (`ecommerce-sdk`) exposes shared entities, services, and
> repositories — but **exact service class names beyond `PaymentService` and
> `DeliveryService` are not publicly documented**. Inspect the SDK jar before coding.

---

## What it gives you

A complete commerce foundation in four deployable parts (admin plugin, web plugin,
socket plugin, SDK): catalog (products, combos, variants, categories, brands,
multi-language), multi-store/warehouse inventory, multi-currency pricing, price
tables, cart + checkout, orders (draft → paid/rejected/expired), payment-service
SPI, delivery-service SPI, vouchers, affiliate/referral tracking, seller
commissions, user balances, administrative geography, banks.

**All data lives in `ecommerce_`-prefixed tables** in the shared database.

### Depend on it

```
dependencies=ecommerce
```

---

## Reuse it in your plugin (inward)

### Recipe 1: Drive customers into checkout without building your own flow

Generate checkout links — ecommerce handles cart population, voucher pre-fill,
checkout, payment, order creation:

```
# Single product
/products/{productCode}/checkout?quantity=2&colorName=Red&discountCode=SAVE10&clearShoppingCart=true

# Multi-product (lists must align by index)
/products/checkout?productCodes=a,b,c&productQuantities=1,2,5&productSizeNames=M,L,&discountCode=CODE
```

### Recipe 2: Render cart state in your UI

> **⚠ Web-lane prerequisite:** these `/api/v1/shopping-cart*` and the checkout
> endpoints mount **only when the graphql plugin is installed** — its
> `packages_to_scan` auto-covers ecommerce web controllers. Without graphql they
> return 404 / an HTML error page. Verified 2026-11-30 — see
> [../ecommerce.md](../ecommerce.md) and [../graphql.md](../graphql.md). Install
> graphql, restart the web lane, and the whole storefront API appears with zero config.

```javascript
// Authenticated — requires login
fetch('/api/v1/shopping-cart/product-count')
  .then(r => r.json())  // { "count": 2 } — counts cart LINES, not total units

fetch('/api/v1/shopping-cart?currencyId=1')
  .then(r => r.json())  // full cart object with products[], totalAmountMoney, formatted* fields
```

Use `formatted*IncludeSymbol` fields for display, numeric fields for computation.
`products[].id` is the cart **line** id for update/delete operations.

### Recipe 3: React to order lifecycle events

Enable the system-events setting ("Cho phép gửi sự kiện hệ thống đơn hàng") — a
system event fires **every time an order changes status**, carrying order + customer
+ product info. Register your handler via `EventHandlerManager` — no polling needed.

### Recipe 4: Reuse vouchers and commissions

Voucher validation/usage is centralized at checkout (expiry, per-user quantity,
total quantity, target matching, cancellation rollback). Your plugin can create
vouchers with tracking params (`utm_*` auto-computed) and a commission receiver
to build referral programs on top.

### Recipe 5: Use ecommerce data inside socket plugins

The ecommerce socket plugin loads services into the socket server. Other socket
plugins can use ecommerce data for realtime features.

---

## Extend/customize it (outward)

### The two SPIs — payment and delivery

**Interface `PaymentService`** — implement in **both** admin plugin and web plugin
sides of your payment plugin:

```java
public interface PaymentService {
    String getCode();                    // e.g. "MYPAY" — becomes callback path segment
    PaymentServiceType getType();        // PAYMENT_GATEWAY or BALANCE_CHANGE_NOTIFICATION_SERVICE
    String createPaymentUrl(...);        // build redirect URL from service config + order info
    boolean verifyPaymentRequestParameters(...);  // verify callback signature
    PaymentOrder extractPaymentOrder(...);        // extract order code + amount from callback
    boolean verifyPaymentResult(...);    // compare paid vs order amount (after currency conversion)
    PaymentService clone(String newCode);         // REQUIRED for multi-account cloned services
}
```

Register as a singleton of your plugin. After install + restart, the service appears
in admin with "not activated" status. Callbacks hit `/payment/callback/<serviceCode>`.

**Interface `DeliveryService`** — same pattern:

```java
public interface DeliveryService {
    String getCode();                           // e.g. "MY_SHIPPING"
    DeliveryResult deliver(...);                // submit delivery order to carrier
    boolean cancelDeliveryOrderById(...);       // cancel at carrier if supported
    boolean verifyDeliveryCallbackParameters(...);
    DeliveryOrder extractDeliveryOrder(...);
    boolean verifyDeliveryResult(...);
    String getTrackingDeliveryOrderUrl(...);
    // Credential validation: either loginWithSecretKey(...) or
    // isAuthenticatedByUsernamePassword() returning true + login(...)
    DeliveryService clone(String newCode);      // same cloning semantics
}
```

Carrier callbacks hit `/delivery/callback/<serviceCode>`.

### No-code extension points (admin settings)

| Setting | What it does |
|---------|-------------|
| `Các kiểu sản phẩm bổ sung` | Custom product types (comma-separated, e.g. `COMBO,GIFT`) |
| `Trạng thái sản phẩm bổ sung` | Custom product statuses |
| `Các siêu dữ liệu sản phẩm bổ sung` | Custom product metadata — JSON `{key: {type, defaultValue}}` |
| Shipping-fee formula | Script with `orderAmount`, `minFee`, `userRequestedDomain` variables |
| Invoice generation script | Replaceable invoice document template |
| Email/notification templates | Order lifecycle + commission templates editable in settings |

### Code-level extension points

- **Admin bulk actions** (v1.5.9+) — other plugins can register bulk actions on
  product, order, order-recipient, delivery-order, and tag admin lists.
- **Description editor** — pluggable (any installed editor, e.g. TinyMCE).

---

## Data model — key relationships

```
Product ── central entity, referenced by orders, carts, vouchers, inventory
  ├─ productCode (unique, part of URL — don't change after selling)
  ├─ type: SINGLE | COMBO + custom; status: DRAFT → PUBLISHED → ... → DELETED
  ├─ variant price/stock rows per (size, color, material) combo
  ├─ per-warehouse stock rows + action history (in/out)
  ├─ n─n Category, Tag, Collection, Agent (brand/supplier)
  ├─ metadata key/value pairs (custom schema in settings)
  └─ price history + price tables (scheduled/bulk changes)

Order
  ├─ status: DRAFT → AWAITING_PAYMENT → APPROVED-PAID / APPROVED-UNPAID
  │   → REJECTED | EXPIRED | PAYMENT_ERROR
  ├─ 1─n OrderItem (product, variant, quantity, price, shop)
  ├─ 1─n OrderRecipient (receiver, delivery option, address)
  └─ 1─n DeliveryOrder (one per warehouse)
       ├─ status: CREATED_REQUEST → SENT_REQUEST → RECEIVED → PICKING
       │   → PICKED → DELIVERING → READY → DELIVERED
       │   (or RETURNING/RETURNED/CANCELLED)
       └─ 1─n DeliveryOrderHistory (status, location, timestamps)

Voucher ── type DISCOUNT | FREE_SHIPPING
  ├─ discountAmount and/or discountPercent (better wins)
  ├─ maxDiscountAmount, minOrderAmount, currency
  ├─ total + per-user quantity limits, validFrom/expiresAt
  ├─ 1─n VoucherTarget (user/product/category — empty = ALL; no targets = nothing)
  └─ 1─n VoucherUsage (user, orderCode, quantity, amount, USED|CANCELLED)
```

---

## Gotchas and limits

| Trap | Impact |
|------|--------|
| **Currencies first** | No product/order/payment form works until a currency is activated. **All seeded currencies start INACTIVATED** — you must `PUT /ecommerce/api/v1/currencies/{id}/activate` (and `/set-as-default`) before anything works (verified 2026-11-30: orders fail `{"currencyId":"invalid"}` otherwise) |
| **Shop before products** | A shop must exist before any product validates — product creation fails `{"shopId":"invalid"}` until `POST /ecommerce/api/v1/shops/add` succeeds (verified 2026-11-30) |
| **Payment-service codes are singletons** | Provider codes (SEPAY/PAY2S/PAYPAL…) are built-in singletons: configure via `PUT /ecommerce/api/v1/payment-services/{CODE}` then `/activate`. `POST /add` returns misleading `{"code":"duplicated"}` even on an empty table. The `secretKey` is not stored on the service row — it lands in `ezy_settings` as `ecommerce_payment_service_{CODE}_secret_key` (verified 2026-11-30) |
| **`product-count` counts lines, not units** | Sum `amount` yourself for real totals |
| **No auto-send to carrier** | Delivery orders created automatically but admin must trigger sending |
| **Background processors are the engine** | Indexing, delivery creation, commissions, payment reminders, order expiry, stock updates — if a feature "doesn't run", check the processor in Settings |
| **Voucher with no targets matches nothing** | Always add at least one target row |
| **Draft-order freeze** | Product items editable only in DRAFT status |
| **Multi-currency conversion** | Missing exchange rates silently break cross-currency payment/shipping |
| **Callback mismatch** | If keys/callback path don't match provider config, payment completes at provider but order never updates |
| **`clone()` required** | Multi-account cloned services only work when provider implements `clone(newCode)` |
| **No commission when buyer == receiver** | Commissions also reversed if order is later rejected |

### Version notes

Latest **1.5.9** (2026-11-26) — voucher quantity-check fixes, cart discount
auto-clear, **admin bulk action extension point for other plugins** (new), EN/VI
label fixes. 1.5.8 "update tables" (schema migrations — check when upgrading).
Requires Java 8+. **Actively maintained.**
