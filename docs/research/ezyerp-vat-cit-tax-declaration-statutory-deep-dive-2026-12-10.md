# EzyERP 0.0.4 — Statutory Deep-Dive: Vietnamese VAT / CIT / Tax Declaration Mechanics

> **Framework correction note (2026-12-10 second statutory round).** This lane remains useful for artifact mechanics, but its TT80/TT94/NĐ126-era legal framing is historical for post-2026-07-01 periods. The controlling current tax-administration/filing frame is Luật 108/2025 + NĐ252/2026 + TT89/2026 + TT90/2026; see [vn-statutory-effectiveness-inventory-2026-12-10.md](vn-statutory-effectiveness-inventory-2026-12-10.md) and the corrected synthesis in [ezyerp-vn-accounting-deep-dive-2026-12-10.md](ezyerp-vn-accounting-deep-dive-2026-12-10.md).

**Status: DONE_WITH_CONCERNS** — the artifact implements a real but partial VAT/CIT declaration engine; multiple **definite deviations** and **capability gaps** against 2025–2026 Vietnamese law make its outputs non-filing-ready in their current form.

## 0. Scope, method, artifact identity

Artifact-only analysis (no production runtime, no destructive testing), exactly as assigned. Artifact bytecode was decompiled with CFR; SQL DDL, Thymeleaf templates and resource bundles were read directly. Legal texts were taken from original official sources (vanban.chinhphu.vn / congbao.chinhphu.vn PDFs, with embedded-text extraction where possible and Vietnamese OCR for scanned texts; OCR of the scanned vanban PDFs was partially degraded, so where OCR quality was insufficient the official Công báo text-PDFs or official chinhphu.vn full-text pages were used instead — each citation below names its source).

**Artifact under test**

| Fact | Value |
|---|---|
| Download URL | `https://ezyplatform.com/api/v1/released-projects/ezyerp/0.0.4/download?platformVersion=1.6.3` |
| SHA256 | `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` |
| Layout | `ezyerp/admin/plugins/ezyerp` + `ezyerp/web/plugins/ezyerp`; 479 ZIP entries, 23 jars, 29 SQL files, 304 templates |
| module.properties | version `0.0.4`, type `admin-plugin` / `web-plugin`, dependencies `ecommerce, accounting, ezyarticle, ezycrm` (+`ezylogin, ezymail` web) |
| Key jars | `ezyerp-sdk-0.0.4.jar` sha256 `470fe1f8…e6d7a`, `ezyerp-admin-plugin-0.0.4.jar` sha256 `72c44bbe…c92b40` |

**Legal baseline (original sources)** — VAT Law 48/2024/QH15 (eff. 2025-07-01; Công báo 1527+1528, text-PDF verified) and consolidated 12/VBHN-VPQH; NĐ181/2025/NĐ-CP as amended by NĐ359/2025 and NĐ144/2026 (eff. 2026-06-20); NQ204/2025/QH15; NĐ174/2025/NĐ-CP (Công báo 895+896 text-PDF verified line-by-line); Luật Quản lý thuế 38/2019/QH14; NĐ126/2020/NĐ-CP amended by NĐ91/2022 and NĐ373/2025 (eff. 2026-02-14); TT80/2021/TT-BTC as amended by TT40/2025 and TT94/2025 (consolidated 14/VBHN-BTC, scanned); TT89/2026/TT-BTC + NĐ252/2026/NĐ-CP (eff. 2026-07-01, scanned, OCR); CIT Law 67/2025/QH15 (eff. 2025-10-01, **applies from tax year 2025**) + NĐ320/2025/NĐ-CP + TT20/2026; NĐ123/2020 + NĐ70/2025 + TT78/2021 + TT32/2025 on e-invoices.


**Parent spot-check note.** Before integration, parent review directly confirmed decisive bytecode facts that (i) `01/GTGT` adjustment indicators 37/38/39a/40b/42 are emitted as `BigDecimal.ZERO` in the deduction-method form implementation, (ii) `03/TNDN` contains `REDUCED_RATE_FROM_YEAR = 2026`, uses `C8` in the rate-selection output path, and emits the 3b/50b/15/17/20 constants, and (iii) official OCR text confirms Luật Thuế TNDN 67/2025 applies from tax year 2025 and Nghị định 320 Article 11(4) defines the tier revenue basis from the immediately preceding finalized year, gross of deductions. These checks support, but do not independently re-prove every row of, the classifications below.

