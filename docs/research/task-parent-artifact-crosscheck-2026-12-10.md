# task 0.0.1 parent artifact cross-check — 2026-12-10

**Status:** DONE_WITH_CONCERNS · **Scope:** artifact/bytecode/DDL/template evidence only · **Lane:** PARENT-ONLY — both independent lanes could not be created because the organization returned `out_of_quota`; therefore **no independent lane evidence exists**. Runtime facts live in the companion runtime cross-check.

## Artifact identity and module inventory

- Download: `https://ezyplatform.com/api/v1/released-projects/task/0.0.1/download`; zip sha256 `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`, 72 entries, 1,952,857 uncompressed bytes.
- Admin module: `type=admin-plugin`, version `0.1` in metadata while the artifact/file names use `0.0.1`, package `org.youngmonkeys.task`, description `Admin for Task`, dependencies `ecommerce,ezymarketing`; jar sha256 `9b3ac8555e5075b6049b92d3540cb51072614f81a97fa227be94a626d57f5315`, 277 classes.
- Web module: `type=web-plugin`, version `0.1`, description `Provides web APIs for Task`, no dependency line observed; jar sha256 `82c27e903eb5cf6f63f18ba11b66292a8822b4498d36027e448f5eec6017e455`, 45 classes.
- SDK jar sha256 `40478a06548793c908654114b1b6fbc9ae97c75006303d0bc2a846133af8c07e`, 341 classes, byte-identical in admin and web lanes.
- Java baseline: `java.version=1.8`.

## Route and feature inventory

Direct annotation enumeration found exactly **119 admin API route handlers**, matching the older broad inventory. The counts are: KPI daily reviews 5, metrics 4, plans 5, plan items 6, progress 4, settings 1, board 3, campaigns 4, campaign templates 8, issue activity 11, issue-campaign links 5, issues 13, issue-KPI links 7, outputs 4, labels 1, projects 17, sprints 8, versions 13. All are `@Authenticated`; most are `@EzyFeature("task_management")`, KPI controllers use `kpi_management`, settings uses `settings_management`, and the generated index view uses `task`.

The web jar contains **zero controllers**. “Provides web APIs” is therefore packaging/module evidence only, not evidence of live web routes. Any normal-web HTML response is the platform shell/error surface, not a task API.

Feature granularity is coarse. Project membership rows and roles exist, but controller code does not check membership before issue, sprint, version, output, campaign or board mutations. Visibility collection in `AdminApiTaskIssueController` gathers all ACTIVE and ARCHIVED projects rather than member-filtered projects. This is artifact evidence of a missing object-authorization layer; runtime confirmation is in the companion matrix.

A cross-feature boundary exists: issue-KPI-link endpoints mutate KPI contribution `targetValue`/`actualValue` but are annotated `task_management`, not `kpi_management`. This is artifact evidence that the task feature can mutate KPI-domain accounting data.

## Migration inventory

`tables.sql` sha256 `b319c9e795e4fe7b4fb58875fab0d3e086bce908d5c44c27c9b8907a7f5214d2`. It has exactly 24 `CREATE TABLE` statements and no ALTER scripts. The live sandbox has exactly one task history row: `task / ADMIN_PLUGIN / tables.sql`.

There are **zero foreign keys**. Referential integrity is application-level. Important uniqueness gaps:

- `task_kpi_progresses` has no uniqueness: duplicate progress rows are valid database states.
- `task_sprints` has no uniqueness or partial active constraint: active-sprint exclusivity is check-then-save application logic only.
- `task_campaign_templates` and `task_campaign_template_tasks` have no uniqueness constraints.
- `task_issue_outputs` has no uniqueness and no enforceable polymorphic reference target.
- Campaign dedupe is not backed by a summary constraint; `task_issue_campaigns` only constrains `(issue_id,campaign_id)`.

Positive constraints do exist for project keys, project-local issue numbers, KPI metric codes, owner/period/start plans, plan-item metric uniqueness, members, board columns, versions, labels, issue labels/links/watchers, issue-KPI links and issue-campaign joins.

## Issue workflow, keys, rank and transactionality

The core issue insert is transactionally sound: `TaskIssueTransactionalRepository.addIssue` locks the project row with `PESSIMISTIC_WRITE`, increments `lastIssueNumber` and `lastRankOrder` by 1024, merges the project and persists the issue in one transaction. Runtime confirms `1/1024`, `2/2048` and counters `2/2048`.

The surrounding composition is not transactional. `AdminTaskIssueControllerService.addIssue` creates the issue first, then labels, fix-version links and watcher rows in separate operations. A failure after the insert can leave a partial issue composition. `moveIssue` similarly performs status update, sprint move and rank update as separate operations. These are artifact-only partial-write hazards unless a runtime failure rehearsal proves an actual partial state.

