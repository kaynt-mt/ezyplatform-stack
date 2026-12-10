# EzyERP 0.0.4 Vietnamese accounting deep-dive — statutory and correctness review

**Status: DONE_WITH_CONCERNS — artifact + official-text comparison only; no statutory conclusion and no live payroll/tax/closing rehearsal yet.**

Date: 2026-12-10. Scope: `ezyerp 0.0.4` marketplace artifact, its embedded SDK/admin bytecode and SQL/resources, TT99/2025 official text, TT133/2016 official scan plus secondary transcription, and current public Vietnamese payroll/tax legal references. This is a sensitivity review for engineering and operations, **not legal advice and not accountant sign-off**.

## Evidence discipline

- **Artifact-verified** means the mechanism or constant is directly present in the shipped artifact/bytecode/resources.
- **Official-text comparison** means the artifact was compared with a public legal/regulatory source. It still does not prove correct accounting treatment in a real entity.
- **Unverified** means no runtime transaction, report output, tax XML, closing process, or accountant review has validated the behavior end to end.
- No production system, real credential, real tax authority, or real e-invoice provider was touched.

## Executive findings

| Severity | Finding | Evidence status | Operational consequence |
|---|---|---|---|
| Critical | **CIT finalization rate selection appears to use current-period revenue, not prior-tax-period revenue** | Artifact + Law 67/2025 comparison | Generated 03/TNDN can select 15%/17%/20% on the wrong basis. Do not rely on it without accountant override/review |
| Critical | **Short-term/vãng lai PIT withholding threshold is stale at 2,000,000₫/lần** | Artifact + Nghị định 253/2026 comparison | 2026 payroll can over-withhold for payments from 2m to below 5m unless manually corrected |
| High | **2026 regional minimum wage amounts are right, but effective date is wrong** | Artifact + Nghị định 293/2025 comparison | Artifact uses `2026-07-01`; official effective date is `2026-01-01`, so Jan–Jun unemployment-insurance caps can be wrong |
| High | **No production e-invoice or government e-filing connector ships in the artifact** | Artifact inventory | EzyERP is an integration framework plus manual/sandbox providers, not turnkey statutory submission |
| High | **Unposting deletes ledger entry rows and returns the document to editable DRAFT** | Artifact bytecode | This is not an immutable reversal-voucher pattern; audit-trail adequacy requires Vietnamese accountant/legal review |
| High | **Closing/source regeneration is not atomic and logs some generation failures as warnings** | Artifact bytecode | A failed close/regeneration can leave released/recreated/DRAFT partial states; runtime chaos testing required |
| High | **Period lock does not technically enforce completion of earlier closing steps** | Artifact bytecode | Operators can lock too early, then be unable to post missing closing documents without unlocking |
| High | **GL→accounting-voucher side effects are warning-only after-commit events with no visible retry/outbox or uniqueness guard** | Artifact bytecode + accounting DDL | POSTED GL and accounting vouchers can silently diverge; retries/regeneration can duplicate vouchers |
| Medium | **The manual-voucher→GL setting appears unimplemented in the artifact** | Artifact bytecode/class inventory | Manual accounting vouchers can diverge from GL despite UI text implying automatic reverse posting |
| Medium | **TT99 chart embedded in the artifact is not a verbatim match to the official chart** | Artifact + official TT99 text | Two official leaf accounts are missing, ten implementation detail accounts are extra, and several names differ; expert review required |
| Medium | **TT133 chart matches the secondary transcription exactly in ordered account codes, but not OCR-verified against the official scan** | Artifact + secondary transcription | Strong but incomplete evidence; retain as open question |
| Medium | **Financial-report templates use broad prefix matching, including `421` plus prefixes `5`–`9` for retained earnings rows** | Artifact resources + bytecode | May be intentional unclosed-P&L folding, but statutory presentation needs accountant validation |
| Medium | **Legal master data is seeded only when tables are empty** | Artifact bytecode | Future vendor corrections will not automatically reach existing installations; legal-parameter lifecycle is manual |

