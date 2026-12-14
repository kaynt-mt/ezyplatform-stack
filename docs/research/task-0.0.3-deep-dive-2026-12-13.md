# task 0.0.3 deep dive — 2026-12-13

**Status:** DONE_WITH_CONCERNS (parent-only)

This is the exact 0.0.1 -> 0.0.2 -> 0.0.3 release recheck for `task`. It corrects the version-specific meaning of the earlier 0.0.1 finding: **project membership was not authorization in 0.0.1, but 0.0.2/0.0.3 introduce real project object permissions and runtime enforces them in 0.0.3.** The release is a substantial security improvement, not a cosmetic version bump. It is still not a complete multi-team governance or KPI-control system.

Independent cross-check does **not** exist: every planned child lane was blocked by `out_of_quota`. We do **not** claim independent cross-check. All decisive claims below were parent artifact reads plus parent runtime probes, with parent spot-checks of the decisive bytecode/templates before publication.

## Exact artifact delta

| Version | Zip sha256 | Entries | Uncompressed bytes | Exact delta |
|---|---:|---:|---:|---|
| 0.0.1 | `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a` | 72 | 1,952,857 | baseline |
| 0.0.2 | `f099f6db194496c46b5fafd32d13e45d475e990a346517f19aec0a6e0c2a4534` | 77 | 2,454,517 | admin classes 277 -> 349; sdk 341 -> 487; web 45 -> 127 |
| 0.0.3 | `137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21` | 78 | 2,455,249 | **zero class-byte changes from 0.0.2** in admin/sdk/web jars |

From 0.0.1 to 0.0.2 the admin jar has 174 class-entry byte differences, 89 new classes and 17 removed classes; the SDK has 195 differing entries plus 146 new; the web jar has 82 new classes. From 0.0.2 to 0.0.3 there are exactly zero class-byte differences. Therefore the functional/security boundary belongs to 0.0.2; 0.0.3 primarily adds the `index_plan_id_display_order_id` migration/packaging delta.

Admin API route annotations rise from 119 to 133. Seventeen routes were added, including split board/backlog stats/issues/assignees, campaign risks/phase counts/advertisements/template tasks, child KPI plans, KPI simple-search/dashboard endpoints, and my-work KPI plans. Three monolithic routes were removed/replaced: `/kpi-dashboard/issues`, `/projects/{projectId}/backlog`, `/projects/{projectId}/board`. The web jar still has **zero controller files** despite growing a large `Web*` service/repository/pagination layer.

## Corrected security model

### Project object authorization is now real

`ProjectPermission` is exact:

`VIEW_PROJECT, EDIT_ISSUE, COMMENT_ISSUE, MANAGE_SPRINT, MANAGE_VERSION, MANAGE_PROJECT, MANAGE_MEMBERS, DELETE_PROJECT`

`ProjectRole` is exact: `ADMIN`, `MEMBER`, `VIEWER`.

`ProjectRolePermissionProvider` grants:

- ADMIN: all project permissions;
- MEMBER: `VIEW_PROJECT`, `EDIT_ISSUE`, `COMMENT_ISSUE`, `MANAGE_SPRINT`, `MANAGE_VERSION`;
- VIEWER: `VIEW_PROJECT` only.

`AdminTaskProjectAccessValidator` resolves direct `ezy_admins` lead identity first, then active project membership. No role means 404 `project notFound`; an existing role without the requested permission means 403 `project permissionDenied`.

Runtime confirmation in 0.0.3:

- a probe admin with platform `super_admin` but **no project role** could not read a hidden project, did not see it in project lists, and could not create an issue: 404 `project notFound`;
- after being added as VIEWER, detail returned 200 with only `VIEW_PROJECT`, while issue/sprint/member mutation returned 403 `project permissionDenied`;
- after upgrade to MEMBER, issue creation returned 200 and sprint creation returned 200, but member management and project deletion returned 403;
- after upgrade to ADMIN, member management and project deletion succeeded;
- a hidden sprint in another project could not be read by the probe (404), and trying to use that cross-project sprint while creating an issue in an authorized project returned 400 `sprintId invalid`.

The earlier 0.0.1 result “membership is not authorization” remains true **only for 0.0.1**. It must not be repeated as a current 0.0.3 finding.

### Membership breadth is still coarse

