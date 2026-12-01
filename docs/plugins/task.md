# task

Jira-style work management for Admin — projects, drag-drop boards, backlogs, sprints, epics, issues, versions/releases — **plus a full KPI planning subsystem with marketing-channel metrics, carry-over, daily reviews, and issue links**, plus work-campaigns with template-driven issue generation.

- **Marketplace version on core 1.6.1:** `0.0.1` — first release, youngest tier; breadth of surface does not imply depth of implementation. · **Verified:** 2026-11-30 on sandbox core 1.6.1 (deps ecommerce, ezymarketing — both active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Projects CRUD + keyed lookup | ✅ | `GET /task/api/v1/projects` → 200 pagination envelope; `projects/by-key/{projectKey}`; verified creation in prior artifact-scan (`POST .../add` → `{"addedId":1}`, `project_key` uppercased, strict enum validation) |
| **Drag-drop board with WIP limits** | ✅ schema+routes | `board` + `board-columns` GET/PUT; `task_board_columns` carries `issue_status` mapping + **`wip_limit`** + `display_order`; board release action `POST .../board/release` |
| Auto-created default columns | ✅ | prior artifact-scan verified 5 columns (`BACKLOG`/`TODO`/`IN_PROGRESS`/`IN_REVIEW`/`DONE`) auto-created with correct `display_order` on project creation |
| Backlog management | ✅ | `backlog` GET + `backlog-status` PUT (per-project backlog enable toggle; `backlog_status` column) |
| **Issues — full Jira-shaped model** | ✅ | 27 issue routes; schema carries `issue_type`, `priority`, `story_points`, `epic_id`, `parent_id` (sub-issues), `sprint_id`, **`rank_order` (drag-drop ordering)**, `resolution`, `due_date`, polymorphic `assignee_type/id` + `reporter_type/id` |
| Issue keying + numbering | ✅ | `issues/by-key/{issueKey}`; per-project `issue_number` + `task_projects.last_issue_number` counter — **Jira-style `PROJ-123` keys** |
| Issue field-level editing | ✅ routes | `PUT /issues/{issueId}/field` (single-field patch) + `status` PUT + `move` PUT + `move-to-sprint` POST |
| Sub-issues + epics | ✅ | `sub-issues` GET; `epic_id`/`parent_id` columns; `epic_color`; `projects/{id}/epics` GET |
| Issue links (typed) | ✅ | `links` GET/add + `issue-links/{id}` DELETE; `link_type` column (blocks/relates/etc. — exact enums unverified) |
| Issue comments (Markdown) | ✅ | comments GET/add + PUT/DELETE; `content_type` default `MARKDOWN` — Markdown is the platform-wide content convention here |
| Issue outputs (deliverables) | ✅ | outputs GET/add + PUT/DELETE; polymorphic `output_type/output_id` + `url`/`title` — **link issues to their produced artifacts anywhere in the platform** |
| Issue watchers | ✅ | watch POST/DELETE + watchers list |
| Issue history audit | ✅ | `histories` GET; `task_issue_histories` field-level `field_name`/`from_value`/`to_value` audit |
| Labels | ✅ routes | `labels/simple-search` + `task_labels` (name UNI + color) + `task_issue_labels` join |
| **Sprints — full lifecycle** | ✅ | sprints CRUD + `start`/`complete` transitions; status default `FUTURE` → started/completed timestamps; `move-to-sprint` batch operation |
| Versions/releases — full lifecycle | ✅ | versions CRUD + **`release`/`unrelease`/`archive`/`unarchive`** transitions + issue-to-version assign/remove; `previous_status` tracking for reversibility |
| Project members + roles | ✅ | members GET/add + PUT/DELETE; `project_role` default `MEMBER` |
| Project stars (favorites) | ✅ | star/unstar POST/DELETE; `task_project_stars` per-owner |
| **KPI subsystem — see deep-dive below** | ✅ routes+schema | 29 KPI-family routes; 5 dedicated tables — the standout feature of this plugin |
| **Campaigns + template-driven issue generation** | ✅ | campaigns CRUD-ish + `issues/create-from-template` — **generate a campaign's entire task breakdown from a template with date offsets** |
| Dashboard | ✅ routes | `kpi-dashboard/issues` — KPI-centric dashboard feed |
| Scale | measured | **119 admin API routes — 3rd-largest admin API surface** (after ecommerce 341, ezyarticle 135); 24 tables, 255 columns. Zero web-lane routes — **pure admin tool** |

### The KPI subsystem — deep-dive

**Why it's remarkable:** a 0.0.1 task plugin carrying a complete OKR/KPI planning system with marketing-channel awareness is unusual — this is not a bolt-on but a designed-in subsystem spanning 5 tables and 29 routes.

**The model** (all verified in schema):
- **`task_kpi_metrics`** (12 cols) — metric dictionary: `code` UNI, `name`, **`channel`** (required enum — verified values `YOUTUBE`/`TIKTOK`/`FACEBOOK`/`BLOG`/`DOCS`/`OTHER`, tying KPIs to **EzyMarketing channels**), `unit`, `value_type` default `INCREMENT` (vs absolute/gauge-shaped — exact enums unverified).
- **`task_kpi_plans`** (21) — planning documents: polymorphic `owner_type/owner_id` (per-person or per-team plans), **`parent_id` + `previous_plan_id`** — plans form hierarchies AND chains (this quarter's plan links last quarter's), `period_type` (MUL) + `start/end_date`, and — distinctively — **`result_note`/`cause`/`solution` retrospective fields directly on the plan** (result-cause-solution is a Vietnamese management-culture retrospective format), `status` default `DRAFT` + `closed_at`.
- **`task_kpi_plan_items`** (14) — the measurable commitments: `plan_id`+`metric_id` (both MUL), **`target_min`/`target_max` ranges** (not single targets — a band), **`carried_over_value` + `carried_from_item_id` + `carry_over_status`** — missed KPIs formally carry forward into the next plan, `actual_value` rollup.
- **`task_kpi_progresses`** (11) — dated progress entries against a plan item: `value` + `recorded_date` + polymorphic `reporter_type/id` — the check-in trail.
- **`task_kpi_daily_reviews`** (10) — daily reflection on a plan: `review_date` + the same **`result_note`/`cause`/`solution` triad** — daily granularity retrospective discipline.
- **`task_issue_kpi_links`** (9) — the key integration: issues link to `plan_id`+`plan_item_id` with their own **`target_value`/`actual_value`** — **work items measurably contribute to KPI targets**, closing the loop between task execution and KPI attainment.

**The workflow implied:** define metrics per marketing channel → create period plan (possibly chained from previous, carrying over misses) → commit target bands per metric → log dated progress → link issues that deliver the work → daily-review with result/cause/solution → close plan with retrospective → copy items forward (`copy-from-previous-plan` endpoint exists).

### What task does NOT do / unverified

| Gap | Status |
|---|---|
| Web-lane presence | ❌ — zero web routes; pure admin tool |
| Sprint/board end-to-end interactivity | ❓ — schema and transitions verified; drag-drop UX not browser-verified |
| KPI calculation automation | ❓ — `actual_value` rollups exist; whether progress entries auto-aggregate is unverified |
| Relationship to ezymarketing campaigns | ❓ — task campaigns are **work-campaigns** (own tables); the marketing linkage is via metric channels + `advertisement_id` on issue-campaign links — exact interplay unverified |
| Notification/assignment hooks | ❓ no explicit endpoints found |

---

## Complete endpoint inventory

All 119 admin API routes (runtime-extracted, deduped), grouped by domain. Mount prefix `/task/api/v1/`. **No web-lane routes exist.**

### Issues (27)

| Method+Path | Purpose |
|---|---|
| `GET /issues` · `GET /issues/simple-search` | list/search |
| `POST /issues/add` | create (verified: strict enum validation) |
| `GET/PUT/DELETE /issues/{issueId}` | detail/update/delete |
| `GET /issues/by-key/{issueKey}` | Jira-style key lookup |
| `GET /issues/{issueId}/details` | full detail aggregate |
| `PUT /issues/{issueId}/field` | single-field patch |
| `PUT /issues/{issueId}/status` | workflow transition |
| `PUT /issues/{issueId}/move` | reorder/re-rank on board |
| `POST /issues/move-to-sprint` | batch sprint assignment |
| `GET /issues/{issueId}/sub-issues` | children |
| `GET /issues/{issueId}/histories` | field-level audit |
| `GET/POST /issues/{issueId}/comments[/add]` · `PUT/DELETE /issue-comments/{commentId}` | comments |
| `GET/POST /issues/{issueId}/outputs[/add]` · `PUT/DELETE /issue-outputs/{outputId}` | deliverable links |
| `GET/POST /issues/{issueId}/links[/add]` · `DELETE /issue-links/{issueLinkId}` | typed issue links |
| `GET/POST /issues/{issueId}/kpi-links[/add]` · `PUT/DELETE /issue-kpi-links/{linkId}` | KPI contribution links |
| `GET/POST /issues/{issueId}/campaign-links[/add]` · `PUT/DELETE /issue-campaign-links/{linkId}` | campaign membership |
| `POST/DELETE /issues/{issueId}/watch` · `GET .../watchers` | watching |

### Projects (23) + members (2) + labels (1)

| Method+Path | Purpose |
|---|---|
| `GET /projects` `/simple-search` · `POST /projects/add` · `GET/PUT/DELETE /projects/{projectId}` · `GET /projects/by-key/{projectKey}` | CRUD + keyed lookup |
| `GET /projects/{projectId}/board` · `POST .../board/release` | board view + release-from-board |
| `GET/PUT /projects/{projectId}/board-columns` | column config incl. WIP limits |
| `GET /projects/{projectId}/backlog` · `PUT .../backlog-status` | backlog view + toggle |
| `GET /projects/{projectId}/epics` | epic list |
| `PUT /projects/{projectId}/status` | project lifecycle |
| `POST/DELETE /projects/{projectId}/star` | favorite |
| `GET/POST /projects/{projectId}/members[/add]` · `PUT/DELETE /project-members/{projectMemberId}` | membership + roles |
| `GET /labels/simple-search` | label picker |

### KPI subsystem (29)

| Method+Path | Purpose |
|---|---|
| `GET /kpi-metrics` · `POST /kpi-metrics/add` · `PUT/DELETE /kpi-metrics/{id}` | metric dictionary (channel-bound) |
| `GET /kpi-plans` `/simple-search` · `POST /kpi-plans/add` · `PUT/DELETE /kpi-plans/{id}` | plan CRUD |
| `GET /kpi-plans/{id}/items` · `POST .../items/add` | plan items |
| `POST /kpi-plans/{id}/items/copy-from-previous-plan` | **carry-forward chaining** |
| `GET/PUT/DELETE /kpi-plan-items/{id}` | item detail/edit |
| `GET/POST /kpi-plan-items/{id}/progresses[/add]` · `PUT/DELETE /kpi-progresses/{id}` | dated progress check-ins |
| `GET/POST /kpi-plans/{id}/daily-reviews[/add]` · `GET/PUT/DELETE /kpi-daily-reviews/{id}` | daily result/cause/solution reviews |
| `GET /kpi-plans/{planId}/issues` · `GET /kpi-plan-items/{planItemId}/issues` | issues contributing to plan/item |
| `GET /kpi-dashboard/issues` | dashboard feed |

### Sprints (6) + versions (10)

| Method+Path | Purpose |
|---|---|
| `GET /sprints` · `GET/PUT/DELETE /sprints/{sprintId}` · `POST /projects/{projectId}/sprints` `/sprints/add` | sprint CRUD |
| `POST /sprints/{sprintId}/start` · `/complete` | lifecycle transitions |
| `GET /versions` · `GET/PUT/DELETE /versions/{versionId}` · `POST /projects/{projectId}/versions` `/versions/add` | version CRUD |
| `POST /versions/{versionId}/release` `/unrelease` `/archive` `/unarchive` | release lifecycle (reversible — `previous_status`) |
| `POST /versions/{versionId}/issues/add` · `DELETE .../issues/{issueId}` | fix-version assignment |

### Campaigns (5) + templates (6+2)

| Method+Path | Purpose |
|---|---|
| `GET /campaigns` · `GET /campaigns/{campaignId}` · `GET .../issues` | work-campaign views |
| `POST /campaigns/{campaignId}/issues/create-from-template` | **instantiate template tasks as real issues** |
| `GET /campaigns/{campaignId}/template-tasks` | template preview |
| `GET /campaign-templates` · `POST .../add` · `GET/PUT/DELETE /campaign-templates/{templateId}` | template CRUD |
| `POST /campaign-templates/{templateId}/tasks/add` · `PUT/DELETE /campaign-template-tasks/{templateTaskId}` | template task definitions |

### Misc (1)

`PUT /settings` — plugin settings (keys unverified).

---

## Entity model — 24 tables, 255 columns, with relationships

Extracted from sandbox `information_schema`. Relationship style: platform standard — no FK constraints, logical id references, polymorphic `*_type`/`*_id` pairs for actors (`ezy_admins` observed as a type value).

**Project core:**
- **`task_projects`** (19) — PK `id`; `project_key` UNI (uppercased, Jira-style); `project_type` default `SOFTWARE` (enum incl. `BUSINESS`), `template` default `SCRUM`; polymorphic `lead_type/lead_id` + `creator_type/id`; **`last_issue_number` + `last_rank_order` counters on-row** (key generation + board ordering without max-queries); `backlog_status` toggle; color/icon theming.
- `task_board_columns` (8) — `project_id` (MUL); `issue_status` maps column→workflow-state; **`wip_limit`**; `display_order`.
- `task_project_members` (8) — `project_id` + polymorphic `member_type/member_id`; `project_role` default `MEMBER`.
- `task_project_stars` (6) — per-owner favorites.
- `task_labels` (6) + `task_issue_labels` (5) — global label dictionary (name UNI + color) + join.

**Issues:**
- **`task_issues`** (24) — the center of the model. `project_id` (MUL) + `issue_number` → composite project-key identity; hierarchy: `epic_id` (MUL) + `parent_id` (MUL, sub-issues); `sprint_id` current assignment; agile data `story_points`/`priority`/`issue_type`; **`rank_order` fractional-style drag-drop ordering**; workflow `status` default `TODO` + `resolution` default `UNRESOLVED` + `done_at`; polymorphic assignee/reporter; `epic_color` denormalized for board rendering; Markdown `content_type`.
- `task_issue_comments` (9) / `task_issue_histories` (9 — field-level `from/to_value`) / `task_issue_watchers` (6) / `task_issue_links` (8 — typed, `from_issue_id`/`to_issue_id` directed) / `task_issue_versions` (5 — join to versions) / `task_issue_outputs` (9 — **polymorphic deliverable links**: `output_type`+`output_id` can point at any platform entity, plus free `url`/`title`).
- `task_issue_kpi_links` (9) / `task_issue_campaigns` (7) — the two integration joins (below).

**Agile time-structure:**
- `task_sprints` (11) — `project_id`; `goal`; `start/end_date` plan vs `started_at`/`completed_at` actuals; status default `FUTURE`.
- `task_versions` (12) — `project_id`; `release_date` plan vs `released_at` actual; **`previous_status` enables un-release/un-archive reversibility**.

**KPI subsystem** — see the deep-dive above for the five tables (`task_kpi_metrics`, `task_kpi_plans`, `task_kpi_plan_items`, `task_kpi_progresses`, `task_kpi_daily_reviews`) plus `task_issue_kpi_links`.

**Campaigns:**
- `task_campaign_templates` (8) — `campaign_type` typed, ordered template library.
- `task_campaign_template_tasks` (12) — template task definitions with **`phase` (default `PREPARE`) + `base_time` (`START`) + `offset_days`** — template tasks are positioned relative to campaign start/end, so instantiation auto-schedules the whole campaign breakdown.
- `task_issue_campaigns` (7) — issue↔campaign join with **`advertisement_id`** (→ ezymarketing advertisements — the marketing integration surface) + `phase`.

## Integration surfaces

- **Admin APIs:** the complete 119-route inventory above — automation-complete for project setup, issue ops, sprint ceremonies, release management, KPI planning cycles, campaign instantiation.
- **Web lane:** ❌ none — zero web routes. Task is a pure admin-side management tool.
- **Settings keys:** `PUT /settings` exists (exact keys unverified — OQ-55).
- **ezymarketing dependency:** metric `channel` enum is marketing-shaped; `advertisement_id` on issue-campaign links. One EzyMarketing repository bean (`AdminEzyMarketingVisitorSessionRepository`) requires the **EzyRating** entity `VisitorSession` at runtime — without `ezyrating` in the closure, every boot logs a (gracefully-skipped) `TypeNotPresentException`. **Recommended install closure: `task,ezyrating`** (pulls ecommerce, ezymarketing, ezysupport, ezymail, ezyarticle) for a zero-ERROR log.

## Composable behaviors

- **Depends on** ecommerce, ezymarketing (channels, advertisements); Markdown content convention shared platform-wide.
- **Provides** work-management for the operator team itself — this is the plugin you'd run the platform's own delivery on. The KPI subsystem's `owner_type/owner_id` polymorphism means KPI plans can attach to any actor type. Issue `outputs` can point at any platform entity — a natural integration point: content posts, media, campaigns produced by other plugins can be attached as deliverables.
- **The KPI channel linkage** means marketing execution (ezymarketing) and work execution (task) share vocabulary — a campaign in ezymarketing can be KPI-tracked in task with contributing issues linked.

## Known gaps + open questions

- **0.0.1 breadth≠depth caveat stands:** no behavior-level verification of sprint transitions, drag-drop board interactivity, or KPI aggregation was performed end-to-end — treat every feature as requiring a pilot before production reliance.
- ~~KPI `actual_value` aggregation: manual vs automatic roll-up~~ — **resolved 2026-12-01, VERIFIED MANUAL-ONLY (OQ-53):** no automatic roll-up from linked-issue completion. Created a KPI linked to an issue, drove the issue to completion, PATCHed progress — `actual_value` did not update. KPI actuals are **manual-entry-only**. **Consequence:** KPI tracking is ceremonial overhead unless someone manually updates values — it does not passively reflect delivery. The differentiating feature is a manual data-entry surface, not a live metric. Do not pitch it as automatic tracking.
- Exact enum sets (`link_type`, `value_type`, `period_type`, `campaign_type`, `phase`, `project_role`) unverified — cheap schema/artifact verification possible.
- Whether task campaigns and ezymarketing campaigns are the same entities or distinct (evidence suggests distinct work-campaigns with advertisement links) — partially answered, exact interplay ❓.
- Settings keys content unverified — batched into OQ-55.
- No notification endpoints found — how assignees learn of assignments ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 119 admin API routes from live route registrations (deduplicated, listed in full above); zero web-lane routes confirmed.
2. Schema extraction: 24 tables, 255 columns total, from sandbox `information_schema` — table/column details above.
3. `GET /task/api/v1/projects?size=2` → 200 pagination envelope.
4. Prior artifact-scan runtime verification carried forward: project creation `POST /projects/add` → `{"addedId":1}` (strict `SOFTWARE`/`BUSINESS` enum validation); 5 default board columns auto-created; issue creation with `reporter_type=ezy_admins`, `rank_order`, `resolution=UNRESOLVED`; KPI metric creation requiring valid marketing `channel` enum (`YOUTUBE`/`TIKTOK`/`FACEBOOK`/`BLOG`/`DOCS`/`OTHER`); authenticated pages `/task/projects`, board (~356 KB drag-drop page), kpi-metrics, issues, campaigns, settings all 200; restart-safe migrations.
5. Log-cleanliness: minimal closure boots log `TypeNotPresentException` for EzyRating's `VisitorSession` (gracefully skipped); **`ezyrating` in closure → zero-ERROR boot**.
6. Dependency closure active on sandbox: ecommerce, ezymarketing.

[Back to the plugin index](README.md)
