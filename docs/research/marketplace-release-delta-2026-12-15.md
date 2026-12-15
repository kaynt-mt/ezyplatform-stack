# Marketplace/runtime release delta — 2026-12-15

**Status: DONE_WITH_CONCERNS.** This is the post-2026-12-13 release-wave recheck. One important release (`mail-server 0.0.2`) was installed and behaviorally probed in a disposable Docker sandbox. The other priority releases are exact public-artifact evidence, not runtime proof. Do not bulk-update plugin pins from marketplace latest versions.

## Evidence discipline

- **VERIFIED-DEV**: executed in a disposable local Docker sandbox.
- **VERIFIED-ARTIFACT-ONLY**: observed directly in public release ZIPs, class bytecode/resources/SQL/module metadata, or public release-note payloads.
- **INFERRED**: a recommendation derived from that evidence but not itself executed end to end.
- **UNVERIFIED**: not executed; the cheapest verification path is recorded.

Coordinator cross-check on 2026-12-15 independently re-queried the public catalog and re-downloaded two priority artifacts:

- `GET /api/v1/market/items?limit=100&lang=en` returned **66** items and included `ezyplatform-disk-space`.
- `task-0.0.4.zip` was 1,599,801 bytes with SHA-256 `b2572077458627bedc6286cb6d939322c69c8e49367a4766eba8c1193c084355`.
- `mail-server-0.0.2.zip` was 2,765,863 bytes with SHA-256 `35fe8f0cef22b02fd37bbdc45272a1c488637ae9c1fd52a175e0363adf993de4`.

## Executive delta since the 2026-12-13 recheck

| Area | Delta | Evidence |
|---|---|---|
| Core runtime | **No drift.** Latest public core download remains `ezyplatform-1.6.3.zip`; the stack compose pin is already `1.6.3`. | VERIFIED artifact/download-header comparison |
| Marketplace catalog | `/market/items` returns **66** items; new high-id item id 107 `ezyplatform-disk-space 0.0.1`. | VERIFIED catalog |
| Endpoint mismatch | `/released-projects` returns only **62** projects because it excludes non-module tools `ezyplatform-app`, `ezyplatform-backup`, `ezyplatform-disk-space`, and `ezyplatform-scanner`. | VERIFIED catalog comparison |
| Priority plugin drift | `ezyerp 0.0.7→0.0.9`, `ecommerce 1.6.3/1.6.4`, `task 0.0.4`, `ezycrm 0.6.4`, `ezychat 0.4.3`, `mail-server 0.0.2`. | VERIFIED artifacts + public release notes |
| Runtime verification | `mail-server 0.0.2` installed, activated, migrated, dashboard loaded, settings validation enforced, and SMTP IP access controls behaviorally probed. | VERIFIED-DEV |

The earlier recheck baseline already covered `accounting 0.3.9`, `ezypayment 0.2.6`, `ezyarticle 1.5.9`, `ecommerce` through `1.6.2`, `ezyerp` through `0.0.6`, `task` through `0.0.3`, and skill entries through id 1721; those are not re-reported as new findings here.

## Catalog-source nuance

Inventory automation must use `/api/v1/market/items` for total catalog discovery and then treat `/api/v1/released-projects` as the installable module-project subset. The two endpoints do not mean the same thing.

## Priority plugin findings

| Project | Latest marketplace | Current corpus/pin baseline | Verdict |
|---|---:|---:|---|
| `task` | `0.0.4` | pinned/deep-dived `0.0.3` | Strong security-bump candidate after a live role matrix |
| `mail-server` | `0.0.2` | docs/runtime `0.0.1`; not a default pin | Best-verified release in this wave; operational adoption still needs port/TLS policy |
| `ezychat` | `0.4.3` | pinned `0.4.1`; docs/runtime through `0.4.2` | Narrow feature patch; verify 0.4.2 regression matrix plus pinned feed before bump |
| `ezycrm` | `0.6.4` | pinned/deep-dived `0.6.3` | Candidate after pagination/model-hydration regression |
| `ecommerce` | `1.6.4` | pinned `1.6.0`; docs/runtime through `1.6.2` | Defer; behavior-changing delivery/warehouse validation needs a live matrix |
| `ezyerp` | `0.0.9` | prior runtime/statutory deep-dive through `0.0.6` | High-value but high-risk; do not introduce as a default pin |
| `ezyplatform-disk-space` | `0.0.1` | new catalog item | UNVERIFIED; artifact distribution endpoint unresolved |

