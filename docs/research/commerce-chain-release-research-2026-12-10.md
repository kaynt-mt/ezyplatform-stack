# Commerce/ERP chain release research — core 1.6.3

Scope: `ecommerce 1.6.0 → 1.6.2` (1.6.1 inspected as the intermediate), `ezypayment 0.2.5 → 0.2.6`, `accounting 0.3.8 → 0.3.9`, `ezyerp 0.0.3 → 0.0.4`.
Research date: 2026-12-10. Repository context: `kaynt-mt/ezyplatform-stack` at `main` (`1cbab50`). Nothing was committed and no PR was opened.

**Status: DONE_WITH_CONCERNS.** All findings below are **🫙 artifact-only** (static analysis of the official marketplace ZIPs). They were written before the runtime rehearsal. Every behavioral statement is an inference from bytecode, SQL, or resources unless separately confirmed in [runtime-cockpit-release-verification-2026-12-10.md](runtime-cockpit-release-verification-2026-12-10.md); the open questions are listed in §7. The rehearsal validated parts of the order/payment/GL path but did not settle stock, ledger-output, migration-semantics, or recovery questions, so it does not by itself satisfy the pin-adoption recommendation below.

Status markers (same as the corpus): ✅ dev-verified · 🫙 artifact-only · ❓ unknown · ⚠️ risk.

---

## 1. Executive summary

1. **The four releases form one lockstep bundle, and ezyerp 0.0.4 cannot be installed piecemeal.** 🫙 `ezyerp 0.0.4` (admin) has **478 unresolved symbolic references against accounting 0.3.8** (26 on the web lane) and **0 against 0.3.9**. It has **7 unresolved references against ecommerce 1.6.0** (all `AdjustProductQuantityModel`) and 0 against 1.6.1/1.6.2. Plugin `module.properties` declares dependencies **by name only, with no minimum version**, so the platform has no visible way to block a bad combination. The likely failure mode is lazy `NoClassDefFoundError`/`NoSuchMethodError` at runtime, not an install-time refusal (❓, see Q1).
2. **ecommerce gains an inventory SPI that lets an external system (ezyerp) take over stock.** 🫙 The new `InventoryManager` / `AdminInventoryManager` / `WebInventoryManager` (added in 1.6.1) fire three internal events: `ecommerce_fetch_inventory_manager`, `ecommerce_fetch_available_quantities`, and `ecommerce_adjust_product_quantities`. When a handler claims the inventory, checkout/order validation reads availability from it, and ecommerce's own order-driven quantity appender becomes a no-op. ezyerp 0.0.4 claims it **only after opening stock has been imported** (`ezyerp_inventory_opening_stock_imported_at > 0`).
3. ⚠️ **ecommerce 1.6.1+ stops auto-starting two stock appenders.** 🫙 `AdminProductQuantityChangeFromOrderAppender` (`ecommerce_product_quantity_change_from_order`) and `AdminWarehouseProductQuantityFromOperationHistoryAppender` (`warehouse_product_quantity_from_operation`) override `defaultStarted()` to return `true` in 1.6.0. In 1.6.1 and 1.6.2 they no longer override it and inherit the core default (`false` per `docs/core-architecture.md` §1.4). On a fresh standalone-ecommerce install this probably means order approval no longer decrements stock until an admin starts the appender (❓ Q3). `docs/maintenance-playbook.md` currently lists `warehouse_product_quantity_from_operation` as ON by default, which becomes stale for 1.6.1+.
4. ⚠️ **accounting 0.3.9 drops two tables without migrating their data.** 🫙 The new migration `alter_drop_invoice_tables.sql` runs `DROP TABLE IF EXISTS accounting_voucher_invoices; DROP TABLE IF EXISTS accounting_invoices;`. The entity, repository, and service classes are removed. The corpus deep-dive (`docs/plugins/accounting.md`) still lists both tables as ✅ features. **Any invoice-registry or voucher↔invoice rows are lost on upgrade**, so back them up first.
5. **accounting 0.3.9 adds a passive chart-of-accounts catalog, and ezyerp 0.0.4 drives it.** 🫙 Five new tables (`accounting_ledger_accounts`, `…_detail_rules`, `…_transfer_accounts`, `accounting_tax_rates`, `accounting_payment_terms`) come with admin CRUD views and APIs. They have **no seed rows in SQL**. ezyerp 0.0.4 registers the regimes (`tt133.json`, `tt99.json`: 123 accounts, 13 transfer rules, and 10 tax rates in TT133) through `AdminALedgerCatalogManager` hooks and seeds the catalog through `AdminErpGlInitializationService`.
6. **ezyerp 0.0.4 is a major GL release.** 🫙 It adds +3,887 normalized artifact entries, +45 tables (41 `ezyerp_gl_*` + 4 inventory-costing), 330 new admin route strings (none removed), 11 new appenders (all default OFF), 0 new web-lane controllers, and 86 new `ezyerp_gl_*` setting/appender keys. GL documents are generated from **ecommerce orders** (`ezyerp_gl_orders` appender over `AdminAbstractOrderHistoryAppender`), from delivery orders, and from ERP sources. Posting cash/bank documents **dual-writes accounting vouchers** (`AdminAVoucherService.addVoucher/approveVoucher`, category `erp_gl_document`).
7. **ezypayment 0.2.6 is a correctness fix to the paywall gate plus an index.** 🫙 `WebPaymentRequiredValidator` used to check only the *latest* subscription of a user. It now scans up to 100 `ACTIVATED` subscriptions and accepts any that is still active. `/subscriptions/latest` now returns the active one first. ⚠️ The new index was **appended to an existing migration file** (`alter_tables_indexes.sql`). Per the corpus rule "migrations run once by filename" (`docs/maintenance-playbook.md`), **upgraded installs probably never get the index** (fresh installs get it from `scripts.sql`). The impact is performance only (❓ Q6).
8. **Security-relevant deltas (all 🫙):**
   - ecommerce add-to-cart now rejects a product with no price in the requested or default currency (`currencyId: invalid|notFound`).
   - Product page descriptions are tag-stripped and capped at 160 characters (`HtmlContents`, `PRODUCT_MAX_PAGE_DESCRIPTION_LENGTH`). This is SEO text normalization, **not** an XSS sanitizer.
   - ezyerp GL access is gated per admin role by API URI and per GL document type and warehouse (`AdminErpGlPermissionService`), and system-catalog edits are gated by the `/ezyerp/api/v1/gl-permissions/edit-system-catalog` permission.
   - No new anonymous or web-lane surface was found in any of the four plugins.