Positive evidence also matters: the GL posting core is not a toy. It validates leaf/active accounts, enforces locked periods, rejects invalid exchange rates/negative amounts, writes debit and credit entries plus period balances in one posting transaction, forbids deletion of POSTED documents, locks counterpart documents, uses deterministic source keys and striped source locks for regeneration, supports detail-object balances, and has cumulative negative-cash/debt-limit checks. These are useful controls. They do **not** offset the statutory/reporting gaps above.

## 1. Statutory master-data comparison

### 1.1 TT133/2016 chart

Artifact `tt133.json` contains 123 accounts, 93 default account mappings, 13 transfer mappings, 10 VAT rate rows, and 5 report templates.

Comparison result:

- Ordered account-code sequence: **123/123 exact match** against the secondary transcription of TT133 Appendix 1.
- Every normalized artifact account name occurs in the transcription.
- The official TT133 distribution obtained from the government legal-document site is a scanned 190-page PDF; local OCR tooling was unavailable, so the comparison is **not OCR-verified** against the official scan. This is an evidence limitation, not a known mismatch.

Interpretation: TT133 initialization is probably close to the official chart, but the stack must not claim full statutory fidelity until OCR/manual sampling or accountant review confirms it.

### 1.2 TT99/2025 chart

Artifact `tt99.json` contains 192 accounts, 93 default account mappings, 29 transfer mappings, 10 VAT rate rows, and 5 report templates. The official TT99 text states that it takes effect on 2026-01-01 and applies to financial years beginning on or after that date.

The extracted official chart yielded 184 unique account rows. Differences found:

- Missing from the artifact: `215121 Nguyên giá` and `215122 Giá trị khấu hao lũy kế`.
- Extra artifact leaf detail accounts: `1111`, `1112`, `1121`, `1122`, `1131`, `1132`, `5111`, `5112`, `5113`, `5118`. These are marked non-system implementation detail accounts; extras are not inherently illegal because detailed accounting is permitted, but they change the leaf structure.
- Concrete structural concern: artifact `21512` is a leaf even though the official chart has child accounts `215121`/`215122`. That can block faithful asset accounting detail.
- Exact name mismatches include punctuation/terminology differences at `353`, `1361`, `1363`, `2147`, `3363`, `3521`, `82111`, and `82112`. Most look cosmetic or Unicode-normalization-related, but statutory display/export wording should be confirmed.

Interpretation: TT99 support is real but **not a verbatim official chart implementation**. It needs accountant review before use in a statutory entity.

### 1.3 VAT rate catalog

Both regimes seed VAT rows for 0%, 5%, 8% (`2025-07-01` through `2026-12-31`), 10%, not-subject, not-declared, and direct-method 1%/2%/3%/5%. The 8% date range matches the high-level effective period of Nghị định 174/2025/NĐ-CP.

Boundary: the artifact only offers the rate; it cannot decide whether a particular product/service is legally eligible for the reduction. Nghị định 174 excludes multiple sectors and item groups. Item tax coding remains an accountant/configuration responsibility.

## 2. Payroll and insurance legal parameters

### 2.1 Correct or broadly aligned data

The artifact seeds two progressive PIT schedules:

- 2009 schedule: seven brackets, 5%–35%;
- 2026 schedule effective `2026-01-01`: five monthly brackets — up to 10m at 5%, 10–30m at 10%, 30–60m at 20%, 60–100m at 30%, over 100m at 35%.

It also seeds personal deduction 15.5m/month and dependent deduction 6.2m/month effective `2026-01-01`, replacing 11m/4.4m. These match the 2026 public statutory direction reflected in Luật Thuế TNCN 109/2025/QH15 and Nghị quyết 110/2025/UBTVQH15.

Insurance defaults are employee social 8%, health 1.5%, unemployment 1%; employer social 17%, occupational accident 0.5%, health 3%, unemployment 1%; cap multiplier 20. Reference level rows are 2.34m from `2024-07-01` and 2.53m from `2026-07-01`, consistent with public social-insurance reference reporting.

