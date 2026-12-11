# accounting 0.3.9 — artifact, migration/data-integrity and upgrade-rehearsal cross-check (2026-12-10)

Independent lane report. Verifies the accounting plugin 0.3.9 artifact for core 1.6.3, the 0.3.8→0.3.9 migration, the voucher/balance/ledger/transfer pipelines, and cross-checks 13 supplemental parent findings. Engineering evidence review, not legal advice.

> **Parent integration corrections after the later runtime/security lane (2026-12-10):**
> 1. Item 8 is no longer unresolved at the core boundary: existing corpus evidence verifies unsandboxed core Rhino, and the accounting runtime lane confirmed benign `java.lang.System.getProperty`/`Packages` probes pass formula validation.
> 2. Item 9 arithmetic is located in `AdminAccountingModelToResponseConverter`, not the fixed-cost report appender; the divide/round-up analysis therefore remains artifact-confirmed, while runtime output is still unverified.
> 3. Item 10's odd mapping did not fail at runtime: `GET /formulas/{id}` returned HTTP 200 despite the unused `userId` path variable.
> 4. Voucher-type validation has a narrower precise defect: RECEIPT/PAYMENT admin handler subclasses lack `@EzySingleton`, so their minimal entity validation does not execute; DEBT/GENERAL_PAYMENT/SUMMARY_RECEIPT/CONSOLIDATED_DEBIT admin handlers are annotated. Do not generalize to every type.
> 5. The legal wording “sequential chronological numbering” was corrected to “voucher name/number discipline”; Article 16 requires voucher name/number, while the lane did not establish a specific statutory sequential-numbering requirement.

## 0. Artifact identity

| Item | Value |
|---|---|
| 0.3.9 zip sha256 | `a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d` |
| 0.3.8 zip sha256 | `9b0ce6da5ba64175a4a7aee9cc72405c038ce3e6a61b5f48389085f985fd960f` |
| 0.3.8 availability | **the marketplace serves versioned downloads**: `/api/v1/released-projects/accounting/0.3.8/download` returns the zip (HTTP 206/200). The "latest-only" assumption in existing stack tooling is wrong — older versions ARE fetchable, so true upgrade rehearsals are practical. |
| Modules | admin-plugin + web-plugin; dependency `ecommerce`; jars: sdk (526 classes), admin (375), web (166) |
| SQL | 14 script files in admin resources/scripts; 30 tables created across 4 base scripts; 10 alter scripts |

## 1. Migration mechanism — runtime-confirmed

Evidence: live sandbox database, isolated disposable compose project only.

1. **The script runner is filename-keyed and runs at startup.** Executed scripts are tracked in `ezy_run_script_histories` (`module_name`, `module_type`, `script_name`, `run_at`). On every boot the platform runs any script present in the plugin resources but absent from the tracking table. Runtime proof: after deleting the tracking row for `alter_drop_invoice_tables.sql` and restarting the container, the script re-executed (new `run_at` 12:59:01) with no plugin version change.
2. **Execution order:** the 4 base scripts run in a fixed order (`invoice_voucher_report.sql → scripts.sql → ledger.sql → fixed_cost.sql`), then all alter scripts in **alphabetical filename order**. Observed live in tracking-table ordering.
3. **Same-filename content changes never re-run.** Because tracking is by filename only, if a base script's content changes between versions, existing installs keep the old schema unless an alter script covers the delta. This makes the alter scripts the ONLY upgrade path — any delta they miss is permanent schema drift for upgraded installs (fresh installs get the new CREATEs). Artifact-level inference from the confirmed mechanism.
4. **Statement-level error tolerance exists** (inference, medium confidence): on fresh 0.3.9 installs, `alter_report_tables.sql` statements (e.g. `ADD COLUMN report_type` on tables the base script already creates with that column) necessarily fail as no-ops, yet the script is recorded as run and the final schema is correct — so individual statement failures do not abort the file or the boot.

## 2. The 0.3.8→0.3.9 upgrade — decisive findings