### `task 0.0.4` — KPI object-permission hardening

**Status: VERIFIED-ARTIFACT-ONLY; behavior UNVERIFIED.**

Exact artifact facts: `task-0.0.4.zip`, 1,599,801 bytes, 78 ZIP entries, SHA-256 `b2572077458627bedc6286cb6d939322c69c8e49367a4766eba8c1193c084355`.

There is no SQL delta and no class-count expansion. Nine admin-plugin KPI controller/service/validator classes changed. `AdminKpiPlanValidator` introduces `GET /task/api/v1/all-kpi-plans` as the all-plan authority. Without that authority, access is owner-only (`ownerType == ezy_admins` plus caller admin id), saving a non-self owner is forbidden, and parent/previous related plans must also be self-owned. Violations throw `HttpForbiddenException` with `kpiPlan`/owner/related-field permission details.

This is security-relevant hardening and the most adoption-ready candidate, but it is not proof that every KPI/campaign/issue route invokes the validator consistently.

Cheapest verification path: two non-super admins plus one all-plan role; create self/other/parent/previous plan fixtures; enumerate the changed KPI routes and compare 200/403/404 behavior before/after upgrade.

### `mail-server 0.0.2` — dashboard and SMTP access controls

**Status: VERIFIED-ARTIFACT-ONLY plus VERIFIED-DEV runtime evidence.**

Exact artifact facts: `mail-server-0.0.2.zip`, 2,765,863 bytes, 91 ZIP entries, SHA-256 `35fe8f0cef22b02fd37bbdc45272a1c488637ae9c1fd52a175e0363adf993de4`.

Artifact delta from 0.0.1:

- admin lane adds `AdminMailServerDashboardController` and changes five classes;
- SDK adds `MailServerIpAccessService`, `MailServerIpRanges` and inner classes, with twelve changed classes;
- socket lane adds `SocketMailServerIpAccessService` and changes four classes;
- no SQL migration delta;
- validator bounds include `maxConnectionsPerMinutePerIp` `0..10000`, `maxAuthFailuresPerIp` `0..1000`, `maxSentRecipientsPerHour` `0..1000000`, and IP lists up to 65,535 raw characters / 1,000 entries.

Runtime evidence in a disposable Docker sandbox:

1. `POST /api/v1/projects/mail-server/0.0.2/install` and activation returned 204.
2. admin/web/socket lanes all reported `version=0.0.2` in `module.properties`.
3. exactly 14 `mail_server_*` tables existed after activation.
4. `GET /mail-server/dashboard` returned 200; route inventory contained 79 mail-server routes including the dashboard and settings PUT.
5. invalid input `smtpAllowedIps=999.999.999.999` was rejected with HTTP 400 `{"smtpAllowedIps":"invalid"}`.
6. after socket startup, SMTP listened on 25, submission on 587, and IMAP on 143; STARTTLS/implicit TLS stayed disabled because no socket keystore existed.
7. saving `smtpBlockedIps=127.0.0.1` made both port 25 and 587 return the initial banner `554 5.7.1 Access denied`.
8. saving an allowlist that excluded loopback affected submission port 587 but **not** receiving port 25, matching the UI copy.
9. restoring empty allow/block lists returned both ports to normal `220 ... ESMTP ready` behavior.

Not tested here: SMTP authentication, STARTTLS/implicit TLS, outbound delivery, IMAP login, real mailbox send/receive, external network reachability, DNS/PTR reputation, and renewal operations.

### `ezyerp 0.0.7`–`0.0.9` — data permissions and branch scoping

**Status: VERIFIED-ARTIFACT-ONLY; behavior UNVERIFIED.**

