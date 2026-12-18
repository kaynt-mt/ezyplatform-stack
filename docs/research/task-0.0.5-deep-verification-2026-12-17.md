# Lane B deep-dive + trial deployment: `task 0.0.5` (calendar / events / recurrence)

**Status: DONE_WITH_CONCERNS**
Date: 2026-12-17 · Lane B · disposable sandbox only (no production, no marketplace writes, no repo/PR changes)

## 1. Executive verdict

`task 0.0.5` is a **feature-heavy but well-engineered release**: a full calendar/event/recurrence engine with correct DST handling, correct monthly clamping, RFC-style weekday codes, revision-chain series editing, bounded expansion, and per-admin iCal feeds. It is **safe to upgrade from 0.0.3** in additive terms (schema changes are purely additive), **with two operational traps that must go into the runbook**:

1. **The recurrence materialization appender does not start itself.** `task_recurrence_generator` is `started:false` after install/activate. Until an operator starts it (`PUT /api/v1/settings/data-appenders/task_recurrence_generator/start`), recurring issues never materialize and event reminders never send. The started state survives restarts once set. (VERIFIED)
2. **Deactivated/missing dependencies degrade partially and silently.** With `ezymarketing` deactivated, startup logs `ClassNotFoundException: org.youngmonkeys.ezymarketing.pagination.MarketingCampaignFilter` (and `AdvertisementFilter`), the campaign API surface dies (HTML fallback), while calendar/events keep working — so a superficial smoke test passes while a feature area is down. (VERIFIED)

Smaller concerns: the unauthenticated iCal feed URL is a bearer credential in the path (per-admin, revocable); feed generation expands recurrences up to a ~1-year horizon (366 daily occurrences per never-ending event — bounded, but bandwidth grows with recurring series count); probe smoke checks must assert JSON content-type because deactivated endpoints return HTTP 200 HTML.

## 2. Exact artifacts (VERIFIED)

| artifact | bytes | SHA-256 |
|---|---|---|
| task-0.0.3.zip | 1,596,137 | `137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21` |
| task-0.0.4.zip | 1,599,801 | `b2572077458627bedc6286cb6d939322c69c8e49367a4766eba8c1193c084355` |
| task-0.0.5.zip | 2,357,299 | `1e0f127daa0009fe2bef9c367e8b17d8b5c8fd8fd4f4c4b4f8f5dd40c4a40d0e` |

All sizes and the 0.0.5 SHA prefix match the coordinator's zip-level facts. Downloaded from `/api/v1/released-projects/task/{version}/download?platformVersion=1.6.3`.

Dependency closure (VERIFIED from module.properties): `task → ecommerce, ezymarketing`; `ezymarketing 0.3.8 → ecommerce, ezyarticle, ezymail, ezysupport`; `ezysupport 0.6.4 → ezyarticle, ezymail`. Install order used: ezysupport → ezymarketing → task (ecommerce/ezyarticle/ezymail already active). Installer verified exact versions: task 0.0.5, ezymarketing 0.3.8, ezysupport 0.6.4, ecommerce 1.6.4. `dependencies.xml` inside 0.0.5 references ecommerce 1.6.4 / ezyarticle 1.5.9 / ezymail 0.3.4 / ezymarketing 0.3.8 — note sandbox runs ezyarticle 1.5.8 without issues (INFERRED compatible, not a hard pin).

## 3. Artifact analysis

### 3.1 Diff 0.0.3 → 0.0.4 (class-byte level, VERIFIED)

Small KPI-focused release. **Zero added/removed classes in all three jars.** Changed: 9 admin classes (all KPI: `AdminApiKpiPlan*Controller`, `AdminApiKpiDashboardController`, `AdminApiKpiDailyReviewController`, `AdminApiKpiProgressController`, `AdminApiTaskIssueKpiLinkController`, `AdminKpiPlanController(+Service)`, `AdminKpiPlanValidator`), 2 sdk classes (`KpiPlanRepository`, `KpiPlanService`), **zero web changes**. Templates changed only for kpi-plan add/edit/list. `dependencies.xml` ecommerce pin 1.6.2→1.6.3.

### 3.2 Diff 0.0.4 → 0.0.5 (VERIFIED)

The calendar/recurrence release:

| jar | added | changed | removed |
|---|---|---|---|
| task-sdk | 218 | 36 | 0 |
| task-admin-plugin | 117 | 44 | 0 |
| task-web-plugin | 62 | 0 | 0 |

