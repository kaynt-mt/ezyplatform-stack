# Accounting 0.3.9 deep dive — artifact, runtime, migration, security and legal boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — independent artifact/migration and runtime/security cross-checks integrated; fixed-cost allocation, cancel-before-processing race and full dual-version upgrade rehearsal remain open  
Scope: free `accounting` plugin 0.3.9, compared with 0.3.8, on the EzyPlatform free-commerce stack. This report does not implement fixes and is not legal, accounting, tax or audit certification.

## 1. Executive verdict

Accounting 0.3.9 is best understood as an **operational money-movement and management-reporting kernel**, not as statutory accounting. It can record vouchers, enqueue balance movements, maintain operational ledger-entry/report cubes, evaluate editable JavaScript formulas, and expose a new ledger-account catalog SPI that EzyERP uses. It does not by itself provide Vietnamese statutory vouchers, statutory books, invoice retention, double-entry posting, period close, or legally sufficient evidence controls.

The most important findings are:

| Severity | Finding | Current evidence class |
|---|---|---|
| Critical | Upgrading to 0.3.9 runs `DROP TABLE IF EXISTS accounting_voucher_invoices` and `DROP TABLE IF EXISTS accounting_invoices` with no archive, export or copy. Any invoice data still present is irreversibly lost unless the operator made an external backup. | Runtime-confirmed destructive migration in isolated rehearsal |
| Critical | Voucher lifecycle has no real state machine beyond “do not update an APPROVED voucher.” Approve/reject/cancel/revoke endpoints accept transitions from almost any current state. Client-supplied `status` is accepted on creation and can directly bypass approval. | Runtime-confirmed |
| Critical | Voucher-history appenders filter history rows by status but then read the voucher's **current** status. Same-batch approval+revocation produced inverse-only financial effects for a zero-net voucher lifecycle. | Runtime-confirmed |
| Critical | Cancellation before processing can skip the original entry and process only its inverse copy, causing negative-only financial effects. The same ordering hazard exists for ledger entries/reporting and account-balance changes. | Artifact-confirmed design defect; exact cancel-before-processing race still inconclusive |
| Critical | Server-side formulas are Mozilla Rhino JavaScript, submitted through authenticated admin APIs, and validation itself executes the submitted formula. A benign `java.lang.System.getProperty` probe passed validation; core evidence shows unsandboxed Rhino plus `getBean`. Formula authoring is code-execution-equivalent. | Runtime-confirmed dangerous execution surface |
| High | The transaction processor and account-creation appender are not started by default. Voucher approval can enqueue balance changes while no processor applies them unless the operator explicitly starts `accounting_transaction_processor`. | Runtime-confirmed fresh-install state |
| High | Ordinary balance changes can drive balances negative, and vouchers for entities without accounts can write shared phantom `account_id=0` balance rows. Only transfers reject negative resulting balances. No visible row locking protects read-modify-write balance updates. | Runtime-confirmed negative/phantom balances; concurrency impact unverified |
| High | `ATransferService.addTransfer` resolves the from-account using `model.getToAccountType()` rather than `model.getFromAccountType()`. Mixed-type transfers can therefore bind the wrong or zero account. | Artifact-confirmed; runtime reachability depends on integrating plugins |
| High | `AdminReceiptAVoucherHandler` and `AdminPaymentAVoucherHandler` lack `@EzySingleton`, so minimal entity-field validation does not execute for the two ordinary voucher types; exact zero/blank entity-field vouchers were accepted. | Runtime + bytecode-confirmed inherited defect |
| High | Voucher approval does not set `approved_by_admin_id`, `approved_by_user_id` or `approved_at`; those response fields are therefore misleading as approval evidence. History rows are the only actor evidence. | Runtime-confirmed |
| High | `AccountingModelToEntityConverter.mergeToEntity(SaveAVoucherModel, AVoucher)` contains `entity.setName(entity.getName())`, so the request name is never copied into the voucher. | Runtime-confirmed inherited defect |
| High | Repeated approval can duplicate ledger entries because the voucher→ledger appender has no visible dedupe query; financial-report cubes can then double-count. | Artifact-confirmed design risk; runtime confirmation pending |
| High | Invoice/voucher-invoice model, repository and service classes are removed entirely in 0.3.9, so even before the DROP migration there is no plugin code path that can read the old rows. | Artifact-confirmed diff |
| Medium | Master-data deletion is mostly hard delete with no history. Ledger accounts have usage/system/children checks, but detail rules, transfer accounts, payment terms and tax rates are hard-deletable. | Artifact-confirmed |
| High | Fixed-cost approval semantics are weak: create/update default directly to APPROVED, status is not enum-validated, negative amounts and invalid months are accepted, soft-deleted amounts can be resurrected, and an invalid month can later crash the off-by-default report appender. | Artifact-confirmed validation/design risk; runtime confirmation pending |
| Medium | Daily and weekly fixed-cost allocation can drift: daily allocation rounds every day up; weekly allocation uses the Monday week's month and multiplies a seven-day share even across month boundaries. | Artifact-confirmed arithmetic risk; runtime confirmation pending |
| High | Quantity reports can be wrong before any runtime attack: first rejected-before-paid order histories can increment paid-order counts, while delivery weight aggregation does not multiply unit weight by item quantity and collapses variants by product id. | Artifact-confirmed arithmetic defects; runtime confirmation pending |
| Low | `GET /api/v1/formulas/{id}` declares an absent `@PathVariable userId`, but runtime returned HTTP 200; the framework tolerates the mismatch. | Runtime-refuted as a functional outage; remains a mapping-quality anomaly |
| Medium | `dependencies.xml` contains duplicate `<accounting.version>` values, first 0.3.8 then 0.3.9. | Artifact-confirmed packaging hygiene issue |
| Positive | All 71 extracted admin API routes are annotated `@Authenticated`; the web module exposes no API routes in the scanned artifact. | Artifact-confirmed route scan |
| Positive | Ledger-account deletion is guarded for system accounts, parents with children, and accounts reported as used by registered integration checkers. | Artifact-confirmed |
| Positive | Ledger catalog SPI is real and is used by EzyERP to register regimes, detail types, usage checks, system-account edit permission and balance-recalculation requests. | Artifact-confirmed cross-artifact decompilation |

## 2. Artifact identity and 0.3.8→0.3.9 delta

| Coordinate | accounting 0.3.8 | accounting 0.3.9 |
|---|---:|---:|
| ZIP size | 1,440,408 bytes | 1,748,739 bytes |
| ZIP SHA-256 | `9b0ce6da5ba64175a4a7aee9cc72405c038ce3e6a61b5f48389085f985fd960f` | `a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d` |
| ZIP entries | 117 | 150 |
| JAR entries | 4 | 4 |
| SQL scripts | 13 | 14 |
| Decompiled sdk/admin/web files | 379 / 287 / 145 = 811 | 455 / 348 / 166 = 969 |
| Module types | admin-plugin + web-plugin | admin-plugin + web-plugin |
| Plugin dependency | ecommerce | ecommerce |
| `info.properties` Java | 1.8 | 1.8 |

