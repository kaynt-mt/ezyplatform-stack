# task

Jira-style admin work management — projects, boards, backlogs, sprints, epics, issues, versions/releases — plus a real KPI planning subsystem and ezymarketing-campaign task instantiation. The 2026-12-10 deep dive confirms the breadth is real, but also corrects the security/semantic boundaries: **project membership is not authorization, KPI contribution values are manually mutable, duplicate progress rows count repeatedly, and campaign/template instantiation is only sequential-idempotent.**

- **Marketplace version:** `0.0.1` (module metadata says `0.1`) · **Artifact sha256:** `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`.
- **Deep dive:** [../research/task-deep-dive-2026-12-10.md](../research/task-deep-dive-2026-12-10.md), with parent artifact/runtime matrices beside it.
- **Verification:** core 1.6.3 disposable sandbox with task and dependency closure installed. Parent-only because independent lanes hit `out_of_quota`; no independent lane evidence exists.
- **Module shape:** admin-plugin + web-plugin + shared SDK. The web jar has zero controllers; in practice this is a **pure admin tool** despite the web module description.

> Do not treat task as a multi-team permission system or accounting-grade KPI engine without compensating controls. Runtime proved a non-member admin can still create/read/update/delete issues after the only project-member row was removed, and a KPI plan can be created for nonexistent owner id `999999`.

---

## Feature inventory

Status: ✅ runtime-verified · 🫙 artifact-only · ❌ absent · ❓ unresolved

| Feature | Status | Evidence |
|---|---|---|
| Admin API breadth | ✅ | exactly 119 authenticated admin API route handlers; zero web controllers |
| Projects + keyed lookup | ✅ | project creation/list/detail verified; `project_key` uppercased/unique |
| Default board columns | ✅ corrected | default SCRUM project exposes 4 columns: TODO/IN_PROGRESS/IN_REVIEW/DONE; BACKLOG depends on KANBAN/backlog configuration, so older “always 5” wording was wrong |
| Project membership/roles | ✅ corrected as non-authoritative | rows/roles exist and creator becomes lead by default, but membership is not enforced as object authorization |
| Issue model | ✅ | type/priority/story points/epic/parent/sprint/rank/resolution/assignee/reporter/due date/labels/fix versions |
| Issue keys/rank counters | ✅ | two sequential issues had `(issue_number,rank_order)` `(1,1024)` and `(2,2048)`; project counters `2,2048` |
| Issue workflow transitions | ✅ | any valid status can transition; DONE sets doneAt/defaults resolution DONE, reopen clears both |
| Issue validation | ✅ mixed | bogus type/negative points/nonexistent sprint/epic → 400; `Long.MAX_VALUE` positive story points → 200 |
| Sprint lifecycle | ✅ | first start 204; second active start 400 `activeSprintExists`; completion moved unfinished issue |
| Version lifecycle | 🫙 | routes/validators/services exist; not deeply runtime-rehearsed in this pass |
| Comments/watchers/history | ✅/🫙 | routes exist and fixture delete cleaned rows; detailed permission matrix not rehearsed |
| Issue outputs | ✅ mixed | `javascript:` URL → 400, but arbitrary nonexistent POST `outputId=999999` → 200 |
| KPI metrics/plans/items/progress/reviews | ✅ | creation and validation positive controls verified |
| KPI progress aggregation | ✅ corrected | INCREMENT actual auto-refreshes from ACTIVE progress rows; duplicate same-day 5+7 rows summed to 12 |
| KPI owner validation | ✅ defect | `ownerType=ezy_admins`, `ownerId=999999` → 200; existence/authority not validated |
| KPI issue links | ✅ corrected | issue completion does not update link `actualValue`; positive actual overrides target, otherwise target is contribution fallback |
| KPI carry-over | ✅ exact | targetMin 30 − (progress 12 + DONE/DONE issue contribution 11) → copied `carriedOverValue=7`; source becomes CARRIED; repeat copy copied 0 |
| Campaign template instantiation | ✅ mixed | EMAIL_MARKETING template instantiated into ADVERTISING marketing campaign; second sequential run skipped exact duplicate summary |
| Settings | ✅ | only `defaultProjectTemplate`; invalid enum → 400, restore SCRUM → 204 |
| Web user API | ❌ | no web controllers in the web jar |

## Corrected security/authorization model

All admin API controllers are authenticated, but authorization is feature-coarse:

