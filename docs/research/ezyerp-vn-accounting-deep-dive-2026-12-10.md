# EzyERP 0.0.4 Vietnamese accounting deep-dive — statutory and correctness review

**Status: DONE_WITH_CONCERNS — artifact + original legal-text comparison, a partial isolated-sandbox runtime legal-fixture rehearsal, and a second independent statutory-framework cross-check; no statutory conclusion and no live payroll/tax/closing rehearsal yet.**

Date: 2026-12-10. Scope: `ezyerp 0.0.4` marketplace artifact, embedded SDK/admin bytecode, SQL/resources, runtime evidence, and direct comparison against original or consolidated official texts. The controlling document inventory is now [vn-statutory-effectiveness-inventory-2026-12-10.md](vn-statutory-effectiveness-inventory-2026-12-10.md). In particular, post-2026-07-01 tax administration/filing uses Luật Quản lý thuế 108/2025/QH15 + NĐ252/2026/NĐ-CP + TT89/2026/TT-BTC/TT90/2026/TT-BTC, while e-invoice uses Luật 108 + NĐ254/2026/NĐ-CP + TT91/2026/TT-BTC. TT80/TT94, Luật 38/NĐ126/NĐ91, TT32/NĐ70/NĐ123 remain relevant only to earlier periods or transitions. This is an engineering and operational sensitivity review, **not legal advice and not accountant sign-off**.

## Evidence discipline

- **Exact match** means both the artifact mechanism/constant and the original legal text were directly inspected and they correspond.
- **Definite deviation** means the artifact behavior or default is directly inconsistent with a specifically identified legal provision, subject only to explicitly stated exceptions.
- **Insufficient evidence** means the artifact is missing enough information, OCR/runtime validation is incomplete, or accountant interpretation is required. These items must not be treated as compliant.
- **Runtime-confirmed** means an isolated-sandbox fixture produced concrete HTTP/database behavior evidence. Runtime confirmation of behavior is not legal certification.
- No production system, real credential, real tax authority, or real e-invoice provider was touched.

Runtime follow-up evidence is consolidated in [ezyerp-runtime-followup-legal-fixtures-2026-12-10.md](ezyerp-runtime-followup-legal-fixtures-2026-12-10.md), with raw XML/JSON/SQL evidence under [runtime-evidence-ezyerp-2026-12-10/](runtime-evidence-ezyerp-2026-12-10/).

Two independent statutory cross-check lanes were then parent-reviewed. They confirmed the core behavioral verdicts but exposed framework supersession and several corpus overstatements. Parent corrections applied here include: TT58 does not unconditionally replace TT133 because TT58 Article 4(3) preserves a small-and-medium-regime election; PIT January–June 2026 is transition-sensitive rather than a one-line artifact error; and TT99 B02's loan-interest detail is mã 24, while mã 23 is the TT133 line. TVPL full pages remain access-limited from this environment, so official Công báo/VBPL operative text controls; TVPL reproductions are used only as corroborating evidence where explicitly marked.

## Executive findings

| Severity | Finding | Classification | Operational consequence |
|---|---|---|---|
| Critical | **The artifact's TT99 B01/B02/B03 report templates are not the TT99 templates. They are largely legacy TT200-style structures** | Definite deviation | Any “TT99” financial statements generated from these templates are not filing-ready and can present materially wrong line items/codes |
| Critical | **TT99/TT133 B09 is only a quantitative fragment, not the full mandatory narrative financial-statement note** | Definite completeness gap | Even a numerically correct generated B09 is incomplete without separate preparation/review of mandatory business, regime-compliance and accounting-policy disclosures |
| Critical | **CIT finalization uses 2026 as the reduced-rate start year even though Luật 67/2025 applies from tax year 2025, selects rates from current-period net revenue rather than prior-year statutory gross revenue, and misuses statutory indicator C8 to store the rate** | Runtime-confirmed definite deviation | A decisive fresh-sandbox fixture with 2025 revenue 3.5b and 2026 revenue 100m still generated rate 15 instead of the prior-year-required 17; generated `03/TNDN` can compute the wrong rate and misrepresent the statutory form even for simple entities |
| Critical | **The artifact has no workflow/input for the separate 2026 CIT exemption and reduction layers** | Definite capability gap | Luật 09/NĐ141 create a ≤1b-revenue CIT exemption using prior-year revenue, while NQ43/NĐ398 create a separate 30% reduction for 2026–2027 using current-year revenue ≤10b; neither must be conflated with the 15/17 rates and neither is represented in the artifact |
| High | **Foreign-currency closing revaluation omits many statutory monetary accounts and cannot distinguish non-monetary advances or bank-specific deposit rates** | Definite capability gap + definite deviation risk | Ordinary deposits/loans/borrowings can be unrevalued while customer/supplier prepayments may be incorrectly revalued; one rate per currency-period cannot represent different account-opening banks |
| High | **FIFO and specific-identification inventory costing silently fall back to moving average in edge cases** | Definite deviation | Quantities beyond available FIFO layers or untracked quantities under SPECIFIC are valued by average fallback rather than blocking/erroring, so those values are neither FIFO nor giá đích danh |
| High | **Fixed-asset depreciation subtracts residual value and uses whole-month rather than statutory day granularity** | Definite deviation when residual/disposal/start dates matter | Assets with nonzero residual values never fully depreciate; start-month depreciation is overstated and disposal-month depreciation is understated because no day proration exists |
| High | **No accelerated-depreciation 2× cap support or tax-vs-accounting depreciation difference tracking exists** | Definite capability gap | Enterprises using accelerated depreciation cannot evidence the statutory cap or the nondeductible excess for CIT inside the artifact |
| Critical | **Deferred revenue, installment-sale interest deferral, and multi-period/milestone service recognition are unsupported** | Definite capability gap | Multi-period services, subscriptions, rent, loyalty obligations and installment sales cannot be allocated over benefit/performance periods inside the artifact even though account 3387 exists |
| High | **No provisioning engine or original-due-date preservation exists for doubtful receivables** | Definite capability gap | TK229 statutory aging/provision evidence cannot be produced after extensions; provisioning must be computed externally and journalized manually |
| High | **Manufacturing overhead allocation lacks fixed/variable split, normal capacity, and unallocated-overhead-to-COGS handling** | Definite capability gap | TK154(đ) logic must be computed externally; artifact accepts only a generic overhead amount |
| Critical | **TT99 current/noncurrent balance-sheet split is structurally broken** | Definite deviation + capability gap | Many long-term lines are empty while short-term lines absorb whole-account balances because the entry model has no remaining-maturity dimension |
| High | **Cash-equivalent classification is unsupported/misclassified in both TT99 and TT133 B01** | Definite deviation | Qualifying deposits/investments in detailed `1281`/`1288` are excluded from cash equivalents and instead appear as investments because artifact B01 has no maturity/eligibility split |
| High | **TT133 B03 direct/indirect templates are legacy-style structural mismatches** | Definite deviation | Investing codes 23–27 are shifted/split incorrectly, indirect operating adjustment and working-capital codes are shifted/omitted versus TT133, so cash-flow output is not filing-ready if B03 is prepared |
| High | **Direct cash-flow line 22 cannot capture normal fixed-asset disposal proceeds and ignores disposal costs** | Definite deviation | TT99/TT133 B03 direct output can omit disposal proceeds from investing activities and instead misclassify `Cr711` receipts as other operating receipts |
| High | **TT133 B02 line 23 loan interest is underinclusive, and TT99 artifact output uses the wrong line numbering/name for the corresponding detail** | Definite deviation | Interest expense posted directly against cash/bank/loan accounts rather than accrued through 335 is omitted. In TT99 the statutory detail is mã 24 `Chi phí đi vay` under mã 23 `Chi phí tài chính`; the artifact instead carries the TT133-style mã 23 `Chi phí lãi vay` structure |
| High | **TT133 lacks F01-DNN for tax submission, conditional small-enterprise variants, and the current TT58 micro-enterprise regime** | Definite completeness gap | A TT133 small/medium enterprise cannot produce the complete tax-authority report set from the artifact alone; non-going-concern variants need external/manual forms. TT58/2026 is an additional missing micro-enterprise regime, although TT58 Article 4(3) allows micro-enterprises to elect the small-and-medium regime consistently within a financial year |
| High | **No quarterly provisional-CIT calculation, four-quarter 80% tracker, or branch/dependent-unit allocation workflow was found** | Definite capability gap | Operators must calculate and monitor quarterly CIT exposure manually; the ERP cannot warn before late-payment interest accrues |
| High | **No Nghị định 174 reduced-VAT Mẫu 01 appendix generation was found** | Definite capability gap when 8%/reduced-rate items exist | A business selling reduced-rate goods/services in 2025–2026 cannot evidence the required Mẫu 01 appendix from the artifact's VAT workflow and must prepare it externally |
| Critical | **Tax “XML exporters” are custom generic `<Form>/<Header>/<Rows>` serializers labeled with the repealed TT80 framework rather than the current TT89/GDT filing schema** | Runtime-confirmed definite deviation | Runtime-exported post-2026-07-01 `01/GTGT`/`03/TNDN` XML uses the custom envelope with empty taxpayer header fields and `version="80/2021/TT-BTC"`; TT89 repealed TT80/TT94/TT21 for current periods. TVPL's TT89 form reproduction also shows new VAT rows `[32b]`/`[34a]` absent from artifact output, so it is neither current-schema nor current-form-structure evidence |
| High | **PIT tax-period/deadline rules are not seeded; a default install can calculate no PIT filing deadline** | Definite configuration gap | Operators must configure correct monthly/quarterly period and deadline rules before using the tax workflow |
| Critical | **TT99 conversion is only generic operator-configured migration machinery, with no statutory mapping validation or reconciliation workflow** | Runtime-confirmed definite capability gap | A deliberately wrong `1381→2414` opening-balance mapping imported successfully with zero errors; validation is mechanical only. Detailed conversion is rejected in the seeded chart, though a manual unguided detail-rule workaround is runtime-proven; reconciliation remains internal-only |
| Critical | **Short-term/vãng lai PIT withholding uses a stale 2,000,000₫/lần seed and the wrong computation unit for current periods** | Definite deviation from 2026-07-01; transition-sensitive for Jan–Jun 2026 | Post-2026-07-01 payments require NĐ253 Article 50(2)'s 5m/payment-instance rule; artifact monthly aggregation cannot reproduce it. Jan–Jun 2026 filings under old rules are preserved by NĐ253 Article 70(2), so artifact seeding new rules from 2026-01-01 requires payroll-specific legal review rather than a simplistic universal condemnation |
| High | **Compulsory-insurance salary floor is not enforced** | Definite deviation | Employer-decided salary regimes can calculate BHXH/BHYT on a base below the statutory reference-level floor |
| High | **Dependent deduction evidence is manual-only and duplicate claims across employees are not prevented** | Definite capability gap | Both parents or multiple taxpayers can claim the same dependent undetected; registration dossier/deadline/statutory relationship conditions are not evidenced |
| High | **Short-term 10% withholding is tested on monthly aggregate payroll rather than each payment instance** | Definite deviation | Multiple sub-5m payments in one month can be over-withheld; per-instance legal treatment cannot be reproduced from the payroll calculation |
| High | **Payroll insurance eligibility is driven by configurable labor-type labels, not actual contract duration/status or participation state** | Definite capability gap | Contracts legally subject to insurance can be skipped; non-subject arrangements can be charged, depending on configuration |
| High | **The 14-day unpaid rule is hard-applied to every insurance type without statutory exceptions/options** | Definite capability gap; partly correct only for unemployment insurance | Social-insurance agreement and first-month sickness cases cannot be represented correctly |
| Critical | **The artifact's “cancel issued invoice” workflow contradicts the current TT91/NĐ254 correction and retention regime** | Runtime-confirmed definite deviation | Runtime cancellation of an ISSUED invoice succeeded; the same document could then be invoiced again and even the same invoice number reused, while adjustment/replacement endpoints returned 404. Cancellation also wipes the posted GL tax row invoice reference after issuance overwrote operator-entered values. TT91 Article 10(5)(c.4) requires adjustment even for later-cancelled/terminated covered transactions, and NĐ254 Article 5(1)(a) requires stored invoices to remain complete/integral/unchanged |
| Critical | **The e-invoice SPI itself cannot support statutory coded-invoice or correction workflows** | Definite capability gap | The provider result model has no MCCQT/tax-authority-code field and the provider interface has no adjustment/replacement/04-SS-HĐĐT operations, so even a third-party connector cannot become compliant without platform refactoring |
| High | **Employee advance tracking (TK141) is absent** | Definite capability gap | Advance issuance/settlement/refund lifecycle and per-employee advance aging cannot be systematized even though manual entries can post account 141 |
| High | **Treasury allocation deletion is a hard delete without audit evidence** | Runtime-confirmed control gap | Partial allocation itself works correctly, but deleting the allocation removed the row with HTTP 204, fully reverted balances, and produced no allocation history/audit trace |
| High | **Invoice item lines lack unit of measure and decimal quantities, and are never persisted** | Definite deviation + definite capability gap | Goods lines cannot faithfully carry đơn vị tính or kg/m³ decimal quantities through the artifact payload, and invoice content cannot be reconstructed from artifact tables if the provider file is absent |
| High | **Buyer personal identification number and typed buyer identifiers cannot be represented on invoices** | Definite capability gap; exact current-form pinpoint requires final TT91 field-level verification | The artifact has only one untyped `buyer_tax_code` field, so it cannot faithfully distinguish buyer tax code from personal identification number/typed identifiers in current e-invoice content workflows |
| High | **Seller invoice identity is singular, sourced from one global insurance-unit setting, and not persisted per invoice** | Definite capability gap/deviation risk | A multi-branch enterprise cannot represent statutory seller identity, and the artifact cannot later reproduce which seller identity an issued invoice actually carried |
| High | **No production e-invoice or government e-filing connector ships in the free artifact** | Artifact fact | EzyERP is an integration framework plus manual/sandbox providers, not turnkey statutory submission |
| High | **Insurance deadline reminders are manual/incomplete, and no automatic statutory contribution-payment due-date tracker was found** | Definite operational control gap | Missing manual deadline entry or unsupported change types can silently remove mandatory filings/payment monitoring from the reminder surface |
| High | **Only sandbox/manual social-insurance e-filing evidence exists; generated D02-LT/TK1-TS XML is generic internal serialization rather than verified portal-schema XML** | Definite capability gap | The sandbox I-VAN/PKCS12 flow is useful proof of architecture, but production statutory filing still requires a real provider/gateway, valid certificate custody and portal-schema validation |
| Critical | **A once-posted voucher can be unposted and then deleted end-to-end; surviving history is only shallow header/status data** | Runtime-confirmed definite deviation from TT99 Article 28 unless external immutable audit evidence is maintained | Sandbox rehearsal deleted a formerly POSTED document after unpost (`DELETE` → HTTP 204); orphan history contained no line/account content, so the artifact cannot reconstruct the recorded accounting content |
| High | **Closing/source regeneration is not atomic and logs some generation failures as warnings** | Artifact fact | Failed close/regeneration can leave partial DRAFT/recreated states |
| High | **GL→accounting-voucher integration is real but structurally incomplete: GL receipts create/revoke accounting vouchers, while the accounting plugin ledger records no rows for them** | Runtime-confirmed behavior + artifact atomicity concern | Sandbox posting created an APPROVED `RECEIPT` and unpost flipped it to `REVOKE_APPROVAL`, but `accounting_ledger_entries` stayed empty because `RECEIPT` is outside the ledger appender types; failure/duplicate behavior remains unfault-injected |
| High | **Manual-voucher→GL setting is persistable but has no executable effect** | Runtime-confirmed capability gap | Even with `ezyerp_gl_post_manual_avouchers` enabled, approving/revoking manual accounting vouchers changed zero EzyERP GL document/entry rows; artifact corroboration shows no consumer class for the setting |
| Medium | **Order-approval/payment-complete revenue triggers are selectable without legal validation** | Definite misuse risk / control gap | Although default `DELIVERY` is directionally correct, operators can configure first-class settings that recognize revenue before transfer of control |
| Medium | **TT99 chart is close but not verbatim; extra detailed leaves require entity-level accounting rules** | Insufficient evidence / conditional legality | Additions may be lawful under TT99 Article 11 only if classification, principles, statement indicators and internal documentation requirements are satisfied |
| Medium | **Legal master data is seeded only when tables are empty** | Artifact fact | Vendor corrections do not automatically reach existing installations |
| High | **VAT declaration adjustment rows 37/38/39a/40b/42 are hard-coded zero with no input path** | Definite capability gap | Supplementary-declaration corrections cannot be represented through the artifact declaration workflow |

