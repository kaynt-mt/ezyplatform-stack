# Ecommerce 1.6.2 — Runtime/Security/Trust-Boundary Cross-Check

**Status: DONE_WITH_CONCERNS** (18 findings: 13 runtime-confirmed, 2 positive-control groups, rest inconclusive/artifact; raw evidence in companion tarball, credentials/tokens redacted)
**Artifact:** ecommerce 1.6.2 for core 1.6.3, sha256 `2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d` (marketplace latest at probe time).
**Environment:** isolated disposable sandbox; core 1.6.3, ecommerce 1.6.2, graphql 0.3.3 (required for storefront mounting), ezypayment 0.2.6, ezylogin 0.4.9, ezyarticle 1.5.9. No production, no real payment providers, no destructive operations.


> **Parent integration corrections (2026-12-10):** the three critical findings are supported by artifact+runtime evidence and are integrated. Scope corrections before corpus use: (1) INACTIVATED-login/static-token behavior belongs primarily to the ezylogin/core identity layer; it is cross-plugin runtime context that makes the ecommerce quick-order chain worse, not an ecommerce-owned root cause. (2) the initial no-decrement-after-enablement result used `status=APPROVED`, which is not an approved inventory status (`UNPAID`/`PAID` are); the lane supplement then confirmed the appender works when enabled with `status=PAID` (variant stock 10→9, restock to 10/0), so only default-off automation and arbitrary/non-enum status mismatch remain as defects. (3) delivery-fee acceptance is configuration-dependent: negative fees are rejected and positive minimum-fee validation exists when shipment-cost configuration produces a positive minimum; the exact finding is that client fees pass through when no positive server-calculated minimum exists. (4) QR evidence proves unauthenticated reachability/processing attempts, not successful retrieval of QR content. (5) the plaintext settings example is platform-wide and not evidence that ecommerce payment secret keys are plaintext; ecommerce `secretKey` uses the encrypted password-setting mechanism.

## 1. Headline verdict

**Do not operate this storefront with real customers.** Three independent critical defects are runtime-confirmed:

1. **Unauthenticated full account takeover.** `POST /api/v1/products/{code}/orders/create` needs no login. It reuses any existing account matched by email/phone without verifying credentials, then sets `accessToken` cookies for that account in the response. Knowing a victim's email or phone is sufficient to receive a working session for their account — verified end-to-end by reading the victim's orders with the issued cookie. Even without cookies, orders are injected into the victim's account history.
2. **Quick-checkout charges unit price regardless of quantity.** quantity=3 produced an order totaling the single-unit price while recording quantity 3 — merchants are undercharged on every multi-quantity quick order.
3. **Admin order mutation is a free-for-all.** `approve?status=<anything>` writes arbitrary strings into both `status` and `payment_status`; every invalid transition succeeds (double-approve, reject-approved, resurrect-rejected); delete erases only the order row — leaving orphaned products/recipients/history — and writes an unattributable history row (actor ids 0/0).

Additionally, **the default installation is operationally inert**: stock never decrements (quantity-change appender off; still no effect even after manual enablement within the probe window), unpaid orders never expire, delivery orders never generate, and the manual bank-transfer confirmation flow is disabled by a default-off setting.

## 2. Finding summary (full matrix: ecommerce-1.6.2-crosscheck-matrix.json)