Release notes say 0.0.7 adds per-module settings pages and pagination, 0.0.8 changes details pages to target-record loads and media-library uploads, and 0.0.9 adds data permissions by department, branch and person. Zero permission rows mean unrestricted access, so upgrading does not lock users out.

Exact 0.0.9 artifact facts: 41,096,840 bytes, 590 ZIP entries, SHA-256 `f4f5b4ac421070009c9e6198a474ee4705ea1b2568df5eb7838b56d2ae57776d`.

Important artifact evidence:

- `alter-tables-6.sql` and `hr-permission.sql` are added.
- `ezyerp_hr_permissions` is new; branch ids/indexes are added to contracts, e-invoices, partner payments and related financial/inventory tables.
- HR scope lookup caches for 30 seconds and caps manager traversal at 20 levels.
- Scope resolution returns unrestricted for super-role callers or when active permission-row count is zero.
- Restricted-empty result sets use an impossible-id marker rather than matching everything.
- Contract access enforces branch access first, then allows view-all permission, creator admin, or signer.
- E-invoice access enforces branch access and linked-contract access when `contract_id > 0` and no view-all permission exists.

This proves machinery exists; it does **not** prove controller coverage, migration compatibility, or statutory correctness. The prior 0.0.6 production-costing/statutory/migration blockers remain open and must not be closed by these release notes.

Runtime dependency closure: `ecommerce → accounting → ezyarticle → ezymail → ezycrm → ezylogin → ezyerp`. Introducing ERP is therefore a seven-project runtime graph, not a single-plugin adoption.

### `ecommerce 1.6.3/1.6.4` — member normalization and delivery validation

**Status: VERIFIED-ARTIFACT-ONLY; behavior UNVERIFIED.**

Release notes: 1.6.3 makes agency members recognized consistently whether added as admin or user accounts; 1.6.4 creates a delivery order when an admin delivers a recipient if missing, and rejects products absent from every activated warehouse.

Exact 1.6.4 artifact facts: 11,036,304 bytes, 521 ZIP entries, SHA-256 `5af9f1a42bd73fb956b6de0c47a8760ae8ec9ac8652546d250309c9eeb43f2d7`.

1.6.3 centralizes canonical member/entity type mapping (`ezy_users` versus `ezy_admins`). 1.6.4 changes delivery-order appender/controller/service/validator classes; `AdminOrderRecipientValidator.validateDeliverableOrderRecipient` rejects existing-delivery cases, non-deliverable products, and products absent from activated warehouses with product-name details.

This is behavior-changing order acceptance/rejection logic. Defer pin adoption until active/inactive warehouse, deliverable/non-deliverable product, mixed-recipient, repeated-delivery, partial-failure and rollback/idempotency cases pass live.

### `ezycrm 0.6.4` — pagination and model corrections

**Status: VERIFIED-ARTIFACT-ONLY; behavior UNVERIFIED.**

Exact artifact facts: 1,812,039 bytes, 182 ZIP entries, SHA-256 `4ca3b019131400a33ba4ff945b9bd6c6d263efea39e3ca26ff1043f928c41433`.

The release note says paging was added for customer portrait interests, event participant history, user group roles, group member roles and their change history. Artifact comparison shows admin +19 classes, web +19 classes, SDK +66 classes and five changed classes. `UserGroupMemberRoleModel` changes from `(userGroupId,userId,roleId)` to `(id,userGroupMemberId,userGroupRoleId,createdAt)`. Event participant history moves to `eventParticipantId`, adds notes/check-in/check-out fields, and removes `updatedAt`.

There is no SQL delta because the 0.6.3 SQL already contained the newer schema. Treat 0.6.4 partly as a model hydration correction, not just a pagination feature.

### `ezychat 0.4.3` — pinned-message feed

**Status: VERIFIED-ARTIFACT-ONLY; behavior UNVERIFIED.**

Exact artifact facts: 3,937,223 bytes, 162 ZIP entries, SHA-256 `1e32bbef3c69b5e2d285940f12e91f281ae99aba12724f1cf3c078b5311216ec`.

