# EzyERP 0.0.4 — Cash/Bank Treasury, Advances, Debt Settlement & Book Evidence Deep-Dive

**Scope.** Artifact-only verification of treasury documents, payment allocation, advances, debt aging/reconciliation, and cash/bank book evidence against TT99/2025 (and TT133/2016 where applicable; TT133 text not re-fetched — source-limited items marked). Established findings cited only: debt aging original-due-date evidence gap.



**Parent spot-check note.** Parent direct DDL inspection confirmed `ezyerp_gl_document_offsets` is a many-to-many debt/payment allocation table carrying per-allocation original/base amounts and `exchange_difference`; bank-statement repository/controller classes exist; and no advance-named classes were found in the inspected admin artifact tree. This supports the lane's central positive allocation finding and the employee-advance capability gap.

## 1. Treasury document types and account mappings

**T1 — Full receipt/payment document family exists (exact match).** GL document types: cash_receipt, cash_payment, bank_receipt, bank_payment, bank_transfer (internal), cash_count, customer_receipt, supplier_payment — covering phiếu thu/chi and bank-credit/debit-advice equivalents of TT99 voucher guidance, plus specialized partner-payment types that carry object linkage. Account mappings are configurable default-account roles rather than hardcoded — operator-dependent correctness, mechanism capable. *Exact match of document architecture.*

**T2 — Cash count (kiểm kê quỹ) documents exist (exact match).** `AdminErpGlCashCountControllerService` + item service implement cash-on-hand count documents — the statutory periodic cash-inventory evidence. *Exact match.*

**T3 — Negative-cash control is warning-only (definite capability gap, control weakness).** Setting `erp_gl_negative_cash_warning` only "warn[s] when a cash fund or bank account goes below zero". A cash fund physically cannot go negative; blocking enforcement is absent. Not a legal-text violation per se (the statute doesn't mandate system behavior) but a material internal-control weakness for treasury legality. *Definite capability gap of enforcement.*

## 2. Payment allocation and settlement

**T4 — Many-to-many payment allocation with FX difference (exact match — strong).** `ezyerp_gl_document_offsets` links debt documents to payment documents many-to-many with per-allocation amount_oc/amount and **exchange_difference** — supporting partial settlement, one-payment-many-invoices, many-payments-one-invoice, and the TT99 foreign-currency settlement-difference recognition at allocation level. *Exact match.*

**T5 — Bank statement import and matching exists (exact match).** `AdminErpGlBankStatementMatchingService` matches imported statement lines (generic CSV/Excel formats) to documents with matched/ignored line statuses — bank reconciliation evidence comparable to TT99 đối chiếu ngân hàng expectations. Statement-line-to-payment linkage plus unmatched-line visibility. *Exact match of mechanism; matching-rule sophistication (amount/date tolerance) unverified — insufficient evidence on match quality.*

**T6 — Payment↔invoice↔GL linkage chain (exact match).** Documents carry partner/object linkage, offsets carry allocation linkage, bank-statement lines carry match linkage — the full invoice→receipt→bank-statement evidence chain can be reconstructed. *Exact match structurally.*

## 3. Advances

**T7 — No employee-advance (tạm ứng, TK141) subsystem (definite capability gap).** Zero advance classes/services; no advance lifecycle (advance request → settlement → refund of excess). TT99/2025 account-141 guidance requires advance settlement tracking per employee with settlement deadlines. Manual journal entries can record 141 movements but no object-level advance aging/settlement workflow exists. Contract top-ups are prepayment balances of a different nature (customer/supplier contract balance, not employee advances). *Definite capability gap.*

**T8 — Long-term deposits (244) no dedicated support (capability note).** Same manual-only situation as other object-detail accounting; not separately verified.

## 4. Debt aging and reconciliation

**T9 — Debt aging/reconciliation books exist (exact match of presence).** Templates: debt-aging, debt-reconciliation, overdue-debts, object-balances; `AdminErpGlDebtAnalysisService` computes per-object debts with aging amounts. Original-due-date granularity gap established earlier — cited. *Exact match of book presence; aging quality limited by established due-date gap.*

**T10 — Internal reconciliation (exact match of presence).** gl-internal-reconciliation module exists for inter-branch/internal-account reconciliation (136/336 family) — mechanism present, depth unverified. *Insufficient evidence on completeness.*

## 5. Correction/audit behavior

**T11 — Treasury documents inherit the GL lifecycle/audit findings (cited).** Same history actions, same unpost-delete-established-deviation, same hard-delete risk as all GL documents — no treasury-specific protection. Cash vouchers carry the highest fraud sensitivity; the established unpost/delete findings apply with amplified impact here. *Cited; insufficient evidence on treasury-specific guards.*

## Tally

| Classification | Count | Items |
|---|---|---|
| Exact match | 6 | T1, T2, T4, T5, T6, T9/T10-presence |
| Definite capability gap | 2 | T3 negative-cash enforcement, T7 advances |
| Insufficient evidence | 2+ | T5 match quality, T10 depth, T11 guards |
| Definite deviation | 0 new | (established findings cited) |