The object model is project-scoped, not organization/team scoped. MEMBER is broad: the same role that can edit issues can also manage sprints and versions. There is no separate granular “worker” versus “planner” role. Treat MEMBER as a project operator/planner, not a read/comment contributor.

KPI ownership is outside the project object-permission system. KPI metric/plan/item/progress/review controllers use the platform feature `kpi_management`; they validate record ids and state but do not enforce owner existence or owner authority. Issue-KPI-link endpoints are under `task_management`, so the role-separation concern from 0.0.1 remains open.

### Lead lifecycle and migration semantics

Creating a project defaults a missing lead to the creator. Creating/updating a project writes the project first, board columns second, and a lead member row third when needed. Updating the lead writes the project and then inserts the new lead member row if missing; it does **not** demote or remove the old lead.

Runtime exact sequence:

1. project created with lead admin id 1;
2. lead reassigned to admin id 12;
3. both admin id 1 and id 12 still resolved to projectRole ADMIN and both appeared as ADMIN/ACTIVE member rows;
4. the new lead manually removed the old lead member row -> 204;
5. old lead then received 404 `project notFound`; new lead retained direct-lead ADMIN.

This is important authorization lifecycle behavior: **lead transfer is additive by default**. Operators must intentionally remove or demote the old project member. The validator protects the current direct lead and the last active ADMIN against accidental removal, but it does not infer revocation from a lead change.

Subject validation improved: nonexistent project lead/member/assignee ids now return 400 `notFound`. In contrast, KPI owner existence remains unchecked: a plan for `ownerType=ezy_admins`, `ownerId=999999` was accepted and later rendered with owner null.

## Migration evidence

There are two post-0.0.1 scripts:

### `alter_to_add_project_creator_admin_members.sql`

This is a **data compatibility migration**, not a schema migration: the creator/lead/member columns already existed in 0.0.1 `tables.sql`. It:

1. copies creator type/id into lead type/id only when `lead_id = 0` and creator is an admin;
2. `INSERT IGNORE`s creator ADMIN/ACTIVE member rows for admin creators;
3. force-updates existing creator member rows to ADMIN/ACTIVE when creator is an admin.

Scratch rehearsal confirmed all three behaviors. It preserves a nonzero existing lead and does not backfill `ezy_users` creators. It has no explicit transaction wrapper and no join proving the creator id still exists in the platform subject table. Most importantly, step 3 can override a deliberate pre-upgrade demotion/inactivation of a creator row. That is not automatically wrong — upstream appears to treat creator admins as recovery admins — but operators must know it is forceful.

### `alter_to_add_kpi_plan_item_plan_id_display_order_index.sql`

The script is exactly one index add:

```sql
ALTER TABLE `task_kpi_plan_items`
ADD INDEX `index_plan_id_display_order_id` (`plan_id`, `display_order`, `id`);
```

In the upgrade-from-0.0.1 scratch rehearsal this succeeded and duplicated the old redundant `index_plan_id_display_order` without breaking runtime use. In a fresh-order rehearsal against the final 0.0.3 schema, the same script failed with `ERROR 1061 (42000): Duplicate key name 'index_plan_id_display_order_id'` because `tables.sql` already creates it.

Core runner semantics matter: project activation scripts are attempted in script-name order with `throwException=false`, errors are logged, and a failed script is not marked as run. For a normal 0.0.1 upgrade the index script alphabetically runs before the member backfill; the observed runtime history confirmed both scripts plus `tables.sql` after installing 0.0.3 over the existing sandbox. For a fresh install, the duplicate-index error is noise that may repeat on future activation attempts. Treat this as migration-hygiene debt, not proven schema corruption.

## Runtime regression matrix — what changed and what did not

| Area | 0.0.3 runtime result | Verdict |
|---|---|---|
| Non-member project access | hidden as 404; mutations blocked | major positive correction vs 0.0.1 |
| Role matrix | VIEWER read-only; MEMBER broad edit+planning; ADMIN full | improved but coarse |
| Lead transfer | old lead remains active ADMIN until removed | high-severity lifecycle defect |
| Subject existence | nonexistent lead/member/assignee rejected | positive correction |
| KPI owner existence | nonexistent owner id accepted | carried-forward defect |
| Duplicate KPI progress | same-day 5 + 7 summed to actual 12 | carried-forward defect |
| KPI issue-link actual | still 0 after issue DONE/DONE | carried-forward defect |
| Carry-over | targetMin 30 - (progress 12 + DONE/DONE contribution 11) -> 7; repeat copy 0 | exact formula confirmed |
| Cross-project sprint | hidden sprint unreadable and rejected as `sprintId invalid` | positive service-depth validation |
| POST output target | nonexistent outputId accepted | carried-forward defect |
| URL output | `javascript:` rejected | positive validation |

