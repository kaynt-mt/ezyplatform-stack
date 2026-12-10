# EzyCRM 0.6.3 deep dive — artifact, runtime, migration, security/privacy and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact, migration and isolated-runtime evidence integrated; residual unverified items are explicit  
Scope: free `ezycrm` plugin 0.6.3, compared with 0.6.2, on EzyPlatform core 1.6.3 with ecommerce 1.6.2, ezyarticle and ezymail. This report does not implement fixes and is not privacy, GDPR, Vietnamese personal-data, consumer-law, marketing-consent, accounting, audit or legal certification.

## 1. Executive verdict

EzyCRM is much broader than a contact form: it is a B2B/B2C customer master, sales-pipeline and staff-assignment system, customer-portrait/RFM analytics engine, subscriber-role intake path, user-group/role system, and event-registration/venue/participant/check-in subsystem. It is also one of the highest-risk free plugins inspected so far because its customer-history model denormalizes user identity and operational data at very high density.

The most important artifact/runtime findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Customer-history snapshots replicate user credential material into `ezycrm_customer_histories`: the converter copies `password` and `activationKey` from `ezy_users` into every user-linked history row. Runtime length-only SQL evidence confirms bcrypt-length password values (`60`) on repeated `SAVE_CUSTOMER` rows and activation-key length `64` on `UPDATE_ADDRESS` rows for a quick-checkout user. The curated admin history response does **not** expose password/activation key fields, so this is not proven API exposure; it is still dangerous credential replication into a CRM audit table, backups and any SQL/database-reader trust domain. | Artifact-confirmed + runtime-confirmed |
| Critical | `PUT /customers/{username}` is a destructive full overwrite, not a patch. Runtime confirmed writing `notes=WIPE-TEST,tax_code=WIPE99`, then `PUT {}` returned 204 and both fields became `NULL`. Only selected system/rollup fields are preserved; most pipeline/company/contact fields are rebuilt from the request. A sparse integration or admin client can erase CRM data while receiving success. | Artifact-confirmed + runtime-confirmed |
| High | Customer pipeline vocabularies are not validated. Exact-key runtime probes persisted `BOGUS_TYPE`, `BOGUS_LEAD`, `BOGUS_LIFE` and `BOGUS_STATUS` into both the main row and history. The only visible customer-specific validation is duplicate tax-code checking; arbitrary `type/customerStatus/leadStage/lifecycleStage` strings are accepted. | Artifact-confirmed + runtime-confirmed |
| High | The subscriber appender is a mass-role assignment job, not an ezymarketing-list consumer and not a CRM user-group writer. When enabled, it scans non-deleted core users by id page token and writes core `UserRole` rows for role `subscriber`, without checking opt-in/consent. This is safe only because all operational appenders are off by default; enabling it casually can mark every user as a subscriber. | Artifact-confirmed lane correction |
| High | CRM population is not “none” in the absolute sense. Plain registration/order/payment does not generally provision customers, but ecommerce quick checkout for a **new** user emits `SET_USER_ADDRESS`; ezycrm consumes it and creates/updates a customer row plus history. Runtime confirmed quick-order users with address data receive CRM rows. Ecommerce's `AdminUserFromOrderAppender`, when enabled, can also emit `ezyaccount_update_user`, which ezycrm consumes as another create/update path. | Artifact-confirmed + runtime-confirmed nuance |
| High | Ten operational concrete appenders exist and all are off on a fresh install: nine direct `AdminDataAppender` implementations plus `AdminUserEventFromOrderAppender` through the ecommerce order-history base. `AdminAbstractCustomerHistoryAppender` is abstract and must not be counted as operational. Runtime observed no appender settings rows post-install. | Runtime-confirmed install state + artifact count correction |
| High | Customer/customer-data indexing appenders replicate personal data into keyword indexes. `AdminCustomerIndexAppender` starts at id page token `0` and indexes phone, username, display name, email, nickname, identifier/tax/company/invoice/contact fields; `AdminUserIndexFromCustomerDataAppender` starts at minimum timestamp and extracts `other_email` / `other_phone_number` custom data into user keywords. Enabling them is a privacy-amplification decision. | Artifact-confirmed |
| High | Customer-media save is only row-level idempotent. 0.6.3 reuses existing `customer_media` DataMapping rows, but still appends a new customer-history row on every save; repeated media saves can accumulate duplicate history entries. | Artifact-confirmed |
| High | Event/event-participant/check-in web APIs are artifact-dead on a stock install: they carry `@Api` but no `@Controller`/route eligibility. Subscriber/customer web APIs are live-wired. Web event check-in cannot be treated as a working customer flow without a custom controller or upstream fix. | Artifact-confirmed; runtime consistent with absent route surface |
| Medium | Event/group validation is strict about required fields/date shape, but runtime could not create a valid baseline event because a minimally valid epoch-millis payload failed at persistence with `ConstraintViolation`; therefore bogus `eventType/groupType` acceptance remains unproven. Empty-body event/group creation does produce bare 500 NullPointerException responses. | Runtime partial; artifact incomplete |
| Medium | Web subscriber intake is feature-gated off by default. With the gate enabled, empty/junk email produce 400 validation errors, valid and duplicate subscribe both return 204 idempotently, and the subscriber materializes as an `ARCHIVED` core user plus a core user-role row. With the gate off, probes return bare 500 rather than a clean feature-disabled response. The intake request carries email only; no consent text/version/source evidence is captured by this endpoint itself. | Runtime-confirmed + artifact-confirmed |
| Medium | Metadata read/increment are configuration-gated by empty-default setting sets. Authenticated self-increment for an unconfigured key is forbidden; anonymous access to the exact POST increment route returns bare 500 rather than a clean 401/403. Cross-user safety is not proven for all configured states. | Runtime positive control + artifact-confirmed |
| Medium | Portrait/RFM machinery is real but operationally dependent on multiple appenders and optional plugin data fetchers. It aggregates users even when no customer row exists, uses ecommerce/ezyarticle/ezymail fetchers where available, catches per-user/per-fetcher exceptions, and persists portrait counters transactionally with retry. Runtime correctness of RFM/portrait values was not tested. | Artifact-confirmed; runtime not tested |
| Medium | `PUT /event-participants/{id}/check-in/approve` approves a participant without validating the participant's current check-in state or the supplied location against the participant row in the inspected path; it then tries to propagate to a location-scoped row. Deep replay/location correctness remains untested because web check-in is dead and runtime did not reach a valid event fixture. | Artifact-confirmed; runtime not tested |
| Medium | Migration is not a clean additive-only evolution. There is no `DROP TABLE`, but scripts do drop columns/indexes/primary keys. `alter-events-add-subtitle.sql` drops `display_name`; group/member/role history migrations drop user/group/role columns and replace them with member/role ids; participant history drops `updated_at`; `alter-customer-data-value-size.sql` was edited in place from `varchar(350)` to `varchar(300)`, creating install-generation schema drift under filename-keyed migration tracking. | Artifact-confirmed migration evidence |
| Positive | Parent exact scan confirms the existing count of **83 unique admin method+URI routes** when `otherUris` aliases are counted. Admin APIs are feature/authentication-gated, and runtime anonymous admin access returns 401. Web customer/subscriber controllers are live; event web controllers are not. | Artifact/runtime positive controls |

