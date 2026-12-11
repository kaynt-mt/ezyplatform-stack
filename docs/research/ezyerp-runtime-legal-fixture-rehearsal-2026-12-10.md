# EzyERP 0.0.4 — Runtime Legal-Fixture Rehearsal Report

> **Parent integration note.** Lane runtime evidence reviewed before inclusion. Parent corrected the initial legal shorthand to the TT99 Article 28 comparison used in the central statutory report, reconciled first-pass allocation/reverse-integration uncertainty with the later successful follow-ups, and treats runtime confirmation as behavior evidence rather than legal certification. Offset creation/partial allocation, hard-delete-without-audit, and absence of reverse voucher→GL integration are runtime-confirmed; FX settlement remains unverified.

**Environment.** Isolated sandbox compose project on the research VM, core 1.6.3, plugins ecommerce 1.6.2 / ezypayment 0.2.6 / accounting 0.3.9 / ezyerp 0.0.4 / ezyarticle 1.5.9 (+ ezycrm 0.6.3, ezylogin 0.4.9, ezymail 0.3.4). Fresh database; TT99 regime initialized via `POST /ezyerp/api/v1/gl-initialization` (seeded 192 accounts, 149 default accounts, **29 closing-transfer accounts**, 62 detail rules, 10 tax rates — runtime evidence that closing-transfer rules ARE pre-seeded, refining the earlier insufficient-evidence item). Admin API under `/ezyerp/api/v1` with bearer auth. All evidence below is runtime DB/API capture; artifact inferences remain labeled ART. No production system touched.

## Fixture 1 — Voucher post/unpost/edit/delete lifecycle: RUNTIME-CONFIRMED (highest-risk inference upgraded)

Sequence executed: create manual GENERAL voucher TEST-001 (debit 6421 / credit 1111, 5,000,000) → post → inspect → unpost → inspect → delete.

- **Post succeeds with warnings only, never blocking**: response `{"status":"POSTED","warnings":{"lines[0].creditAccountId":"negativeCash","...missing dimensions"}}`. Runtime-confirms negative cash is **warning-only, not blocked** (upgrades ART T3 to runtime-confirmed). Missing department/expense-item/cash-flow dimensions likewise warnings.
- **Entries created**: 2 rows in `ezyerp_gl_entries` (DEBIT/CREDIT with full dimensional columns and `sort_key` encoding document date+number — chronological sequencing support).
- **Unpost deletes entries**: after unpost, `ezyerp_gl_entries` count for the document = **0 rows**; document returns to DRAFT. Runtime-confirms the established ART deviation (no reversal entries — physical deletion).
- **Once-posted document deleted end-to-end**: after unpost, `DELETE /gl-documents/1` returned **HTTP 204**; `ezyerp_gl_documents` row count = 0. History rows survive orphaned (4 rows: CREATE/UPDATE/POST/UNPOST) **but their `data` payloads contain only thin summaries** — e.g. POST payload `{"fromStatus":"DRAFT","toStatus":"POSTED","postingDate":"2026-01-15","totalAmountOc":"5000000"}` — **no line/account/amount detail**. Runtime verdict: a posted voucher can be erased end-to-end and surviving history **cannot reconstruct the posted content** (no account codes, no line amounts, no descriptions beyond totals). This upgrades the strongest artifact inference to runtime-confirmed behavior evidence against the TT99 Article 28 correction-trace expectations analyzed in the parent statutory report.
- **Period lock hard-blocks**: after `POST /gl-period-closings/lock` (locked_until_date 2026-01-31), posting a document dated 2026-01-15 returned HTTP error `{"postingDate":"locked"}`. Runtime-confirms period-lock enforcement exists and blocks posting into locked periods. (Lock endpoint schema discovery cost noted: field name `lockedUntilDate` as epoch millis; `period`/`month`/`year` variants rejected.)

## Fixture 2 — GL ↔ accounting-voucher integration: RUNTIME-CONFIRMED

Sequence: configure bank account (required — validates the parent hint) → post BANK_RECEIPT BR-001 (10,000,000, partner-linked receivable) → inspect → unpost → inspect.

- **Posting auto-creates an accounting voucher**: `accounting_vouchers` row appeared with voucher_type=**RECEIPT**, status=APPROVED, reference_number=BR-001, `for_entity_type=ezyerp_gl_documents`/`for_entity_id=4`, review_notes=`erp_gl_document_posted`; GL document carries `avoucher_id=1` backlink. Integration is live in the GL→voucher direction.
- **Zero rows in `accounting_ledger_entries` throughout** — runtime-consistent with the bytecode finding that the ledger-entry appender processes only GENERAL_PAYMENT/SUMMARY_RECEIPT/CONSOLIDATED_DEBIT types, and RECEIPT is not registered: **the accounting plugin's own ledger does not reflect GL-generated receipts** — a reconciliation/coverage gap runtime-confirmed at sandbox scale.
- **Unpost flips the voucher to REVOKE_APPROVAL, never deletes it**: after unpost the voucher row survives with status=REVOKE_APPROVAL, review_notes=`erp_gl_document_unposted`; GL entries deleted; document back to DRAFT. Note the asymmetry: the accounting-voucher side uses status-transition reversal semantics (healthier audit behavior) while the GL side physically deletes entries.
- Reverse-direction integration (manual voucher → GL) was unresolved in the first pass but is resolved by the follow-up below: it is runtime-confirmed absent even with the exposed setting enabled.