9. **Recommendation:** update the pins **together** (`ecommerce 1.6.2`, `ezypayment 0.2.6`, `accounting 0.3.9`, and `ezyerp 0.0.4` if ERP is in scope), but **only after a sandbox upgrade rehearsal** (§6). **Re-run the superapp/cockpit verification loop.** The order→stock, order→GL, voucher, and checkout-availability paths all changed in ways the previous loop never exercised.

---

## 2. Artifacts and method summary

All artifacts came from the official endpoint `https://ezyplatform.com/api/v1/released-projects/<name>/<version>/download?platformVersion=1.6.3` (HTTP 200). Latest versions were confirmed through `GET /api/v1/released-projects/<name>` (`latestVersion.name`).

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| ecommerce-1.6.0.zip | 10,992,649 | `944e93e20a03687f0b69078c8309b93a1c83c5a9223876474913121a3adedd0c` |
| ecommerce-1.6.1.zip | 11,018,136 | `a68ff9d4e6b40041484e8f28502af1d5e3b2cd724aa15267b975c8b11a08b85f` |
| ecommerce-1.6.2.zip | 11,025,534 | `2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d` |
| ezypayment-0.2.5.zip | 535,749 | `96c46c4e3529727a80de291942161c9eaca6f6b7d37d22db127a8c1a086f5cd6` |
| ezypayment-0.2.6.zip | 536,831 | `4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea` |
| accounting-0.3.8.zip | 1,440,408 | `9b0ce6da5ba64175a4a7aee9cc72405c038ce3e6a61b5f48389085f985fd960f` |
| accounting-0.3.9.zip | 1,748,739 | `a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d` |
| ezyerp-0.0.3.zip | 33,584,861 | `5f4c5c03a685841b65146b551819bc4ee7d4cea6d4ade1909cfc9511916e9d71` |
| ezyerp-0.0.4.zip | 38,211,047 | `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` |

Normalized inventory delta (recursive ZIP→JAR walk, version strings in jar names normalized to `VER`):

| Pair | Old entries | New entries | Added | Removed | Changed |
|---|---:|---:|---:|---:|---:|
| ecommerce 1.6.0→1.6.1 | 6,659 | 6,670 | 11 | 0 | 78 |
| ecommerce 1.6.1→1.6.2 | 6,670 | 6,678 | 8 | 0 | 43 |
| ecommerce 1.6.0→1.6.2 | 6,659 | 6,678 | 19 | 0 | 94 |
| ezypayment 0.2.5→0.2.6 | 411 | 411 | 0 | 0 | 24 |
| accounting 0.3.8→0.3.9 | 1,425 | 1,717 | 323 | 31 | 32 |
| ezyerp 0.0.3→0.0.4 | 7,745 | 11,632 | 3,887 | 0 | 286 |

These are artifact entry counts, not live route counts.

---

## 3. Per-plugin diff tables

### 3.1 ecommerce 1.6.0 → 1.6.1 → 1.6.2

| Area | Change | Introduced | Status | Evidence |
|---|---|---|---|---|
| Inventory SPI | New `org.youngmonkeys.ecommerce.manager.InventoryManager` (sdk) plus `AdminInventoryManager` and `WebInventoryManager`. API: `getInventoryManagerName()`, `getAvailableQuantityMap(Collection<ProductSizeColorKey>, long warehouseId)`, `adjustProductQuantity(...)`, `adjustProductQuantities(long adminId, long userId, String reason, List<AdjustProductQuantityModel>)`, `isExternalInventoryManaged()` | 1.6.1 | 🫙 | `javap` of `InventoryManager` |
| New internal events | `INTERNAL_EVENT_NAME_FETCH_INVENTORY_MANAGER="ecommerce_fetch_inventory_manager"`, `…FETCH_AVAILABLE_QUANTITIES="ecommerce_fetch_available_quantities"`, `…ADJUST_PRODUCT_QUANTITIES="ecommerce_adjust_product_quantities"`. Payload keys: `productKeys`, `warehouseId`, `adminId`, `userId`, `reason`, `items` | 1.6.1 (constants in `EcommerceConstants` 1.6.2) | 🫙 | `EcommerceConstants` constants, `InventoryManager` bytecode |
| New model | `AdjustProductQuantityModel` (`warehouseId, productId, sizeId, colorId, materialId, quantity`) | 1.6.1 | 🫙 | class inventory |
| Order validation | `OrderValidator` / `WebOrderValidator` / `AdminOrderValidator` call `inventoryManager.isExternalInventoryManaged()`. If true, they call `getAvailableQuantityMap(keys, warehouseId)` before the existing `notEnoughQuantityProductSizeColors` check | 1.6.1 | 🫙 | `OrderValidator` bytecode diff |
| Native stock appender | `AdminProductQuantityChangeFromOrderAppender.addDataRecord` returns immediately when `isExternalInventoryManaged()`. `CANCELLED_ORDER_STATUSES = {REJECTED, DELETED, INVALIDATED, EXPIRED}` | 1.6.1 | 🫙 | bytecode (`ifeq` after `isExternalInventoryManaged`) |
| ⚠️ Appender default | `defaultStarted()` override (`iconst_1`) **removed** from `AdminProductQuantityChangeFromOrderAppender` and `AdminWarehouseProductQuantityFromOperationHistoryAppender` | 1.6.1 | 🫙 | 1.6.0 `defaultStarted(): iconst_1; ireturn`; absent in 1.6.2 |
| Order lifecycle event | `OrderAction.EXPIRED` added. `OrderService.invalidateWaitingForPaymentOrderByShoppingCartIdIfExists` now returns the invalidated order id. `WebCheckoutController` / `WebApiCheckoutController` then fire `OrderActionEvent` (`fireOrderInvalidatedEvent(long)`). `AdminExpiredOrderAppender` now fires `OrderActionEvent` through `AdminEventHandlerManager` | 1.6.1 | 🫙 | bytecode diff |
| Variant-managed quantity | Products whose quantity is the sum of variants reject direct total edits (`quantityManagedByVariants`; message `quantity_managed_by_variants`) | 1.6.1 | 🫙 | strings + messages diff |
| Notifications | New `EcommerceContentTemplateRepository` (+Admin/Web). Notification services look the template up and **skip** the notification when it is missing (`skip notification to user: {}, admin: {}, template: {} not found`). `AdminUserOrderNotificationAppender` wraps each record in `try/catch(Exception)` and logs `notify order: {}, history: {} error`, so a bad record no longer aborts the batch | 1.6.2 | 🫙 | bytecode diff |
| Payment-request notification | `AdminOrderControllerService` skips the payment request when the order's user is missing (`skip payment request of order: {}, user: {} not found`) instead of building an empty `UserModel` | 1.6.2 | 🫙 | bytecode diff |
| Cart currency check | `WebCheckoutValidator.validateShoppingCartProductCurrency` throws `HttpBadRequestException {currencyId: invalid}` or `{currencyId: notFound}` when the currency is unknown or the product has no price in it | 1.6.2 | 🫙 | bytecode |
| Product SEO | `WebProductDetailsResponse.summary` added. `HtmlContents` strips `<[^>]*>` / `&nbsp;` and collapses whitespace. `PRODUCT_MAX_PAGE_DESCRIPTION_LENGTH = 160`; web `pageDescription` | 1.6.2 | 🫙 | strings + constants |
| Migrations | **No SQL change** (all admin `.sql` files are byte-identical 1.6.0↔1.6.2; 98 distinct `CREATE TABLE`) | — | 🫙 | md5 comparison |
| Settings keys | No new `ecommerce_*` setting keys (string-constant diff shows none) | — | 🫙 | constant-pool string diff |
| Routes | No new controller classes and no new route-path strings | — | 🫙 | class + string diff |
| Dependencies | `module.properties` unchanged (no plugin deps). `dependencies.xml` build reference bumped `ezyarticle 1.5.8→1.5.9`, but ecommerce bytecode has **0** references into `org/youngmonkeys/ezyarticle` | 1.6.2 | 🫙 | `dependencies.xml` diff + reference scan |

