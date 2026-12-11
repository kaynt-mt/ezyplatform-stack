# Accounting 0.3.9 — Runtime Behavior, Financial Correctness, Security/Privacy and Trust-Boundary Cross-Check

**Status: DONE_WITH_CONCERNS** (17 findings: 13 runtime-confirmed, 1 runtime-refuted, 2 inconclusive, 3 artifact-level; raw evidence in [runtime-evidence-accounting-2026-12-10/lane-c/](runtime-evidence-accounting-2026-12-10/lane-c/))
**Artifact:** accounting 0.3.9 for core 1.6.3, sha256 `a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d`, free marketplace artifact.
**Environment:** isolated disposable sandbox (core 1.6.3, ecommerce 1.6.2, ezypayment 0.2.6, accounting 0.3.9). No production, no external providers. Credentials redacted.


> **Parent integration correction (2026-12-10):** the lane subsequently identified missing handler registration as the reason blank/zero entity fields were accepted. Parent bytecode spot-check refines that mechanism: `AdminReceiptAVoucherHandler` and `AdminPaymentAVoucherHandler` indeed lack `@EzySingleton`, but the DEBT/GENERAL_PAYMENT/SUMMARY_RECEIPT/CONSOLIDATED_DEBIT admin handlers are annotated. Therefore the registration defect is proven for the two ordinary RECEIPT/PAYMENT types and must not be generalized to every voucher type. The acceptance evidence itself remains valid. Parent counting of the raw appender-state capture also found 26 accounting-prefixed appenders, not 25; the decisive count of exactly 3 started appenders is unchanged.

## 1. Headline verdict

The accounting kernel is **not safe to operate for real money out of the box, and is not safe to operate even after manual enablement**, for three independent reasons, each runtime-confirmed:

1. **Fresh installs are financially inert**: only 3 of 26 accounting-prefixed appenders start (voucher→balance-change, financial-report, quantity-report). The transaction processor, account creation, ledger-entry generation, and all ecommerce-integration appenders are OFF. Approved vouchers accumulate unprocessed PENDING rows silently.
2. **The approval workflow is decorative**: client-supplied `status:"APPROVED"` at creation bypasses approval entirely and produces real downstream operational balance mutation; and the state machine accepts every transition (double-approve, cancel-approved, approve-after-cancel, reject-approved, revoke-before-approve) with `approved_by_admin_id`/`approved_at` never populated.
3. **Balance arithmetic is corruptible by timing and replay**: same-batch approve+revoke produces inverse-only financial effects (net −30,000 for a zero-net voucher lifecycle); re-approval after revoke produces NO financial effect at all (approved voucher, zero money moved); negative balances accumulate unchecked; entities without accounts write into a shared phantom `account_id=0` balance.

In addition: **the Rhino formula engine executes JavaScript with live Java host-object access and validation itself executes submitted code** — `java.lang.System.getProperty(...)` passed validation (HTTP 204). Any actor who can reach the formula endpoints has a server-side code-execution surface; only benign read-only probes were run.

## 2. Finding summary (full matrix: [accounting-0.3.9-runtime-crosscheck-matrix.json](accounting-0.3.9-runtime-crosscheck-matrix.json))

| ID | Finding | Verdict | Severity |
|---|---|---|---|
| F01 | Fresh install: 3/26 appenders on, money infrastructure off | runtime-confirmed | critical |
| F02 | `status:"APPROVED"` injection bypasses approval, moves money | runtime-confirmed | critical |
| F03 | Voucher `name` never persists (converter self-copy bug) | runtime-confirmed | medium |
| F04 | Creation accepts bogus voucherType, negative amounts, currencyId=0, empty entity fields; 500s leak exception class names | runtime-confirmed | high |
| F05 | Guardless state machine; audit fields unpopulated; only update-approved is guarded | runtime-confirmed | critical |
| F06 | Same-batch approve+revoke → inverse-only entries, inverted net effects | runtime-confirmed | critical |
| F07 | Re-approve after revoke → no financial effect (dedupe void) | runtime-confirmed | critical |
| F08 | Cancel of processed change spawns compensating reversal; response anomaly `addedId:0`; POST not PUT | runtime-confirmed | medium |
| F09 | Cancel-before-processing race window | inconclusive | high |
| F10 | Rhino validation executes submitted JS; Java host access live | runtime-confirmed | critical |
| F11 | GET /formulas/{id} missing-pathvar anomaly | runtime-refuted (works, no error) | low |
| F12 | Fixed-cost allocation rounding drift | inconclusive (needs ecommerce shop) | medium |
| F13 | Phantom account_id=0 balances; unchecked negative balances; entity vocab unvalidated | runtime-confirmed | high |
| F14 | Master-data validation gaps: 150% tax rate, inverted effective dates, discountDays>dueDays all accepted | runtime-confirmed | medium |
| F15 | Single-entry operational kernel, not double-entry; voucher→entry-type 1:1 map; ecommerce integration appender-only, off by default; no ezypayment coupling found | artifact-evidence | informational |
| F16 | No anonymous/web endpoints; admin API behind @Authenticated — but see F02/F10 for same-actor bypasses | artifact-evidence | informational |
| F17 | Transfers DO check insufficient balance (asymmetric vs voucher path); no admin create-API | runtime-confirmed (artifact+API shape) | low |

