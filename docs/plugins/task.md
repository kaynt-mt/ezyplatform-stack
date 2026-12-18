# task

Jira-style admin work management — projects, boards, backlogs, sprints, epics, issues, versions/releases — plus a KPI planning subsystem and ezymarketing-campaign task instantiation. The 2026-12-13 release recheck corrects the security boundary by version: **0.0.1 project membership is not authorization**, but **0.0.2/0.0.3 introduce real project object permissions and 0.0.3 runtime enforces them**. The current release is a major security improvement, with residual lead-lifecycle, KPI-ownership/idempotency and migration-hygiene defects.

- **Marketplace/deep-dive version:** runtime deep dive `0.0.3` · artifact sha256 `137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21`; latest artifact-reviewed release `0.0.4` (runtime not yet verified).
- **Latest deep dive:** [../research/task-0.0.3-deep-dive-2026-12-13.md](../research/task-0.0.3-deep-dive-2026-12-13.md), with parent artifact/runtime matrices beside it.
- **Historical baseline:** [../research/task-deep-dive-2026-12-10.md](../research/task-deep-dive-2026-12-10.md) for 0.0.1, sha256 `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`.
- **Verification:** core 1.6.3 disposable sandbox with task and dependency closure installed. Parent-only because independent lanes hit `out_of_quota`; no independent lane evidence exists.
- **Module shape:** admin-plugin + web-plugin + shared SDK. The web jar still has zero controllers; in practice this remains a **pure admin tool** despite a larger web service/repository layer.

> Adopt `0.0.3` over `0.0.1` for the object-permission correction, but do not treat it as a complete multi-team governance or KPI-control system. After every lead transfer, explicitly remove or demote the old lead member row; treat MEMBER as an operator/planner because it can manage sprints and versions.

---

## Release delta

| Item | Evidence |
|---|---|
| 0.0.2 functional jump | admin classes 277 -> 349; sdk 341 -> 487; web 45 -> 127 |
| 0.0.3 delta | exactly zero class-byte differences from 0.0.2 in admin/sdk/web jars |
| Routes | 119 authenticated admin API annotations in 0.0.1 -> 133 in 0.0.3; 17 added, 3 monolithic board/backlog/dashboard routes replaced |
| Web API | zero web controllers in 0.0.3; `Web*` classes are services/repositories/pagination wrappers |
| Dependencies | `ecommerce,ezymarketing`; unchanged across the three artifacts |

## Feature inventory

Status: ✅ runtime-verified · 🫙 artifact-only · ❌ absent · ❓ unresolved

| Feature | Status | Evidence |
|---|---|---|
| Admin API breadth | ✅ | 133 authenticated admin API route handlers in 0.0.3; zero web controllers |
| Project object authorization | ✅ corrected | non-member hidden as 404; VIEWER read-only; MEMBER broad; ADMIN full |
| Projects + keyed lookup | ✅ | project creation/list/detail verified; `project_key` uppercased/unique |
| Default board columns | ✅ | default SCRUM project exposes TODO/IN_PROGRESS/IN_REVIEW/DONE |
| Project membership/roles | ✅ corrected | rows/roles are now object authorization in 0.0.3; this was false in 0.0.1 |
| Lead transfer lifecycle | ✅ defect | old lead remains active ADMIN until explicitly removed/demoted |
| Subject validation | ✅ corrected | nonexistent lead/member/assignee ids rejected `notFound` |
| Issue model | ✅ | type/priority/story points/epic/parent/sprint/rank/resolution/assignee/reporter/due date/labels/fix versions |
| Issue keys/rank counters | ✅ | 0.0.1 runtime saw `(1,1024)`, `(2,2048)`; core mechanics unchanged by class diff direction |
| Issue validation | ✅ mixed | relationship validation improved; huge positive story points remain artifact-validation concern |
| Sprint lifecycle | ✅ | active exclusivity/completion behavior verified in 0.0.1; 0.0.3 adds object-permission gates |
| Cross-project sprint assignment | ✅ positive | hidden sprint unreadable; use in authorized project rejected `400 sprintId invalid` |
| Version lifecycle | 🫙/✅ | permission gate artifact exact; detailed lifecycle not deeply rehearsed in this pass |
| Comments/watchers/history | ✅/🫙 | object permission gates exist; detailed negative matrix not exhaustive |
| Issue outputs | ✅ mixed | `javascript:` URL -> 400, but arbitrary nonexistent POST `outputId=999999` -> 200 |
| KPI metrics/plans/items/progress/reviews | ✅ | creation and validation positive controls verified |
| KPI progress aggregation | ✅ regression carried forward | duplicate same-day 5+7 rows still summed to 12 |
| KPI owner validation | ✅ defect | `ownerType=ezy_admins`, `ownerId=999999` -> 200; owner renders null |
| KPI issue links | ✅ regression carried forward | issue completion does not update link `actualValue`; target fallback contributes |
| KPI carry-over | ✅ exact | targetMin 30 - (progress 12 + DONE/DONE contribution 11) -> `carriedOverValue=7`; repeat copy copied 0 |
| Campaign template instantiation | ✅ mixed | historical 0.0.1 EMAIL_MARKETING/ADVERTISING mismatch evidence remains unrefuted; no 0.0.3 type check found |
| Settings | ✅ | only `defaultProjectTemplate`; invalid enum rejected in 0.0.1; no 0.0.3 semantic delta found |
| Web user API | ❌ | no web controllers in the web jar |

