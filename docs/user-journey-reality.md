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

**But the account is created INACTIVATED.** `need_activation` defaults to true, and activation is
meant to happen via an email link. On an instance without working SMTP (the default — see the
ezymail blackhole in observability.md §4), **the activation email never arrives, so the user cannot
actually log in.** Registration "succeeds" but the account is dead until someone activates it
manually. This is the real registration impedance — correctly framed as an activation blocker, not a
password-rule problem.

**Journey impact:** a brand-new self-serve user cannot complete registration-and-login on a default
no-SMTP instance without manual activation. Configure a real mail delivery service (or lower
`need_activation` for dev) to unblock this.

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

## 4. Payment — simulated webhook in sandbox is BY DESIGN, not a defect

The sandbox payment service (SePay) is a real provider integration: it expects a real bank transfer
plus a webhook callback to a **public HTTPS** URL. A localhost/private sandbox cannot receive that
webhook — so completing a payment in a test environment **requires simulating the webhook**, and that
is the correct, documented test procedure, not a platform flaw. See the ezypayment recipe. Do not
treat "payment needed a simulated webhook" as evidence the platform is broken.

---

## 5. The audit-trail fracture — a real data-integrity gap

Even when an order reaches `PAID`, the audit trail is fractured. Verified: PAID orders carry
`payment_service_code = UNKNOWN`/null and the corresponding rows in `ecommerce_payment_histories`
are missing. So **status says "paid" but the payment-service attribution and history are absent or
wrongly-attributed** — you cannot reliably answer "which provider, which transaction, what happened"
from the data. This is a genuine data-integrity defect (also seen in round-1 testing), independent
of the by-design webhook framing. Relatedly, stock is not reliably decremented on these orders.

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
| Register | wide-open (no password policy) but account INACTIVATED | weak policy = security gap; inactive = activation blocker |
| Activate | needs manual intervention on no-SMTP default | consequence of mail blackhole |
| Browse content | works | — |
| Browse/buy products | real first-party surface exists (unprefixed paths) | friction real but surface not absent |
| Pay | simulated webhook required in sandbox | **by design** for provider integration |
| Audit trail | PAID but `UNKNOWN` service + empty payment history | **real data-integrity defect** |
| Order data exposure | lists/details auth-gated | mostly fine; HTML-order-page IDOR unverified |

**Bottom line:** the manipulation-free journey is neither "0% broken" nor "works end-to-end." It is a
mix of real friction (activation-on-no-SMTP, audit fracture), one security weakness (no password
policy), correct-by-design scaffolding (webhook simulation), and surfaces that genuinely exist but are
easy to miss if you probe the wrong paths. The single most important operational takeaway: **configure
real mail delivery** — it unblocks registration/activation, notifications, and password reset, and its
absence is the root of half the "journey is broken" impressions.