## 2. Artifact identity and exact release delta

| Coordinate | ezycrm 0.6.2 | ezycrm 0.6.3 |
|---|---:|---:|
| ZIP SHA-256 | `dc302b80104e2068a2199690adc56dadd309a2b191e09eba591a272d1a71a711` | `90892997e404534b1045d7ac30ae851b0086a6a76e21770d800403f365736663` |
| ZIP size | 1,705,343 bytes | 1,706,797 bytes |
| Decompiled top-level Java files sdk/admin/web | 285 / 294 / 128 | 285 / 294 / 128 |
| Marketplace modules | web-plugin, admin-plugin | same |
| Marketplace latest version | — | 0.6.3, Java 1.8, price 0 |

Changed classes in 0.6.2→0.6.3:

- sdk: `EzyCRMDataMappingRepository`, `CustomerMediaService`;
- admin: `AdminEzyCRMSubscriberAppender`, `AdminEzyCRMDataMappingRepository`;
- web: `WebEzyCRMDataMappingRepository`, `WebEzyCRMUserRoleService`.

The decisive delta is a core-1.6.3 id-model compatibility correction. In 0.6.2 the data-mapping repository is keyed on composite `DataMappingId`; in 0.6.3 it is keyed on `Long` and lookup uses mapping name plus from/to ids. `WebEzyCRMUserRoleService` similarly moves away from composite-id existence checks toward `findByRoleIdAndUserId`. Treat 0.6.3 as a required compatibility/bugfix release for the current core rather than a feature release.

