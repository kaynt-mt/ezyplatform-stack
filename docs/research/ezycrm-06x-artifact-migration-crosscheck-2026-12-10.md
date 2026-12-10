# ezycrm 0.6.2 → 0.6.3 — independent artifact/migration cross-check

> **Parent correction banner — 2026-12-10.** This lane report is retained as raw independent input, not final truth. Its “11 appenders” count includes one abstract class; corrected count is 10 concrete operational appenders. Its claims that the subscriber appender consumes ezymarketing rows into CRM user groups are retracted by the lane's supplemental bytecode check: the appender scans core non-deleted users and mass-assigns core subscriber roles. Its absolute “no automatic customer creation” wording is also too broad: ezycrm event consumers can create/update customers on `SET_USER_ADDRESS` and `ezyaccount_update_user`, even though no appender directly calls `addCustomer`. See `ezycrm-deep-dive-2026-12-10.md` for the integrated verdict.

Date: 2026-12-10 · Lane: artifact-only · Verdicts: CONFIRM / REFINE / INSUFFICIENT / RETRACT

## 1. Artifact identity & release delta
| version | sha256 | size |
|---|---|---|
| 0.6.2 | dc302b80104e2068a2199690adc56dadd309a2b191e09eba591a272d1a71a711 | 1,705,343 |
| 0.6.3 | 90892997e404534b1045d7ac30ae851b0086a6a76e21770d800403f365736663 | 1,706,797 |

Modules: sdk/admin/web (no socket). Top-level class counts identical: 285 sdk / 294 admin / 128 web in both versions. Delta is small: 6 changed non-META classes — sdk `EzyCRMDataMappingRepository` + `CustomerMediaService`; admin `AdminEzyCRMSubscriberAppender` + `AdminEzyCRMDataMappingRepository`; web `WebEzyCRMDataMappingRepository` + `WebEzyCRMUserRoleService`. The data-mapping repository changed in ALL THREE modules — a data-mapping query correction is the core of this release.

## 2. SQL/migration inventory — 45 scripts, two same-filename hazards CONFIRMED
- **`alter-customer-data-value-size.sql` content changed in place**: 0.6.2 `MODIFY data_value varchar(350)` → 0.6.3 `varchar(300) DEFAULT ''`. Under the filename-keyed runner, installs that already ran 0.6.2's version never re-execute — **schema drift by install generation: upgraders keep varchar(350), fresh 0.6.3 installs get varchar(300)**, same plugin version. Had it re-run, the narrowing would risk data truncation; since it never re-runs, the practical impact is silent divergence.
- **`alter_user_group_member_role_history.sql` edited** (`DROP INDEX index_main_pagination` → `DROP INDEX index_pagination`) plus NEW `alter_tables_3.sql` re-adding `index_main_pagination` and dropping `index_pagination` — a migration-repair pair. Fragility: DROP INDEX of a non-existent index errors; whether a failing script aborts remaining migrations is unresolved (insufficient) but the ordering dependency is real.
- **Zero DROP TABLE anywhere; zero FOREIGN KEYs; 18 UNIQUE KEY constraints** (including vehicle-style composite keys). **No cross-plugin table mutation** — unlike ezydelivery, ezycrm never alters core/ecommerce/accounting tables.
- 19 tables: customers + customer_data + customer_histories + customer_portrait cluster (portraits/counters/interests/statistics) + events + event_locations(+sessions) + event_participants(+histories) + user_groups + members/roles + member/role histories. PII-heavy (see §9). Hard-delete risk: no destructive migrations, but FK absence means entity deletes orphan child rows silently.

## 3. Route/auth surface — MIXED wiring (contrast with ezydelivery)
Constant-pool scan per controller: `WebEzyCRMApiCustomerController` and `WebEzyCRMApiSubscriberController` have `@Controller` — **live-wired web API**; `WebEzyCRMApiEventController`, `WebEzyCRMApiEventParticipantController`, `WebEzyCRMEventParticipantCheckInController` lack it — dead unwired code. Corrects the ezydelivery-generalized assumption: wiring is per-controller, not per-plugin. Event/check-in customer-facing flows have no live web surface in ezycrm itself.