### 2.2 Concrete 2026 defects

**Short-term/vãng lai withholding threshold:** artifact seeds only `FLAT_RATE_SHORT_TERM=10` and `FLAT_RATE_SHORT_TERM_THRESHOLD=2000000`, effective from `2009-01-01`. There is no 2026 replacement row. Official guidance on Nghị định 253/2026/NĐ-CP says the threshold is **5,000,000₫/lần** for 2026. This is a direct artifact/legal mismatch.

**Regional minimum wage effective date:** artifact seeds the correct 2026 monthly amounts — Region I 5.31m, II 4.73m, III 4.14m, IV 3.70m — but sets `effective_from=2026-07-01`. Nghị định 293/2025/NĐ-CP is effective **2026-01-01**. The artifact therefore uses obsolete 2024 regional caps for January–June 2026 unless corrected manually.

**Update propagation:** all legal defaults are inserted only if the corresponding table is empty. If an installation already has any rows, a future artifact correction will not overwrite or append corrected data automatically. Operators need a controlled legal-parameter migration/review process, not blind reseeding.

## 3. Tax declaration generation

### 3.1 VAT deduction form `01/GTGT`

The implementation reads purchase and sales tax invoices, previous-period carry-forward, groups purchase input VAT by dedicated-taxable/shared/dedicated-non-taxable use, and prorates shared input VAT by taxable-sales/total-sales. At bytecode level the ratio is the expected direction: taxable-subject sales divided by all sales. This part is more coherent than a superficial scan suggested.

Important limitations:

- adjustment indicators `37`, `38`, `39a`, `40b`, and `42` are generated as zero;
- correctness depends entirely on invoice metadata quality (`taxRateKind`, rate, purchase group, taxable amount, tax amount);
- no evidence yet that generated XML matches the current tax-authority schema version or validation rules;
- manual review remains mandatory before submission.

### 3.2 VAT direct form

The direct form groups revenue and tax by direct-method rates. It inherits the same metadata dependency and zero/manual-adjustment limitations. It was not runtime-validated.

### 3.3 CIT finalization form `03/TNDN` — high-risk logic

Artifact logic hardcodes:

- standard rate 20%;
- from year 2026: 15% if revenue is at most 3 billion, 17% if at most 50 billion, otherwise 20%.

Those thresholds match the new law at a high level. However, Luật Thuế TNDN 67/2025/QH15 says the revenue used to determine eligibility for 15%/17% is **total revenue of the immediately preceding CIT tax period**. The artifact calls `getTaxRate(year, totalRevenue)` where `totalRevenue` is calculated from the **same period's** revenue/financial/other income and `year` is taken from the form's `fromDate`. Unless the surrounding context secretly supplies prior-period values — and the bytecode variable names/flow do not indicate that — this is a substantive legal-logic error.

Other statutory adjustments are placeholders: tax-exempt income, non-deductible expenses, loss carry-forward and several adjustment/payment indicators are emitted as zero. Loss-making computation is floored at zero. Therefore the generated finalization is at best a draft accounting estimate for a very simple entity, not a reliable statutory declaration.

## 4. E-invoice and e-filing reality boundary

The artifact contains integration SPI, persistence, signing support, sandbox providers, manual providers, XML/Excel exporters, and lifecycle state machines.

Class inventory shows only these e-invoice providers in the artifact:

- `MANUAL`
- `SANDBOX`

No production Vietnamese e-invoice vendor connector (for example a real Viettel/MISA/VNPT-style provider implementation) is present in the free artifact.

Similarly, e-filing includes manual and sandbox providers plus `NONE` and PKCS12 signers; no production government-gateway provider implementation is included.

Implication: EzyERP can orchestrate documents and integrations, but production statutory submission/issuance requires either manual external handling or a separate connector not evidenced in this artifact. Marketing or UI wording must not be interpreted as built-in government-certified e-invoice/e-filing capability.

