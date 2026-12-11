# Lane A artifact/migration/security cross-check — ezyarticle 1.5.8/1.5.9

**Status:** DONE — artifact-only cross-check completed; no production contact, no PR, no corpus modification.  
**Generated:** 2026-12-10T18:51:09Z UTC  
**Scope:** official marketplace `ezyarticle` 1.5.8 and 1.5.9 for platformVersion 1.6.3, platform/framework bytecode bundled with 1.6.3, bundled jsoup/Thymeleaf bytecode, and direct ecommerce 1.6.2 `javap` evidence for cross-plugin contracts. Runtime reachability/exploitation remains owned by the runtime lane.

Selected machine-readable evidence is archived beside this report in [`ezyarticle-laneA-artifact-evidence-2026-12-10/`](ezyarticle-laneA-artifact-evidence-2026-12-10/) and the full claim matrix in [`ezyarticle-laneA-artifact-matrix-2026-12-10.json`](ezyarticle-laneA-artifact-matrix-2026-12-10.json).

## Executive corrections the parent must not miss

1. **Registration correction:** core `@Controller` scanning directly registers only five ezyarticle web API routes plus `GET /comments/{id}/preview`. Most ezyarticle web `@Api` classes are `@Api`-only `IRequestController` classes and require an external subtype-scan/activation path; 16 view controllers are unannotated reusable bases requiring theme/plugin subclasses. Do not treat all 49 web artifact declarations as intrinsically live. (ART-004)
2. **Management-preview correction:** comment/page/post preview controllers are `ManagementController` routes. Classify exposure as management-port/proxy-exposure, not ordinary public web exposure absent runtime proof. (ART-016, ART-017, REF-004)
3. **Question correction:** passworded QUESTION detail response leakage is artifact-refuted. The real concern is ordering: content/answers/replies are decorated before password validation, so executable content can run server-side before denial. (ART-021, REF-001)
4. **Personalization correction:** stale invisible personalized rows do **not** directly leak title/summary/content on the evidenced path; they are re-filtered. The correct impacts are persistent guest-row growth, conditional header-spoof abuse, and feed starvation/short pages. (ART-035..ART-038, REF-002)
5. **Authentication-route correction:** `/api/v1/posts/{id}/authenticate` is correctly wired. Retract that mismatch. Keep the extract-url duplicate-root/subtype-scan caveat instead. (REF-003, ART-019)
6. **1.5.9 correction:** 1.5.9 is not a security/migration patch. Exact nested artifact diff plus direct `javap` shows only Maven metadata and two sdk classes adding `summary` to `fetch_post_by_id`. (ART-002, REF-005)
7. **Custom-link correction:** artifact proves a menu-management stored-XSS precondition chain (`javascript:` accepted and extracted verbatim), not confirmed exploitation; the sink is theme-dependent. (ART-030, ART-031)
8. **Comment-chain calibration:** runtime confirmation does not make the chain default-exploitable. Preconditions are comments enabled, post comments open, auth/anonymous configuration, external subtype-scan route activation, and ACCEPTED/default status for same-request execution. (ART-012, ART-013)
9. **Title-index correction:** the default-on indexer amplifies title exposure, but it is not the root cause; direct admin title-search queries are independently unscoped. (ART-028, ART-029)
10. **Admin effective URI correction:** admin controller paths in inventories are module-relative; the admin decorator prepends `/ezyarticle`. Web has no equivalent module URI decorator in the examined platform artifact. (ART-003)

## Artifact identity and version diff

- 1.5.8: sha256 `996b14caf2a3b651887094e467d0b53897ec2be0415c3f80883b188bcc45660b`, size 8,535,787 — independently matched.
- 1.5.9: sha256 `cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a`, size 8,536,450 — independently matched.
- Nested jars: admin/web/socket plugin jars differ only in Maven/version metadata; sdk jar differs in Maven metadata plus exactly `GetPostByIdEventHandler` and `GetPostByIdEventSchemaFetcher`.
- Direct `javap` version diff: 1.5.9 adds `summary`/`PostModel.getSummary` to the `fetch_post_by_id` result/schema. No other functional class delta was found.

## Route inventory and activation boundary

Static artifact declarations after duplicate cleanup: **217 entries / 216 globally unique method+URI pairs**.

