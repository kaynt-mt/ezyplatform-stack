# Upstream release inventory — 2026-12-10

**Track B — evidence / mechanism / gap.** Point-in-time upstream drift inventory for the December 2026 EzyPlatform release wave. Marketplace/API metadata and byte-level artifact diffs are evidence of what shipped; they are **not runtime proof**. Runtime verification must happen on the isolated sandbox per [../verification-playbook.md](../verification-playbook.md).

## Scope and method

Reviewed 2026-12-10 UTC against core **1.6.3**:

1. Queried the public marketplace catalog `GET https://ezyplatform.com/api/v1/market/items?limit=100&lang=en` and the public skill library `GET https://ezyplatform.com/api/v1/skill-library/skills?limit=100` with an explicit user agent.
2. Checked the public EzyPlatform download page/Guide references: the core platform still advertises **1.6.3**; this wave is module/skill/tooling drift, not a core upgrade.
3. Compared `latestVersion.name` and `latestVersion.updatedAt` with [`scripts/plugin-versions.tsv`](../../scripts/plugin-versions.tsv), [`docs/plugins/README.md`](../plugins/README.md), and [`upstream.lock.json`](../../upstream.lock.json).
4. Downloaded exact free artifacts through `/api/v1/released-projects/<name>/<version>/download?platformVersion=1.6.3` and compared ZIP entries, migration SQL, metadata, and class inventories/bytecode. Artifact findings below are marked 🫙.

## Release-wave inventory since 2026-12-01

| Marketplace `latestVersion.updatedAt` | Package | Latest | Coverage before this research cycle | Modules |
|---|---|---|---|---|
| 2026-12-09 15:55 UTC | `ezyerp` | `0.0.4` | `0.0.3` deep-dived outside manifest | web-plugin, admin-plugin |
| 2026-12-09 12:35 UTC | `accounting` | `0.3.9` | manifest pinned `0.3.8` | web-plugin, admin-plugin |
| 2026-12-09 08:07 UTC | `elearning` | `0.8.7` | paid, artifact unavailable without purchase | theme, web-plugin, admin-plugin |
| 2026-12-09 08:07 UTC | `ecommerce` | `1.6.2` | manifest pinned `1.6.0` | web-plugin, socket-plugin, admin-plugin |
| 2026-12-08 15:13 UTC | `ezyarticle` | `1.5.9` | manifest pinned `1.5.8` | web-plugin, socket-plugin, admin-plugin |
| 2026-12-07 08:15 UTC | `ezypayment` | `0.2.6` | manifest pinned `0.2.5` | web-plugin, admin-plugin |
| 2026-12-06 14:20 UTC | `ezyplatform-app` | `0.0.2` | cataloged only; not deep-dived | non-module desktop/tool deliverable |
| 2026-12-04 01:49 UTC | `ezyplatform-backup` | `0.0.5` | CLI/artifact analyzed; no live pull/PITR rehearsal | non-module backup server |
| 2026-12-04 01:05 UTC | `ezyoa` | `0.4.4` | manifest already current | web-plugin, admin-plugin |
| 2026-12-03 13:27 UTC | `ezychat` | `0.4.1` | manifest already current | web-plugin, socket-app, socket-plugin, admin-plugin |
| 2026-12-03 11:38 UTC | `ezysupport` | `0.6.4` | manifest already current | web-plugin, admin-plugin |
| 2026-12-03 09:58 UTC | `ezylogin` | `0.4.9` | manifest already current | web-plugin, admin-plugin |
| 2026-12-03 09:41 UTC | `graphql` | `0.3.3` | manifest already current | web-plugin, socket-plugin, admin-plugin |
| 2026-12-02 02:51 UTC | `file-manager` | `0.0.2` | `0.0.1` deep-dived outside manifest; version drift noted but not fully re-analyzed | web-plugin, admin-plugin |
| 2026-12-01 04:23 UTC | `mail-server` | `0.0.1` | deep-dived outside manifest | web-plugin, socket-plugin, admin-plugin |

`elearning` is paid (`$25` catalog price), so this repository cannot inspect its artifact without purchase/download permission. Treat its marketplace description as vendor marketing until separately verified.

## Skill-library drift

`upstream.lock.json` tracks skill ids through `1680`. The public skill library now has 14 items; these are new since that sync:

| Updated | Id | Slug | Title |
|---|---:|---|---|
| 2026-12-07 10:02 UTC | 1699 | `to-chuc-cong-viec-ai-tiet-kiem-token` | Tổ chức công việc AI tiết kiệm token |
| 2026-12-08 01:42 UTC | 1700 | `chuyen-website-wordpress-sang-ezyplatform` | Chuyển website WordPress sang EzyPlatform |
| 2026-12-09 04:45 UTC | 1705 | `dung-video-capcut-theo-mau` | Dựng Video CapCut Theo Mẫu |

All three were listed as free/unlocked in the public API at inventory time. Artifact analysis is complete: `1699` and `1700` are now pinned/vendored with documented overrides, while `1705` is catalog-only and deliberately excluded as non-EzyPlatform CapCut tooling. Full evidence: [content-skills-release-research-2026-12-10.md](content-skills-release-research-2026-12-10.md).

Tooling drift outside the marketplace catalog: the AgentKit installer script at `https://agentkit.best/install.sh` changed even though the pinned stable CLI remains `3.3.2`. The refreshed installer still pins the same stable version and verifies a signed release chain; after updating `agentkit.installer_sha256`, full sync passed with licensed engineer+marketing kits and produced 181 deduplicated skills. Treat this as a reviewed supply-chain pin refresh, not an AgentKit feature upgrade.

## Highest-impact artifact findings awaiting runtime verification

The detailed per-plugin class/resource/SQL/bytecode evidence for the commerce chain is in [commerce-chain-release-research-2026-12-10.md](commerce-chain-release-research-2026-12-10.md). This file is the prioritized cross-release summary.

### EzyERP `0.0.3` → `0.0.4` — very large general-ledger expansion 🫙

Artifact diff evidence:

- SDK jar: **+1173 classes, -0**; admin plugin jar: **+957 classes, -0**; web plugin jar: **+414 classes, -0**.
- New migration SQL: `general-ledger.sql`, `inventory-costing.sql`, and `alter-tables-3.sql`; several existing attendance/e-invoice/integration/inventory/payroll/tax scripts changed.
- `menus.properties` adds roughly 250 accounting routes/menu entries under `erp_accounting`, including cash/bank receipts and payments, purchase/sales vouchers, branch accounting, opening balances, entries, period closing, fixed assets, prepaid expenses, cost allocation, budgets, books/ledgers, financial and management reports, stock documents, payroll accruals, and inventory costing.
- `resources/templates/ezyerp/accounting/` adds **142 HTML templates** across those general-ledger and inventory-costing screens.
- `dependencies.xml` now aligns with `accounting 0.3.9`, `ecommerce 1.6.2`, `ezyarticle 1.5.9`, `ezypayment 0.2.6`, and the other current commerce-chain versions.

Official release notes (vendor statement, corroborated at artifact level but not runtime-verified): this is a full Vietnamese double-entry general-ledger subsystem, initialized for Circular 133/2016 or Circular 99/2025, with account catalogs, cash/bank/purchase/sales/stock/asset/payroll/tax/costing documents, posting/unposting, period locking, branch accounting, opening balances, multi-currency, debt aging/credit limits, financial/management reports, and automatic document creation from warehouse, payroll, insurance, ecommerce, contract-payment, and e-invoice events. The notes also say **the Accounting plugin is now a required dependency and must be installed/activated before upgrading**.

Additional artifact evidence from symbolic-reference and bytecode analysis:

- `ezyerp 0.0.4` has **478 unresolved symbolic references when paired with accounting 0.3.8** and zero against 0.3.9; it also requires ecommerce 1.6.1+ for `AdjustProductQuantityModel`. Dependency declarations name plugins without minimum versions, so the platform may not block an incompatible partial upgrade.
- The release adds about **45 new tables** and **330 new admin route strings**, but no new web-lane controllers. Its new GL/order/inventory appenders are default-off.
- EzyERP claims the ecommerce inventory SPI only after opening stock has been imported (`ezyerp_inventory_opening_stock_imported_at > 0`). Before that point ecommerce native stock remains authoritative; after that point stock source/cutover semantics require live verification.
- GL posting couples back into accounting vouchers (`erp_gl_document`), and a reverse `ezyerp_gl_post_manual_avouchers` appender exists. Double-count prevention is unresolved.