The exact class-set delta is narrow despite the large file-count increase:

- **175 added decompiled files**. Most belong to the new ledger-account catalog, detail rules, transfer accounts, payment terms and tax-rate surfaces.
- **17 removed files**, all invoice-related:
  - `AInvoice`, `AVoucherInvoice`, `AVoucherInvoiceId`
  - `AInvoiceModel`, `SaveAInvoiceModel`
  - `AInvoiceRepository`, `AVoucherInvoiceRepository`
  - `AInvoiceService`, `AVoucherInvoiceService`
  - corresponding admin/web repository/service wrappers
- **6 pre-existing files changed**, mostly converters/constants needed for the new catalog models. No broad rewrite of the old voucher/balance/report engines is visible.
- **788 common files are unchanged** in the decompiled comparison. Most defects described here are therefore inherited from 0.3.8 rather than newly introduced in 0.3.9, unless explicitly stated otherwise.

Packaging observations:

- 0.3.9 `accounting/admin/plugins/accounting/dependencies.xml` contains two `<accounting.version>` entries: `0.3.8` first and `0.3.9` later. XML property resolution/order consequences are not asserted; this is packaging hygiene evidence only.
- Both modules declare `dependencies=ecommerce` in `module.properties`.
- The web module contains services/repositories/pagination support but no scanned web API controller route.

## 3. Route and authorization surface

Parent extraction found **71 admin API routes across 23 controllers**, **46 admin page controllers/routes**, and **0 web API routes**. Every scanned API controller class carries `@Authenticated`.

Feature split:

| Feature annotation | Surface |
|---|---|
| `accounting` | vouchers, accounts, balance changes, transfers, ledger entries, quantity changes, formulas, financial reports |
| `ledger_catalog_management` | ledger accounts, detail rules, transfer accounts, payment terms, tax rates |
| `employee_management` | employee suggestion endpoint |
| `settings_management` | displayed report-field settings |
| `user_management` | accounting users and balances |

Important routes:

| Controller | Routes | Security-relevant note |
|---|---:|---|
| `AdminApiAVoucherController` | 8 | Add/update/cancel/approve/revoke/reject vouchers; all under broad `accounting` feature |
| `AdminApiAFormulaController` | 10 | Edit global and per-user/admin JavaScript formulas; same broad `accounting` feature, not a separate privileged code-execution feature |
| `AdminApiAAccountBalanceChangeController` | 2 | List and cancel balance changes |
| `AdminApiALedgerEntryController` | 2 | List and cancel ledger entries |
| `AdminApiAFixedCostController` | 4 | Add/update/delete fixed-cost amounts |
| `AdminApiALedgerAccountController` | 6 | CRUD ledger accounts under separate catalog feature |
| `AdminApiATaxRateController` | 5 | CRUD tax rates under catalog feature |
| report controllers | 8 | Daily/weekly/monthly/annual aggregate report reads |

Route anomaly: `AdminApiAFormulaController.formulasIdGet` maps `@DoGet("/formulas/{id}")` but declares `@PathVariable long userId` even though `userId` is not present in the route. Runtime cross-check returned HTTP 200, so this is objectively inconsistent mapping quality rather than a functional outage.

Authorization assessment:

- `@Authenticated` is necessary but not sufficient evidence of fine-grained authorization. Feature enforcement depends on core platform feature resolution.
- Formula editing is only under `accounting`, the same feature used for ordinary report reads and vouchers. Because formulas are executable JavaScript, this should be treated as a privileged server-side-code capability and separated or tightly restricted operationally.
- Ledger-catalog management is at least separated into `ledger_catalog_management`, a positive design choice.

### 3.1 Exact vocabularies extracted from bytecode

These values are artifact facts in 0.3.9. They are not evidence that every transition is valid or runtime-reachable.

| Enum | Values |
|---|---|
| `AAccountType` | `CREDIT`, `DEBIT` |
| `AAccountBalanceChangeOperation` | `ADD`, `SUBTRACT`, `CANCEL_ADD`, `CANCEL_SUBTRACT` |
| `AAccountBalanceChangeStatus` | `PENDING`, `PROCESSING`, `SUCCESS`, `FAILED`, `CANCELLED` |
| `ATransferStatus` | `PENDING`, `PROCESSING`, `SUCCESS`, `FAILED` |
| `AVoucherType` | `RECEIPT`, `PAYMENT`, `DEBT`, `GENERAL_PAYMENT`, `SUMMARY_RECEIPT`, `CONSOLIDATED_DEBIT` |
| `AVoucherStatus` | `ADDED`, `UPDATED`, `CANCELLED`, `REVIEWING`, `APPROVED`, `REVOKE_APPROVAL`, `REJECTED` |
| `ALedgerEntryType` | `REVENUE`, `EXPENSE`, `DEBT`, `NOMINAL_REVENUE`, `NOMINAL_PROFIT` |
| `ALedgerEntryOperation` | `ADD`, `SUBTRACT` |
| `ALedgerEntryStatus` | `ADDED`, `PROCESSED`, `CANCELLED` |
| `AReportType` | `REVENUE`, `FIXED_COST`, `EXPENSE`, `DEBT`, `PROFIT`, `NET_PROFIT`, `NOMINAL_REVENUE`, `NOMINAL_PROFIT` |
| `AFixedCostStatus` | `DRAFT`, `APPROVED`, `DELETED` |
| `ALedgerAccountNature` | `DEBIT`, `CREDIT`, `BOTH`, `NONE` |
| `ALedgerTransferSide` | `DEBIT`, `CREDIT`, `BOTH` |
| `ATaxType` | `VAT`, `SPECIAL_CONSUMPTION`, `IMPORT`, `EXPORT`, `ENVIRONMENT` |
| `ATaxRateKind` | `PERCENT`, `NOT_SUBJECT`, `NOT_DECLARED`, `DIRECT` |

## 4. Schema and migration analysis

### 4.1 Destructive migration

`admin/plugins/accounting/resources/scripts/alter_drop_invoice_tables.sql` contains exactly:

```sql
DROP TABLE IF EXISTS `accounting_voucher_invoices`;

DROP TABLE IF EXISTS `accounting_invoices`;
```

There is no accompanying `SELECT` export, archive table, data copy, backup check, feature flag or rollback path. Since the invoice entities/repositories/services are removed in the same release, old rows become both unreadable through the plugin and then physically dropped.

Independent lane A runtime-confirmed the destructive mechanism in a disposable sandbox: it created 0.3.8-shaped invoice and voucher-link tables, seeded corrective-chain rows, removed the migration tracking row, restarted the platform, observed `alter_drop_invoice_tables.sql` execute again at startup, and then found both tables absent. Parent spot-check of the raw capture confirmed the tracking history and final state. This is therefore **runtime-confirmed data destruction**, not merely an artifact inference.

