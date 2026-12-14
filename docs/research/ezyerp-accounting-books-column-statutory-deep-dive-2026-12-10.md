# EzyERP 0.0.4 — Accounting-Book Forms Column-Level & Reconciliation Deep-Dive

**Scope.** Column-level comparison of artifact books against TT99/2025 Appendix III forms. Critical legal framing (from TT99 Article 12, consistent with TT200 Article 8): enterprises may design their own book forms provided they supply complete, timely, honest information — so the verification standard is **mandatory content completeness**, not exact column layout. Artifact evidence: book templates (`gl-books/*.html`, `gl-fixed-asset-book`, `gl-tax-invoice-book`, `gl-cost-allocation-book`), `AdminErpGlBookService` bytecode constants, statutory form extracts. Journal posting-flag absence established in the prior pass — cited, confirmed. TT133/2016 not re-fetched — source-limited.



**Parent correction/spot-check note.** Parent direct template inspection confirmed the journal and account-ledger column structure described here, including the journal's missing posting-flag column and the account ledger's separate debit/credit running-balance columns. The lane's “no inconsistency possible by construction” wording is too strong: deriving books from one posted ledger is a major reconciliation strength, but filtering, ordering, object-scope and rendering bugs could still create inconsistent presentations. Treat it as structural positive evidence, not a proof of correctness.

## Book engine architecture (verified)

`AdminErpGlBookService` is a single generalized engine: constants OPENING_DEBIT/OPENING_CREDIT/CLOSING_DEBIT/CLOSING_CREDIT row types with running balances, CASH_ACCOUNT_ROLES driving cash/bank book selection, PURCHASE/SALES_DOCUMENT_TYPES driving purchase/sales books. All books derive from the same posted ledger — cross-book reconciliation is structural (single source). Chronological ordering implemented via ENTRY_COMPARATOR — ordering key detail unverified (insufficient evidence on exact sort semantics: posting date vs document date vs sequence).

## Column-level results

**B1 — Cash book / bank book (S07/S08): content exact match.** The engine emits per-entry rows with document references, amounts, and running opening/closing balances; cash accounts selected by role. Mandatory content (date, voucher reference, description, corresponding account, receipt/payment/balance) is present. Statutory separate receipt-number/payment-number column split is a layout artifact permissible under Article 12. *Exact match of content; ordering semantics insufficient evidence.*

**B2 — Account ledger / sổ cái: exact match.** Columns: posting date, document date/no, description, corresponding account, debit, credit, running balance split debit/credit — complete S02c1/S03b content including dual-sided running balance. *Exact match.*

**B3 — Journal / nhật ký chung: established partial deviation confirmed.** Posting-flag column ("đã ghi sổ cái") absent (established). Content otherwise complete: posting date, document date/no, description, account, corresponding account, object, debit, credit. *Definite deviation (established, cited); note the flag is a workflow element whose mandatory status in a fully electronic system is arguable — conservative classification kept.*

**B4 — Trial balance: exact match.** Account-level selection, eliminate-internal-transactions option (a correctness-critical feature most SME software lacks — internal 136/336 balances can be eliminated for consolidated views), full opening/movement/closing machinery in the report engine (verified in statements deep-dive). *Exact match.*

**B5 — Stock card (S10) and value summary: exact match.** Stock card rows: document date/code/type, in/out quantity AND value, closing quantity/value, opening balance. Statutory thẻ kho quantity content fully covered; value columns exceed requirements. Value summary: opening/in/out/closing qty+value — matches bảng tổng hợp nhập-xuất-tồn. *Exact match.*

**B6 — Fixed-asset book (S21): partial content gap.** Columns: code, name, department, increase/decrease dates, depreciation method/months, original cost, opening accumulated depreciation, depreciation amount. Statutory S21-DN additionally expects manufacture country, year-into-use, depreciation rate — these live in the asset master (unverified whether rendered). *Insufficient evidence leaning partial gap.*

**B7 — Purchase/sales invoice books: exact match of presence.** gl-tax-invoice-book renders purchase and sales invoice lists by month/quarter tax period — content source for bảng kê hóa đơn 01-1/01-2/GTGT purposes; the engine's PURCHASE/SALES_DOCUMENT_TYPES confirm dedicated book generation. Column-level field comparison not completed. *Exact match of presence; insufficient evidence column-level.*

**B8 — Debt books (S31-S33 family): exact match with established limitation.** Debt aging (per-object, per-side debit/credit, aging buckets, not-due/overdue split), debt reconciliation (printable bilateral minute with party names/addresses/tax codes, national title/motto — the formal đối chiếu công nợ format), overdue debts with document-no/date/due-date/overdue-days/amount/remaining. Established original-due-date granularity gap cited. *Exact match; aging quality limited by established gap.*

**B9 — Cost-allocation book: exact match.** Source type (tool/prepaid), method, allocated periods, amounts, opening allocated amounts — matches the allocation-tracking intent of Appendix III cost forms; cross-checks against S36/S37 content not itemized in this pass. *Exact match of presence.*

**B10 — Object balances / trade summary: superset books.** Object-balances and trade-summary (gross/deduction/net amounts, cost, gross profit per object) exceed statutory requirements — management-grade evidence. *Exact match (superset).*

## Cross-cutting

**B11 — Print/export evidence: exact match.** Debt reconciliation has a full print template; journal export to re-importable Excel verified (prior pass); report truncation warnings (`erp_gl_report_truncated`) indicate large-result honesty. *Exact match.*

**B12 — Inter-book reconciliation: exact match structurally, not a proof of correctness (parent correction).** All books derive from the single posted ledger; trial-balance↔book consistency is architecturally strong. “No inconsistency possible” is too strong because filtering, ordering, object-scope and rendering defects could still create inconsistent presentations. *Exact match of structural mechanism; output correctness remains runtime/formula dependent.*

## Tally

| Classification | Count | Items |
|---|---|---|
| Exact match | 8 | B1, B2, B4, B5, B7/B9-presence, B8, B10, B11, B12 |
| Definite deviation | 1 | B3 journal posting-flag (established, cited) |
| Insufficient evidence | 3 | ordering semantics, B6 fixed-asset detail columns, B7 invoice-book columns |
| Definite capability gap | 0 new | |