The delta is narrow: only `AdminApiChatMessageFeedController` changed in the admin plugin; SDK `MessageFilter` and its builder changed; no schema, template, socket-app or socket-plugin changes. A new `/messages/pinned` route string exists.

Adoption still requires preserving the already documented 0.4.2 realtime/media behavior and then testing pinned/unpinned feed responses and permission behavior.

### `ezyplatform-disk-space 0.0.1`

**Status: UNVERIFIED.**

`/market/items` lists id 107, `ezyplatform-disk-space 0.0.1`, updated 2026-12-14 09:57 UTC, category utilities, with no module types. It is absent from `/released-projects`; normal public project-download probes returned HTTP 400 or the SPA fallback. No artifact was analyzed. The cheapest next step is to find the official distribution/install documentation or ask the maintainer which endpoint distributes it.

## Skill delta — id 1730 `ezyplatform-mail-server-setup`

This recheck agrees with the Skill Library lane: package SHA-256 `a0928250b05b63753364cba61bb12f5d797b73497a7f3008bba7f722b634e13c`, size 11,886 bytes, files `SKILL.md`, `scripts/ezymail_smtp.py`, and `scripts/socket_tls.sh`.

The skill is high-blast-radius live-server automation: it can modify nginx, Let's Encrypt renewal hooks, socket keystore files, live protocol XML, mailbox/app-password state, and ezymail settings. Pinning/recording provenance is not operational approval. Do not execute it without explicit owner approval, backup, rollback, and live-mail-server review. PR #101 carries the detailed package analysis and additional review-confirmed operational defects.

## Pin recommendations

| Target | Recommendation | Priority |
|---|---|---:|
| Core `1.6.3` | No change; marketplace core is still 1.6.3. | Low |
| Whole plugin manifest | Do **not** bulk-adopt latest marketplace versions. | High |
| `task` | Candidate `0.0.3 → 0.0.4` after live role-matrix verification. | High |
| `mail-server` | Document/optionally adopt `0.0.2` only after operators decide socket startup, published ports, TLS keystore and renewal policy. | High |
| `ezychat` | Candidate `0.4.1 → 0.4.3` after preserving the 0.4.2 regression matrix and testing pinned feed. | Medium |
| `ezycrm` | Candidate `0.6.3 → 0.6.4` after live pagination/model-hydration regression. | Medium |
| `ecommerce` | Defer `1.6.4` until warehouse/delivery matrix passes. | High |
| `ezyerp` | Do not introduce as a default pin; requires targeted operational/statutory verification. | High |

## Verification backlog

1. ERP data-scope enforcement coverage across HR/payroll/contract/e-invoice/payment/inventory controllers, with positive and negative role fixtures.
2. ERP 0.0.9 migration compatibility over real 0.0.6-era datasets plus the unresolved production-costing/statutory blockers.
3. Ecommerce 1.6.4 delivery matrix: active/inactive warehouse, deliverable/non-deliverable product, mixed recipient, repeated delivery, partial failure and rollback/idempotency.
4. Task 0.0.4 KPI authority matrix: owner/self, other admin, all-plan role, parent/previous plan edge cases across every changed route.
5. EzyCRM 0.6.4 hydration regression: role/history/event/interest pagination outputs match SQL rows without shifted/null fields.
6. Ezychat 0.4.3 pinned feed response shape, permissions and interaction with existing filters.
7. `ezyplatform-disk-space` distribution endpoint and artifact provenance.
8. Mail-server production operations: exact published-port/TLS/keystore/renewal pattern for 25/587/465/143/993 and interaction with other socket TLS consumers.

## Bottom line

`mail-server 0.0.2` is the highest-confidence result because install, migration, dashboard, validation and IP access controls were live-verified in a disposable environment. `task 0.0.4` is the most adoption-ready security candidate, subject to a role-matrix check. `ezyerp 0.0.9` is the highest-value but highest-risk artifact delta: real data-permission machinery exists, but enforcement coverage, migrations, and prior statutory/costing blockers remain unproven.