- most project/issue/sprint/version/campaign operations require `task_management`;
- KPI metric/plan/item/progress/review controllers require `kpi_management`;
- issue-KPI-link endpoints mutate KPI contribution values while requiring only `task_management`;
- settings requires `settings_management`.

Project membership rows are not used as object authorization in controller code. Runtime proof: create a project, delete its only member row, then the same non-member admin can still create an issue, read details, move it to DONE and delete it. Treat membership as organizational metadata/filtering until upstream proves otherwise.

## KPI semantic corrections

The older corpus claim “KPI actuals are manual-only” was too broad:

1. **Progress rows do aggregate.** INCREMENT item actual value is the sum of ACTIVE progress rows; SNAPSHOT uses the latest row (artifact evidence).
2. **Progress is not idempotent.** No uniqueness exists on `task_kpi_progresses`; duplicate same-day rows both count.
3. **Issue-link actuals are manual.** Completing the issue does not update link `actualValue`.
4. **DONE+DONE contribution fallback:** `actualValue` when positive, otherwise `targetValue`.
5. **Carry-over copies unmet target remainder**, not “actual forward”: targetMin + prior carry-over − (progress actual + done issue contribution), only when positive and carry-over enabled for an INCREMENT metric.
6. Progress write and aggregate refresh are separate operations; concurrent or failed multi-step writes can leave stale/partial aggregate state. This is artifact-only structural risk, not a reproduced partial failure.

## Campaign semantic corrections

Task does not own campaign master records. It reads ezymarketing campaigns and owns only campaign templates plus issue-campaign links. Template `campaignType` is not checked against the marketing campaign type. Instantiation dedupes by exact case-insensitive summary inside one campaign, in memory; it is sequential-idempotent but not concurrency-safe or semantic duplicate detection.

Each generated issue, campaign link, history row and watcher row is a separate write. A failure mid-loop can produce partial instantiation; artifact evidence only, not a runtime failure claim.

## Transactionality and migration posture

Positive core:

- issue insert locks its project row with `PESSIMISTIC_WRITE` and increments issue/rank counters transactionally;
- issue delete transactionally removes related versions/labels/comments/history/watchers/outputs/KPI links/campaign links/issue links and sub-issues; runtime cleanup matched this.

Weak outer composition:

- project creation writes project, board columns and lead member separately;
- issue creation writes labels/versions/watchers after the core insert;
- move combines status, sprint and rank in separate operations;
- KPI copy/delete and campaign instantiation loop through nontransactional multi-step writes.

Migration is simple but integrity-light: exactly one `tables.sql`, 24 create-table statements, no ALTER chain, **zero foreign keys**. Important uniqueness gaps: progress entries, active sprints, campaign template rows and output references.

## Content trust boundary

HTML is accepted and returned raw by APIs. Stock admin templates escape decisive fields and display descriptions/comments as pre-wrapped text rather than rendering Markdown/HTML. Therefore **do not claim stock admin XSS** from current evidence. Do treat stored task content as active untrusted markup for custom UIs, exports, notifications or downstream renderers.

## Integration surfaces

- **Depends on:** ecommerce + ezymarketing in the admin module; ezymarketing normally pulls ezyarticle/ezymail/ezysupport transitively.
- **Marketing coupling:** campaign master rows and advertisements are ezymarketing entities; task adds work-breakdown templates and issue links.
- **KPI coupling:** KPI link rows bridge issues to plan/items and carry manually controlled contribution values.
- **Content coupling:** issue outputs can point to POST ids, but task does not validate existence/visibility/ownership of those post references.
- **No direct ezyrating usage:** task CFR output contains no `org.youngmonkeys.ezyrating` references despite compile metadata mentioning it.
- **Web lane:** no public task API; do not design end-user task access around this plugin without a new web/controller layer.

## Operational cautions

1. Restrict `task_management` as a high-power project/KPI role, not merely a task worker role.
2. Reconcile KPI progress/items externally if used for compensation or performance decisions.
3. Do not rely on project membership for confidentiality or segregation of duties.
4. Treat campaign instantiation as non-atomic and run it once per campaign/operator workflow.
5. Back up all `task_*` tables plus the ezymarketing campaign rows they reference.
6. Sanitize/escape task content in every downstream renderer.

Detailed evidence: [../research/task-deep-dive-2026-12-10.md](../research/task-deep-dive-2026-12-10.md)

[Back to the plugin index](README.md)