Interpretation (artifact-only): this is not a patch-level UI tweak; it is a new financial accounting subsystem inside EzyERP that depends on and extends the accounting plugin rather than merely reusing the old voucher/report surface. The exact division of responsibility between `accounting` and `ezyerp` GL, cross-lane order events, duplicate-posting prevention, and stock cutover behavior must be verified before design guidance is updated.

### Accounting `0.3.8` → `0.3.9` — ledger catalog expansion plus destructive invoice-table removal 🫙

Artifact diff evidence:

- SDK jar: **+100 classes, -11**; admin plugin jar: **+70 classes, -4**; web plugin jar: **+25 classes, -4**.
- Added ledger master-data surfaces: ledger accounts, ledger-account detail rules, transfer accounts, payment terms, and tax rates, with admin/web repositories/services and admin templates.
- New `ledger.sql` creates `accounting_ledger_accounts`, `accounting_ledger_account_detail_rules`, `accounting_ledger_transfer_accounts`, `accounting_tax_rates`, and `accounting_payment_terms`.
- `invoice_voucher_report.sql` no longer creates `accounting_invoices` or `accounting_voucher_invoices`; new `alter_drop_invoice_tables.sql` explicitly runs `DROP TABLE IF EXISTS accounting_voucher_invoices` and `DROP TABLE IF EXISTS accounting_invoices`.
- Corresponding invoice entity/model/repository/service classes (`AInvoice`, `AVoucherInvoice`, related models/services) were removed.

Official release notes frame the change as ledger master-data screens plus search indexes, normalized `id` primary keys (old composite keys retained as unique keys), and removal of unused invoice tables. The artifact diff corroborates all three static claims.

Additional artifact evidence: the new ledger catalog has no seed rows in accounting's own SQL. EzyERP 0.0.4 supplies regime catalogs (`tt133.json` / `tt99.json`) and initialization services, so accounting now looks like the catalog layer while EzyERP drives population and operational use.

Interpretation (artifact-only): `0.3.9` broadens formal chart-of-accounts/master-data support but is potentially destructive for installations that used the old invoice tables. Upgrade guidance must not recommend blind adoption until migration behavior and production data impact are verified.

### Ecommerce `1.6.0` → `1.6.2` — inventory adjustment mechanism, then content-template/notification alignment 🫙

Artifact diff evidence:

- `1.6.0` → `1.6.1` adds `InventoryManager`, `AdminInventoryManager`, `WebInventoryManager`, and `AdjustProductQuantityModel`; changed classes concentrate in product quantity, warehouse product, checkout, order validation, and expired/order-quantity appenders.
- `1.6.1` → `1.6.2` adds `EcommerceContentTemplateRepository`, lane-specific repositories, and `HtmlContents`; changed classes concentrate in notification services, checkout validation, product details, and product rendering/conversion.
- `1.6.2` dependency metadata aligns `ezyarticle` to `1.5.9`.
- No socket-plugin classes changed in either step.

Official release notes add the intended behavior: checkout validates available quantity per size/color; expired orders notify other plugins so reserved stock can be released; external inventory managers can provide quantities and receive adjustments; product SEO/detail descriptions prefer the product summary; cart operations reject unknown/unpriced currencies; missing notification templates skip notification instead of failing the action; and other plugins can send notifications through Ecommerce's service. Those are still unverified runtime claims, but they explain the observed class changes.

Additional artifact evidence from bytecode/string analysis:

- `InventoryManager` is an SPI/event mechanism, not merely an internal refactor: ecommerce emits `ecommerce_fetch_inventory_manager`, `ecommerce_fetch_available_quantities`, and `ecommerce_adjust_product_quantities`; when a handler claims inventory, ecommerce order quantity logic becomes a no-op and external stock becomes authoritative.
- `AdminProductQuantityChangeFromOrderAppender` and `AdminWarehouseProductQuantityFromOperationHistoryAppender` explicitly returned `defaultStarted() == true` in 1.6.0, but no longer override the core default in 1.6.1/1.6.2. The core default is off. Runtime upgrade/fresh-install behavior must be verified before assuming order-driven stock still decrements automatically.
- Add-to-cart/order validation now has explicit currency failure vocabulary (`currencyId: invalid|notFound`) and product-page descriptions are stripped/capped to 160 characters. The latter is SEO normalization, not proof of an XSS sanitizer.

