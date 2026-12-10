# EzyERP 0.0.4 — Revenue/Expense Recognition, Deductions, Provisions Deep-Dive

**Scope.** Artifact-only verification of revenue recognition timing, sales deductions/returns, contract/service revenue, expense allocation, and provisions/warranty/contingencies in EzyERP 0.0.4 against TT99/2025/TT-BTC Phụ lục II account guidance (official gazette text, previously extracted) and TT48/2019 provisioning principles. Artifact evidence: `AdminErpGlEcommerceOrderSourceGenerator` and `AdminErpGlContractSourceGenerator` bytecode, inventory of GL document types/generators, settings and message keys in the admin-plugin resources. TT48/2019 original text was not re-fetched this pass (provisioning absence already established in the inventory deep-dive; cited where relied on). No runtime testing.

**Parent correction notice — decisive lane errors fixed before integration.** Parent spot-check directly inspected the exact bytecode/resources. Three lane statements are corrected before reliance: (1) the default revenue trigger is `DELIVERY`, so approval/payment triggers are a dangerous selectable configuration rather than a definite default deviation; (2) account `3387` **does** exist in the chart, sales-credit account mappings, and balance-sheet templates, but no deferred-revenue allocation engine exists — the gap is allocation mechanics, not total absence of the account; (3) `AdminErpGlContractSourceGenerator` processes only `BUY` contracts into purchase-service expense/payable documents, so the lane's claim that sell-contract revenue is generated directly from contract charges is false. Sell-contract revenue appears to depend on linked ecommerce contract orders and the configured order trigger; milestone/percentage-of-completion support is still absent.

## 1. Revenue recognition timing (ecommerce sales)

**R1 — Revenue trigger is configurable with four options (mechanism exact match, configuration-risk deviation).** Setting `gl_sales_revenue_trigger` selects when an ecommerce order creates its sales document: `order_approved` / `delivered` / `invoice_issued` / `payment_completed` (message keys `erp_gl_revenue_trigger_*`, `AdminErpGlEcommerceOrderSourceGenerator.getTriggerRevenueDate/getContractRevenueDate` use `ErpGlRevenueTrigger` by code). TT99/2025 account-511 guidance recognizes sales revenue when the buyer obtains control/accepts the goods (delivery/acceptance), not at payment or mere order approval. The `delivered` trigger matches the statutory point. `payment_completed` produces revenue-at-payment, which contradicts the statute for prepaid orders (payment before delivery must be a liability — TT99 explicitly: "tiền nhận trước của người mua mà doanh nghiệp chưa cung cấp … không hạch toán vào 3387", i.e. credit 131, revenue only on fulfillment); `order_approved` is similarly premature. Parent spot-check confirms `DELIVERY` is the artifact default. The approval/payment options are therefore not a definite default deviation, but they are a **definite statutory misuse risk / control gap**: the artifact offers first-class configurations that can recognize revenue before transfer of control and gives no legal validation or warning. Statutory use requires forcing/reviewing the delivered trigger and treating prepaid receipts outside revenue until fulfillment.

**R2 — Account 3387 exists, but there is no deferred-revenue allocation mechanism (definite capability gap — parent correction).** Parent spot-check found `3387` in the TT133 chart, in sales-credit account mappings, and in balance-sheet templates, so the lane's “zero occurrences” wording is false. The real defect is narrower and still material: there is no deferred-revenue schedule/allocation engine, no generator that moves amounts from 3387 to revenue over benefit periods, and no object-level deferred-performance-obligation model. TT99/2025 requires revenue received in advance for multi-period services (rent, subscriptions, loyalty-program obligations — explicitly named in the 3387 guidance) to be recognized over the benefit periods via 3387. The artifact has prepaid-cost allocation but no symmetric credit-side revenue allocation engine.

**R3 — COGS linkage (exact match).** Sales issues generated from delivery orders post cost of goods sold through the inventory engine (stock document `sales` / `sales_return` types, `AdminErpGlStockDocumentSourceGenerator`); revenue and COGS are linked to the same fulfillment events. Consistent with TT99 matching of 511/632. (Valuation caveats already established in the inventory deep-dive.)

## 2. Sales deductions and returns

**R4 — Deduction document types and account separation exist (exact match of mechanism).** GL document types `sales_return` and `sales_discount` are distinct from `sales`; dedicated configurable accounts exist (`erp_gl_return_account`, `erp_gl_discount_account`, column type `discount`, per-item `ItemAccounts.getReturnAccountId`), and order generation handles `getDiscountAmounts` per order/product. Operators can map deduction accounts to the 5211/5212/5213 family; the chart supports it. *Exact match of capability; correct statutory usage is configuration-dependent (no enforcement, no default mapping observed — insufficient evidence that shipped defaults point at 521).*