### 2.1 RUNTIME-CONFIRMED data destruction (fixture U1)

The upgrade path executes `alter_drop_invoice_tables.sql`, whose entire content is:

```sql
DROP TABLE IF EXISTS `accounting_voucher_invoices`;
DROP TABLE IF EXISTS `accounting_invoices`;
```

No export, no archive table, no rename, no backup. Rehearsal in the disposable sandbox:

1. Created both tables with the 0.3.8-documented shape (invoice registry with `shop_id`/`order_id`/`parent_id` corrective chains/`url`; voucher-invoice join rows), seeded 3 invoices + 3 voucher links.
2. Deleted the tracking row (simulating a real 0.3.8 install where the script never existed).
3. Restarted — the runner executed the drop (12:59:01), both tables and **all rows are gone**; `SELECT` errors 1146.

**Any real 0.3.8 production data in these tables is irrecoverably destroyed by upgrading to 0.3.9 unless the operator takes an external database backup first.** Rollback to 0.3.8 does not help: the 0.3.8 base script uses `CREATE TABLE IF NOT EXISTS`, recreating empty tables. In 0.3.8 these tables were a live feature (corpus-verified: invoice document registry + voucher↔invoice linking), so real installations may carry accounting-document evidence in them.

### 2.2 Version diff shape (exact, byte-level)

Counting top-level classes (inner classes excluded): **0.3.8 = 811 files (sdk 379 / admin 287 / web 145); 0.3.9 = 969 (sdk 455 / admin 348 / web 166)** — parent's numbers exactly confirmed.

- **Removed: exactly 17 top-level classes — every one invoice-related** (`AInvoice`, `AVoucherInvoice`, `AVoucherInvoiceId`, `AInvoiceModel`, `SaveAInvoiceModel`, all invoice/voucher-invoice repositories and services across admin/sdk/web). The invoice feature is excised completely; zero `*Invoice*` classes remain in 0.3.9.
- **Added: exactly 175 top-level classes** — dominated by the new statutory-ledger catalog surfaces (ledger accounts, detail rules, transfer accounts, payment terms, tax rates) plus their controllers/services/repositories.
- **Changed: exactly 6 pre-existing top-level classes** (byte-level comparison of the 794 common classes): `AccountingConstants`, `AccountingTableNames`, `AccountingEntityToModelConverter`, `AccountingModelToEntityConverter`, `AdminAccountingModelToResponseConverter`, `AdminAccountingRequestToModelConverter`. **All other classes — including every voucher/transfer/balance service — are byte-identical between 0.3.8 and 0.3.9**, so every defect found in those services pre-dates 0.3.9.

### 2.3 Migration ordering and the contradictory alter chains

`alter_report_tables.sql` runs **before** `alter_tables_1.sql` (alphabetical). Observed final live schema: report tables carry surrogate `id` PKs + composite unique keys — consistent with base CREATE → alters. On an upgrade from 0.3.8 (composite-PK tables), the chain is plausible: `alter_report_tables` first adds `report_type` + migrates quantity rows, `alter_tables_1` then rebuilds PK shape. One integrity note: the quantity-report data migration is an `INSERT … SELECT` with a `NOT EXISTS` dedupe guard (idempotent — safe to re-run), but it **copies** rows to the new `report_type` shape without removing the old-format rows, and its entity-type translation table covers only 9 shop-scoped entity types (`accounting_paid_order_shop` → `PAID_ORDER` etc.). Any rows keyed by other entity types are silently not migrated; old-format rows persist with `report_type=''`. Classify: **definite partial-migration risk** for non-shop quantity data; not data loss.

### 2.4 Rollback risk

No down-scripts exist anywhere in the artifact. Rollback of the application code is possible; rollback of the data is not. Beyond the invoice drop, the PK-rebuilding alters are one-way. Classify: definite risk, artifact-evident.

## 3. Pipeline artifact analysis (voucher / balance / ledger / transfer / quantity / formula / report)

### 3.1 Vocabularies and state machines (exact enums from bytecode)