## Corrected security/authorization model

All admin API controllers are authenticated, but there are now two layers:

1. platform feature gates (`task_management`, `kpi_management`, `settings_management`);
2. project object roles (`ADMIN`, `MEMBER`, `VIEWER`) for project-scoped objects.

`AdminTaskProjectAccessValidator` resolves direct `ezy_admins` lead identity first, then active project membership. No role hides the object with 404; insufficient role returns 403.

Exact role permissions:

- ADMIN: all of `VIEW_PROJECT`, `EDIT_ISSUE`, `COMMENT_ISSUE`, `MANAGE_SPRINT`, `MANAGE_VERSION`, `MANAGE_PROJECT`, `MANAGE_MEMBERS`, `DELETE_PROJECT`;
- MEMBER: `VIEW_PROJECT`, `EDIT_ISSUE`, `COMMENT_ISSUE`, `MANAGE_SPRINT`, `MANAGE_VERSION`;
- VIEWER: `VIEW_PROJECT`.

Runtime matrix confirmed MEMBER can create issues and sprints but cannot manage members or delete the project. This is still coarse: MEMBER is closer to a planner/operator than a simple contributor.

KPI ownership is outside this object-permission model. `kpi_management` is a global feature gate, not owner-scoped authorization. Issue-KPI-link mutation remains under `task_management`; role-separation OQ-296 remains open.

## Lead lifecycle

Creating a project defaults a missing lead to the creator. Updating the lead inserts the new lead member when missing but does not remove/demote the old lead. Runtime sequence: after lead transfer 1 -> 12, both remained ADMIN/ACTIVE; after intentional removal of the old member row, the old lead received 404 while the new direct lead remained ADMIN.

The validator protects the current direct lead and the last active ADMIN from accidental removal. That protection does not replace explicit revocation after lead transfer.

## KPI semantic corrections

1. **Progress rows aggregate.** INCREMENT item actual value is the sum of ACTIVE progress rows.
2. **Progress is not idempotent.** No uniqueness exists on `task_kpi_progresses`; duplicate same-day rows both count.
3. **Issue-link actuals are manual.** Completing the issue does not update link `actualValue`.
4. **DONE+DONE contribution fallback:** `actualValue` when positive, otherwise `targetValue`.
5. **Carry-over copies unmet target remainder**, not actual forward: targetMin + prior carry-over - (progress actual + done issue contribution), only when positive and enabled for an INCREMENT metric.
6. Progress write and aggregate refresh are separate operations; concurrency/failure windows remain.

## Campaign semantic corrections

Task does not own campaign master records. It reads ezymarketing campaigns and owns only campaign templates plus issue-campaign links. No 0.0.3 artifact evidence shows a new template-type/campaign-type check, so the historical mismatch concern remains versioned as unrefuted. Batch instantiation is sequential-idempotent, not transactional or concurrency-safe.

## Migration posture

Two post-0.0.1 scripts matter:

- `alter_to_add_project_creator_admin_members.sql` is data backfill, not schema migration. It backfills zero leads, inserts creator ADMIN/ACTIVE member rows, and force-updates existing creator member rows to ADMIN/ACTIVE. Upgrade scratch rehearsal confirmed the intended backfill and force-promotion behavior.
- `alter_to_add_kpi_plan_item_plan_id_display_order_index.sql` adds an index that already exists in final 0.0.3 `tables.sql`. Upgrade-from-0.0.1 scratch rehearsal succeeded; fresh-order rehearsal failed with duplicate key ERROR 1061. Treat this as migration-hygiene noise, not proven corruption.

There are still no foreign keys. Multi-step composition remains nontransactional outside the core issue insert/delete paths.

## Content trust boundary

HTML/Markdown are stored raw. Stock admin templates escape decisive fields and render descriptions/comments as pre-wrapped text. Therefore **do not claim stock admin XSS** from current evidence. Treat task content as active untrusted input for custom UIs, exports, notifications or downstream renderers.

## Integration surfaces

- **Depends on:** ecommerce + ezymarketing in the admin module.
- **Marketing coupling:** campaign master rows and advertisements are ezymarketing entities; task adds work-breakdown templates and issue links.
- **KPI coupling:** KPI link rows bridge issues to plan/items and carry manually controlled contribution values.
- **Content coupling:** issue outputs can point to POST ids, but task does not validate existence/visibility/ownership of those references.
- **Web lane:** no public task API; do not design end-user task access around this plugin without a new web/controller layer.

## Operational cautions

1. Upgrade from 0.0.1 to 0.0.3 for object permissions; do not stay on 0.0.1 in multi-admin environments.
2. Explicitly revoke old lead membership after lead transfer.
3. Restrict MEMBER as a project operator/planner role.
4. Do not rely on KPI rows for compensation/performance decisions without reconciliation and owner-authority controls.
5. Dedupe progress externally or enforce a single writer per plan item.
6. Validate POST output references in workflows that treat them as deliverables.
7. Expect duplicate-index migration noise on fresh 0.0.3 installs; inspect migration history before acting.

Detailed evidence: [../research/task-0.0.3-deep-dive-2026-12-13.md](../research/task-0.0.3-deep-dive-2026-12-13.md)

## Release delta 0.0.4 — KPI authority hardening (artifact-only, 2026-12-15)

`task-0.0.4.zip` is 1,599,801 bytes, 78 entries, SHA-256 `b2572077458627bedc6286cb6d939322c69c8e49367a4766eba8c1193c084355`. There is no SQL delta and no class-count expansion. Artifact evidence shows nine KPI-related admin/controller/service/validator classes changed. `AdminKpiPlanValidator` introduces `GET /task/api/v1/all-kpi-plans` as the all-plan authority; without it, KPI plan access is owner-only, saving a non-self owner is forbidden, and parent/previous related plans must also be self-owned.

This is a strong security-bump candidate because it directly addresses the owner-control weakness above, but artifact presence is not coverage proof. Before adopting 0.0.4, run a live matrix with two non-super admins plus one all-plan role across self/other/parent/previous plan cases and every changed KPI route. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).

## Release delta 0.0.5 — calendar/events/recurrence engine, runtime-verified (2026-12-17)

`task-0.0.5.zip` SHA-256 `1e0f127daa0009fe2bef9c367e8b17d8b5c8fd8fd4f4c4b4f8f5dd40c4a40d0e` (2,357,299 bytes; 0.0.4 re-verified `b2572077...`). Full verification: [../research/task-0.0.5-deep-verification-2026-12-17.md](../research/task-0.0.5-deep-verification-2026-12-17.md); machine-readable matrix: [../research/task-0.0.5-deep-verification-2026-12-17.json](../research/task-0.0.5-deep-verification-2026-12-17.json). **Runtime-verified on a disposable sandbox.**

Artifact delta: 0.0.3→0.0.4 was KPI-only (9 admin + 2 sdk classes, zero web). 0.0.4→0.0.5 adds the whole recurrence engine (sdk +218, admin +117, web +62 purely additive token-based iCal feed) — 9 new tables + 1 additive index, all `CREATE TABLE IF NOT EXISTS`. Dependency closure: `task → ecommerce, ezymarketing`; install order `ezysupport → ezymarketing → task`.