| lane | surface | entries | unique method+URI | activation breakdown |
|---|---:|---:|---:|---|
| admin | api | 134 | 134 | all direct platform controller scan; effective prefix `/ezyarticle` |
| admin | view | 34 | 34 | all direct platform controller scan; effective prefix `/ezyarticle` |
| web | api | 29 | 29 | 5 direct; 24 external subtype-scan/activation dependent |
| web | view | 20 | 20 | 1 direct management preview; 3 subtype-scan dependent; 16 theme/plugin-subclass bases |
| socket | — | 0 | 0 | no routes; `allowRequest=false` |

Direct web-scan routes are: `POST /api/v1/convert-content`, two Editor.js conversion endpoints, `GET /api/v1/i18n-messages`, `POST /api/v1/posts/{id}/authenticate`, and management `GET /comments/{id}/preview`. Dynamic page URI patterns from post meta are additional runtime data-driven GET routes and are excluded from static totals.

## Highest-priority corroborated security boundaries

- **convert-content:** direct route, no auth/feature metadata, caller-controlled `contentType/content/parameters` enter `translate_templated_content`. JAVASCRIPT reaches Rhino with `beanContext`, `getBean`, and `properties`; THYMELEAF reaches a `StringTemplateResolver` engine. This artifact chain independently corroborates runtime confirmation, subject to deployment-level downstream filters. (ART-005..ART-008)
- **ezyfunctions:** convert-content does not automatically inject `ezyfunctions`; standalone THYMELEAF pages do. `ezy_function_get_post_by_id` and default `get_post_by_slug` bypass status/password internally when reached through template/server-event contexts. (ART-009..ART-011)
- **comments:** `contentType` is unvalidated, stored, and synchronously decorated in accepted-comment responses. Update forces owned non-trash comments to ACCEPTED; creation cap is `>` rather than `>=` (max+1). Anonymous `authorEmail` can link a comment to an existing user without verification. (ART-012..ART-015)
- **extract-url:** initial URL is validated, but jsoup redirect following recursively re-executes redirect targets without revalidation/same-origin/downgrade checks. Artifact confirms conditional SSRF mechanism, not runtime exploitation by itself. Web route shape is `/api/v1/ezyarticle/api/v1/editorjs/extract-url` and subtype-scan dependent; admin route is separate. (ART-018, ART-019)
- **Editor.js:** two direct unauthenticated conversion endpoints; converter emits raw blocks and concatenated HTML without sanitization. Exploit requires a browser/template sink. (ART-020)
- **pre-denial execution:** questions/blog/news/notification paths decorate before controller-level password validation. Direct question response leakage remains refuted artifactually. (ART-021, ART-022)
- **post metadata:** public metadata endpoint validates existence but not status/password; non-owner reads are limited to the configured allowlist. (ART-024)

## Ownership-validation matrix — decisive gaps

All rows require an authenticated admin with `post_management` and become effective under `/ezyarticle`. `allow-access-all-posts=false` is the meaningful contrast configuration.

| method+module-relative URI | validation | artifact impact |
|---|---|---|
| `POST /posts/{postId}/create-product` | existence only; no owner check | cross-author/confidential draft copy into ecommerce product workflow |
| `GET/PUT/DELETE /posts/{postId}/medias...` | no owner check | cross-author media association read/replace/add/remove |
| `POST /posts/{id}/schedule` | existence only; no owner check | cross-author schedule create/update |
| `DELETE /posts/{id}/schedule` | no owner check | cross-author schedule deletion |
| `DELETE /post-meta?ids=...` | no owner check | bulk deletion of arbitrary post metadata |
| `POST /posts/{postId}/user-authors/{userId}/add` | no owner check | co-author metadata tampering |
| `DELETE /post-user-author-meta/{id}` | no owner check | co-author metadata removal |
| `GET /posts/{postId}/web-uri` and `/post-by-slug/{slug}/web-uri` | existence/slug only | draft/private slug/type-derived URI disclosure |
| `GET /post-schedules` | no author scoping added | cross-admin schedule metadata enumeration |

Positive contrast: update/delete/publish/unpublish/trash/duplicate/details/single-meta/user-author-list flows call `validateAdminPostId(s)` unless access-all is granted. Services for the gap rows do not visibly compensate. Full machine-readable matrix: `ownership-validation-matrix.json`.

## Cross-plugin system-event contracts

