# task deep dive — 2026-12-10

**Status:** DONE_WITH_CONCERNS. Artifact sha256 `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a`. This is a parent-only deep dive because independent lanes could not be created (`out_of_quota`); **no independent lane evidence exists**. Artifact and runtime evidence agree on the decisive boundaries.

## Verdict

Task 0.0.1 is a broad, genuinely wired admin-only work-management suite: 119 authenticated admin routes, 24 plugin tables, project/issue/sprint/version machinery, KPI planning and ezymarketing-campaign task instantiation. It is much more functional than a demo. It is not yet a safe multi-team authorization or accounting-grade KPI system:

1. **Project membership is not authorization.** Runtime proved a non-member admin can still create/read/update/delete issues after the only project-member row was removed.
2. **KPI ownership is not existence/authority checked.** Runtime created a plan for nonexistent ownerId `999999`.
3. **KPI contribution values are manual and gameable unless roles are tightly controlled.** Issue completion does not update link actuals; target fallback is used in carry-over.
4. **Duplicate progress entries are accepted and summed.** There is no idempotency key or uniqueness.
5. **Campaign template type is not checked against campaign type.** Runtime instantiated an EMAIL_MARKETING template into an ADVERTISING campaign.
6. **Several important flows are multi-step and nontransactional**, so partial state/race hazards exist even though core issue insert/delete are strong.
7. **HTML/Markdown are stored raw but the stock admin escapes them as text.** Treat downstream rendering as an active-content trust boundary; do not claim stock XSS without evidence.

## Confirmed positive controls

- anonymous admin API probes -> 401;
- invalid enum/negative/nonexistent sprint/epic probes -> 400;
- `javascript:` output URL -> 400;
- sprint active exclusivity -> second start rejected `activeSprintExists`;
- sprint completion moved unfinished issues;
- issue keys/rank counters are transactional and sequential;
- issue delete cleaned related fixture rows;
- invalid settings enum rejected;
- exact KPI carry-over arithmetic worked for a positive-control fixture.

## Corrected semantic model

### Projects and membership

Project creation defaults missing lead identity to the creator, so the creator normally becomes an ADMIN member. That convenience hid the authorization question in the first probe. Deleting that member row and repeating operations produced the decisive result: membership rows are organizational/filter metadata, not object permissions.

### Issue transactionality

Core issue creation is strong: pessimistic project-row lock, per-project key counter and rank increment in one transaction. Runtime saw issue numbers/ranks `(1,1024)`, `(2,2048)`. The composition around it is weaker: labels, versions and watchers are separate post-insert writes. Move operations combine status, sprint and rank in separate operations. Do not treat drag/drop or create composition as atomic.

### KPI semantics

Progress aggregation is real, not manual-only: INCREMENT items sum ACTIVE progress rows. Two same-day rows 5 and 7 summed to actual 12. Negative and outside-plan values were rejected. The aggregate refresh is a separate nontransactional step, so concurrency/failure windows remain.

The issue-link `actualValue` is different: it did not change when the issue reached DONE/DONE. Contribution uses `actualValue` if positive, otherwise `targetValue`, but only for DONE+DONE issues. Exact carry-over runtime fixture: targetMin 30 - (progress 12 + done issue contribution 11) = carriedOverValue 7; source item became CARRIED. Sequential repeat copy skipped the metric and copied zero.

### Campaign semantics

Campaign master data is ezymarketing data. Task templates are reusable work-breakdown definitions. Dedupe is case-insensitive exact summary matching inside one campaign and is sequential-only. Each generated issue/link/history/watcher is separate, so batch instantiation is not atomic.

## Content trust boundary

Raw HTML was accepted and returned by the API. The stock templates consistently escape decisive fields and render descriptions/comments as pre-wrapped text rather than interpreting Markdown/HTML. Therefore the accurate claim is narrow: the stock admin surface appears defensive, but task data is active untrusted content for any custom UI, notification, export, email or integration consumer.

## Migration and operations

The initial migration is exactly one `tables.sql` converging 24 tables. There are no foreign keys and no ALTER chain. This makes fresh installation simple but puts all referential integrity in application code. Important uniqueness gaps: progress rows, active sprints, campaign template rows and output references. The plugin stores significant operational/performance-management data; backup/restore must include all `task_*` tables plus the ezymarketing campaign rows it references.

## Evidence files

- [task-parent-artifact-crosscheck-2026-12-10.md](task-parent-artifact-crosscheck-2026-12-10.md)
- [task-0.0.1-runtime-crosscheck-2026-12-10.md](task-0.0.1-runtime-crosscheck-2026-12-10.md)
- machine matrices beside them with the same date/name stem.