- `AVoucherStatus`: ADDED, UPDATED, CANCELLED, REVIEWING, APPROVED, REVOKE_APPROVAL, REJECTED
- `AVoucherType`: RECEIPT, PAYMENT, DEBT, GENERAL_PAYMENT, SUMMARY_RECEIPT, CONSOLIDATED_DEBIT
- `ALedgerEntryStatus`: ADDED, PROCESSED, CANCELLED · `ALedgerEntryOperation`: ADD, SUBTRACT
- `ALedgerEntryType`: REVENUE, EXPENSE, DEBT, NOMINAL_REVENUE, NOMINAL_PROFIT
- `ATransferStatus`: PENDING, PROCESSING, SUCCESS, FAILED
- `ALedgerAccountNature`: DEBIT, CREDIT, BOTH, NONE

### 3.2 Positive audit findings

- **Vouchers are never deletable** — `AVoucherService` exposes add/update/cancel/approve/revokeApproval/reject and no delete path; lifecycle changes append rows to `accounting_voucher_histories` (single new-status column; before-state inferable from prior rows).
- The ledger catalog added in 0.3.9 (accounts with `code`/`parent_id`/`level`/`nature`/`leaf`/`regime`/`system_account`, detail rules, transfer accounts) is a real hierarchical chart-of-accounts infrastructure — the substrate EzyERP's catalog config plugs into.
- Balance mutations are queue-processed with post-mutation balance snapshots, failure reasons and processing timestamps.

### 3.3 Confirmed defects (see §4 matrix for citations)

State-transition guards exist only for update-of-APPROVED; approve/revoke/cancel/reject have no guards; approve does not populate `approved_by`/`approved_at`; client-supplied status accepted on create; negative amounts and `currencyId=0` pass validation; transfer from-account key bug; ledger appender derives entry operation from the voucher's *current* status rather than the history event; no unique idempotency constraint on ledger entries/balance changes/transfers; formula validation executes user-submitted JavaScript server-side (Mozilla Rhino) with random numeric inputs.

### 3.4 EzyERP integration surface (item 11)

`AdminErpGlLedgerCatalogConfig` (in the EzyERP artifact) registers detail types, regimes (`erp_gl_regime_*`), a current-regime supplier, a ledger-account usage checker into the accounting plugin's `AdminALedgerCatalogManager` — the integration bridge is real and matches the parent's description. Note this means the accounting plugin's ledger catalog and EzyERP's GL are **two parallel account models** joined only through this catalog-config SPI.

## 4. Cross-check verdicts on the 13 supplemental items

Machine-readable matrix in the attached JSON. Summary:

| # | Verdict | Note |
|---|---|---|
| 1 diff shape | **CONFIRM** | exact numbers reproduced; 175 added / 17 removed / 6 changed byte-verified |
| 2 drop script | **CONFIRM + extended** | verbatim bare DROPs; runtime-proven destruction; ordering analyzed |
| 3 voucher defects | **CONFIRM** | each sub-item bytecode-verified (see JSON) |
| 4 current-status conversion | **CONFIRM** | `toDataRecord` reads `AVoucher.getStatus()` not the history row; same-batch approve+revoke yields two same-direction entries; balance appender has dedupe query, ledger appender none |
| 5 cancellation ordering | **CONFIRM** | original CANCELLED + inverse copy ADDED; processor consumes only ADDED → negative-only drift possible |
| 6 transfer key bug | **CONFIRM** | exact bytecode: `getFromEntityType/getFromEntityId` immediately followed by `getToAccountType()` ×2; `getFromAccountType()` never called in `addTransfer` |
| 7 transaction processor | **CONFIRM (mostly)** | no `SELECT … FOR UPDATE`/locking constructs visible; read-modify-write confirmed; `insufficient_balance` check exists **only on the transfer path** — ordinary balance changes have no negative rejection visible |
| 8 Rhino formula execution | **CONFIRM (execution) / INSUFFICIENT (shutter absence)** | `ThreadLocalRandom.nextInt` + `JavascriptExecutors.execute` in `AFormulaValidator` verbatim; Rhino is `org.mozilla.javascript` via core util; no ClassShutter/timeout visible at any accounting call site, but the executor lives in core — absolute absence not provable from this artifact alone |
| 9 reporting arithmetic | **REFINE/INSUFFICIENT** | Monday-anchoring confirmed (`DayOfWeek.MONDAY previousOrSame` in `AdminAFinancialReportAppender`); the exact divide/round-up arithmetic could not be located in the fixed-cost appender's visible bytecode in this pass — treat exact rounding claims as unverified; NET_PROFIT/tax-param claims not reverified |
| 10 formulasIdGet userId | **CONFIRM** | `formulasIdGet(long, long)` — two `@PathVariable long` params (second `userId`) on route `/formulas/{id}` |
| 11 catalog config | **CONFIRM** | bytecode verified in EzyERP artifact; delete-protection/hard-delete and validator-existence sub-claims not separately reverified (time-boxed) — marked inside JSON |
| 12 schema constraints | **CONFIRM** | unique keys exactly as stated, incl. odd `for_entity (from_entity_type, for_entity_id)` index on vouchers; no unique constraints on ledger entries/balance changes/transfers |
| 13 legal boundary | **CONFIRM with framing** | see §5 |

