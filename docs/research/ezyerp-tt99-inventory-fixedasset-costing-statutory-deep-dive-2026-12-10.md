# EzyERP 0.0.4 — statutory deep-dive against TT99/2025/TT-BTC

**Scope.** Inventory valuation, stock card/value summaries, fixed-asset recognition/depreciation books, prepaid/deferred expense allocation, cost allocation objects, and receivable/payable detail with provisioning evidence, in artifact `ezyerp-0.0.4` for platform 1.6.3.

**Evidence basis.** Artifact ZIP SHA256 `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` (38,211,047 bytes), internal paths `ezyerp/admin/plugins/ezyerp/lib/ezyerp-sdk-0.0.4.jar` and `ezyerp-admin-plugin-0.0.4.jar`, DDL scripts under `ezyerp/admin/plugins/ezyerp/resources/scripts/`, and templates under `resources/templates/ezyerp/accounting/`. Legal text: Thông tư 99/2025/TT-BTC official gazette (Công báo số 1563+1564 đến 1581+1582, effective 01/01/2026), including Điều 12 and Phụ lục II/III. All findings are **artifact-only** (DDL/bytecode/UI templates); nothing was executed. No runtime or production claim is made.

**Classification vocabulary used throughout.**

- **exact match** — artifact behavior demonstrably implements the statutory requirement as written (artifact evidence only; not runtime-verified).
- **definite deviation** — artifact behavior demonstrably conflicts with the statutory rule in at least one reachable case.
- **definite capability gap** — a statutory requirement has no implementation anywhere in the artifact.
- **insufficient evidence** — the artifact neither proves nor disproves conformity; typically because TT99 defers to enterprise choice, to another regulation, or because only runtime behavior would settle it.

**Critical framing (Điều 12.2):** TT99 Appendix III book forms are *reference* forms ("Doanh nghiệp tham khảo để áp dụng biểu mẫu sổ kế toán"). An enterprise may design or modify its own forms provided they still reflect assets and capital fully, timely, truthfully, transparently, and verifiably, and the enterprise must then issue internal accounting-rules documentation (Quy chế hạch toán). Therefore a layout difference from S10/S11/S21/S23/S31/S36/S37 is **not** by itself a deviation; the comparison below tests whether the required *substance* (data dimensions) exists. Nothing here is legal advice or a compliance certification; statutory conformity of a deployment also depends on configuration, data quality, and the enterprise's own accounting rules.

---

## 1. Inventory valuation methods

**Statutory rule.** Phụ lục II, "Nguyên tắc kế toán hàng tồn kho", point 9 (Công báo 1565+1566, p. 93): enterprises apply **one of** five methods for issue/closing value: (a) giá đích danh (specific identification); (b) bình quân gia quyền (weighted average — computable per period or after each receipt); (c) FIFO; (d) giá bán lẻ (retail price); (đ) chi phí chuẩn (standard cost). The method must be applied consistently across periods unless accounting policy changes.

### 1.1 Methods implemented

Artifact enum `org.youngmonkeys.ezyerp.entity.ErpInventoryCostingMethod` declares exactly four values: `MOVING_AVERAGE`, `PERIODIC_AVERAGE`, `FIFO`, `SPECIFIC`; `isLayered()` is true only for `FIFO` and `SPECIFIC`. Settings model `ErpInventorySettingsModel` supports `costingMethodByStartDate` (method changes effective from a start date) and `costByWarehouse`.

| Claim | Classification | Evidence |
|---|---|---|
| Specific identification, weighted average (both moving and periodic variants), and FIFO methods exist. | **exact match** | Enum values; `ErpStockCostLayerBook` FIFO/specific layer logic; `ErpStockCostingReplay.calculatePeriodicUnitCost` |
| Retail-price method (giá bán lẻ) exists. | **definite capability gap** | No retail/standard-cost valuation class or method in the enum or any costing class; the only "retail" artifact is unrelated `ErpGlRetailCustomerMode` |
| Standard-cost method (chi phí chuẩn) exists. | **definite capability gap** | Same — absent from enum and all costing logic |
| Method consistency across periods with controlled change. | **exact match (with caveat)** | `costingMethodByStartDate` map with effective dates; the artifact's own UI guide says the method applies "from the first day of a fiscal year" and changes trigger full recalculation — consistent with TT99's consistency requirement; enterprise discipline still required |

