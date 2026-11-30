# task

Jira-style project management for Admin: projects, drag-drop boards, backlogs, sprints, epics, issues, releases, a KPI system, and campaign integration with EzyMarketing.

- **Marketplace version on core 1.6.1:** `0.0.1` (first release).
- **Verified modules:** `admin-plugin`, `web-plugin`.
- **Installation:** Passed on core 1.6.1. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/task` | `org.youngmonkeys.task` | [ecommerce](ecommerce.md), [ezymarketing](ezymarketing.md) |
| `web-plugin` — `web/plugins/task` | `org.youngmonkeys.task` | none declared |

The packaged `dependencies.xml` also pins `<ezyrating.version>0.4.6</ezyrating.version>` at build time, and one EzyMarketing repository bean (`AdminEzyMarketingVisitorSessionRepository`) requires the EzyRating entity `org.youngmonkeys.ezyrating.entity.VisitorSession` at runtime. Include [ezyrating](ezyrating.md) in the install closure to avoid a `TypeNotPresentException` bean skip at every boot (see the sandbox observations below).

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section. The Admin lane mounts the controllers under the `/task` prefix.

**admin-plugin** — 166 unique URI fragments identified across view and API controllers; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /projects` | `AdminTaskProjectController` |
| `GET /projects/{projectKey}/board` | `AdminTaskProjectController` |
| `GET /projects/{projectKey}/backlog` | `AdminTaskProjectController` |
| `GET /projects/{projectKey}/releases` | `AdminTaskProjectController` |
| `GET /issues/{issueKey}` | (issue details view) |
| `GET /dashboard` | `AdminDashboardController` |
| `GET /kpi-metrics` | `AdminKpiMetricController` |
| `GET /kpi-plans` | `AdminKpiPlanController` |
| `GET /settings` | `AdminSettingsController` |
| `GET /campaigns` | `AdminTaskCampaignController` |
| `POST /api/v1/projects/add` | `AdminApiTaskProjectController` |
| `POST /api/v1/issues/add` | `AdminApiTaskIssueController` |
| `POST /api/v1/issues/move-to-sprint` | `AdminApiTaskIssueController` |
| `POST /api/v1/issues/create-from-template` | `AdminApiTaskIssueController` |
| `PUT /api/v1/sprints/{id}` | `AdminApiTaskSprintController` |
| `POST /api/v1/sprints/{id}/start` | `AdminApiTaskSprintController` |
| `POST /api/v1/kpi-metrics/add` | `AdminApiKpiMetricController` |
| `POST /api/v1/kpi-plans/add` | `AdminApiKpiPlanController` |
| `POST /api/v1/kpi-links/add` | `AdminApiTaskIssueKpiLinkController` |
| `POST /api/v1/campaigns/add` | `AdminApiTaskCampaignController` |
| `POST /api/v1/campaign-templates/add` | `AdminApiTaskCampaignTemplateController` |
| `PUT /api/v1/board-columns/{id}` | `AdminApiTaskBoardController` |
| `POST /api/v1/issues/{issueId}/outputs/add` | `AdminApiTaskIssueOutputController` |
| `POST /api/v1/campaign-links/add` | `AdminApiTaskIssueCampaignLinkController` |

**web-plugin** — ships only `module.properties` plus the SDK and web-plugin JARs (repositories and services); no templates or static resources and no HTTP controllers were found. The web lane exposes the Task data layer rather than end-user pages.

- **admin-plugin – Menus (final keys and paths in menus.properties):** `top.task: /` (icon `fas fa-tasks`), `top.task.dashboard: /dashboard`, `top.task.projects: /projects`, `top.task.project_board: ~/projects/{projectKey}/board`, `top.task.project_backlog: ~/projects/{projectKey}/backlog`, `top.task.project_issues: ~/projects/{projectKey}/issues`, `top.task.project_releases: ~/projects/{projectKey}/releases`, `top.task.issue_details: ~/issues/{issueKey}`, `top.task.campaigns: /campaigns` (icon `fas fa-bullhorn`), `top.task.campaign_templates: ~/campaign-templates`, `top.task.settings: /settings` (icon `fas fa-tools`), `top.task.kpi_metrics: /kpi-metrics` (icon `fas fa-bullseye`), `top.task.kpi_plans: /kpi-plans` (icon `fas fa-calendar-check`) (+6).

- **admin-plugin – Template:** `task/project/board.html`, `task/project/backlog.html`, `task/project/issues.html`, `task/project/list.html`, `task/project/release.html`, `task/project/releases.html`, `task/issue/details.html`, `task/kpi-metric/add.html`, `task/kpi-metric/list.html`, `task/kpi-plan/add.html`, `task/kpi-plan/details.html`, `task/kpi-plan/list.html`, `task/campaign/list.html`, `task/campaign/details.html`, `task/campaign-template/list.html`, `task/dashboard/index.html`, `task/setting/index.html`, `task/sprint/fragments.html`, `task/version/fragments.html` (+9).

- **admin-plugin – Static resources:** `task/css/task-management.css` (no other CSS/JS in the package).

## Data and migrations

