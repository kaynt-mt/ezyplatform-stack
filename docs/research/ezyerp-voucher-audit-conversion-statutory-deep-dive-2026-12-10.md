# EzyERP 0.0.4 — Voucher Legality, Audit Trail, Retention, Conversion & Reconciliation Deep-Dive

**Scope.** Artifact-only verification against Luật Kế toán 88/2015 principles and TT99/2025 Articles 11/12/28/29 + Appendix III. Artifact evidence: `general-ledger.sql` DDL, sdk/admin bytecode, message guides. Established findings cited only: unpost deletes ledger rows/returns DRAFT; GL→voucher side effects warning-only; no TT99 conversion workflow UI found; printable vouchers conditionally strong; generic books conditional under Article 12.



**Parent correction/spot-check note.** Parent direct bytecode inspection materially narrows the lane's positive audit claim and strengthens its delete-chain concern. The history mechanism is real, but the snapshots are shallow: CREATE/UPDATE history stores only `documentNo`, `postingDate`, and `totalAmountOc`; POST/UNPOST history stores only `fromStatus`, `toStatus`, `postingDate`, `totalAmountOc`, and `totalAmount`. Neither path stores line accounts, quantities, taxes, partner details, descriptions, or the full posted ledger content. Parent also confirmed the delete chain: direct POSTED deletion is blocked, but `unpost` returns the document to DRAFT and `deleteUnpostedDocument` then permits deletion. Thus a once-posted document can be unposted and deleted end-to-end; surviving orphan history rows do not reconstruct the deleted accounting content. Treat the lane's “full lifecycle audit trail” wording as action/actor audit only, not full statutory content preservation.

## 1. Voucher creation and mandatory content

**V1 — Voucher mandatory-content fields largely present (exact match, structural).** `ezyerp_gl_documents` carries document_type/no, document_date AND posting_date separately, description, partner name/address/tax-code/contact, currency/exchange-rate, totals incl. original-currency and tax amounts — covering the Luật Kế toán Điều 18 mandatory voucher contents (tên/số/ngày chứng từ, tên địa chỉ người nộp/nhận, nội dung, số tiền, ngày tháng). **Missing: signer metadata** — no fields for người lập/kế toán trưởng/giám đốc signature blocks beyond creator_type/creator_id system attribution (electronic vouchers may rely on audit attribution; paper vouchers print signature lines — established as conditionally strong). *Exact match of data content; signer-evidence chain partial (insufficient evidence of statutory electronic-signature integration on vouchers — the signing subsystem covers PDF files, not GL vouchers specifically).*

**V2 — Chronological dual-dating (exact match).** Separate document_date/posting_date and per-branch+type document sequences (`ezyerp_gl_document_sequences` unique per branch/type with atomic next_number) support the statutory chronological-order requirement. Whether posting into prior periods after closing is blocked could not be fully verified — closing-balance machinery exists but enforcement scope unverified. *Exact match of mechanism; insufficient evidence on period-lock enforcement.*

## 2. Audit trail and immutability

**V3 — Lifecycle action/actor history exists, but snapshots are shallow (partial exact match — parent correction).** `ErpGlDocumentAction` = CREATE, UPDATE, POST, UNPOST, CANCEL, REGENERATE; `ezyerp_gl_document_histories` records action, `data`, actor_type/actor_id and timestamps. Parent bytecode inspection shows the stored `data` is only a few header/status fields, not full line/account/tax/partner content. This proves lifecycle auditing exists, but it does **not** satisfy the statutory requirement to preserve traces of the contents already recorded. *Exact match for action/actor audit mechanism; definite deviation-risk/capability gap for full-content correction evidence.*

**V4 — Posted-then-unposted documents can be deleted end-to-end (definite deviation — parent correction).** Parent direct bytecode confirms `deleteUnpostedDocument` blocks only documents still POSTED, executes the delete callback, and then deletes the document. Because `unpost` resets a POSTED document to DRAFT and deletes its entries, a once-posted voucher can be unposted and then deleted. History rows survive only as orphans and, per V3, contain only shallow header/status data. Luật Kế toán Điều 27-28 requires correction by adjustment/reversal vouchers, not deletion of recorded vouchers; vouchers must be preserved for the statutory retention period. *Definite deviation unless external immutable controls absolutely forbid unpost/delete for posted documents.*

**V5 — Unpost deletes ledger entries (definite deviation — established, cited).** Reversal-voucher mechanics (bút toán đỏ/điều chỉnh) rather than deletion is the statutory correction path. The regenerate action exists as a correction workflow with history — a partial mitigation — but regeneration overwrites rather than appends corrections (established warning-only side effects).

## 3. Opening-balance conversion and migration

**V6 — Account-mapping migration support exists (exact match of mechanism).** `ErpGlMigrationFields` includes TARGET_ACCOUNT_CODE beside ACCOUNT_CODE; `ezyerp_gl_migration_mappings` table + `AdminErpGlMigrationMappingService` manage source→target account mappings; migration data types cover ACCOUNT/PARTNER/EMPLOYEE/INVENTORY_ITEM/OPENING_BALANCE/OPENING_STOCK/FIXED_ASSET/TOOL/DOCUMENT; imported rows are skipped on re-import (idempotent). This mechanism CAN express the TT99/2025 conversion mappings (138→2281, 2413→2414, 338→332, 441/466→4118) as operator-configured mappings. **However no pre-seeded statutory conversion mappings were found** — correct conversion depends entirely on operator configuration with no validation of the statutory mapping set. *Exact match of mechanism; definite capability gap for statutory conversion guidance/validation.*

**V7 — Opening-balance detail richness (exact match).** Opening-balance migration rows carry object type/code, currency, debit/credit in original and base currency, invoice no/date, due date — sufficient for receivable/payable detail carry-over per Appendix III continuity requirements. *Exact match.*

## 4. Reconciliation and export

**V8 — Closing/reconciliation controls exist structurally (exact match of mechanism).** Closing-balance service + untransferred-balance detection (`hasUntransferredBalances` in the profit/loss transfer generator) support period-end reconciliation; trial-balance books exist (verified in the statements deep-dive). GL↔voucher reconciliation: regeneration is source-driven with history; documents carry source linkage (avoucher id update method). *Exact match of mechanism; runtime reconciliation behavior unverified — insufficient evidence on enforcement completeness.*

**V9 — Audit export exists (exact match).** Journal export produces Excel in the document-import layout, re-importable via the migration page, capped at 10000 documents/24 months per file (`erp_gl_journal_export_guide`) — a genuine extraction path for audit/retention. *Exact match; statutory retention-period (10-year Luật Kế toán) enforcement is the operator's archival responsibility — insufficient evidence of system-side retention controls.*

**V10 — Internal accounting rules (insufficient evidence).** No dedicated nội quy/quy chế kế toán nội bộ document-management feature found; the system relies on configuration documentation outside the artifact. *Insufficient evidence / capability gap.*

## Tally — after parent correction

| Classification | Count | Items |
|---|---|---|
| Exact match | 5 | V1 structural content, V2 chronology mechanics, V3 action/actor audit only, V6 migration-mapping mechanism, V7 opening detail, V8 reconciliation mechanism, V9 export path (overlap) |
| Definite deviation | 2 | V4 posted→unposted→deleted chain, V5 unpost deletes ledger entries |
| Definite capability gap | 2 | shallow history does not preserve full recorded content, statutory conversion mappings not pre-seeded/validated |
| Insufficient evidence | 4 | signer-evidence chain, period-lock completeness, retention enforcement, internal accounting rules feature |