- `fetch_post_by_id` returns `id,title,summary,content,contentType,type,status`; it does **not** return `existed`. `check_post_exists_by_id` is the separate event returning `existed`.
- ecommerce 1.6.2 invokes `fetch_post_by_id` then reads `existed`; therefore the existence check is false for existing posts. Advanced edit can unnecessarily invoke `ezyarticle_save_post`; because the post exists it updates rather than duplicates, risking overwrite of independently edited title/description.
- ezyarticle `ezyarticle_save_post` reads/documents misspelled `byAminId`; ecommerce sends correct `byAdminId`. Attribution therefore drops to admin 0 unless compensated elsewhere.
- The save handler directly casts/unboxes raw map values; missing/type-mismatched numeric values can throw, while `AbstractEventHandler` catches/logs and returns null, making integration failure easy to miss.

These are direct artifact-decisive mismatches, independent of runtime. See `event-contract-analysis.json`.

## Migration and appender implications

- 43 SQL scripts; 14 final tables; 39 alter fragments; no cross-plugin ALTER targets; no observed FK constraints.
- Runner ordering and error behavior are the critical hazard: non-alter scripts run before alter scripts, fragments split on semicolons, exceptions in files containing `alter` are logged/swallowed, and migration history is still recorded.
- Fresh installs create final schema then still execute every alter fragment. Static comparison counted 41 duplicate add-column, 56 duplicate add-index, and 35 modify-existing overlaps.
- High-confidence drift: possible term-index drops without restoration; `parent_id`/`display_order` type regressions from ordering; `post_meta` key length 256 final vs 255 alter; schedule primary-key reshaping plus `AUTO_INCREMENT = 1` risk.
- Appenders: 16 concrete appenders. Default-on: shared personalized feed refill, post link, post title index, tagged system-data index, term index. Default-off by inheritance: guest cleanup, invisible cleanup, generalized feed refill, comment link, post admin-author link, post author index, post user author, children count, schedule status, shorted content, term published count. Scheduler is one continuous `data-operation` thread targeting a 1500 ms cycle.

## Personalization internals

- First anonymous personalized-feed hit can insert a persistent row; guest id is a truncated positive SHA-256-derived value of `IP|User-Agent`, not raw IP.
- Core client-IP resolution trusts forwarding headers when proxy mode is enabled, without visible trusted-proxy validation. Thus conditional row minting/victim pseudonymous targeting depends on deployed proxy/header behavior.
- NEW rows are marked SEEN before invisible/password filtering; invisible rows consume slots and starve/shorten pages. Direct content privacy leakage is refuted on this path.

## Menus, media, deletion, socket, and positive controls

- Custom-link validation is syntax-only and `CUSTOMIZE` extraction returns stored URI verbatim. This is a menu-management stored-XSS precondition chain; final sink is theme-dependent.
- Core media serving checks public status/owner at the media endpoint, but ezyarticle post-media linking has the cross-author gaps above.
- Post deletion is hard delete plus a DELETED history tombstone; post meta is removed, while several dependent/history rows persist. Post history retains content/password. Comments are hard-deleted.
- Socket plugin is negative evidence: empty config, `allowRequest=false`, zero routes.
- Positive controls: ordinary public post list/detail paths do enforce searchable types/visible statuses; password tokens use generated encrypted secret, HMAC-SHA256, expiry, constant-time comparison, and current-password binding.

## Explicit insufficient-evidence rows

ART-031 (INSUFFICIENT_EVIDENCE), ART-053 (INSUFFICIENT_EVIDENCE), ART-054 (INSUFFICIENT_EVIDENCE). Principal unresolved items: exact Thymeleaf object-construction/static gadget impact; custom-link sink in the active theme; downstream ezymail/ezymarketing/ezysupport reverse dependencies; Q&A user-creation reachability outside ezyarticle; DNS rebinding/TOCTOU; deployment interceptor/proxy behavior.

## Evidence package layout

- `claim-matrix.json` — 60 machine-readable claims using the requested labels.
- `route-inventory.json/.csv`, `route-counts.json` — normalized route declarations and activation paths.
- `ownership-validation-matrix.json/.csv` — cross-author ownership gap matrix.
- `event-contract-analysis.json` — ecommerce/ezyarticle event mismatch evidence summary.
- `migration-summary.json`, `sql-inventory*`, `sql-alter-vs-final.json`, `sql-full/` — migration/schema evidence.
- `appenders-inventory.json`, `appenders-summary.json` — appender defaults/scheduler implications.
- `artifact-diff*.json`, zip listings, metadata diffs, `javap-version-diff/` — exact artifact/version comparison.
- `javap-critical/` — direct decisive bytecode dumps plus `SHA256SUMS.txt`.
- `source-excerpts/` — readable CFR excerpts supporting the matrix; decisive claims cite `javap` where required.