### 3.2 ezypayment 0.2.5 → 0.2.6

| Area | Change | Status | Evidence |
|---|---|---|---|
| Paywall gate | `WebPaymentRequiredValidator.validatePaymentRequired(userId)` now calls the new `getActivePaymentSubscription(userId)`. That method loads `getPaymentSubscriptionsByCreatorUserIdAndStatus(userId, "ACTIVATED", 100)` and returns the first where `isActiveSubscription` holds. Before, it checked only `getLatestPaymentSubscriptionByCreatorUserId`, so a newer non-active subscription (for example a pending renewal order) could hide an active one and cause a false HTTP 402 | 🫙 | bytecode diff |
| Event consumers | `WebDefaultValidateUserPaymentRequiredEventHandler` (event `validate_user_payment_required`, active when `isUseDefaultPaymentValidator`) uses the same validator, so other plugins asking this event get the new semantics | 🫙 | bytecode |
| API semantics | Controller `/api/v1/ezypayment` → `/subscriptions/latest` now returns the active subscription if one exists, otherwise the latest. `/subscriptions/active` uses the same active scan | 🫙 | `WebPaymentSubscriptionControllerService` diff + route strings |
| Repository | New `PaymentSubscriptionRepository.findByCreatorUserIdAndStatusOrderByIdDesc(long, String, Next)` | 🫙 | member diff |
| Migration | `ezypayment_payment_subscriptions` gets `INDEX index_creator_user_id_status_id (creator_user_id, status, id)`: in `scripts.sql` (fresh) and **appended to the existing `alter_tables_indexes.sql`** (upgrade) | ⚠️ 🫙 | SQL diff |
| Routes / settings / classes | 0 added, 0 removed classes. No new route strings or setting keys | 🫙 | inventory |
| Dependencies | `module.properties` `dependencies=ecommerce` unchanged. `dependencies.xml` build refs: ecommerce `1.5.6→1.6.1`, ezyarticle `1.5.5→1.5.8`, ezylogin `0.4.5→0.4.9`, ezymail `0.3.3→0.3.4` | 🫙 | diff |
| Binary compat | 0 unresolved ecommerce references against both 1.6.0 and 1.6.2 (admin and web) | 🫙 | compat checker |

### 3.3 accounting 0.3.8 → 0.3.9

| Area | Change | Status | Evidence |
|---|---|---|---|
| ⚠️ Destructive migration | New `resources/scripts/alter_drop_invoice_tables.sql` runs `DROP TABLE IF EXISTS accounting_voucher_invoices` and `DROP TABLE IF EXISTS accounting_invoices`. `alter_invoice_remove_fields.sql` is removed from the artifact. `scripts.sql` and `invoice_voucher_report.sql` no longer create these tables. `alter_tables_1.sql` no longer alters `accounting_voucher_invoices` | 🫙 | file diff (quoted in §8) |
| Removed classes | `AInvoice`, `AVoucherInvoice`, `AVoucherInvoiceId` and their repositories/services (31 removed entries) | 🫙 | inventory + strings `accounting_invoices` removed |
| New ledger catalog | `ledger.sql` creates `accounting_ledger_accounts` (code, parent, level, nature, leaf, regime, system_account, currency_tracking), `accounting_ledger_account_detail_rules`, `accounting_ledger_transfer_accounts`, `accounting_tax_rates` (tax_type, rate, rate_kind, effective_from/to), and `accounting_payment_terms`. **No INSERT/seed rows** | 🫙 | SQL |
| Distinct tables | 27 → 30 (−2 invoice, +5 ledger) | 🫙 | DDL count |
| Admin UI/API | Menus `ledger-accounts`, `ledger-account-detail-rules`, `ledger-transfer-accounts`, `tax-rates`, `payment-terms` (list/add/details/edit). 25 new templates. API base `/accounting/...` per resource | 🫙 | `menus.properties`, templates, route strings |
| New appenders | `accounting_ledger_accounts_index`, `accounting_payment_terms_index` (keyword indexers, exposed in the settings page) | 🫙 | `setting/index.html` diff |
| Extension hooks | `AdminALedgerCatalogManager`: `addRegime`, `addDetailType`, `setCurrentRegimeSupplier`, `addLedgerAccountUsageChecker`, `addLedgerAccountDetailRulesChangeListener`, `setSystemAccountEditableChecker`. Delete guards: `ledger_account_delete_error_has_transactions`, `…_system_account`, `ledger_account_error_has_children` | 🫙 | `javap`, messages |
| Tax vocabulary | Tax types `VAT, SPECIAL_CONSUMPTION, IMPORT, EXPORT, ENVIRONMENT`. Rate kinds `PERCENT, DIRECT, NOT_DECLARED, NOT_SUBJECT` | 🫙 | strings, messages |
| Dependencies | `module.properties` `dependencies=ecommerce` unchanged. `dependencies.xml` grew a large list (ezychat, ezycrm, ezydelivery, ezyoa, ezysupport, ezyaccount, ezypayment…), but bytecode references **only** `ecommerce` (139 admin / 10 web), the same as 0.3.8. The build file is a template and not a real runtime dependency | 🫙 | reference scan |
| Binary compat | 0 unresolved ecommerce references against 1.6.0 and 1.6.2 | 🫙 | compat checker |
| Corpus staleness | `docs/plugins/accounting.md` rows "Voucher↔invoice linking ✅" and "Invoices (document registry) ✅" are **obsolete for 0.3.9**. The "not statutory accounting / no chart-of-accounts" conclusion is now only partly true (catalog exists; posting lives in ezyerp) | — | doc lines 21–22, 161 |