The migration runner evidence also shows that execution is filename-keyed in `ezy_run_script_histories` and scripts are scanned at startup. A script whose tracking row is absent can run again even without a plugin version change. Base scripts run first in fixed order (`invoice_voucher_report.sql`, `scripts.sql`, `ledger.sql`, `fixed_cost.sql`), then alter scripts run alphabetically. Same-filename content changes do not re-run for existing installs, so alter scripts are the only upgrade path for schema deltas.

0.3.8 had already altered `accounting_invoices` by dropping many columns and indexes, including customer identity/contact fields, payment metadata and tax/subtotal/tip fields. 0.3.9 completes the removal by dropping the remaining tables. Operators upgrading through 0.3.8→0.3.9 must therefore treat any pre-upgrade invoice data as **already at risk** and preserve it externally before upgrading.

### 4.2 Non-invoice migration complexity

The migration set is not limited to the invoice DROPs:

- `alter_tables_1.sql` drops the composite primary keys of account-balance and all eight financial/quantity report tables, adds auto-increment `id` primary keys, and re-adds the old grains as unique keys. This is potentially a large table-rebuild migration.
- `alter_report_tables.sql` changes quantity-report structure, rebuilds primary keys/indexes, adds `change_type`/`report_type`, and backfills quantity-report rows from legacy entity-type encoding into `report_type` values. Runtime ordering evidence shows it executes before `alter_tables_1.sql` because alter files run alphabetically.
- The quantity-report backfill copies rows using an `INSERT ... SELECT` with `NOT EXISTS` dedupe, which makes it idempotent, but it translates only nine shop-scoped legacy entity types into report types. Rows keyed by other entity types are silently unmigrated and remain in old-format shape with empty `report_type`; this is a partial-migration risk, not data loss.
- `alter_to_remove_account_balance_change_index.sql` drops several single-column indexes; `alter_ledger_entry_add_entry_type_pagination_index.sql` adds composite pagination indexes. Exact final index coverage must still be checked on a migrated database rather than inferred from filenames.
- `alter_drop_invoice_tables.sql` is separate from those index/report migrations, so a partially failed migration sequence can leave an install in mixed states.

Rollback is impossible in-place as a data operation: there are no down scripts, the primary-key rebuilds are one-way, and reinstalling 0.3.8 after the invoice DROP can recreate only empty invoice tables. A database backup is therefore the only real rollback path.

One useful positive discovery from the independent lane: the marketplace serves versioned artifact downloads (`/api/v1/released-projects/accounting/0.3.8/download`), so a full install-0.3.8-then-upgrade rehearsal is practical even though this pass verified the migration mechanism directly rather than performing the full dual-version rehearsal.

### 4.3 New catalog schema in 0.3.9

`ledger.sql` adds:

- `accounting_ledger_accounts` with unique `code`, hierarchy fields (`parent_id`, `level`, `leaf`), nature, regime, system-account flag, currency tracking and status;
- `accounting_ledger_account_detail_rules` with unique `(account_id, detail_type)`;
- `accounting_ledger_transfer_accounts` with unique `(from_account_id,to_account_id)`;
- `accounting_tax_rates` with unique `(tax_type,code,effective_from)`;
- `accounting_payment_terms` with unique `code`.

The catalog is not seeded by accounting's own SQL. EzyERP supplies regime/catalog meaning through integration. Fresh accounting-only installs can therefore have empty catalog data unless the operator or another plugin populates it.

### 4.4 Integrity constraints and missing constraints

Positive constraints:

- `accounting_accounts`: unique `(entity_type,entity_id,account_type)`;
- `accounting_account_balances`: unique `(account_id,currency_id)`;
- ledger catalog unique constraints listed above.

Missing or weak constraints:

- no uniqueness on operational ledger entries for `(entry_type,from_source_type,from_source_id,to_entity_type,to_entity_id,currency_id,operation)`;
- no uniqueness on balance changes for their logical source/entity/currency/operation key;
- no idempotency key on transfers;
- application-level check-then-insert exists in some repositories but cannot replace a database uniqueness constraint under concurrent execution;
- `accounting_vouchers` has an index named `for_entity` on `(from_entity_type,for_entity_id)`, apparently mixing `from_entity_type` with `for_entity_id`; this is a performance/schema-quality defect, not proof of wrong business behavior.

### 4.5 Amount representation

Money amounts are predominantly `char(85)` strings converted to `BigDecimal` in Java and formatted through ecommerce decimal utilities. This avoids binary floating-point arithmetic, a positive property. It does not by itself provide rounding-policy correctness, currency conversion, locking or statutory auditability.

## 5. Voucher lifecycle and validation

### 5.1 Exact state behavior

`AVoucherStatus` values are `ADDED`, `UPDATED`, `CANCELLED`, `REVIEWING`, `APPROVED`, `REVOKE_APPROVAL`, `REJECTED`.

`AVoucherService` behavior:

- `addVoucher` stores the model status. If the request omitted status, the converter defaults to `ADDED`; if the client supplied `APPROVED`, the artifact shows no generic rejection.
- `updateVoucher` rejects only when the current status is APPROVED. It then overwrites the stored status to `UPDATED`.
- `approveVoucher` unconditionally sets status APPROVED.
- `cancelVoucher` unconditionally sets status CANCELLED.
- `revokeApprovalVoucher` unconditionally sets status REVOKE_APPROVAL.
- `rejectVoucher` unconditionally sets status REJECTED.

No transition matrix is visible. Therefore the artifact permits, at least at service level:

- approve an already approved voucher repeatedly;
- approve a cancelled or rejected voucher;
- revoke approval before approval;
- cancel an approved voucher without revocation;
- reject an approved voucher;
- re-approve after rejection/cancellation/revocation.

Runtime cross-check confirmed API-level behavior. Most importantly, `POST /avouchers/add` with client-supplied `status:"APPROVED"` created voucher 5 directly in APPROVED state, wrote an APPROVED history row with `method_call: addVoucher`, and — once the transaction processor was manually enabled — produced a successful ADD 50000 balance change without any approval-endpoint call. The approval workflow is therefore decorative for any actor who can call the create endpoint. Exact capture: [evidence-sp23-validation-state.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp23-validation-state.json).

### 5.2 Validation gaps

`AVoucherValidator` rejects blank voucher type, null/zero amount and negative `currencyId` only. It invokes a type-specific handler only if one exists. Therefore generic validation does not reject:

- negative amounts;
- `currencyId=0` when no handler rejects it;
- unknown voucher types with no registered handler;
- nonexistent entity types/ids;
- missing `to`/`for` entity data for types whose handlers override validation with an empty method;
- client-supplied lifecycle status.