### 1.2 Moving (perpetual) weighted average

`ErpStockPostingCalculator.applyCost` (bytecode): on each posting, `newAverage = (oldQty × oldAverage + valueChange) / (oldQty + qtyChange)`, scale 10, `HALF_UP`, floored at zero; when the prior quantity was ≤ 0 the average is reset to `valueChange/qtyChange`. `ErpStockLedgerPostings.postLedgerEntry` computes `valueChange` for issues as `quantity × currentAverage` when no layer exists, records `unitCost`, `valueChange`, `onHandAfter`, `averageCostAfter` per entry, and re-derives `stockValue = onHandAfter × newAverage`.

| Claim | Classification | Evidence |
|---|---|---|
| Moving weighted average recalculated after each receipt and applied to issues. | **exact match** | Formula above matches point 9(b) "tính theo... sau từng lô hàng nhập" semantics; mathematically an issue at the current average leaves the average unchanged, so updating the average on every movement is equivalent under clean data |
| Negative-stock/value edge behavior is statutorily sound. | **insufficient evidence** | When quantity ≤ 0 the average resets to the receipt ratio and is clamped at zero; TT99 does not address negative stock, and correctness depends on runtime data quality; `allowNegativeStock` is a configurable setting, so mis-configured deployments can produce values TT99 never contemplates |
| Rounding at scale 10 is compliant. | **insufficient evidence** | TT99 sets no decimal scale; 10-digit `HALF_UP` rounding is a reasonable implementation choice but truncation of `stockValue` to `qty × roundedAverage` can drift from summed `valueChange` history; this is a data-quality risk, not a proven deviation |

### 1.3 Periodic weighted average

`ErpStockCostingReplay.calculatePeriodicUnitCost` (bytecode): starts from opening `qty × averageCost`, iterates entries within the same `YearMonth`, skips reversal entries, zero-quantity entries, entries valued at average cost (`isValuedAtAverageCost` — sales issues, disposals, stock-takes, negative transfers/production), and non-cost-layer documents; then `periodicCost = (openingValue + inPeriodValue) / (openingQty + inPeriodQty)`, scale 10 `HALF_UP`, falling back to opening average when quantity ≤ 0 or value negative. Issues are first posted at moving average and revalued at period close once `isPeriodicCostingClosedAt(documentDate)` is true (`getIssueValueChange`).

| Claim | Classification | Evidence |
|---|---|---|
| Periodic weighted average implements `(opening value + period receipt value) / (opening qty + period receipt qty)` per month. | **exact match** | Formula above matches point 9(b) "tính theo từng kỳ"; the artifact's own guide describes exactly this formula |
| Periodic valuation is month-scoped; TT99 does not mandate the period length. | **exact match** | `YearMonth` bucketing; TT99's "từng kỳ" is enterprise-defined — month is a legitimate kỳ |
| Opening value derived from a rounded opening average rather than a true opening value. | **insufficient evidence** | Opening term is `openingQty × openingAverage` where the average itself is rounded; if a deployment migrates mid-life, opening valuation error propagates into the periodic cost. Not provably wrong, but a genuine measurement risk |

### 1.4 FIFO

`ErpStockCostLayerBook` (bytecode + constant pool): open layers are sorted by `receiptDate` then layer `id` (`LAYER_ORDER`); `issue(...)` consumes layers in that order, depleting each layer's `remainingQuantity` at its own `unitCost`, and returns the summed issue value. Receipts create layers in `receive(...)` with per-unit cost `value/quantity` scale 10.