- **Tables in the DDL packaging (24):** `task_board_columns`, `task_campaign_template_tasks`, `task_campaign_templates`, `task_issue_campaigns`, `task_issue_comments`, `task_issue_histories`, `task_issue_kpi_links`, `task_issue_labels`, `task_issue_links`, `task_issue_outputs`, `task_issue_versions`, `task_issue_watchers`, `task_issues`, `task_kpi_daily_reviews`, `task_kpi_metrics`, `task_kpi_plan_items`, `task_kpi_plans`, `task_kpi_progresses`, `task_labels`, `task_project_members`, `task_project_stars`, `task_projects`, `task_sprints`, `task_versions`.
- **SQL admin-plugin (1 file):** `resources/scripts/tables.sql` (405 lines).

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `task-admin-plugin-0.0.1.jar`, `task-sdk-0.0.1.jar`; 277 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.task.admin.controller.api`, `org.youngmonkeys.task.admin.controller.view`.
- **Controllers, services, and repositories (sample):** `AdminApiKpiMetricController`, `AdminApiKpiPlanController`, `AdminApiTaskBoardController`, `AdminApiTaskCampaignController`, `AdminApiTaskIssueController`, `AdminApiTaskProjectController`, `AdminApiTaskSprintController`, `AdminApiTaskVersionController`, `AdminDashboardController`, `AdminKpiMetricController`, `AdminKpiPlanController`, `AdminSettingsController`, `AdminTaskCampaignController`, `AdminTaskProjectController`.

### web-plugin

- **JARs inspected:** `task-sdk-0.0.1.jar`, `task-web-plugin-0.0.1.jar`. Mostly SDK repositories and services; no HTTP controllers were identified.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Runtime-verified on core **1.6.1** in the isolated QA sandbox. Installed via `install-plugins.py` together with its transitive dependency closure (`ecommerce`, `ezymarketing`, `ezysupport`, `ezymail`, `ezyarticle`), then re-verified with `ezyrating` added. All 24 `task_*` tables were created in MySQL, and the migration history recorded exactly one row for module `task` that did not re-run across restarts.

Verified functional flow (authenticated Admin, real API calls through the mounted `/task` prefix):

- **Project creation** — `POST /task/api/v1/projects/add` returned `{"addedId":1}` and persisted a `SOFTWARE`/`SCRUM` project (`project_key` uppercased). Validation is strict: `projectType` must be the uppercase enum (`SOFTWARE`/`BUSINESS`) and field-level errors are returned as `{field: "invalid"}` / `{field: "required"}` JSON.
- **Board columns auto-created** — five columns (`BACKLOG`, `TODO`, `IN_PROGRESS`, `IN_REVIEW`, `DONE`) appeared in `task_board_columns` with correct `display_order`.
- **Issue creation** — `POST /task/api/v1/issues/add` returned `{"addedId":1}` and persisted a full row (`issue_number`, `issue_type=TASK`, `priority`, `story_points`, `status=TODO`, `resolution=UNRESOLVED`, `reporter_type=ezy_admins`, `rank_order` for board drag-drop ordering).
- **KPI metric creation** — `POST /task/api/v1/kpi-metrics/add` returned `{"addedId":1}` after supplying the required `code` and a valid marketing `channel` enum (`YOUTUBE`/`TIKTOK`/`FACEBOOK`/`BLOG`/`DOCS`/`OTHER`), reflecting the EzyMarketing integration of the KPI system.
- **Page rendering** — authenticated `/task/projects`, `/task/projects/{key}/board` (a ~356 KB drag-drop board page), `/task/kpi-metrics`, `/task/issues`, `/task/campaigns`, `/task/settings` all returned 200 with real content and **zero Thymeleaf 3.1.7 errors**.
- **Restart resilience** — after `docker compose restart`, the migration did not re-run, all created rows persisted, and every page still rendered.

Log-cleanliness finding that determines the recommended closure:

- With the minimal closure (`task` + `ecommerce`, `ezymarketing`, `ezysupport`, `ezymail`, `ezyarticle`), every boot logged `TypeNotPresentException: Type org.youngmonkeys.ezyrating.entity.VisitorSession not present` while implementing `AdminEzyMarketingVisitorSessionRepository` — an optional EzyMarketing bean that needs an EzyRating entity. The bean is skipped gracefully and does not affect Task, but the ERROR appears on every boot.
- With **`ezyrating` added** (`install-plugins.py --only task,ezyrating`), the second boot produced **zero ERROR lines**, zero skipped beans, and zero repository-implementer errors — a completely clean log.

A separate transient noise source exists regardless of `ezyrating`: on the very first boot, `ecommerce_product_currencies` / `ezysupport_domain_settings` "doesn't exist" SQL errors appear because bean initialization races the migration window. Both tables exist afterwards and the errors do not recur on the second boot.

## Integration notes

- The KPI system is tied to EzyMarketing channels, so campaign/KPI features assume EzyMarketing semantics even though Task's own tables are self-contained.
- The web-plugin contributes no end-user pages; Task is an Admin-side management tool.
- Recommended install closure for a clean log: `task,ezyrating` (which pulls in `ecommerce`, `ezymarketing`, `ezysupport`, `ezymail`, `ezyarticle`).
- A 200 on the list screens proves rendering and routing, not media/board interactivity; drag-drop and sprint start/complete transitions were verified at the schema and persistence level, not end-to-end in a browser session.

[Back to the plugin index](README.md)