## KPI semantics after the release

The 0.0.1 semantic corrections still hold in 0.0.3:

1. INCREMENT progress rows aggregate; two same-day rows 5 and 7 produced actualValue 12.
2. There is no progress idempotency uniqueness; duplicate rows count repeatedly.
3. Completing an issue does not update its KPI link `actualValue`.
4. Contribution uses positive `actualValue` if present, otherwise `targetValue`, and only DONE+DONE rows contribute.
5. Carry-over uses `targetMin + prior carriedOverValue - actual` and only copies positive remainder for enabled INCREMENT items.
6. Exact runtime formula: 30 - (12 progress + 11 issue target fallback) = 7 carried over.
7. Progress write and aggregate refresh are separate nontransactional operations; concurrency/failure windows remain artifact-only structural risks.

## Integration and content trust boundaries

- Dependencies remain `ecommerce,ezymarketing`; marketplace metadata/admin artifact dependency declarations did not change across 0.0.1 -> 0.0.3.
- Campaign master data remains ezymarketing data. Task owns templates, issue links and generated work.
- POST issue outputs still do not validate post existence, visibility, ownership or publication state; arbitrary positive id `999999` persisted. URL output validation rejects non-HTTP(S) schemes but does not prove target safety.
- The stock admin templates escape decisive issue/comment/output fields. Descriptions and comments render as pre-wrapped escaped text, not interpreted HTML/Markdown. Therefore **do not claim stock admin XSS from current evidence**. Raw content remains active untrusted input for custom renderers, exports, emails and integrations.
- The web jar is not a public API surface. It has service/repository/pagination classes only. Any future user-facing task UI still needs a new explicit controller/authz layer.

## Transactionality and integrity boundaries

Positive core issue mechanics remain strong: the core issue insert/delete path is transactional, key/rank counters are consistent, and relationship validation now checks project containment for epic/parent/sprint at service depth.

Outer composition remains weak:

- project creation/update writes project, board columns and lead member in separate steps;
- issue creation writes labels/versions/watchers after the core insert;
- move combines status, sprint and rank in separate operations;
- KPI progress write/refresh and copy operations are separate;
- campaign instantiation loops multiple independent writes.

No failure-injection runtime was performed. These are artifact-only structural partial-state risks, not reproduced corruption.

## Adoption verdict

**Adopting 0.0.3 over 0.0.1 is justified for the admin object-permission correction.** Staying on 0.0.1 leaves every `task_management` admin globally powerful across all projects. The 0.0.3 pin is therefore appropriate for the corpus sandbox baseline after this evidence pass, with mandatory compensating controls:

1. after any lead transfer, explicitly remove or demote the old lead member row;
2. treat MEMBER as a project operator/planner because it can manage sprints/versions;
3. do not use KPI data for compensation or performance decisions without reconciliation and owner-authority controls;
4. dedupe progress externally or enforce one progress writer per plan item;
5. validate POST output references in any workflow that treats them as deliverables;
6. expect a duplicate-index migration error on fresh installs; do not panic-delete schema, but capture logs and verify migration history.

This is not a claim that 0.0.3 is production-governance complete. It is a safer baseline than 0.0.1, with documented residual defects.

## Evidence files

- [task-0.0.3-parent-artifact-matrix-2026-12-13.json](task-0.0.3-parent-artifact-matrix-2026-12-13.json)
- [task-0.0.3-runtime-matrix-2026-12-13.json](task-0.0.3-runtime-matrix-2026-12-13.json)
- [task-0.0.3-parent-artifact-crosscheck-2026-12-13.md](task-0.0.3-parent-artifact-crosscheck-2026-12-13.md)
- [task-0.0.3-runtime-crosscheck-2026-12-13.md](task-0.0.3-runtime-crosscheck-2026-12-13.md)