| Claim | Classification | Evidence |
|---|---|---|
| FIFO consumes earliest receipts first at actual receipt cost. | **exact match** | `LAYER_ORDER` = receiptDate,id ascending; `consume` uses each layer's stored `unitCost` — this is point 9(c) semantics |
| Issues exceeding available layers. | **definite deviation (edge case)** | In `issue(...)`, any `remaining` quantity after all layers are consumed is valued at the **fallback average cost** (`total += remaining × fallback`). Under FIFO there is no legitimate "average fallback": if layers are missing the issue cost is undeterminable and should block or use a documented opening cost, not silently blend in moving-average values. The resulting value is neither FIFO nor any TT99 method for those units. Reachable whenever layer data is incomplete (migration gaps, negative stock allowance, layer pruning) — mitigated but not eliminated by `validateAvailableQuantity` |
| FIFO layer reconstruction on recalculation. | **exact match** | `ErpStockCostingReplay` rebuilds books per costing-period start date and replays entries in order; reversal entries re-open layers (`reopen`) |

### 1.5 Specific identification (giá đích danh)

Same class: when method is `SPECIFIC`, `isSerialTracked()` is true; issue consumption first matches explicit serial IDs, then the exact `lotId`; layers carry `lotId`/`serialId` columns (DDL `ezyerp_stock_cost_layers`).

| Claim | Classification | Evidence |
|---|---|---|
| Serial/lot-identified items are costed at the actual identified unit/lot cost. | **exact match** | Serial-first then lot-first consumption at each layer's `unitCost` — point 9(a) semantics for identified items |
| Items tracked by neither lot nor serial under the specific method. | **definite deviation (by design)** | The artifact's own UI guide (`erp_inventory_costing_method_guide`) states: "quantities tracked by neither use the moving average". TT99 point 9(a) restricts giá đích danh to items identifiable by actual cost; silently substituting moving average for untracked quantities means the method applied is no longer giá đích danh for those units — and the enterprise has no documented mixed-method policy in TT99 for one item. The artifact does not prevent configuring SPECIFIC for untracked items |
| Enforcement of serial data quality exists. | **exact match** | Validators: `erp_error_serial_quantity_mismatch` (serials must equal base-unit quantity), `erp_error_serial_unavailable`, `erp_error_lot_required` — these support the data integrity giá đích danh depends on |

### 1.6 Cost-by-warehouse dimension

`ErpStockLedgerPostings.postLedgerEntry`: `costWarehouseId = settings.isCostByWarehouse() ? warehouseId : 0` — valuation can run centrally or per warehouse. TT99 does not mandate either; both are enterprise choices. **insufficient evidence** is not needed here: this is a configuration dimension, compliant either way if applied consistently.

---

## 2. Stock card (S10-DN), stock value summary (S11-DN), warehouse card (S12-DN)

**Statutory rules.** Phụ lục III: S10-DN tracks detailed input/output/stock **in both quantity and value** per item per warehouse, reconcilable with warehouse-keeper records; S11-DN summarizes values from detail records for reconciliation with accounts 152/153/155/156/158; S12-DN (thẻ kho) tracks **quantity-only** in/out/on-hand per item per warehouse, one card per item/brand/specification/warehouse, updated daily from vouchers. Per Điều 12.2, forms may be redesigned if substance is preserved.

Artifact: `AdminErpGlStockBookService` builds `ErpGlStockCardRowModel(entryId, warehouseId, documentId, documentType, documentCode, documentDate, inQuantity, inValue, outQuantity, outValue, balanceQuantity, balanceValue)` with running balances from ledger entries, and `ErpGlStockValueRowModel(warehouseId, itemKey, openingQuantity, openingValue, inQuantity, inValue, outQuantity, outValue, closingQuantity, closingValue)`. Templates exist: `templates/ezyerp/accounting/gl-books/stock-card.html` and `stock-value-summary.html`, with print and export tooling (`print-style`, `export-tools`). Ledger entries persist `quantityChange, unitCost, valueChange, onHandAfter, averageCostAfter, documentCode, documentDate` per item/warehouse in `ezyerp_stock_ledger_entries`.

