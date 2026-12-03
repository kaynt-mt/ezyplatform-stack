# The real end-user journey — what works without manipulation

> **Track B — evidence / mechanism / gap.** Verified behavioral truth: answers "what does a real end-user journey actually do, verifiably?" For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

What a real end-user journey (register → activate → browse → buy → pay → fulfillment) actually looks
like on a default EzyPlatform instance, measured **execution-only against a live instance
(2026-12-01)** through adversarial evaluation. This corrects several easy-to-misread realities —
including common probing mistakes that lead agents to wrong conclusions in *both* directions
("everything is broken" and "everything works").

> **Probing warning that applies throughout:** the web lane serves a soft-404 HTML shell on
> plugin-prefixed guesses, and many APIs live at **unprefixed** paths on the web lane. Never conclude
> "exists" or "absent" from a guessed path — enumerate the real route inventory first
> (`GET /management/apis` on the lane, with an admin token).
>
> **A second, subtler trap:** when measuring a "manipulation-free" journey, a *simulated webhook*
> counts as manipulation. A payment that completes because you handcrafted a webhook payload into
> `/payment/verify/...` is **not** a manipulation-free completion — it is the same scaffolding round 1
> used. This distinction decides whether the platform has a real automatic purchase path (it does
> not — see §4/§5).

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
But note a compounding blocker verified live: the activation email embeds the instance base URL, and
on an unconfigured instance `web_url` is the default `http://localhost:8080` — so even if mail IS
delivered, the activation link points at a dead/wrong address until you configure `web_url` correctly.
Configure a real mail delivery service AND a correct public `web_url` (or lower `need_activation`
for dev) to unblock self-serve registration fully.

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

So browse → cart → checkout → order is a real first-party surface. Caveats that ARE real (verified):
- **The product LIST endpoint is empty even when a product is PUBLISHED** — `GET /api/v1/products`
  returns `{"items":[],"count":0,"total":0}` while `GET /api/v1/products/{code}/details` returns the
  full product. Casual catalog browsing hits a real snag (possibly missing undocumented config/indexing).
- **Order creation has undocumented friction**: the client must echo the product price or it gets
  `400 productSizeColorPricesChanged`; the payment-url message field is required-but-undocumented.
- **The SePay checkout QR page 404s cryptically** (`{bank=notFound}`) until the merchant completes
  bank + bank-account + default-shop setup — the user sees a generic error page with no indication of
  the real cause.
So the surface exists but the browse→purchase path has real, undocumented friction.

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

**But understand what this means for a manipulation-free journey:** because a sandbox cannot receive
a real webhook, the ONLY ways a purchase reaches completion in practice are (a) a real provider
webhook — untestable without live provider credentials — or (b) manual intervention. There is no
automatic self-contained completion. And the manipulation-free fallback that DOES exist has serious
problems — see §5.

---

## 5. The manipulation-free completion path (manual merchant approve) is broken in three ways

The buyer-facing "I have transferred the money" action only moves the order to
`WAITING_FOR_CONFIRMATION` — a merchant-review state, not completion. The only way to complete
payment WITHOUT a provider webhook is the documented back-office ops action
`PUT /ecommerce/api/v1/orders/{id}/approve?status=PAID`. That is legitimate merchant behavior in the
manual-transfer flow — but verified live, this path is broken in three independent ways:

1. **It writes no payment audit rows** — `ecommerce_payment_histories` has zero rows for the order
   (and note that table is a user-balance *ledger*, not an order audit — so the real payment evidence
   is simply absent), and `payment_service_code` stays `UNKNOWN`. You cannot tell which provider /
   whether the money actually moved.
2. **It sends no customer confirmation** — no payment-confirmation email or notification is generated
   on approval; the user only sees the status flip if they re-check their orders.
3. **It breaks subscription fulfillment** — critically, the subscription appender treats the
   manually-approved order as rejected: the subscription is created then immediately marked
   **CANCELLED with a REJECT history** instead of ACTIVATED+RENEW. So a manually-approved order does
   NOT fulfill subscriptions correctly, unlike the webhook path.

The order-history provenance IS intact (`ecommerce_order_histories` records the transition with
`method_call: [OrderService approveOrder]`). So the audit trail is not "fractured" in the order-history
sense — but the payment evidence, the customer notification, and the subscription fulfillment are all
broken on the manual path. Net: **even the legitimate manipulation-free completion is a second-class,
audit-incomplete, fulfillment-breaking dead end** — which is why round-1 demos resorted to simulated
webhooks in the first place.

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
| Pay | verify pipeline functional; but NO automatic completion without a real provider webhook | manual intervention required in practice |
| Manual-approve completion | works to flip status BUT: no payment audit rows, no customer confirmation, breaks subscription fulfillment (CANCELLED+REJECT) | **real defects — the manipulation-free path is a dead end** |
| Audit trail | order-history provenance intact; `payment_service_code` stays UNKNOWN; no payment rows | mixed — order history fine, payment evidence absent |
| Order data exposure | lists/details auth-gated | mostly fine; HTML-order-page IDOR unverified |

**Bottom line:** the honest verdict is nuanced and NOT "everything works." Registration, browsing,
cart, order-creation, and the payment *machinery* are all real and largely functional. **But there is
no manipulation-free path to a completed purchase that is both automatic and correct.** The webhook
path requires a real provider webhook (untestable in a sandbox); the only manipulation-free fallback —
manual merchant approve — flips the status but writes no payment audit rows, sends no customer
confirmation, and breaks subscription fulfillment. A red-team's claim to have completed a
"manipulation-free" journey relied on a handcrafted webhook payload, which *is* manipulation. The
genuine gaps are therefore real and user-facing: no default password policy, the compounding
no-SMTP + `web_url=localhost:8080` activation blocker, the empty product-list endpoint, order-creation
friction (price-echo, cryptic checkout 404s), and the broken manual-approve completion. The single
most important operational takeaways: **configure real mail delivery AND a correct public `web_url`**,
and do not expect a purchase to complete cleanly without either a real payment provider integration or
accepting the broken manual-approve path.