## 5. GL posting integrity and audit controls

### 5.1 Positive controls verified in bytecode

- Posting executes in a transaction.
- Main document and counterpart document are locked; both must be DRAFT when posting together.
- Document with no lines is rejected.
- Exchange rate must be positive; original and tax amounts cannot be negative.
- Leaf/active account validation applies to debit/credit/tax accounts.
- Locked-period validation rejects posting/unposting at or before the branch lock date.
- Every non-zero document line creates balanced DEBIT/CREDIT entries.
- Detail dimensions are copied into entries: partner, bank, employee, department, expense item, cost object, project, contract, order, cash-flow item, product/variant attributes, warehouse, quantity, and description.
- Period balances are updated in the same posting transaction for both the aggregate key and required detail-object keys.
- POSTED documents cannot be deleted or directly updated as drafts.
- Negative-cash checks are warning-only but cumulative through periods `<=` the posting period.
- Debt-limit checks aggregate opening plus object period balances across periods.

### 5.2 Unpost/audit-trail concern

Unposting:

1. rejects the operation if offsets exist;
2. loads entries;
3. reverses period balances;
4. **deletes entry rows for the document**;
5. resets the document to DRAFT and clears posted-by/posted-at fields;
6. writes a shallow document-history row.

The original document lines remain at first, so entries can be conceptually reconstructed. But after returning to DRAFT the lines can be edited or the document deleted/recreated, and the history row does not snapshot the full posted line content. This is not the same as a reversal voucher preserving immutable posted evidence.

This does not prove illegality by itself: Vietnamese accounting practice depends on whether the books have been finalized/printed/submitted, what logs exist elsewhere, and the entity's control procedures. It does mean the artifact must not be presented as inherently audit-safe. Require accountant/legal review and operational policy before allowing unpost in production.

### 5.3 Negative cash and debt-limit boundaries

Negative-cash detection uses opening balances plus aggregate period balances for periods less than or equal to the posting period, so the earlier concern that it only saw the current month is disproven. Remaining limitations:

- it is a warning, not a hard stop;
- when posting a backdated document after later-period activity exists, the check evaluates period-level cumulative balances, not exact intraday ordering;
- multi-currency correctness depends on document currency and original-currency balances.

Debt-limit checks aggregate object balances across all periods. That is cumulative, but future-period posted activity can contaminate evaluation of a backdated document. Both controls are useful warnings, not complete chronological controls.

### 5.4 Accounting-voucher integration is loss-prone, not an outbox

After the GL posting transaction commits, the posting service fires `ErpGlDocumentPostedEvent`; the ERP event service catches each after-event handler exception and logs it as a warning. A posted receipt/payment document can therefore remain POSTED even when its accounting-voucher side effect fails.

The voucher handler uses only the GL document's stored `avoucherId` to find an existing voucher. Accounting's `accounting_vouchers` table has ordinary indexes but no uniqueness constraint on reference number or source entity. If voucher creation succeeds but linking `avoucherId` fails, there is no visible retry/outbox; if the event is later re-fired or the document is regenerated before the link is repaired, duplicate vouchers are possible. Conversely, if creation itself fails, the GL posting has no automatic compensating action.

The settings/UI include `ezyerp_gl_post_manual_avouchers` with text saying manually created accounting vouchers are posted to GL by category mapping. Artifact evidence does **not** support that behavior yet: no executable reference to `isGlPostManualAvouchers` exists outside settings controllers/service, no manual-voucher GL source generator/appender exists in the ERP class inventory, and category-account mappings are consumed by fixed-asset/prepaid/tool/cost-allocation generators rather than accounting-voucher events. Treat reverse manual-voucher posting as absent until runtime-proven; this also invalidates any assumption that manual accounting entries and ERP GL cannot diverge.

## 6. Source generation and closing robustness

Commerce-to-GL generation is sophisticated: deterministic source keys, source versions, striped locks, recursive dependent regeneration, role-based account resolution, separate sales/receipt/refund/return documents, tax rows, invoice metadata, and skipping unchanged POSTED sources.

