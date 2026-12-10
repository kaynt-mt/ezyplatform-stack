# Lane A commerce/business free-plugin artifact deep dive

**Corpus integration note (2026-12-10):** this report is preserved as artifact-level lane evidence. It is **not** runtime verification. Before inclusion, the coordinating session spot-checked the highest-impact claims against freshly downloaded marketplace artifacts: the `accounting 0.3.9` migration dropping `accounting_invoices` and `accounting_voucher_invoices` was confirmed directly; the `ezysupport 0.6.4` artifact hash matches the lane report and its nginx/certbot/crontab controller/service classes exist. Treat all other lane-only claims as artifact evidence requiring runtime confirmation where marked.


Scope: 14 free marketplace entries assigned to this lane, analyzed against core baseline 1.6.3. EzyERP is outside scope except for explicitly noted integration boundaries. This report is evidence-disciplined: artifact facts are exact, runtime facts are labeled as inherited corpus verification or unverified.

Raw extracted inventories (routes, tables, columns, indexes, SQL statements, classes, event handlers, external URLs) are in the attached working-notes archive as `analysis/*.inventory.json`. Route counts below are **raw annotation counts**, not proof of runtime mounting; web route registration depends on scanner/module activation.

## Cross-lane artifact facts

- All 14 artifact downloads returned HTTP 200 ZIPs for `platformVersion=1.6.3`; all analyzed artifact versions equal the marketplace `latestVersion` observed at fetch time.
- No parsed plugin DDL contains foreign-key constraints. The platform style is polymorphic/logical references (`*_type`/`*_id`) plus application-level validation and appenders.
- Migration mechanics matter: released SQL files run once by filename. Therefore appended statements in old migration files may never reach upgraded installations; verify actual database schema rather than ZIP contents.
- Highest cross-plugin risks: host command execution (ezysupport/meeting), server-side JavaScript execution (accounting/ezymarketing), anonymous financial/webhook and tracking endpoints (ecommerce/ezypayment/ezyrating), destructive migrations (accounting/ezymarketing/ezycrm/ecommerce), and privacy export of customer/order/behavior data (omnichannel/ezyoa/ezydelivery/meeting).


## ecommerce

### Metadata
- Marketplace latest/analyzed artifact: `1.6.2` / `1.6.2`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-12-09 08:07:32 UTC`.
- Artifact ZIP: HTTP `200`, size `11025534` bytes, SHA256 `2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v1.6.2, socket-plugin v1.6.2, web-plugin v1.6.2. Dependencies: none declared. Parsed inventory: 3113 classes, 98 tables, 141 SQL files, 500 raw route annotations.
- Positioning: Commerce kernel: catalog, cart/checkout, orders, payment/delivery service configuration, inventory/warehouse, vouchers, affiliates, sellers, commissions, geography, invoices, QR codes.

### Artifact/mechanism inventory
- 500 raw controller-method annotations were extracted. The most important runtime families are admin order management (`GET/POST/PUT /orders`, approve/reject/delete, products, recipients, delivery orders), payment-service CRUD/activation, checkout/cart/order web APIs, payment callback/verify, QR-code generation, catalog/product/category, shop/warehouse/voucher/affiliate/commission management.
- `org.youngmonkeys.ecommerce.service.PaymentService` is the payment SPI. Bytecode-visible methods include `createPaymentUrl`, `verifyPaymentRequestParameters`, `extractPaymentOrder`, `verifyPaymentResult`, `getCode`, `getType`, `clone`, `getDefaultCallbackUrl`, `convertVerifyExceptionToResponse`, and `getPaymentOrderNotFoundResponse`.
- `WebPaymentCallbackController` exposes authenticated `GET /callback/{paymentServiceCode}` and unauthenticated `GET/POST /verify/{paymentServiceCode}` method annotations. The anonymous verify lane is therefore the provider-webhook trust boundary; callback is buyer/session-facing.
- `org.youngmonkeys.ecommerce.manager.InventoryManager` is an SPI façade, not a concrete inventory implementation. It caches the manager name for 10 seconds through event `ecommerce_fetch_inventory_manager`, fetches quantities through `ecommerce_fetch_available_quantities` with `productKeys` plus optional `warehouseId`, and emits `ecommerce_adjust_product_quantities` with `adminId`, `userId`, `reason`, `items`. `isExternalInventoryManaged()` is true when the manager name is nonblank.
- `AdjustProductQuantityModel` carries `warehouseId`, `productId`, `sizeId`, `colorId`, `materialId`, `quantity`; this is the exact external-inventory adjustment contract.
- Payment confirmation is event-chained: `AdminSendPaymentConfirmationNotificationEventHandler` listens to `user_order_notification_append`; when `orderHistoryStatus` is `PAID` and setting `isAllowSendingPaymentConfirmationNotification()` permits it, it re-emits `ecommerce_payment_confirmation_notification`.
- `AdminProductQuantityChangeFromOrderAppender` and `AdminWarehouseProductQuantityFromOperationHistoryAppender` have no visible `defaultStarted()` override in javap output; whether the platform core starts them by default remains unresolved.

### Data model and migrations
- 98 parsed tables and 141 SQL files. `ecommerce_orders` has 28 columns including `order_code`, creator/approver actor ids, cart/invoice/currency ids, product/amount/tax/discount fields, recipient/delivery/payment/status/expiry fields. `ecommerce_order_histories` has 26 columns and pagination indexes `(order_id,order_status,id)`, `(order_status,created_at,id)`. 
- `ecommerce_order_products` has a unique key `(order_id,product_id,product_color_id,product_size_id,product_material_id)`; `ecommerce_product_size_color_prices` has unique key `(product_id,size_id,color_id,material_id,currency_id)`. No foreign keys were parsed.
- `ecommerce_payment_histories` stores actor (`user_type`,`user_id`), `currency_id`, `order_id`, `pay_amount`, `remaining_balance`, notes and timestamp; money columns are represented as `char(85)` in DDL while percent columns are decimal.
- Vietnam geography and commerce masterdata are first-class tables: countries/provinces/districts/wards/administrative units plus banks, delivery services, warehouses, sellers, vouchers, affiliates, invoices and product/category media/metadata.
- Parsed table set (98): `ecommerce_administrative_units`, `ecommerce_affiliate_token_targets`, `ecommerce_affiliate_token_usage_histories`, `ecommerce_affiliate_token_usages`, `ecommerce_affiliate_token_user_usages`, `ecommerce_affiliate_tokens`, `ecommerce_banks`, `ecommerce_countries`, `ecommerce_deliverable_products`, `ecommerce_delivery_order_histories`, `ecommerce_delivery_order_products`, `ecommerce_delivery_orders`, `ecommerce_delivery_service_settings`, `ecommerce_districts`, `ecommerce_exchange_rates`, `ecommerce_invoice_orders`, `ecommerce_invoice_products`, `ecommerce_nearby_districts`, `ecommerce_order_histories`, `ecommerce_order_product_children`, `ecommerce_order_products`, `ecommerce_order_recipients`, `ecommerce_orders`, `ecommerce_payment_histories`, `ecommerce_payment_service_settings`, `ecommerce_process_delivery_orders`, `ecommerce_product_bonuses`, `ecommerce_product_books`, `ecommerce_product_categories`, `ecommerce_product_categories_i18n` ....

### Integration/trust boundaries
- Upstream to ezypayment: payment-service SPI and order approve/reject state transitions. Upstream to accounting/ezydelivery: order and delivery-order history streams consumed by appenders. Upstream to ezycrm/ezyrating/omnichannel: customer, product, order and behavior data.
- Downstream boundary to an external inventory manager is event-based and optional; no built-in concrete external WMS implementation was found in this artifact.
- OA/Zalo/chat notification boundary is indirect: ecommerce emits `ecommerce_payment_confirmation_notification`; ezyoa consumes it.
- Money, order status, stock and personal recipient data converge here.
- Anonymous payment verification endpoints must authenticate provider secrets and be idempotent.
- Inventory and order appenders can mutate stock/money-adjacent state asynchronously.
- No parsed foreign keys; logical consistency depends on application code and appenders.

### Upgrade/rollback risk
- High migration surface: 141 SQL files, many repeated index drops/rebuilds and primary-key rebuilds. `alter_product_category.sql` contains `DELETE FROM ecommerce_product_category_parents WHERE parent_id = 0 LIMIT 1000`. `alter_warehouse_product.sql` drops three old warehouse tables (`ecommerce_shop_warehouse_product_size_colors`, `ecommerce_warehouse_product_import_histories`, `ecommerce_warehouse_product_export_histories`).
- Because released migration files run once by filename, edits appended to old migration files can be skipped on upgraded installations; validate actual applied schema rather than ZIP DDL alone. Rollback is not safe without database backup/restore.