## 3. Decisive raw evidence (all under runtime-evidence-accounting-2026-12-10/lane-c/)

- `evidence-sp23-validation-state.json` — status-injection voucher 5 in APPROVED with history row `APPROVED/method_call: addVoucher`; double-approve producing 2 APPROVED history rows; resurrection sequence CANCELLED→APPROVED; `approved_by_admin_id=0, approved_at NULL`.
- `evidence-sp4-timing.json` — p4a: quick approve+revoke yields exactly one CANCEL_ADD row and balance −30000 for a zero-net voucher; p4b: after re-approval the change list is unchanged (no new row) — the financial void.
- `evidence-sp1-after-enable.json` + `evidence-final-state.json` — phantom `account_id=0` balance −50000; negative balances throughout; compensating reversal row created by cancel.
- `evidence-sp6-sp10-formula.json` — `java.lang.System.getProperty` and `Packages` probes pass validation with 204.
- `evidence-sp1-appender-states.json` — full 25-row appender state list.
- `evidence-sp9c/sp9d.json` — 150% tax rate and inverted dates persisted in `accounting_tax_rates`; PT1 discountDays 30 > dueDays 10 persisted.

## 4. Trust-boundary assessment

- **Authentication**: all admin API controllers are `@Authenticated` + `@EzyFeature("accounting")`; the web plugin exposes no endpoints. Unauthenticated probing was not needed — the failures are all *inside* the authenticated boundary.
- **Within the admin boundary there is no meaningful defense in depth**: the same actor class that can create vouchers can bypass approval (F02), corrupt balances (F04/F13), and reach code execution (F10). Whatever permission granularity the feature flag provides is binary.
- **Audit integrity**: history rows exist for every transition, but audit-critical fields (`approved_by_admin_id`, `approved_at`) are never populated, so the audit trail cannot attribute approvals. The compensating-reversal mechanism (F08) at least preserves a form of traceability for cancellations.
- **Integration**: no ezypayment coupling exists in the artifact; ecommerce coupling is one-way appender scraping of order/delivery states, all off by default. Money movement is operational single-entry, not double-entry bookkeeping (F15) — operators expecting accounting-grade journals will not find them.

## 5. Positive controls observed (for balance)

- Zero-amount vouchers rejected; negative tax rates rejected; shop-existence validated on fixed costs; update-of-approved-voucher properly forbidden (403); transfers do check insufficient balance; compensating reversals are created on cancellation rather than silent deletion.

## 6. Not tested / limitations

- Escalation beyond benign read-only Rhino probes (per instructions).
- Fixed-cost report arithmetic (blocked on ecommerce shop provisioning time).
- Cancel-before-processing race window (processor latency too short to hit reliably without deterministic control).
- Ledger-entry-from-voucher downstream details (appender enabled late; count stayed 0 in the capture window — unresolved, not a verdict).
- Full ecommerce order-flow integration probes (quantity changes, order-driven ledger entries).

## 7. Note on reproducibility

All evidence was captured on a disposable sandbox that may be reset at any time; the raw JSON/SQL captures under [runtime-evidence-accounting-2026-12-10/lane-c/](runtime-evidence-accounting-2026-12-10/lane-c/) are the authoritative record. Amounts are stored as zero-padded decimal strings (`char(85)`-style formatting) throughout — string-comparison correctness for ordering operations on those columns was not needed for any verdict here but is a data-design observation worth recording.