| ID | Finding | Verdict | Severity |
|---|---|---|---|
| E01 | Public quick-checkout account takeover via email/phone reuse + token cookies | runtime-confirmed | critical |
| E02 | Quick-order quantity undercharge (unit price × 1 regardless of qty) | runtime-confirmed | critical |
| E03 | Quick-order rejects negative/zero quantity | positive-control | — |
| E04 | Arbitrary admin approve status written to status AND payment_status | runtime-confirmed | critical |
| E05 | Actorless delete; orphaned products/recipients/history rows | runtime-confirmed | high |
| E06 | Guardless state machine; no cancel/invalidate/expire endpoints exist | runtime-confirmed | high |
| E07 | No stock decrement by default; manual enablement showed no effect | runtime-confirmed (+inconclusive enablement) | high |
| E08 | Expiry/delivery/auto-approve/payment-request appenders all off by default | runtime-confirmed | high |
| E09 | Client-trusted deliveryFee added verbatim to totals (default config) | runtime-confirmed | high |
| E10 | Cart-checkout validation is strong (price/qty/discount/oversell/cross-user) | positive-control | — |
| E11 | Repeated order create silently reuses existing order, ignoring new payload | runtime-confirmed | medium |
| E12 | UNKNOWN payment provenance; payment_status mirrors order status; confirm flow off by default | runtime-confirmed | high |
| E13 | QR endpoints process unauthenticated (ownership-only validation) | runtime-confirmed | medium |
| E14 | INACTIVATED users can log in; access tokens static per user | runtime-confirmed | high |
| E15 | Storefront mounts only via graphql plugin scan (corpus confirmed); graphql fetcher exposure inconclusive | runtime-confirmed | informational |
| E16 | Payment service settings empty by default; ACTIVE/ACTIVATED vocab untestable | runtime-confirmed (empty) + insufficient evidence (vocab) | medium |
| E17 | Bulk checkout accepts negative/zero quantities (clamped downstream), huge quantities stored verbatim | runtime-confirmed | medium |
| E18 | Secret-bearing settings in plaintext; hygiene depends entirely on admin-token custody | runtime-confirmed | medium |

## 2.1 Runtime supplement corrections

The follow-up evidence tar (`evidence-supplement.json`, mirrored in `runtime-evidence-ecommerce-2026-12-10/lane-c/`) re-captured clean numerics and exact payloads. It confirms: qty=3/order total 100000 through the orphaned order-product row; exact order totals 100000/100001 with UNKNOWN payment provenance; the quantity appender started=true, page token advanced, PAID decremented variant stock and REJECTED restocked; delivery settings/shipment-cost rows were absent in the default fixture. It also corrected the appender verdict as described above.

## 3. What could not be tested and why

- **External InventoryManager null-provider fail-open**: no external inventory provider exists in the sandbox; deliberate-negative-stock semantics vs accidental failure remains artifact-only (per parent guidance, null = deliberate negative-stock mode in EzyERP).
- **Affiliate token global/per-user OR-logic quota bypass**: fixture chain (tokens + targets + usages) too costly in remaining time; artifact hypothesis stands untested.
- **QR image content retrieval**: endpoint proven unauthenticated but content retrieval blocked on exact bank-account fixture shape the service expects (shop linkage); auth absence is nonetheless proven.
- **GraphQL fetcher-level data exposure**: endpoint live and unauthenticated, but no fetcher names resolved; exposure scope undetermined.
- **ACTIVE vs ACTIVATED payment-service status regression**: no payment service rows to compare; vocab remains artifact-only.
- **ezypayment rails/callbacks**: explicitly out of scope; no real provider contact made.
- **Race/idempotency under concurrency**: sequential boundary probes only per instructions; concurrency remains open.

## 4. Trust-boundary notes

- The web storefront has no authentication on the order-injection, QR, and catalog surfaces; object-level authorization on authenticated order reads DOES hold (cross-user reads blocked).
- The admin surface repeats the accounting-plugin pattern: binary feature access, no state guards, arbitrary vocabulary writes — but unlike accounting, approve/reject DO attribute the acting admin (delete does not).
- The payment domain has no truthful provenance: payment_service_code is hardcoded UNKNOWN for manual flows, payment_status is a mirror of order status (including garbage strings), and payment_histories has no rows for manual flows — downstream accounting/reconciliation cannot trust these columns.
- Secrets and tokens: access tokens are static per user and survive in cookies for a week; INACTIVATED status does not block authentication; settings hold plaintext secret material.

## 5. Positive controls worth crediting

Cart-checkout server validation is genuinely strong — exact price matching, exact cart-quantity matching, recomputed discounts, oversell rejection, negative-fee rejection, cross-user order protection. The critical failures are concentrated in the quick-checkout path, the admin state machine, inventory automation defaults, and the session/identity layer.