## 4. Appenders — corpus default-off claim CONFIRMED, auto-provisioning claim CONFIRMED
11 appenders: customer index, portrait (+backfill, +change-watcher, +shopping-habit-backfill, +statistic), subscriber, subscribers-notification, user-event-from-order, user-index-from-customer-data. **Zero defaultStarted overrides — all inherit core FALSE: fresh installs run no CRM aggregation/intake at all** until operator-enabled. Corpus claim CONFIRMED.
`AdminCustomerPortraitAppender` is `AdminDataAppender<Void,Void,Void>` — a scheduled batch recompute, not a row-consuming checkpoint pipeline (architecturally distinct; backfill companions exist separately).
**No automatic customer creation**: zero `addCustomer/createCustomer` calls in any appender — `AdminUserEventFromOrderAppender` consumes ecommerce OrderHistory (filtered by OrderStatus) into user EVENTS, and `AdminEzyCRMSubscriberAppender` consumes ezymarketing `ezycrm_subscriber` rows into user-group membership via `getSubscriberRoleId` — neither provisions customers. Corpus claim CONFIRMED: CRM customer records are manual/intake-form creations only.

## 5. Integration boundaries — artifact-confirmed
- **ecommerce**: order-history consumption (status-filtered) into events; customer table itself carries denormalized commerce aggregates (`total_revenue, total_orders, last_order_at, average_order_value, currency_id`) — computed by the (default-off) portrait/statistic appenders; exact computation/idempotency insufficient in budget.
- **ezymarketing**: subscriber rows consumed into CRM user-groups — the subscriber-intake bridge.
- **accounting**: no accounting entity references found in scanned appenders — no direct ledger/debt integration visible (insufficient for exhaustive claim; none observed).
- **identity**: linkage by user_id/admin_id throughout; ownership split (`owner_admin_id/owner_user_id/assigned_user_staff_id/assigned_admin_staff_id`).

## 6. Vocabulary/validation surface
Enums present: CustomerType, EzyCRMCheckInStatus, event/location/session/participant statuses+types, user-group/member/role statuses+types, GenderType — plus free-text columns `customer_status, lead_stage, lifecycle_stage` on the customer row itself (varchar pipeline fields — arbitrary-string risk depends on validator coverage, insufficient in budget). Consent fields exist structurally: `email_opt_in, sms_opt_in, gdpr_consent_at` — but no enforcement machinery visible at artifact level (consent is stored, not enforced — enforcement is downstream duty).

## 7. Server-side execution surfaces
None found — no Rhino/formula/script execution surface in ezycrm (contrast with accounting's Rhino formulas).

## 8. Audit/actor attribution
Rich history tables (customer_histories, participant/member/role histories) exist; `alter-event-participant-history-drop-updated-at.sql` drops updated_at from participant history — history rows are append-only snapshots. Actor attribution quality per write path: insufficient in budget.

## 9. Privacy inventory — highest-density PII plugin so far
`ezycrm_customers` columns include: identity linkage (user_id, identifier_code), contact preferences + consent timestamps, behavioral aggregates (total_revenue/orders, churn_risk_score, satisfaction_score, last_activity), pipeline state, and company/legal data (company_tax_code, tax_code, company_name, international/abbreviated names, company_email, department, decision_maker_level). customer_data is a key-value PII extension store (data_value varchar). Event participation + check-in/out timestamps (`alter-event-participant-add-check-in-out`) add physical-presence behavioral data. Combined: a full commercial-surveillance-grade profile store with no DB-level referential protection.

## 10. Unverified items (INSUFFICIENT, no guessing)
portrait/RFM exact computation + idempotency; pipeline free-text validation coverage; per-path actor attribution; migration-failure abort semantics; subscribers-notification appender payload surface; media handling in CustomerMediaService (changed in 0.6.3 but untraced).