### 3.4 ezyerp 0.0.3 → 0.0.4

| Area | Change | Status | Evidence |
|---|---|---|---|
| Size | +3,887 entries (0 removed). Admin controllers 114 → 210. Web controllers 6 → 6 | 🫙 | inventory |
| Tables | 104 → 148 distinct. `general-ledger.sql` adds 41 `ezyerp_gl_*` tables (documents/lines/taxes/offsets/sequences/histories/files, entries, period/year balances, closings, opening balances, branches + permissions + mappings, dimensions, budgets, bank accounts/statements, cash counts, fixed assets/units/changes, tools/allocations, prepaid expenses, allocations, costing periods/items, FX revaluation rates, default/item accounts, partner settings, migrations/mappings/records). `inventory-costing.sql` adds 4 (`ezyerp_inventory_costing_periods`, `ezyerp_stock_cost_layers`, `…_layer_consumptions`, `ezyerp_stock_cost_adjustments`) | 🫙 | SQL |
| Upgrade ALTERs | New `alter-tables-3.sql`: `ezyerp_e_invoices.gl_document_id` + index; `*_admin_type` columns (default `'ezy_admins'`) on attendance adjustments, overtime, business trips, shift changes, attendance days, e-invoices, integration services; `(updated_at,id)` indexes; `ezyerp_tax_declarations.branch_id` with the unique key **rebuilt** to include `branch_id`; `ezyerp_stock_document_items.system_quantity` **unsigned → signed**; `ezyerp_stock_documents.reason_type`. Existing CREATE files were edited to match (fresh-install path) | 🫙 | SQL diff |
| Routes | Admin route-path strings 375 → 705 (**+330, 0 removed**): `/gl-documents`, `/gl-books`, `/gl-opening-balances`, `/gl-cash-*`, `/gl-bank-*`, `/gl-sales-*`, `/gl-purchase-*`, `/gl-stock-*`, `/gl-fixed-assets`, `/gl-tools*`, `/gl-branches`, `/gl-dimensions`, `/gl-costing-periods`, `/gl-data-migration`, `/gl-payroll-accruals`, … | 🫙 | controller string scan (not live `/management/apis`) |
| Settings/appender keys | 86 new `ezyerp_gl_*` keys, 0 removed. Notable: `ezyerp_gl_regime`, `ezyerp_gl_start_date`, `ezyerp_gl_initialized_at`, `ezyerp_gl_base_currency_id`, `ezyerp_gl_fiscal_year_start_month`, `ezyerp_gl_multi_branch`, `ezyerp_gl_working_branch_id`, `ezyerp_gl_sales_revenue_trigger`, `ezyerp_gl_auto_post_generated_documents`, `ezyerp_gl_allow_post_without_required_details`, `ezyerp_gl_negative_cash_warning`, `ezyerp_gl_debt_limit_check`, `ezyerp_gl_payment_gateway_service_codes`, `ezyerp_gl_retail_customer_mode`, `ezyerp_gl_shipping_fee_account_role`, `ezyerp_gl_post_manual_avouchers` | 🫙 | string diff |
| New appenders (all `defaultStarted` inherited = OFF) | `AdminErpGlFromOrderHistoryAppender` (`ezyerp_gl_orders`, extends ecommerce `AdminAbstractOrderHistoryAppender`, calls `regenerate("ecommerce_orders", orderId)`), `AdminErpGlFromDeliveryOrderHistoryAppender`, `AdminErpGlDocumentFromSourceAppender`, `AdminErpGlBalanceRecalculationAppender`, plus 7 keyword indexers | 🫙 | `javap` |
| GL engine | Source generators (ecommerce order, stock document, partner payment, payroll/payroll batch/voucher, contract, fixed asset/depreciation/asset change, tool/allocation, prepaid, cost allocation, FX revaluation, VAT deduction, P&L / year-end / head-office profit transfer). Revenue triggers `ORDER_APPROVED`, `PAYMENT_COMPLETED`, `DELIVERY`, `INVOICE_ISSUED`. Posting rules (leaf-account, locked-period, required-details, negative-cash, debt-limit). Costing methods (simple, coefficient, ratio, order, project). Closing steps. Tax forms (VAT direct/deduction, CIT finalization) | 🫙 | class inventory under `ezyerp/admin/gl` |
| Regimes | `ezyerp/gl/regimes/tt133.json` and `tt99.json` in `ezyerp-sdk`. TT133 contains 123 accounts, 52 role accounts, 93 default accounts, 13 transfer accounts, 10 tax rates, and 5 report templates | 🫙 | JSON inspection |
| Data migration / export | `AdminErpGlMisaSmeDataMigrationSource`, `AdminErpGlGenericExcelDataMigrationSource`, `AdminErpGlMisaSmeExcelJournalExporter`, generic Excel journal exporter, CSV/Excel bank-statement formats | 🫙 | class inventory |
| Inventory SPI provider | `AdminErpFetchInventoryManagerEventHandler` returns `"ezyerp"` only if `ezyerp_inventory_opening_stock_imported_at > 0`. `AdminErpFetchAvailableQuantitiesEventHandler` honors `ezyerp_inventory_allow_negative_stock` and `ezyerp_inventory_online_order_warehouse_mode`. `AdminErpAdjustProductQuantitiesEventHandler` → `AdminErpStockAdjustmentService.adjustProductQuantities(adminId, userId, reason, items)` | 🫙 | `javap` |
| Order→stock | `AdminErpOrderActionStockEventHandler` (event = `OrderActionEvent` class name) → `AdminErpSalesStockService.processOrder(orderId)`. `AdminErpStockFromOrderHistoryAppender` / `…FromDeliveryOrderHistoryAppender` provide the history-driven path. The service uses 64-way `orderLocks`, reservations, issue/return documents, and cancelled-status sets | 🫙 | `javap` |
| Security | `AdminErpGlPermissionService` checks access per admin role by API URI (`/ezyerp/api/v1/gl-documents` + `/add`, `/{id}`, `/{id}/post`, `/{id}/unpost`), filters per GL document type and per warehouse, and gates system-catalog editing on `/ezyerp/api/v1/gl-permissions/edit-system-catalog` | 🫙 | `javap` |
| Dependencies | `module.properties` unchanged (admin `ecommerce,accounting,ezyarticle,ezycrm`; web adds `ezylogin,ezymail`). References into ezycrm/ezymail/ezyarticle are **identical** to 0.0.3 (130/83, 0/25, 2/2). The only ezyarticle class is `sdk/manager/PageFragmentManager`. Accounting refs 68 → 244 (admin), 0 → 12 (web). Ecommerce refs 179 → 262 | 🫙 | reference scan |

