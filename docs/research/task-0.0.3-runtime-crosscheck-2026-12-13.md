# task 0.0.3 runtime cross-check — 2026-12-13

**Status:** DONE_WITH_CONCERNS (parent-only)

No independent lane evidence exists. Both planned child lanes were quota-blocked with `out_of_quota`; the parent executed the runtime matrix directly in the disposable sandbox and spot-checked the decisive artifact paths before publishing. Do **not** claim independent cross-check.

| Area | Result | Exact evidence |
|---|---|---|
| Install/upgrade | CONFIRMED positive | task 0.0.3 installed over the prior 0.0.1 sandbox baseline; migration history recorded `tables.sql`, `alter_to_add_kpi_plan_item_plan_id_display_order_index.sql`, `alter_to_add_project_creator_admin_members.sql` |
| Non-member object access | CONFIRMED correction | non-member super_admin project detail/create issue -> 404 `project notFound`; list excluded project |
| Role matrix | CONFIRMED with concern | VIEWER read-only; MEMBER create issue/sprint but cannot manage members/delete project; ADMIN can manage members/delete project |
| Lead transfer | CONFIRMED defect | old lead remains active ADMIN after lead reassignment until intentionally removed |
| Subject validation | CONFIRMED correction | nonexistent lead/member/assignee id -> 400 `notFound` |
| KPI regressions | CONFIRMED carried forward | nonexistent owner accepted; duplicate progress sums; link actual stays 0 after DONE/DONE; carry-over 30-(12+11)=7 |
| Relationship validation | CONFIRMED positive | hidden cross-project sprint id rejected with 400 `sprintId invalid` |
| Output validation | CONFIRMED mixed | nonexistent POST output id accepted; `javascript:` URL rejected |

Fixture cleanup: created projects/issues/KPI rows/output/sprint/member rows were removed by exact IDs; the temporary probe admin was hard-deleted after API soft-delete; the original admin password hash was restored; scratch migration databases were dropped. Secret/token files used for automation were deleted.