Positive evidence also matters: the GL core validates leaf/active accounts, enforces locked periods, rejects invalid exchange rates/negative amounts, writes balanced debit/credit entries plus period balances in one posting transaction, forbids deletion of POSTED documents, uses deterministic source keys/striped locks for regeneration, supports detail-object balances, uses per-object receivable/payable detail terms in key balance-sheet lines, defaults sales revenue generation to delivery, has meaningful deduction/return document linkage and prepaid-cost allocation, has dedicated PIT/insurance filing-form exporters plus authorization/supplement/reconciliation workflows, has a structurally strong single-ledger accounting-book engine with meaningful print/export/reconciliation surfaces, supports many-to-many payment allocation with per-allocation FX differences, and has cumulative negative-cash/debt-limit warnings. Runtime rehearsal additionally confirmed leaf-account enforcement, hard period-lock blocking, and allocation-candidate remaining-amount tracking. These controls are real. They do **not** offset the statutory/reporting deviations above.

## 1. Statutory chart comparison

### 1.1 TT133/2016 chart

Artifact `tt133.json` contains 123 accounts, 93 default account mappings, 13 transfer mappings, 10 VAT rows, and 5 report templates.

OCR-assisted comparison against the official scanned TT133 text found:

- no official account code parsed from the scan that is absent from the artifact;
- 106 exact account-name matches;
- remaining differences are mostly OCR extraction artifacts rather than proven artifact errors;
- artifact coverage therefore looks substantially complete at chart-inventory level.

Boundary: detailed TT133 accounting rules, account structure/content, transfer semantics, and report generation logic have **not** been fully compared line-by-line against the 190-page official scan. Do not treat the chart-inventory result as statutory certification.

### 1.2 TT99/2025 chart

Artifact `tt99.json` contains 192 accounts, 93 default account mappings, 29 transfer mappings, 10 VAT rows, and 5 report templates. TT99 takes effect on 2026-01-01 and applies to financial years beginning on/after that date.

Direct comparison against the TT99 Appendix II chart parsed 182 official rows:

- no official parsed account code is absent from the artifact;
- 178 rows match exactly;
- 4 names differ exactly: `1361`, `2147`, `82111`, `82112` — mostly abbreviation/expansion differences, but they are not verbatim statutory names;
- artifact includes extra detail leaves `1111`, `1112`, `1121`, `1122`, `1131`, `1132`, `5111`, `5112`, `5113`, `5118`.

TT99 Article 11 permits an enterprise to modify/add account names, codes, structure and reflected content only when the changes preserve economic classification, do not duplicate objects, comply with accounting principles, do not change or affect financial-statement indicators, and are formalized in internal accounting rules or equivalent documentation. Therefore:

- the extra leaves are **not automatically illegal**;
- they are also **not automatically compliant**;
- using TT99 in production requires entity-level internal accounting rules and accountant approval documenting those additions/modifications.

### 1.3 TT99 opening-balance conversion is generic machinery, not a statutory workflow

TT99 Article 29 requires conversion of opening balances, including detailed balances where needed, joint-operation capital from detailed `138` to `2281`, major-repair balances from `2413` to `2414`, dividends/profit payable from detailed `338` to `332`, and capital construction/fixed-asset funding balances from `441`/`466` to `4118`. Article 30 also requires correct retrospective/simplified-retrospective/prospective treatment for accounting-policy changes and specific transitional treatments.

A parent-corrected voucher/conversion lane report is in [ezyerp-voucher-audit-conversion-statutory-deep-dive-2026-12-10.md](ezyerp-voucher-audit-conversion-statutory-deep-dive-2026-12-10.md). It adds important positive evidence that the earlier “no migration capability at all” framing was too broad: the artifact has `TARGET_ACCOUNT_CODE` migration fields plus an `ezyerp_gl_migration_mappings` source→target mapping table, opening-balance rows can carry object/currency/invoice/due-date detail, and imports are idempotent. That mechanism can technically express the Article 29 conversions.

The statutory problem is that nothing pre-seeds or validates those mappings, and no dedicated TT99 conversion-voucher/reconciliation workflow was found. Correct conversion therefore depends entirely on operator configuration. Target accounts such as `2281`, `2414`, `332`, and `4118` exist, but targets plus generic import machinery do not evidence correct conversion. A deeper lane report is in [ezyerp-tt99-opening-conversion-migration-statutory-deep-dive-2026-12-10.md](ezyerp-tt99-opening-conversion-migration-statutory-deep-dive-2026-12-10.md): every Article 29 conversion is manual and unvalidated, Article 30 transition provisions (including `412`→`4211`, repair-accrual handling, VAS-29 restatement/disclosure and bond elections) are absent, external tie-out to the source-system closing trial balance is absent, and a wrong manual mapping can pass validation silently.

There is also a structural transition limitation: only TT133 and TT99 regime resources exist, there is no TT200 regime/chart awareness, and once initialized the regime cannot be changed (`changeRegime` is forbidden). A TT133 EzyERP installation opting into TT99 therefore has no in-place upgrade path; it needs a fresh installation plus manual migration. An existing enterprise still needs a separate accountant-controlled Article 29/30 migration procedure, mapping review, source-system tie-out, and opening-balance reconciliation before using TT99 in production.

Runtime rehearsal now confirms the risk end-to-end; the corrected lane evidence is in [ezyerp-runtime-migration-einvoice-tax-rehearsal-2026-12-10.md](ezyerp-runtime-migration-einvoice-tax-rehearsal-2026-12-10.md) with raw exports under [runtime-evidence-ezyerp-2026-12-10/](runtime-evidence-ezyerp-2026-12-10/). TT99 initialization was idempotent, a later TT133 initialization attempt returned `{"regime":"locked"}`, and the chart lives in the accounting plugin table whose `UNIQUE(code)` DDL prevents overlapping chart codes from coexisting in one installation. A deliberately wrong `1381→2414` opening-balance mapping imported successfully with zero errors, while validation caught only mechanical cases such as `notFound` and `invalidNature`. The economically correct detailed `1388→2281` conversion row was rejected because seeded `2281` has no detail rules; stripping the object/invoice detail made it pass. Follow-up runtime evidence shows the detail loss is escapable but unguided: adding an optional `PARTNER` detail rule to seeded `2281` through `/accounting/api/v1/ledger-account-detail-rules/add` allowed the exact detailed `1388→2281` row to import with partner, invoice number/date and due date intact. The software neither seeds nor explains that requirement, so operators can still lose detail silently unless they know to configure it. Finally, import succeeded with total debit 150m and zero credit; the opening-balance summary exposed only an internal `balanced:false` flag, with no source-system tie-out or import-blocking equilibrium control.

## 2. Financial-report template comparison — TT99 definite mismatch, TT133 positive inventory evidence

This is the most severe newly confirmed accounting finding.


