# accounting

Business accounting — in reality a **programmable financial kernel**: entity-polymorphic accounts with per-currency balances, a voucher workflow with multi-step approval, double-entry-shaped ledger entries, transfers, quantity (non-money) accounting, fixed-cost management, **a JavaScript formula engine that other plugins register pricing logic into**, and a daily/weekly/monthly/annual reporting lattice in two dimensions (money + quantity).

- **Marketplace version on core 1.6.1:** `0.3.8` · **Verified:** 2026-11-30 on sandbox (dep ecommerce — active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL; live endpoint probes with admin token.

---

## December 2026 release delta — `0.3.9` (mixed: 🫙 artifact-only + partial ✅ runtime)

Marketplace latest is now `0.3.9`; the verified deep-dive below remains the `0.3.8` baseline. `0.3.9` changes the model materially:

- adds ledger master-data/catalog surfaces: ledger accounts, account detail rules, transfer accounts, tax rates, and payment terms;
- normalizes tables around `id` primary keys while retaining old composite keys as unique keys (vendor release-note claim, consistent with the artifact shape);
- **drops `accounting_voucher_invoices` and `accounting_invoices` explicitly and removes their entity/repository/service classes** — with no evidence of data migration. Treat old invoice-registry rows as at risk and dump them before upgrade.

The new ledger catalog is not seeded by accounting's own SQL. EzyERP `0.0.4` supplies regime catalogs and initialization logic, suggesting a new boundary: accounting owns shared financial catalog/voucher primitives while EzyERP drives Vietnamese GL configuration and operations.

Runtime cockpit evidence on 2026-12-10 partially confirms that boundary: EzyERP GL initialization populated the sandbox chart, and posting an ERP GL document created an approved accounting voucher. Manual voucher add→approve also still passes. However, accounting's own voucher→ledger appender advanced/logged conversion yet wrote zero `accounting_ledger_entries` rows; the accepted-entry-type registration mechanism is unresolved. The invoice-table DROP migration and upgraded-data impact remain unverified. See [../research/runtime-cockpit-release-verification-2026-12-10.md](../research/runtime-cockpit-release-verification-2026-12-10.md).

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Entity-polymorphic accounts | ✅ | `accounting_accounts` (`entity_type`/`entity_id` + `account_type`) — any plugin entity (user, admin, shop, anything) can hold accounts; probe `GET /accounts` → 200 |
| Per-currency balances | ✅ | `accounting_account_balances` keyed `account_id`+`currency_id`; `balance char(85)` — **decimal-as-string money columns throughout, never float** |
| User balance inquiry | ✅ | probe `GET /users/1/balance` → 200 `{"balance":0,...formattedBalanceIncludeSymbol:"$0"}` — multi-format currency rendering built in |
| **Accounting vouchers (avouchers) with approval workflow** | ✅ | 9 routes: add/update/`approve`/`reject`/`revoke-approval`/`cancel` — full state machine; `accounting_vouchers` carries `approved_by_admin_id`+`approved_at`, `issue_date`, `review_notes`; audit in `voucher_histories` |
| Voucher money movement shape | ✅ | voucher row = `from_entity_type/id` → `to_entity_type/id` + `for_entity_type/id` (on-behalf-of third party!) + `order_id` + `currency_id` + `amount` — **polymorphic three-party voucher model**; `change_account_balance` flag + `change_account_type` control whether the voucher mutates balances |
| Voucher↔invoice linking | ✅ | `accounting_voucher_invoices` join table (`voucher_id`+`invoice_id`) — vouchers can carry multiple invoice documents |
| Invoices (document registry) | ✅ | `accounting_invoices` — `shop_id`, `order_id`, `parent_id` (corrective-invoice chains), `url` (the document itself is external/uploaded) — **a registry of invoice documents, not an invoice generator** |
| Ledger entries | ✅ | `accounting_ledger_entries` with `entry_type`, `operation` (direction), `from_source_type/id` polymorphic origin, `processed_at` processing pipeline; cancel route + admin page `ledger-entries/{id}` |
| **Account balance changes — tracked mutation pipeline** | ✅ | `accounting_account_balance_changes` (24 cols): target account + `operation` + `amount` + **resulting `to_account_balance` snapshot** + `failed_reason`/`logs` processing diagnostics + `payment_history_id` linkage to payment flow + `last_process_at`/`processed_at` — a processed-queue mutation model, cancel-able (`POST .../cancel`), history-audited |
| **Transfers between accounts** | ✅ | `accounting_transfers` (28 cols): full `from_account_*`/`to_account_*` (type+id+operation each side) + **both resulting balance snapshots** + same processed-queue/failure-log shape as balance changes; `GET /transfers` probe → 200 |
| **Quantity accounting (non-money)** | ✅ | `accounting_quantity_changes` — `change_value bigint` per entity with the same from-source polymorphism and processing pipeline; **the same ledger machinery tracks countable units** (liters, kWh, items?) alongside money |
| **JavaScript formula engine** | ✅ | probe `GET /formulas` → live data: `formula` column holds **actual JavaScript** — e.g. seeded `shipping_rate_calculation` is a multi-branch `if (weightInKg < 10) { 23000; } else if...`; `variables` comma-list binds inputs; `net_profit_calculation` uses `(revenue \|\| 0)` JS-defaulting idioms |
| **Per-user/per-admin formula overrides** | ✅ | `accounting_user_formulas` (`user_type` user/admin polymorphic, `formula_id`, own `formula`+`variables` copy, `for_source_type/id` scoping) + routes `PUT /formulas/{id}/users/{userId}/formula` `/admins/{adminId}/formula` — **individual customers get bespoke pricing logic**; full history audit on both global and per-user formulas |
| **Plugin-registered formulas** | ✅ | `created_using_plugin` column — probe shows formulas seeded by `ezydelivery` (`shipping_rate_calculation`, `delivery_order_fixed_cost` = `weightInKg*11000`, `seller_commission_rate_calculation_per_customer_delivery_order_item`) and `accounting` itself (profit calcs) — **the formula engine is the cross-plugin pricing bus** |
| Fixed costs with approval | ✅ | `fixed-costs` CRUD + `accounting_fixed_cost_amounts` — monthly amounts (`for_year`/`for_month`) per cost with own `status`/approval/`issue_date` — recurring-expense bookkeeping feeding the profit formulas (`fixedCost` variable) |
| **Reporting lattice: daily/weekly/monthly/annual × financial/quantity** | ✅ | 8 report tables — `*_financial_reports` (amount per currency) + `*_quantity_reports` (quantity) each at 4 time grains; `report_type`+`entity_type`/`entity_id` polymorphic — pre-aggregated OLAP-style cubes; `weekly-reports`, `weekly-report-for-entities` + monthly/annual/daily equivalents = 8 read endpoints |
| Report display configuration | ✅ | `PUT /settings/displayed-report-data-fields` + `/displayed-user-report-data-fields` — admin-configurable report field layouts |
| Admin/employee vs user accounting views | ✅ | separate `/users` (end-user accounts incl. seeded `unknown_customer`, `chat-bot`) and `/employees` (admin-side actors) list endpoints — both probed 200 |
| Full audit layering | ✅ | 7 `*_histories` tables (vouchers, transfers, balance-changes, formulas, user-formulas, fixed-costs) — every mutable financial artifact carries append-only history |
| Scale | measured | 45 admin API routes + 26 admin page routes; 27 tables, 303 columns |
| Extension points (SPI) | 🫙 artifact-only | JAR carries `AVoucherHandler`/`AVoucherHandlerManager`/`AVoucherEntityHandler` + implementations `PaymentAVoucherHandler`/`DebtAVoucherHandler`/`ConsolidatedDebitAVoucherHandler`/`GeneralPaymentAVoucherHandler` + `AccountingTransactionProcessor` — a voucher-type handler SPI; not runtime-probed |
| Voucher entity search | ✅ routes | `GET /avouchers/entities/search?keyword=` → 200 `[]` — entity picker across polymorphic types |

### What accounting does NOT do

| Gap | Status |
|---|---|
| Vietnamese e-invoice / red-invoice (hóa đơn điện tử) integration | ❌ — no tax-authority fields, no VAT columns, no e-invoice provider hooks anywhere in the 27 tables; invoices are just document URLs. External-provider territory per OQ-35 |
| General-ledger chart of accounts (accounting-standard CoA) | ❌ — no `parent_account`/account-code hierarchy; `account_type` is a flat varchar label. This is **operational money movement, not statutory bookkeeping** |
| Auto-voucher generation from ecommerce orders | ❓ — voucher `order_id` linkage exists and `AVoucherHandler` SPI is packaged, but no end-to-end order→voucher flow verified |
| Formula evaluation engine details | ❓ — JS syntax confirmed in data, but which engine (Nashorn/GraalJS/custom) and what sandboxing applies unverified |
| Report aggregation trigger | ❓ — report tables exist but what populates them (appender/scheduler vs on-demand rollup) unverified |

---

## Complete endpoint inventory

All 45 admin API routes (runtime-extracted, deduped) + 26 admin page routes. **No web-lane API routes registered on the sandbox** — accounting exposes no end-user API surface despite shipping a web-plugin module (the web-plugin carries the shared SDK + services consumed by other plugins' web lanes, not routes of its own). Admin mount prefix `/accounting/api/v1/`; admin pages under `/accounting/`.

### Vouchers (9)

| Method+Path | Purpose |
|---|---|
| `POST /avouchers/add` | create voucher |
| `GET /avouchers` | list/search vouchers (probe → 200 pagination envelope) |
| `GET /avouchers/entities/search` | polymorphic entity picker for voucher parties |
| `PUT /avouchers/{id}` | update voucher |
| `PUT /avouchers/{id}/approve` · `/reject` · `/revoke-approval` · `/cancel` | the approval state machine |

### Accounts + balances (6)

| Method+Path | Purpose |
|---|---|
| `GET /accounts` | list accounts across entities |
| `GET /account-balance-changes` | mutation queue list |
| `POST /account-balance-changes/{id}/cancel` | cancel a pending mutation |
| `GET /account-balance-changes/{id}/histories` | mutation audit |
| `GET /users` · `GET /users/{userId}/balance` | user accounts + balance inquiry |
| `GET /employees` | admin/employee actor list |

### Ledger + transfers + quantities (5)

| Method+Path | Purpose |
|---|---|
| `GET /ledger-entries` | ledger entry list (probe → 200) |
| `POST /ledger-entries/{id}/cancel` | cancel entry |
| `GET /transfers` | transfer list |
| `GET /quantity-changes` | quantity mutation list |

### Fixed costs (4)

`POST /fixed-costs/add` · `GET /fixed-costs` · `PUT /fixed-costs/{id}` · `DELETE /fixed-costs/{id}`

### Formulas (11)

| Method+Path | Purpose |
|---|---|
| `GET /formulas` · `GET /formulas/{id}` · `PUT /formulas/{id}` | formula CRUD |
| `PUT /formulas/{id}/display-name` | rename |
| `GET /formulas/{id}/histories` | global-formula audit |
| `GET /formulas/{id}/users` | who has overrides |
| `GET/PUT /formulas/{formulaId}/users/{userId}/formula` | per-user override read/write |
| `GET /formulas/{formulaId}/users/{userId}/histories` | per-user audit |
| `GET/PUT /formulas/{formulaId}/admins/{adminId}/formula` | per-admin override |
| `PUT /formulas/{formulaId}/users/formula` | bulk/default user-formula write |

### Reports + settings (10)

`GET /daily-reports` `/weekly-reports` `/monthly-reports` `/annual-reports` (aggregate series) + `GET /daily-report-for-entities` `/weekly-report-for-entities` `/monthly-report-for-entities` `/annually-report-for-entities` (per-entity cuts) + `PUT /settings/displayed-report-data-fields` `/displayed-user-report-data-fields`

### Admin pages (26)

`/accounting/overview` (probe → 200) · `/accounts` `/accounts/{id}` · `/account-balance-changes` `/{id}` · `/avouchers` `/add` `/{id}` `/{id}/edit` · `/employees` `/{username}` · `/fixed-costs` `/add` `/{id}` `/{id}/edit` · `/formulas` `/{id}` · `/ledger` · `/ledger-entries/{id}` · `/quantity-changes` `/{id}` · `/settings` · `/transactions` `/{id}` · `/users` `/{username}`

---

## Entity model — 27 tables, 303 columns, with relationships

Extracted from sandbox `information_schema` (key columns; `_histories` tables audit parent entities):

**Accounts & balances:**
- **`accounting_accounts`** (7) — `entity_type`/`entity_id` (MUL) polymorphic owner + `account_type` — one entity can hold several typed accounts (e.g. a user's `CASH`/`DEBT` split, exact type vocabulary unverified).
- `accounting_account_balances` (6) — `account_id`+`currency_id` composite grain; `balance char(85)` — **money is decimal-as-string everywhere in this plugin** (precision-safe, currency-aware formatting at the API layer).
- `accounting_account_balance_changes` (24) — the mutation pipeline row: target `to_entity_type/id`+`to_account_type/id`, `operation` (direction), `amount`, **`to_account_balance` post-mutation snapshot**, `failed_reason`+`logs` diagnostics, `payment_history_id` (→ payment plugin linkage), `last_process_at`/`processed_at` queue timing. Cancellable, history-audited (`account_balance_change_histories` — no `id` PK, pure append log keyed `account_balance_change_id`).

**Vouchers & invoices:**
- **`accounting_vouchers`** (27) — the central document. Three party roles: `from_entity_type/id` (payer), `to_entity_type/id` (payee), `for_entity_type/id` (third party the voucher is issued on behalf of) — all polymorphic varchars. `voucher_type` (MUL) selects the handler SPI implementation; `order_id`+`currency_id` commerce linkage; `reference_number` external-document key; dual actor columns `added_by_admin_id`/`added_by_user_id` + `approved_by_*`; `change_account_balance` flag + `change_account_type` decide whether approval mutates balances; `issue_date` the accounting date vs `created_at` the system date; `status` workflow state.
- `accounting_voucher_invoices` (4) — voucher↔invoice join.
- `accounting_invoices` (6) — document registry: `shop_id`, `order_id`, `parent_id` (**corrective/cancel-invoice chains**), `category_name`, `url` — the artifact lives outside the table.
- `accounting_ledger_entries` (17) — `entry_type`+`operation` directional entries, `from_source_type/id` polymorphic origin, `processed_at` — entries are the post-processing record while balance-changes are the pre-processing queue.
- **`accounting_transfers`** (28) — symmetric double-sided movement: full `from_account_type/id/operation` and `to_*` mirror, **both post-transfer balance snapshots** (`from_account_balance`/`to_account_balance`), same queue/failure/audit shape as balance-changes.

**Quantity accounting:**
- `accounting_quantity_changes` (15) — mirrors the money pipeline but `change_value bigint` (integer units) per `entity_type/id`, `change_type` vocabulary; feeds the `*_quantity_reports` cubes.

**Fixed costs:**
- `accounting_fixed_costs` (10) — `shop_id` scoped, `for_entity_type/id` optional allocation, `category_id`, free-text `content`.
- `accounting_fixed_cost_amounts` (15) — monthly amounts: `for_year`+`for_month` (both MUL) per `fixed_cost_id`, own approval workflow + `issue_date` — so fixed costs are **declared once, amount-ed monthly, approved individually**.

**Formula engine:**
- **`accounting_formulas`** (10) — `name` UNI machine key, `display_name` UNI, `formula` mediumtext (**JavaScript source**), `variables` comma-list, `created_using_plugin` (MUL) the owning plugin — formulas are shared infrastructure other plugins register into.
- `accounting_user_formulas` (12) — `user_type` (`user`/`admin` polymorphic) + `user_id` + `formula_id` + optional `for_source_type/id` scoping + own `formula`/`variables` copy — per-actor overrides, fully audited.
- `accounting_formula_histories` / `accounting_user_formula_histories` — versioned audit of every formula edit.

**Reporting lattice (8 tables, uniform shape):** `accounting_{daily,weekly,monthly,annual}_{financial,quantity}_reports` — grain column (`report_day` date / `report_week` date / `report_month char(7)` / `report_year int`) + `report_type` + `entity_type`/`entity_id` + (`currency_id`+`amount` | `quantity`). Pre-aggregated cubes — the 8 read endpoints are pure lookups.

**Relationship style:** platform standard — no FK constraints; logical references by id with `(entity_type, entity_id)` polymorphic pairs. The `payment_history_id` columns imply an integration contract with the payment flow; `order_id` ties vouchers/invoices to ecommerce orders.

## Integration surfaces

- **Admin APIs:** the complete inventory above — automation-complete for voucher ops, balance ops, formula management, report extraction.
- **Web APIs:** none registered (❌ verified absence — web lane carries services, not routes).
- **Admin pages:** 26 pages — full back-office UI incl. overview dashboard.
- **Voucher-type handler SPI:** `AVoucherHandler`/`AVoucherHandlerManager` (artifact-only) — plugins can register voucher semantics; packaged implementations cover payment/debt/consolidated-debt/general-payment voucher types.
- **Settings keys:** the two `displayed-*-report-data-fields` keys verified as write endpoints; exact key vocabulary unverified (batched into OQ-55).

## Composable behaviors

- **Depends on** ecommerce (orders, currencies, shops).
- **Provides the platform's money-movement kernel:** ezydelivery depends on it and — verified live — **seeds its shipping-rate/commission/fixed-cost formulas into `accounting_formulas`** with `created_using_plugin='ezydelivery'`, then per-customer shipping-rate overrides ride on `accounting_user_formulas`. The formula engine is the **cross-plugin pricing bus**: any plugin can register named calculation logic and let operators or end-users override it.
- The entity-polymorphic account model means any plugin's objects (users, shops, admins, collaborators) can carry balances without schema changes — ezydelivery user balances (`balance` in the delivery-users API) are accounting accounts.
- `payment_history_id` on mutations and transfers implies the payment plugins write through this pipeline — money in/out of the platform converges here.

## Known gaps + open questions

- **Not statutory accounting:** no chart-of-accounts hierarchy, no journal/ledger double-entry pairing verification, no tax/VAT/e-invoice shape — this is operational money movement + reporting, not a compliance bookkeeping system. Vietnamese red-invoice needs remain external (OQ-35 territory).
- Formula evaluation engine (Nashorn? GraalJS? custom parser?) and its sandboxing unverified — **security-relevant if formulas are operator-editable JS**; already registered as OQ-22.
- What auto-generates vouchers/ledger entries from commerce activity — **refined 2026-12-04:** automation machinery exists but is mostly off by default. Artifact review found order→ledger, order→quantity, voucher→ledger, voucher→balance-change, and reporting appenders; the full-install core-1.6.3 sandbox exposed 24 accounting-prefixed appenders with only 3 started at rest, and start/stop/restart control worked live. Therefore the earlier zero-row order-cycle observation means the relevant pipelines were not started, not that the kernel is empty. Settings keys include the public misspelling `accounting_aleadger_entry_*` — use it verbatim; do not “correct” it to `aledger`. The formula engine is Mozilla Rhino, and script/formula editing must be treated as privileged server-side code execution. End-to-end ledger creation after explicitly starting the order appenders remains unverified.
- Report-cube population mechanism (scheduled appender vs transaction-time rollup) unverified — check data-appenders list (cheap).
- `account_type`/`voucher_type`/`entry_type`/`operation` vocabularies unextracted — enum values live in bytecode.
- No web-lane API despite a web-plugin module — whether end-users ever see their own balance/vouchers through a first-party page unverified (account pages may render it through ecommerce/ezyaccount instead).

## Evidence log — 2026-11-30

1. Complete route extraction: 45 admin API routes + 26 admin page routes from live route registrations (deduplicated, listed in full above); **zero** web-lane API routes for accounting in the web extraction.
2. Schema extraction: 27 tables, 303 columns, from sandbox `information_schema` — table/column details above.
3. `GET /accounting/api/v1/formulas` → 200 live data: 6 seeded formulas incl. `net_profit_calculation` (JS `(nominalRevenue || 0) - (expense || 0) - (fixedCost || 0) - (tax || 0)`) and 3 formulas with `createdUsingPlugin:'ezydelivery'` (incl. tiered `shipping_rate_calculation` in full JavaScript `if/else` syntax).
4. `GET /accounting/api/v1/users/1/balance` → 200 `{"balance":0,"formattedBalanceIncludeSymbol":"$0"}`; `/users`, `/employees`, `/avouchers`, `/accounts`, `/ledger-entries`, `/transfers`, `/quantity-changes`, `/daily-reports`, `/avouchers/entities/search`, `/formulas/1/users` all → 200 with pagination envelopes.
5. Admin page `/accounting/overview` → 200 authenticated.
6. Money columns are `char(85)` decimal-as-string across all tables — verified in schema, consistent with formatted-currency API responses.

[Back to the plugin index](README.md)