---

## 1. What the artifact actually implements (evidence)

**Form registry** — `ErpFormCodes` (sdk jar): exactly three GL tax declaration forms exist: `01/GTGT` (VAT deduction), `04/GTGT` (VAT direct), `03/TNDN` (CIT finalization). Every form and every XML/Excel exporter hard-codes `getFormVersion() = "80/2021/TT-BTC"` (`ErpGlTaxForm` default; `AdminErpGlVatDeductionXmlFormExporter`, `AdminErpGlVatDirectXmlFormExporter`, `AdminErpGlCitFinalizationXmlFormExporter`, `AdminErpGlTaxExcelFormExporter`).

**DDL** — `resources/scripts/tax.sql` creates only 7 generic tables (`ezyerp_tax_period_settings`, `ezyerp_tax_deadline_rules`, `ezyerp_tax_declarations`, `ezyerp_tax_withholding_certificates`, `ezyerp_tax_finalizations`, `ezyerp_tax_finalization_items`, `ezyerp_tax_finalization_authorizations`). `ezyerp_tax_declarations` has only generic columns (`form_code`, `form_version`, `branch_id`, `period_type`, `period_value`, `declaration_no`, `data mediumtext` JSON payload…). There are **no** relational columns, tables or appendices for: VAT allocation appendices, reduced-VAT listing, CIT adjustments/losses/incentives. `general-ledger.sql` adds `ezyerp_gl_document_taxes` (per-line `tax_type`, `tax_rate_id`, `taxable_amount`, `tax_amount`, `invoice_form/serial/no/date`, `seller_buyer_name/tax_code`, `purchase_group`, `declared_period`) and `ezyerp_gl_branches` (`head_office`, `tax_code`, `address`, `separate_vat_declaration` — single free-text address, no province/ward structure).

**Calculation engine** — `AdminErpGlTaxDeclarationCalculationService`: pulls posted GL document taxes for the period (plus undeclared taxes invoiced in-period), classifies each row sales/purchase by output-account mapping (fallback: document type prefix `SALES`), negates amounts for SALES_RETURN/SALES_DISCOUNT/PURCHASE_RETURN/PURCHASE_DISCOUNT, and delegates per-form math to `AdminErpGlVatDeductionTaxForm` / `AdminErpGlVatDirectTaxForm` / `AdminErpGlCitFinalizationTaxForm`. Multi-branch: a head-office declaration silently consolidates all branches not flagged `separate_vat_declaration` (`getVatDeclarationBranchIds`).

**UI** — `templates/ezyerp/accounting/gl-tax-declarations/`: fields editable on a declaration are exactly `formCode, branchId, periodType, periodValue, formVersion, notes`. Actions: recalculate, confirm, export (Excel/XML/PDF), mark-submitted, supplement, delete. **There is no UI to enter or override any statutory indicator** — all indicator values come only from the hard-coded calculation.

**Export** — `AdminErpXmlFormExporter` builds a custom generic XML: root `<Form code=… version=…>`, child `<Header>`, `<Rows>`, `<Tables>`; element names are the artifact's internal keys with non-alphanumerics replaced by `_`. Indicators are emitted as `<ct22>…` style elements keyed by internal codes. This is **not** the tax authority schema (`HSoThueDTu` / `xmlns="http://kekhaithue.gdt.gov.vn/TKhaiThue"` with `<HSoKhaiThue><TTinChung>…`).

**E-filing** — routes exist (`/tax-declarations/{id}/e-filings`, `/tax-e-filings/{id}/check-result` etc.), channels `T_VAN`/`I_VAN` are declared, documents are signed (XMLDSig, PKCS12) before submission — but the only two provider implementations in the artifact are `AdminErpManualEFilingProvider` (immediately returns `SUBMITTED` without any external transmission) and `AdminErpSandboxEFilingProvider` (self-contained simulation). **No HTTP client, endpoint, or vendor adapter (T-VAN/invoice vendor) exists anywhere in the bytecode.**