Interpretation (artifact-only): the release wave likely changes stock/order behavior and notification/content rendering. Runtime regression should focus on checkout stock validation, order expiry/cancellation quantity restoration, appender started state, external-inventory handoff, currency rejection, product-page rendering, and order notification templates.

### EzyPayment `0.2.5` → `0.2.6` — active-subscription lookup bug fix 🫙

Artifact/bytecode evidence:

- `PaymentSubscriptionRepository` adds `findByCreatorUserIdAndStatusOrderByIdDesc(long,String,Next)`.
- `PaymentSubscriptionService` adds `getPaymentSubscriptionsByCreatorUserIdAndStatus(...)`.
- `WebPaymentRequiredValidator` now fetches up to 100 subscriptions already marked `ACTIVATED` and selects the first one passing the active/non-expired/lifetime/trial predicate; `0.2.5` checked only the latest subscription and could reject a user when a newer inactive/expired row shadowed an older valid subscription.
- `WebPaymentSubscriptionControllerService` now prefers `getActivePaymentSubscription` before falling back to the latest subscription.
- Migration/index SQL adds `index_creator_user_id_status_id (creator_user_id,status,id)`.
- Dependency metadata aligns to `ecommerce 1.6.1`, `ezyarticle 1.5.8`, `ezylogin 0.4.9`, and `ezymail 0.3.4`.

Official release notes state the same intended bug fix: access checks and the current subscription now use any activated, unexpired subscription rather than only the most recently created one. The bytecode diff independently confirms that mechanism.

Additional migration concern: the new index was appended to the existing `alter_tables_indexes.sql` migration file. Corpus migration mechanics say released migration files normally run once by filename, so upgraded installations may never apply it even though fresh installs get the same index through `scripts.sql`. Verify before assuming the performance fix exists on an upgraded database.

Interpretation (artifact-only): this is a meaningful correctness fix for payment-gated APIs. Runtime verification should create multiple subscription rows for one user and prove which one gates access and which one the details endpoint returns.

### EzyArticle `1.5.8` → `1.5.9` — additive post summary in `fetch_post_by_id` 🫙

Artifact/bytecode evidence:

- Only two SDK classes changed: `GetPostByIdEventHandler` and `GetPostByIdEventSchemaFetcher` (same change copied into admin/web/socket lanes).
- The event result schema grows from 6 to 7 fields. Bytecode shows a new `summary` field populated from `PostModel.getSummary()` before `content`, `contentType`, `type`, and `status`.
- No admin/web/socket plugin classes changed.

Interpretation (artifact-only): this is a narrow additive integration improvement for event consumers. Runtime verification only needs a post with distinct summary/content fetched through `fetch_post_by_id`.

## Prioritization for the continuing research loop

1. **Commerce/ERP runtime regression (highest):** install/upgrade `ecommerce 1.6.2`, `ezypayment 0.2.6`, `accounting 0.3.9`, and `ezyerp 0.0.4` together in the isolated sandbox; verify migrations, app boot, checkout/order/payment state, ledger/voucher creation, and cockpit rendering.
2. **Upgrade-safety question:** determine whether upgrading accounting `0.3.8` → `0.3.9` actually executes `alter_drop_invoice_tables.sql`, whether data is migrated first, and whether the old invoice feature was reachable in `0.3.8`.
3. **Content/event smoke:** verify `fetch_post_by_id` returns the new summary without breaking existing consumers.
4. **Skill adoption follow-through:** `1699` and `1700` are pinned/vendored with documented overrides, while `1705` is catalog-only pending maintainer policy (OQ-125). Runtime-validate the WordPress migration workflow before treating it as an operating procedure.
5. **Non-module tooling:** keep `ezyplatform-backup 0.0.5` live pull/PITR rehearsal and `ezyplatform-app 0.0.2` as separate operational tracks; do not block commerce-chain verification on them.

## Evidence caveat

All findings in the per-release section are 🫙 artifact/bytecode verified only. They justify prioritization and test design, not runtime behavior claims. Do not update plugin feature matrices, reuse guidance, or plugin pins as verified until the sandbox evidence lands; where artifact analysis is sufficient for a static fact (class existence, SQL text, dependency metadata), cite it explicitly as artifact evidence. Skill pins are different: they pin exact packages by SHA-256 and were updated only after package-level verification, not because the workflows are runtime-proven.