The weakness is operational atomicity:

- per-document generation/cancellation exceptions are caught and logged as warnings;
- regeneration releases/unposts existing generated documents, deletes lines/taxes, recreates them, then posts them;
- no transaction boundary around the whole release-delete-recreate-repost sequence is visible;
- closing steps call the same regeneration path;
- therefore a mid-sequence failure can leave a source partly regenerated or DRAFT even though the triggering commerce operation appears successful.

This is consistent with, but does not yet prove the exact cause of, the runtime-observed DRAFT GL document that could not post because its bank account was missing.

Period closing includes inventory costing, fixed-asset depreciation, prepaid/tool allocation, FX revaluation, VAT deduction, profit/loss transfer, year-end transfer, head-office profit transfer and period lock. But the period-lock step has no built-in prerequisite validator. It can be executed before earlier closing steps complete. Since locked periods then reject posting, an operator can put the system into a state requiring unlock/repair.

## 7. Financial report-template concern

Each regime ships five report templates: B01 balance sheet, B02 income statement, B03 indirect/direct cash flow, and B09 notes. Bytecode resolves account expressions by prefix matching.

Both TT99 and TT133 balance-sheet templates use retained-earnings expressions equivalent to `NET_CREDIT_BALANCE` over `421` plus prefixes `5`, `6`, `7`, `8`, `9`. Because prefix matching includes every account starting with those digits, unclosed revenue/expense/income-tax balances may be folded into retained earnings. This may be an intentional convenience before formal closing, but it can also misstate statutory presentation if misunderstood or if closing is incomplete.

Treat this as an accountant-review item, not yet a bug. Runtime comparison after full closing and before closing is required.

## 8. Dependency and lifecycle coupling

`ezyerp 0.0.4` declares hard module dependencies on ecommerce, accounting, ezyarticle and ezycrm. Its dependency metadata references exact contemporary versions, including accounting `0.3.9`, ecommerce `1.6.2`, ezyarticle `1.5.9`, ezycrm `0.6.3`, ezypayment `0.2.6` and many optional integration plugins. This is a tightly coupled commerce/HR/accounting constellation, not a standalone plugin.

The broad route/table surface also increases operational blast radius: schema migration, appender ordering, memory pressure and setup sequencing are part of accounting correctness, not mere deployment details.

## 9. Required operational position

Until runtime and expert review say otherwise:

1. Treat generated tax declarations as drafts, never filing-ready output.
2. Correct 2026 legal parameters manually before payroll: 5m short-term withholding threshold and regional wage effective date `2026-01-01`.
3. Do not use the generated CIT finalization rate without an accountant validating prior-year revenue and all adjustment fields.
4. Do not claim built-in production e-invoice/e-filing compliance; identify the actual external provider/process first.
5. Prohibit or tightly control GL unposting until audit-trail acceptability is decided.
6. Run closing steps in order, preview them, verify POSTED document/entry counts after each step, and lock the period only after all prerequisites complete.
7. Configure regime, branch, bank accounts, default accounts and detail rules before enabling source appenders.
8. Keep a legal-parameter change log outside the plugin because default seeding is install-time-only.

## 10. Immediate verification backlog

The cheapest decisive probes are:

1. Create controlled payroll cases around 2m/5m vãng lai payments and Jan/Jun/Jul 2026 regional caps; compare computed values with corrected legal data.
2. Create two CIT fixtures with different current-year vs prior-year revenue; inspect generated `C8` and declaration data.
3. Execute a closing rehearsal with forced failure mid-regeneration; inspect document/entry/period-balance consistency and repair paths.
4. Compare B01/B02/B03 outputs before and after formal profit/year-end closing.
5. OCR or manually sample official TT133/TT99 appendices and reconcile exact names/leaf structure.
6. Ask a Vietnamese accountant to review unpost/reversal, report-template semantics, TT99 detail structure, and declaration fields.