---

## 4. Cross-plugin impact

### 4.1 Binary compatibility matrix (🫙 symbolic-reference check)

Every class/field/method a consumer references in the provider's package was checked for existence in the provider's class/member inventory (including inherited members).

| Consumer (lane) | Provider | Unresolved refs | Meaning |
|---|---|---:|---|
| ezyerp 0.0.3 (admin) | ecommerce 1.6.0 | **7** | `AdjustProductQuantityModel` + 6 getters (in `AdminErpStockAdjustmentService`), so 0.0.3 was already built against 1.6.1 |
| ezyerp 0.0.3 (admin) | ecommerce 1.6.1 | 0 | |
| ezyerp 0.0.4 (admin) | ecommerce 1.6.0 | **7** | same 7 |
| ezyerp 0.0.4 (admin) | ecommerce 1.6.2 | 0 | |
| ezyerp 0.0.4 (admin) | accounting 0.3.8 | **478** | ledger catalog / tax rate / catalog-manager API |
| ezyerp 0.0.4 (web) | accounting 0.3.8 | **26** | |
| ezyerp 0.0.4 (admin+web) | accounting 0.3.9 | 0 | |
| ezypayment 0.2.5 / 0.2.6 | ecommerce 1.6.0 / 1.6.2 | 0 | all four combinations |
| accounting 0.3.8 / 0.3.9 | ecommerce 1.6.0 / 1.6.2 | 0 | all four combinations |
| ezyerp 0.0.4 | ezycrm / ezymail / ezyarticle | reference set identical to 0.0.3 | the 0.0.3 combination worked live |

**Implications:**
- The minimum coherent set is `ecommerce ≥ 1.6.1` + `accounting 0.3.9` + `ezyerp 0.0.4`.
- `ezypayment 0.2.6` and `accounting 0.3.9` are each individually compatible with ecommerce 1.6.0 and 1.6.2.
- ❓ The existing ezyerp 0.0.3 sandbox evidence (2026-12-07) does not record which ecommerce version was installed. If it was 1.6.0, the stock-adjustment path would have been latent-broken (Q2).

### 4.2 Order / stock flow (🫙 inferred from bytecode)

```
checkout (web/socket/admin) ─► OrderValidator
    └─ InventoryManager.isExternalInventoryManaged()?
         ├─ no  → native ProductSizeColorQuantity check (1.6.0 behavior)
         └─ yes → event ecommerce_fetch_available_quantities ─► ezyerp handler (warehouse mode, allow-negative)
order status change / invalidation / expiry ─► OrderActionEvent (new for INVALIDATED via checkout, EXPIRED via appender)
    └─ ezyerp AdminErpOrderActionStockEventHandler → AdminErpSalesStockService.processOrder(orderId)
order history rows ─► ecommerce_product_quantity_change_from_order (native; no-op if external; default OFF since 1.6.1)
                   └► ezyerp stock-from-order / gl_orders appenders (default OFF)
```

Key consequences:
- Before opening stock is imported in ezyerp, ecommerce stays on native stock (`fetch_inventory_manager` returns null). After import, ezyerp becomes the source of truth **immediately**, and native counters stop moving. Cut-over has to be planned, because native and ERP quantities can diverge before that point.
- `OrderActionEvent` is an in-process event on the lane that fires it. Web/socket checkout invalidation fires on the web/socket lane, but the ezyerp stock handler lives in the admin plugin. ❓ Whether web-lane invalidations reach ezyerp stock only through the history appender (that is, only after an admin starts it) is unverified (Q4).
- With every relevant appender default OFF, a fresh ERP install will not reserve or issue stock, or generate GL documents from orders, until an admin starts `ezyerp_stock_*` / `ezyerp_gl_orders` on the master node.

### 4.3 Payment flow

- ezypayment 0.2.6 changes only the subscription-gate semantics (§3.2). Checkout/payment callback classes are unchanged (24 changed entries are the validator/service/repository/controller-service plus build metadata).
- ezyerp GL reads payment state from ecommerce `OrderPaymentStatus` and has **no reference to ezypayment**. Gateway→account mapping is configuration (`ezyerp_gl_payment_gateway_service_codes`), and the `PAYMENT_COMPLETED` revenue trigger depends on ecommerce order payment status being set correctly by the gateway plugin.

### 4.4 Ledger flow

- accounting 0.3.9 owns the **catalog** (chart of accounts, tax rates, payment terms). ezyerp 0.0.4 owns **posting**: GL documents, entries, balances, and closings in `ezyerp_gl_*`.
- Two-way coupling with accounting vouchers:
  - GL cash/bank documents → `AdminAVoucherService.addVoucher/approveVoucher` (category `erp_gl_document`, notes `erp_gl_document_posted|unposted|deleted`). Accounting's existing `accounting_account_balance_change_from_voucher` appender therefore sees GL activity.
  - `ezyerp_gl_post_manual_avouchers` posts manual accounting vouchers into GL.
  - ❓ Whether the `erp_gl_document` category is excluded from that reverse sync, to prevent double counting, is unverified (Q8).
- The accounting invoice registry is removed. Nothing in ecommerce, ezypayment, or ezyerp references `accounting_invoices`, so there is no cross-plugin breakage. E-invoice data lives in `ezyerp_e_invoices` (now linked to `gl_document_id`).