## 3. Schema and migration analysis

Runtime extraction confirms 19 `ezycrm_*` tables in the sandbox list:

- customer master/data/history/portrait set;
- events, locations, sessions, participants/history, event-user-groups;
- user groups, members, roles, member roles and their histories.

Important schema facts:

- no foreign keys; integrity is application-controlled;
- no `DROP TABLE` in inspected scripts;
- destructive/rewriting migration operations still exist: `DROP COLUMN`, `DROP INDEX`, `DROP PRIMARY KEY`-style table rebuild operations and column redefinition;
- 18 raw `UNIQUE KEY` lines exist across scripts, but their definitions evolve; `key_user_group_id_user_id` appears with different column definitions across migration generations — another install-generation schema-drift pattern;
- no ezycrm migration directly mutates core `ezy_users` in the way ezydelivery does, but subscriber writes mutate core user/user-role data at runtime.

Highest-risk migration details:

1. `alter-customer-data-value-size.sql` was edited in place between releases: `data_value` changed from `varchar(350)` to `varchar(300)`. Filename-keyed migration tracking means already-upgraded installs may never receive the change, while fresh installs do. Long values near the boundary can behave differently by install generation.
2. `alter-events-add-subtitle.sql` drops `display_name` before adding `subtitle`. This is destructive to any data in that column.
3. User-group member/role migrations drop `user_id`, `role_id` and `user_group_id` columns after adding replacement `user_group_member_id`/`user_group_role_id` columns. The scripts do not visibly backfill those replacement ids in the same files; upgraded data semantics require careful rehearsal before production migration.
4. The role-history index repair pair is fragile across schema states because it assumes/drops index shapes that may not exist uniformly across install generations.
5. Event participant history drops `updated_at`, reducing forensic detail for state mutation history.

These are artifact facts. Production migration order, failure atomicity and rollback behavior were not runtime-tested.

## 4. Customer master, overwrite semantics and validation

### 4.1 Customer row shape

A customer is a platform user: `ezycrm_customers.user_id` is the primary key and shares identity with `ezy_users.id`. The row combines:

- pipeline/sales state;
- owner and staff assignment;
- B2B/company/tax fields;
- personal contact/geography/demographic fields;
- marketing consent timestamps/flags;
- psychographic/rating fields;
- commerce rollups.

This consolidation is powerful but means a customer write touches a very broad personal-data record.

### 4.2 Full-overwrite update semantics

`CustomerService.saveCustomer` constructs a fresh entity from the request model. On update it preserves only selected system/rollup fields through `keepSystemFields` — creator ids and conditional preservation of revenue/order/contact/activity/rating fields when the new values are null/zero. Most pipeline/company/contact/profile fields are not preserved if omitted.

Runtime decisive sequence:

1. exact-key update wrote `notes=WIPE-TEST,tax_code=WIPE99`;
2. SQL confirmed both present;
3. `PUT {}` returned 204;
4. SQL confirmed both became `NULL`.

Therefore external synchronizers must always send a complete desired customer representation or must not use this endpoint as a patch API.

### 4.3 Validation boundary

Artifact validator logic checks duplicate `taxCode` against another user id. It does not validate `type`, `customerStatus`, `leadStage` or `lifecycleStage` against a vocabulary.

The first runtime reading appeared to show divergent semantics because the lane used unknown JSON keys `customerType`/`customerStage`; `AdminSaveCustomerRequest` is annotated `@JsonIgnoreProperties(ignoreUnknown=true)`, so those fields were silently ignored. Corrected exact-key probes using `type`, `leadStage`, `lifecycleStage`, `customerStatus` returned 204 and persisted all four bogus values in both main row and history.

