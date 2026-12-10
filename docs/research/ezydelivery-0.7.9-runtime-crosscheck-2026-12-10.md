# ezydelivery 0.7.9 — Runtime/Security/Trust-Boundary Cross-Check

**Status: DONE_WITH_CONCERNS**

Sandbox `sandbox-acc`: core 1.6.3, ezydelivery 0.7.9 (sha256 `a7ee3b95…3c2a`), ecommerce 1.6.2, ezypayment 0.2.6, accounting 0.3.9. No real carrier/provider calls; all callbacks fake local fixtures. Machine-readable verdicts in `ezydelivery-0.7.9-crosscheck-matrix.json`; raw captures in evidence tar.gz. Fixture caveat: the initial GHTK settings insert failed silently (missing NOT NULL columns) — early 500s were missing-fixture artifacts and are excluded from verdicts; payloads are recorded in evidence files per probe discipline.

> **Parent correction banner:** this lane report is preserved as independent input, not publishable truth. Parent evidence/artifact spot-checks corrected these points before integration into the controlling deep dive: (1) terminal-state protection is proven for delivery-order entity mutation, but callback history duplication/regression is inconclusive because the lane history SQL probe failed; do not read “replay benign” as proof of clean history; (2) vehicle junk-input validation is not integrated as a positive control because exact payloads are absent and artifact validation is weak; (3) GHTK is bearer-equivalent shared-key verification, not “no verification,” but it is not payload signing; (4) zero max-days bypasses the cutoff rather than disabling prefix lookup; (5) the custom new-item notification handler has distinct start semantics from ordinary data appenders. Use the controlling report for corrected conclusions.

## Verdict summary

15 entries: 9 runtime-confirmed (4 positive controls), 1 artifact-only, 1 inconclusive, 2 not-tested, plus corrections noted inline.

## High severity

**D03 — GHTK callback authentication is a static client key, not a signature.**
Verification is `hash.equals(clientKey)` — plain equality against the delivery-service `client_key` column, compared as a query parameter. No HMAC, no timestamp, no secret rotation effect (the secretKey setting is never consulted for GHTK). Runtime confirmed enforcement mechanics (missing → 400 required, wrong → 400 invalid, correct → 200) — but the barrier is only knowledge of a static identifier that is not treated as a secret anywhere in the data model. Combined with D02 (fully unauthenticated callback endpoint), forged delivery-state callbacks are practical for anyone who learns the client key.

**D05 — Declaration endpoint partially commits then 500s.**
`POST /ezydelivery/api/v1/delivery-order-codes/add` with a valid payload returned `500 java.lang.IllegalArgumentException` yet committed: delivery order row (status `DECLARED_AT_INPUT_WAREHOUSE`) **and** an auto-created ecommerce order. Log root cause: `ThreadLocalRandom.nextInt` "bound must be positive" in `randomInputDeliveryOrderFromWarehouseId` — the warehouse-id cache was empty on first call. Clients see failure; the database says success.

**D06 — Retry is not idempotent: silent order rewrite + orphaning.**
Replaying the identical declaration payload did not duplicate the delivery-order row but silently rewrote its `order_id` (9→10) against a newly auto-created order, orphaning the first — while still returning 500. Retries corrupt lineage.

## Medium/low

- **D02** — `/delivery/callback/{service}` has no authentication annotation at all; malformed/no-body requests yield bare 500s.
- **D12** — No ezydelivery appender settings rows after install: off-by-default pattern (9 appenders in artifact incl. ledger/commission/viettel-sync). Automation is inert until enabled.
- **D08** — Allocation failures are opaque bare 404s.
- **D15** (artifact) — rotating the webhook secret setting has zero effect on GHTK verification.
- Positive controls: **D04** terminal-state protection (DELIVERED order immune to CANCELLED regression + unknown-status writes), wrong-tracking 404, replay benign; **D07** negative quantity/weight validation strict; **D09** vehicle input validation strict; **D10** admin API anonymous → 401; **D01** no customer-facing web API surface exists to attack.

## Inconclusive / not tested (honest gaps)

- **D11** maxDaysToSearchDeliveryOrderCodeByPrefix (the 0.7.9 feature): artifact semantics clear (negative rejected by validator; >0 filters prefix matches older than N days; 0 disables filtering) but runtime SQL-controlled behavior NOT verified — settings endpoint shape unresolved within budget.
- **D13** shipping-rate formulas/currency/commission/accounting integration — not exercised. Accounting kernel defects from the accounting lane apply transitively.
- **D14** debt/QR/dunning; vehicle/package scanning flows; duplicate-scan behavior — not exercised.
- SPX/Express247/Viettel callback deep verification — only reachability/required-field surface probed; GHTK was the deep fixture.

## Exact versions
core 1.6.3 · ezydelivery 0.7.9 · ecommerce 1.6.2 · ezypayment 0.2.6 · accounting 0.3.9 · ezyarticle 1.5.9 · MySQL 8 · artifact sha256 `a7ee3b95ef548c76875a5abd6c18ef58407f3a57342c9861018c6fd37dcc3c2a`
