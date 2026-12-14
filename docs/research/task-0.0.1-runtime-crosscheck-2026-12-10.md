# task 0.0.1 runtime cross-check — 2026-12-10

**Status:** DONE_WITH_CONCERNS · **Lane:** PARENT-ONLY disposable-sandbox runtime matrix. Independent artifact/runtime lanes could not be created (`out_of_quota`), so **no independent lane evidence exists**. Fixtures used unique generated keys and were deleted/soft-deleted afterward.

## Runtime verdicts

| ID | Verdict | Evidence |
|---|---|---|
| anonymous auth | CONFIRMED positive | `GET /task/api/v1/projects?limit=1` and `/kpi-metrics?limit=1` without token -> 401 |
| schema | CONFIRMED | exactly 24 `task_*` tables present; one history row `task/ADMIN_PLUGIN/tables.sql` |
| project bootstrap | CONFIRMED corrected | SCRUM project creation succeeded; columns returned TODO/IN_PROGRESS/IN_REVIEW/DONE (**4**, not 5). BACKLOG exists only when applicable to KANBAN/backlog configuration. Creator became lead/member automatically when no explicit lead was supplied |
| membership authorization | CONFIRMED critical | after deleting the sole project-member row, the same admin still created an issue (200), read detail (200), changed status (204) and deleted it. Membership is not an object authorization boundary |
| issue validation | CONFIRMED mixed | bogus issue type, negative story points, nonexistent sprint and nonexistent epic all -> 400; `Long.MAX_VALUE` story points -> 200 |
| output validation | CONFIRMED mixed | POST output with arbitrary nonexistent `outputId=999999` -> 200; `javascript:alert(1)` URL -> 400; normal `https://` URL -> 200 |
| active content roundtrip | CONFIRMED boundary | HTML `<img ... onerror=...>` in issue description was accepted and returned raw by the API. Stock admin templates escape it; no stock-XSS claim |
| sprint lifecycle | CONFIRMED positive | first sprint start -> 204; second concurrent-state start -> 400 `activeSprintExists`; complete sprint -> 200 and moved unfinished issue id |
| issue keys/rank | CONFIRMED positive | two sequential issues in one project had `(issue_number,rank_order)` `(1,1024)` and `(2,2048)`; project counters became `2,2048` |
| KPI progress | CONFIRMED high | two same-day progress rows 5 and 7 both -> 200 and item `actual_value` became 12; negative -> 400; outside-plan date -> 400 |
| KPI owner existence | CONFIRMED high | plan with `ownerType=ezy_admins`, `ownerId=999999` -> 200; owner existence is not validated |
| KPI link auto-update | CONFIRMED corrected | linked issue completion -> 204, but link `actualValue` remained 0 while response `contributionValue` fell back to target 11. Link actual is manual/override, not automatic |
| KPI carry-over | CONFIRMED exact | targetMin 30, progress actual 12, done issue contribution 11 -> copied item carriedOverValue 7 and carriedFromItemId set; source item became CARRIED. Repeat copy in earlier probe -> `copiedItems:0` |
| campaign instantiation | CONFIRMED high | EMAIL_MARKETING template instantiated into ADVERTISING marketing campaign: first run created one issue; second run created none and skipped the template task by exact summary |
| settings | CONFIRMED positive | invalid defaultProjectTemplate -> 400; restoring SCRUM -> 204 |
| delete composition | CONFIRMED positive | after API cleanup, no rows remained for fixture issues in `task_issues`, outputs, comments, histories, watchers, issue_campaigns or issue_kpi_links |

## Important corrections to older corpus wording

1. “KPI actuals are manual-only” is wrong as written. Progress entries **do** refresh the plan item aggregate; issue-link `actualValue` is the part that does not auto-update on issue completion.
2. “Task campaigns are distinct work-campaign master records” is wrong. Campaign master records are ezymarketing campaigns; task owns templates and issue-campaign links.
3. “Five default columns” is template-dependent. A default SCRUM project exposed four board columns because BACKLOG is excluded unless the KANBAN/backlog configuration requires it.

## Not runtime-proven

- Concurrent campaign instantiation duplicates, concurrent KPI progress lost-update, partial failure inside nontransactional multi-step flows.
- Browser drag/drop UX and every version lifecycle edge.
- Feature-account matrix with separate admin roles. Artifact annotations show the boundary; no second privileged account matrix was created.
- Stock admin XSS execution. Templates appear escaped; raw API content remains untrusted.