This is a data-integrity defect: arbitrary statuses can enter reporting, filtering, lifecycle logic and history with no controlled vocabulary.

## 5. Customer history and credential replication

`EzyCRMEntityToEntityConverter.toCustomerHistory` copies the following user fields into history when a user exists:

```java
history.setUserId(user.getId());
history.setUuid(user.getUuid());
history.setUsername(user.getUsername());
history.setDisplayName(user.getDisplayName());
history.setPassword(user.getPassword());
history.setEmail(user.getEmail());
history.setPhone(user.getPhone());
history.setUrl(user.getUrl());
history.setAvatarImageId(user.getAvatarImageId());
history.setCoverImageId(user.getCoverImageId());
history.setActivationKey(user.getActivationKey());
history.setStatus(user.getStatus());
```

Runtime evidence uses lengths only and does not expose secrets:

- repeated `SAVE_CUSTOMER` rows for user 5: `LENGTH(password)=60`;
- `UPDATE_ADDRESS` rows for quick-checkout user 3: `LENGTH(password)=60`, `LENGTH(activation_key)=64`;
- admin actor attribution was correct on admin saves (`by_admin_id=1`), while system/event writes were actorless (`0,0`).

Important calibration: `AdminCustomerHistoryResponse` deliberately omits password/activation-key fields. This finding is **not** proof of API response exposure. It is proof of database/backup/logical-dump exposure and lateral trust-boundary expansion: anyone or anything with CRM history table access receives password hashes and possible activation keys for tracked users.

Additional privacy concern: the history table is a 90-column denormalized snapshot containing extensive personal, company, tax, contact, pipeline and scoring data. There is no visible retention/purge mechanism in the inspected artifact.

## 6. Route, authorization and metadata surface

### 6.1 Admin routes

Parent exact scan of 0.6.3 admin API controllers found **83 unique method+URI routes** when `otherUris` aliases are counted. This reconciles the older runtime count: a naive method-only scan sees 79 annotations because it misses alias URIs.

Admin controllers are generally `@Authenticated` and `@EzyFeature`-gated. Runtime confirmed anonymous admin customer access returns `401 {"token":"invalid"}`.

Feature separation exists but is broad. Assigned-staff/commission operations are under `shop_management`, not a dedicated least-privilege CRM-assignment feature. Operators with that feature can affect commercial assignment state and view commission-shaped data subject to role checks.

### 6.2 Web route wiring

Live artifact-backed web surface:

- `POST /api/v1/ezycrm/subscribe`;
- `GET /api/v1/ezycrm/customers/{customerUserId}/meta/{metaKey}`;
- `POST /api/v1/ezycrm/customer/meta/{metaKey}/increase`.

Artifact-dead/unwired web classes:

- event API controller;
- event participant API controller;
- event participant check-in view controller.

The live customer metadata controller uses self-vs-public branching:

- if authenticated user id equals `customerUserId`, read self metadata;
- otherwise read only metadata keys configured as publicly retrievable;
- increment is limited to keys configured in `ezycrm_allow_increase_customer_metadata_keys`.

Both sets default empty. Runtime positive control: authenticated increment of unconfigured key returns 403. Anonymous access to the exact increment POST route returns bare 500, an error-boundary defect; it is not evidence of successful anonymous mutation.

Cross-user metadata safety is not proven for all configured states. Do not make broad claims beyond the empty-default and positive-control evidence.

## 7. Subscriber intake and consent boundary

`ezycrm_allow_customer_subscribe` defaults false. When off, subscriber probes return bare 500 because the forbidden-action/error path is not cleanly mapped.

When enabled, runtime confirmed:

- `{}` → 400 `email required`;
- invalid email → 400 `email invalid`;
- valid email → 204;
- duplicate valid email → 204 idempotently, with still one user row;
- the subscriber is a core user with random UUID-shaped username/display name, status `ARCHIVED`;
- a core `ezy_user_roles` row is written for the subscriber role.

There is no separate subscriber table. This endpoint does not capture consent text, consent version, source page, IP evidence, double opt-in or explicit marketing-purpose metadata; it accepts only an email. Treat subscribe as a minimal identity/role intake primitive, not as a complete consent-management solution.