### 2.1 TT133 B01/B02 inventory-level comparison is positive

The artifact TT133 B01 follows the TT133 B01a-DNN liquidity-based structure rather than the TT99/TT200 structure. Direct inventory comparison against the official TT133 explanatory text shows the same major codes and meanings: assets `110`–`200`, investments `120`–`124`, receivables `130`–`136`, inventory `140`–`142`, fixed assets `150`–`152`, investment property `160`–`162`, construction in progress `170`, other assets `180`–`182`, liabilities `300`–`320`, equity `400`–`417`, and total resources `500`.

The artifact TT133 B02 also matches the official simplified small-enterprise income-statement structure at line-inventory level, including management-expense code `24` rather than separate selling/admin lines.

This does **not** certify TT133 reporting: formulas/account-prefix mappings, the choice between B01a/B01b, F01-DNN, non-going-concern and micro-enterprise variants, and exact generated output still need accountant/runtime validation. But it means the severe B01/B02 inventory mismatch is specific to TT99, not TT133 B01/B02 inventory structure. The TT133 B03 result is different and adverse: direct comparison below shows the artifact's cash-flow investing section is itself a legacy-style structural mismatch.

### 2.2 TT99 definite mismatch

The artifact ships five templates per regime: B01, B02, B03 direct, B03 indirect, B09. The artifact TT99 B01/B02/B03 templates closely follow legacy TT200-style structures.

Examples directly compared with official TT99 B01-DN:

| Area | Official TT99/2025 | Artifact TT99 template |
|---|---|---|
| Total assets | `TỔNG CỘNG TÀI SẢN (280 = 100 + 200)` code `280` | `TỔNG CỘNG TÀI SẢN (270 = 100 + 200)` code `270` |
| Short-term held-to-maturity investments | official lines `123`–`126`, including provisions and other short-term investments | artifact only line `123` and omits `124`–`126` |
| Receivable construction-contract line | official `134 Phải thu theo tiến độ hợp đồng xây dựng` | artifact `134 Phải thu theo tiến độ kế hoạch hợp đồng xây dựng` |
| Other receivables/provision/asset-shortage | official `135`, `136`, `137` | artifact shifts meanings across `135`–`139` and adds legacy loan-receivable presentation |
| Inventory provision | official `142` | artifact legacy-style `149` |
| Biological assets | official current `150`–`153` and long-term `230`–`238` | absent as a statutory section |
| Other current assets | official section `160`–`165` | artifact uses legacy section `150`–`155` |
| Long-term investment/liability/equity structure | substantially revised in TT99 | artifact retains multiple legacy codes/names |

Official TT99 B02 adds line `21 Lãi/lỗ của hoạt động bán, thanh lý bất động sản đầu tư`. The artifact omits that line and instead assigns code `21` to financial income, shifting the meaning of `21`–`23` versus the official template. Its formula for code `30` also omits the new real-estate-investment-disposal component. EPS lines `70`/`71` are absent from the artifact template; those are only applicable to joint-stock companies, so absence alone is not automatically wrong for every entity, but their omission must be deliberate rather than accidental.

TT99 B03 is also not verbatim. Exact examples: artifact cash-flow lines `21`/`22` still include `BĐSĐT` while official TT99 uses `TSCĐ và các tài sản dài hạn khác`; indirect line `05` omits the official `tài chính` component; line `12` says legacy `chi phí trả trước` instead of `chi phí chờ phân bổ`; borrowing-cost wording remains legacy `lãi vay` where TT99 uses `chi phí đi vay`. The B03 mismatch is less structurally dramatic than B01/B02 but still means the artifact is not an exact TT99 template.

Conclusion: **do not use artifact TT99 financial statements as statutory TT99 statements**. This is not a cosmetic naming issue; the structure, line meanings, formulas, totals, and statutory code assignments differ from TT99. These templates may still be useful as legacy/internal management reporting, but not as evidence of statutory compliance.

### 2.3 TT99/TT133 notes disclosure is only a numerical fragment

Official TT99 B09-DN is a complete narrative financial-statement note. Its opening sections require disclosure of business characteristics, ownership/capital structure, business lines, group structure, employee counts, comparability statements, accounting period/currency, the accounting regime and compliance declaration, followed by extensive accounting-policy and estimate disclosures for foreign currency, financial investments, receivables, inventory, fixed assets, biological assets, cooperation contracts, deferred costs, payables, provisions, deferred tax, borrowings, equity, revenue, taxes and related matters.

The artifact TT99 `b09.json` is explicitly named `Bản thuyết minh báo cáo tài chính - phần số liệu` and contains only quantitative sections 1–11 (cash, receivables, inventory, fixed assets, deferred costs/construction, borrowings, payables/taxes, equity, revenue, expenses, other income). The TT133 artifact `b09.json` is likewise a numerical fragment. TT133 section 2.5 explicitly says the note is an inseparable part of the financial statements, must include narrative/analytical explanation of the other statements, basis of preparation, selected accounting policies and additional information needed for fair presentation. No artifact workflow was found for authoring/rendering the mandatory narrative sections or the many non-numeric disclosure tables required by B09-DN/B09-DNN. Even if some quantitative rows are useful, the artifact therefore cannot produce a complete statutory note by itself. This is a definite completeness gap in addition to the TT99 B01/B02/B03 structural mismatch.

### 2.4 TT133 filing package and conditional variants are incomplete

Official TT133 Article 71 distinguishes the annual report package more precisely than the artifact template list:

- a going-concern small/medium enterprise must prepare B01a-DNN (or optionally B01b-DNN), B02-DNN and B09-DNN; B03-DNN is encouraged but not mandatory;
- financial statements sent to the tax authority must additionally include **F01-DNN — Bảng cân đối tài khoản**;
- enterprises not meeting the going-concern assumption use the separate B01-DNNKLT/B09-DNNKLT package;
- micro-enterprises historically used the separate B01-DNSN/B02-DNSN/B09-DNSN package; from 2026-07-01 TT58/2026 is the dedicated current micro-enterprise framework, while TT58 Article 4(3) still allows a micro-enterprise to elect the small-and-medium-enterprise regime consistently within a financial year.

The artifact TT133 regime declares only `B01`, `B02`, `B03_DIRECT`, `B03_INDIRECT`, and `B09`. No `F01-DNN`, `B01-DNNKLT`, `B09-DNNKLT`, `B01-DNSN`, `B02-DNSN`, or `B09-DNSN` report template was found, and no TT58/2026 micro-enterprise report package was found. Therefore the positive B01/B02 inventory alignment above does **not** mean a complete statutory TT133/TT58 filing package. In particular, a small/medium enterprise filing with the tax authority still needs F01-DNN externally, conditional non-going-concern variants are unsupported, and micro-enterprise reporting needs external/manual treatment whether the enterprise applies TT58 or elects the small-and-medium regime.

### 2.5 Formula-level deviations beyond template inventory

Official TT133 guidance says B02 code `23 — Chi phí lãi vay` must be based on detailed loan-interest expense data in account `635` for the reporting period. TT99 has the same analytical substance but a different form position: TVPL's TT99 B02-DN reproduction places `Chi phí tài chính` at mã 23 and the detail `Chi phí đi vay` at mã 24. The artifact TT99 template instead carries the TT133-style structure: mã 21 financial income, mã 22 financial expense, and mã 23 `- Trong đó: Chi phí lãi vay`; it does not use TT99 mã 24 `Chi phí đi vay`.

Both artifact TT99 and TT133 `b02.json` define their interest-detail line as `DEBIT_MOVEMENT` on `635` with `contraAccounts: [335]`. That captures only entries whose opposite account is `335`. Loan interest posted directly against cash/bank (`111`/`112`), loan principal/interest accounts, partner settlement accounts, or other valid opposite accounts is omitted even though it is still loan-interest expense in `635`. Unless the enterprise imposes a strict accounting rule that every interest expense must always pass through `335`, generated interest detail can materially understate statutory reporting detail. This is a definite formula deviation for ordinary posting patterns in TT133 and both a numbering/name deviation plus the same formula defect in TT99.

Direct cash-flow line `22` is worse. TT133 guidance defines it as net cash received minus cash paid for fixed-asset/investment-property disposals, sourced from cash books after reconciliation with `711`, `5118`, `131` for receipts and `632`/`811` for disposal costs. Normal accounting entries recognize disposal proceeds as debit cash/receivable, credit `711`/tax, while derecognition of the fixed asset is a separate entry against `214`/`811` and credit `211`. The artifact instead defines line 22 as cash debit movements whose contra accounts are the fixed-asset/investment-property accounts themselves (`211`, `217`, and additional fixed-asset accounts under TT99). Therefore it neither captures the normal `711`/`5118`/`131` receipt entries nor subtracts disposal costs. Generated direct cash-flow line 22 is not reliable statutory output even for TT133.

B01 cash-equivalent classification is also defective. Official TT99 guidance says line `112 — Các khoản tương đương tiền` must use detailed debit balances of `1281` for deposits whose original term is no more than three months and of `1288` for other qualifying cash-equivalent investments; TT133 line `110` uses the same detailed `1281`/`1288` logic in addition to `111`/`112`. The artifact chart has no detail rules or maturity metadata on `1281`/`1288`; TT99 artifact line `112` is empty, while TT133 artifact line `110` is only `DEBIT_BALANCE` on `111`/`112`. Simultaneously, artifact investment lines treat `128`/`1281`/`1288` as investments. Therefore qualifying cash equivalents are omitted from cash/cash equivalents and misclassified as investments whenever they exist. This is a definite deviation in report-generation capability, not merely a formula-rounding concern.

### 2.6 TT133 B03 investing-section structure is a definite legacy mismatch

Official TT133 B03-DNN uses these investing lines: `21` purchase/construction of fixed assets/investment property/other long-term assets; `22` net proceeds/costs from disposal; `23` cash paid for lending or buying debt/equity instruments of other entities; `24` cash recovered from lending or selling those instruments, including prior-period receivables; `25` interest/dividends/profits received; then subtotal `30`. The artifact instead uses a legacy split: `23` debt-instrument outflow, `24` debt-instrument recovery, `25` equity-investment outflow, `26` equity-investment recovery, and `27` interest/dividends/profits. That renumbers the official interest line from `25` to `27` and changes the meaning of `23`–`26`.

Because investing/financing lines are common to direct and indirect presentations, both artifact TT133 B03 templates inherit this structural mismatch. The indirect template is additionally wrong in the operating section. Official TT133 uses `02` as the aggregate adjustment subtotal, then `03` depreciation, `04` provisions, `05` foreign-exchange remeasurement, `06` investment gain/loss, `07` borrowing cost, `08` other adjustments, `09` operating profit before working-capital changes, and working-capital lines beginning at `10`. The artifact instead uses legacy-style numbering: `02` depreciation, `03` provisions, `04` foreign exchange, `05` investment gain/loss, `06` borrowing cost, `07` other adjustments, `08` operating profit before working-capital changes, and working-capital lines beginning at `09`. It therefore omits the aggregate adjustment subtotal and shifts nearly every statutory code in the operating section.

B03 is encouraged rather than mandatory for going-concern TT133 small/medium enterprises, but if it is prepared it must not use the artifact output as statutory TT133 output. This is separate from the even worse formula-level disposal defect above.

### 2.6a Corrected statement-formula lane — key positive and new structural defects

A parent-corrected lane report is in [ezyerp-financial-statements-books-formula-deep-dive-2026-12-10.md](ezyerp-financial-statements-books-formula-deep-dive-2026-12-10.md). Parent review rejected two lane-central errors after parsing the exact embedded JSON resources: receivable/payable gross-up lines **do** use per-object `DEBIT_BALANCE_DETAIL`/`CREDIT_BALANCE_DETAIL`, and direct cash-flow lines **do** use contra-account classification. Those incorrect lane claims must not be cited.