**R5 — Sales-return physical/financial linkage (exact match).** Delivery orders entering configured return statuses automatically create sales-return documents and put goods back in stock (`erp_inventory_sales_return_delivery_statuses` + `erp_gl_delivery_orders_guide` — creates/updates/cancels sales, sales-return and receipt documents from delivery histories). Matches the TT99 requirement that returns reverse both revenue and inventory/COGS.

**R6 — Period-end deduction closing is user-configured transfer rules (capability match).** `AdminErpGlProfitLossTransferSourceGenerator` executes operator-defined `ALedgerTransferAccount` rules; nothing hardcodes the statutory chain 521→511→911. Correct closing depends entirely on operator configuration — no validation, no shipped default rules evidence. *Mechanism exact match; statutory correctness configuration-dependent (insufficient evidence).*

**R7 — Installment/deferred-payment sales (definite capability gap).** No installment (trả góp) recognition support anywhere (no classes/messages): TT99 requires installment sales revenue at cash price with the interest component deferred (3387/515 over time). Combined with R2, neither the revenue-splitting nor the deferral can be represented.

## 3. Contract/service revenue

**R8 — Sell-contract revenue charge-generation claim withdrawn; service/milestone allocation remains a definite gap (parent correction).** Parent bytecode inspection shows `AdminErpGlContractSourceGenerator` returns documents only when the contract direction is `BUY` and partner type is `ezyerp_partners`; it builds `PURCHASE_SERVICE` documents from BILLED charges using admin-expense/payable roles. It is therefore wrong to say sell-contract revenue is directly generated from contract charges. Selling-contract revenue appears to be mediated through linked ecommerce contract orders and the configurable revenue trigger in `AdminErpGlEcommerceOrderSourceGenerator`.

The corrected findings are:

- for BUY service contracts, expense recognition is driven by BILLED charges and voucher/order grouping rather than a service-performance or period-allocation schedule; if billing does not coincide with service consumption, expense timing can be wrong — definite configuration-dependent deviation risk;
- no milestone, acceptance-percentage, percentage-of-completion, or performance-progress field/generator was found for sell contracts;
- because there is no 3387 allocation engine, multi-period service amounts cannot be spread over performance periods inside the artifact even if contract orders carry service-period metadata;
- exact sell-contract revenue timing therefore remains **insufficient evidence** until a linked-order lifecycle rehearsal is run, but milestone/percentage-of-completion support is a **definite capability gap**.

## 4. Expense recognition and allocation

**R9 — Prepaid/deferred cost allocation exists and matches statute (exact match — established, cited).** Prepaid-expense allocation engine spreads costs over configured periods (242 mechanics verified in the inventory deep-dive).

**R10 — Payroll expense allocation per department (exact match of mechanism).** `AdminErpGlPayrollAccountResolver.getExpenseAccountIdByDepartmentId` resolves expense accounts per department; employer-cost and deduction accounts separated (`PayrollAccounts.getEarningAccountId/getEmployerCostAccountId/getDeductionAccountId`); allocation targets can split by department/expense-account/expense-item/cost-object with 100% validation (`erp_gl_allocation_targets_guide`). Consistent with TT99 622/627/641/642 period-benefit allocation. *Exact match of mechanism; correctness of specific account mapping is configuration-dependent.*

**R11 — Cost-allocation objects (exact match — established, cited).** Costing receipt/transfer document types and cost objects verified earlier.

## 5. Provisions, warranty, contingencies

**R12 — No provision/warranty computation anywhere (definite capability gap — established, cited and extended).** Zero warranty/provision classes; no document type or generator for provisions (352), accrued expenses (335), doubtful-debt provisions (2293) or inventory provisions (2294). TT99 accounts 335/352 guidance (trích trước, dự phòng bảo hành sản phẩm/công trình, tái cơ cấu) has no artifact counterpart. TT48/2019 provisioning rules (doubtful debts, inventory write-downs) cannot be systematized.

**R13 — Manual posting path exists (partial mitigation note).** GL document type `general` allows manual entries, so provisions can be posted manually with correct accounts — but with no computation, validation, object-level tracking, or reversal automation. This is manual bookkeeping capability, not a statutory feature. *Capability gap stands; manual-entry existence noted.*

**R14 — Contingent liability disclosure (definite capability gap).** Nothing tracks contingent liabilities or warranty exposure data for thuyết-minh disclosure (narrative notes absence already established).

## Tally — after parent correction

| Classification | Count | Items |
|---|---|---|
| Exact match | 5 | R1(delivered/default mechanism), R3, R5, R9, R10/R11-mechanism |
| Definite deviation | 0 | no unconditional default deviation proven this pass |
| Definite capability gap | 5 | R2 deferred-revenue allocation, R7 installment, corrected R8 milestones/performance allocation, R12 provisions, R14 contingencies |
| Definite misuse risk / control gap | 1 | approval/payment revenue-trigger options without legal validation |
| Insufficient evidence | 3 | R4/R6 default account mapping & closing-rule configuration, corrected R8 sell-contract linked-order timing |