Separate and more dangerous: `AdminEzyCRMSubscriberAppender` scans non-deleted users and assigns the subscriber role without checking opt-in. Its corrected behavior is not ezymarketing consumption and not CRM user-group membership. It should remain disabled unless the operator intentionally wants every non-deleted user marked as subscriber.

## 8. Customer provisioning and appender automation

### 8.1 Corrected provisioning model

The older corpus statement “no platform event auto-provisions a customer” is too absolute.

Current evidence:

- plain registration/activation/order/payment did not create CRM rows in the runtime fixture;
- quick checkout for a **new** ecommerce user calls `SET_USER_ADDRESS` with user id and full address;
- ezycrm consumes `SET_USER_ADDRESS` through `EzyCRMSetUserAddressEventHandler` and calls `saveCustomerAddress`, creating a row if absent and writing `UPDATE_ADDRESS` history;
- ecommerce `AdminUserFromOrderAppender` can emit `ezyaccount_update_user` with geography/address data when that ecommerce appender is enabled;
- ezycrm consumes `ezyaccount_update_user` and creates/updates customer rows through `updateCustomer`.

Thus CRM population is not a general registration/order/payment pipeline, but there are real event-specific provisioning paths.

### 8.2 Operational appenders

Ten concrete operational appenders:

1. `AdminCustomerIndexAppender`
2. `AdminCustomerPortraitAppender`
3. `AdminCustomerPortraitBackfillAppender`
4. `AdminCustomerPortraitChangeWatcherAppender`
5. `AdminCustomerPortraitShoppingHabitBackfillAppender`
6. `AdminCustomerPortraitStatisticAppender`
7. `AdminEzyCRMSubscriberAppender`
8. `AdminEzyCRMSubscribersNotificationAppender`
9. `AdminUserIndexFromCustomerDataAppender`
10. `AdminUserEventFromOrderAppender`

`AdminAbstractCustomerHistoryAppender` is an abstract base and excluded.

Runtime observed no appender settings rows after install, consistent with default-off core semantics. Do not enable them wholesale. In particular:

- customer indexing full-backfills PII into keyword indexes from token `0`;
- user-index-from-customer-data scans custom `other_email`/`other_phone_number` from minimum timestamp;
- order-event appender full-backfills ecommerce order history from token `0` on first enablement and creates/removes event participant state according to order statuses;
- subscriber appender mass-assigns subscriber roles;
- portrait backfill/change watcher/statistics appenders interact and should be enabled as a deliberate analytics rollout, not ad hoc.

### 8.3 Order-to-event integration

`AdminUserEventFromOrderAppender` processes ecommerce order histories for orders whose product maps to an event. It handles only `WAITING_FOR_CONFIRMATION`, `PAID` and `REJECTED` as processed statuses. For waiting/paid states it creates or updates participant rows and derives participant status from order status; for other states it marks existing participants `REMOVED`. It starts at page token `0`, so first enablement is a historical backfill. No separate dedupe exists beyond participant lookup and page-token progression.

## 9. Portrait/RFM analytics architecture

Portrait aggregation is real and unusually sophisticated for a free plugin:

- ecommerce fetcher imports orders, paid revenue, products, categories, viewed categories, carts and voucher usage;
- ezyarticle fetcher derives content-topic interest counts from viewed posts;
- ezymail fetcher derives sent/open/click/unsubscribe signals;
- portrait calculator derives RFM-like recency/frequency/monetary scores, segments, engagement, access habits, churn risk/reasons, channels, interests, rating points, recommended next actions and refresh timing.

Important boundary facts:

- paid revenue is counted only when order status is `PAID` or payment status is `PAID`; ignored order statuses are `DRAFT`, `DELETED`, `INVALIDATED`;
- only default-currency paid orders feed default-currency revenue rollups/monthly spend;
- the segment vocabulary is a deterministic rule chain: prospects/champions/loyal/new/potential/need-attention/cannot-lose/at-risk/hibernating/lost;
- recency/frequency/monetary implementation is bytecode-verified; an initial decompiler rendering looked like recency might remain zero, but direct bytecode inspection showed the computed value is stored and passed to segment calculation — do not report that as a defect;
- portrait counter changes use explicit transaction/retry handling (`MAX_TRANSACTION_ATTEMPTS=3`) through `CustomerPortraitTransactionalRepository`;
- final customer rollup update is separate from portrait persistence, so the aggregate operation is not one global atomic transaction.