**E-invoice** — `ErpEInvoiceModel` carries buyer name/tax code/address/email, amounts, form symbol/serial/invoice no; `ErpEInvoiceItemModel` carries only `productId, productCode, name, quantity, unitPrice, discountAmount, taxPercent, taxAmount, amount` — **no unit-of-measure field, no note/reduction fields**. Only `AdminErpManualEInvoiceProvider` and `AdminErpSandboxEInvoiceProvider` ship. `AdminErpEInvoiceControllerService` copies product name + `taxPercent` + `taxAmount` verbatim into items; nothing appends or validates NĐ174 reduction wording.

---

## 2. Form 01/GTGT (VAT, deduction method) — field-level comparison

Legal reference: Mẫu 01/GTGT, Phụ lục II TT80/2021 (as amended by TT40/2025 — administrative-division labels only — and TT94/2025 — personal-identifier additions only); computation rules in VAT Law 48/2024 + NĐ181/2025.

| Row | Statutory requirement (TT80 consolidated) | EzyERP 0.0.4 implementation (`AdminErpGlVatDeductionTaxForm`) | Classification |
|---|---|---|---|
| [21] no activity in period | Checkbox "Không phát sinh hoạt động mua, bán trong kỳ"; taxpayer must not fill zeros | **Absent** — indicator list starts at [22]; no such flag anywhere | **Definite capability gap** |
| [22] carry-forward | `=` [43] of **the immediately preceding period's** declaration | `previousData.getCarryForward()` of latest CONFIRMED/SUBMITTED declaration before period start | Exact match in mechanism, with a deviation risk: no contiguity check, and no distinction between original vs supplementary prior declaration (see rows 37/38) — **insufficient evidence/definite deviation in supplementary interaction** |
| [23]/[24] purchases | All purchase value/VAT in period | Sum over all purchase-side GL tax rows | **Exact match** (given correctly posted source documents) |
| [25] deductible input VAT | Per VAT Law art. 14/NĐ181 art. 23: separately-accounted deductible input VAT; unallocatable input VAT apportioned by ratio of taxable revenue to total revenue **of the period** (post-NĐ144/2026 text) | Shared-group input VAT × (taxable revenue ÷ total revenue) of the period, HALF_UP rounding; dedicated-non-taxable excluded; everything else fully deducted | **Exact match** for the ratio mechanism itself; **definite deviation** in inputs: a blank `purchase_group` (the UI's default, allowed by the validator) is treated as *fully deductible* instead of requiring classification; ratio numerator/denominator do not implement the special revenue rules of NĐ181 art. 23(2)(a) (gold/securities/insurance/credit-institution specifics) — **definite capability gap** for those sectors |
| [26] non-taxable sales | revenue of non-VAT goods | Sum of sales rows with rate kind `NOT_SUBJECT` | Exact match (mechanism) |
| [27]=[29]+[30]+[32]+[32a], [28]=[31]+[33] | TT80 formula | Same formula implemented | **Exact match** |
| [29]/[30]/[31] 0% and 5% | rows for 0% and 5% sales | 0% by kind `PERCENT` rate `=0`; 5% by rate `=5` | Exact match |
| [32]/[33] 10% (incl. reduced 8% during 2025–2026) | Official TT80 row caption: "chịu thuế suất 10%" | Caption in resource bundle is non-statutory: *"[32] Hàng hoá, dịch vụ bán ra chịu thuế suất trên 5% (8%, 10%)"*; computation groups **all** rates >5% into [32] | Computation: exact match in substance for 8%+10% grouping; caption: **definite deviation** from the TT80 form text; more importantly no per-rate breakdown is kept, so the reduced-VAT portion cannot be reported (see §4) |
| [32a] not-required-to-declare sales | Art. 5 VAT Law cases | Sum of `NOT_DECLARED` sales | Exact match (mechanism) |
| [34]/[35] totals | [34]=[26]+[27]; [35]=[28] | Same | **Exact match** |
| [36] VAT payable | [35]−([24] adj. per [25] logic) i.e. output − deductible input | Same algebra | **Exact match** |
| **[37], [38]** adjustments of prior-period carry-forward | **User-entered**: deltas from supplementary declarations (KHBS) of earlier periods | **Hard-coded `BigDecimal.ZERO`**; no input path in UI or API | **Definite capability gap** — any business filing a correction that changes carry-forward VAT cannot represent it |
| **[39a]** VAT handed over in period (bàn giao) | User-entered (merger/division/hand-over cases) | Hard-coded zero | **Definite capability gap** |
| [40a]=[36]−[22]+[37]−[38]−[39a] if ≥0; [40b]≤[40a]; [40]=[40a]−[40b] | TT80 formula | Same algebra implemented | **Exact match** (algebra) |
| **[40b]** investment-project VAT offset | User-entered offset of investment-project input VAT against operating VAT | Hard-coded zero; no investment-project concept in artifact | **Definite capability gap** |
| [41] credit balance | negative part of the same balance | Same algebra | Exact match |
| **[42]** refund requested | User-entered (≤ [41]); triggers VAT refund dossier | Hard-coded zero; no refund workflow | **Definite capability gap** |
| [43]=[41]−[42] | carry-forward | Same algebra (but since [42]=0 always, [43]=[41] always) | Exact match of formula; effectively correct only because refund is unsupported |
| Header [01]–[20] | period, first/supplementary, taxpayer, tax agent, dependent-unit/location fields incl. TT40/2025 "Xã/phường/đặc khu" structure | Only generic internal keys (`taxpayerName`, `taxpayerTaxCode`, `taxpayerAddress` single free-text, phone); no tax-agent fields, no dependent-unit fields, no structured administrative division, no first/supplementary indicator in the exported data (declaration_no exists in DDL only) | **Definite capability gap** |
| Phụ lục (appendices) | 01-2/GTGT (hydropower allocation), 01-3/GTGT (electronic lottery allocation), 01-6/GTGT (general allocation), 05/GTGT (construction/real-estate transfer outside head-office province) — required when applicable per TT80 art. 13 | **Nothing** — no tables, classes, or strings for any appendix; head-office declarations silently merge branches into one computation | **Definite capability gap** — legally decisive for multi-province businesses |
| Phụ lục giảm thuế (Mẫu 01 PL III NĐ174) | Must accompany the VAT return whenever reduced-rate goods are sold/purchased, 2025-07-01 → 2026-12-31 | Absent entirely (see §4) | **Definite capability gap** |

Supplementary declarations: the UI exposes "supplement" and increments `declaration_no`, but since rows 37/38 cannot be populated and there is no KHBS workspace computing deltas against the originally filed values, the supplementary flow cannot follow TT80/NĐ126 art. 7 mechanics. **Definite capability gap.**

Deadlines: monthly → 20th of following month; quarterly → last day of first month of following quarter, with weekend/holiday shift to next working day. Matches Luật QLT 38/2019 + NĐ126 art. 44 / NĐ252/2026 art. 10 (deadlines unchanged in 2026). **Exact match** — with the caveat that the holiday calendar is a manually maintained `ezyerp` holiday table (completeness unverifiable from the artifact: **insufficient evidence**).

## 3. Form 04/GTGT (VAT, direct method on revenue)

Legal reference: VAT Law 48/2024 art. 12(2): rates **1%** distribution/goods, **5%** services & construction without materials, **3%** production/transport/goods-attached services & construction with materials, **2%** other business; revenue = total amount on sales invoices incl. surcharges. Form: Mẫu 04/GTGT TT80 (+TT40/2025 label amendments).

| Row | Statutory | Implementation (`AdminErpGlVatDirectTaxForm`) | Classification |
|---|---|---|---|
| Rate buckets [22]/[24]/[26]/[28] | 1% / 5% / 3% / 2% on revenue | `RATE_1/3/5` constants; invoices grouped by tax-rate kind `DIRECT` and matched rate; "other" bucket for 2% and other rates | **Exact match** for the four statutory rate groups |
| [21] non-taxable revenue | yes | Sum of `NOT_SUBJECT` sales | Exact match (mechanism); whether 0%-rated or non-declared revenue must also appear here is **insufficient evidence** |
| [23]/[25]/[27]/[29] tax per bucket | revenue × rate | Same multiplication | Exact match |
| [30]=Σ revenue buckets; [31]=Σ tax buckets | yes | Same | Exact match |
| **[32] adjustment decrease** | User-entered adjustment | Hard-coded zero, no input path | **Definite capability gap** |
| [33]=[31]−[32] | yes | Same algebra | Exact match |
| Revenue basis | Revenue is **total money on the sales invoice incl. surcharges** (art. 12(2)(c)) | Uses GL `taxable_amount` — semantically the pre-VAT taxable base in the artifact's deduction-method postings | **Insufficient evidence / likely deviation**: if `taxable_amount` is net-of-VAT, direct-method tax is understated; the artifact never documents or enforces invoice-total semantics for DIRECT rates |
| Period types | month / quarter / **per occurrence** | Only `MONTH`, `QUARTER` | **Definite capability gap** (no per-occurrence declarations) |
| Section B (thu hộ collections for state agencies), header [01]–[11] incl. TT40/2025 division labels | required when applicable | Absent — no fields, no checkbox | **Definite capability gap** |
| 20%-rate-ratio reduction for direct-method sellers under NQ204/NĐ174 | Sell-side invoice must show pre-reduction amounts and the note *"đã giảm… tương ứng 20% mức tỷ lệ % để tính thuế GTGT theo Nghị quyết số 204/2025/QH15"*, and the reduced amount must flow into the return | No reduction concept anywhere; no note field on invoice items; no 20%-of-rate computation | **Definite capability gap** |

## 4. Reduced VAT 2025–2026 (NQ204/2025/QH15 + NĐ174/2025/NĐ-CP)

Verified against the official Công báo text of NĐ174 (exact quotes): the reduction applies 2025-07-01 → 2026-12-31 to 10%-rated goods/services except the exclusion catalogues (Phụ lục I: telecoms, finance/banking/securities/insurance, real estate, metal & mineral products except coal; Phụ lục II: excise-taxable goods except petrol). Deduction-method sellers must write **"8%"** in the tax-rate line and state tax and total payment (NĐ174 art. 1(3)(a)); direct-method sellers must show pre-reduction amounts in the "Thành tiền" column and write the exact note **"đã giảm… (số tiền) tương ứng 20% mức tỷ lệ % để tính thuế giá trị gia tăng theo Nghị quyết số 204/2025/QH15"** (art. 1(3)(b)); all businesses must file **Mẫu số 01 Phụ lục III** with the VAT return (art. 1(6)) with fields [05]/[06] (8%-rated purchases), [07]/[08] (sales with statutory rate vs reduced rate columns (4), (5)=(4)×80%, (6)=(3)×[(4)−(5)]) and [09]=[08]−[06].

Artifact findings:

- **Zero occurrences** of `204`, `174/2025`, `giảm thuế` or any reduction logic in the entire bytecode/resources (grep-verified across both decompiled jars and all templates).
- Mẫu 01 appendix: **not implemented** — no table, no item-level capture (invoice listing tables in the export are per-invoice, not per-product; the appendix requires per-product rows). **Definite capability gap.**
- Invoice wording: `ErpEInvoiceItemModel` has no note field and no reduction fields; nothing appends the statutory sentence. The deduction-method case (write 8%) is *representable* only if a user manually configures an 8% tax rate — there is no eligibility catalogue, no validation against the Phụ lục I/II exclusions, no effective-date windowing. **Definite capability gap** (compliance depends entirely on manual configuration with zero guardrails).
- Direct-method case: even manual workarounds cannot produce the required invoice note or the pre-reduction "Thành tiền" column semantics. **Definite capability gap.**

## 5. Form 03/TNDN (annual CIT finalization) + quarterly provisional CIT

Legal reference: CIT Law 67/2025/QH15 art. 10 (rates 20% / 15% ≤ 3 tỷ / 17% ≤ 50 tỷ, revenue basis = **total revenue of the immediately preceding tax period**), effective 2025-10-01 **and applicable from the 2025 tax year** (art. 19); NĐ320/2025 art. 11(4): revenue basis = sales/service revenue **excluding deductions** + financial income + other income per the prior-year finalization business-results appendix, annualized for short periods, **excluding** subsidiaries/related parties whose parent doesn't qualify; NĐ126/2020 art. 8a as amended by NĐ91/2022: total provisional CIT of 4 quarters must be ≥ 80% of the finalized annual liability, else late-payment interest accrues on the shortfall from the day after the Q4 provisional deadline; Mẫu 03/TNDN TT80 (+ amendments) with rows A1, B1–B15, C1–C16, D/D1–D3, E/E1–E3, G/G1–G3, H (20% of D), I, M.

| Element | Statutory | Implementation (`AdminErpGlCitFinalizationTaxForm`) | Classification |
|---|---|---|---|
| Deadline | Last day of 3rd month after tax-year end | offset 3 months, day 0 → end of month + working-day shift | **Exact match** |
| Rate applicability | 15%/17% tiers **apply from tax year 2025** | `REDUCED_RATE_FROM_YEAR = 2026` — 2025 finalizations always compute 20% | **Definite deviation** (overstates tax for small enterprises filing FY2025) |
| Revenue basis for tier selection | **Prior-year** total revenue (gross of deductions, + financial income + other income), annualized, related-party exclusions | **Current-period** net revenue (sales net of deductions + financial income + other income) | **Definite deviation** (wrong period, net vs gross) + **definite capability gap** (no annualization, no related-party exclusion, no new-business estimation) |
| A1 accounting pretax profit | per financial statements | Computed from GL role accounts (revenue − cogs ± financial ± operating ± other) | Plausible mechanism; correctness depends entirely on posting discipline — **insufficient evidence** |
| B1–B7 increases / B8–B11 decreases (non-deductible expenses, transfer pricing, etc.) | Core of every real CIT finalization | `B1` and `B8` hard-coded zero; B2–B7/B9–B11 **do not exist** | **Definite capability gap** — the single most important part of CIT finalization is absent |
| B12 = A1+B1−B8 | yes | implemented | Exact match (algebra, but trivially, given zeros) |
| B13/B14 split (business vs real-estate transfer income) | yes | absent | Definite capability gap |
| C2 exempt income; C3 loss carry-forward (≤5 years, CIT Law art. 9) | yes | hard-coded zero; **no loss-carryforward tracking anywhere** | **Definite capability gap** |
| C5 science & technology fund | yes if applicable | hard-coded zero | Definite capability gap |
| C7/C8/C8a/C9 | C7 = income taxable at 20%; C8 = income at other rates; C8a = that rate; C9 = C7×20% + C8×C8a | `C7` = all taxable income; **`C8` is misused to store the rate itself (15/17/20)**; `C9` = C7 × that rate; no C8a | **Definite deviation** — exported values land in semantically wrong indicators; the produced form misrepresents the statutory layout |
| C10–C15 incentives/exemptions | per incentive appendices 03-3A/3B | all zero/absent | Definite capability gap |
| D/D1–D3 total CIT payable | yes | `D` = C15 only; no D1–D3 breakdown, no real-estate-transfer section | Definite capability gap |
| E provisional payments | amounts **actually provisionally paid** (incl. offsets of prior overpayments, counted up to the filing deadline) | `E` = debit postings to the CIT-payable GL account within the period | **Definite deviation risk / insufficient evidence** — GL postings are a proxy, not the statutory measure; no reconciliation to treasury payments |
| H/I/M: 20% test & late-payment interest (the "80% rule" surface on the form) | mandatory rows | **Absent entirely** — no H, no I, no M | **Definite capability gap** |
| Quarterly provisional CIT / 80% tracking (NĐ91/2022) | taxpayer must self-compute quarterly provisional payments; cumulative 4 quarters ≥ 80% of final, interest on shortfall | **Nothing**: no quarterly CIT period type for this form (YEAR only), no quarterly computation, no 80% monitor, no interest computation | **Definite capability gap** — one of the most penalty-sensitive duties in Vietnamese tax compliance |
| Appendices 03-1A/1B/1C (business results), 03-2 (loss transfer), 03-3A/3B (incentives), 03-5 (real estate), related-party appendices | required as applicable | absent (`tables` empty) | **Definite capability gap** |
| Custom extra indicators | — | artifact invents non-form keys `revenue, cogs, financialIncome…` exported inside the form payload | Harmless internally, but further proof the export is not the statutory form |

## 6. Tax XML / portal schema and production filing

- Artifact XML root is `<Form code="01/GTGT" version="80/2021/TT-BTC">` with generic `<Header>/<Rows>/<Tables>` — the GDT e-filing portal requires the `HSoThueDTu` envelope (`xmlns="http://kekhaithue.gdt.gov.vn/TKhaiThue"`, `<HSoKhaiThue>`, `<TTinChung>`, per-form `<ctNN>` schema-validated content; the portal rejects non-conforming XML with "không đúng định dạng XSD"). The artifact's element names (`ct22` etc. derived from internal keys) coincide for some numeric rows but the envelope, namespaces, versioning attributes (`maTKhai`, `pbanTKhai`…) and HTKK metadata are absent. **Definite deviation — exported XML cannot be filed.**
- Excel export is a human-readable rendering of the same internal model — fine as a worksheet, not a filing artifact.
- E-filing: provider abstraction exists and documents are digitally signed before "submission", but the only shipped providers are Manual (instantly flips status to `SUBMITTED` with no transmission — dangerous: the system then treats the declaration as filed) and Sandbox. No T-VAN vendor integration, no GDT portal endpoint, no network call anywhere in the e-filing packages. **Definite capability gap: no production filing integration.** Additionally the Manual provider creates a compliance-risk UX: `SUBMITTED` status can be achieved without anything being submitted anywhere (definite design weakness, though visible in the provider name).
- Form version is hard-wired `"80/2021/TT-BTC"` everywhere. TT89/2026/TT-BTC (eff. 2026-07-01; applies to tax periods from 2026-07-01 per art. 100, with transition per QĐ1934/QĐ-BTC) introduces changed 01/GTGT rows ([23a]/[24a] imports, [32b], [34a], new formula `[27]=[29]+[30]+[32]+[32a]−[32b]`) and restructured appendices 01-2/01-3/01-6/01-7/01-8 + 05/GTGT. There is no versioned-form mechanism beyond the free-text `form_version` string on each declaration — calculations are single-version hard-coded. **Definite capability gap for periods from Q3/2026 (July 2026) onward** — and the artifact labels itself TT80 even when a user selects such a period.

## 7. Invoices (NĐ123/2020 as amended by NĐ70/2025, TT78/2021, TT32/2025)

- `ErpEInvoiceItemModel` lacks **unit of measure** (đơn vị tính) — a mandatory invoice line content item under NĐ123 art. 10 — and any note/reduction-warranty fields needed for NĐ174 wording. **Definite capability gap** in what EzyERP can hand to a provider.
- No production e-invoice provider ships (manual/sandbox only), so no artifact evidence exists of compliance with invoice format, symbol/serial assignment, or GDT transmission requirements. **Insufficient evidence/capability gap** — integration is by-design delegated to unshipped providers.
- No validation of buyer tax code format, no enforcement of required invoice content. **Insufficient evidence** (validation may live in the unshipped providers).

## 8. Cross-cutting observations

1. The tax subsystem is **generic plumbing** (forms keyed by `form_code`/`form_version` strings, JSON payload in `data`) — architecturally extensible, but every statutory number is produced solely by three hard-coded calculator classes. Nothing can be corrected or overridden by an accountant through the UI: there is no indicator editing at all. For a tax product this is the central practical risk: even where the math is right, any real-world adjustment (rows 37/38/39a/40b/42, B-series, C2/C3/C5…) is impossible to represent.
2. Blank `purchase_group` defaulting to full input-VAT deduction is an aggressive default: VAT Law art. 14 requires either separate accounting or ratio apportionment; silently treating unclassified purchases as fully deductible can overstate input VAT.
3. Branch logic merges non-separate branches into the head-office declaration. That matches the single-taxpayer consolidated declaration principle, but without appendices 01-6/05 etc. the legally required per-province allocation (xổ số, construction, real-estate, production facilities, hydropower) is unrepresentable.
4. Negative-document handling (returns/discounts negate amounts) is sensible, but there is no evidence of the statutory invoice-adjustment linkage (điều chỉnh theo hóa đơn điều chỉnh/ghiảm) required by NĐ123/NĐ174 art. 1(5) handling of already-issued reduced-VAT invoices.
5. Deadline engine (offset months + day-of-month or month-end + weekend/holiday shift) correctly reproduces the statutory deadlines for monthly/quarterly VAT and annual CIT — the cleanest part of the implementation.

## 9. Summary classification matrix

| Area | Verdict |
|---|---|
| 01/GTGT core algebra ([27]/[28]/[34]/[35]/[36]/[40]/[41]/[43]) | **Exact match** |
| 01/GTGT [22] carry-forward chaining | Exact match (simple cases); deviation risk with supplementary declarations |
| 01/GTGT adjustment rows [37]/[38]/[39a]/[40b]/[42], no-activity [21] | **Definite capability gap** (hard-coded zero / absent, no input path) |
| Input-VAT apportionment ratio mechanism | Exact match (ratio mechanism); definite deviation in unclassified-purchase default; sector-specific revenue rules unsupported |
| 01/GTGT appendices 01-2/01-3/01-6, form 05/GTGT | **Definite capability gap** |
| NĐ174 reduced VAT: Mẫu 01 appendix, invoice wording, eligibility catalogue | **Definite capability gap** (nothing implemented) |
| 04/GTGT rate buckets 1/5/3/2% and arithmetic | **Exact match** |
| 04/GTGT adjustment [32], per-occurrence period, thu hộ section B, headers | **Definite capability gap** |
| 04/GTGT revenue basis semantics | **Insufficient evidence / likely deviation** |
| 03/TNDN deadline | **Exact match** |
| 03/TNDN CIT rates 15/17/20 tiering | **Definite deviation** (applies from 2026 not 2025; wrong revenue basis) |
| 03/TNDN C7/C8/C8a/C9 semantics | **Definite deviation** |
| 03/TNDN B-series adjustments, loss carry-forward, incentives, D/E/G breakdowns, H/I/M 20% test, appendices | **Definite capability gap** |
| Quarterly provisional CIT / 80% rule (NĐ91/2022) | **Definite capability gap** (no support at all) |
| Export XML vs GDT `HSoThueDTu` schema | **Definite deviation** — not filing-ready |
| Production e-filing / T-VAN integration | **Definite capability gap** — manual+sandbox only; manual provider auto-marks SUBMITTED |
| TT89/2026 / NĐ252/2026 currency for periods ≥ 2026-07-01 | **Definite capability gap** — fixed TT80 implementation, no form versioning |
| E-invoice item content (unit, notes) | **Definite capability gap** in payload model |

**Bottom line:** EzyERP 0.0.4 contains a genuine VAT/CIT *bookkeeping-to-draft-declaration* pipeline whose core arithmetic for simple cases matches TT80 formulas, but it is not — and does not claim, in any in-artifact documentation, to be — a filing-compliant implementation. The hard-coded-zero adjustment rows, the wrong CIT rate-year and revenue basis, the misused C8 indicator, the absence of loss carry-forward, provisional-CIT/80% tracking, allocation appendices, reduced-VAT appendix and invoice wording, plus custom non-schema XML and the absence of any production filing channel mean **any production tax filing use in Vietnam would currently create material legal exposure**. It must not be relied on for statutory filings without substantial remediation.

## 10. Open questions (insufficient evidence — artifact-only analysis)

1. Whether deployments are expected to pair these exports with HTKK re-entry by accountants (in which case several gaps are workflow-acceptable) — no in-artifact documentation answers this.
2. Whether `taxable_amount` semantics for DIRECT-rate documents equal statutory direct-method revenue (invoice total incl. surcharges).
3. Whether the manually maintained holiday table is populated with the statutory Vietnamese public holiday calendar in practice (deadline shifting correctness depends on it).
4. Exact TT80 consolidated-form editorial details verified via secondary renderings of the official forms: the scanned official consolidated TT80 OCR was too degraded for line-level citation; NĐ174 and VAT Law texts were verified against official Công báo text-PDFs instead.
5. Whether third-party T-VAN/e-invoice providers are intended to be plugged into the existing SPI (shape suggests yes); no such provider artifact was available to inspect.
6. Treatment of 0%-rated and non-declared sales within direct-method row [21] (the artifact's omission may or may not match portal validation rules).
