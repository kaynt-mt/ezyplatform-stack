# ezycrm

Customer relationship management — **in reality a broad CRM suite**: B2B-shaped customer records with Vietnamese company/tax data, sales-pipeline state, customer-portrait/RFM analytics, staff assignment with commissions, user groups with roles, subscriber-role intake, and an events-management subsystem with locations, sessions, participants and check-in state.

- **Marketplace version inspected:** runtime/artifact deep dive `0.6.3`; latest artifact-reviewed release `0.6.4` (runtime not yet verified) · **Core:** 1.6.3 · **Deep dive:** [../research/ezycrm-deep-dive-2026-12-10.md](../research/ezycrm-deep-dive-2026-12-10.md)
- **Method:** runtime route/schema extraction plus artifact/runtime cross-check on 2026-12-10.
- **Safety posture:** unsafe for production-like customer/PII use without compensating controls. The most serious issue is that customer-history snapshots replicate user password hashes and activation keys into the CRM history table.

---

## Feature inventory

Status: ✅ runtime/dev verified · 🫙 artifact-only · ⚠️ verified with serious caveat · ❌ absent · ❓ unknown

| Feature | Status | Evidence / caveat |
|---|---|---|
| Customer list/update + rich customer model | ⚠️ | `GET /customers` live; 73-column customer row. `PUT /customers/{username}` is full overwrite, not patch — `{}` wipes fields while returning 204. |
| Customer pipeline states | ⚠️ | `lead_stage/lifecycle_stage/customer_type/customer_status` exist, but arbitrary strings persist; no controlled vocabulary validation in the inspected path. |
| B2B company records with Vietnamese tax data | ✅ | company/tax/invoice/legal-representative fields exist and persist. |
| Revenue/order rollups on customer | 🫙 | columns exist; correctness depends on portrait/statistics appenders and runtime was not tested. |
| Marketing-consent fields | ⚠️ | `email_opt_in/sms_opt_in/gdpr_consent_at` are storage fields only; no enforcement machinery is proven. |
| Customer custom data + meta | ✅ | admin CRUD/pagination exists; web self-meta read/increment is configuration-gated. |
| Customer tags/media/relationships | ✅/🫙 | routes and schema exist; media link rows are row-level idempotent in 0.6.3 but repeated saves still append duplicate history rows. |
| Staff assignment with commission | ⚠️ | routes exist under broad `shop_management` feature; validate least-privilege impact before use. |
| Customer history audit | ⚠️ | 90-column denormalized snapshots. **Critical:** snapshots copy `password` and `activation_key` from the user row into the history table. Curated admin API responses omit those fields, but SQL/database/backup access exposes them. |
| Customer portraits/RFM analytics | 🫙 | real implementation exists, with ecommerce/ezyarticle/ezymail fetchers and transactional counter writes; numeric correctness/runtime behavior untested. |
| Events management subsystem | ⚠️ | admin event/location/session/participant/group routes exist, but runtime could not create a valid baseline event due persistence `ConstraintViolation`; web event APIs are artifact-dead. |
| Event check-in workflow | ⚠️ | admin approval endpoint exists; web self-check-in controller is unwired/dead; approval-state/location validation unresolved. |
| User groups with roles | 🫙 | schema/routes exist; valid baseline creation/enum acceptance not runtime-proven. |
| Web subscription intake | ⚠️ | feature-gated off by default. When enabled, validation works and duplicate subscribe is idempotent, but subscribers become archived core users with subscriber role and no consent-evidence payload beyond email. |
| CRM keyword indexing | ⚠️ | appenders replicate PII into search keyword indexes if enabled; they are off by default. |
| Auto-provisioning from platform activity | ⚠️ | corrected nuance: normal registration/order/payment does not generally provision customers, but new-user ecommerce quick checkout emits `SET_USER_ADDRESS`, which ezycrm consumes into customer+history rows. Ecommerce order-user backfill can also emit `ezyaccount_update_user` when enabled. |

### What ezycrm does NOT do

| Gap | Status |
|---|---|
| Dedup/merge of duplicate customers | ❌ verified absent — no merge/dedup/combine surface. |
| Complete marketing-consent management | ❌ — stores flags/timestamps but does not prove consent capture/enforcement. |
| Working web event APIs/check-in on stock install | ❌ artifact-dead — `@Api` classes lack `@Controller` route eligibility. |
| Automatic CRM population for every registration/order/payment | ❌ — only event-specific paths such as quick-checkout address capture are proven. |
| Credential-safe history snapshots | ❌ — password hash and activation key are replicated into history rows. |

---

## Endpoint inventory

Parent artifact scan reconciled the older runtime count: **83 unique admin method+URI routes** when `otherUris` aliases are counted. A naive method-only scan sees 79 annotations because aliases are missed. Mount prefix: `/ezycrm/api/v1/` admin lane.

### Customers and customer operations

- `GET /customers` — list/search.
- `PUT /customers/{username}` — **destructive full overwrite**, not patch.
- `GET /customers/{customerId}/histories` — audit history.
- media, custom data, meta, tags, keywords, portrait, relationships and assigned-staff/commission endpoints as listed in the deep dive.

### Events and groups

- event CRUD/search/copy/description;
- locations and sessions CRUD/copy;
- participant CRUD, check-in-status counts and approval;
- event-user-groups;
- user-groups, members and roles.

### Web lane — live