| Claim | Classification | Evidence |
|---|---|---|
| Stock card substance: per-item, per-warehouse quantity + value in/out/balance with document reference and date. | **exact match** | Row model fields above cover every S10 data dimension (voucher no./date, in/out quantity and value, running balance). Article 12.2 means layout differences are permissible |
| Warehouse quantity card (S12). | **exact match** | The same stock card carries quantity in/out/balance per item/warehouse; a quantity-only view is a subset; artifact also maintains `ezyerp_stock_balances` per warehouse/lot. Daily update from vouchers is inherent in the ledger-entry-per-document design (artifact-only; posting timeliness is runtime-dependent) |
| Value summary substance: opening/in/out/closing value per item per warehouse. | **exact match** | `ErpGlStockValueRowModel` fields exactly match S11's aggregation substance |
| Reconciliation of the value summary against GL accounts 152/153/155/156/158. | **insufficient evidence** | The summary is computed purely from the stock ledger (`ErpStockLedgerEntry`), not joined to GL account balances. Reconciliation is the *purpose* of S11; the artifact produces one side of the reconciliation and the GL module separately produces account ledgers, but no artifact evidence shows an automated cross-check or a combined view. Manual reconciliation is possible; automated assurance is unproven |
| Print/export of the books. | **exact match (artifact-level)** | Templates embed print styles and export tools; actual output correctness is runtime-dependent and unverified |

---

## 3. Fixed assets: recognition, depreciation, books

**Statutory rules.** Phụ lục II, TK 211: tangible fixed assets must meet four recognition criteria — (1) certain future economic benefit; (2) reliably determinable original cost; (3) estimated useful life over one year; (4) meets the current value threshold — and the enterprise must track original cost **in detail per asset**. TK 214: all fixed assets must be depreciated per current regulation; the depreciation method is chosen per law and applied consistently, reviewed annually; fully depreciated assets must not be depreciated further; periodic entry: Nợ 623/627/641/642/811 / Có 214. Phụ lục III: S21-DN tracks assets from acquisition through disposal; S23-DN (thẻ TSCĐ) tracks per-asset original-cost changes (revaluation, additions, removals), annual depreciation and cumulative depreciation, accessories, decrease date/reason.

### 3.1 Recognition and tracking

Artifact entity `ErpGlFixedAsset` fields include `code, name, categoryId, departmentId, increaseDate, startDepreciationDate, originalCost, depreciationMonths, depreciationMethod, totalUnits, accumulatedDepreciationOpening, residualValue, assetAccountId, depreciationAccountId, expenseAccountId, expenseItemId, costObjectId, increaseDocumentId, decreaseDocumentId, decreaseDate, decreaseReason` (unique `key_code` per DDL). Asset changes are tracked in `ErpGlAssetChange` with types `TRANSFER, REVALUATION, DEPRECIATION_ADJUSTMENT, STOP_DEPRECIATION, RESUME_DEPRECIATION` and per-change date/original-cost/accumulated/months/reason columns shown in `gl-fixed-assets/details.html`.

| Claim | Classification | Evidence |
|---|---|---|
| Per-asset detailed tracking of original cost, depreciation parameters, department, documents, decrease. | **exact match** | Entity fields + details template cover TK 211(đ) and the substance of S21/S23 |
| Original-cost change history (revaluation etc.) per asset. | **exact match** | `REVALUATION` change type with cost deltas; history class `ErpGlFixedAssetHistory.getOriginalCostAt(date)` reconstructs cost at any date — the substance of S23's "changes in original cost" |
| Enforcement of the four TK 211 recognition criteria. | **insufficient evidence** | `AdminErpGlFixedAssetValidator.validate` checks presence/format only: non-blank code/name, valid category/department/dates, originalCost present and **non-negative** (zero passes), depreciationMonths required. Nothing verifies future economic benefit, reliable measurement evidence, useful life over one year (a 1-month asset passes), or the statutory value threshold. These are inherently judgmental, so software cannot fully enforce them — but the artifact provides no assistive validation either; recognition discipline remains entirely on the enterprise. Zero-cost or sub-threshold assets can be booked |
| Value-threshold configuration. | **definite capability gap** | No threshold setting or warning exists anywhere in the artifact (no matching class/string/DDL column) |

### 3.2 Depreciation methods