Runtime did not enable/test portrait appenders. All numeric correctness, performance and concurrency claims remain artifact-only.

## 10. Events, locations, participants and check-in

### 10.1 Event creation and lifecycle

Creating an event also creates an ezyarticle description post and an ecommerce product (`EVENT{id}`), then updates the event with the product id. Updating an event keeps product synchronization logic. Delete is soft: event status becomes `DELETED`.

This makes events commerce-linked by design. It also means event creation depends on ecommerce/ezyarticle services and can fail late after earlier writes. Runtime could not create a valid baseline event: strict validation accepted epoch-millis date shape but persistence failed with `ConstraintViolation`; no partial row was observed.

### 10.2 Participants

Participant service writes history rows for every add/update/check-in/score mutation. `addEventParticipantIfNotExists` dedupes by event/location/session/participant type/participant id. `deleteEventParticipantById` is a soft `REMOVED` status update. A separate composite delete path can hard-delete after status update, but the inspected admin controller uses the soft id path.

Event locations/sessions can be hard-deleted. Participants reference location/session ids without foreign keys; orphan or stale location/session references are therefore possible artifact-wise, but runtime verification did not reach this path.

### 10.3 Check-in approval

Web self-check-in is artifact-dead. Admin approval is live but shallow in the inspected path:

```java
updateEventParticipantCheckInStatus(byAdminId, 0L, eventParticipantId, CHECKED_IN);
updateEventParticipantCheckInStatusFromLocationIfExists(... locationId ...);
```

The first mutation does not visibly require current status `WAITING_FOR_APPROVAL`, does not validate the supplied location against the participant row, and overwrites `checkInAt`/approver fields. The second only applies when a location-scoped row exists. Replay/location-confusion correctness remains unresolved and should be tested with a valid event fixture before relying on attendance state.

## 11. Customer media and data mappings

0.6.3 `CustomerMediaService` checks `findByMappingNameAndFromDataIdAndToDataId("customer_media", customerId, mediaId)` and reuses an existing DataMapping id. This makes media-link rows effectively row-level idempotent while allowing mutable display order/mapped timestamp.

However every save still writes a customer-history row. Repeated identical media operations can therefore produce duplicate `ADD_MEDIA` history entries even when no new mapping row is created.

## 12. Privacy and compliance boundary

EzyCRM stores or replicates:

- names, emails, phones, addresses, birth date, gender, avatars/covers;
- company/tax/invoice/legal representative data;
- behavioral purchase/order/product-interest/content-interest/mail-open/click data;
- physical event attendance/check-in data;
- staff assignment/commission relations;
- subscriber roles;
- custom key-value data and metadata;
- full customer-history snapshots;
- password hashes and activation keys inside history snapshots.

The schema has `email_opt_in`, `sms_opt_in`, `gdpr_consent_at`, but these are storage fields, not enforcement machinery. The artifact does not prove consent capture, purpose limitation, retention deletion, export/erasure workflow, access minimization or lawful-basis evaluation. Any real deployment must perform its own privacy assessment and operational controls. This report is not legal advice.

Immediate operational consequences:

- restrict SQL/backup access to `ezycrm_customer_histories` at least as tightly as `ezy_users`;
- do not expose CRM database dumps to analytics/marketing operators merely because the admin API response hides credential fields;
- treat keyword-index enablement as personal-data replication;
- treat subscriber-role assignment as a consent-impacting operation;
- establish retention/purge procedures before production use.

## 13. Verification matrix summary

