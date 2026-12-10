# EzyERP Runtime Follow-up Legal Fixtures — 2026-12-10

**Status: DONE_WITH_CONCERNS — bounded follow-up fixtures in isolated sandboxes; runtime behavior evidence only, not legal certification.**

This note consolidates the follow-up runtime fixtures run after the first isolated legal-fixture rehearsal. It exists because several initial artifact inferences were refined or overturned by runtime evidence. All claims below are behavior findings for the tested free artifacts (`core 1.6.3`, `accounting 0.3.9`, `ezyerp 0.0.4`) in sandbox fixtures; they are not conclusions that a real deployment is compliant or non-compliant in every business configuration.

## Evidence discipline

- **Runtime-confirmed** means the fixture produced concrete HTTP/database/XML output in an isolated sandbox.
- **Artifact-corroborated** means bytecode inspection independently explains the runtime result.
- Runtime confirmation is not legal certification. Statutory comparison must be reviewed by a Vietnamese accountant/legal expert before operational reliance.
- Where the evidence was negative, “absent” means absent in the tested artifact/runtime path, not a claim about paid plugins, external providers, or future versions.

## 1. TT99 conversion detail loss is escapable, but manual and unguided

**Result: runtime-confirmed exact behavior; earlier “structural impossibility” wording narrowed.**

The seeded TT99 target account `2281` initially has no detail rules, so a detailed `1388→2281` opening-balance conversion row is rejected. A follow-up fixture added an optional `PARTNER` detail rule to `2281` through the accounting account-detail-rule API. The same detailed conversion row then imported successfully with partner, invoice number/date, and due date intact.

Evidence: [runtime-evidence-ezyerp-2026-12-10/evidence-followup.json](runtime-evidence-ezyerp-2026-12-10/evidence-followup.json).

Assessment: conversion detail loss is a real seeded-default operational risk, because the software neither seeds the required detail rules nor guides operators to configure them. It is not schema-impossible. Written migration procedures should require accountant-approved detail-rule configuration before any Article 29-style conversion import.

## 2. Reverse manual-voucher→GL integration is absent even when its setting is enabled

**Result: runtime-confirmed capability gap; artifact-corroborated.**

Manual accounting vouchers were approved and revoked with `ezyerp_gl_post_manual_avouchers` first unset and then persistently enabled. In both cases EzyERP GL document/entry counts did not change. Bytecode corroboration shows the setting is wired only through settings view/API/request/persistence classes and has no consumer implementation in the artifact.

Evidence: [ezyerp-runtime-legal-fixture-rehearsal-2026-12-10.md](ezyerp-runtime-legal-fixture-rehearsal-2026-12-10.md).

Assessment: forward GL→accounting-voucher integration exists for GL-generated vouchers, but reverse manual-voucher→GL posting does not. Operators must not treat the settings checkbox as executable functionality. Double counting through that reverse path is therefore not the main risk; the risk is missing GL records for manually approved cash/bank vouchers.

## 3. E-invoice issuance overwrites, then cancellation wipes, GL tax-row invoice references

**Result: runtime-confirmed exact behavior; artifact-corroborated; high-risk data-lifecycle finding.**

A controlled posted document carried operator-entered tax-row invoice references. A three-stage SQL capture shows:

1. pre-issuance: `invoice_form=1`, `invoice_serial=C26TEE`, `invoice_no=0000111`, `invoice_date=2026-12-10`;
2. manual e-invoice issuance with `C26TFF/0000222` returned HTTP 200 and overwrote the same tax row to `C26TFF/0000222`;
3. cancellation returned HTTP 200 and blanked `invoice_form`, `invoice_serial`, `invoice_no`, and `invoice_date`, while the tax row remained `ACTIVE`.

Evidence:

- [runtime-evidence-ezyerp-2026-12-10/sql-stage1-pre-issuance.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage1-pre-issuance.txt)
- [runtime-evidence-ezyerp-2026-12-10/sql-stage2-post-issuance.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage2-post-issuance.txt)
- [runtime-evidence-ezyerp-2026-12-10/sql-stage3-post-cancel.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage3-post-cancel.txt)
- [runtime-evidence-ezyerp-2026-12-10/threestage-issue-evidence.json](runtime-evidence-ezyerp-2026-12-10/threestage-issue-evidence.json)

Bytecode corroboration shows the e-invoice issuance path writes e-invoice form/serial/number/date into VAT tax rows and the cancellation path clears those fields. The separately stored e-invoice row keeps its own cancellation metadata; the destruction is on the accounting document tax row.

Assessment: operator-entered statutory invoice references are silently replaced at issuance and silently erased at cancellation. Combined with the already runtime-confirmed acceptance of cancel-issued, duplicate issuance, duplicate invoice numbers, and bogus uploads, this is a critical e-invoice correction/data-integrity risk. It does not by itself prove every real provider integration behaves the same way; it proves the free manual/sandbox implementation and GL-side coupling do.

## 4. CIT small-enterprise rate tier uses current-period revenue, not prior-year revenue

**Result: runtime-confirmed definite deviation; artifact-corroborated.**

A fresh parallel sandbox initialized TT99 with start date `2025-01-01`. It contained:

- posted 2025 sales revenue: `3,500,000,000`;
- posted 2026 sales revenue: `100,000,000`.

The generated `03/TNDN` year-2026 XML exported:

- `ctrevenue=100000000`;
- `cttotalRevenue=100000000`;
- `ctC8=15`;
- `ctC9=15000000`.

Law 67/2025 Article 10 uses prior-tax-period revenue for the 15%/17% small-enterprise tiers; Nghị định 320/2025 Article 11(4) defines that prior-year revenue basis. With prior-year revenue of 3.5 billion VND, the fixture falls in the 17% band. The generated 15% rate matches only the current-year 100 million VND revenue. The prior-year posted document was present in the same database/regime, so this is direct runtime evidence that tier selection uses current-period revenue rather than prior-year revenue.

Important nuance: the current-period revenue computation itself was correct in the fixture — the XML correctly excluded the 2025 sale from 2026 revenue. The deviation is specifically in tier-selection basis. Annualization and special cases remain untested.

Evidence:

- [runtime-evidence-ezyerp-2026-12-10/declaration-03TNDN-prioryear-test.xml](runtime-evidence-ezyerp-2026-12-10/declaration-03TNDN-prioryear-test.xml)
- [runtime-evidence-ezyerp-2026-12-10/evidence-cit-prioryear.json](runtime-evidence-ezyerp-2026-12-10/evidence-cit-prioryear.json)
- [runtime-evidence-ezyerp-2026-12-10/ezyerp-0.0.4-cit-prioryear-fixture.json](runtime-evidence-ezyerp-2026-12-10/ezyerp-0.0.4-cit-prioryear-fixture.json)

## 5. What remains unresolved

- FX-difference settlement runtime behavior.
- GL↔accounting-voucher duplicate/divergence behavior under fault injection.
- Revenue trigger defaults/order-pipeline behavior and deferred-revenue runtime behavior.
- SANDBOX provider toy XML shape, contract-order issuance path, submit/supplement/reconciliation endpoints.
- Authority/portal schema acceptance for any generated tax, e-invoice, or social-insurance file.
- Legal/accountant interpretation of the exact operational remediation needed for a real entity.

## Bottom line

The follow-up pass did not merely “add more evidence”; it changed the evidentiary posture:

- migration detail loss is **escapable but hidden/manual**, not impossible;
- reverse manual-voucher→GL integration is **runtime-absent despite a persistable setting**;
- e-invoice issuance/cancellation performs **runtime-confirmed overwrite-then-wipe** on GL tax-row invoice references;
- CIT reduced-rate selection is **runtime-confirmed to use the wrong statutory revenue-year basis** in the tested ordinary-entity fixture.

These are severe enough that generated statutory accounting/tax/e-invoice outputs should remain draft-only pending vendor remediation and Vietnamese accountant/legal review.
