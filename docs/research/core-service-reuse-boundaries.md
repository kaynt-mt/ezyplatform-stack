# Reuse vs reinvent: core service boundaries for plugins

EzyPlatform core ships services every plugin can call: notifications and letters, media, settings, user metadata, search indexing, mail, and batch/append facilities. This note is a **decision framework** for when a plugin should reuse one of these services versus deliberately own its own pipeline. It complements [the extension-points research](ezyplatform-deep-research.md) and the [plugin lifecycle verification recipe](../plugins/pilot-verification.md); those establish what the services are and their measured limits, this one turns that into reuse guidance.

The framing question is never "is the core service good?" but "**does its contract match what my feature actually needs?**" Reuse when it does; own your pipeline when it does not, and prefer an **adapter or mirror** over a hard fork when you need both behaviors.

A recurring pattern below: owning a pipeline is often **justified specialization**, not a code smell — provided the plugin still stores shared artifacts (media files, settings keys) in the core facility and stays a good host citizen (see [`docs/plugins/coexistence.md`](../plugins/coexistence.md)).

## How to read

For each service: what core provides, its documented limit, and a **Reuse when / Own when / Recommended pattern** verdict. Evidence citations point to existing stack docs; verify current behavior on your pinned runtime before relying on it.

## Notifications and letters (`ezy_notifications`, `ezy_letters`, `WebNotificationService`, `WebLetterService`)

- **Core provides:** synchronous write of notification and receiver rows, plus the platform-wide inbox/letters UI.
- **Documented limit:** `NotificationService.addNotification` is synchronous with **no idempotency key, dedup, retry, after-commit, or outbox guarantee**. The [pilot verification](../plugins/pilot-verification.md) confirmed repeated identical keys produce duplicate rows.
- **Reuse when:** you only need fire-and-forget user-facing notices that can tolerate rare duplicates, and you want them surfaced in the platform inbox.
- **Own when:** you need dedup, per-project/per-resource ACL filtering, snooze, digest grouping, or delivery-mode preferences — none of which core models.
- **Recommended pattern:** if you own your pipeline but still want platform-inbox presence, **mirror** selected events into core notifications behind your own idempotency layer. Do not claim retry/exactly-once from the core service itself; build and test that in the plugin. Send only to authorized recipients and deduplicate retries.

## Media (`ezy_media`, `MediaService`, `MediaControllerService`, `FileSystemManager`)

- **Core provides:** media rows, file storage, MIME classification, and a streaming/download controller service that accepts a **caller-supplied access predicate**.
- **Documented limit:** the download service intentionally does not hard-code business authorization; the core upload controller does not know your per-resource ACL. See the private-media slice in the [pilot verification](../plugins/pilot-verification.md).
- **Reuse when:** almost always **reuse storage and download** — write files through `FileSystemManager`, insert `ezy_media` rows, and delegate download to `MediaControllerService` with a predicate that checks permission on the *parent resource* (not just uploader ownership), re-evaluated per request so revocation works.
- **Own when:** the **upload path** only, when you need plugin-specific validation (content sniffing, size caps, per-resource ACL) before persisting. You can own the upload endpoint yet still store into the same core tables/folders so media stays visible to core media management.
- **Recommended pattern:** reuse storage + download, own upload validation. Verify the owner/other/anonymous/revocation matrix over HTTP.

## Settings (`ezy_settings`, `SettingService`, `MutableSettingService`, `AdminSettingService`)

- **Core provides:** read/write/encrypt/cache of platform settings.
- **Reuse when:** platform/admin-level configuration. **Reuse this.** Prefix keys with the plugin name and use the cached, encryption-aware accessors.
- **Own when:** **tenant business data** — do not store tenant/business records as system settings. A JSON blog of entity state is not a setting.
- **Recommended pattern:** core settings for configuration, your own tables for business state. Do not store secrets in `static/` or in plaintext settings.

## User metadata (`ezy_user_meta`, `UserMetaService`)

- **Core provides:** simple per-user key/value storage.
- **Documented limit:** simple K/V — no per-field versioning, no sync/clock semantics, no conflict resolution.
- **Reuse when:** modest per-user flags or opaque blobs that are last-write-wins and do not need concurrency control.
- **Own when:** you need versioned, field-level, or cross-device-synced preferences with conflict resolution (a sync clock, per-field versions). That is real behavior core does not provide; owning it is justified.
- **Recommended pattern:** prefer `ezy_user_meta` for simple cases; own a versioned store only when synchronization semantics require it, not by default.

## Search indexing (`ezy_data_indices`, `DataIndexService`)