### Runtime verification matrix
- Already runtime-verified in corpus: admin list endpoints and pagination envelope; cart currency validation in 1.6.2; checkout invalidation semantics; complete storefront route mounting after installing/scanning through graphql.
- Artifact-only here: external-inventory SPI event contract, payment confirmation chain, exact annotation surface, SQL migration inventory.
- Still needs sandbox: appender default state and master-only behavior for inventory/commission/payment-request pipelines; concrete external inventory implementation behavior; rollback/upgrade matrix from older schemas.

### Corpus delta
- Adds exact event names and payload keys for the 1.6.2 inventory SPI rather than only naming `InventoryManager`.
- Adds exact payment-confirmation chain into ezyoa and separates authenticated callback routes from anonymous provider verification routes.
- Corrects interpretation of the raw 500-route count: it is annotation inventory, not proof every route is mounted in the web/admin runtime.

### Open questions
- Which appender implementations are enabled by default under core 1.6.3, and does `defaultStarted()` in the core base class default on or off?
- Which free or paid plugin implements the external inventory SPI events, and what are its consistency/locking semantics?
- Can webhook verification be replayed or double-approve orders under concurrent callbacks?
- Which migration files were actually applied on an upgraded database, and which index changes were skipped because files already ran?

## ezypayment

### Metadata
- Marketplace latest/analyzed artifact: `0.2.6` / `0.2.6`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-12-07 08:15:55 UTC`.
- Artifact ZIP: HTTP `200`, size `536831` bytes, SHA256 `4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.2.6, web-plugin v0.2.6. Dependencies: ecommerce. Parsed inventory: 263 classes, 4 tables, 3 SQL files, 45 raw route annotations.
- Positioning: Payment-provider integrations plus payment-plan/subscription state machine built on ecommerce orders.

### Artifact/mechanism inventory
- Admin and web modules depend on ecommerce. Three lifecycle appenders are present: `AdminProcessPaymentSubscriptionOrderAppender`, `AdminExpiredPaymentSubscriptionAppender`, `AdminRequestPaymentSubscriptionAppender`.
- Provider constants/classes cover Pay2S, PayFS, SePay, PayPal and VNPay. Provider webhook verification is implemented through ecommerce `PaymentService` SPI implementations rather than a separate subscription charge engine.
- `AdminRequestPaymentSubscriptionAppender` creates or reuses renewal payment-request orders and emits `ezypayment_send_subscription_payment_request_notification`; scanning all 14 assigned artifacts found no other free-plugin consumer of that event.
- `WebPaymentRequiredValidator.getActivePaymentSubscription(userId)` now loads up to 100 subscriptions with status `ACTIVATED` and accepts the first one satisfying `isActiveSubscription`; `isActiveSubscription` accepts non-expired activated subscriptions, lifetime subscriptions, or still-valid trial windows. `validatePaymentRequired` throws `HttpPaymentRequiredException` with `{payment: required}` if none exists.
- Repository methods include `findByCreatorUserIdAndStatusOrderByIdDesc`, `findByToPlanIdAndCreatorUserIdOrderByIdDesc`, expiry/notification scans, and lookups by payment-request or last-payment order id.

### Data model and migrations
- 4 tables. `ezypayment_payment_plans` (18 cols) polymorphically attaches plans via `item_type`/`item_id`, links to ecommerce through `payment_product_id`, and carries period/trial/auto-renew/display/status data.
- `ezypayment_payment_subscriptions` (29 cols) has polymorphic subscriber (`from_entity_type`/`from_entity_id`) and target (`to_item_type`/`to_item_id`/`to_plan_id`) plus `last_payment_order_id`, `payment_request_order_id`, `payment_request_count`, lifecycle timestamps and notification scheduling fields. No unique key and no FK constraints were parsed.
- `ezypayment_payment_subscription_histories` (31 cols) snapshots action, order references, lifecycle and entity references for audit reconstruction.
- Parsed table set (4): `ezypayment_payment_plan_histories`, `ezypayment_payment_plans`, `ezypayment_payment_subscription_histories`, `ezypayment_payment_subscriptions`.

### Integration/trust boundaries
- Depends directly on ecommerce orders/products/payment-service configuration. Emits subscription notification events for other plugins, but no free-lane consumer was found.
- Payment is request-based: the renewal automation creates a payment request/order and notifies the user; no stored-credential automatic charge implementation was found.
- Financially sensitive: wrong subscription activation or webhook validation directly affects access control and revenue.
- Provider verify endpoint is intentionally anonymous and must rely on secrets/signatures.
- PII-lite customer references are stored polymorphically; no database-level referential protection.

### Upgrade/rollback risk
- `alter_tables_indexes.sql` adds `index_creator_user_id_status_id` on `(creator_user_id,status,id)`. Because it was appended to an existing migration filename, upgraded databases may never apply it even though fresh schema has it; performance risk rather than correctness.
- No destructive DROP/TRUNCATE/DELETE migration was found in the three SQL files.

### Runtime verification matrix
- Existing corpus runtime verification covers settings/appender visibility, provider checkout/webhook surfaces, and an order-driven subscription renewal path for earlier/current artifacts.
- Artifact-only here: exact 0.2.6 active-subscription selection semantics, absence of free consumers for the renewal notification event, and migration index evidence.
- Still needs sandbox: multi-row subscription fixture proving the 0.2.6 false-402 fix live; duplicate/concurrent renewal order behavior; provider-specific signature validation matrix.

### Corpus delta
- Bytecode independently confirms the December 0.2.6 correction: scan up to 100 activated subscriptions rather than trusting only the latest subscription row.
- Adds the exact active test: expiry timestamp in future OR `SubscriptionType.LIFETIME` OR computed trial end in future.
- Sharpens renewal semantics: automation generates payment requests; it does not itself collect money.

### Open questions
- Which component should consume `ezypayment_send_subscription_payment_request_notification` in a production free-only stack?
- Does renewal-order reuse correctly avoid duplicates under concurrent appender runs?
- Do all five providers validate signatures/secrets with equivalent strength?
- Does an upgraded installation actually have `index_creator_user_id_status_id`?

## accounting

### Metadata
- Marketplace latest/analyzed artifact: `0.3.9` / `0.3.9`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-12-09 12:35:33 UTC`.
- Artifact ZIP: HTTP `200`, size `1748739` bytes, SHA256 `a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.3.9, web-plugin v0.3.9. Dependencies: ecommerce. Parsed inventory: 1067 classes, 30 tables, 14 SQL files, 117 raw route annotations.
- Positioning: Internal accounting kernel: accounts, vouchers, balances, ledger entries, fixed costs, transfers, tax rates/payment terms, formulas and periodic financial/quantity reports. This lane does not certify Vietnamese statutory correctness.

### Artifact/mechanism inventory
- Admin/web modules depend on ecommerce. 117 raw route annotations cover formulas, payment terms, vouchers, accounts, ledger, transfers, fixed costs, reports and settings.
- `AFormulaService.executeFormula` delegates numeric evaluation to `org.youngmonkeys.ezyplatform.util.JavascriptExecutors.execute`. `executeFormulaAndGetObject` directly enters Mozilla Rhino (`org.mozilla.javascript.Context.enter()`), initializes standard objects, binds every input variable into the script scope, and runs `JavascriptService$ObjectResultJavascriptFunction`. No sandboxing control was visible in this method bytecode.
- `AdminALedgerEntryFromAVoucherAppender` converts approved/revoked vouchers into ledger entries. Constructor defaults process only voucher types `GENERAL_PAYMENT`, `SUMMARY_RECEIPT`, `CONSOLIDATED_DEBIT` and statuses `APPROVED`, `REVOKE_APPROVAL`.
- `ALedgerEntryType.ledgerEntryFromAVoucherType` does map base types too (`RECEIPT→REVENUE`, `PAYMENT→EXPENSE`, `DEBT→DEBT`) plus the three specialized types, but base `RECEIPT`/`PAYMENT`/`DEBT` are not in the appender default processed-type set.
- Within the accounting artifact, no caller of `addProcessedVoucherType`/`addProcessedVoucherTypes` was found other than the methods themselves; registration of additional accepted types must come from another plugin/custom code or remain absent.
- Ledger conversion sets `from_source_type=accounting_vouchers`, copies entity/currency/amount/issue date, uses operation `ADD` or `SUBTRACT` for `REVOKE_APPROVAL`, and writes status `ADDED`.