The corrected result is mixed:

- **Positive exact-match evidence:** principal receivable/payable lines use per-object detail terms as Vietnamese balance-sheet rules require. TT99 examples include detail debit `131` for customer receivables, detail debit `331` for supplier prepayments, detail credit `131` for customer advances, and detail credit `331` for supplier payables. TT133 has analogous detail usage. Engine bytecode confirms that these term types read per-object detail balances, not net whole-account balances.
- **Definite current/noncurrent deviation:** TT99 long-term lines for long-term customer receivables, supplier prepayments, internal receivables, loans, doubtful-debt provisions, long-term production cost, long-term held-to-maturity investments, long-term prepaid expense, long-term spare parts, long-term supplier payables and long-term provisions are empty, while short-term counterparts absorb whole-account balances. There is no remaining-maturity dimension in the entry model, so the statutory split cannot be computed.
- **Fixed-asset disposal cash flow misclassification confirmed and sharpened:** direct B03 line 22 looks for cash debits contra fixed-asset cost accounts, but ordinary disposal proceeds are `Dr cash / Cr711`; because line 06 catches cash debits contra `711`, disposal proceeds can be misclassified as other operating receipts rather than investing receipts.
- **B03 indirect definite gaps:** lines `07` and `16` are empty in both regimes, and opening/closing cash scopes use only `111/112/113`, excluding cash equivalents.
- The lane's claimed line-02 closing-transfer inflation is not proven: the TT99 formula explicitly excludes contra `911` and `521` from the `+D511` term, so ordinary closing entries do not automatically inflate deductions. Residual transaction-pattern semantics remain insufficient evidence.

Accounting-book forms were only partially verified. The journal is an operational entry-per-line view without the statutory posting-flag column, but most Appendix III book forms have not yet been field-compared; this remains insufficient evidence.

### 2.7 Prefix-expression mechanics — intentional but close-process-sensitive

Bytecode comparison now confirms that report account matching is literal `startsWith` prefix matching. Both TT99 and TT133 balance-sheet templates use retained-earnings expressions over `421` plus prefixes `5`–`9`. This appears intentional: before final closing, credit-heavy revenue/gain groups and debit-heavy expense/loss groups net into current-period result inside retained earnings; after a complete close those accounts should be zero and only `421` remains. That is not itself a statutory deviation. The risk is operational: because the artifact closing process is non-atomic and report generation does not prove a completed close, a report generated during a partial/failed close can double count or omit profit effects through account `911` and residual income/expense balances. Runtime before/after-close comparison remains required, but the prefix behavior itself is now evidence-backed rather than speculative.

### 2.8 Inventory/fixed-asset/costing statutory lane synthesis

A separate artifact-only lane compared inventory valuation, stock books, fixed assets, prepaid allocation, product costing, and debt/provisioning against TT99 Phụ lục II/III. Its full 45-claim evidence report is in [ezyerp-tt99-inventory-fixedasset-costing-statutory-deep-dive-2026-12-10.md](ezyerp-tt99-inventory-fixedasset-costing-statutory-deep-dive-2026-12-10.md). Parent spot-checks confirmed the two highest-risk bytecode/resource claims before integration: `ErpStockCostLayerBook.issue` adds `remaining × fallback` when layers are exhausted, and the artifact's own inventory guide says SPECIFIC quantities tracked by neither serial nor lot use moving average.

The decisive negative findings are:

- FIFO consumes layers in correct receipt order, but quantities beyond available layers silently fall back to average cost instead of blocking. That fallback is not FIFO or any other authorized valuation method.
- SPECIFIC correctly prefers serial then lot cost, but untracked quantities silently fall back to moving average. Therefore the method is not pure giá đích danh in mixed/untracked data.
- retail-price and standard-cost valuation methods are absent, but their absence is **not itself a TT99 deviation** because TT99's inventory-method list is closed at moving weighted average, FIFO and specific identification. The operative deviation is the silent average fallback under FIFO/SPECIFIC described above.
- product costing has no fixed/variable overhead split, normal-capacity denominator, or automatic unallocated fixed overhead to COGS mechanism.
- receivables have no doubtful-debt/provision calculation, no statutory 30/50/70/100% rates, no evidence workflow, and no original contractual due-date history. Because aging reads only the current `due_date`, extensions erase the statutory aging evidence required by TK229.
- fixed-asset recognition validation is presence/format-only; there is no value-threshold or useful-life recognition control. The depreciation formulas have since been compared separately against TT45: straight-line/units-of-production mechanics are conditionally sound only when residual value is zero, but residual subtraction and whole-month start/stop handling are definite deviations.

Important positive evidence also exists: moving and periodic weighted-average formulas, FIFO layer ordering, stock card/value-summary substance, per-asset fixed-asset tracking/depreciation posting/books, TK242 time-based allocation detail, cost-object dimensions, object-level S37 identity, and detailed debt aging all have meaningful artifact evidence. These positives remain artifact-only, not runtime-verified.

### 2.9 Foreign-currency closing revaluation is structurally incomplete

TT99 account 413 requires all foreign-currency monetary items to be revalued at period end, using the average transfer buying/selling rate of the commercial bank where the enterprise regularly transacts; for demand deposits, the rate is specifically that of the bank where each deposit account is opened. The same guidance excludes supplier prepayments, customer prepayments, deferred costs, and deferred revenue from monetary items except when there is firm evidence that they must be settled back in foreign currency. It also states that receivables already provisioned as doubtful are not revalued for the provisioned portion.

The artifact does have a closing step and generated document type for FX revaluation. `AdminErpGlFxRevaluationSourceGenerator` computes `amountOc × closingRate − bookAmount` per balance/account/object and creates per-account adjustment lines plus one net financial-income or financial-expense line per currency. Net presentation itself is consistent with TT99's income-statement presentation rule, and the artifact's manual rate workflow can be correct when the accountant enters the legally correct rate.

The implementation is nevertheless structurally incomplete:

- `REVALUATION_ACCOUNT_ROLES` covers only foreign cash, foreign bank, receivable, other receivable, employee advance, payable, and other payable roots. It omits cash in transit (`1132` where applicable), term deposits/held-to-maturity investments and loans (`128*`), deposits (`244`), borrowings/finance leases (`341`), internal monetary balances, and other statutory monetary accounts. Closing revaluation therefore cannot cover “tất cả các khoản mục tiền tệ” in ordinary multicurrency enterprises.
- Revaluation is based on account/object balances without any attribute distinguishing monetary debt from non-monetary supplier prepayments or customer prepayments. Since TT99 excludes those advances except in the refundable-evidence case, ordinary prepayment balances can be incorrectly revalued.
- `ezyerp_gl_fx_revaluation_rates` is unique per `(period, currency_id)` and stores only one manual rate. It has no bank/account dimension or rate-source metadata, so deposits in different banks cannot use the legally required account-opening-bank rates when those rates differ.
- Because the artifact has no provisioning engine, it also cannot implement the rule excluding the provisioned portion of doubtful foreign-currency receivables from revaluation.

This is not an argument against having FX revaluation; it means the artifact closing step is not a complete statutory TT99 revaluation mechanism. Enterprises with foreign currency must externally inventory every monetary account/object, exclude non-monetary advances and provisioned receivables, determine bank-specific deposit rates, and reconcile manual adjustments before relying on the closing step.

### 2.10 Fixed-asset depreciation is conditional, not fully statutory

A separate TT45 comparison is in [ezyerp-fixed-asset-depreciation-statutory-deep-dive-2026-12-10.md](ezyerp-fixed-asset-depreciation-statutory-deep-dive-2026-12-10.md). Parent spot-check confirmed the two decisive bytecode facts: `getRemainingDepreciableValue` subtracts `residualValue`, and `isDepreciatingIn` compares only year/month periods.

The most important findings are:

- straight-line depreciation subtracts residual value from the depreciable base. Vietnamese straight-line depreciation allocates full nguyên giá over time without a residual-value concept, so any nonzero residual input causes permanent under-depreciation. With the default residual value of zero, the artifact's remaining-value/remaining-months re-spread is mathematically equivalent to the statutory constant monthly amount in normal operation and handles prospective re-spreading after cost/time changes;
- units-of-production uses a remaining-basis proportion that is likewise equivalent to the statutory constant per-unit rate in normal operation when residual value is zero, but monthly/design quantities are integer-only and fractional output cannot be represented exactly;
- depreciation start/stop is whole-month only. TT45 requires start/stop by day of month. Parent bytecode inspection confirms a start date late in a month still produces a full month of depreciation, while a decrease date anywhere in a month suppresses depreciation for that entire month because `decreasePeriod == period` makes `isDepreciatingIn` false. Both directions can be materially wrong;
- declining-balance coefficient tiers and yearly-reset/final-years switch structure are present, but edge numeric fidelity is not yet proven;
- the artifact has no recognition-threshold/useful-life validation, no accelerated-depreciation 2× cap control, and no parallel tax-vs-accounting depreciation difference tracking.

TT45 amendments beyond the baseline still require review before treating this as exhaustive. TT30/2025/TT-BTC was directly inspected: it only adds Điều 9 khoản 12 for narrowly described 100%-state-owned industry-and-trade restructuring assets temporarily not in use and does not alter ordinary straight-line, units-of-production, or declining-balance mechanics. TT147/2016, TT28/2017, later editorial consolidation, and TT99 register details remain part of the unresolved baseline.


### 2.11 Revenue/expense recognition and provisions

A parent-corrected lane report is in [ezyerp-revenue-expense-provisions-statutory-deep-dive-2026-12-10.md](ezyerp-revenue-expense-provisions-statutory-deep-dive-2026-12-10.md). Parent review rejected three lane errors before integration: the artifact default revenue trigger is `DELIVERY`; account `3387` does exist in chart/report mappings; and `AdminErpGlContractSourceGenerator` processes BUY service contracts, not sell-contract revenue. The corrected findings are nevertheless material.

Positive evidence: delivery-linked revenue can match statutory timing when `DELIVERY` remains configured; revenue/COGS share fulfillment events; sales-return and sales-discount document types and configurable deduction accounts exist; return delivery statuses can reverse revenue and inventory together; prepaid-cost allocation and payroll/cost allocation mechanisms are real.

Negative findings:

- `ORDER_APPROVED` and `PAYMENT_COMPLETED` are first-class selectable triggers without legal validation. They do not make the default noncompliant, but they allow revenue before transfer of control. Prepaid orders must therefore be externally reviewed.
- account `3387` exists, but there is no deferred-revenue schedule or allocation generator. Multi-period service/subscription/rent/loyalty revenue cannot be spread over benefit periods inside the artifact.
- installment sales are unsupported: there is no cash-price/deferred-interest split or deferral mechanism.
- no milestone, acceptance-percentage or percentage-of-completion generator was found for sell contracts. Exact sell-contract timing through linked ecommerce orders remains runtime-unverified, but multi-period allocation is a definite capability gap.
- BUY service-contract expense recognition is billing/charge driven rather than performance/period allocation driven, creating a configuration-dependent expense-timing risk.
- provisions/warranty/accrued-expense/contingent-liability computation and disclosure evidence remain absent; manual `general` entries are only manual mitigation.

## 3. VAT comparison

### 3.1 Rate catalog

Direct comparison results:

- percentage rates `0%`, `5%`, `10%` correspond to Luật Thuế GTGT Article 9;
- direct-method rates `1%`, `2%`, `3%`, `5%` correspond to the statutory categories in the consolidated VAT law: distribution/supply of goods 1%, services/construction without materials 5%, production/transport/goods-linked services/construction with materials 3%, other business 2%;
- the reduced `8%` row is effective `2025-07-01` through `2026-12-31`, matching the high-level validity period of Nghị quyết 204/2025/QH15;
- `KCT` and `KKKNT` exist as separate non-tax/non-declaration categories.

