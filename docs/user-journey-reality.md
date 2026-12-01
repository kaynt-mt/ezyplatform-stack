# The real end-user journey — what works without manipulation

What a real end-user journey (register → activate → browse → buy → pay → fulfillment) actually looks
like on a default EzyPlatform instance, measured **execution-only against a live instance
(2026-12-01)** through adversarial evaluation. This corrects several easy-to-misread realities —
including two common probing mistakes that lead agents to wrong conclusions in *both* directions
("everything is broken" and "everything works").

> **Probing warning that applies throughout:** the web lane serves a soft-404 HTML shell on
> plugin-prefixed guesses, and many APIs live at **unprefixed** paths on the web lane. Never conclude
> "exists" or "absent" from a guessed path — enumerate the real route inventory first
> (`GET /management/apis` on the lane, with an admin token).

---

## 1. Registration — wide-open, but the account is unusable until activated

**The real public registration endpoint is `POST /ezylogin/api/v1/register`** (web lane). Not
`/api/v1/users/register` (404) — probing that wrong path is how the "registration is broken" myth
starts.

**There is NO password-complexity enforcement by default.** Verified: `password`, `abc123`,
`matkhau` (no number), `abcdefghij` (letters only), mixed-case, and even empty-ish passwords are all
accepted (200 + accessToken). This is a **security weakness**, the opposite of a broken-registration
problem. (ezylogin has a password-validation-rule mechanism, but no enforcing rule is active on a
default install — if you need a policy, you must configure one.)

**The account is created INACTIVATED — and that is correct-by-design email verification, not a bug.**
`need_activation` defaults to true; registration generates an activation email containing a
`/account/activate?uuid=...&key=...` link, and following that link flips the user to ACTIVATED (after
which login works). INACTIVATED users correctly get 401 on authenticated APIs until they activate —
that is intended gating. **The only real impediment is mail delivery**: on an instance without working
SMTP (the default — see the ezymail blackhole in observability.md §4) the activation email never
arrives, so self-serve activation stalls and manual activation is the fallback. That is a
configuration consequence, not a platform defect.

**Journey impact:** registration + activation is completable end-to-end when mail delivery works.
Configure a real mail delivery service (or lower `need_activation` for dev) to unblock self-serve
registration fully.

---

## 2. Content browsing — works, public

Published content is publicly visible on the web lane. No manipulation needed. This part of the
journey genuinely works.

---

## 3. Storefront / purchase — a real surface EXISTS (don't let anyone tell you it doesn't)

A common wrong conclusion is "there is no first-party ecommerce storefront." **Wrong** — it exists,
but at unprefixed web-lane paths, not plugin-prefixed ones. Verified in the web-lane route inventory:

- **Anonymous browse:** `GET /api/v1/products`, `/api/v1/products/{id}`,
  `/api/v1/products/{id}/size-color-price`, `/api/v1/product-categories`,
  `/api/v1/product-collections`, `/api/v1/products/min-published-price` / `max-published-price`,
  `/ecommerce/products/{code}`, `/api/v1/default-shop/branches`
- **Checkout initiation:** `POST /api/v1/products/checkout`, `/api/v1/products/{code}/checkout`
- **Authenticated buyer flow:** `POST /api/v1/orders/create`, `/api/v1/orders/create-waiting-to-confirm`,
  `/api/v1/checkout/shopping-cart` (cart get/add/delete), QR-code endpoints

So browse → cart → checkout → order is a real first-party surface. Caveats that ARE real:
admin/back-office shop configuration is split from the public catalog in confusing ways, and getting
a product actually purchasable end-to-end has real friction — but the surface is not absent.

---

## 4. Payment — the verify pipeline genuinely works; simulation is by-design, not a defect

The sandbox payment service (SePay) is a real provider integration: it expects a real bank transfer
plus a webhook callback to a **public HTTPS** URL. A localhost/private sandbox cannot receive that
webhook — so completing a payment in a test environment **requires simulating the webhook**, and that
is the correct, documented test procedure, not a platform flaw. **Crucially, the verify pipeline
itself is genuinely functional** (verified end-to-end): firing a correctly-formed webhook
(`/payment/verify/sepay` with the concatenated `YMSUser{userId}Order{orderId}` code format + the
correct apiKey) returns `{"success":true}`, advances the order to PAID, and creates/activates the
subscription with renewal scheduled. The gotcha is the code format — it is concatenated
(`YMSUser26Order4`), NOT space-separated (`PAY User 26 Order 4`); wrong formats are rejected. See the
ezypayment recipe. Do not treat "payment needed a simulated webhook" as evidence the platform is
broken — the machinery works when fed correctly.

---

## 5. The audit trail — largely intact; one narrow write-back gap

It is easy to misread the audit trail as fractured. It is mostly intact:
`ecommerce_order_histories` records the full `WAITING_FOR_PAYMENT → PAID` transition with
`method_call: [OrderService approveOrder]` provenance + timestamps, and subscription histories record
the lifecycle. **The one genuine gap:** `payment_service_code` is NOT written back on approval — it
stays `UNKNOWN` (the schema default) even after a real payment, and this happens on manual admin
approvals too, so it is a uniform write-back omission in the approve path, not webhook-specific.
Note `ecommerce_payment_histories` is a **user-balance ledger** (it has a `remaining_balance` column),
not an order-payment audit table — its being empty for orders is expected, not a fracture. So: the
provenance trail is intact, but you cannot reliably tell *which provider* an order paid through from
`payment_service_code` alone.

---

## 6. Order data exposure — mostly fine, one open question

Contrary to a worst-case claim, order data is NOT anonymously browsable: order-list endpoints
(`/orders`, `/api/v1/orders`, `/account/orders`) and the order-detail API (`/api/v1/orders/{id}`) are
all auth-gated (401 anonymous). The claim of a wholesale anonymous order/PII JSON leak does not hold
up — it came from probing plugin-prefixed guesses that return the HTML catch-all.

**Open question (unverified):** `/orders/{id}` and `/account/orders/{id}` are flagged
`authenticated=false` and return server-rendered HTML page wrappers. Whether those pages render order
PII into the markup for an arbitrary sequential id (an IDOR) is genuinely unverified — registered in
open-questions. Do not assume either safety or vulnerability here without checking.

---

## Summary — the honest journey scorecard

| step | reality | defect or by-design? |
|---|---|---|
| Register | wide-open (no password policy) but account INACTIVATED | weak policy = security gap; inactive = activation-by-email design |
| Activate | completable via the emailed link; manual fallback needed only on no-SMTP | correct-by-design verification; no-SMTP = config consequence |
| Browse content | works | — |
| Browse/buy products | real first-party surface exists (unprefixed paths) | friction real but surface not absent |
| Pay | verify pipeline functional; webhook simulated in sandbox | **by design** for provider integration |
| Audit trail | provenance intact; `payment_service_code` stays UNKNOWN | narrow write-back gap |
| Order data exposure | lists/details auth-gated | mostly fine; HTML-order-page IDOR unverified |

**Bottom line:** a manipulation-free end-to-end journey IS largely completable — an adversarial
red-team did register → activate → login → browse → checkout → pay (via the real webhook) →
subscription fulfillment with no DB manipulation. The genuine gaps are narrow: no default password
policy, `payment_service_code` not written back on approval, and the no-SMTP dependency for
self-serve activation. The journey is **not** "broken everywhere" — most of the brokenness claims
trace to probing guessed paths or misreading which table records what. The single most important
operational takeaway: **configure real mail delivery** — it unblocks registration/activation,
notifications, and password reset, and its absence is the root of half the "journey is broken"
impressions.