### Data model and migrations
- 30 tables. `accounting_vouchers` has 27 columns including voucher type, reference number, actor/approver ids, order/currency/amount, polymorphic from/to entities, payment terms/method/account, status and issue/due dates.
- `accounting_ledger_entries` stores entry type, operation, amount, currency, polymorphic from/to/source references, issue date, status and timestamps. `accounting_account_balance_changes` and balances maintain account state separately from ledger entries.
- 0.3.9 ledger masterdata adds `accounting_ledger_accounts` (`code` unique, parent/level/nature/leaf/regime/system-account/currency-tracking flags), detail rules, transfer accounts, `accounting_tax_rates`, and `accounting_payment_terms`.
- No foreign keys were parsed. Reporting tables exist at daily/weekly/monthly/annual grain for financial and quantity reports.
- Parsed table set (30): `accounting_account_balance_change_histories`, `accounting_account_balance_changes`, `accounting_account_balances`, `accounting_accounts`, `accounting_annual_financial_reports`, `accounting_annual_quantity_reports`, `accounting_daily_financial_reports`, `accounting_daily_quantity_reports`, `accounting_fixed_cost_amounts`, `accounting_fixed_cost_histories`, `accounting_fixed_costs`, `accounting_formula_histories`, `accounting_formulas`, `accounting_ledger_account_detail_rules`, `accounting_ledger_accounts`, `accounting_ledger_entries`, `accounting_ledger_transfer_accounts`, `accounting_monthly_financial_reports`, `accounting_monthly_quantity_reports`, `accounting_payment_terms`, `accounting_quantity_changes`, `accounting_tax_rates`, `accounting_transfer_histories`, `accounting_transfers`, `accounting_user_formula_histories`, `accounting_user_formulas`, `accounting_voucher_histories`, `accounting_vouchers`, `accounting_weekly_financial_reports`, `accounting_weekly_quantity_reports`.

### Integration/trust boundaries
- Consumes ecommerce order/delivery events through order, product-package, delivery-order and quantity appenders. Consumes its own voucher/balance-change pipelines. Can expose formula calculation as a shared pricing/bus mechanism to other plugins.
- EzyERP is explicitly outside this lane. Boundary note only: if EzyERP or another plugin registers extra accepted voucher types or supplies ledger-masterdata/regime logic, accounting outcomes depend on that integration and cannot be inferred from this artifact alone.
- Admin-authored formulas/scripts are server-side code execution and must be treated as highly privileged.
- Money/ledger correctness risk is high; absence of FK constraints means application appenders are the consistency boundary.
-  destructive migration can erase invoice data.
- No legal/statutory correctness is implied by table or account names.

### Upgrade/rollback risk
- `alter_drop_invoice_tables.sql` exactly contains `DROP TABLE IF EXISTS accounting_voucher_invoices;` and `DROP TABLE IF EXISTS accounting_invoices;` — destructive and irreversible without backup.
- `alter_report_tables.sql` and `alter_tables_1.sql` rebuild primary keys/indexes across report/balance tables. `alter_to_remove_account_balance_change_index.sql` drops multiple indexes before replacement. Migration order/apply state must be verified on upgraded databases.
- Rollback risk is high because invoice tables are dropped and report/PK structures are rewritten; use database backup/restore rather than reverse scripts.

### Runtime verification matrix
- Existing corpus runtime verification: full-install sandbox exposed 24 accounting-prefixed appenders, only 3 started at rest, and start/stop/restart control worked; manual voucher add→approve passed but produced zero ledger rows in that drill.
- Artifact-only here: the default processed-voucher-type filter, Rhino execution path, 0.3.9 ledger catalog DDL and destructive migration evidence.
- Still needs sandbox: explicitly start the relevant order/voucher appenders and prove end-to-end ledger creation; identify which integration registers base voucher types; validate ledger-account regime semantics; verify upgraded schema application.

### Corpus delta
- Explains a strong artifact-level candidate for the corpus zero-row voucher drill: base voucher types map to ledger entry types but are filtered out by the appender default processed set.
- Confirms formula execution is Mozilla Rhino and highlights direct standard-objects execution for object-returning formulas.
- Corrects any impression that 0.3.9 invoice-table removal is additive: it is explicitly destructive.

### Open questions
- Which plugin/custom code calls `addProcessedVoucherType(s)` for base or domain voucher types?
- After explicitly starting appenders, do order and voucher pipelines produce balanced ledger entries and reports?
- What exactly do `regime`, `nature`, and detail-rule rows mean for Vietnamese accounting usage, and are seed rows correct?
- Are Rhino formula scripts constrained by platform-level sandboxing outside this method?
- How should installations preserve/rollback data lost by the invoice-table drops?

## ezydelivery

### Metadata
- Marketplace latest/analyzed artifact: `0.7.9` / `0.7.9`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-11-30 14:29:45 UTC`.
- Artifact ZIP: HTTP `200`, size `4222941` bytes, SHA256 `a7ee3b95ef548c76875a5abd6c18ef58407f3a57342c9861018c6fd37dcc3c2a`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.7.9, web-plugin v0.7.9. Dependencies: accounting, ecommerce, ezyarticle. Parsed inventory: 647 classes, 8 tables, 13 SQL files, 164 raw route annotations.
- Positioning: Delivery/logistics operations layer: shipping requests/rates, delivery-order codes/items, product packages, vehicles, warehouse scanning, commissions and customer debt/delivery preferences.

### Artifact/mechanism inventory
- Admin and web modules depend on ecommerce, accounting and ezyarticle. 164 raw method annotations cover shipping rates/requests, delivery-order code scanning/printing/validation, package creation/scanning, vehicles, collaborators/agencies and settings.
- Six web API controller classes in the web jar (`WebApiEzyDeliveryCustomerController`, `WebApiPublicUserDeliveryOrderCodeController`, `WebApiAccountCustomerCommissionController`, `WebApiUserShippingRequestController`, `WebApiUserDeliveryOrderCodeController`, `WebApiTrackShipmentController`) have `EzyAutoBind` and method annotations but no class-level `Controller` annotation visible in javap; therefore these raw annotations are not proof of runtime mounting.
- `EzyDeliveryCustomerService` integrates customer state through platform events. It calls `fetch_customer_information`, `fetch_customer_other_phone_numbers`, `fetch_users_by_other_phone`, `check_delayed_payment_customer_id`, and `check_delinquent_customer_id`.
- The delayed-payment event contract is concrete: ezycrm implements `CheckDelayedPaymentCustomerIdEventHandler` with event name `check_delayed_payment_customer_id`, returning true when customer priority is at least `getMinDelayedPaymentCustomerPriority()`.
- The plugin directly depends on accounting `AAccountService` for customer debt state and exposes debt-payment QR creation in shipping requests.

### Data model and migrations
- 8 tables: delivery-order shipping rates/histories, shop vehicles/histories, shop vehicle product packages, user shipping rates/histories, and user shipping requests.
- `ezydelivery_user_shipping_requests` is polymorphic (`for_entity_type`/`for_entity_id` migration) and stores recipient/customer/shipping data; no FK constraints were parsed.
- `alter_tables_1.sql` rebuilds primary keys on vehicle-product-package and shipping-rate tables. No DROP TABLE/TRUNCATE destructive migration was found.
- Parsed table set (8): `ezydelivery_delivery_order_shipping_rate_histories`, `ezydelivery_delivery_order_shipping_rates`, `ezydelivery_shop_vehicle_histories`, `ezydelivery_shop_vehicle_product_packages`, `ezydelivery_shop_vehicles`, `ezydelivery_user_shipping_rate_histories`, `ezydelivery_user_shipping_rates`, `ezydelivery_user_shipping_requests`.

### Integration/trust boundaries
- Consumes ecommerce delivery orders/products/packages and accounting account balances/debt. Consumes ezycrm customer-priority events when ezycrm is present.
- May notify through OA/notification channels but exact delivery-order notification appenders require runtime verification.
- Handles addresses, phone numbers, customer debt, package contents and warehouse scans — significant PII/logistics sensitivity.
- Incorrect debt/customer-priority integration can permit or block business transactions incorrectly.
- Public tracking endpoint requires careful enumeration/privacy validation.

### Upgrade/rollback risk
- Migration risk moderate: PK rebuilds and varchar widening/index changes, but no destructive table/column drops found in this artifact.
- Because web controllers lack class-level controller annotations, an upgrade can silently change route exposure if scanner behavior changes; verify route logs after activation.

### Runtime verification matrix
- Existing corpus contains partial runtime evidence for admin visibility and unresolved web checkout/shipping-form behavior; this lane did not re-run it.
- Artifact-only here: exact customer-event integration contract, web controller annotation absence, SQL inventory.
- Still needs sandbox: route mounting/API reachability of all six web API controllers, shipping-rate math, debt-payment QR flow, vehicle/package scanning workflow, accounting voucher/debt integration.

### Corpus delta
- Adds exact ezydelivery↔ezycrm event names and the priority-threshold logic for delayed/delinquent customer checks.
- Sharpens the earlier “web API controllers may not mount” concern with class-level javap evidence.
- Confirms dependency closure includes accounting and ezyarticle in both admin and web modules.

### Open questions
- Which web delivery endpoints are actually mounted under the full free stack and through which scanner/plugin?
- How are shipping-rate formulas calculated and rounded per customer/group/province?
- Does debt-payment QR creation reuse ecommerce payment services safely and idempotently?
- Which component implements `check_delinquent_customer_id` in ezycrm and what data does it use?
- Are external carrier/tracking APIs actually integrated or only tracking URLs/settings?

## ezycrm

### Metadata
- Marketplace latest/analyzed artifact: `0.6.3` / `0.6.3`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-11-13 01:45:15 UTC`.
- Artifact ZIP: HTTP `200`, size `1706797` bytes, SHA256 `90892997e404534b1045d7ac30ae851b0086a6a76e21770d800403f365736663`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.6.3, web-plugin v0.6.3. Dependencies: ecommerce, ezyarticle, ezymail. Parsed inventory: 826 classes, 19 tables, 45 SQL files, 106 raw route annotations.
- Positioning: Customer master and CRM layer: customer profile/priority/tags/meta/media/relationships, customer portraits, user groups/roles, events, venues/sessions and participant/check-in lifecycle.