Important limitation: Nghị quyết 204 reduction is not universal. The artifact exposes `8%` as a selectable rate but has no evidence of product/service eligibility enforcement or statutory exclusion validation. Item tax coding is therefore an accountant-controlled configuration responsibility, not something the plugin proves.

### 3.2 Reduced-VAT invoice/declaration procedure is incomplete

Nghị định 174/2025/NĐ-CP implementing Nghị quyết 204/2025/QH15 is exact and narrow. Article 1 reduces VAT only for goods/services normally at 10%, excluding detailed Annex I categories (telecom, finance/banking/securities/insurance, real estate, metals, most minerals) and Annex II special-consumption-tax goods/services except petrol. Items already non-taxable or 5% remain governed by VAT law and are not reduced. Article 1(2) gives 8% for deduction-method businesses and a 20% reduction of the percentage-on-revenue rate for direct-method businesses. Article 1(3) requires exact invoice presentation, including `8%` on VAT invoices or the direct-method reduction note. Article 1(6) requires businesses to declare reduced-rate goods/services using **Mẫu số 01 at Phụ lục III** together with the VAT declaration. The decree is effective `2025-07-01` through `2026-12-31`.

Artifact scan found no implementation or output strings for Nghị quyết `204/2025/QH15`, Nghị định `174/2025/NĐ-CP`, Phụ lục III, or that Mẫu 01 reduced-VAT appendix. The accounting tax-rate table supports rate/status/effective dates but not Annex I/II eligibility classification or required invoice-note/appendix logic. Therefore:

- an operator can configure `8%`, but the artifact does not prove the item is eligible;
- generated VAT declarations do not evidence the mandatory Mẫu 01 appendix;
- direct-method reduced-rate invoice presentation is not implemented or verified;
- reduced-rate compliance is external/manual even though the rate value itself is present.

### 3.3 Deduction-method allocation

Artifact `01/GTGT` reads sales/purchase invoices, previous-period carry-forward, groups input VAT by dedicated-taxable/shared/dedicated-non-taxable use, and prorates shared input VAT by taxable-sales/total-sales. This direction matches VAT Law Article 14 for input VAT used jointly for taxable and non-taxable sales.

Limitations:

- adjustment indicators `37`, `38`, `39a`, `40b`, `42` are hard-coded `BigDecimal.ZERO` and there is no statutory-indicator input path in the declaration UI, so supplementary-declaration adjustments cannot be represented;
- correctness depends on invoice metadata quality (`taxRateKind`, rate, purchase group, taxable amount, tax amount);
- exported XML is a custom artifact envelope rather than the tax-authority `HSoThueDTu` schema;
- no production filing provider is present.

Runtime smoke strengthens but also bounds that conclusion. A generated `01/GTGT` export contained exactly the custom `<Form>` envelope, flat `ctNN` elements, empty `<taxpayerName/>`, `<taxpayerTaxCode/>` and `<taxpayerAddress/>`, and all adjustment indicators at zero. One attempted declaration-edit shape for row 37 was rejected; because that was not an exhaustive API/UI search, input-path absence remains primarily artifact evidence, but the exported-file evidence is runtime-confirmed. The raw file is preserved at [runtime-evidence-ezyerp-2026-12-10/declaration-01GTGT.xml](runtime-evidence-ezyerp-2026-12-10/declaration-01GTGT.xml).

The current-framework defect is sharper than the original “custom schema” wording. TT89/2026 Article 99(3)(h/i/k) repeals TT80/2021, TT94/2025 and TT21/2026 from 2026-07-01, while Article 100(1) preserves old forms only for pre-2026-07-01 tax periods. Runtime XML for post-2026-07-01 periods nevertheless labels itself `version="80/2021/TT-BTC"`. TVPL's TT89 form reproduction additionally shows new rows `[32b]` “Hàng hoá, dịch vụ bán ra không tính vào giá tính thuế giá trị gia tăng” and `[34a]` “Hàng hoá, dịch vụ bán ra không thuộc phạm vi điều chỉnh của pháp luật thuế giá trị gia tăng”, with changed formulas `[27]=[29]+[30]+[32]+[32a]-[32b]` and `[34]=[26]+[27]+[34a]`; artifact output has `ct32a` but no `ct32b`/`ct34a`. Treat the row-level form comparison as TVPL-reproduction corroborated pending extraction of the official TT89 appendix attachments, but the repealed-version label itself is runtime-confirmed.

### 3.4 Provincial/branch allocation workflow is not evidenced

The historical TT80/TT94 allocation framework required specific allocation declarations/appendices in cases such as production facilities in other provinces, including `01-2/GTGT`, `01-3/GTGT`, `01-6/GTGT` and transaction form `05/GTGT` in the cases it specified. For current post-2026-07-01 periods this analysis must be re-based on TT89/2026 Appendix I. Independent review reports that TT89 keeps `01-2/GTGT`, `01-3/GTGT` and `01-6/GTGT`, adds new `01-7/GTGT` and `01-8/GTGT`, and does not yet confirm whether `05/GTGT` survives in the same form; that appendix inventory is **medium confidence pending direct official attachment extraction**.

Artifact scan found `isBranchDeclaration=true` on VAT forms, but no implementation or exporter strings for `01-2/GTGT`, `01-3/GTGT`, `01-6/GTGT`, `01-7/GTGT`, `01-8/GTGT`, or `05/GTGT` in the scanned admin classes/resources. Branch master data exists for internal GL organization, but that is not statutory tax allocation. Treat multi-province/dependent-unit VAT allocation as a definite capability gap, not merely unproven.

## 4. PIT/payroll comparison

A parent-corrected lane report with claim-level evidence is in [ezyerp-payroll-pit-insurance-statutory-deep-dive-2026-12-10.md](ezyerp-payroll-pit-insurance-statutory-deep-dive-2026-12-10.md). Parent review caught and corrected one major lane error: statutory payroll reference data **is** seeded at startup, contrary to the lane's initial central assertion; the corrected copy records the seeding evidence and keeps only claims consistent with parent spot-checks.

### 4.1 Confirmed exact matches

The artifact seeds the 2026 progressive monthly table exactly as Luật Thuế TNCN 109/2025/QH15 Article 9:

- up to 10m: 5%;
- over 10m to 30m: 10%;
- over 30m to 60m: 20%;
- over 60m to 100m: 30%;
- over 100m: 35%.

It seeds personal deduction 15.5m/month and dependent deduction 6.2m/month effective `2026-01-01`. Those amounts match Luật 109 Article 10 for the 2026 tax year, but the temporal treatment is nuanced: Luật 109 Article 29(2) says business/wage-income provisions apply from tax year 2026, while NĐ253 Article 70(2) preserves January–June 2026 filings made under the prior legal texts and moves adjustment into the 2026 annual finalization. Therefore the constants are correct for the annual/new-law frame, but monthly withholding treatment in the transition half-year must not be reduced to a one-line compliance claim.

The nonresident calculator applies 20% to total Vietnam-work salary/wage income, matching Nghị định 253 Article 64.

Annual finalization correctly annualizes monthly brackets: bytecode multiplies bracket bounds by 12 before cumulative annual tax calculation. The earlier suspicion of missing annualization is disproven.

Additional conditional positive evidence: monthly payroll counts only dependents whose status is `REGISTERED` and whose inclusive `deductionFromMonth`/`deductionToMonth` range contains the payroll month. That mechanism matches the statutory direction that dependent deductions depend on registered dependents and deduction timing. It is conditional rather than turnkey compliance because `REGISTERED` is artifact state, not proof of tax-authority acceptance, and the artifact does not itself validate dependent identity/evidence or prevent duplicate claims across taxpayers. The short-term withholding commitment is also year-scoped (`pitCommitmentYear` must equal the payroll year), but no artifact mechanism was found that validates the statutory income expectation behind that commitment.

### 4.2 Definite short-term withholding deviation

Artifact seeds only:

- `FLAT_RATE_SHORT_TERM = 10%`
- `FLAT_RATE_SHORT_TERM_THRESHOLD = 2,000,000₫`
- effective from `2009-01-01`, with no post-2026-07-01 replacement row.

Nghị định 253/2026 Article 50(2) requires withholding at 10% when each payment to a resident without a labor contract or with a labor contract under 3 months is **5,000,000₫/lần or more**; below 5m withholding applies when requested by the individual. For current post-2026-07-01 payments the artifact's seeded threshold is therefore wrong. More importantly, bytecode compares the threshold against the employee's aggregated monthly taxable income rather than each payment instance. A worker paid twice in a month at 3m per payment (6m total) is below the statutory 5m/lần trigger for each payment, yet artifact payroll can withhold because the monthly aggregate exceeds the threshold. This is a definite current-period legal-parameter deviation and a definite computation-unit deviation. The artifact also has no flag/evidence for an individual's voluntary request to withhold below 5m.

Transition nuance: January–June 2026 is not the same analysis. NĐ253 Article 70(2) states that wage-income filings already made for tax year 2026 before the decree's effective date under the prior legal texts need not be re-filed monthly/quarterly and are adjusted in the 2026 annual finalization. Thus the old 2m threshold was transitionally recognized for those earlier filings, while use of that threshold after 2026-07-01 is wrong. Conversely, whether artifact seeding of the new-law rules from 2026-01-01 is itself a definite January–June withholding deviation requires payroll-specific legal interpretation of Luật 109 Article 29(2) and NĐ253 Article 70(2); do not treat that transitional seeding question as resolved by the artifact scan alone.

### 4.3 Structural payroll-tax gaps

Nghị định 253 Article 46 allows deductions beyond compulsory insurance, including regulated supplementary retirement insurance, voluntary pension/life insurance within the government cap, and charitable/humanitarian deductions. Article 49 adds separate medical deductions up to 23m/year and education/training deductions up to 24m/year, subject to invoice/payment/source conditions. The artifact payroll input passes only calculated compulsory employee insurance into the PIT calculators. No dedicated supplementary-retirement/life-insurance, charitable-deduction, medical-deduction or education-deduction engine/input was found. Configurable salary components might be manually abused to approximate some cases, but that is not statutory evidence.

Nghị định 253 also requires net-of-tax income conversion to gross taxable income. No artifact gross-up implementation was found in the scanned classes/resources.

The law's 10% withholding rule depends on actual contract presence/duration. EzyERP defaults `OFFICIAL` to progressive and every other labor type (`PROBATION`, `SEASONAL`, `COLLABORATOR`, `INTERN`) to flat-short-term, configurable through settings. The calculator receives only residency/labor-type-derived calculator selection; it does not inspect actual labor-contract duration. This is a compliance-dangerous simplification even though settings can be edited.

Because the legal trigger is denominated **per payment** (`/lần`) while artifact payroll sees only period aggregates, this is not merely a configuration concern: even after correcting the seeded 2m threshold to 5m, multi-payment months cannot be calculated faithfully without external per-payment review.

Artifact residency is binary `RESIDENT`/`NON_RESIDENT`. It has no visible representation of a foreign individual becoming resident part-way through a year or leaving before year-end. Nghị định 253 Article 48 has special personal-deduction month rules for those cases; treat them as unsupported edge cases rather than assumed correct.

### 4.4 PIT filing forms and authorization workflow have more structure than the XML boundary suggests

A parent-reviewed filing-forms lane report is in [ezyerp-pit-insurance-filing-forms-workflows-deep-dive-2026-12-10.md](ezyerp-pit-insurance-filing-forms-workflows-deep-dive-2026-12-10.md). Parent spot-check confirmed dedicated Excel/XML exporter classes for PIT declarations/finalization and the insurance forms, plus CT21–CT46-style indicator models and form codes for `05/KK-TNCN`, `05/QTT-TNCN`, `05-1/2/3-BK-QTT-TNCN`, and `08/UQ-QTT-TNCN`.