### 4.5 Migrations and upgrade risk

| Risk | Plugin | Severity | Notes |
|---|---|---|---|
| Irreversible table drop | accounting 0.3.9 | **High** if invoice rows exist | Back up `accounting_invoices` / `accounting_voucher_invoices` first. There is no rollback layer (`docs/core-architecture.md`) |
| Index never applied on upgrade | ezypayment 0.2.6 | Low (performance) | Statement appended to an already-run file name |
| Fresh-install ALTER duplicates | ezyerp 0.0.4 | Low (noise) | `alter-tables-3.sql` re-adds columns that the edited CREATE files already contain. On the multi-project boot path failures are swallowed (`docs/core-architecture.md`, "runScript per-statement failure handling") → expect `can not run script file` log lines (Q7) |
| Unique-key rebuild | ezyerp 0.0.4 | Low–medium | `ezyerp_tax_declarations` drops/adds a unique key in one ALTER. It fails if duplicates already exist for the new key (impossible: the new key is a superset of the old) |
| Signedness change | ezyerp 0.0.4 | Low | `system_quantity` unsigned→signed allows negative stock-count deltas |
| Appender default flip | ecommerce 1.6.1+ | **Medium** for standalone shops | See §1 item 3 / Q3 |
| No version-constrained deps | all | **Medium** | Partial upgrades are not blocked (Q1) |

### 4.6 Does the superapp/cockpit loop need re-running?

**Yes.** The previous loop (ezyerp 0.0.3 on 2026-12-07; ecommerce/ezypayment on 1.6.0/0.2.5) exercised none of these new paths:
- the inventory SPI hand-off
- `OrderActionEvent` → ERP stock
- order → GL generation and posting
- GL → accounting voucher dual-write
- the accounting catalog seeded from TT133/TT99
- the ezypayment active-subscription gate
- the accounting invoice-table drop on a database that holds data

Counts in `docs/plugins/ezyerp.md` (701 admin routes, 104 tables) and in `docs/plugins/accounting.md` (27 tables, invoice features) will be stale after the upgrade.

---

## 5. Recommended pin updates

`scripts/plugin-versions.tsv` currently pins `ecommerce 1.6.0`, `ezypayment 0.2.5`, `accounting 0.3.8` (ezyerp is not in the manifest; earlier sandbox runs pinned it temporarily).

| Plugin | Recommendation | Preconditions |
|---|---|---|
| ecommerce | **Update 1.6.0 → 1.6.2** | Sandbox rehearsal. After upgrade, confirm the started state of `ecommerce_product_quantity_change_from_order` and `warehouse_product_quantity_from_operation` (start them explicitly if the stack relies on native stock). Fix the maintenance-playbook default-ON list |
| ezypayment | **Update 0.2.5 → 0.2.6** | After upgrade, check `SHOW INDEX FROM ezypayment_payment_subscriptions`. If `index_creator_user_id_status_id` is missing, add it manually (documented manual-DDL escape hatch) |
| accounting | **Update 0.3.8 → 0.3.9, gated** | `SELECT COUNT(*)` on `accounting_invoices` and `accounting_voucher_invoices` and dump them if non-zero. Required if ezyerp 0.0.4 is used |
| ezyerp | **0.0.4 only together with accounting 0.3.9 + ecommerce ≥1.6.1** | Upgrade order: ecommerce → accounting → ezyerp in one maintenance window. Do not add ezyerp to the default manifest until the GL init and order→stock/GL probes pass |
| ezyarticle | Out of scope (1.5.9 was released, and the 1.5.8 pin stays) | ecommerce/ezyerp reference only the unchanged `PageFragmentManager` (ezyerp) or nothing (ecommerce) |

Reason not to update blindly: three of the four changes (invoice-table drop, appender default flip, inventory hand-off) alter data or stock semantics silently, and none has been runtime-verified.

---

## 6. Runtime verification checklist (sandbox only; cheapest probe first)

Follow `docs/maintenance-playbook.md` (backup → rehearse → verify). Run every probe on the sandbox compose project, never the LOCAL one.

- [ ] **P0 baseline:** record module versions, `GET /api/v1/settings/data-appenders` (started flags), `ezy_run_script_histories` per module, route census (`/management/apis`), and table counts for `ecommerce_%`, `ezypayment_%`, `accounting_%`, `ezyerp_%`.
- [ ] **P1 accounting data guard:** `SELECT COUNT(*) FROM accounting_invoices; SELECT COUNT(*) FROM accounting_voucher_invoices;` and dump them before upgrading.
- [ ] **P2 upgrade in order:** ecommerce 1.6.2 → ezypayment 0.2.6 → accounting 0.3.9 → ezyerp 0.0.4, single node. Watch for `can not run script file` lines.
- [ ] **P3 migration history:** every new file (`alter_drop_invoice_tables.sql`, `ledger.sql`, `general-ledger.sql`, `inventory-costing.sql`, `alter-tables-3.sql`) appears exactly once. Check whether `alter_tables_indexes.sql` (ezypayment) re-ran, then `SHOW INDEX FROM ezypayment_payment_subscriptions` (answers Q6).
- [ ] **P4 tables:** accounting has 30 tables and no invoice tables; ezyerp has 148 tables.
- [ ] **P5 appender defaults:** compare the P0 vs post-upgrade started flags for the two ecommerce stock appenders. On a fresh 1.6.2 install, check they are OFF (Q3). Approve an order with them OFF and ON and compare `ecommerce_product_size_color_quantities`.
- [ ] **P6 route census:** expect +330 ezyerp admin route paths, 0 new ezyerp web controllers, and new accounting `ledger-*` / `tax-rates` / `payment-terms` routes. No route should disappear.
- [ ] **P7 ezypayment gate:** a user with one ACTIVATED unexpired subscription plus a newer WAITING one gets `validate_user_payment_required` → pass, and `/subscriptions/latest` returns the active one.
- [ ] **P8 cart currency:** add-to-cart with an unknown `currencyId` → 400 `{currencyId: notFound}`; with a product unpriced in that currency → 400 `{currencyId: invalid}`.
- [ ] **P9 GL init:** initialize GL with regime TT133. Expect 123 accounts in `accounting_ledger_accounts` (`regime` set, system accounts locked), 13 transfer accounts, and 10 tax rates. Try deleting a system account and expect a denial.
- [ ] **P10 inventory hand-off:** before opening stock import, checkout uses native stock (`fetch_inventory_manager` → null). Import opening stock, then checkout availability follows ERP balances; with `ezyerp_inventory_allow_negative_stock=false`, an oversell is rejected with `notEnoughQuantityProductSizeColors`.
- [ ] **P11 order→stock:** approve, invalidate, and expire orders. Check that ERP reservations, issues, and returns appear, both through the event (admin lane) and through the history appender (web-lane invalidation) (Q4).
- [ ] **P12 order→GL:** start `ezyerp_gl_orders`. For each `ezyerp_gl_sales_revenue_trigger` value, check that GL documents and entries are generated and balanced (sum debit = sum credit).
- [ ] **P13 GL↔voucher:** post a GL cash receipt → accounting voucher (`category=erp_gl_document`, approved); unpost → revoked. With `ezyerp_gl_post_manual_avouchers` enabled, check there is no duplicate GL entry for that voucher (Q8).
- [ ] **P14 permissions:** a non-super admin role without GL URI grants gets 403 on `/ezyerp/api/v1/gl-documents`, and warehouse-restricted roles only see their warehouses.
- [ ] **P15 notifications:** delete or disable an order notification template. The notification is skipped, the appender cursor keeps advancing, and there are no error loops.