`ErpGlDepreciationMethod` values: `STRAIGHT_LINE, DECLINING_BALANCE, UNITS_OF_PRODUCTION`. `ErpGlFixedAssetHistory.calculateDepreciation(period)` (bytecode): returns zero when not depreciating in the period; computes `remainingDepreciableValue = originalCost(end) − residualValue − accumulatedThroughPreviousMonth (± revaluation delta)`; straight line = `remainingDepreciableValue / remainingMonths` (scale = amount decimals, HALF_UP), final month takes the remainder; declining balance applies coefficients 1.5 (≤48 months), 2.0 (≤72), 2.5 (otherwise) to the straight-line rate on remaining value; units-of-production = `remainingValue × unitsInPeriod / remainingUnits` (clamped to remaining). All results clamp to [0, remaining].

| Claim | Classification | Evidence |
|---|---|---|
| Fully depreciated assets are not depreciated further. | **exact match** | Result clamped to zero when nothing remains; final month limited to remaining value — matches TK 214(đ) |
| Periodic posting Nợ expense / Có 214. | **exact match** | `AdminErpGlFixedAssetDepreciationSourceGenerator`: requires both `expenseAccountId` and `depreciationAccountId` (skips generation otherwise), builds lines via `newAssetLine` → `newLine(debitAccountId=expense, creditAccountId=depreciation, amount)` carrying `departmentId`, `expenseItemId`, `costObjectId` — matches TK 214.3(a) structure (the debit account itself is enterprise-configured, which is correct since 623/627/641/642/811 varies per asset use) |
| Straight-line/declining-balance/units-of-production formula correctness. | **insufficient evidence** | TT99 itself does **not** prescribe depreciation formulas — it defers to "quy định của pháp luật" (the depreciation regulation, currently TT45/2013/TT-BTC lineage). Two artifact-specific choices need separate verification against that regulation before reliance: (1) the depreciable base subtracts `residualValue`, whereas the tax-rules lineage depreciates full original cost; (2) units-of-production uses `remainingUnits` (total minus consumed) as denominator rather than design capacity. The artifact guide defines `totalUnits` as remaining units, which can be internally consistent, but statutory correctness cannot be established from TT99 and is not established here |
| Method consistency and annual review. | **insufficient evidence** | Artifact permits method change via asset changes (`DEPRECIATION_ADJUSTMENT`) but nothing enforces or evidences the annual review TK 214(d) requires — an enterprise process, not a software feature; no artifact workflow for it exists, but none is strictly required |
| Stop/resume depreciation. | **exact match (capability)** | `STOP_DEPRECIATION`/`RESUME_DEPRECIATION` change types with `isDepreciatingIn(period)` gating — supports suspended depreciation scenarios |

### 3.3 Fixed-asset books

Artifact template `gl-fixed-asset-book/index.html` columns: code, name, department, increase/decrease date, depreciation method, months, original cost, opening accumulated depreciation, period depreciation, closing accumulated depreciation, net value, status. Details page shows original/current cost, accumulated depreciation, method/months/units/accounts/documents, plus a change history table (date/type/department/original cost/accumulated/months/reason) and linked accounting documents.

| Claim | Classification | Evidence |
|---|---|---|
| S21-DN substance — register/track/manage each asset acquisition through disposal. | **exact match** | Book columns + details page cover identity, dates, cost, depreciation, decrease date/reason |
| S23-DN substance — per-asset card with original-cost changes, annual/cumulative depreciation, decrease. | **exact match** | Change history table + depreciation columns cover these dimensions. Accessories detail (phụ tùng) in S23 has no dedicated structure, but per Điều 12.2 an enterprise form need not replicate every reference column if substance is otherwise documented — accessories tracking itself is a **definite capability gap** only if the enterprise needs it: no accessory/component entity exists for fixed assets |
| Depreciation book showing opening/period/closing accumulated depreciation. | **exact match** | Book columns verbatim |

---

## 4. Prepaid/deferred expense and tool allocation (TK 242)

**Statutory rule.** Phụ lục II, TK 242(c,d): allocation method and criteria must suit the nature and level of each cost type (examples: time of use, or quantity/volume of products/services); the enterprise must track each prepaid cost in detail by term, amount incurred, amount allocated to cost-bearing objects per period, and remaining unallocated amount.