Runtime cross-check confirmed these gaps end to end: creation accepted unknown type `BOGUS_TYPE`, negative amount `-50000`, `currencyId=0`, a real RECEIPT voucher with `fromEntityId=0`, and a real PAYMENT voucher with blank `fromEntityType`; zero amount was correctly rejected; a negative entity id produced HTTP 500 leaking the raw `javax.persistence.PersistenceException` class name. Exact capture: [evidence-sp23-validation-state.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp23-validation-state.json).

Parent spot-check found the mechanism and corrected an overgeneralization in lane C's first explanation:

- `AdminReceiptAVoucherHandler` and `AdminPaymentAVoucherHandler` carry **no `@EzySingleton` runtime annotation** in either 0.3.8 or 0.3.9 bytecode. No configuration class manually registers them. Runtime behavior confirms the practical effect: handler lookup is absent for these two ordinary types, so the default entity-field validation never executes for them.
- `AdminDebtAVoucherHandler`, `AdminGeneralPaymentAVoucherHandler`, `AdminSummaryRecieptAVoucherHandler` and `AdminConsolidatedDebitAVoucherHandler` **are annotated**; the defect is not “every voucher type.” Unknown types also have no handler by design.
- The missing RECEIPT/PAYMENT registration means their default validation does not run and their decorator lookup is null, but those two handlers did not implement custom decoration anyway. It does not prove DEBT decoration is dead; that requires a separate fixture.
- Because `GENERAL_PAYMENT`, `SUMMARY_RECEIPT` and `CONSOLIDATED_DEBIT` override validation with empty methods, missing `to`/`for` entity validation remains a design gap even where handler registration exists.

Type handlers:

- `RECEIPT`, `PAYMENT` were intended to use default validation requiring only `fromEntityType` and nonzero `fromEntityId`; because the admin subclasses are unregistered, even that minimal validation is dead at runtime for the two most common voucher types. Existence of the referenced entity is not proven in any case.
- `DEBT` decorates the request to force `changeAccountBalance=true` and `changeAccountType=DEBIT` when its annotated handler is reached.
- `GENERAL_PAYMENT`, `SUMMARY_RECEIPT`, `CONSOLIDATED_DEBIT` override validation with an empty method and force `changeAccountBalance=false`.

Additional audit-loss detail: `cancelVoucher` overwrites the voucher's operational `notes` field with the cancellation notes rather than preserving the original notes in a separate field. `reviewNotes` is likewise overwritten by the latest approve/revoke/reject action. Voucher history preserves actor/review-note rows, but the current voucher row itself loses earlier note content.

### 5.3 Approval metadata and name defect

`approveVoucher` sets only `reviewNotes`, `status`, `updatedAt` and writes a history row. It does **not** set:

- `approved_by_admin_id`;
- `approved_by_user_id`;
- `approved_at`.

Those fields exist in entity/response/schema and are indexed, but artifact flow leaves them unset through the normal approval endpoint. Runtime cross-check confirmed `approved_by_admin_id=0` and `approved_at NULL` even after endpoint approval. Approval actor/time evidence is available only in voucher history, not the indexed voucher fields.

Runtime cross-check also confirmed every invalid transition probe returned HTTP 204: double approval, cancel of an APPROVED voucher, approval of a CANCELLED voucher (resurrection), rejection of an APPROVED voucher and revocation before approval. The only positive transition control was the already-known 403 on updating an APPROVED voucher.

Separately, `AccountingModelToEntityConverter.mergeToEntity(SaveAVoucherModel, AVoucher)` contains:

```java
entity.setName(entity.getName());
```

rather than copying `model.getName()`. This means voucher names supplied in create/update requests are not persisted by the normal converter path. Runtime cross-check confirmed all created voucher rows had `name NULL`. This defect exists in both 0.3.8 and 0.3.9 decompiles.

## 6. Voucher→balance-change pipeline

`AdminAAccountBalanceChangeFromAVoucherAppender`:

- is one of only three appenders with `defaultStarted() == true`;
- processes voucher histories whose history status is APPROVED or REVOKE_APPROVAL;
- skips vouchers with `changeAccountBalance=false` or unknown voucher type;
- maps non-revoked RECEIPT to `SUBTRACT` and other non-revoked types to `ADD` on the **from entity's DEBIT account**;
- maps revoked vouchers to the corresponding cancel operation;
- writes PENDING balance-change rows.

Critical conversion defect: after filtering `AVoucherHistory` rows, the appender loads the voucher and uses `value.getStatus()` — the voucher's current status — instead of the status on each history row. If status changes again before the batch runs, the history transition is misrepresented.

Additional ordering/idempotency properties:

- the appender dedupes a balance-change by source/entity/account/currency/operation using an application query, but there is no matching database uniqueness constraint;
- repeated transitions in one batch can collapse because the voucher repository returns voucher entities, not one row per history event;
- approve→wait→revoke and approve→revoke-before-batch can therefore produce different financial sequences.

Runtime verification confirmed the artifact prediction. In the same-batch approve+revoke case, the appender read final status `REVOKE_APPROVAL` and generated only a `CANCEL_ADD` row; because `CANCEL_ADD` is a subtractive operation, the account moved to `-30000` for a voucher lifecycle that should have netted zero. In the approve→process→revoke→process→re-approve sequence, re-approval created no new ADD row because the operation-level dedupe saw the original ADD row. The voucher ended APPROVED while the two processed transitions had cancelled each other and re-approval added nothing, so the finally approved voucher had no net +40000 operational balance effect. Exact capture: [evidence-sp4-timing.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp4-timing.json).

## 7. Transaction processor and balance arithmetic

`AdminAccountingTransactionProcessor` processes both balance changes and transfers. Runtime cross-check of a fresh install confirmed it is not started by default. `AdminAAccountAppender` — the appender that creates CREDIT/DEBIT account rows for admins, users, shops, agencies and branches — is also off by default. Only 3 of 26 accounting appenders start initially: voucher→balance-change, financial report and quantity report. This means ordinary voucher approval can enqueue work without either accounts existing or any running processor until the operator deliberately starts both pieces of automation. Runtime capture: [evidence-sp1-appender-states.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp1-appender-states.json).

For ordinary balance changes:

- missing account ids are resolved if a matching account already exists;
- balances are read into memory and recalculated with `BigDecimal`;
- the new balance is saved with the change and history in an explicit transaction;
- no visible `SELECT ... FOR UPDATE`, optimistic version column or atomic arithmetic SQL protects against concurrent lost updates;
- negative resulting balances are not rejected.

If no matching account exists, the change can retain `toAccountId=0`. The processor can then create/update a balance row whose `account_id` is 0. Runtime cross-check confirmed this exactly: vouchers whose entities had no matching accounting accounts still processed `SUCCESS`, negative balances accumulated unchecked, and a shared phantom balance row existed with `account_id=0`. Because `(account_id,currency_id)` is unique, repeated missing-account processing in the same currency can collide or conflate unrelated entities. Exact capture: [evidence-final-state.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-final-state.json).

