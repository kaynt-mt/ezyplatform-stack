# ezycrm 0.6.3 — Runtime/Security/Trust-Boundary Cross-Check

> **Parent correction banner — 2026-12-10.** This lane report is retained as raw runtime input, not final truth. Its original C03 used wrong JSON keys (`customerType`/`customerStage`), its event/group bogus-value probes used wrong keys (`type` rather than `eventType`/`groupType`), and its subscriber probes initially ran with the subscribe gate off. The correction delta fixes these: exact keys `type/leadStage/lifecycleStage/customerStatus` all persist arbitrary values; subscriber validation/idempotency was retested with the gate enabled; event/group enum acceptance remains inconclusive. Its “anyone with CRM history read access” phrase must be read as SQL/database/backup access, not admin API response access: the curated response omits password/activation-key fields. See `ezycrm-deep-dive-2026-12-10.md` for the integrated verdict.


**Status: DONE_WITH_CONCERNS**

Sandbox `sandbox-acc`: core 1.6.3, ezycrm 0.6.3 (sha256 `90892997…6663`), ecommerce 1.6.2, ezypayment 0.2.6, ezydelivery 0.7.9, accounting 0.3.9. No external marketing/mail calls. Exact payloads in evidence files.

## Verdict summary
12 entries: 9 runtime-confirmed (3 positive controls), 1 artifact+partial, 2 not-tested.

## Critical

**C01 — Password hashes and activation keys are replicated into CRM customer history.**
`ezycrm_customer_histories` snapshots include the bcrypt `password` hash (len 60) and `activation_key` (len 64) alongside email/phone on **every** history write — including `UPDATE_ADDRESS` rows triggered automatically by ordinary ecommerce order flows (users never touched by any admin). Effect: anyone with CRM history read access harvests credential material for all CRM-tracked users; password hashes now live outside the hardened user store, replicated per event. This is by-design columns, not a bug in one query — the snapshot model copies the user row wholesale.

## High

**C02 — Empty-body customer PUT wipes fields (destructive no-validation overwrite).**
`PUT /ezycrm/api/v1/customers/{username}` with `{}` returns 204 and applies full-overwrite semantics: previously written values are null-wiped. Sequence evidence: arbitrary-value PUT persisted `BOGUS_STATUS`/tax/company into the history snapshot; the following empty PUT null-wiped the main row. No required-field validation, no partial-update semantics.

## Medium
- **C03** — Arbitrary vocabularies: `BOGUS_STATUS` accepted and persisted to history, `BOGUS_TYPE`/`BOGUS_STAGE` silently dropped — divergent undefined semantics instead of validation errors.
- **C08** — events/groups empty body → bare 500 NullPointerException (should be 400).
- **C09** — All 11 CRM appenders off by default (no settings keys); RFM/portrait automation inert on fresh installs.
- **C11** — History-endpoint PII exposure scoping unverified for limited-role tokens.
- **C05** — Subscribe feature gate leaks as 500 (ForbiddenActionException mis-mapped).

## Positive controls (runtime-confirmed)
- **C06** — self-increment of customer metadata is forbidden (403 feature-gated); increments self-scoped only.
- **C07** — admin anonymous → 401.
- **C08/C03** — bogus status/type on events/groups → clean 400s; nonexistent customer PUT → 404 user notFound.
- **C12** — admin actor attribution correct on SAVE_CUSTOMER history.

## Corpus claim re-check (C04)
Confirmed with nuance: registration/order/payment does NOT auto-provision CRM customers — victimuser/probeuser ordered and PAID, no rows. But quick-order users WITH address data DO get rows via the UPDATE_ADDRESS event path — provisioning is event-specific, not absent.

## Not tested
C10 RFM/portrait appender correctness/idempotency (never enabled in budget); event participant check-in/replay; hard-delete orphan behavior; ezymarketing subscriber state integration.

## Exact versions
core 1.6.3 · ezycrm 0.6.3 · ecommerce 1.6.2 · ezypayment 0.2.6 · ezydelivery 0.7.9 · accounting 0.3.9 · artifact sha256 `90892997e404534b1045d7ac30ae851b0086a6a76e21770d800403f365736663`