Important positive evidence: the artifact has a real filing workflow. It can reconcile annual finalization against the latest monthly/quarterly `05/KK` declaration per period, maintain numbered supplements, handle signed `08/UQ` authorization uploads, and distinguish company-finalized employees with contracts of at least three months from self-finalizing employees. Withholding-certificate and insurance submission grouping workflows also exist.

Important negative evidence: this is still not filing-ready. The XML exporters are thin wrappers over the same generic serializer and are not evidenced as HTKK/BHXH schema-conformant. Only manual/sandbox filing providers ship. Dependent annex data lacks nationality/document-type/issue-place fields and cannot evidence tax-authority dependent registration. Exported files therefore remain external-draft evidence until schema validation/portal acceptance is proven.

## 5. Insurance comparison

### 5.1 Confirmed rate/base alignment

Direct comparison results:

- employee social insurance 8% matches Luật BHXH 41/2024 Article 33;
- employer social insurance 3% sickness/maternity + 14% retirement/survivor = 17% matches Article 34;
- health total 4.5%, split two-thirds employer (3%) and one-third employee (1.5%), matches Nghị định 188/2025 Article 6 for ordinary employees;
- unemployment 1% employee + 1% employer is the currently applied practical rate, but Luật Việc làm 74/2025 Article 33(1) phrases the statutory contribution as a ceiling `tối đa bằng 1%`, not an immutable flat 1%;
- employer occupational-accident insurance 0.5% was previously attributed to Nghị định 44/2017/NĐ-CP Article 3, but the exact current effective text was not independently re-extracted in the second statutory round; keep this pinpoint **insufficient/unverified** until re-read;
- unemployment cap 20× regional monthly minimum wage matches Luật Việc làm Article 34;
- social-insurance maximum contribution salary 20× reference level matches Luật BHXH Article 31;
- artifact regional minimum wages 5.31m/4.73m/4.14m/3.70m effective `2026-01-01` exactly match Nghị định 293/2025. **The earlier report claim that the artifact used `2026-07-01` for these wages was wrong and is withdrawn**;
- artifact reference level 2.53m effective `2026-07-01` is consistent with Nghị định 161/2026 and the Nghị định 158 reference-level rule.

### 5.2 Definite contribution-base floor gap

Luật BHXH Article 31 states that for employer-decided wage regimes the monthly compulsory social-insurance contribution salary has a minimum equal to the reference level and maximum 20× reference level. The artifact calculator applies upper caps but contains no lower-bound enforcement. Therefore salaries below the reference level can be under-contributed. This is a definite calculation-engine gap unless every deployment externally validates input payroll data.

### 5.3 Eligibility and unpaid-day modeling gaps

Luật BHXH Article 2 includes employees working under indefinite contracts, definite contracts of at least 1 month, and arrangements by another name that still show paid work, wages, and management/supervision. Luật Việc làm Article 31 similarly covers relevant labor/work contracts and excludes probationary workers.

Artifact payroll insurance eligibility is controlled by a configurable list of labor types. Default exempt types are `PROBATION`, `COLLABORATOR`, `INTERN`. The payroll calculation receives only the labor type and does not inspect contract duration/status or insurance participation state. Meanwhile an insurance-change detector elsewhere does reason about contract end dates and participation status, so the artifact has some contract-aware data but does not use it in payroll contribution calculation. This is a definite integration/capability gap, not a safe statutory default.

For unpaid time:

- Luật Việc làm Article 33(4) says an employee with no salary for at least 14 working days in the month does not pay unemployment insurance for that month. Artifact hard-zeroing unemployment in that case is aligned.
- Luật BHXH Article 33(5)/34(3) has a social-insurance-specific no-salary 14-day rule **with an agreement exception** and Article 33(6) preserves contribution in a first working/returning month when sickness leave reaches 14 days. Artifact hard-zeroes social insurance whenever calculated unpaid days are at least 14 and has no input for the statutory agreement or first-month sickness exception.
- Artifact applies the same zeroing rule to every insurance type, including health and occupational accident. Exact health treatment was not fully established in the reviewed text; do not treat this as proven correct.

### 5.4 Deadline/reminder coverage is manual and narrower than the statutory workflow

The artifact has a deadline field on each insurance change and an hourly deadline-reminder mechanism, but direct bytecode inspection shows important limits:

- change detection does not populate a statutory deadline;
- the manual validator treats deadline as optional format validation rather than a required statutory field;
- the upcoming-deadline query filters only `INCREASE` changes with deadline `> 0`, so decreases, salary adjustments, information corrections and any increase without a manually entered deadline are absent from the reminder surface;
- no separate automatic tracker was found for compulsory contribution payment due dates.

Luật BHXH Article 34(4) requires employer compulsory social-insurance payment no later than the last day of the following month for monthly payment, or the last day of the month immediately after the payment cycle for quarterly/six-monthly payment. The artifact therefore cannot be treated as an automatic insurance statutory deadline control. Operators must enter correct filing deadlines manually and separately monitor payment deadlines; an empty deadline is silent, not defaulted to the legal date.

### 5.5 Electronic social-insurance filing boundary

Nghị định 164/2025/NĐ-CP is directly relevant for 2025+ electronic social-insurance transactions. Article 5 requires an electronic-identification account and a valid digital-signature certificate or other legally recognized electronic signature. Article 7 gives electronic social-insurance dossiers/vouchers legal value when compliant. Article 9 requires sufficient responsible digital signatures, or a system able to identify and confirm the processing performed by responsible persons before final signing. Article 12 requires dossiers/vouchers to be created and sent through the National Public Service Portal and forbids parallel paper transactions for procedures registered as electronic except stated exceptions.

Artifact evidence is narrower than that legal workflow but not empty. It can build rows for `D02-LT`, `TK1-TS`, and `TK3-TS`; the official public-service procedure inventory still uses `TK1-TS`, and `D02-LT` remains associated with Quyết định 1040/QĐ-BHXH in the artifact's form-version metadata. A sandbox I-VAN flow has previously been live-probed end-to-end with PKCS12 signing and sandbox acceptance. However that is sandbox evidence only. The insurance XML exporters use the same generic `<Form>/<Header>/<Rows>` serialization pattern as the tax exporters, not a verified production social-insurance portal schema; no production national-public-service/BHXH-portal/I-VAN connector was found in the free artifact. Therefore generated insurance files and the sandbox signing flow prove integration architecture, not production statutory completion. Production use still needs the real provider/gateway, valid certificate custody, portal-schema validation and acceptance evidence.

This does **not** prove the row-level contents of `D02-LT`/`TK1-TS` are wrong. It proves only that production electronic submission/signature/channel compliance is not turnkey artifact capability.

### 5.6 Insurance filing workflow positives and boundary

The same filing-forms lane confirms dedicated exporter classes for `D02-LT`, `TK1-TS`, `TK3-TS`, and insurance benefit claims. Submission grouping follows the D02/TK operating model: confirmed monthly insurance changes are grouped, TK1-TS handles increase-change employees without social-insurance numbers, and TK3-TS is the unit declaration. Employee master data covers many required identity fields including nationality, ethnicity, place of birth, identity issue date/place and contact/address fields.

This strengthens the positive architecture evidence but does not change the compliance boundary: exported XML is not validated against official BHXH schema, no real T-VAN/I-VAN provider ships, and PKCS12 signing does not itself prove CA-trust validity at signing time. Manual exported files and sandbox flows must not be treated as production statutory completion.

## 6. CIT finalization comparison

The claim-level VAT/CIT report is in [ezyerp-vat-cit-tax-declaration-statutory-deep-dive-2026-12-10.md](ezyerp-vat-cit-tax-declaration-statutory-deep-dive-2026-12-10.md). Parent spot-check confirmed decisive bytecode and legal-text facts before integration.

Luật Thuế TNDN 67/2025 Article 19 makes the law effective `2025-10-01` and applicable from **tax year 2025**. Article 10 sets the 20%/15%/17% rate tiers; Nghị định 320 Article 11(4) defines the tier revenue basis as prior-finalized-year sales/service revenue **excluding deductions**, plus financial income and other income, with annualization/special rules. Artifact bytecode instead uses `REDUCED_RATE_FROM_YEAR = 2026` and computes the tier basis from current-period GL net revenue. Both are definite deviations for ordinary established entities.

The generated `03/TNDN` also misrepresents the statutory form layout: `C8` is used to store the selected rate itself even though statutory `C8` is income subject to the other rate and `C8a` is the rate. Runtime output confirms this output-shape misuse: the generated XML contains `<ctC8>15</ctC8>` and `<ctC9>16500000</ctC9>` on a single 110m-revenue fixture. A controlled comparative fixture then showed the tier reacts to current-period revenue magnitude (`110m → 15`; `3.21b → 17`). A decisive fresh-sandbox fixture has now runtime-confirmed the statutory basis deviation: with a posted 2025 sale of `3.5b` and a posted 2026 sale of `100m` in the same database/regime, 03/TNDN 2026 still generated `ctrevenue=100000000`, `ctC8=15`, `ctC9=15000000`; prior-year revenue of 3.5b would require the 17% band under Law 67 Article 10 as implemented by Decree 320 Article 11(4). This proves the tier basis uses current-period revenue while current-period revenue computation itself remains correct. Raw evidence: [declaration-03TNDN-prioryear-test.xml](runtime-evidence-ezyerp-2026-12-10/declaration-03TNDN-prioryear-test.xml), [evidence-cit-prioryear.json](runtime-evidence-ezyerp-2026-12-10/evidence-cit-prioryear.json), and [ezyerp-0.0.4-cit-prioryear-fixture.json](runtime-evidence-ezyerp-2026-12-10/ezyerp-0.0.4-cit-prioryear-fixture.json). Loss carry-forward, non-deductible/income adjustments, exemptions/incentives, real-estate-transfer sections, detailed payment breakdowns, the H/I/M provisional-payment test, and finalization appendices are absent or hard-coded zero. There is no input path for statutory indicators through the declaration UI. The raw file is preserved at [runtime-evidence-ezyerp-2026-12-10/declaration-03TNDN.xml](runtime-evidence-ezyerp-2026-12-10/declaration-03TNDN.xml).

Before annual finalization, the current administration framework is Luật 108/2025 + NĐ252/2026. NĐ252 Article 24 requires quarterly provisional payment, with the four-quarter total not lower than 80% of annual finalized CIT and late-payment interest measured from the day after the Q4 deadline. The artifact has no quarterly CIT form, computation, tracker, threshold monitor, or late-interest exposure workflow. Treat quarterly CIT as an external/manual obligation even if the annual form is used as a draft.

Separately, Luật 09/2026 + NĐ141/2026 create a CIT exemption for eligible Vietnamese-law enterprises/organizations with annual revenue up to 1 billion, using prior-year total revenue with annualization/transition rules. NQ43/2026 + NĐ398/2026 create a different 30% CIT reduction for tax years 2026–2027 for entities with current-year revenue not over 10 billion. These are distinct relief layers with different revenue-year bases. No artifact input, calculation, indicator or appendix workflow was found for either, so even a corrected 15/17 tier calculation would still not be a complete 2026 CIT finalization workflow.

The artifact's strongest tax evidence is narrower but real: deduction-method `01/GTGT` core arithmetic, direct-method `04/GTGT` rate buckets/arithmetic, input-VAT ratio-apportionment mechanics, and monthly/quarterly/annual deadline offset mechanics match the reviewed legal forms at mechanism level. They do not make the workflow filing-ready because adjustment rows, appendices, schema-conformant XML, and production filing channels are absent.

## 7. Tax-period and deadline comparison

For current post-2026-07-01 periods, NĐ252/2026 Article 10 requires:

- monthly filing no later than the 20th of the following month;
- quarterly filing no later than the last day of the first month of the following quarter;
- finalization filing no later than the last day of the third month after the end of the finalization period.

Luật 108/2025 and NĐ252/2026 keep payment deadlines tied to the applicable filing/payment rules, while NĐ252 Article 24 requires quarterly provisional payment by the last day of the first month after the quarter. NĐ252 also carries the next-working-day rule when a deadline falls on a non-working day.

Artifact VAT deduction/direct forms hardcode offset one month, day 20 for monthly periods and end-of-month for quarterly periods; CIT finalization hardcodes offset three months/end-of-month. Their deadline calculations use the period end date, so these hardcoded values align with the current deadline substance for calendar periods. Artifact `toWorkingDate` rolls weekend/holiday deadlines forward, matching the next-working-day principle. These are positive exact matches at mechanism level, with the legal pinpoint now updated from Luật 38/NĐ126/NĐ91 to Luật 108/NĐ252.

The operational gap is default data: the migration creates `ezyerp_tax_period_settings` and `ezyerp_tax_deadline_rules` but ships no seed rows, and the scanned default-data services only cover payroll/insurance data. For the PIT declaration workflow, `calculateDeadline` returns null when no effective rule exists. A default installation therefore cannot determine the statutory PIT period/deadline until an operator manually configures correct rules. This is not itself a wrong legal value, but it is a high-risk incomplete default because missing deadlines are legally significant.

## 8. E-invoice and e-filing reality boundary

The artifact contains integration SPI, persistence, signing support, manual/sandbox providers, XML/Excel exporters, and lifecycle state machines.

Class inventory shows only these e-invoice providers in the free artifact:

- `MANUAL`
- `SANDBOX`

No production Vietnamese e-invoice vendor connector is present in the free artifact. Similarly, e-filing includes manual/sandbox providers plus `NONE`/PKCS12 signers; no production government-gateway implementation is included.

There is an additional exporter limitation. Bytecode shows all tax XML exporters inherit a generic `AdminErpXmlFormExporter` that emits `<Form>` with attributes `code`, `version`, `periodMonth`, `periodType`, `period`, then generic `<Header>`, `<Rows>`, `<Row>`, `<Table>` structures derived from internal key names. That is useful as an internal interchange/debug format, but it is not evidence of tax-authority XML schema conformance for `01/GTGT`, `04/GTGT`, `03/TNDN`, `05/KK-TNCN`, or `05/QTT-TNCN`. Do not upload these files as statutory filings unless separately validated and accepted by the tax authority/e-filing provider.

Form-version framing is now corrected. TT94/2025 did not replace TT80 form numbers for the pre-2026-07-01 historical frame; it amended TT80 forms by adding personal-identification wording/fields. But that historical nuance no longer controls current periods. TT89/2026 Article 99(3)(h/i/k) repeals TT80/2021, TT94/2025 and TT21/2026 from 2026-07-01, and Article 100(1) preserves prior forms only for filings whose tax period is before that date. Therefore runtime output labeled `80/2021/TT-BTC` for post-2026-07-01 periods is a repealed-framework label. The generic XML shape additionally prevents any uploadability claim even before field-level form comparison.

A first artifact comparison remains in [ezyerp-einvoice-statutory-deep-dive-2026-12-10.md](ezyerp-einvoice-statutory-deep-dive-2026-12-10.md), and the parent-reviewed 2025-amendments lane report [ezyerp-einvoice-2025-amendments-statutory-deep-dive-2026-12-10.md](ezyerp-einvoice-2025-amendments-statutory-deep-dive-2026-12-10.md) remains useful **historical** analysis of NĐ123/NĐ70/TT78/TT32. For current post-2026-07-01 use, however, TT91 Article 25(2) expressly repeals TT32/2025, NĐ123/2020 and NĐ70/2025. The controlling frame is now Luật 108/2025 Article 26 + NĐ254/2026 + TT91/2026. The substantive artifact verdicts survive because TT91 reproduces the correction regime in nearly the same structure and NĐ254 adds explicit retention/integrity duties.

The most important corrected legal/artifact comparison is now:

- under TT91 Article 10, wrong issued e-invoices are handled through Mẫu `04/SS-HĐĐT` notification or adjustment/replacement invoices bearing exact original-invoice reference text such as `Điều chỉnh cho hóa đơn...` / `Thay thế cho hóa đơn...`; Article 10(5)(c.4) requires adjustment even when a covered prepayment/real-estate/infrastructure/house-sale transaction is later cancelled or terminated. There is no general statutory “cancel issued invoice” workflow;
- the artifact nevertheless allows any `ISSUED` invoice to be cancelled with only a free-text reason, then clears the invoice number from order/GL records. Parent bytecode confirmed both the validator and `clearInvoiceNumber` behavior. This is a definite deviation, not merely missing functionality;
- because the duplicate-active-invoice guard then permits a fresh invoice for the same order, the workflow can erase the statutory correction chain and create a clean replacement-looking invoice outside the legal adjustment/replacement regime;
- the provider SPI has only issue/check/cancel/download operations. It has no adjustment, replacement, notification, schema-validation or signing operation, and `ErpEInvoiceResultModel` cannot store the tax-authority code (`MCCQT`). Therefore this is not just a missing vendor plugin: the free artifact's integration contract itself is too narrow for statutory compliance;
- seller identity is singular, read from insurance-unit settings at issue time, not branch-specific and not snapshotted into invoice persistence;
- item lines are transient, lack unit/decimal quantity support, and are never persisted; sandbox XML omits the line-item list, per-rate schedule, signature component, tax-authority-code component and statutory envelope;
- manual upload/download treats invoice files as opaque bytes with no XML validation, and no file is strictly required for manual invoices;
- no issuance-timing engine, sent/transmission state, next-working-day evidence, summary-table transfer, cash-register/retail aggregation, multiple-invoice correction bảng kê (`01/BK-ĐCTT`), correction-method consistency control, per-occurrence coded-invoice adjustment/replacement request (`06/ĐN-PSĐT`), or lawful invoice reproducibility/retention controls are present;
- NĐ254 Article 5(1)(a) requires invoices/documents to be stored with safety, confidentiality, integrity and completeness, `không bị thay đổi, sai lệch trong suốt thời gian lưu trữ`; runtime overwrite/wipe of statutory invoice references is therefore not just poor UX but a direct retention-integrity risk. NĐ254's invoice-number rule also requires invoice numbers to be increasing/used once, which makes the runtime duplicate-number acceptance independently serious.

Runtime rehearsal now confirms the operational consequence. Cancelling an ISSUED manual invoice succeeded; a second invoice for the same posted GL document was then accepted, and it was manually issued using the identical form symbol/serial/invoice number/lookup code. Bogus non-schema XML and random binary content were both accepted as invoice files. Adjustment/replacement/notification probe endpoints returned genuine 404s. These results confirm the correction-regime deviation and add runtime evidence of duplicate-number and upload-validation gaps. One nuance must be preserved: the cancelled invoice row itself retained its form/serial/number/lookup/document references. However the GL-side clearing concern is now runtime-confirmed in a reconstructed fixture: SQL before cancel showed the posted document tax row with populated `invoice_form`, `invoice_serial`, `invoice_no` and `invoice_date`; after cancel the same ACTIVE tax row had those fields blank/`NULL`. Raw evidence is preserved at [runtime-evidence-ezyerp-2026-12-10/sql-before-cancel.txt](runtime-evidence-ezyerp-2026-12-10/sql-before-cancel.txt) and [runtime-evidence-ezyerp-2026-12-10/sql-after-cancel.txt](runtime-evidence-ezyerp-2026-12-10/sql-after-cancel.txt). A three-stage reconstruction additionally runtime-confirmed the full lifecycle: operator-entered `C26TEE/0000111` values existed before issuance, manual issuance with `C26TFF/0000222` overwrote them on the same tax row, and cancellation then blanked the row. See [sql-stage1-pre-issuance.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage1-pre-issuance.txt), [sql-stage2-post-issuance.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage2-post-issuance.txt), [sql-stage3-post-cancel.txt](runtime-evidence-ezyerp-2026-12-10/sql-stage3-post-cancel.txt), and [threestage-issue-evidence.json](runtime-evidence-ezyerp-2026-12-10/threestage-issue-evidence.json). Bytecode corroborates the mechanism: issuance unconditionally calls `saveInvoiceNumber` against VAT tax rows and cancellation calls `clearInvoiceNumber`. This is silent destruction/replacement of statutory invoice-reference data on the accounting document itself, not merely cancellation of a separate e-invoice record.

Positive but limited controls remain: deletion is restricted to `PENDING/FAILED` rows, duplicate active invoices are guarded while the prior invoice remains active, lookup codes can be stored, and item-name/product-code/unit-price/discount/per-line tax data exist transiently at model level. These do not cure the statutory correction, transmission, schema, retention or SPI defects.

Implication: EzyERP can orchestrate documents and integrations, but production statutory issuance/submission requires either manual external handling or a separate connector not evidenced in this artifact. Even manual use of generated XML is unproven because the XML structure is generic, not a verified authority schema.

## 9. GL posting integrity and audit controls

### 9.1 Positive controls verified in bytecode and partially runtime-confirmed

- Posting executes in a transaction.
- Main/counterpart documents are locked and must be DRAFT when posting together.
- Empty documents are rejected.
- Exchange rates must be positive; original/tax amounts cannot be negative.
- Leaf/active account validation applies to debit/credit/tax accounts; isolated runtime rehearsal confirmed a non-leaf posting is rejected `notLeaf`.
- Locked-period validation rejects posting/unposting at or before the branch lock date; isolated runtime rehearsal confirmed posting into a locked period returns `{"postingDate":"locked"}`.
- Every non-zero line creates balanced debit/credit entries.
- Detail dimensions are copied into entries.
- Period balances update in the same posting transaction.
- POSTED documents cannot be deleted or directly updated as drafts.
- Negative-cash/debt-limit checks are cumulative but warning-only.

### 9.2 Accounting-book forms — strongest statutory area, but still conditional

TT99 Article 12 is important precisely because it prevents an overclaim. The Appendix III book forms are reference forms. An enterprise may design or modify book forms to fit its operations if the modified forms still comply with Luật Kế toán, reflect assets/capital fully, promptly, truthfully, transparently and in a checkable/controllable/reconcilable way, and if the enterprise issues internal accounting rules or equivalent documents explaining the modification. Only an enterprise that does not customize forms must apply Appendix III as-is.

A parent-reviewed column-level lane report is in [ezyerp-accounting-books-column-statutory-deep-dive-2026-12-10.md](ezyerp-accounting-books-column-statutory-deep-dive-2026-12-10.md). It strengthens the positive evidence materially: the artifact has a generalized book engine deriving the journal, cash/bank books, account ledger, trial balance, stock books, debt books and object summaries from the same posted ledger. Parent spot-check confirmed the journal/account-ledger columns. The account ledger includes dual debit/credit running balances; the trial balance includes an internal-elimination option; stock cards carry quantity and value; debt reconciliation has a printable bilateral minute; and journal export is re-importable for audit extraction.

This does not prove statutory correctness. The journal still lacks the reference-form posting-flag column; chronological ordering semantics, fixed-asset detail rendering and invoice-book column-level fidelity remain insufficient evidence; and “one ledger source” is only structural reconciliation evidence, not proof that filters/rendering are correct. The correct classification is conditional positive: these books can be part of a lawful customized electronic-book system only if the enterprise formally documents the customized forms and demonstrates completeness/auditability/reconciliation. Absent that internal-rule evidence, they are not proof of TT99 book-form conformity.

### 9.3 Accounting-voucher mandatory content — conditional positive evidence