For transfers:

- resulting from/to balances are checked and the transfer is marked FAILED with `insufficient_balance` if either is negative;
- transfer creation itself has an important defect: `ATransferService.addTransfer` builds the from-account key using `model.getToAccountType()` rather than `model.getFromAccountType()`.
- there is no service-level validation/defaulting for `fromAccountOperation`, `toAccountOperation`, amount sign, currency or `status`. A caller that omits the operation gets subtract semantics for an unknown/null operation in the processor; a caller that omits `status` may create a transfer the processor never picks up. This is integration-error-prone even if no admin create route exists.
- unresolved accounts can remain id 0 and are resolved only if a matching account already exists; no account is auto-created at processing time.
- `addTransferAndWait` polls until SUCCESS/FAILED/timeout but returns `void`, so callers cannot directly learn which outcome occurred without another query.
- no admin API route creates transfers directly; reachability depends on integration plugins/services.

The transfer negative-balance guard does not protect ordinary voucher/account balance movements.

## 8. Ledger-entry and financial-report pipeline

The ledger is operational single-entry categorization, not double-entry bookkeeping. Each row has one categorized amount/direction and polymorphic entity references; there are no balanced debit/credit account pairs, journal batches, posting periods, or enforced balanced entries. `RECEIPT`/`SUMMARY_RECEIPT` map to REVENUE, `PAYMENT`/`GENERAL_PAYMENT` to EXPENSE, and `DEBT`/`CONSOLIDATED_DEBIT` to DEBT. Artifact scan found no ezypayment callback coupling; ecommerce integration is indirect appender scraping of order/delivery states and is off by default.

### 8.1 Voucher→ledger

`AdminALedgerEntryFromAVoucherAppender`:

- is off by default behind setting key `accounting_aleadger_entry_from_avoucher_appender_started` (the public key really contains `aleadger`);
- processes only `GENERAL_PAYMENT`, `SUMMARY_RECEIPT`, `CONSOLIDATED_DEBIT` by default;
- filters voucher histories for APPROVED/REVOKE_APPROVAL;
- maps current voucher status REVOKE_APPROVAL to SUBTRACT and everything else to ADD;
- writes ledger entries with status ADDED.

Unlike the balance-change appender, no dedupe query is visible before `ledgerEntryRepository.save(dataRecords)`. Repeated approval histories processed in separate batches can therefore create duplicate ADD ledger entries. Since no database unique constraint exists, this is an artifact-confirmed idempotency weakness even before runtime.

### 8.2 Order→ledger

`AdminALedgerEntryFromOrderAppender` is off by default behind `accounting_aleadger_entry_from_order_appender_started`. It processes order histories for PAID and REJECTED and creates per-shop REVENUE entries.

Important semantic boundaries:

- amounts are computed from order-product line `price × amount`, grouped by product shop;
- order-level discounts, tax, shipping, payment fees and actual payment capture are not visibly included;
- if multiple order lines reference the same product, the `Collectors.toMap` merge function `(o, n) -> n` keeps the later value rather than summing. This is not merely hypothetical for variant products: ecommerce 1.6.2's migration makes order-product uniqueness `(order_id, product_id, product_color_id, product_size_id)`, so the same product can legitimately appear multiple times in one order when variants differ;
- a REJECTED order only creates SUBTRACT if the immediate previous order status was PAID;
- no dedupe/unique constraint protects against replay or appender-token reset.

This is operational revenue evidence, not proof of statutory revenue recognition.

### 8.3 Financial report appender

`AdminAFinancialReportAppender` is default-started. It scans ADDED ledger entries, aggregates daily/weekly/monthly/annual cubes by `(reportType, entityType, entityId, currencyId, period)`, then marks the ledger entry PROCESSED in the same transaction.

Exact mappings are simple:

- REVENUE ADD/SUBTRACT adjusts REVENUE;
- EXPENSE ADD/SUBTRACT adjusts EXPENSE;
- DEBT ADD/SUBTRACT adjusts DEBT;
- NOMINAL_REVENUE ADD/SUBTRACT adjusts NOMINAL_REVENUE.

Profit is not actually maintained as a cube by this appender. Report responses calculate PROFIT/NOMINAL_PROFIT at read time through editable formulas. The seeded formulas are exactly:

- `profit_calculation`: variables `revenue,expense,fixedCost,debt`; body `(revenue || 0) - (expense || 0) - (fixedCost || 0)` — debt is declared but unused;
- `nominal_profit_calculation`: variables `nominalRevenue,expense,fixedCost,debt`; body `(nominalRevenue || 0) - (expense || 0) - (fixedCost || 0)` — debt is declared but unused;
- `net_profit_calculation`: variables `nominalRevenue,expense,fixedCost,debt,tax`; body subtracts `(tax || 0)` as well, but the inspected response converters never call `NET_PROFIT` and never pass `tax`.

`NET_PROFIT` exists as an enum/report type, but the inspected response conversion calculates only PROFIT and NOMINAL_PROFIT. Treat NET_PROFIT as incomplete/dead surface unless runtime evidence shows another consumer.

### 8.4 Cancellation ordering defect

`ALedgerEntryService.cancelLedgerEntryById`:

1. marks the original entry CANCELLED;
2. creates an inverse copy with status ADDED.

If the original entry was already PROCESSED, this is a coherent reversal pattern. If the original was still ADDED/unprocessed, however, the report appender will skip the original because it is now CANCELLED and later process only the inverse ADDED copy. That creates a negative-only report movement.

`AAccountBalanceChangeService.cancelAccountBalanceChangeById` has the same ordering shape for PENDING balance changes: original becomes CANCELLED and inverse copy remains PENDING. If the original was not processed first, only the inverse can execute.

Runtime cross-check confirmed the coherent processed-cancel half: cancelling a SUCCESS ADD row marked it CANCELLED and created a compensating `CANCEL_ADD` row that executed and reversed the balance. It also exposed response anomalies (`addedId:0`; endpoint is POST, not PUT). The exact cancel-before-processing race remains inconclusive because the processor handled rows too quickly in the lane's sandbox; therefore the inverse-only cancel-before-processing outcome remains an artifact-predicted ordering hazard, not yet a direct runtime observation. Exact captures: [evidence-sp5-cancel-ordering.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp5-cancel-ordering.json), [evidence-final-state.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-final-state.json).

## 9. Quantity-report pipeline

Quantity-change appenders are off by default except `AdminAQuantityReportAppender`, which is default-started and processes ADDED quantity changes into daily/weekly/monthly/annual cubes.

Source appenders watch order/delivery history and create quantity changes per shop. They cover paid orders, delivered orders, packaged/receiving warehouse delivery orders, product packages, weight-in-gram and allocation measures. Many setting names use the public misspellings or shortened forms documented in the appender inventory; operators must copy keys exactly.