---

## 7. Open questions to register

| # | Question | Why it matters | Cheapest probe |
|---|---|---|---|
| Q1 | Does the platform enforce any version compatibility between dependent plugins, or does a partial upgrade (ezyerp 0.0.4 + accounting 0.3.8) install and then fail lazily? | 478 unresolved refs; name-only `dependencies=` | Install that combination on a throwaway sandbox and hit `/ezyerp/api/v1/gl-*` |
| Q2 | Which ecommerce version ran under the 2026-12-07 ezyerp 0.0.3 sandbox evidence? | ezyerp 0.0.3 already needs ecommerce ≥1.6.1 for stock adjustment | Check sandbox `ezy_*` module records or the installed jar name |
| Q3 | Do the two ecommerce stock appenders keep their started state on upgrade, and are they OFF on a fresh 1.6.1+ install? | A standalone shop would silently stop decrementing stock | P5 |
| Q4 | Do web/socket-lane `OrderActionEvent`s reach the admin-lane ezyerp stock handler, or does ERP rely only on the history appender? | Stock reservation latency/consistency | P11 with the appender stopped vs started |
| Q5 | What happens to in-flight native stock when ezyerp takes over (opening-stock import)? Does the import read native quantities? | Cut-over correctness | P10 with pre-existing native quantities |
| Q6 | Is `ezy_run_script_histories` keyed by (module, file name), so that the ezypayment index appended to `alter_tables_indexes.sql` never applies on upgrade? | Rule "never edit a released migration" | P3 |
| Q7 | On a fresh ezyerp 0.0.4 install, do `alter-tables-3.sql` duplicate-column failures stop the script before later statements, and is a history row still written? | Silent partial migrations | Fresh install, then inspect logs and history |
| Q8 | Does `ezyerp_gl_post_manual_avouchers` exclude vouchers created by GL itself (`erp_gl_document`)? | Double counting in GL | P13 |
| Q9 | Are TT133/TT99 account lists and tax rates current for Vietnamese regulations (the TT99 file name suggests the newer enterprise regime; confirm against the official circulars)? | Statutory correctness; domain review, not platform behavior | Accountant review of `ezyerp/gl/regimes/*.json` |
| Q10 | Does 0.3.9 retain any UI or API that previously exposed invoices to accounting users, and do accounting reports that joined invoices still render? | Regression in accounting reports | Open accounting report pages after upgrade |

---

## 8. Evidence snippets

### 8.1 accounting 0.3.9 — `accounting/admin/plugins/accounting/resources/scripts/alter_drop_invoice_tables.sql`

```sql
DROP TABLE IF EXISTS `accounting_voucher_invoices`;

DROP TABLE IF EXISTS `accounting_invoices`;
```

### 8.2 ezypayment 0.2.6 — `ezypayment/admin/plugins/ezypayment/resources/scripts/alter_tables_indexes.sql` (diff vs 0.2.5)

```diff
+ADD INDEX `index_creator_user_id_status_id` (`creator_user_id`, `status`, `id`);
+
+ALTER TABLE `ezypayment_payment_subscriptions`
```

…and `scripts.sql`:

```diff
+    INDEX `index_creator_user_id_status_id` (`creator_user_id`, `status`, `id`),
```

### 8.3 ezypayment 0.2.6 — `WebPaymentRequiredValidator.getActivePaymentSubscription(long)`

```text
getstatic   PaymentSubscriptionStatus.ACTIVATED
invokevirtual PaymentSubscriptionStatus.toString
bipush      100
invokevirtual WebPaymentSubscriptionService.getPaymentSubscriptionsByCreatorUserIdAndStatus:(JLjava/lang/String;I)Ljava/util/List;
... stream().filter(this::isActiveSubscription).findFirst().orElse(null)
```

The 0.2.5 code was `getLatestPaymentSubscriptionByCreatorUserId(userId)` → `isActiveSubscription` → else `HttpPaymentRequiredException {payment: required}`.

### 8.4 ecommerce 1.6.0 vs 1.6.2 — `AdminProductQuantityChangeFromOrderAppender`

```text
1.6.0:  protected boolean defaultStarted();   0: iconst_1   1: ireturn
1.6.2:  (no defaultStarted override)
1.6.2:  protected void addDataRecord(OrderHistory);
          1: getfield inventoryManager
          4: invokevirtual AdminInventoryManager.isExternalInventoryManaged:()Z
          7: ifeq 11        // returns early when external inventory manages stock
1.6.2:  static {}: CANCELLED_ORDER_STATUSES = {REJECTED, DELETED, INVALIDATED, EXPIRED}
```

`AdminWarehouseProductQuantityFromOperationHistoryAppender` (`warehouse_product_quantity_from_operation`) follows the same pattern for `defaultStarted`. The core default is documented in `docs/core-architecture.md` §1.4: "`AdminDataAppender` ctor `defaultStarted()→FALSE`".

### 8.5 ecommerce 1.6.2 — `EcommerceConstants`