Artifact: `ezyerp_gl_prepaid_expenses` DDL columns `amount, allocation_method, allocation_periods, allocated_periods_opening, allocated_amount_opening, start_period, account_id, document_id`; `ezyerp_gl_allocations` unique per `(source_type, source_id, period)` with `source_type ∈ {FIXED_ASSET, TOOL, PREPAID_EXPENSE}`. `ErpGlAllocationMethod` values: `BY_PERIODS, BY_DAYS, HALF_HALF` (UI labels: evenly by periods; by days of use; 50% on use, 50% on decrease). `ErpGlAllocationSchedule.calculateAllocation` (bytecode): zero outside start/end or when stopped; `HALF_HALF` = amount/2 once in the start period; `BY_DAYS` pro-rates by days of use in period; `BY_PERIODS` = remainingAmount/remainingPeriods with final period taking the remainder; all clamped to remaining. Cost-allocation book guide: "amount, allocated amount before the month, allocation of the month and remaining amount of each tool or prepaid expense of the branch" — exactly the TK 242(d) dimensions.

Posting: `AdminErpGlAbstractPeriodCostAllocationSourceGenerator` requires a `pendingAccountId` (item account, category asset account, or the PREPAID_EXPENSE default account) and generates lines via `newExpenseLines` → debit the target expense account (item target, category expense account, or ADMIN_EXPENSE default), credit the pending account, split across targets with `departmentId`, `expenseItemId`, `costObjectId` per line.

| Claim | Classification | Evidence |
|---|---|---|
| Detailed per-item tracking: term, amount, allocated per period, remaining. | **exact match** | DDL + allocation rows + cost-allocation book guide — TK 242(d) substance |
| Time-based allocation criteria. | **exact match** | BY_PERIODS and BY_DAYS implement time-of-use criteria — one of TK 242(c)'s examples |
| Quantity/volume-of-output allocation criteria. | **definite capability gap** | No allocation method driven by output quantity or volume exists (the three methods are purely time/event based). Enterprises whose prepaid costs should be allocated by output cannot do so in the artifact |
| HALF_HALF (50/50) tool method. | **exact match (as an enterprise choice)** | 50% on use, 50% on decrease is a recognized tool-allocation practice and permissible under TK 242(c)'s enterprise-choice framing when documented in the enterprise's rules; the artifact implements exactly that |
| Posting debit expense / credit 242-type pending account, split by cost object/department/expense item. | **exact match** | Generator bytecode above; targets carry the cost-bearing dimensions TK 242(d) requires ("các đối tượng chịu chi phí") |
| Allocation completeness enforcement. | **insufficient evidence** | Calculation creates/updates draft allocations and deletes obsolete ones; whether enterprises are forced to run it each period is process/runtime-dependent; `hasAllocationToCalculate` exists as a check capability |

---

## 5. Cost accumulation objects and product costing (TK 154, S36/S37)

**Statutory rules.** Phụ lục II, TK 154(c): production cost accounts may be detailed by cost location, product type/group, service type, or production stage; construction must detail per project/sub-project/cost item. TK 154(đ): **fixed** manufacturing overhead is allocated based on normal capacity; the unallocated portion (from below-normal capacity) goes to cost of goods sold in the period, while variable overhead is fully allocated by actual cost. Phụ lục III: S36-DN cost accumulation sheet per object (closing = opening + debit − credit); S37-DN product cost = opening WIP + current period cost − closing WIP.

Artifact: `ErpGlCostingMethodCode` values `SIMPLE, COEFFICIENT, RATIO, PROJECT, ORDER`; dimension types include `COST_OBJECT, EXPENSE_ITEM, PROJECT, STATISTICAL_CODE`. `ezyerp_gl_costing_items` DDL carries `coefficient, planned_unit_cost, opening_wip_amount, material_amount, labor_amount, overhead_amount, closing_wip_amount, total_cost_amount, finished_quantity, wip_quantity, unit_cost` unique per `(costing_period_id, cost_object_id, inventory_item_id)`.

Weighted costing calculation (`ErpGlWeightedCostingMethod.calculate`, bytecode): object-level `closingWip = (openingWip + materialAmount) × weightedWip / (weightedFinished + weightedWip)`; `totalCost = openingWip + periodCosts − closingWip`; totals split across items by weight; unit cost = item total / finished quantity.