Two artifact-visible correctness risks require runtime confirmation:

- `AdminAQuantityChangeFromPaidOrderAppender` treats the first processed PAID/REJECTED history row as `+1` whenever there is no earlier PAID/REJECTED row, without checking whether the current row is actually PAID. If an order can be rejected before payment, a rejected-before-paid order can incorrectly increase the paid-order count.
- Delivery weight-in-gram appenders collect product ids into a `Set`, sum each deliverable product's unit weight once per shop, and never visibly multiply by the delivery/order product quantity. Variant lines are also collapsed by product id before weight lookup. Any quantity greater than one, repeated variant, or multiple units of the same product can therefore undercount weight. This is an artifact-visible arithmetic defect, not merely a formatting concern.

`AQuantityChangeTransactionalRepository.saveIfNotExists` performs application-level check-then-insert using logical fields, but no database unique constraint is visible. It is therefore not concurrency-proof. The paid-order quantity appender uses plain `save`, not even this application-level dedupe.

## 10. Fixed-cost pipeline and reporting arithmetic

Fixed costs are stored as fixed-cost headers plus per-year/month/currency amounts and history rows. New fixed-cost amounts default to APPROVED when status is absent. There is no separate approval endpoint in the extracted admin API. Approval metadata fields exist but no normal setter path is visible.

Validation is much weaker than the approval-looking model suggests:

- `AFixedCostValidator` rejects null/zero amount but not negative amounts;
- `currencyId=0` passes because only values below zero are invalid;
- `forYear` and `forMonth` are not range-validated at all;
- `status` is not enum-validated and defaults directly to APPROVED;
- updating an amount that was soft-deleted can silently resurrect it as APPROVED because the merge path writes the default status again;
- the report appender constructs `LocalDate.of(forYear, forMonth, 1)`. An invalid month such as 0 or 13 can therefore throw during background processing after the row was accepted, potentially poisoning the appender until the bad history is repaired. Runtime confirmation is required, but the validation gap and throwing constructor are exact artifact facts.

`AdminAFinancialFixedCostReportFromHistoryAppender` is off by default. It converts approved/deleted fixed-cost history transitions into monthly and annual FIXED_COST report deltas. The delta arithmetic is indirect but coherent in simple sequences:

- initial approved amount creates a positive fixed-cost report increase;
- updating an approved amount applies only the difference from the prior approved amount;
- deleting after approval subtracts the previous approved amount.

Report-read allocation is weaker. This arithmetic is in `AdminAccountingModelToResponseConverter`, not in the fixed-cost report appender:

- daily fixed cost divides the month amount by `lengthOfMonth` with `RoundingMode.UP`; rounding every day upward can make the sum of displayed daily amounts exceed the monthly amount;
- weekly fixed cost computes a one-day month share and multiplies by 7, using the month of the week's Monday; weeks crossing a month boundary can misallocate days and leap/short-month totals can drift;
- this is display/report arithmetic, not a statutory cost-allocation method.

## 11. Formula engine and trust boundary

The formula engine is server-side Mozilla Rhino JavaScript. `AFormulaService.executeFormula` delegates to platform `JavascriptExecutors`; `executeFormulaAndGetObject` directly enters a Rhino `Context`, initializes standard objects, injects parameters and runs a JavaScript function.