- Added in sdk: whole recurrence engine — `RecurrenceFrequency/EndType/MonthlyMode/GenerateMode/OccurrenceStatus/ExceptionType/WeekDay` constants, `TaskEvent*`/`TaskRecurrence*`/`TaskRecurringIssue` entities+repos+services+converters, `TaskCalendarConstants`, event-handler hooks (`TaskRecurrenceSave/Get/Delete/Skip/Reschedule/Describe/OccurrencesEventHandler`).
- Changed sdk classes: `TaskTableNames` (+9 table name constants), `TaskConstants` (+6 settings keys), converters, several services; enum-class bytecode noise with identical constant sets (IssueStatus, ProjectRole, etc. — cosmetic recompiles, VERIFIED by javap constant comparison).
- Admin additions: `AdminApiTaskCalendarController` (6 routes), `AdminApiTaskEventController` (8 routes), `AdminApiTaskRecurringIssueController` (6 routes), `AdminTaskRecurrenceGenerator` appender, `AdminTaskEventReminderSender`, calendar event providers (issue/event/handler-extension), view controllers/templates for calendar/event details/project calendar/recurring issues.
- Web additions (purely additive, zero changed): token-based iCal feed `GET /api/v1/task/calendar/feeds/{token}` + recurrence event handlers + iCalendar converter.

### 3.3 SQL migrations (VERIFIED artifact review)

New in 0.0.5: `event.sql` (5 tables), `recurrence.sql` (3 tables), `recurring_issue.sql` (1 table), `alter_to_add_issue_project_id_due_date_index.sql` (additive index); `tables.sql` gains the same index inline — total 9 new tables, all `CREATE TABLE IF NOT EXISTS`. **Rollback consequence: fully additive schema — rolling back code to 0.0.3/0.0.4 leaves orphan tables but breaks nothing; re-upgrade resumes with data intact** (INFERRED from additive-only DDL; not runtime-tested).

Key schema semantics: `task_recurrence_rules` is generic (`owner_type`/`owner_id` unique per owner; `generate_mode` EXPAND_ONLY vs GENERATE; `next_occurrence_at` driving column). `task_recurrence_exceptions` holds per-occurrence SKIPPED/MODIFIED/RESCHEDULED overrides. `task_recurrence_occurrences` tracks materialization attempts (max 3). `task_event_revisions` is a time-segmented content chain keyed `(event_id, effective_from)`.

### 3.4 RBAC feature model (VERIFIED bytecode + runtime)

**No new RBAC features for calendar/event/recurrence.** Everything lives under the pre-existing `task_management` feature (plus `kpi_management`, `settings_management`). Any role that had task management in 0.0.3 automatically gets calendar/events/recurring issues after upgrade — **no new permission granularity**; sites relying on feature-scoped roles cannot grant calendar separately. Runtime boundary: unauthenticated → 401; empty-role admin → 403 `{"permission":"denied"}` on calendar sources, projects, event get/create, recurring-issue list (all VERIFIED).

### 3.5 Settings keys (VERIFIED constants)

New tunables: `task_recurrence_max_occurrences_per_request` (default 1000, max 10000), `task_recurrence_generate_interval_minutes` (default 5, max 1440), `task_recurrence_max_generate_ahead_days` (default 30, max 366), `task_recurring_issue_create_ahead_minutes` (default 0, max 43200), `task_event_reminder_default_minutes`, `task_event_reminder_max_late_minutes`.

## 4. Runtime verification matrix