### Artifact/mechanism inventory
- 106 raw route annotations across customer management, portraits, tags/meta/relationships/media, assigned staff/commissions, user groups/roles, events/locations/sessions/participants/check-in/out.
- Event integration surface includes `check_delayed_payment_customer_id` and `check_delinquent_customer_id`; delayed-payment logic compares `CustomerService.getCustomerPriorityByUserId` with setting `getMinDelayedPaymentCustomerPriority()`.
- `POST /events/{id}/participants/create-fake` exists in raw annotations (`AdminApiEzyCRMEventParticipantController`) for creating fake participant users; it is operationally sensitive even if intended for testing/seed data.
- Several admin API controllers carry `@EzyFeature` but no class-level `@Authenticated` annotation in bytecode (example verified: `AdminApiCustomerPortraitController`). Whether the admin server globally authenticates these routes anyway is unresolved; do not treat them as public solely from annotation absence.
- No customer payment-information controller was found in the current 0.6.3 artifact; only payment-adjacent event handlers were present.

### Data model and migrations
- 19 tables: customers/history/data/portraits/counters/statistics/interests, user groups/members/roles/history, events/locations/sessions/participants/history.
- `ezycrm_customers` extends the platform user concept with CRM profile/priority/company/point/address/description data; customer histories snapshot changes.
- `ezycrm_events` and participants support polymorphic participant references, order ids, check-in/out state and scores. No FK constraints were parsed.
- Destructive migrations drop columns in group-member/role/history tables and rename event display columns; see upgrade risk.
- Parsed table set (19): `ezycrm_customer_data`, `ezycrm_customer_histories`, `ezycrm_customer_portrait_counters`, `ezycrm_customer_portrait_interests`, `ezycrm_customer_portrait_statistics`, `ezycrm_customer_portraits`, `ezycrm_customers`, `ezycrm_event_location_sessions`, `ezycrm_event_locations`, `ezycrm_event_participant_histories`, `ezycrm_event_participants`, `ezycrm_event_user_groups`, `ezycrm_events`, `ezycrm_user_group_member_histories`, `ezycrm_user_group_member_role_histories`, `ezycrm_user_group_member_roles`, `ezycrm_user_group_members`, `ezycrm_user_group_roles`, `ezycrm_user_groups`.

### Integration/trust boundaries
- Acts as customer master for ezydelivery credit/delivery decisions through event handlers. Product/event references can point into ecommerce. ezyrating supplies behavioral evidence but does not write CRM pipeline state directly in the artifacts inspected.
- Assigned staff and commission fields overlap ecommerce seller/commission concepts; exact ownership boundary needs runtime verification.
- Customer PII, phone/address/company data, behavioral segmentation and staff assignments are sensitive.
- Fake-user creation can pollute analytics/CRM if exposed.
- Missing or misunderstood authentication annotations are a high-priority verification item, not yet proof of exposure.

### Upgrade/rollback risk
- High migration risk despite only 19 tables: `alter_user_group_member_history.sql` drops `user_group_id`/`user_id`; `alter_user_group_member_role.sql` drops `user_id`, `role_id`, `user_group_id`; `alter_user_group_member_role_history.sql` drops the same trio; `alter-events-add-subtitle.sql` drops `display_name` and adds `subtitle`; participant-history drops `updated_at`.
- Rollback without backup loses relationship/history columns. Migration ordering and backfill correctness need explicit upgrade rehearsal.

### Runtime verification matrix
- Existing corpus runtime verification covers customer pipelines and some CRUD/API behavior; this lane did not re-run the CRM sandbox.
- Artifact-only here: current 0.6.3 route/table inventory, payment-event mechanism, fake-user endpoint, destructive migration list.
- Still needs sandbox: admin authentication behavior for feature-annotated API controllers lacking `@Authenticated`; customer portrait aggregation correctness; fake-user creation safeguards; event participation/order linkage.

### Corpus delta
- Adds exact delayed-payment event implementation and links it to ezydelivery as the consumer.
- Corrects/narrows the payment-integration expectation: no payment-information controller was found in this artifact version.
- Adds a concrete destructive-column migration inventory that earlier broad “no FK” summaries did not emphasize.

### Open questions
- Does the admin HTTP pipeline globally require authentication even when `@Authenticated` is absent?
- Who may call `create-fake` participants and are fake users clearly segregated?
- How exactly are customer priorities computed and maintained?
- What happened to the payment-information integration described/expected in older corpus notes?
- Are portrait aggregation metrics correct and privacy-safe?

## omnichannel

### Metadata
- Marketplace latest/analyzed artifact: `0.0.4` / `0.0.4`; Java `1.8`; category `Marketing`; price `0.0` (free: `true`); updated `2026-08-09 06:49:35 UTC`.
- Artifact ZIP: HTTP `200`, size `330102` bytes, SHA256 `b248299b7e1216ce9fe8a721da64f8546f9af8e55dffbcb68cac8f0feb66401c`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.0.4, web-plugin v0.0.4. Dependencies: ecommerce, ezyarticle, ezyrating, ezysupport. Parsed inventory: 159 classes, 0 tables, 0 SQL files, 22 raw route annotations.
- Positioning: Social/analytics outbound integration layer: Facebook/GA4/TikTok credentials, social posting, user/order event forwarding, OAuth connection.

### Artifact/mechanism inventory
- No own SQL tables; it stores configuration in platform settings and uses existing ecommerce/ezyrating data. 22 raw admin route annotations, all settings/social-network management.
- `AdminSendUserActionToChannelsAppender` scans up to 100 rows per cycle from `ezyrating_user_item_action_histories` and `ecommerce_order_histories` by increasing id, initializes the cursor at the current last id when first started, persists page tokens in settings, and loops roughly every 3 seconds only when `AdminSettingService.isMasterServer()` is true.
- The appender emits `omnichannel_send_user_actions_to_channel` and `omnichannel_send_user_orders_to_channel`. GA4, Facebook and TikTok handlers consume those event names.
- Handlers construct Measurement Protocol / pixel payloads with user, order, product, currency, user-agent/IP/domain metadata and channel credentials. Facebook order handling sends only `PAID` histories as `Purchase`; it copies order IP and user agent into `clientIpAddress`/`clientUserAgent` and copies `UserModel.getEmail()`/`getPhone()` directly into `em`/`ph`. No hashing or digest transformation is visible in the event handler, request object, or `FacebookGraphAdsPixelEventsCaller` call chain. Token cursor keys are `omnichannel_send_user_action_to_channels_appender_page_token` and `omnichannel_send_order_status_to_channels_appender_page_token`.