| Area | Result |
|---|---|
| Credential replication | Runtime-confirmed via length-only evidence + artifact converter proof |
| Empty customer overwrite | Runtime-confirmed exact-column SQL before/after |
| Bogus customer pipeline values | Runtime-confirmed with exact JSON keys |
| Admin anonymous access | Runtime-confirmed 401 positive control |
| Customer/subscriber web wiring | Artifact-confirmed live controllers |
| Event/participant/check-in web wiring | Artifact-confirmed dead/unwired |
| Subscriber validation/idempotency when enabled | Runtime-confirmed |
| Metadata default gating | Runtime positive control; configured cross-user behavior unresolved |
| Appender default-off state | Runtime-confirmed no settings rows |
| Appender count/semantics | Artifact-corrected to 10 concrete operational appenders |
| Event/group bogus enum acceptance | Inconclusive; no valid baseline fixture |
| Event empty-body error boundary | Runtime-confirmed bare 500 |
| Portrait/RFM numeric correctness | Not runtime-tested |
| Check-in approval replay/location validation | Artifact concern; not runtime-tested |
| Migration order/failure/rollback | Artifact-only; not runtime-tested |

## 14. Operational mitigation guidance

Until upstream changes exist, treat ezycrm as unsafe for production-like customer/PII use without compensating controls:

1. **Do not enable all appenders.** Enable only after a written rollout decision for each appender, especially subscriber mass assignment and keyword indexing.
2. **Use full-representation writers only.** Any integration calling customer PUT must construct and send complete customer state; never sparse-patch.
3. **Validate vocabularies externally.** Enforce allowed `type/customerStatus/leadStage/lifecycleStage` values in the calling system or a proxy until upstream validation exists.
4. **Restrict database and backup access.** Treat `ezycrm_customer_histories` as credential-bearing because it is.
5. **Do not expose SQL dumps or broad analytics access.** Admin response filtering is not a database boundary.
6. **Keep subscriber mass assignment off** unless intentionally migrating all non-deleted users into that role with consent analysis.
7. **Test migration in a copy.** Rehearse column-drop/id-rebuild migrations and verify backfill semantics before production upgrade.
8. **Do not rely on web event check-in.** Build/verify a custom controller or wait for upstream wiring.
9. **Rehearse event creation.** Resolve the runtime `ConstraintViolation` before depending on event operations.
10. **Review privacy/consent obligations independently.** Storage fields are not compliance enforcement.

## 15. Open questions and unresolved risks

The following should remain open rather than guessed:

1. Exact valid baseline requirements and root cause of runtime event persistence `ConstraintViolation`.
2. Whether bogus `eventType`/`groupType` strings persist once a valid baseline can be created.
3. Check-in approval replay, location mismatch and participant-state transition rules under valid fixtures.
4. Cross-user metadata read/increment behavior under non-empty configured key sets.
5. RFM/portrait correctness, performance, aggregate idempotency and cross-appender ordering.
6. Migration failure atomicity and rollback behavior for destructive/id-rebuild scripts.
7. Whether customer-history credential replication has any upstream remediation/version after 0.6.3.
8. Exact effect of hard-deleting event locations/sessions on participant rows and reporting.
9. Whether subscriber-role assignment is used by downstream ezymarketing as marketing consent; artifact evidence says no such linkage inside ezycrm itself.
10. Whether order-event participant processing is safe under repeated/replayed ecommerce order histories beyond lookup/page-token mechanics.

## 16. Evidence bundles

Machine-readable and lane evidence integrated in this corpus:

- [ezycrm 0.6.x artifact/migration cross-check](ezycrm-06x-artifact-migration-crosscheck-2026-12-10.md)
- [ezycrm 0.6.x cross-check matrix](ezycrm-06x-crosscheck-matrix.json)
- [ezycrm 0.6.x supplemental artifact delta](ezycrm-06x-supplemental-delta-2026-12-10.md)
- [ezycrm 0.6.3 runtime cross-check](ezycrm-0.6.3-runtime-crosscheck-2026-12-10.md)
- [ezycrm 0.6.3 runtime matrix](ezycrm-0.6.3-runtime-crosscheck-matrix.json)
- [ezycrm runtime correction delta](ezycrm-0.6.3-runtime-correction-delta.json)
- [runtime evidence directory](runtime-evidence-ezycrm-2026-12-10/)

Artifact-only lane findings are inputs, not publishable truth. The verdicts above incorporate parent spot-checks and runtime corrections; contradictions are explicitly marked rather than smoothed over.
