# task

Jira-style work management: projects, issues, sprints, versions, KPI plans, campaigns.

- **Marketplace version on core 1.6.1:** `0.0.1` — very young; verify behavior before depending on it. · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezymarketing — both active).
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Projects (22 routes) | ✅ | `GET /task/api/v1/projects` → 200 pagination envelope |
| Issues (26 routes) | ✅ routes | largest family — issue CRUD + comments, outputs, KPI links |
| **KPI system** | ✅ routes | `kpi-plans` (10) + `kpi-plan-items` (6) + `kpi-metrics` (3) + `kpi-daily-reviews` (3) + `kpi-progresses` (2) + `issue-kpi-links` — **a full KPI planning/review/progress subsystem linked to issues**, unusual breadth for a 0.0.1 plugin |
| Sprints (5) + versions (9) | ✅ routes | agile structure present |
| Campaigns + campaign-templates | ✅ routes | work-campaigns concept (distinct from marketing campaigns) |
| Project members | ✅ routes | membership management |
| Scale | measured | **119 admin API routes — the largest admin API surface after ezysupport**, 24 tables. Despite version 0.0.1, the API surface is broad (consistent with the original artifact-scan observation) |

## Integration surfaces

119 admin API routes under `/task/api/v1/`. Dependency on ezymarketing suggests campaign/notification interplay (unverified).

## Known gaps

- **0.0.1 maturity caveat stands:** breadth of routes does not imply depth of implementation. No behavior-level verification of issue workflows, sprint transitions, or KPI calculation was performed — treat every feature as requiring a pilot before production reliance.
- Web-lane presence minimal in route logs.
- Relationship to ezymarketing campaigns unclear.

## Evidence log — 2026-11-30

1. Route families counted from live admin-server.log: issues 26, projects 22, kpi-plans 10, versions 9, kpi-plan-items 6, sprints 5, campaign-templates 5, campaigns 4 + smaller families = 119 API routes.
2. `GET /task/api/v1/projects?size=2` → 200 pagination envelope.
3. 24 `task_*` tables in information_schema.

[Back to the plugin index](README.md)