### Data model and migrations
- Zero plugin tables. Therefore no plugin-owned migration/destructive SQL. Data risk is transformation/export of existing order and behavior rows, not local persistence.

### Integration/trust boundaries
- Module dependency closure is ecommerce + ezyarticle + ezyrating + ezysupport. It reads ezyrating action histories and ecommerce order histories; writes outbound to Facebook, GA4 and TikTok APIs. Can auto-publish posts to social pages.
- Exports customer behavioral/order data and metadata to third-party advertising/analytics platforms; privacy/consent implications are high.
- Facebook Purchase payload passes email and phone directly into em/ph with no hashing visible in the inspected artifact call chain.
- OAuth tokens/app secrets are security-critical.
- No local tables means data deletion controls are mostly outside the plugin.

### Upgrade/rollback risk
- Low schema risk because no tables. Operational risk: cursor settings determine whether events are skipped or replayed; first start intentionally skips historical rows by initializing at last id.

### Runtime verification matrix
- Corpus is thin/profile-level for this plugin. Artifact-only here: exact scanning loop, event names, cursor semantics, master-server gate and payload data classes.
- Still needs sandbox: OAuth flow, channel credential validation, outbound payload contents, duplicate/missed-event behavior, and scheduler/appender start state.

### Corpus delta
- Adds the exact scanning/event forwarding mechanism missing from the thin existing profile.
- Clarifies that omnichannel is not only manual posting: it is a behavioral/order export pipeline fed by ezyrating and ecommerce.

### Open questions
- Are outbound requests retried and are failures logged/replayed?
- Exactly which PII fields are sent to GA4/TikTok, and does any layer outside the inspected Facebook call chain hash or consent-filter them?
- Does cursor initialization skip existing backlog by design in production?
- What happens in multi-node deployments if master changes?

## ezymarketing

### Metadata
- Marketplace latest/analyzed artifact: `0.3.8` / `0.3.8`; Java `1.8`; category `Ecommerce`; price `0.0` (free: `true`); updated `2026-11-27 03:36:07 UTC`.
- Artifact ZIP: HTTP `200`, size `1567964` bytes, SHA256 `512fd843695959b2c70d487b7f1d9fdee1c3c3f7c79467c199ba5ef786da3a64`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.3.8, web-plugin v0.3.8. Dependencies: ecommerce, ezyarticle, ezymail, ezysupport. Parsed inventory: 793 classes, 19 tables, 17 SQL files, 124 raw route annotations.
- Positioning: Marketing automation and advertising operations: campaigns, participant segments, workflows/follow-ups, shortened URLs, ads, conversion events, costs and statistics.

### Artifact/mechanism inventory
- 124 raw route annotations; admin features include campaigns, workflows, participant segments, shorted URLs, advertisements, costs, strategies and data-center competitors.
- Public web annotations include ad embedding/click endpoints and shortened URL redirect `GET /shorted/{uri}` plus alias `/s/{uri}`; conversion-event submission is authenticated in raw annotations.
- `ezymarketing_participant_segments.fetch_participants_script` stores a script used by `GET /participant-segments/{id}/participants-from-script` under `campaigns_management`.
- `AdminJavascriptWorkflowHandler.handle` directly delegates `handlerScript` and input map to `AdminJavascriptService.execute`. `AdminEzyMarketingWorkflowExecutor` and `AdminEzyMarketingFollowUpWorkflowExecutor` construct this handler for workflow steps with `handlerScriptType=JAVASCRIPT`.
- No sandboxing decision can be inferred from ezymarketing itself because execution is delegated to platform `AdminJavascriptService`; the platform service must be inspected/runtime-tested before declaring safety.

### Data model and migrations
- 19 tables. Workflow tables carry step delay, relative delay anchors, overdue policy, handler name/script/script type, run counts/status; participant segment tables carry script and participant type; conversion/cost/statistic tables cover marketing measurement.
- `ezymarketing_workflow_steps` has 25 columns including `handler_script` mediumtext. `ezymarketing_participant_segments` has `fetch_participants_script` mediumtext. No FK constraints parsed.
- `alter-tables-2.sql` destructively drops `ezymarketing_ip_ads_clicks`, `ezymarketing_ip_ads_position_requests`, `ezymarketing_ip_ads_requests` and drops advertisement columns `counted_click_count`, `referer_id`.
- Parsed table set (19): `ezymarketing_advertisements`, `ezymarketing_campaign_participant_segments`, `ezymarketing_campaigns`, `ezymarketing_conversion_events`, `ezymarketing_conversion_types`, `ezymarketing_cost_rates`, `ezymarketing_daily_costs`, `ezymarketing_daily_statistics`, `ezymarketing_participant_segment_participants`, `ezymarketing_participant_segments`, `ezymarketing_shorted_urls`, `ezymarketing_workflow_participant_step_logs`, `ezymarketing_workflow_participants`, `ezymarketing_workflow_run_participant_segment_participants`, `ezymarketing_workflow_runs`, `ezymarketing_workflow_statistics`, `ezymarketing_workflow_steps`, `ezymarketing_workflow_triggers`, `ezymarketing_workflows`.

### Integration/trust boundaries
- Module dependency closure is ecommerce + ezyarticle + ezymail + ezysupport. Consumes participants/customers/users, sends mail/workflow actions, exposes ads and conversion tracking to web. Can overlap ezycrm/ezyrating concepts through shared users/events, but no direct module dependency on either is declared.
- Script execution is the dominant risk: workflows and participant segmentation are admin-authored server-side code paths.
- Public ad/redirect endpoints are abuse/enumeration/open-redirect surfaces.
- Marketing participant data is personal/behavioral data.

### Upgrade/rollback risk
- High rollback risk for old ad-click analytics because three tables and two columns are dropped. Workflow schema evolution uses indexes/status/run columns; verify migration application before enabling executors.

### Runtime verification matrix
- Existing corpus has moderate CRM/marketing understanding but script sandboxing was explicitly unresolved. Artifact-only here: exact script storage fields, executor/handler delegation, destructive migration evidence.
- Still needs sandbox: JavaScript sandbox capabilities, workflow execution/idempotency, participant script authorization, public redirect/open-redirect behavior, conversion-event anti-spam.

### Corpus delta
- Adds exact class-level proof that custom workflow JavaScript is executed through the platform JavaScript service.
- Adds exact destructive table/column list for 0.3.x migration.

### Open questions
- Does `AdminJavascriptService` impose class access, timeout, resource or thread isolation limits?
- Can lower-privileged campaign admins write scripts, or is there an additional permission boundary?
- Are shortened URLs protected against open-redirect abuse/enumeration?
- Are workflow executions idempotent and safe after restart?
- Do conversion events have anti-forgery/rate-limit controls?

## consulting

### Metadata
- Marketplace latest/analyzed artifact: `0.1.7` / `0.1.7`; Java `1.8`; category `Website`; price `0.0` (free: `true`); updated `2026-11-27 05:10:14 UTC`.
- Artifact ZIP: HTTP `200`, size `1084475` bytes, SHA256 `d7a1d83720405572b6621e378334c9eec64f466a1986df28cb6ff7ca84c61e82`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.1.7, web-plugin v0.1.7, theme v0.1.7. Dependencies: ecommerce, ezyaccount, ezyarticle, ezycrm, ezylogin, ezyoa, ezysupport. Parsed inventory: 46 classes, 0 tables, 0 SQL files, 15 raw route annotations.
- Positioning: Consulting website theme/plugin bundle: service pages, FAQ/document pages, consultation registration forms and history. It is not a scheduling/booking engine.

### Artifact/mechanism inventory
- 15 raw route annotations, all web/theme-facing. No own SQL files or tables.
- `ServiceController.servicesGet` delegates listing composition to ezysupport `SupportViewBuilderDecorator.addServiceInformationPagination`; service detail uses ezyarticle `WebPostValidator.validatePublishedPostSlugWithTypeAndLanguage` with `EzySupportPostType.SERVICE`.
- This independently confirms the corpus correction: the services catalog is ezyarticle posts of custom post type `SERVICE`, not a consulting-owned service table.
- `WebConsultationValidator` requires service id, requester name, phone number and description; validates email/phone, length limits, rejects script tags and iframes, then resolves the service title through ezysupport `WebServiceInformationService`.
- `WebConsultingRequestToModelConverter` converts registration into ezysupport `AddContactUsMessageModel` with mail type `REGISTER_CONSULTATION`, metadata `{supportServiceId: <id>}`, sender name/email/phone, subject `Register consultation of <title>`, and an HTML message linking to `/ezyarticle/posts/{id}/edit`.
- No booking slot, calendar, staff assignment, scheduling state machine, or consultation-owned persistence exists in this artifact beyond contact-us delegation and whatever ezysupport/ezymail store.