Runtime-verified engine quality is high: DST-correct (NY 9:00 wall-clock preserved across spring-forward), monthly Jan 31 → Feb 28 clamped → Mar 31 returns to 31, weekly MO/WE/FR exact, dynamic EXPAND_ONLY expansion bounded by a 62-day query window, series edit THIS/THIS_AND_FOLLOWING/ALL semantics fully mapped (exception overrides + time-segmented revision chain), delete semantics mapped. Recurring issue materialization verified end-to-end (occurrence → real issue row; reminder log SENT). iCal feed: per-admin 64-hex bearer-token URL, valid VCALENDAR unauthenticated, invalid token 404; never-ending series expand exactly a 1-year horizon.

**Two operational traps (runbook-critical):**

1. `task_recurrence_generator` appender is **`started:false` after install** — recurring issues never materialize and reminders never fire until manually started (`PUT /api/v1/settings/data-appenders/task_recurrence_generator/start`). Started state survives restarts. VERIFIED.
2. Deactivated/missing `ezymarketing` degrades partially and silently: startup `ClassNotFoundException` (MarketingCampaignFilter/AdvertisementFilter), campaign API dead while calendar/events keep working — superficial smoke passes. VERIFIED.

RBAC note: **no separate calendar/event/recurrence feature** — everything rides on existing `task_management`; roles with task management auto-gain calendar after upgrade. Also: deactivated task endpoints return HTTP 200 **HTML fallback** — smoke checks must assert JSON content-type, not just status.

### 0.0.3/0.0.4 → 0.0.5 upgrade rehearsal runbook

**Verdict: safe to upgrade in additive terms (schema purely additive, rollback-safe by design), contingent on the two operational traps above being handled deliberately.**

1. Backup DB; confirm closure active before task (ecommerce, ezyarticle, ezymail, ezysupport ≥ 0.6.x, ezymarketing ≥ 0.3.x) in topological order.
2. Install exact-pin 0.0.5; restart; verify the 9 new tables (`task_events`, `task_event_revisions`, `task_event_reminder_logs`, `task_event_attendees`, `task_event_attachments`, `task_recurrence_rules`, `task_recurrence_exceptions`, `task_recurrence_occurrences`, `task_recurring_issues`) plus `index_project_id_due_date_id`.
3. **Critical:** start the recurrence appender and verify `started:true` — without this, recurrence is silently dead.
4. Smoke with JSON content-type assertions (`/task/api/v1/calendar/sources`), not bare HTTP 200.
5. RBAC review: every `task_management` role now has calendar/events/recurring-issues; adjust role composition if calendar should be restricted.
6. iCal feeds off by default; feed URL is a secret bearer link — regenerate/delete if leaked.
7. Validation gotchas: weekday codes are iCal `MO,TU,WE,TH,FR,SA,SU` (`MONDAY` rejected); projectType is SOFTWARE/BUSINESS (SCRUM/KANBAN are templates); past startAt shifts forward with **no backfill**.
8. Rollback: additive schema means no DROP needed — 0.0.3 ignores the new tables, generated recurring issues persist as normal issues, event/rule data becomes invisible orphans that reappear on re-upgrade. Never deactivate ezymarketing/ezysupport/ecommerce while task is active.
9. UNVERIFIED boundaries to treat with care in production: yearly/weekday-of-month/interval>1 expansion, reminder fan-out to non-organizers, feed project-permission filtering, occurrence retry path, HA/multi-node generator behavior.

## Evidence log — 2026-12-17 (0.0.5)

1. Exact artifact SHAs for 0.0.3/0.0.4/0.0.5 verified; class-byte diffs inventoried.
2. Recurrence engine matrix (DST, clamp, series edit/delete scopes, reschedule, expansion bounds) runtime-verified.
3. Appender default-off trap, dependency partial degradation, iCal feed bearer model all runtime-verified.
4. Fixtures cleaned in disposable sandbox; soft-deleted rows remain per platform design; no production/marketplace writes.

[Back to the plugin index](README.md)