- `POST /api/v1/ezycrm/subscribe`
- `GET /api/v1/ezycrm/customers/{customerUserId}/meta/{metaKey}`
- `POST /api/v1/ezycrm/customer/meta/{metaKey}/increase`

### Web lane — artifact-dead/unwired

- event API controller;
- event participant API controller;
- event participant check-in view controller.

Do not design a customer-facing event/check-in flow around these stock classes without adding/verifying a real controller.

---

## Entity model

Runtime sandbox extraction observed 19 `ezycrm_*` tables:

- core customer/data/history;
- portrait, counters, interests, statistics;
- events, locations, sessions, participants/history, event user groups;
- user groups, members, roles, member roles and histories.

Important shape:

- `ezycrm_customers.user_id` is the primary key and is 1:1 with `ezy_users.id`;
- `ezycrm_customer_histories` is a 90-column denormalized snapshot and includes credential fields copied from the user row;
- schema has no foreign keys; integrity and deletion behavior are application-controlled;
- scripts include destructive/rewriting operations (`DROP COLUMN`, index/key rebuilds) even though there is no `DROP TABLE`;
- `alter-customer-data-value-size.sql` changed in place from `varchar(350)` to `varchar(300)`, so fresh and upgraded installs can diverge under filename-keyed migration tracking.

---

## Integration surfaces and automation

### Consumes / depends on

- ecommerce geography, shops, products, orders/order histories and checkout user creation;
- ezyarticle posts for event descriptions and content-interest analytics;
- ezymail mail/click/unsubscribe data for portrait analytics where available;
- core users, roles, metadata, media and settings.

### Event provisioning paths

- `SET_USER_ADDRESS` — emitted by ecommerce for a new quick-checkout user; ezycrm saves customer address and creates a customer row if absent.
- `ezyaccount_update_user` — emitted by ecommerce `AdminUserFromOrderAppender` when that appender is enabled; ezycrm updates/creates customer state.

### Operational appenders

Ten concrete operational appenders exist and all are off on fresh install:

1. customer index;
2. customer portrait;
3. portrait backfill;
4. portrait change watcher;
5. portrait shopping-habit backfill;
6. portrait statistic;
7. subscriber role assignment;
8. subscribers notification;
9. user index from customer data;
10. user event from order.

`AdminAbstractCustomerHistoryAppender` is abstract and not operational.

High-risk examples:

- subscriber appender scans non-deleted users and mass-assigns the subscriber role without opt-in filtering;
- customer index appender full-backfills PII into keyword indexes;
- user-event-from-order appender full-backfills order history from page token `0` on first enablement.

Do not enable these wholesale.

---

## Security/privacy notes

1. `ezycrm_customer_histories` must be treated as credential-bearing because it contains password hashes and activation keys.
2. The admin history response omits credential fields; that does not protect SQL dumps, backups, replicas, analytics exports or direct database readers.
3. Customer PUT writers must send complete desired state; sparse writes destroy omitted fields.
4. Pipeline vocabularies must be enforced outside the plugin until upstream validation exists.
5. Subscriber role assignment is not proof of marketing consent.
6. Portrait analytics combines commerce, content and email behavior into a high-density profiling store.
7. Physical event attendance/check-in data adds another sensitive behavioral category.

---

## Known gaps + open questions

- Event/group valid baseline and enum acceptance unresolved — runtime persistence failed with `ConstraintViolation` before bogus-value persistence could be tested.
- Check-in approval replay/location correctness unresolved.
- Metadata cross-user behavior under non-empty configured key sets unresolved.
- RFM/portrait numeric correctness and appender concurrency/idempotency unresolved.
- Migration failure/rollback behavior unresolved, especially around destructive column/index changes.
- Settings keys are visible in artifact and settings endpoint, but production-safe operational values require a separate rollout review.

## Evidence log — 2026-12-10

1. Artifact comparison 0.6.2→0.6.3: ZIP hashes, six changed classes, DataMapping/UserRole id-model compatibility correction.
2. Parent artifact scan: 83 unique admin method+URI routes including `otherUris` aliases; live/dead web controller wiring.
3. Runtime evidence: customer overwrite, bogus vocabulary persistence, subscriber gate/validation/idempotency, metadata gating, appender default-off state.
4. Runtime + artifact evidence: password hash/activation-key replication into customer history, with values redacted/length-only.
5. Central report: [../research/ezycrm-deep-dive-2026-12-10.md](../research/ezycrm-deep-dive-2026-12-10.md)

## Release delta 0.6.4 — pagination + model hydration correction (artifact-only, 2026-12-15)

`ezycrm-0.6.4.zip` is 1,812,039 bytes, 182 entries, SHA-256 `4ca3b019131400a33ba4ff945b9bd6c6d263efea39e3ca26ff1043f928c41433`. The release note says paging was added for customer portrait interests, event participant history, user group roles, group member roles and their change history. Artifact comparison shows admin +19 classes, web +19 classes, SDK +66 classes and five changed classes.

Two model corrections matter operationally: `UserGroupMemberRoleModel` moves to `(id,userGroupMemberId,userGroupRoleId,createdAt)`, and event participant history moves to `eventParticipantId` while adding notes/check-in/check-out fields and removing `updatedAt`. There is no SQL delta because the 0.6.3 schema already contained the newer shape; treat 0.6.4 partly as a hydration/mapping correction, not just a pagination feature.

Do not bump the pin until seeded rows for roles/history/events/interests prove pagination output matches SQL rows without shifted or null fields. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).

[Back to the plugin index](README.md)