| Item | Result | Status |
|---|---|---|
| Install/activate closure | task 0.0.5 + ezymarketing 0.3.8 + ezysupport 0.6.4 installed; 6 activation changes | VERIFIED |
| Migration | all 9 new tables created (34 `task_%` total) | VERIFIED |
| Event CRUD | create once/recurring 200; invalid timezone 400 `{"timeZone":"invalid"}`; endBeforeStart 400 | VERIFIED |
| Validation enums | projectType must be SOFTWARE/BUSINESS (KANBAN is the *template*); weekday codes are iCal-style `MO,TU,WE,TH,FR,SA,SU` — `MONDAY` rejected 400 | VERIFIED |
| Calendar expansion | recurring events expand **dynamically** (EXPAND_ONLY), no instance rows; instance id format `{eventId}_{originalAtMillis}`; AFTER_COUNT 5 → exactly 5 | VERIFIED |
| Query window bound | range > 62 days → 400 `{"dateRange":"invalid"}`; 62d valid | VERIFIED |
| Weekly recurrence | MO/WE/FR expansion lands exactly Fri/Mon/Wed/Fri correct weekdays | VERIFIED |
| Monthly clamp | Jan 31 monthly → Feb 28 (clamped, not skipped) → **Mar 31** (returns to 31, doesn't stick) | VERIFIED |
| DST | America/New_York daily 9:00 across spring-forward 2027-03-14 keeps wall-clock: UTC 14:00→13:00 exactly at transition — ZoneId-aware, not fixed-24h | VERIFIED |
| Series edit scope THIS | creates `task_recurrence_exceptions` row MODIFIED + `override_data` JSON; override visible in expansion and occurrence endpoint | VERIFIED |
| Series edit THIS_AND_FOLLOWING | creates new revision row effective at that occurrence (time-segmented chain), does not split into a new event | VERIFIED |
| Series edit ALL | collapses revision chain to one revision from series start | VERIFIED |
| Invalid scope | 400 `{"scope":"invalid"}` | VERIFIED |
| Delete scope THIS | SKIPPED exception; expansion drops that occurrence (4 of 5 shown) | VERIFIED |
| Delete scope ALL | event soft-deleted; recurrence rule + exceptions hard-deleted; revisions persist; series vanishes from expansion/feed | VERIFIED |
| Calendar drag-drop reschedule | PUT `/calendar/events/reschedule` creates RESCHEDULED exception with `new_start_at`; bogus sourceType 400 | VERIFIED |
| Recurring issue materialization | **only after manually starting the appender**: occurrence row GENERATED → real `task_issues` row LANEB-1 with due_date = occurrence time; appears in calendar as task_issue; rule `next_occurrence` advances, `generated_count` increments | VERIFIED |
| **Appender default state** | `task_recurrence_generator` `started:false` after install — recurring issues/reminders dead until started (index appenders auto-start, this one doesn't) | VERIFIED concern |
| Appender start persistence | started state survives container restart | VERIFIED |
| Past startAt shift | recurring issue with startAt in past: first occurrence shifted forward (next day), **no backfill** | VERIFIED |
| Event reminders | 30-min reminder on near-future event → `task_event_reminder_logs` row SENT recipient_count 1 within one appender cycle; internal admin notifications, attendee type `ezy_admins` | VERIFIED |
| iCal feed | disabled by default; regenerate → per-admin 64-hex token URL; unauthenticated web GET 200 `text/calendar` valid VCALENDAR; invalid token → 404 JSON no oracle | VERIFIED |
| Feed expansion horizon | never-ending daily event → **366 VEVENTs, exactly 1-year horizon**; deleted series absent; feed is bearer-token URL | VERIFIED, bounded concern |
| Expansion performance | 62-day query over never-ending series: 62 expansions, ~20 ms response | VERIFIED |
| Creator attendee | event creator auto-added as ORGANIZER attendee | VERIFIED |
| Deactivation of task | after deactivate+restart, `/task/api/v1/*` returns HTTP 200 **HTML fallback**, not JSON error — smoke checks must assert content-type; reactivate+restart restores JSON 200 | VERIFIED warning |
| Missing dependency (ezymarketing off, task on) | startup `ClassNotFoundException` MarketingCampaignFilter/AdvertisementFilter; campaign API dead (HTML fallback); calendar/events still work — **partial degradation** | VERIFIED concern |
| Restore dependency | reactivate ezymarketing + restart → campaigns JSON restored | VERIFIED |
| Web surface | only `/api/v1/task/calendar/feeds/{token}` — no other web-plugin routes | VERIFIED artifact |
| External side effects | none beyond internal admin notifications; `task_event_reminder`/`task_calendar_*`/`task_recurrence_*` event-handler hooks let other plugins extend (no external calls in artifact scan) | VERIFIED artifact + INFERRED |
| Socket | no socket module in task artifact at all | VERIFIED |

### UNVERIFIED / not tested

- Reminder behavior for **attendees other than the organizer** and multi-recipient fan-out; `event_reminder_max_late_minutes` edge semantics (late reminders dropping).
- YEARLY frequency, MONTHLY `WEEKDAY_OF_MONTH` mode, interval > 1, ON_DATE end type — expansion logic same code path but not runtime-probed.
- Feed content correctness per-permission (whether feed leaks events of projects the admin cannot see — feed is per-admin and project access filtering is INFERRED from `AdminTaskProjectAccessValidator` usage but not probed with a restricted admin).
- Campaign/ezymarketing integration flows (out of scope beyond dependency-failure probe).
- Multi-node/HA behavior of the generator appender (single-node sandbox).
- Occurrence generation failure/retry path (`attempts` max 3, `noHandler` error) — artifact-level only.

## 5. RUNBOOK DRAFT — upgrade task 0.0.3/0.0.4 → 0.0.5 (production-grade)

### Prereqs
1. Core 1.6.3. Dependency closure active **before** task: ecommerce ≥ 1.6.x, ezyarticle, ezymail, ezysupport ≥ 0.6.x, ezymarketing ≥ 0.3.x — topological order `ezysupport → ezymarketing → task`.
2. Backup DB (additive migration, but standard practice) and record current plugin list/activation state.
3. Maintenance window not strictly needed (additive tables), but plan one restart.

### Upgrade steps
1. Verify current version: `SELECT` count of `task_recurrence_rules` should not exist pre-upgrade; snapshot plugin versions.
2. Install task 0.0.5 via marketplace installer or CLI with exact version pin; verify zip SHA-256 `1e0f127daa0009fe2bef9c367e8b17d8b5c8fd8fd4f4c4b4f8f5dd40c4a40d0e` if installing from file.
3. Restart; verify 9 new tables (`task_events`, `task_event_revisions`, `task_event_reminder_logs`, `task_event_attendees`, `task_event_attachments`, `task_recurrence_rules`, `task_recurrence_exceptions`, `task_recurrence_occurrences`, `task_recurring_issues`) and index `index_project_id_due_date_id` on `task_issues`.
4. **Critical:** start the recurrence appender — `PUT /api/v1/settings/data-appenders/task_recurrence_generator/start` (or Admin settings UI). Without this, recurring issues and reminders silently never fire. Verify `started:true`.
5. Optional tuning: set `task_recurrence_generate_interval_minutes`, `task_recurrence_max_generate_ahead_days`, `task_recurring_issue_create_ahead_minutes`, `task_event_reminder_default_minutes` per workload.
6. Smoke: GET `/task/api/v1/calendar/sources` as admin → assert `application/json` body with `task_issue`+`task_event` sources (NOT just HTTP 200 — deactivated state also returns 200 HTML).
7. RBAC review: every role with `task_management` now also has calendar/events/recurring-issues — there is no separate feature flag. Adjust role composition if calendar should be restricted.
8. iCal feeds are per-admin, off by default; instruct users that the feed URL is a secret bearer link; regenerate/delete via `/task/api/v1/calendar/feed` endpoints if leaked.

### Rollback
1. Deactivate task (`deactivate all task` CLI) or reinstall 0.0.3 pin; restart.
2. Schema is additive — no DROP needed for rollback; 0.0.3 simply ignores the new tables. Generated recurring issues persist as normal issues (by design). Events/rules become invisible orphans.
3. Do **not** deactivate ezymarketing/ezysupport/ecommerce while task is active — campaign beans hard-fail classloading (noisy startup, dead campaign surface).
4. If downgrading after users created events, document that calendar data is preserved in orphan tables and will reappear on re-upgrade.

### Operational notes
- Recurring issues materialize at most every `generate_interval` minutes; `create_ahead_minutes` 0 means just-in-time creation — increase if downstream automation expects issues to exist ahead of due time.
- Feed payload scales with recurring series count (1-year expansion each): monitor response sizes if many never-ending series exist.
- Past-dated recurrence starts are shifted forward; there is no backfill — set expectations with users migrating historical schedules.

## 6. Cleanup and residue

Fixtures deleted via API: 7 events (soft-deleted), 2 recurring issues (soft), generated issue LANEB-1 (hard-deleted), project LANEB (soft), feed token revoked (DELETE 204), limited admin + role-name deleted. **Residue (disposable sandbox only):** soft-deleted rows remain per platform design (7 events, 7 revisions, 1 reminder log, 1 occurrence row); `task_recurrence_generator` remains in `started` state (harmless, no active rules); ezymarketing/ezysupport/task remain installed+active in the sandbox. Mock/external services: none used. No production or marketplace writes.

## 7. Evidence bundle

- `runtime/raw-probes.jsonl` (74 probe records), `db-after-create.txt`, `db-generation-check.txt`, `db-final-cleanup.txt`, `perf-probe.json`, `dst-probe.json`, `weekly-probe.json`, `monthly-probe.json`, `restart-appender-state.json`, `feed-content.txt`, CLI logs (`deactivate/reactivate` for task + ezymarketing), `install-plugins.log`, `plugin-versions.before.tsv`.
- Analysis: `analysis/class-diff.json`-equivalent fast diffs `fastdiff-*.json`, `zipdiff-*.json/txt`, `controller-inventory.json`, `feature-candidates.json`, `AdminTaskRecurrenceGenerator.javap.txt`.
- Machine-readable evidence: `task-005-lane-b-evidence.json`.