## Fixture 3 — Treasury allocation / negative cash: PARTIAL RUNTIME CONFIRMATION

- Negative cash: runtime-confirmed warning-only in fixture 1 (post succeeded into negative cash with a warning, no block).
- Payment-allocation mechanism: `GET /gl-document-offsets/candidates` after posting SALES doc SALE-001 (20,000,000 credit sale) and BANK_RECEIPT BR-002 (8,000,000) correctly reports the unpaid sale with `remainingAmountOc: 20000000` on the payments side and the unallocated receipt `remainingAmountOc: 8000000` on the debts side — the **allocation is a manual offset operation** (AdminErpGlManualOffsetController), not automatic on receipt posting. Customer-receipt document type could not be created via the generic documents endpoint (`documentType: invalid` for CUSTOMER_RECEIPT — appears to require the debt-payment workflow path). Initial allocation POST attempts were rejected (`fields: invalid`) in the first pass; the follow-up pass below cracked the asymmetric schema and superseded that limitation for partial allocation. FX-difference posting remains insufficient runtime evidence.

## Fixture 4 — Revenue trigger / deferred revenue smoke: INSUFFICIENT RUNTIME EVIDENCE

- No revenue-trigger-related keys found in `ezy_settings` after initialization (defaults live in code, not seeded rows) — runtime default unverified.
- Zero entries on account 3387 (id 103) — consistent with ART finding R2 (no deferred-revenue mechanism) but not independently probed (ecommerce order pipeline not exercised — setup cost too high for the window).

## Additional runtime facts captured

- GL initialization seeds TT99 chart: 192 accounts incl. correct leaf structure (posting to non-leaf accounts rejected server-side: `{"lines[0].creditAccountId":"notLeaf"}` — runtime-confirms leaf-account enforcement).
- Voucher enum confirms document family; CUSTOMER_RECEIPT/SUPPLIER_PAYMENT exist in enum but creation path is workflow-specific.
- Exact timestamps/IDs: document ids 1-6, entries captured in rehearsal artifacts; raw HTTP/database capture files are preserved under [runtime-evidence-ezyerp-2026-12-10/lane-a/](runtime-evidence-ezyerp-2026-12-10/lane-a/).

## Classification summary

| Fixture | Classification |
|---|---|
| F1 unpost deletes entries | runtime-confirmed |
| F1 once-posted document deletable end-to-end; history cannot reconstruct content | runtime-confirmed |
| F1 negative cash warning-only | runtime-confirmed |
| F1 period-lock hard block | runtime-confirmed |
| F2 GL→voucher integration live; REVOKE_APPROVAL on unpost; accounting ledger not reflecting RECEIPT | runtime-confirmed |
| F2 reverse integration | runtime-confirmed absent in follow-up |
| F3 allocation candidates/remaining tracking, manual-allocation design | runtime-confirmed |
| F3 actual offset creation / partial settlement | runtime-confirmed in follow-up; FX difference remains insufficient runtime evidence |
| F4 revenue trigger defaults, 3387 runtime behavior | insufficient runtime evidence |
| leaf-account enforcement | runtime-confirmed |
| transfer accounts pre-seeded (29) | runtime-confirmed |


## Follow-up pass — payment allocation cracked: RUNTIME-CONFIRMED

Payload schema cracked via UI JavaScript (`gl-document-offsets/add.html`): the POST body is asymmetric — `payments` items use `{paymentType, paymentDocumentId, amountOc}` while `debts` items use `{debtType, debtDocumentId, amountOc}`; query fields branchId/accountId/partnerType/partnerId/currencyId/debtSide required. Additional trap: the candidates endpoint swaps sides depending on currencyId/debtSide being supplied — without them, the arrays are inverted (documented UI-facing behavior; without debtSide the sale appeared under `payments`).

Executed sequence: SALE-001 credit sale 20,000,000 (posted, paymentMethod CREDIT) + BR-002 bank receipt 8,000,000 (posted) → `POST /gl-document-offsets` allocating 8,000,000 → **HTTP success `{"count":1}`**, row in `ezyerp_gl_document_offsets`: debt_document_id=5, payment_document_id=6, amount_oc=8000000, exchange_difference=0, status ACTIVE.