| Claim | Classification | Evidence |
|---|---|---|
| Cost objects: location/department, product/group, project, order detail. | **exact match** | `COST_OBJECT`/`PROJECT`/order dimension types plus department/expense-item dimensions on every GL entry; per-object, per-item uniqueness in costing tables — covers TK 154(c) detailing options including per-project construction detail |
| Product cost formula opening WIP + current cost − closing WIP (S37). | **exact match (object level)** | Bytecode formula exactly implements the identity at object level |
| Per-item equation consistency in multi-item weighted methods. | **insufficient evidence** | Item-level material/labor/overhead are split over finished+WIP weights while item total cost is split over finished-only weights, so per-item rows do not internally satisfy opening+current−closing=total in the general multi-item case; whether this matters depends on how the rows are used downstream (the object-level identity, which S37 requires, does hold). This is a correctness concern for item-level cost detail, not a proven statutory breach |
| Fixed vs variable overhead split and normal-capacity allocation (TK 154(đ)). | **definite capability gap** | Artifact has a single generic `overhead_amount` input; no class, field, or string distinguishes fixed/variable overhead, no normal-capacity parameter exists (no `capacity` artifact anywhere), and no mechanism routes unallocated fixed overhead to COGS. The manual-input design means a skilled accountant could pre-compute compliant overhead amounts externally and type them in — but the artifact itself implements none of the required logic |
| Cost accumulation sheet substance (S36). | **exact match** | GL entries carry cost-object dimensions and the trial-balance/account-ledger machinery can produce per-object opening+debit−credit=closing; costing-period records persist the same dimensions |
| WIP quantity-based closing valuation. | **insufficient evidence** | Closing WIP is computed from (opening WIP + materials) only, proportional to quantities — i.e. labor/overhead are never left in WIP. That is a simplistic completion assumption (materials-only WIP). TT99 does not prescribe one WIP valuation method, so this is an enterprise policy question; but enterprises whose WIP contains conversion costs cannot represent that with this formula — nearest supported workaround is manual override, which is unverified |

---

## 6. Receivables/payables detail and provisioning (TK 131/331/229, S31/S32/S33)

**Statutory rules.** TK 131(b): track receivables in detail per object and content, per recovery term (≤12m vs >12m) and per payment occurrence; 131(d): classify debts as due, overdue, or not-yet-due-but-doubtful **to support provisioning**. TK 331(b): detail per payment object including advances. TK 229: provisioning rates on overdue receivables — 30% for 6m–<1y overdue, 50% for 1–<2y, 70% for 2–<3y, 100% for ≥3y (special lower thresholds for telecom/retail installment debt); not-yet-due doubtful debts can be provisioned by evidence-based estimated loss; provisioning assessed when preparing financial statements. Critically, overdue age is measured by the **original contractual due date, not counting extensions**. Phụ lục III: S31 detail per account+object with payment term/discount term; S32/S33 add foreign-currency tracking.

Artifact: `ezyerp_gl_entries` carries `partner_type, partner_id, amount_oc, amount, currency_id, payment/due metadata via document` and object dimensions; `ezyerp_gl_documents` carries `partner_type/id/name/tax_code, currency_id, exchange_rate, payment_term_id, due_date`. Debt aging (`AdminErpGlDebtAnalysisService` / `getGlDebtAging`): per object/account, balances split into not-due and overdue buckets by configurable day thresholds (UI default guide "30,60,90,180"), unallocated amounts treated as maximally overdue, allocation of payments to **newest documents first**. Templates: `gl-books/debt-aging.html`, `overdue-debts.html`, `debt-reconciliation.html`, `object-balances.html`.