```java
public static final int PRODUCT_MAX_PAGE_DESCRIPTION_LENGTH = 160;
public static final String INTERNAL_EVENT_NAME_FETCH_INVENTORY_MANAGER = "ecommerce_fetch_inventory_manager";
public static final String INTERNAL_EVENT_NAME_FETCH_AVAILABLE_QUANTITIES = "ecommerce_fetch_available_quantities";
public static final String INTERNAL_EVENT_NAME_ADJUST_PRODUCT_QUANTITIES = "ecommerce_adjust_product_quantities";
```

### 8.6 ecommerce 1.6.2 — `OrderValidator` (diff vs 1.6.0)

```diff
+  private final org.youngmonkeys.ecommerce.manager.InventoryManager inventoryManager;
+  private java.util.Map<ProductSizeColorKey, java.math.BigInteger> getAvailableQuantityMap(java.util.Map<ProductSizeColorKey, java.math.BigInteger>);
+      invokevirtual InventoryManager.isExternalInventoryManaged:()Z
+      invokevirtual InventoryManager.getAvailableQuantityMap:(Ljava/util/Collection;J)Ljava/util/Map;
       ... ldc "notEnoughQuantityProductSizeColors"   (check retained, now fed by the map above)
```

### 8.7 ezyerp 0.0.4 — inventory provider and order→stock

```text
AdminErpFetchInventoryManagerEventHandler: returns "ezyerp" iff settingService.getInventoryOpeningStockImportedAt() > 0, else null
AdminErpOrderActionStockEventHandler.processEventData(OrderActionEvent):
    invokevirtual OrderActionEvent.getOrderId:()J
    invokevirtual AdminErpSalesStockService.processOrder:(J)V
  getEventName(): ldc class OrderActionEvent; Class.getName()
settings: ezyerp_inventory_online_order_warehouse_mode, ezyerp_inventory_allow_negative_stock,
          ezyerp_inventory_opening_stock_imported_at
```

### 8.8 ezyerp 0.0.4 — order→GL appender

```text
class AdminErpGlFromOrderHistoryAppender extends ecommerce AdminAbstractOrderHistoryAppender
  toDataRecord: AdminErpGlSourceDocumentService.isEnabled()
  addDataRecord: sourceDocumentService.regenerate("ecommerce_orders", orderHistory.getOrderId())
                 on error: log "generate gl documents of order: {} error"
  getAppenderNamePrefix(): "ezyerp_gl_orders"
  (no defaultStarted override → OFF)
```

### 8.9 ezyerp 0.0.4 — accounting hooks (`AdminErpGlLedgerCatalogConfig`, `AdminErpGlVoucherService`)

```text
AdminALedgerCatalogManager.addRegime / addDetailType / setCurrentRegimeSupplier /
  addLedgerAccountUsageChecker / addLedgerAccountDetailRulesChangeListener / setSystemAccountEditableChecker
AdminErpGlInitializationService → AdminALedgerAccountService.addLedgerAccount, updateLedgerAccountLeaf,
  AdminALedgerAccountDetailRuleService.addLedgerAccountDetailRule, AdminALedgerTransferAccountService.addLedgerTransferAccount,
  AdminATaxRateService.addTaxRate
AdminErpGlVoucherService: VOUCHER_CATEGORY = "erp_gl_document";
  approveDocumentVoucher → AdminAVoucherService.addVoucher / updateVoucher / approveVoucher(..., "erp_gl_document_posted")
  revokeDocumentVoucher  → revokeApprovalVoucher(..., "erp_gl_document_unposted")
```

### 8.10 Declared dependencies (`module.properties`, unchanged across versions)

```text
ezypayment admin/web: dependencies=ecommerce
accounting admin/web: dependencies=ecommerce
ezyerp admin:         dependencies=ecommerce,accounting,ezyarticle,ezycrm
ezyerp web:           dependencies=ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm
ecommerce:            (none)
```

---

## 9. Methodology (reproducible)

Paths are relative to an arbitrary working directory `$WORK`.

1. **Metadata:** `curl -s https://ezyplatform.com/api/v1/released-projects/<name>`, reading `latestVersion.name` and `updatedAt`.
2. **Download:** `curl -fL -o $WORK/<name>-<ver>.zip "https://ezyplatform.com/api/v1/released-projects/<name>/<ver>/download?platformVersion=1.6.3"`, then `sha256sum` (§2).
3. **Extract:** `unzip` each ZIP to `$WORK/x/<name>-<ver>/`. Unpack the project-owned jars (`<name>-sdk`, `<name>-admin-plugin`, `<name>-web-plugin`, `<name>-socket-plugin`) per lane into `$WORK/j/<name>-<ver>/<lane>/<jar>/`.
4. **Inventory diff (`diff.py`):** recursive `zipfile` walk into nested jars. Version tokens in jar file names are normalized to `VER`. Entries are compared by path and SHA-256, giving added/removed/changed counts (§2).
5. **Class parsing (`cp.py`):** a minimal JVM class-file reader that extracts the constant pool (class, field, method, and string refs), declared fields and methods, the superclass, and interfaces.
6. **Member diff (`members.py`):** declared-member add/remove per class between versions.
7. **String-constant diff (`strdiff.py`):** set difference of `CONSTANT_String` values per lane. Used for setting keys (`^ezyerp_…`), event names, route paths, and log messages.
8. **Binary compatibility (`compat.py`):** for each consumer class, every referenced class/field/method in the provider's package is resolved against the provider inventory, walking superclasses and interfaces. Unresolved references are counted per pair (§4.1).
9. **Bytecode diff (`jpdiff.sh`):** `javap -p -c -constants -cp <lane jars>`. Constant-pool indices are stripped, then `diff -u` runs between versions for specific classes (§8).
10. **Resources:** `diff` of `menus.properties`, `messages*.properties`, settings templates, `module.properties`, `dependencies.xml`, and every `resources/scripts/*.sql`. Distinct `CREATE TABLE IF NOT EXISTS` names are counted per artifact.
11. **Corpus cross-check:** `AGENTS.md`, `docs/verification-playbook.md`, `docs/core-architecture.md` (§1.4 appenders; migration runner notes), `docs/maintenance-playbook.md` (migrations run once by filename; default-ON appender list), `docs/open-questions.md`, `docs/plugins/{ecommerce,ezypayment,accounting,ezyerp}.md`, `docs/plugins/integration/commerce.md`, and `scripts/plugin-versions.tsv`.

**Not done:** no plugin was installed or upgraded, and no live route census, SQL query, or HTTP probe of the new versions was run. All runtime statements are open (§6, §7).