Runtime-confirmed allocation behaviors:
- **Partial allocation correct**: after allocation, candidates show the payment BR-002 fully consumed (absent from candidates) and SALE-001 remaining reduced 20,000,000 → **12,000,000**.
- **Fully-consumed payments cannot be re-allocated**: a second allocation attempt against the same payment returned `{"payments[0].paymentDocumentId":"invalid"}` — over-allocation protection runtime-confirmed at the candidate level.
- **Offset deletion is a hard delete with no trace**: `DELETE /gl-document-offsets/1` returned 204; row count went to 0; candidates fully reverted (BR-002 back at 8,000,000, SALE-001 back at 20,000,000). No history/audit rows for allocation create/delete were observed (offsets have no history table) — allocation operations are unaudited, notable given treasury sensitivity.
- FX-difference settlement (exchange_difference non-zero path) not exercised — requires foreign-currency documents; insufficient runtime evidence.
- Reverse voucher→GL integration was still unexercised at this point; the second follow-up below resolves it as runtime-confirmed absent.

Attempted-and-rejected shapes (for the record): symmetric paymentType keys both sides; debtDocumentId keys both sides; amounts as strings; debtSide omitted; DEBIT/CREDIT/BOTH variants — all `{"fields":"invalid"}` until the asymmetric shape plus correct side assignment.

## Second follow-up pass — reverse voucher→GL integration: RUNTIME-CONFIRMED ABSENT

Bounded pass per assignment. Fixture: smallest valid manual accounting vouchers created via `POST /accounting/api/v1/avouchers/add` (type RECEIPT, currencyId 6, amounts 3,000,000 / 4,000,000, epoch-millis issueDate) — accepted immediately (`{"addedId":3}`, `{"addedId":4}`), no extra validation friction.

### Setting-enable evidence chain

- `PUT /ezyerp/api/v1/settings` rejects snake_case keys (`UnrecognizedPropertyException ... 65 known properties` — captured in container logs); the correct form is the full camelCase settings object. `glPostManualAvouchers` is a genuine property of `AdminSaveErpSettingsRequest`.
- After iterating enum values against validator errors (glSalesRevenueTrigger DELIVERY, glRetailCustomerMode SINGLE_PARTNER, inventoryOnlineOrderWarehouseMode DEFAULT_WAREHOUSE, inventorySalesDeductTrigger DELIVERY, glDebtLimitCheck NONE, attendanceLatenessPolicy RECORD_ONLY, glShippingFeeAccountRole SALES_REVENUE_SERVICE), the save succeeded: runtime DB row `ezy_settings.setting_name = 'ezyerp_gl_post_manual_avouchers', setting_value = 'true'` — runtime-confirmed the setting is persistable.
- Note: `glSalesRevenueTrigger` had to be supplied as DELIVERY (valid values ORDER_APPROVED/DELIVERY/INVOICE_ISSUED/PAYMENT_COMPLETED — runtime-confirmed enum surface).

### Approve/revoke with setting ON — zero GL effect

With the setting enabled, manual voucher 4 was approved then revoked; voucher 3 had been approved/revoked earlier with the setting unset:

| Checkpoint | ezyerp_gl_documents | ezyerp_gl_entries | accounting_ledger_entries | voucher status |
|---|---|---|---|---|
| approve voucher 3 (setting off) | 5 | 6 | 0 | APPROVED |
| revoke voucher 3 (setting off) | 5 | 6 | 0 | REVOKE_APPROVAL |
| approve voucher 4 (setting ON) | 5 | 6 | 0 | APPROVED |
| revoke voucher 4 (setting ON) | 5 | 6 | 0 | REVOKE_APPROVAL |

No new rows in `ezyerp_gl_documents`, `ezyerp_gl_entries`, or `accounting_ledger_entries` at any point (pre-existing counts unchanged). Container logs show only the accounting plugin's own `AdminAAccountBalanceChangeFromAVoucherAppender` processing voucher 4 ("convert avoucher 4 - RECEIPT to account balance change without change" — skipped because `changeAccountBalance` was not set); **no EzyERP appender or GL consumer ever fires**.

### Bytecode corroboration — the setting is write-only plumbing

- `glPostManualAvouchers` appears in exactly 4 classes across the entire artifact: `AdminSettingsController` (view), `AdminApiSettingController` (API), `AdminSaveErpSettingsRequest` (the field), `AdminEzyERPSettingService` (persistence). **No consumer class anywhere** — no appender, no service logic, no scheduler reads it.
- All `AVoucher` references in ezyerp jars are the GL→voucher direction only: `ErpGlDocument.avoucherId` field, `AdminErpGlVoucherService`, source generators for partner payment/payroll — i.e. GL documents creating accounting vouchers. Zero classes implement the reverse direction (manual avoucher → GL document/entries).
- No category-mapping classes exist either (the messages.properties guide text "posted to the general ledger by their category mapping" has no implementation in the artifact).

### Classifications

| Claim | Classification |
|---|---|
| Manual voucher approval creates/updates EzyERP GL artifacts | runtime-refuted (setting off AND on: zero rows, zero consumer log lines) |
| Manual voucher revoke-approval reverses EzyERP GL artifacts | runtime-refuted (same) |
| `ezyerp_gl_post_manual_avouchers` has executable effect | runtime-refuted + artifact-corroborated capability gap: setting persists but has no consumer anywhere in the codebase — it is dead write-only plumbing with UI label and guide text |
| Manual voucher → accounting ledger entries | insufficient runtime evidence for balance-change path only (changeAccountBalance unset in fixture); not GL-relevant |
