# task 0.0.3 parent artifact cross-check — 2026-12-13

**Status:** DONE_WITH_CONCERNS (parent-only)

No independent lane evidence exists because child-session creation was quota-blocked. This file is therefore a parent artifact matrix plus parent spot-check, not independent cross-check.

## Artifact facts

- `task-0.0.1.zip` sha256 `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`, 72 entries, 1,952,857 uncompressed bytes.
- `task-0.0.2.zip` sha256 `f099f6db194496c46b5fafd32d13e45d475e990a346517f19aec0a6e0c2a4534`, 77 entries, 2,454,517 uncompressed bytes.
- `task-0.0.3.zip` sha256 `137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21`, 78 entries, 2,455,249 uncompressed bytes.
- Admin API route annotations: 119 in 0.0.1, 133 in 0.0.3. Seventeen routes were added and three monolithic board/backlog/dashboard routes were replaced/split.
- Web controllers: zero in 0.0.3. The web jar is a service/repository/pagination layer, not a public API surface.
- Class-byte diff 0.0.2 -> 0.0.3: exactly zero in admin/sdk/web jars. The functional/security boundary is introduced in 0.0.2; 0.0.3 is packaging plus the KPI display-order index migration.

## Decisive artifact spot-checks

`ProjectRolePermissionProvider` grants ADMIN every project permission; MEMBER gets view/edit/comment plus sprint/version management; VIEWER gets view only. `AdminTaskProjectAccessValidator` hides a project as 404 when the admin has neither direct-lead nor active-member role and returns 403 when the role exists but lacks the permission.

The migration `alter_to_add_project_creator_admin_members.sql` is a data compatibility migration, not a schema migration: creator/lead/member columns already existed in 0.0.1. It backfills zero leads from creator admins, inserts missing creator ADMIN/ACTIVE rows, and force-updates creator rows to ADMIN/ACTIVE.

The 0.0.3 index migration is not idempotent on a fresh 0.0.3 schema because `tables.sql` already contains `index_plan_id_display_order_id`. Scratch SQL order rehearsal: upgrade-from-0.0.1 path succeeds; fresh-order path fails with duplicate key ERROR 1061. Core migration execution logs and continues for project scripts in activation order, so this is primarily repeated-error/history hygiene, but it must not be described as a clean idempotent migration.