### Data model and migrations
- Zero plugin tables and zero SQL files. Data persistence is delegated to ezyarticle/ezysupport/ezymail contact-us machinery.

### Integration/trust boundaries
- Aggregated module dependencies include ecommerce, ezyaccount, ezyarticle, ezycrm, ezylogin, ezyoa and ezysupport. Bytecode confirms direct composition on ezysupport service/contact-us/view decorators plus ezyarticle posts. This is a composition theme/plugin, not a standalone CRM or booking product.
- Collects requester name/email/phone/enterprise/description — direct PII.
- Input validation blocks script tags/iframes, but rendering/storage safety depends on ezysupport/ezyarticle sanitization.
- Unauthenticated registration endpoint can be spammed unless captcha/rate controls exist elsewhere.

### Upgrade/rollback risk
- Very low schema risk because no migrations. Operational risk is dependency/version compatibility with ezysupport/ezyarticle post type and contact-us behavior.

### Runtime verification matrix
- Existing corpus correction in open-questions is confirmed by artifact bytecode. Runtime theme rendering and form submission remain unverified in this lane.
- Still needs sandbox: exact mounted paths, whether `/` takeover conflicts with other themes, registration delivery into contact-us inbox/email, validation behavior, multilingual rendering.

### Corpus delta
- Corrects older shallow profile if it implied services were absent: services exist as CMS posts.
- Adds exact registration-to-contact-us conversion fields and validation rules.

### Open questions
- Does consultation history expose only the requester’s own submissions or can identifiers enumerate others?
- Does ezysupport persist these messages, send email, or both under the active configuration?
- Is HTML rendered/sanitized safely in the contact-us inbox?
- Does the theme root `/` conflict with other site routing?

## ezyrating

### Metadata
- Marketplace latest/analyzed artifact: `0.4.6` / `0.4.6`; Java `1.8`; category `Utilities`; price `0.0` (free: `true`); updated `2026-11-27 03:31:39 UTC`.
- Artifact ZIP: HTTP `200`, size `1255565` bytes, SHA256 `a03b679334ef84b779f0b68dc52d56b21ef76c7297ea3153a3eeec627dab9b9d`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.4.6, web-plugin v0.4.6. Dependencies: ecommerce, ezyarticle, ezymail. Parsed inventory: 586 classes, 23 tables, 20 SQL files, 58 raw route annotations.
- Positioning: Behavioral analytics and rating layer: user-item actions, ratings, journey sessions/touchpoints, item statistics and search/data-index helpers.

### Artifact/mechanism inventory
- 23 tables, 58 raw route annotations. Public web annotations include unauthenticated `POST /user-item-actions/add`, unauthenticated `POST /user-item-ratings/add`, authenticated save/delete/toggle rating endpoints, and public rating queries.
- Event handlers expose exact event names `ezyrating_add_user_item_action`, `ezyrating_get_last_user_action`, `ezyrating_fetch_total_action_count_map_by_item_ids`, and `ezyrating_fetch_search_result_count` for ecommerce/omnichannel-style integrations.
- Appender families include item action ingestion, item view aggregation, order-item statistics/backfill, daily item statistics, journey session close, journey hourly/touchpoint backfill, rating-history aggregation, mail unsubscribe/resubscribe.
- The action model stores item type/name/id, action type, user id, IP, URI, trigger name/action, user agent, referrer/domain/session/touchpoint metadata, enabling behavioral analytics but also creating a privacy-sensitive tracking surface.

### Data model and migrations
- `ezyrating_user_item_actions` has unique key `(item_type,item_name,item_id,action_type,from_user_id,from_ip)` and aggregate counts/time. Histories have 20 columns and indexes on action/user/item.
- `ezyrating_user_item_ratings` unique key `(item_type,item_id,rating_type,from_source_name,from_user_id)`; summary `ezyrating_item_ratings` unique key `(item_type,item_id,rating_type)` with total/count/average decimals.
- `ezyrating_daily_item_statistics` unique key `(item_type,item_id,statistic_name,record_type,statistic_date)`. No FK constraints parsed.
- Migrations are mostly additive/index changes; no destructive DROP TABLE/TRUNCATE was found in this artifact scan.
- Parsed table set (23): `ezyrating_active_visitors`, `ezyrating_daily_funnel_visitors`, `ezyrating_daily_hourly_searches`, `ezyrating_daily_hourly_touchpoints`, `ezyrating_daily_hourly_visits`, `ezyrating_daily_item_statistics`, `ezyrating_daily_journey_links`, `ezyrating_daily_journey_paths`, `ezyrating_daily_journey_touchpoint_nodes`, `ezyrating_daily_journey_touchpoints`, `ezyrating_daily_statistics`, `ezyrating_daily_visitors`, `ezyrating_item_actions`, `ezyrating_item_ratings`, `ezyrating_monthly_journey_touchpoints`, `ezyrating_realtime_snapshots`, `ezyrating_user_item_action_histories`, `ezyrating_user_item_actions`, `ezyrating_user_item_rating_histories`, `ezyrating_user_item_ratings`, `ezyrating_visitor_session_steps`, `ezyrating_visitor_sessions`, `ezyrating_visitors`.

### Integration/trust boundaries
- Feeds omnichannel outbound analytics through `ezyrating_user_item_action_histories`. Can be used by ecommerce for product views/cart/order behavior and ezymarketing segmentation, but exact automatic producers are integration-dependent.
- Behavioral tracking with IP, user agent, referrer, session/touchpoint data is privacy-sensitive.
- Unauthenticated write endpoints are abuse/forgery surfaces requiring validation/rate limiting.

### Upgrade/rollback risk
- Low-to-moderate schema risk; many index additions and varchar widening, no major destructive migration found. Backfill appenders can be expensive on large datasets and need controlled rollout.

### Runtime verification matrix
- Existing corpus has pipeline verification for event ingestion/analytics in parts; this lane did not re-run it.
- Artifact-only here: exact route authentication annotations, table unique keys, appender families.
- Still needs sandbox: duplicate ingestion semantics, unauthenticated abuse resistance, rating save/toggle correctness, backfill idempotency/performance, journey session close behavior.

### Corpus delta
- Adds exact omnichannel consumption contract and cursor table.
- Sharpens privacy classification: IP/user-agent/referrer/journey metadata are collected in first-party tables.

### Open questions
- Can unauthenticated clients forge or spam action/rating events at scale?
- How are duplicate actions coalesced into totals and histories?
- Are IP/user-agent retention and deletion policies configurable?
- Which producers automatically emit item actions in a free-stack storefront?

## ezysupport

### Metadata
- Marketplace latest/analyzed artifact: `0.6.4` / `0.6.4`; Java `1.8`; category `Utilities`; price `0.0` (free: `true`); updated `2026-12-03 11:38:33 UTC`.
- Artifact ZIP: HTTP `200`, size `863949` bytes, SHA256 `7027e47dcd2dfa9a8b064dae1c2e89b14d58fa7cc89c101219284b75e43ba22d`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.6.4, web-plugin v0.6.4. Dependencies: ezyarticle, ezymail. Parsed inventory: 393 classes, 3 tables, 8 SQL files, 158 raw route annotations.
- Positioning: Support/CMS utility layer plus unusually powerful operations tooling: contact methods/inbox, FAQs/recruitment/help posts, domain settings, social networks, templates/i18n, socket SSL, nginx/certbot/crontab host control.

### Artifact/mechanism inventory
- Only 3 own tables but 158 raw route annotations because it bundles broad settings/devops/CMS utility controllers.
- Host-control routes are explicit and feature-tagged `devops`: nginx settings/configuration/install/reload/maintenance, certbot install/check/issue SSL, crontab install/start/stop auto-restart service.
- Artifact/runtime corpus already proved shell interaction indirectly through an `nginx: command not found` response; this lane verifies the annotation/feature surface but did not execute host commands.
- Support content composition includes ezysupport `SERVICE` posts used by consulting. Contact-us infrastructure accepts consulting registration messages.
- Runtime i18n edit surfaces and multi-domain settings can alter user-facing content/behavior across admin/web/management lanes.