Issue delete is stronger: the transactional repository deletes version links, labels, comments, histories, watchers, outputs, KPI links, campaign links, both directions of issue links, sub-issue rows, then resets epic references in one transaction. Runtime cleanup evidence is consistent with this.

Issue status is not a constrained state machine. Any valid status may transition to any other valid status, except BACKLOG is only valid for KANBAN. DONE sets `doneAt` and defaults blank/UNRESOLVED resolution to DONE; non-DONE clears `doneAt` and forces UNRESOLVED.

## Validation boundaries confirmed by bytecode

- Relation validation is deeper than controller-only inspection suggests: `TaskIssueService.validateRelations` verifies epic existence, type EPIC, same project and not-self; parent existence, same project, not-self and not already a child; and sprint existence, same project and not CLOSED. Thus invalid sprint/epic probes correctly return 400.
- Story points reject negatives but have no upper bound; a signed-positive `Long.MAX_VALUE` fits the schema and was accepted at runtime.
- Output URLs require `^https?://\S+$` case-insensitively, so `javascript:` is rejected. However a POST output may reference any positive `outputId`; no existence, visibility, ownership or post-status validation exists in the task plugin.
- KPI owner validation checks only owner type shape (`ezy_admins`/`ezy_users`) and positive id. It does not query the subject table or verify authority over that owner.
- KPI progress rejects negative values, invalid enums and dates outside the plan. It does not deduplicate same-day/value entries.

## KPI calculation and carry-over semantics

`INCREMENT` actual values are the sum of ACTIVE progress rows; `SNAPSHOT` uses the latest row. Progress mutation and `refreshActualValue` are separate nontransactional steps. Concurrent progress writers can therefore calculate from different snapshots, and a failure between insert and refresh can leave a stale item actual. This is an artifact-only race/partial-refresh hazard.

Carry-over is not “copy actual forward”. Exact converter logic computes:

```text
remaining = targetMin + previousCarriedOver
            - (progressActual + doneIssueContribution)
if remaining > 0 and source item carryOverStatus=ENABLED and metric is INCREMENT:
    new carriedOverValue = remaining
    carriedFromItemId = source item id
    source item status becomes CARRIED
```

Done issue contribution is aggregated only for issues with status DONE **and** resolution DONE. For each link the contribution is `actualValue` when positive, otherwise `targetValue`. The issue link’s own `actualValue` is not automatically updated when the issue completes; it is a manual/override field.

Copying loops item-by-item, writes each copied item and conditionally updates source carry-over state in separate operations. Repeating the copy is sequential-idempotent because existing metric ids are skipped, but concurrent copies can race the same read snapshot. Item deletion deletes KPI links, progress rows and the item in separate operations before conditionally restoring source carry-over state.

## Campaign/template semantics

Task does **not** own marketing campaign records. It reads ezymarketing `MarketingCampaignModel` and links generated issues to that campaign. `task_campaign_templates*` are template tables, not campaign master tables.

`validateTemplateId` checks template existence/not DELETED but does not compare the template’s `campaignType` with the marketing campaign’s actual type. Runtime confirmed an EMAIL_MARKETING template can instantiate into an ADVERTISING campaign.

Instantiation loops active template tasks. Dedupe is exact case-insensitive summary equality among issues already linked to the same campaign, held in an in-memory set. It is sequential-idempotent but not concurrency-safe and can miss semantically equivalent summaries. Each issue insert, campaign-link insert, history insert and watcher insert is separate; a mid-loop failure can leave a partially instantiated campaign or an issue without its intended link/history/watchers.

Due dates use campaign START or END plus signed `offsetDays` bounded to ±3650 and date-shifted through server local date conversion. Campaign start/end merely need to be positive for instantiation.

## Content security surface

KPI/project/issue/comment content types include TEXT/MARKDOWN/HTML and HTML input is accepted. The stock admin UI generally uses `ezyadmin.escapeHtml` for titles, descriptions, comments, labels, versions, assignees and lane data; comments/descriptions are shown as escaped pre-wrapped text rather than rendered Markdown/HTML. Therefore the stock 0.0.1 admin does **not** appear to execute task HTML in the decisive detail/comment surfaces, but APIs return raw active content and any custom/downstream consumer must treat it as untrusted active markup. This is a data-trust boundary, not a proven stock-XSS claim.

## Dependency and supply-chain boundary

The admin module declares only `ecommerce,ezymarketing`; ezymarketing transitively brings ezyarticle/ezymail/ezysupport in the normal closure. Direct CFR output contains no `org.youngmonkeys.ezyrating` references in task classes, despite `ezyrating` appearing in the artifact `dependencies.xml` compile/system metadata. Treat ezyrating as a transitive/platform-environment concern of the closure, not a direct task dependency.

No third-party dependency jars are embedded in task's own `lib` directories beyond the task SDK/plugin jars. `dependencies.xml` is build/install metadata, not proof that those libraries ship inside the task zip.