## 5. Legal boundary assessment (Luật Kế toán as consolidated in VBHN 41/VBHN-VPQH 2026)

Framing per assignment: boundary/capability risk, not blanket illegality. Articles 16/17/18 are unamended by Luật 56/2024 (verified in the TT99/TT133 cross-check).

- The plugin's vouchers are **operational payment/receipt/debt records**, not statutory accounting vouchers: they lack most Article 16 mandatory content elements as enforced fields (no signer metadata, no statutory voucher numbering discipline — `reference_number` is freeform, no enforced voucher name/number discipline), and the platform performs no Article 17 alteration protection on them beyond history rows.
- That is defensible **only if** the operator treats statutory vouchers as living elsewhere (paper or EzyERP GL documents). The danger zone is the upgrade path: if any operator used `accounting_invoices`/`accounting_voucher_invoices` as the registry of accounting-document evidence (their designed purpose in 0.3.8 — invoice document URLs with corrective chains), the 0.3.9 upgrade **destroys accounting records** in the sense of Article 17/18-adjacent retention duties (Luật Kế toán Điều 41: retention of accounting documents — vouchers/books must be retained 5/10 years per document type). Destroying them via an unattended migration is a compliance-critical event for the operator even though the software vendor's act is not itself "kế toán" wrongdoing.
- The state-machine gaps (guardless approve/revoke, editable REVOKE_APPROVAL vouchers, client-supplied status) mean the plugin cannot serve as the system of record for voucher integrity under Article 17(2)-style electronic-voucher expectations without compensating controls.

## 6. Items not verified / limitations

- No live 0.3.8-install-then-upgrade end-to-end rehearsal: although the 0.3.8 zip is now obtainable (discovery in §0), a full dual-install rehearsal was time-boxed out. The mechanism-level rehearsal (§2.1) exercises the identical runner+script path that a real upgrade uses, so confidence is high, but a full rehearsal remains the gold standard for the alter-chain ordering questions.
- Item 9 exact arithmetic; item 11 delete-protection sub-claims; item 8 ClassShutter absence inside core (needs core-artifact analysis); whether Rhino execution is sandboxed at the core layer.
- Fresh-install alter-statement error tolerance is inferred from final-state consistency, not log-verified.

## 7. Evidence inventory

Selected raw evidence retained in this corpus: [runtime-rehearsal-final-state.txt](runtime-evidence-accounting-2026-12-10/lane-a/runtime-rehearsal-final-state.txt) (migration tracking history after re-execution) and [diff-038-039.txt](runtime-evidence-accounting-2026-12-10/lane-a/diff-038-039.txt) (artifact hashes/counts/removed-class list). Full upstream SQL scripts and bytecode captures are not duplicated here; decisive snippets are analyzed in the main deep-dive report.