Existing corpus security evidence is decisive about the core engine: `rhino-1.7.15.1` is evaluated through `Context.enter()` → `initStandardObjects()` → `evaluateString`; the core SDK has zero references to `ClassShutter`, `initSafeStandardObjects`, `SecurityController`, `WrapFactory`, timeout, memory or instruction limits; LiveConnect top-level Java objects are exposed; and `JavascriptService` registers a `getBean` bridge into the application context. Runtime evidence already proved that a published GraphQL fetcher script could execute `java.lang.System.currentTimeMillis()`, inspect `java.lang.Runtime`, and resolve a concrete service bean through `getBean(...)`. See [security-hardening.md](../security-hardening.md#7d-the-shared-script-engine-is-unsandboxed-rhino--critical-code-execution-surface).

`AFormulaValidator.validate` parses comma-separated variable names, assigns random integers 1–9 and executes the submitted formula merely to validate it. Therefore:

- saving a formula is not a static parse operation; it is code execution at validation time;
- because accounting calls the same unsandboxed core engine, formula authoring is **code-execution-equivalent**; runtime cross-check confirmed the accounting endpoint accepted a benign `java.lang.System.getProperty(...)` probe during validation (HTTP 204);
- the trust boundary must treat every formula editor as a server-side code executor;
- object-returning execution is present for integration use even if not visibly used inside accounting itself;
- per-user/per-admin formula overrides multiply the number of executable variants and are editable through the same broad accounting feature;
- `useDefaultFormula` still passes through the normal save/event path before deletion, and the delete call hardcodes `AUserType.USER`; admin overrides therefore are not reset by the same artifact path that appears to support resetting user overrides. This is an exact artifact bug independent of the sandbox boundary.

This does **not** mean every platform user can execute code. The observed probe was authenticated inside the broad `accounting` feature. Within that boundary, however, there is no separate formula-management permission or sandbox: any actor whose role grants the accounting feature should be treated as code-execution-capable unless a deployment-specific role matrix proves otherwise. The artifact also exposes formula contents to authenticated accounting admins. Separately, the odd `GET /formulas/{id}` mapping with an undeclared `userId` path variable did not fail at runtime; it returned HTTP 200, so this is a mapping-quality anomaly rather than an outage. Exact capture: [evidence-sp6-sp10-formula.json](runtime-evidence-accounting-2026-12-10/lane-c/evidence-sp6-sp10-formula.json).

## 12. Ledger catalog and EzyERP integration

The 0.3.9 ledger catalog is a real SPI surface, not just CRUD scaffolding. `AdminALedgerCatalogManager` supports:

- registering detail types and regimes;
- supplying the current regime;
- checking whether an account is used;
- listening for detail-rule changes;
- checking whether system accounts are editable.

Cross-artifact decompilation of EzyERP `AdminErpGlLedgerCatalogConfig` shows exact integration:

- every EzyERP GL detail type is registered in the accounting catalog manager;
- every EzyERP GL regime is registered;
- the current regime supplier delegates to EzyERP settings;
- account usage checks query EzyERP GL entries and opening balances;
- detail-rule changes create EzyERP balance-recalculation requests when entries exist;
- system-account edit checks delegate to EzyERP permission logic.

Positive controls in accounting:

- system accounts cannot be deleted;
- accounts with children cannot be deleted;
- accounts reported used by integration checkers cannot be deleted;
- system-account code/parent changes are validator-locked, with additional permission checks at controller-service level.

Remaining gaps:

- detail rules, transfer accounts, payment terms and tax rates are hard-deleted with no history table;
- detail-rule validation does not verify that `account_id` exists;
- transfer-account validation does not verify that endpoint accounts exist;
- tax/payment validators do not cap percentage rates at 100 or validate all business ordering relationships. Runtime cross-check confirmed a 150% VAT rate, inverted effective dates (`effectiveFrom` after `effectiveTo`) and a payment term with `discountDays > dueDays` could persist;
- standalone detail-rule validation rejects even plausible detail-type names when no integration plugin has registered detail types. This is evidence that accounting alone does not own the detail-type vocabulary; EzyERP or another integrating plugin must supply it;
- no foreign keys tie dependent plugins to catalog rows, so hard deletion can leave dangling references.

## 13. Privacy and audit surface

The plugin stores financial amounts, operational entity references, admin/user ids, voucher histories, formula histories and report rows. It does not store customer names/emails/phones in the voucher schema itself, but integration entities can resolve to users/shops/admins and therefore become indirectly identifying.

Runtime trust-boundary assessment: accounting exposes no anonymous/web API surface in the scanned artifact; all tested failures occurred inside the authenticated admin boundary. Within that boundary there is little defense in depth: the same broad accounting feature can create vouchers, bypass approval, corrupt balances and edit executable formulas. This is not an anonymous-internet exploit claim; it is an authenticated-authorization and audit-integrity failure.

Audit observations:

- voucher history, transfer history, balance-change history, fixed-cost history and formula history exist;
- history quality is uneven: automatic system rows often use actor id 0 and method-call notes rather than rich causal context;
- hard deletes of catalog rows have no history;
- approval metadata on voucher/fixed-cost rows is incomplete despite response fields;
- destructive invoice-table migration has no in-artifact archival audit.

## 14. Vietnamese legal/accounting boundary

Controlling text used for this boundary review: consolidated Luật Kế toán in VBHN 41/VBHN-VPQH 2026, combining Luật Kế toán 88/2015/QH13 with later amendments. The decisive excerpts below are quoted in Vietnamese from the consolidated text before the English boundary analysis:

- **Điều 16(1)(a–c):** “Tên và số hiệu của chứng từ kế toán”; “Ngày, tháng, năm lập chứng từ kế toán”; “Tên, địa chỉ của cơ quan, tổ chức, đơn vị hoặc cá nhân lập chứng từ kế toán”.
- **Điều 16(1)(đ,e,g):** “Nội dung nghiệp vụ kinh tế, tài chính phát sinh”; “Số lượng, đơn giá và số tiền của nghiệp vụ kinh tế, tài chính ghi bằng số; tổng số tiền của chứng từ kế toán dùng để thu, chi tiền ghi bằng số và bằng chữ”; “Chữ ký, họ và tên của người lập, người duyệt và những người có liên quan đến chứng từ kế toán”.
- **Điều 17(2):** “Chứng từ điện tử phải bảo đảm tính bảo mật và bảo toàn dữ liệu, thông tin trong quá trình sử dụng và lưu trữ; phải được quản lý, kiểm tra chống các hình thức lợi dụng khai thác, xâm nhập, sao chép, đánh cắp hoặc sử dụng chứng từ điện tử không đúng quy định.”
- **Điều 18(1):** “Các nghiệp vụ kinh tế, tài chính phát sinh liên quan đến hoạt động của đơn vị kế toán phải lập chứng từ kế toán. Chứng từ kế toán chỉ được lập một lần cho mỗi nghiệp vụ kinh tế, tài chính.”
- **Điều 18(3):** “Nội dung nghiệp vụ kinh tế, tài chính trên chứng từ kế toán không được viết tắt, không được tẩy xóa, sửa chữa”; “Chứng từ bị tẩy xóa, sửa chữa không có giá trị thanh toán và ghi sổ kế toán.”
- **Điều 18(6):** “Trường hợp không in ra giấy mà thực hiện lưu trữ trên các phương tiện điện tử thì phải bảo đảm an toàn, bảo mật thông tin dữ liệu và phải bảo đảm tra cứu được trong thời hạn lưu trữ.”
- **Điều 19(3):** “Chứng từ kế toán chi tiền phải do người có thẩm quyền duyệt chi và kế toán trưởng hoặc người được ủy quyền ký trước khi thực hiện.”
- **Điều 19(4):** “Chứng từ điện tử phải có chữ ký điện tử hoặc các hình thức xác nhận khác bằng phương tiện điện tử theo quy định của pháp luật về giao dịch điện tử.”
- **Điều 41(1):** “Tài liệu kế toán phải được đơn vị kế toán bảo quản đầy đủ, an toàn trong quá trình sử dụng và lưu trữ.”
- **Điều 41(3):** “Tài liệu kế toán phải đưa vào lưu trữ trong thời hạn 12 tháng, kể từ ngày kết thúc kỳ kế toán năm hoặc kết thúc công việc kế toán.”
- **Điều 41(5)(a):** “Ít nhất là 05 năm đối với tài liệu kế toán dùng cho quản lý, điều hành của đơn vị kế toán, gồm cả chứng từ kế toán không sử dụng trực tiếp để ghi sổ kế toán và lập báo cáo tài chính”.
- **Điều 41(5)(b):** “Ít nhất là 10 năm đối với chứng từ kế toán sử dụng trực tiếp để ghi sổ kế toán và lập báo cáo tài chính, sổ kế toán và báo cáo tài chính năm, trừ trường hợp pháp luật có quy định khác”.

Boundary conclusion:

1. The accounting plugin's voucher records are operational vouchers, not complete statutory accounting vouchers under Article 16. Missing elements include legal issuer identity/address, amount in words, required approval signatures/electronic confirmation chain, voucher name/number discipline, immutable correction semantics and complete retention controls.
2. The mutable lifecycle, direct client-supplied creation status, weak approval metadata, cancel/reject-after-approval paths and ordering-dependent inverse entries are incompatible with using this plugin alone as the system of statutory voucher evidence.
3. Dropping invoice tables without archive is not automatically unlawful in every deployment because the operator, not the software vendor, owns retention duties. However, if those tables contained accounting documents or evidence directly supporting books/financial statements, upgrading without an external backup would put the operator at direct risk of violating Article 41 retention duties and Article 18(6) retrievability expectations.
4. The plugin can still be useful as an operational ledger/reporting layer if statutory accounting evidence remains in EzyERP/external accounting systems and the operator preserves immutable backups. That deployment boundary must be explicit.

This is a legal-boundary analysis, not a legal opinion. A Vietnamese accountant/legal professional must decide deployment-specific compliance.

## 15. Runtime verification matrix

| Probe | Purpose | Status |
|---|---|---|
| Destructive invoice migration | Confirm filename-keyed script re-execution and actual invoice-table loss | **Runtime-confirmed by independent lane A; parent spot-checked tracking/final-state evidence** |
| Fresh-install appender states | Confirm only voucher→balance-change, financial-report and quantity-report appenders start by default; transaction processor/account creation/ledger appenders off | **Runtime-confirmed** — exactly 3 of 26 accounting appenders on |
| Create voucher with `status=APPROVED` | Confirm approval bypass through client-supplied create status | **Runtime-confirmed** — voucher 5 entered APPROVED directly and produced a successful downstream balance mutation without approval endpoint |
| Negative/zero/currencyId=0/unknown type | Confirm validation gaps at API level | **Runtime-confirmed** — negative amount, unknown type and currencyId=0 accepted; zero amount rejected |
| Empty/zero entity fields | Confirm entity-validation gaps | **Runtime-confirmed for RECEIPT/PAYMENT** — exact payloads accepted because those two admin handler subclasses lack `@EzySingleton`; defect is not generalized to all voucher types |
| Name persistence | Confirm request name is dropped | **Runtime-confirmed** — created voucher rows had `name NULL` |
| Double approve / approve after cancel/reject / revoke before approval / cancel approved / reject approved | Confirm state-machine absence and downstream effects | **Runtime-confirmed** — all invalid transition probes returned HTTP 204; approval audit fields remained unset |
| approve+revoke before appender batch versus approve→wait→revoke | Confirm current-status batching defect | **Runtime-confirmed** — inverse-only effects and re-approval financial void |
| cancel processed versus cancel-before-processing | Confirm reversal/cancellation ordering | **Partially runtime-confirmed** — processed-cancel reversal confirmed; exact cancel-before-processing race inconclusive |
| missing account / `account_id=0` / negative balance | Confirm fallback behavior and collision/corruption | **Runtime-confirmed** — negative balances and shared phantom `account_id=0` rows observed |
| Rhino host-object read-only probes | Determine whether formulas can access Java host objects; no destructive payloads | **Runtime-confirmed** — `java.lang.System.getProperty` and `Packages` probes passed validation with HTTP 204 |
| fixed-cost report arithmetic | Confirm daily rounding drift and weekly month-boundary allocation | **Inconclusive** — lane blocked on shop provisioning; artifact risk remains open |
| master-data validation/deletion | Confirm invalid references/rates and hard-delete behavior | **Partially runtime-confirmed** — 150% VAT rate, inverted effective dates and discountDays>dueDays accepted; hard-delete impact still artifact-only |
| `GET /formulas/{id}` route anomaly | Determine actual runtime error/response | **Runtime-refuted as outage** — endpoint returned HTTP 200 despite mapping anomaly |
| repeated approval duplicate ledger entries | Confirm missing ledger-appender dedupe impact | **Not runtime-resolved** — voucher double-approval confirmed, but ledger appender produced no rows in the capture window |
| transfer reachability/account-type bug | Determine whether integrations can hit mixed-type transfer defect | **Not runtime-resolved** — no admin create API; artifact defect remains integration-dependent |

## 16. Open questions to register

The following remain open after both independent cross-checks:

1. Whether DEBT handler decoration actually executes end-to-end; RECEIPT/PAYMENT handler-registration failure is confirmed, while the other four admin handlers are annotated.
2. Exact cancel-before-processing race behavior for ledger entries and balance changes; the processor latency made a deterministic race capture impossible in lane C.
3. Whether repeated approval produces duplicate ledger entries when the off-by-default voucher→ledger appender is enabled; voucher double-approval is runtime-confirmed, but the ledger downstream capture was not decisive.
4. Rhino authorization granularity below the broad `accounting` feature and full impact beyond benign read-only probes.
5. Fixed-cost daily/weekly aggregate drift in actual API responses, including month-boundary behavior.
6. Whether any production-relevant plugin exposes transfer creation in a way that reaches the from-account-type bug.
7. Full dual-version install-0.3.8-then-upgrade rehearsal. The destructive mechanism and filename-keyed re-execution are already runtime-confirmed, but the gold-standard end-to-end rehearsal remains open.
8. Quantity-report paid-order/weight arithmetic in a real ecommerce order/delivery flow.
9. Hard-delete downstream impact for catalog rows actually referenced by EzyERP or other integrations.
10. Concurrency behavior under parallel processors/requests; no row-locking protection is visible, but no race matrix has been run.

## 17. Operational interim guidance

Until the runtime matrix is resolved:

- do not upgrade an existing 0.3.8 installation without a verified external database backup, especially invoice tables;
- treat the plugin as non-statutory operational accounting only;
- restrict the `accounting` feature to a very small trusted admin group because formula editing is server-side script editing;
- do not expose formula editing to ordinary finance operators;
- explicitly decide and document appender states before using vouchers for balances/reports; in particular decide whether `accounting_transaction_processor` should run;
- reject client-supplied voucher lifecycle status at the API boundary and treat blank/zero entity fields as corruption indicators, not valid operational data;
- investigate and repair existing `account_id=0` rows before relying on balances;
- never cancel ledger entries or balance changes before understanding whether originals have processed;
- do not use voucher approval fields as audit evidence; use history plus external logs, and even then treat them as operational evidence only;
- do not hard-delete tax rates/payment terms/catalog rows that may be referenced by downstream plugins;
- preserve all invoice/voucher data externally before upgrade and test restoration.

## 18. Evidence inventory

Independent cross-check artifacts retained in this corpus:

- [accounting-039-migration-crosscheck-2026-12-10.md](accounting-039-migration-crosscheck-2026-12-10.md) — independent artifact/migration cross-check, 12 CONFIRM / 1 INSUFFICIENT / 0 RETRACT;
- [accounting-039-crosscheck-matrix.json](accounting-039-crosscheck-matrix.json) — machine-readable verdict matrix;
- [runtime-evidence-accounting-2026-12-10/lane-a/runtime-rehearsal-final-state.txt](runtime-evidence-accounting-2026-12-10/lane-a/runtime-rehearsal-final-state.txt) — migration tracking history showing filename-keyed re-execution ordering;
- [runtime-evidence-accounting-2026-12-10/lane-a/diff-038-039.txt](runtime-evidence-accounting-2026-12-10/lane-a/diff-038-039.txt) — byte-level artifact hashes/counts/removed-class list;
- [accounting-0.3.9-runtime-crosscheck-2026-12-10.md](accounting-0.3.9-runtime-crosscheck-2026-12-10.md) — independent runtime/security/trust-boundary cross-check, 13 runtime-confirmed / 1 runtime-refuted / 2 inconclusive findings;
- [accounting-0.3.9-runtime-crosscheck-matrix.json](accounting-0.3.9-runtime-crosscheck-matrix.json) — machine-readable runtime verdict matrix;
- [runtime-evidence-accounting-2026-12-10/lane-c/](runtime-evidence-accounting-2026-12-10/lane-c/) — 19 raw HTTP/SQL capture files with credentials redacted.

The independent migration lane's full upstream SQL/bytecode capture archive is not duplicated into the public corpus. Decisive SQL/bytecode behavior is quoted or paraphrased in this report with exact class/file names.