Luật Kế toán 88/2015 Article 16 requires every accounting voucher to contain: voucher name/number; creation date; issuer name/address; receiver name/address; economic content; quantity/unit price/amount in figures; total collection/payment amount in figures and words; and signatures/full names of the preparer, approver and related persons. Article 17 requires electronic vouchers to contain the Article 16 content and to preserve confidentiality/data integrity in use and storage. Article 18 repeats that every economic transaction must be documented once, clearly, fully, promptly and accurately.

The artifact's printable GL receipt/payment/voucher template is stronger than a bare database row suggests. It prints branch name/address/tax code, document number/date, partner/contact name/address, description/reason, debit/credit accounts, amount in figures, amount in words, attachment count, and physical signature blocks for preparer, chief accountant, director, payer/receiver and cashier. Branch metadata includes preparer/chief-accountant/director names. This is conditional positive evidence for a print-then-sign paper-voucher workflow.

The compliance boundary remains operational, not automatic:

- the artifact does not visibly enforce that branch/partner/contact/signature metadata is complete before printing;
- a database row or unprinted HTML view is not itself evidence of a signed statutory voucher;
- if the enterprise treats the GL document as an electronic voucher rather than printing and signing it, Article 17 integrity/confidentiality/original-record requirements must be assessed separately;
- unpost/edit after print can make the electronic record diverge from the signed paper voucher, which makes the audit-trail deviation in the next section operationally severe.

Positive but limited control: deterministic `source_key` plus `source_version` supports “only once for each source transaction” for generated documents, but manual users can still create duplicate vouchers because uniqueness is per branch/type/document number rather than a semantic transaction fingerprint.

### 9.4 Lifecycle audit exists, but the posted-content/delete chain remains a definite statutory deviation

The voucher/audit lane adds an important positive correction: `ezyerp_gl_document_histories` is real and lifecycle actions are audited. Parent bytecode confirmed CREATE/UPDATE history in the document controller and POST/UNPOST history in the posting service, with actor type/id and timestamps. This is meaningful action/actor audit evidence.

It is not full statutory content preservation. Parent direct inspection shows the CREATE/UPDATE snapshot contains only `documentNo`, `postingDate`, and `totalAmountOc`; POST/UNPOST snapshots contain only `fromStatus`, `toStatus`, `postingDate`, `totalAmountOc`, and `totalAmount`. Neither path stores line accounts, quantities, taxes, partner details, descriptions, ledger entries, or full before/after content.

The delete chain is now runtime-confirmed rather than merely bytecode-inferred. Direct deletion of a document still POSTED is blocked, but unposting reverses balances, deletes entry rows, resets the document to DRAFT, and `deleteUnpostedDocument` then permits deletion. In the isolated sandbox rehearsal, a formerly POSTED manual voucher was unposted and then deleted with HTTP 204; its document row disappeared, `ezyerp_gl_entries` retained zero rows for it, and orphan history rows contained only document number/date/total fields. A once-posted voucher can therefore be erased end-to-end, and surviving history cannot reconstruct the deleted posted accounting content. The full lane evidence report is [ezyerp-runtime-legal-fixture-rehearsal-2026-12-10.md](ezyerp-runtime-legal-fixture-rehearsal-2026-12-10.md).

TT99 Article 28 requires accounting software to preserve correction traces of contents already recorded in chronological order and to support warning/prevention of intentional alteration. This shallow action audit plus unpost/edit/delete path does not satisfy that requirement inside the artifact itself. The correct classification remains **definite deviation unless the enterprise layers on separate immutable audit evidence and/or absolutely forbids unpost/delete correction flows in production**. The lane's positive evidence changes the mechanism assessment, not the statutory bottom line.

### 9.4a Treasury, settlement and debt evidence — strong allocation mechanics with advance-control gaps

A parent-reviewed treasury lane report is in [ezyerp-treasury-debt-statutory-deep-dive-2026-12-10.md](ezyerp-treasury-debt-statutory-deep-dive-2026-12-10.md). It adds significant positive evidence: the artifact has cash/bank receipt/payment/transfer, customer-receipt, supplier-payment and cash-count document families; `ezyerp_gl_document_offsets` supports many-to-many invoice/payment allocation with per-allocation original/base amounts and exchange differences; bank-statement import/matching exists; and debt aging/reconciliation/overdue books are present. Parent direct DDL inspection confirmed the offset table structure.

This is one of the stronger artifact areas, especially for partial settlement and foreign-currency settlement differences. Runtime rehearsal confirms the core allocation mechanics: an 8m receipt allocated against a 20m credit sale reduced the sale remainder exactly to 12m, the payment was fully consumed, and a second allocation of the consumed payment was rejected. The main gaps are operational/statutory support rather than basic architecture: negative cash/bank balances are warning-only rather than blocked (runtime-confirmed); allocation deletion is a hard delete with no allocation history/audit trace even though it fully reverts the candidate balances; foreign-currency allocation/FX-difference settlement remains unverified; there is no employee-advance subsystem for TK141 advance issue/settlement/refund lifecycle; bank-statement matching quality and internal-reconciliation depth remain unverified; and all treasury documents inherit the shallow-audit/unpost/delete lifecycle risks described above.

### 9.5 GL→accounting-voucher integration is live but incomplete and loss-prone

After GL posting commits, the posting service fires `ErpGlDocumentPostedEvent`; handler exceptions are caught and logged as warnings. A posted receipt/payment can therefore remain POSTED even when the accounting-voucher side effect fails.

Isolated runtime rehearsal adds important positive and negative evidence. Posting a GL bank receipt auto-created an `accounting_vouchers` row of type `RECEIPT`, status `APPROVED`, with cross-links in both directions. Unposting did not delete that voucher; it transitioned it to `REVOKE_APPROVAL` with an audit note. That is healthier lifecycle evidence than the GL-side physical-entry deletion. However, `accounting_ledger_entries` stayed at zero throughout. This is consistent with direct bytecode evidence that the ledger-entry appender processes only `GENERAL_PAYMENT`, `SUMMARY_RECEIPT` and `CONSOLIDATED_DEBIT`, not `RECEIPT`; runtime therefore confirms a real reconciliation/coverage gap between EzyERP GL receipts and the accounting plugin's own ledger.

The voucher handler uses only the GL document's stored `avoucherId` to find an existing voucher. `accounting_vouchers` has ordinary indexes but no visible uniqueness guard on source/reference identity. If creation succeeds but linking fails, no retry/outbox is visible; if refired/regenerated before repair, duplicates are possible. If creation fails, no automatic compensating action exists. The runtime smoke did not fault-inject creation/link failure, so duplicate/divergence behavior remains unresolved.

The settings/UI include `ezyerp_gl_post_manual_avouchers`, and runtime rehearsal confirms the setting can be persisted. However the reverse direction is now runtime-refuted: creating, approving and revoking manual accounting vouchers changed zero rows in `ezyerp_gl_documents` and `ezyerp_gl_entries` both with the setting unset and enabled. Bytecode corroboration shows the setting is write-only plumbing referenced only by settings controllers/request/service, with no consumer class, reverse appender, service logic, scheduler or category-mapping implementation. Treat manual-voucher reverse posting as absent despite the live UI checkbox and guide text.

## 10. Source generation and closing robustness

Commerce-to-GL generation is sophisticated: deterministic source keys/versions, striped locks, recursive regeneration, role-based account resolution, separate sales/receipt/refund/return documents, tax rows, invoice metadata, and skipping unchanged POSTED sources.

Operational atomicity is weak:

- per-document generation/cancellation exceptions can be caught and logged as warnings;
- regeneration releases/unposts existing generated documents, deletes lines/taxes, recreates them, then posts them;
- no transaction boundary around the whole release-delete-recreate-repost sequence is visible;
- closing steps use the same regeneration path;
- a mid-sequence failure can leave partial or DRAFT states even though the triggering commerce operation appears successful.

Period closing includes inventory costing, depreciation, allocation, FX revaluation, VAT deduction, P&L transfer, year-end transfer, head-office profit transfer and lock. The lock step has no built-in prerequisite validator and can run before earlier steps complete.

## 11. Required operational position

Until runtime and expert review say otherwise:

1. Treat all generated tax declarations and financial statements as drafts, never filing-ready output. For post-2026-07-01 periods compare against Luật108/NĐ252/TT89/TT90 and TT91/NĐ254, not repealed TT80/TT32 frames.
2. Correct the current vãng lai threshold to `5,000,000₫/lần` before post-2026-07-01 payroll; do **not** change regional-wage dates — artifact and Nghị định 293 both use `2026-01-01`. Do not rewrite Jan–Jun 2026 historical withholding without payroll-specific legal review because NĐ253 Article 70(2) preserves transitional filings.
3. Do not use artifact TT99 B01/B02/B03 output as statutory TT99 financial statements; do not use TT133 B03 output as statutory cash-flow output; externally classify cash equivalents and reconcile TT133 mã23/TT99 mã24 loan-interest plus disposal/investment cash-flow lines before relying even on TT133 B01/B02 drafts.
4. Do not use generated CIT rate/tax without an accountant validating prior-year revenue, entity exceptions, adjustment fields, the Luật09/NĐ141 ≤1b exemption and the separate NQ43/NĐ398 30% reduction.
5. Validate payroll insurance salary floors externally and configure contract/participation eligibility deliberately.
6. Do not claim built-in production e-invoice/e-filing compliance; identify the external provider/process first. Never use artifact cancel-issued-invoice as a legal correction under TT91/NĐ254.
7. Prohibit or tightly control GL unposting until audit-trail acceptability is decided.
8. Run closing steps in order, verify counts/entries after each step, and lock only after prerequisites complete.
9. Reconcile GL receipt/payment documents to accounting vouchers after posting/regeneration; reverse manual-voucher→GL integration is absent even when its setting is enabled.
10. Maintain an independent legal-parameter change log because default seeding is install-time-only.

## 12. Immediate verification backlog

1. Runtime fixture: payments at 1.999m, 2m, 4.999m, 5m for vãng lai; verify per-payment behavior after manual correction, not merely monthly aggregates.
2. Runtime fixture: employee insurance salary below/at/above reference level and unemployment cap by region.
3. Runtime fixture: social-insurance 14-day unpaid cases with/without agreement and first-month sickness case.
4. Runtime report fixture: compare B01/B02 before/after closing and against exact TT99 template structure.
5. Runtime fault injection: fail voucher creation/linking after GL commit; inspect divergence/duplicates/repair. Runtime smoke already confirmed normal-path voucher creation/revocation and the empty accounting-ledger gap, but not failure behavior.
6. Runtime allocation fixture: verify foreign-currency settlement, exchange-difference posting and audit/remediation behavior; partial VND allocation and over-allocation protection are already runtime-confirmed, while allocation deletion is a hard unaudited delete.
7. Runtime migration/statutory-validation fixture: verify whether conversions preserve detail after documented operator configuration, whether Article 29 mappings can be externally validated, and whether source-system tie-out can be evidenced. The manual detail-rule escape path is runtime-proven but unguided; reverse manual-voucher→GL integration is runtime-confirmed absent.
8. Runtime revenue fixture: prepaid/multi-period service/order pipeline behavior, default trigger and account-3387 use.
9. Runtime XML validation against current TT89 tax-authority schemas or an accountant-approved validation process.
10. Direct legal-text completion: extract official TT89 appendix attachments/rows, QĐ2551 exact correction line-diff, NĐ398 full text, NĐ181 full text, TT87 details, TT147/TT28 deltas, exact TT133 official scan verification, NĐ44 occupational-accident pinpoint, and run deterministic six-gate legal QC once the missing engine runtime is available.
11. Accountant/legal review of TT99 Article 11 internal-rule requirements, TT133/TT58 detailed accounting treatment, unpost/reversal policy, PIT transition treatment, and declaration fields.