### Data model and migrations
- `ezysupport_contact_methods` stores typed contact entries with icon/url/priority/status. `ezysupport_domain_settings` stores per-domain site identity, descriptions, IPv4/IPv6 and priority. `ezysupport_social_networks` stores platform/profile/share/page/group/app metadata. No FK constraints parsed.
- Only additive/index migrations were found; no destructive DROP TABLE/DDL data loss in this artifact.
- Parsed table set (3): `ezysupport_contact_methods`, `ezysupport_domain_settings`, `ezysupport_social_networks`.

### Integration/trust boundaries
- Depends on ezyarticle/ezymail. Provides service-catalog and contact-us machinery consumed by consulting; provides infrastructure operations independent of commerce.
- Most dangerous free plugin in this lane: host command/process/configuration control.
- PII in contact-us and service registration flows.
- Domain/i18n/template control can alter every user-facing page.
- Treat devops credentials as equivalent to host administrator even if the app attempts constrained operations.

### Upgrade/rollback risk
- Schema risk low. Operational/security risk high because host-control behavior depends on host filesystem, nginx/certbot/crontab presence and permissions.

### Runtime verification matrix
- Existing corpus runtime verification is strong for route registration and some shell-error evidence. Artifact-only here: exact `devops` feature annotations and current 0.6.4 schema inventory.
- Still needs sandbox: whether non-superadmin roles can be granted `devops`; exact command injection/escape constraints; contact-us persistence/spam behavior; socket SSL upload/reload safety.

### Corpus delta
- Refines the security discussion: host-control routes are annotated `@EzyFeature("devops")`; the unresolved question is whether that feature is assignable/usable for non-superadmin roles, not whether the tag exists.
- Adds consulting service/catalog dependency as a concrete composition contract.

### Open questions
- Can `devops` be granted to ordinary admin roles, or is it effectively superadmin-only?
- Are command arguments safely encoded for nginx/certbot/crontab operations?
- What exact filesystem paths are read/written?
- Does contact-us spam/delete expose PII or audit gaps?
- Are SSL private keys uploaded/stored safely?

## lucky-wheel

### Metadata
- Marketplace latest/analyzed artifact: `0.0.1` / `0.0.1`; Java `1.8`; category `Game`; price `0.0` (free: `true`); updated `2022-10-15 01:03:49 UTC`.
- Artifact ZIP: HTTP `200`, size `6072781` bytes, SHA256 `de60d9716ce324ef933fa288e529357958f1f8cf270ecb984782705c11817c20`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.0.1, socket-app v0.0.1, socket-plugin v0.0.1, web-plugin v0.0.1, theme v0.0.1. Dependencies: none declared. Parsed inventory: 13 classes, 0 tables, 0 SQL files, 3 raw route annotations.
- Positioning: Small Phaser/websocket lucky-wheel game package, not a commerce/business subsystem.

### Artifact/mechanism inventory
- Five module types ship: admin plugin, web plugin, theme, socket plugin, socket app. There are no SQL files/tables.
- Socket plugin ships `wheel.json` with 8 fragments: `KEY` quantity ×1000, `STAR` quantities 50/100/150/200/500, and `EMPTY`; each fragment has quantity stock and spin ratio. It is loaded once into memory at socket startup, not persisted.
- `UserLoginController` handles socket login and guest login is allowed with `Guest#` prefix per zone settings. `WheelService` and `RequestController` implement spin/game behavior.
- Theme `HomeController` redirects `/` to `/index.html`, so activating the theme can take over the site root.

### Data model and migrations
- No database tables. Prize stock is in-memory and resets on socket restart; this is a correctness limitation for production prize control.

### Integration/trust boundaries
- Mostly standalone socket/game package; no commerce integration found.
- Guest access and ephemeral prize state allow abuse if used as a real promotion.
- Root redirect affects site routing.

### Upgrade/rollback risk
- No schema risk. Root-route takeover and websocket/guest access are deployment risks.

### Runtime verification matrix
- Existing corpus strongly runtime-verified socket boot, guest login, spin behavior and stock depletion. Artifact-only here: packaging/class inventory confirms the same mechanism.
- Still needs sandbox only if production behavior matters: concurrent stock decrement race, restart reset exploit, guest abuse/rate limiting.

### Corpus delta
- No major correction; confirms it is a demo/game with ephemeral prize state, not a promotion engine integrated with ecommerce vouchers.

### Open questions
- Are prize decrements atomic under concurrent websocket spins?
- Can guests farm prizes because login is anonymous?
- Does root takeover get precedence over other themes?

## task