| Claim | Classification | Evidence |
|---|---|---|
| Per-object, per-payment detailed receivable/payable ledger with payment term and due date. | **exact match** | Entry/document fields above; aging and overdue-debt books exist — TK 131(b)/331(b) substance, S31 substance per Điều 12.2 |
| Due/overdue classification to support provisioning. | **exact match (partial)** | Aging split with configurable buckets — supports the classification TK 131(d) requires as input |
| Aging allocation order. | **insufficient evidence** | Payments are allocated to newest documents first. TT99 does not prescribe payment allocation order, so this is a permissible enterprise choice when documented — but it systematically ages older debts as unpaid, which changes provision calculations versus oldest-first allocation; the correctness of provision inputs depends on enterprise policy and real payment matching, not the default heuristic |
| Original contractual due date preserved when payment terms are extended. | **definite capability gap** | DDL has a single `due_date` per document and no original-due-date or extension-history structure anywhere; aging reads the current `dueDate`. TT99/229 measures overdue age from the original term *ignoring extensions* — after any extension edit, the artifact can no longer evidence statutory overdue age |
| Automatic provision calculation at the statutory rates (30/50/70/100%). | **definite capability gap** | No provision/doubtful-debt entity, service, route, or calculation exists anywhere in the artifact (exhaustive scan of classes/DDL/strings); no account-229-specific logic. Provisioning must be computed externally and journalized manually — the artifact neither computes nor validates it |
| Evidence-based provisioning for not-yet-due doubtful debts. | **definite capability gap** | Same scan — no doubtful-debt marking, evidence attachment, or estimated-loss structure exists for receivables |
| Foreign-currency receivable/payable detail (S32/S33 substance). | **insufficient evidence** | Entries persist `amount_oc`, `amount`, `currency_id` and documents carry `exchange_rate` — the data dimensions exist — but the debt-aging/overdue templates shown do not surface original-currency columns; whether a complete foreign-currency book is producible depends on export/report behavior that was not runtime-verified. Underlying data: present; demonstrated book: absent |
| Payment-discount term column (S31). | **insufficient evidence** | `payment_term_id` exists but no discount-term detail (chiết khấu thanh toán) is visible in the artifact's debt structures; S31 layouts are reference-only under Điều 12.2, but enterprises using payment discounts should verify separately |

---

## 7. Cross-cutting observations

1. **Monetary storage.** Many plugin tables store amounts as `char(85)` and parse via `Strings.toBigDecimalOrZero`. Computation uses `BigDecimal` with scale-10 `HALF_UP`, so arithmetic is decimal-exact in memory; but text-typed columns defeat database-level numeric constraints/aggregates and depend on application discipline for validation. Not a statutory deviation, but a material data-integrity risk for legally sensitive ledgers.
2. **No FK constraints.** Logical references (entries→documents, layers→entries, allocations→sources) are application-enforced only. Orphaned or cross-branch data cannot be ruled out without runtime verification.
3. **Recalculation machinery exists.** Costing method changes trigger full replay (`ErpStockCostingReplay`) and period-close revaluation; reversal entries re-open FIFO layers. This is the strongest evidence of internal consistency discipline in the inventory subsystem — but it is artifact-only; correctness of a real replay is unverified.
4. **Rounding.** Scale-10 unit costs with `stockValue = qty × average` can diverge from summed document values over time. No reconciliation routine between stock-ledger value and GL inventory accounts was found (cf. section 2).
5. **Everything here is artifact-only.** None of the exact matches were executed against data; no runtime behavior, security control, or posting correctness was verified in any environment.

## 8. Priority findings for legal sensitivity

1. **Specific-identification fallback to moving average** — documented in the artifact's own guide — means SPECIFIC is not pure giá đích danh for untracked quantities (**definite deviation** in that configuration).
2. **FIFO fallback to average cost** for quantities beyond available layers produces values no TT99 method authorizes (**definite deviation** in edge cases).
3. **Retail-price and standard-cost methods absent** — enterprises needing them cannot use this artifact for valuation (**definite capability gap**).
4. **No fixed/variable overhead split, no normal-capacity allocation** — TK 154(đ) logic entirely absent (**definite capability gap**).
5. **No provisioning implementation and no original-due-date preservation** — TK 229 evidence chain incomplete (**definite capability gap**).
6. **Fixed-asset recognition criteria unassisted** — no threshold or useful-life validation; depreciable base subtracts residual value, which needs verification against the depreciation regulation TT99 defers to (**insufficient evidence** — verify before reliance).
7. **Item-level costing rows may not internally reconcile** in multi-item weighted costing (**insufficient evidence** — correctness concern).

*Report generated from artifact analysis only; not legal advice; not a compliance certification.*