- **Core provides:** a data-index/search facility oriented toward **published content** (posts, products) and catalog/SEO-style listing.
- **Documented limit:** designed for public content, not multi-entity, ACL-filtered, tenant-scoped search. `AdminSearchService.search(...)`'s default implementation falls back to a less-contextual overload — do not rely on it to restrict private results (see [deep research](ezyplatform-deep-research.md)).
- **Reuse when:** indexing public, published content for the platform's own search/SEO surfaces.
- **Own when:** workspace/tenant-scoped search that must enforce per-resource ACL across several entity types. Owning a scoped index or query (for example full-text over your own tables with ACL in the query) is justified; scope authorization in the query itself, including autocomplete and counts.
- **Recommended pattern:** own ACL-scoped search; optionally also publish public artifacts into the core index if a unified platform search is desired later.

## Mail (`AdminMailSender`, the `ezymail` plugin)

- **Core provides:** `AdminMailSender` on the admin lane. **Core has no general web mail sender** — internal `ezy_letters` messages are not email.
- **The `ezymail` plugin provides:** templated mail, drafts, and delivery tracking, but it is a separate plugin that may or may not be installed, and may be present only transitively (for example via `ezylogin`).
- **Reuse when:** outbound mail. Do not configure your own SMTP; route through the platform/admin mail pipeline.
- **Own when:** queuing semantics core lacks — digests, per-event suppression, unsubscribe tokens, retry/backoff. Own the *queue/schedule* layer, not the SMTP transport.
- **Recommended pattern:** depend on the platform mail sender behind an explicit, opt-in transport switch rather than **auto-detecting** `ezymail` internals. ezymail is often a transitive presence, not a declared contract; binding to its event handlers or delivery manager is fragile across versions. If you need ezymail's templates/tracking, make it a separate, optional adapter — never a hard requirement. Test with simulated SMTP, and deduplicate sends.

## Batch jobs and scheduling (`AdminDataAppender`)

- **Core provides:** `AdminDataAppender` batching, checkpoints, and enable/disable/reload controls — suited to backfills and projections.
- **Documented limit:** it is a batch/checkpoint facility, **not** a distributed cron. Verify idempotency and single-worker execution before using it for anything correctness-critical. Cron timing uses five-or-six-field syntax with Sunday as 0, not Quartz specials; account for time zones and DST.
- **Reuse when:** bounded backfills/projections where idempotency is proven.
- **Own when:** you need recurring, distributed, leader-elected scheduling of many independent jobs. A lease-based scheduler in your own tables is justified in that case.
- **Recommended pattern:** reuse the appender for backfills; own scheduling only when you truly need distributed cron semantics, and prove single-worker execution.

## Internal events (`AdminEventHandlerManager`, `WebEventHandlerManager`)

- **Core provides:** in-process event dispatch with handler priority; an event returning a result may stop at the first non-null handler.
- **Documented limit:** this is internal dispatch, **not** a broker or durable queue.
- **Recommended pattern:** use for lightweight in-process extension. Keep the durable audit log / outbox in your own plugin tables — never rely on the event bus for durability.

## Transactions (cross-cutting)

- Regardless of which services you reuse, do not treat `@EzyTransactional` on an ordinary service method as proof of rollback. The [pilot verification](../plugins/pilot-verification.md) showed it did not roll back. For rollback-critical writes use a concrete `EzyJpaRepository`, one `EntityManager` from `databaseContext`, and explicit `EntityTransaction` commit/rollback — and test both paths.

## Summary table

| Core service | Default posture | Own your pipeline when you need |
|---|---|---|
| Notifications/letters | Mirror for platform inbox; own if rich semantics | dedup, ACL filter, snooze, digest |
| Media | **Reuse** storage + download; own upload validation | content sniffing, size caps, per-resource ACL |
| Settings | **Reuse** (prefixed keys) | never for tenant business data |
| User meta | Reuse for simple K/V | versioning, sync clock, conflict resolution |
| Search index | Reuse for public content | ACL-scoped multi-entity search |
| Mail | Reuse transport (opt-in); own queue | digest, suppression, unsubscribe, retry |
| Batch/append | Reuse for backfills | distributed, leader-elected cron |
| Internal events | Reuse for in-process extension | durability (use your own outbox) |

## Scope and confidence

This is a decision framework distilled from the stack's existing documented evidence, not a new test report. Services and limits are as documented in the cited files for the pinned runtime; verify current signatures and behavior against your target version before relying on them. Recommendations are **guidance**, not mandates — the correct boundary depends on what a specific feature actually requires.