### Metadata
- Marketplace latest/analyzed artifact: `0.0.1` / `0.0.1`; Java `1.8`; category `ERP`; price `0.0` (free: `true`); updated `2026-11-29 06:16:21 UTC`.
- Artifact ZIP: HTTP `200`, size `1237322` bytes, SHA256 `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.0.1, web-plugin v0.0.1. Dependencies: ecommerce, ezymarketing. Parsed inventory: 663 classes, 24 tables, 1 SQL files, 138 raw route annotations.
- Positioning: Internal project/task/KPI management plugin with Jira-shaped projects, boards, issues, sprints, releases, comments, outputs, watchers, KPI plans/metrics/reviews.

### Artifact/mechanism inventory
- 24 tables and 138 raw route annotations in one SQL file. Admin depends on ecommerce and ezymarketing; web module has no dependencies.
- Project/issue model includes unique project keys, per-project issue numbers, board columns with WIP limits, rank ordering, issue types/priorities/story points/epics/subissues/sprints/resolutions/due dates, polymorphic assignee/reporter/owner actor references.
- KPI model includes metrics, owner-scoped plans, plan items/progresses/daily reviews and issue-KPI links; campaign templates link tasks to marketing campaigns.
- Index appenders exist for projects/issues/versions/KPI plans/KPI metrics, indicating search/data-index integration.

### Data model and migrations
- `task_projects` unique key `project_key`; `task_issues` unique key `(project_id,issue_number)`; `task_board_columns` unique key `(project_id,issue_status)`; `task_kpi_metrics` unique key `code`; `task_kpi_plans` unique key `(owner_type,owner_id,period_type,start_date)`. No FK constraints parsed.
- Only `tables.sql` exists; no destructive migration in current artifact.
- Parsed table set (24): `task_board_columns`, `task_campaign_template_tasks`, `task_campaign_templates`, `task_issue_campaigns`, `task_issue_comments`, `task_issue_histories`, `task_issue_kpi_links`, `task_issue_labels`, `task_issue_links`, `task_issue_outputs`, `task_issue_versions`, `task_issue_watchers`, `task_issues`, `task_kpi_daily_reviews`, `task_kpi_metrics`, `task_kpi_plan_items`, `task_kpi_plans`, `task_kpi_progresses`, `task_labels`, `task_project_members`, `task_project_stars`, `task_projects`, `task_sprints`, `task_versions`.

### Integration/trust boundaries
- Polymorphic output and KPI links can point to commerce/marketing artifacts. Admin module dependency on ecommerce/ezymarketing suggests campaign/result linkage but exact runtime integration is thin.
- Internal business plans, performance/KPI data and staff assignments are confidential.
- Polymorphic actor/output references need strong authorization because no FK constraints enforce scope.

### Upgrade/rollback risk
- Low migration complexity because initial release has one create script. Future risk: large central schema and polymorphic references with no FK enforcement.

### Runtime verification matrix
- Existing corpus verified CRUD and default columns/Jira-shaped behavior in parts. Artifact-only here: exact schema unique keys and dependency inventory.
- Still needs sandbox: permission model per project, drag/drop transaction correctness, KPI calculations, web-lane usefulness, campaign integration.

### Corpus delta
- Adds concise evidence that this is both project management and KPI management, not merely a todo list.

### Open questions
- How are project-level permissions enforced beyond admin feature flags?
- Are board moves/rank updates atomic under concurrency?
- How are KPI progress values calculated and linked to commerce/marketing outcomes?
- Does web lane expose meaningful end-user functionality?

## ezyoa

### Metadata
- Marketplace latest/analyzed artifact: `0.4.4` / `0.4.4`; Java `1.8`; category `Chat`; price `0.0` (free: `true`); updated `2026-12-04 01:05:42 UTC`.
- Artifact ZIP: HTTP `200`, size `699984` bytes, SHA256 `e5ed1a37e263454e11c1954b0336f8e15177cc919848297d955eb806f5e2feaf`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.4.4, web-plugin v0.4.4. Dependencies: ezyarticle, ezychat, ezysupport. Parsed inventory: 356 classes, 5 tables, 8 SQL files, 39 raw route annotations.
- Positioning: Official-account/chat notification layer for Zalo OA/ZNS, Facebook Messenger and Telegram Bot; includes ecommerce payment-confirmation notification integration.

### Artifact/mechanism inventory
- 5 tables, 39 raw route annotations. Admin manages OA service settings/templates/users; web exposes OAuth callback and anonymous webhook endpoints `GET/POST /oa/{code}/webhook`.
- Zalo implementation evidence includes Open API endpoints, ZNS template endpoint, OAuth2 token flow with PKCE (`code_verifier`/`code_challenge`), refresh tokens, webhook signature constants and follower sync.
- `AdminPaymentConfirmationNotificationEventHandler` listens to exact event `ecommerce_payment_confirmation_notification`. It requires LETTER content template named `payment_confirmation`, a default OA service code, a resolvable OA service, and a mapped OA user for `userId`; otherwise it returns silently. It translates the template with the event map/locale and sends through `OAService.sendMessage`.
- The upstream chain is ecommerce `user_order_notification_append` → status `PAID` plus setting gate → `ecommerce_payment_confirmation_notification` → ezyoa message.

### Data model and migrations
- `ezyoa_oa_service_settings` unique keys on service code/name and stores app credentials/client key/PKCE verifier/challenge/notification channel. `ezyoa_oa_users` unique `(service_code,oa_user_id)` and maps platform user/admin ids plus display/phone/email/avatar.
- `ezyoa_oa_notification_templates` maps internal template ids to provider template ids/parameters. `ezyoa_oa_user_messages` maps inbound message ids/users to response templates. No FK constraints parsed.
- No destructive migration found.
- Parsed table set (5): `ezyoa_oa_notification_templates`, `ezyoa_oa_service_settings`, `ezyoa_oa_user_message_channels`, `ezyoa_oa_user_messages`, `ezyoa_oa_users`.

### Integration/trust boundaries
- Consumes ecommerce payment confirmation events. Uses ezysupport/ezychat/ezyarticle dependencies. Sends outbound network calls to Zalo/Facebook/Telegram provider APIs.
- Stores provider credentials, refresh tokens, PKCE verifier/challenge, phone/email/user mappings.
- Webhook endpoints are anonymous and must verify signatures.
- Payment/order notifications can leak financial/PII data to chat channels if templates or mappings are wrong.

### Upgrade/rollback risk
- Low schema risk; one PK/index rebuild. Operational risk high because credentials/templates/provider APIs must align.

### Runtime verification matrix
- Existing corpus has artifact-level Zalo depth but little/no end-to-end provider verification. Artifact-only here: exact payment-confirmation chain and silent-drop conditions.
- Still needs sandbox/provider staging: Zalo OAuth/PKCE, webhook signature verification, follower mapping, ZNS template send, failure/retry behavior, ecommerce payment→OA end-to-end.

### Corpus delta
- Adds exact event name, template type/name, required settings and silent no-op conditions for payment confirmation.
- Clarifies that notification delivery depends on user-to-OA mapping; a paid order does not itself guarantee a message.

### Open questions
- Are webhook signatures enforced for every provider and environment?
- How are OAuth tokens refreshed and protected?
- Are failed sends retried or logged durably?
- What personal data is included in ZNS templates?
- Does the silent return mask misconfiguration in operations?

## meeting

### Metadata
- Marketplace latest/analyzed artifact: `0.0.1` / `0.0.1`; Java `1.8`; category `Chat`; price `0.0` (free: `true`); updated `2026-11-28 10:50:22 UTC`.
- Artifact ZIP: HTTP `200`, size `13751824` bytes, SHA256 `bbdffaedbc0150b3344179dc0da39b4540bebfb2aeb1782270618a4d67063884`. No download/compatibility failure occurred for core 1.6.3.
- Modules: admin-plugin v0.0.1, web-plugin v0.0.1. Dependencies: ecommerce, ezyaccount, ezychat, ezylogin. Parsed inventory: 429 classes, 8 tables, 1 SQL files, 99 raw route annotations.
- Positioning: Meeting/virtual-room plugin with LiveKit/Jitsi provider management, guest access, invitations, moderation, notes, chat and transcription segments.

### Artifact/mechanism inventory
- 8 tables, 99 raw route annotations. Admin manages meetings/rooms/providers/settings; web exposes meeting room APIs for users/admins/guests.
- `AdminApiLiveKitServerController` routes install/start/stop/restart embedded LiveKit under feature `settings_management`, not a meeting-specific feature. `AdminLiveKitServerManager` downloads release metadata/binaries from GitHub or Homebrew, writes `bin/livekit-server`, `config/livekit.yaml`, `livekit.pid`, and starts it via `sh`; no checksum/signature verification constant or digest call was visible in the inspected bytecode.
- `AdminSystems` uses `java.lang.ProcessBuilder`, redirects output to temporary `meeting-command-*` files, waits with timeout and forcibly destroys timed-out processes.
- `AdminJitsiDockerManager` generates `install.sh`, `docker-compose.yml`, certificate sync scripts, builds a `sudo bash <<'MEETING_JITSI_SETUP'` command and runs `sudo docker compose ... down` for stop. It also contains a `TrustAllManager` for server checks.
- Web meeting API methods are not class-level `@Authenticated` because they support mixed actors/guests. They receive `@UserId` injection and use `RequestArguments`/actor validators; `validateActor` throws HTTP unauthorized when no actor. This is an intentional custom actor model, but authorization correctness still needs runtime tests.
- `MeetingActorControllerService` returns a USER actor when actorType is not ADMIN and injected userId is positive; ADMIN actor is derived through admin controller service. `actorType=GUEST` is rejected in `WebMeetingActorValidator`; guest joining appears mediated by guest registration/invitations rather than direct actorType.

### Data model and migrations
- `meeting_meetings` unique `room_name`, with parent/provider/type/title/content/chat/owner/access/passcode/lock/status/time fields. Participants unique `(meeting_id,participant_type,participant_id)`. Invitations unique `token_hash` with max/use/expiration. Transcript segments carry speaker/language/content/offsets/confidence. Provider settings unique `provider_code` and include server URL/API key/token TTL.
- Only one `scripts.sql`; no destructive migration found. No FK constraints parsed.
- Parsed table set (8): `meeting_meeting_invitations`, `meeting_meeting_notes`, `meeting_meeting_participants`, `meeting_meeting_transcript_segments`, `meeting_meetings`, `meeting_provider_settings`, `meeting_rooms`, `meeting_virtual_backgrounds`.

### Integration/trust boundaries
- Depends on ecommerce/ezychat admin-side and ezyaccount/ezychat/ezylogin web-side. Uses ecommerce geography for physical rooms and ezychat channels for in-meeting chat. Makes host network/process calls for LiveKit/Jitsi.
- Host command execution/downloading/docker control is critical.
- Video meetings, transcripts, notes, guest identities and invitation links are sensitive communications data.
- Infrastructure endpoints use generic settings feature; RBAC review mandatory.

### Upgrade/rollback risk
- Schema risk low. Operational/security risk very high because plugin can download executables, write config/scripts and execute shell/docker commands on the host.

### Runtime verification matrix
- Existing corpus verified routes/schema but not full media/session behavior. Artifact-only here: exact process-control classes and feature annotation surface.
- Still needs sandbox/nonproduction host: permission boundaries for install/start/stop, command injection resistance, guest/invitation/passcode authorization, LiveKit/Jitsi token security, transcript privacy and media quality.

### Corpus delta
- Adds exact evidence that sensitive infrastructure control is under generic `settings_management`, which broadens the RBAC concern.
- Adds exact `sudo bash`/docker/GitHub-download mechanisms absent from shallow feature lists.
- Refines web auth: lack of `@Authenticated` is not automatically a bug because mixed guest/user/admin actor resolution is custom, but it must be tested.

### Open questions
- Can any admin role with `settings_management` install/start/stop media servers?
- Are install inputs and paths shell-safe and constrained?
- Is the TrustAll TLS logic limited to health checks or used in sensitive traffic?
- Are passcodes/token hashes/invitation permissions sufficient against guest spoofing?
- Are transcripts/notes participant-visible only as intended?

## Consolidated unverified items

- No sandbox runtime testing was performed in this lane. Every mechanism not explicitly labeled as corpus-runtime-verified remains artifact-only.
- Raw annotations do not prove runtime route mounting; each deployment must inspect web/admin route logs after activation.
- No legal, tax, accounting-statute, privacy-law, or compliance correctness is asserted anywhere in this report.
- EzyERP was not inspected; accounting/EzyERP integration claims are limited to boundary uncertainty.
