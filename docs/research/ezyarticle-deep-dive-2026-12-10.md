# Ezyarticle 1.5.9 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: INTEGRATED — independent artifact cross-check and bounded isolated-runtime lane reconciled
Scope: free `ezyarticle` plugin 1.5.9, compared with 1.5.8, on EzyPlatform core 1.6.3. Runtime results involving normal HTML rendering used the disposable cockpit combination core 1.6.3 + ezyarticle 1.5.9 + freestyle 0.3.0 because ezyarticle is theme-coupled. This is engineering evidence review, not legal, privacy-certification or secure-deployment advice.

## 1. Executive verdict

Ezyarticle is the platform's content operating system: posts, pages, taxonomy, menus, comments, fragments, personalization, scheduling, versioning and server-side template conversion. It is also the most security-sensitive content dependency in the free stack because Ezymail, Ezymarketing, ecommerce product descriptions, themes and system-event integrations reuse its rendering and post contracts.

The highest-confidence integrated findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Anonymous `POST /api/v1/convert-content` executes caller-controlled `contentType=JAVASCRIPT` server-side. Runtime benign arithmetic `40+2` returned `42`; unknown/HTML/TEXT/`MOZILLA_RHINO_JAVASCRIPT` controls did not execute. Only arithmetic was tested, but the input is executable JavaScript source and upstream core `JavascriptService` exposes application objects by design. | runtime-confirmed + upstream-source |
| Critical/high | Anonymous `POST /api/v1/convert-content` renders caller-controlled `contentType=THYMELEAF` server-side. Runtime arithmetic probes returned `42`/`<p>42</p>`. Broader class/bean/network/file access was intentionally not tested in this lane. | runtime-confirmed |
| Critical when comments are enabled | User-created comments can choose `contentType=JAVASCRIPT` or `THYMELEAF`; the raw source persists but decorated add/list responses contain server-side output. Runtime anonymous comments with arithmetic source produced `43` and `<p>43</p>`. Defaults reduce exposure: comments are disabled and authentication is required until an operator enables them. | runtime-confirmed conditional defect |
| High | Published post/page content is trusted-author executable/renderable content, not sanitized rich text. `JAVASCRIPT` and `THYMELEAF` post/page content execute or render server-side; raw HTML script/event content executes in browser. This is a permission/trust-boundary failure if non-owner or low-trust content authors receive publishing permission. | runtime-confirmed trust boundary |
| High | Authenticated admin extract-url validates direct local/private URLs but follows a redirect to loopback without revalidating the redirect target. A local public-range HTTPS mock redirected to `127.0.0.1` and the response contained only the private canary metadata. The correct route is admin-only in the cockpit; no anonymous web exposure was found. | runtime-confirmed local redirect bypass |
| High | Cross-admin title search exposes another admin's unique DRAFT title/slug/id. A disposable non-owner `devops` admin received the owner-only draft fixture in `/ezyarticle/api/v1/posts/search-by-keyword-in-title`; artifact repository queries have no ownership/status predicate. | runtime-confirmed + artifact-confirmed |
| High | Anonymous `authorEmail` matching an existing user links the comment to that user without authentication. Runtime DB showed `author_user_id=1` while public JSON exposed the fixture user's UUID/display name. This is conditional on anonymous commenting being enabled. | runtime-confirmed conditional privacy defect |
| High | Several post-management mutation routes lack the per-post ownership validation used by sibling routes. Artifact-confirmed examples include post media replace/add/remove, schedule create/delete, bulk post-meta delete, user-author add/remove, related-post metadata writes, and create-product. Runtime cross-author mutation remained untested; treat as artifact-only until separately verified. | artifact-confirmed authorization boundary |
| High | Blog/news/notification/question detail controllers decorate/fetch content before password validation. Direct response exposure is not proven and question direct exposure is artifact-refuted because validation exists later, but server-side `JAVASCRIPT`/`THYMELEAF` content can execute before access denial. | artifact-confirmed ordering hazard |
| High | Admin post validation is thin and non-atomic in places. Runtime persisted bogus type/status/contentType values verbatim, invalid parent ids, extreme priorities and 100,000-character content; an overlong-slug probe produced a partial row with NULL slug after HTTP 500. | runtime-confirmed validation/data-integrity defect |
| Medium/high | Stored XSS preconditions exist beyond posts. Raw HTML event/script post/page browser execution is runtime-confirmed; management comment preview executed a benign `img/onerror` comment for an authenticated admin. Literal script tags are escaped in comments, but HTML validation is structural, not sanitization. | runtime-confirmed stored-XSS boundary |
| Medium/high | Menu/custom-link creation accepts and persists a `javascript:` URL because validation is URI-syntax-only. Rendering execution was not proven in the cockpit, so this is a stored-XSS precondition chain, not a confirmed browser exploit. | runtime-confirmed persistence + artifact sink |
| Medium | Comment maximum check uses `>` rather than `>=`; with max=1 runtime accepted two comments and rejected the third. | runtime-confirmed |
| Medium | Authenticated ordinary-user comment update/content paths returned 500 `NullPointerException` even for negative controls in the cockpit. This blocked runtime proof of the artifact-suggested comment-update self-acceptance bypass and is itself an operational defect. | runtime-confirmed operational defect; bypass inconclusive |
| Medium | Migration converges to 14 plugin-owned tables and 43 plugin migration-history rows, but only after extensive tolerated SQL noise: duplicate columns/indexes, missing drop targets and unknown legacy columns. Fatal-vs-tolerated migration failure is hard to distinguish operationally. | runtime-confirmed migration-quality defect |
| Medium | Shared personalized-feed rebuild is default-on and nontransactional delete-then-refill; direct invisible-post privacy leakage is artifact-refuted because web fetchers re-filter visibility/password, but empty/partial feed windows and feed-quality degradation remain. | artifact-confirmed operational hazard |
| Medium | Personalized guest identity is unsalted truncated SHA256 of client IP plus user agent. Runtime feed routes were absent in this cockpit, so spoof/write amplification was not proven; artifact chain is conditional on route/bean availability and reverse-proxy client-IP semantics. | artifact-only conditional |
| Medium | Public media content protection behaved correctly in the cockpit for fixture private content, but `/api/v1/media/{name}/contains` is an exact-name existence oracle for private media and `/api/v1/account/media/{name}` produced 500 NPE unauthenticated. | runtime-confirmed boundary defects |
| Medium | System-event integration is fragile: `ezyarticle_save_post` requires misspelled `byAminId` while ecommerce sends correct `byAdminId`; ecommerce existence checks call `fetch_post_by_id` but read `existed`, which only `check_post_exists_by_id` returns. Attribution becomes 0 and existing posts look nonexistent in that contract. | artifact-confirmed cross-plugin contract mismatch |
| Medium | `ecommerce_create_product` absence/failure collapses to `CreatedIdResponse(0)` through null event results; invalid ezyarticle statuses can pass verbatim into ecommerce product creation. | artifact-confirmed integration defect |
| Medium | Post scheduling is operationally inert by default because the schedule appender does not override core `defaultStarted=false`; when enabled it batches up to 300 and saves post statuses before marking schedules processed with no visible transaction. | artifact-confirmed operational trap |
| Medium | Hard-delete-from-trash validates ownership but does not enforce current `TRASH`; any owned post ids can be hard-deleted. Deletion is nontransactional and leaves several associations orphaned. | artifact-confirmed destructive-operation defect |
| Positive | Important positive controls also hold: unauthenticated admin APIs reject invalid/missing tokens; public lists/details hide draft/password fixtures; correct password authentication uses `/api/v1/posts/{id}/authenticate`; preview routes are management-port/login-separated rather than anonymous public routes; Template Explorer traversal probes were rejected; private media content was not publicly downloadable. | runtime positive controls |

## 2. Release delta 1.5.8 → 1.5.9

Artifact hashes:

| Version | SHA256 | Size |
|---|---|---:|
| 1.5.8 | `996b14caf2a3b651887094e467d0b53897ec2be0415c3f80883b188bcc45660b` | 8,535,787 |
| 1.5.9 | `cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a` | 8,536,450 |

Direct recursive comparison found a deliberately narrow class delta. `ezyarticle-sdk` changed only `GetPostByIdEventHandler` and `GetPostByIdEventSchemaFetcher`; admin/web/socket plugin jars had no changed classes. No SQL, static resource or template diff was observed. The handler/schema now includes `summary` in the `fetch_post_by_id` result so integrations can retrieve title, summary and content together.

Therefore 1.5.9 is best described as **a narrow system-event schema enrichment**, not a security hardening, migration, rendering or reliability release. The severe rendering/comment/authorization findings below are inherited boundaries exposed by deeper analysis, not regressions introduced by 1.5.9.

## 2.1 Route registration and activation boundary

The independent artifact lane adds an important reachability correction: do not treat every web artifact declaration as intrinsically live. Core `@Controller` scanning directly registers only five web API methods plus management `GET /comments/{id}/preview`: `POST /api/v1/convert-content`, the direct Editor.js conversion endpoints, `GET /api/v1/i18n-messages` and `POST /api/v1/posts/{id}/authenticate`. Most other web API classes are `@Api`-only `IRequestController` implementations and require an external subtype-scan/activation path; many view controllers are reusable bases requiring theme/plugin subclasses. Dynamic page URI patterns are additional runtime data-driven GET routes.

This does **not** weaken the runtime-confirmed critical findings: the cockpit did activate the relevant conversion, comment, post/page and title-search paths. It does mean exact exploitability of other web routes is deployment/theme/activation-dependent, and artifact route inventories must distinguish direct scan, subtype-scan and theme-subclass paths.

The artifact web extract-url route shape is also different from the admin route: artifact concatenation implies `/api/v1/ezyarticle/api/v1/editorjs/extract-url` for the web controller and it is subtype-scan dependent. The runtime-confirmed extract-url evidence in this report is the separate authenticated admin route `/ezyarticle/api/v1/editorjs/extract-url`, not an anonymous web route.

## 3. Corrections to the older ezyarticle corpus baseline

The older 1.5.8 plugin document remains useful for route inventory, theme coupling and entity shape, but several statements are superseded:

1. **`convert-content` is not merely a safe templating endpoint.** Exact `contentType` dispatch matters. Unknown/HTML/TEXT-like controls fall back to substitution, but exact `JAVASCRIPT` executes through core Rhino and exact `THYMELEAF` renders server-side. The older “template/parameter-substitution engine” wording is dangerously incomplete.
2. **The socket plugin is not evidence of realtime client access.** The 1.5.9 socket jar contains only entry-loader classes, its `config` is empty and `allowRequest()` returns false. Internal event handlers may exist through shared sdk packaging, but no direct socket-client request surface is proven.
3. **Preview routes are not ordinary anonymous web routes.** Post/page/comment preview controllers implement ezyhttp `ManagementController`; normal-web exposure depends on management-port/proxy configuration. Runtime unauthenticated preview redirected to SSO/login.
4. **The authenticate route is consistent.** `/api/v1/posts/{id}/authenticate` is live; `/posts/{id}/authenticate` without the prefix is 404. There is no route-wiring mismatch.
5. **Q&A is infrastructure, not a verified free turnkey subsystem.** Runtime question routes were absent/unreachable in the freestyle cockpit. Artifact control flow validates question password after decoration, so direct passworded-question response exposure is artifact-refuted; ordering-only pre-denial execution remains the concern.
6. **Personalized stale rows do not directly leak private posts.** Web fetchers re-filter visible statuses and blank passwords before response decoration. The correct concern is feed quality/starvation and operational rebuild behavior, not direct privacy exposure.
7. **Slug and table migration duplicate risk is narrower than first feared.** Because `alter_post_add_slug` introduces the nullable slug column, normal upgraded rows are NULL rather than duplicate non-null slugs; prior composite primary keys also constrained the tables later replaced by surrogate keys. Dirty/manual legacy data and partial migration states remain risks, but ordinary upgrades should not be described as inherently duplicate-key failures.

## 4. Runtime cockpit, positive controls and migration reality

The isolated runtime cockpit used disposable Docker resources only. Artifact hash matched the parent-observed marketplace zip exactly. No production system, real secret, real PII, external SSRF target, destructive host payload or credential material was used.

Positive controls established before defect claims:

- unauthenticated admin API returned 401 and valid admin token succeeded;
- ordinary published HTML post/page rendered in normal web/API controls;
- CRUD/list/detail controls succeeded and fixture deletion moved the fixture row to `TRASH`;
- draft/archived details returned 404/not found and public lists did not include draft/password fixtures;
- password authentication wrong-password control returned 400, correct password returned 204 and the `/api/v1` route shape was exact;
- unauthenticated management preview redirected to SSO/login while admin-cookie preview rendered fixtures;
- `MOZILLA_RHINO_JAVASCRIPT` remained literal in every tested conversion/comment/post path, so exact content-type dispatch was controlled.

Fresh install converged to exactly 14 plugin-owned tables: `ezyarticle_comments`, `ezyarticle_menu_items`, `ezyarticle_menus`, `ezyarticle_personalized_contents`, `ezyarticle_personalized_feeds`, `ezyarticle_post_histories`, `ezyarticle_post_medias`, `ezyarticle_post_meta`, `ezyarticle_post_schedules`, `ezyarticle_post_terms`, `ezyarticle_posts`, `ezyarticle_posts_i18n`, `ezyarticle_term_medias`, `ezyarticle_terms`. Runtime observed 43 ezyarticle rows in `ezy_run_script_histories`.

Unique constraints include post slug, `(post_id,language)` for i18n, term name/slug scoped by type, post/term join pairs, media feature triples and personalized feed/content polymorphic keys. No plugin-table foreign keys were observed.

The migration cost is operational noise. First boot tolerated duplicate `content_type`, `summary`, `parent_id`, `id`, `display_order`; duplicate key names; missing drop targets; and unknown legacy columns. Final convergence is good, but an operator cannot easily distinguish expected noise from a real failed migration. The 43 scripts run lexically, with many `alter_*` files before final create scripts, so fresh-install convergence depends on the core migration runner's tolerance of failed statements.

## 5. Server-side rendering and scripting boundary

The exact web conversion chain is:

```text
POST /api/v1/convert-content (no auth on normal web)
  -> EzyArticleTemplateTranslator
  -> translate_templated_content system event
  -> exact contentType decorator chain
  -> JavascriptPostDecorator / Thymeleaf decorator / EditorJS decorator
  -> core JavascriptService or server-side Thymeleaf View rendering
```

`WebConverterContentRequest` has no plugin-level size limit, vocabulary validation or authentication requirement. Unknown/blank content types fall back to flat `${var}`/`{{var}}` substitution. Exact-case registration matters: `JAVASCRIPT`, `THYMELEAF` and `EDITOR_JS_JSON` have decorators; `MOZILLA_RHINO_JAVASCRIPT` does not.

Runtime matrix:

| Input/control | Runtime result |
|---|---|
| HTML substitution control | 200 `Hello LaneC`, no execution |
| unknown/bogus type | 200 substitution only |
| TEXT/omitted/markdown-like controls | non-executing substitution/text |
| exact `JAVASCRIPT` arithmetic | 200 `42` |
| exact `THYMELEAF` arithmetic | 200 `42` or `<p>42</p>` |
| exact `MOZILLA_RHINO_JAVASCRIPT` arithmetic | literal `40+2`, no execution |

Upstream core `JavascriptService` initializes standard Rhino objects and exposes `beanContext`, `getBean`, `properties`, logger and all parameters; its own documentation warns not to pass user-controlled JavaScript because application internals can be accessed. This lane did not attempt file, network, bean, process, credential or secret access. It does not need to: the confirmed fact that attacker-supplied JavaScript source executes server-side already makes the endpoint a critical exposure. The exact blast radius depends on deployment hardening and core Rhino behavior.

Published post/page rendering uses the same decorator boundary. Runtime post/page matrix showed static HTML/TEXT controls unchanged, exact `JAVASCRIPT` arithmetic output in API detail and normal HTML, exact `THYMELEAF` arithmetic rendered, and Rhino-labelled/bogus/omitted controls non-executing. A published page with `contentType=JAVASCRIPT` also executed in normal page rendering. `AdminShortedPostContentAppender` artifact analysis additionally shows background short-content indexing decorates content in the admin lane, so server-side content execution is not limited to browser requests.

`ezyfunctions` was not available in the runtime `convert-content` context; artifact-style `get_post_by_id` probes remained template source and exposed no fixture content. This is a positive control for that endpoint context only. It does not resolve direct system-event or trusted-template ezyfunction misuse.

## 6. Browser XSS and content trust boundary

Raw HTML post/page fixtures containing benign script or `img/onerror` markers executed in browser runtime. Comments escape literal `<script>` tags but not the rest of active HTML. `Htmls.validateHtmlContent` checks balanced tags/attribute quoting; it is not an XSS sanitizer. `escapeScriptTag` handles only literal script-tag text.

The correct interpretation is not “all HTML is unexpectedly executable” — a CMS may intentionally support embeds — but that permission granularity does not match the risk. The same broad `post_management` capability controls authoring, publishing, conversion, metadata, media and cross-plugin product creation. There is no separate “safe rich-text author” role that prevents active HTML/server-side template types. Treat post/page/template editing as trusted-code-adjacent and do not assign it to ordinary content moderators without compensating process controls.

EditorJS is not a sanitizer either. Artifact conversion concatenates block text, URLs, attributes and block type values into HTML with little/no escaping, includes raw HTML pass-through blocks, and applies flat substitution. LinkTool validation uses syntax-only URL validation in some paths, so dangerous schemes can persist unless downstream browser/theme behavior blocks them.

## 7. Comments: execution, impersonation, moderation and operational defects

Default controls are important: runtime confirmed comments disabled by default (`postComment:notAllowed`) and authentication required by default (`postComment:mustAuthenticate`). The severe anonymous results below required deliberate disposable-cockpit settings: comments enabled and anonymous comments allowed.

When enabled, `SaveCommentRequest` and conversion preserve caller-controlled `contentType`; validation checks comment type/status/content length/structural HTML but not contentType. Runtime anonymous matrix:

| contentType | DB persisted source | Decorated public response |
|---|---|---|
| HTML | raw HTML canary | same raw HTML string |
| TEXT | arithmetic text | literal arithmetic text |
| `JAVASCRIPT` | `40+3` | `43` |
| `THYMELEAF` | `<p th:text=...>` source | `<p>43</p>` |
| `MOZILLA_RHINO_JAVASCRIPT` | `40+3` | literal `40+3` |
| bogus/omitted | unchanged/defaulted HTML | unchanged |

The execution happened in the add-response decoration path and later list decoration. Because anonymous users controlled both content and contentType in the enabled-comment configuration, this is a direct server-side execution boundary, not merely stored browser XSS.

Identity linking is separately confirmed. `ApiCommentController` resolves anonymous `authorEmail` through `userService.getUserIdByEmail`; when a user exists it clears guest author fields and stores that user id. Runtime comment id8 had `author_user_id=1`, NULL guest name/email, and public JSON exposed the fixture user UUID/display name. There is no verification challenge. An anonymous commenter can therefore attach comments to another user's identity when anonymous commenting is enabled.

Moderation lifecycle remains only partially resolved. Artifact strongly suggests update calls `updateCommentContentAndStatus(..., ACCEPTED)` unconditionally after ownership/content/password validation, so an owned non-accepted comment could become accepted merely by update if an operator removes `ACCEPTED` from creation statuses while allowing other user statuses. Runtime could not confirm it because ordinary-user update/content endpoints returned 500 `NullPointerException` before controller logic, including negative controls. Do not claim the bypass as runtime-confirmed. Do treat the endpoint 500 as a confirmed operational defect.

Runtime confirmed two smaller comment issues:

- max-per-post enforcement is off by one: max=1 accepted two comments and rejected the third;
- management preview rendered a benign quoted `img/onerror` comment unescaped for an authenticated admin. Unauthenticated preview redirected to login and pending/rejected/trash comments were absent from public accepted lists.

## 8. Passwords, visibility and pre-denial execution

Post password storage uses the platform password hash; access tokens are signed `v1.postId.expiry.signature` values using HMAC-SHA256 with the post password hash in the signed input, so changing the post password invalidates old tokens. The cookie is HttpOnly, path `/`, max-age seven days; Secure/SameSite attributes were not visible in artifact analysis. No plugin-level rate limit was found.

Public visibility controls mostly behaved correctly in runtime: draft/archived/password fixtures did not appear in public lists/details and wrong-password authentication failed. However artifact routing shows a consistent ordering hazard in type-specific controllers: blog, news, notification and question fetch/decorate details before invoking password validation. Generic post detail uses visible statuses and validates before decoration. Because decoration can execute server-side `JAVASCRIPT`/`THYMELEAF`, a passworded post of those types may execute code before access is denied even if the response never exposes content. Direct response exposure is not proven and is artifact-refuted for question by the later validation call.

The ezyfunction boundary is sharper but trusted-context-bound:

- `get_post_by_id` calls raw `getPostById` with no visible status/password validation;
- `get_post_by_slug` applies no status filter unless the caller passes statuses and validates password only after decoration/request presence;
- limited metadata functions expose title/id/authors/whitelisted metadata regardless of status/password;
- ezyfunctions are invoked from templates/server-side view data, not a direct public API by themselves.

Do not invoke these functions in untrusted template contexts. Prefer slug/type/status-filtered functions and explicit visible statuses.

The internal system event `fetch_post_by_id` also has no type/status/password filtering. Its 1.5.9 result now includes raw `summary` plus `content`, `contentType`, `type` and `status`. `postId` coercion uses `Numbers.toLongOrZeroFromObject`: numeric values truncate, numeric strings parse, invalid/missing values become zero and usually return null. It is a trusted-server integration contract, not proof of external reachability.

## 9. Extract-url validation and redirect SSRF boundary

Exact runtime route shape was resolved:

- normal-web variants `/api/v1/editorjs/extract-url`, `/api/v1/ezyarticle/api/v1/editorjs/extract-url` and `/ezyarticle/api/v1/editorjs/extract-url` were not registered in the cockpit;
- correct admin route `GET /ezyarticle/api/v1/editorjs/extract-url` returned 401 unauthenticated and 200 authenticated.

Direct input validation behaved as a positive control: localhost, loopback/private IP literals, plain HTTP, userinfo, IP-literal forms and unresolved hosts returned HTTP 200 `{}` rather than fetching. A disposable hostname resolving to a public-range local mock succeeded after the disposable self-signed certificate was trusted.

The decisive bypass is redirect handling. Bundled jsoup recursively executes redirect targets after resolving `Location`; it enforces only HTTP/HTTPS protocol shape and does not reapply ezyarticle's public-host validation. Runtime proved the chain locally: public-range HTTPS mock -> 302 to `http://127.0.0.1:18001/private-marker` -> extraction response contained `PRIVATE_REDIRECT_CANARY_TITLE/DESCRIPTION`.

This is runtime-confirmed redirect-target validation bypass in an authenticated admin feature. It is not anonymous SSRF in the cockpit. Real-world exploitability requires an attacker-influenced URL accepted by an admin/feature user or another integration and an attacker-controlled public HTTPS redirector. DNS validation/connect-time separation remains an additional artifact-level concern but was not separately runtime-proven.

## 10. Admin validation, authorization and destructive operations

### Validation and persistence

Runtime admin-authenticated validation matrix:

| Probe | HTTP | Persisted result |
|---|---:|---|
| bogus `postType` | 200 | `BOGUS_TYPE_LANEC` |
| bogus `status` | 200 | `BOGUS_STATUS_LANEC` |
| bogus type+status+contentType | 200 | all bogus values persisted |
| `{}` / missing required fields | 500 | no matching row |
| wrong object/array/string JSON types | 400 | no row |
| empty slug | 200 | auto-generated slug |
| duplicate slug input | 200 | original not overwritten; new row used generated slug |
| unicode slug | 200 | persisted with question marks |
| overlong slug | 500 | partial row with NULL slug |
| invalid `parentId` | 200 | invalid parent id persisted |
| extreme priorities | 200 | values persisted |
| overlong title | 500 | no matching row |
| 100,000-character content | 200 | persisted |
| numeric `contentType` | 200 | persisted as string `1` |

Some vocabulary extensibility is intentional — settings support additional post types/statuses — so arbitrary strings alone are not automatically a security vulnerability. The defect is that values are not checked against the configured vocabulary and malformed writes can be non-atomic. Operators can create invisible, undecorated or inconsistent content without a clean validation error.

Bulk status/type/contentType/comment-status endpoints likewise persist arbitrary nonblank strings after ownership validation. `actualAuthorAdminId`/`actualAuthorUserId` attribution inputs are accepted in artifact paths, allowing attribution manipulation by an actor who already has post-management power.

### Ownership-boundary inconsistencies

Sibling routes often call `validateAdminPostId`; list filters restrict ordinary admins to their own posts unless `allowAccessAllPosts` metadata is enabled. Against that intended boundary, artifact analysis found mutation paths that validate only existence or nothing:

- create-product validates post existence but not ownership before invoking ecommerce creation;
- post media list replace/add/remove directly call post-media service with no post validator;
- media ids are not checked for existence/ownership by ezyarticle before association;
- post schedule create validates existence only; delete has no visible validator;
- bulk post-meta delete directly deletes ids;
- user-author add/remove directly call services;
- related-post update validates the source post but writes metadata to the related target post;
- `GET /posts/{postId}/web-uri` and slug-derived web-uri lookup validate existence/slug only and can disclose draft/private type-derived URI metadata;
- `GET /post-schedules` lacks author scoping and can expose cross-admin schedule metadata;
- schedule target `postStatus` is not vocabulary-validated.

These are artifact-confirmed missing-check chains. Runtime cross-author mutation was not established, so they must not be reported as runtime-confirmed exploitation. They should still be treated as high-risk authorization defects because the same controller family demonstrates ownership checking elsewhere.

Cross-admin title search is stronger because runtime confirmed it. Both LIKE and prefix/index repository queries lack author/status predicates. The endpoint exposes only id/title/slug metadata, not full content, but draft/private titles are often sensitive. The default-on post-title indexer can also feed prefix search across all historical titles; direct LIKE mode alone is sufficient for the exposure.

### Destructive and scheduling behavior

`DELETE /posts/trash` is described as deleting posts from trash and validates ownership, but it does not enforce current `TRASH`. Any owned post id can be hard-deleted. Direct bytecode shows post deletion removes the post row and post meta, then appends a `DELETED` history tombstone; **post history retains content/password rather than being erased**. Comments are hard-deleted, while terms, media, i18n, schedules and personalized rows are not visibly deleted atomically. Orphaned associations, retained sensitive history and partial deletion states are artifact-confirmed design hazards.

Scheduling is not automatic after install. Core `AdminDataAppender.defaultStarted()` returns false and `AdminSchedulePostStatusAppender` does not override it. Operators must explicitly start `ezyarticle_schedule_post_status_appender`; otherwise scheduled posts never fire. When enabled, batches up to 300 save post statuses first and mark schedules processed afterward with no visible transaction, so mid-batch failure can duplicate side effects or leave ambiguous states.

Default-on ezyarticle appenders confirmed by artifact/runtime inventory are only: `ezyarticle_personalized_shared_feed_refill`, `ezyarticle_post_link`, `ezyarticle_post_title_index`, `ezyarticle_tagged_system_data_index` and `ezyarticle_terms_index`. Cleanup, personalized per-user refill, invisible-post cleanup, scheduling and most indexing/maintenance appenders are default-off.

## 11. Personalization, feeds and background processors

Personalized guest identity is derived as a positive long from the first eight bytes of SHA256 over `clientIp + "|" + userAgent`. No raw IP is stored, but the id is unsalted and deterministic. Core client-IP resolution trusts forwarding headers when proxy mode is enabled and has no visible trusted-proxy validation. Artifact flow creates a persistent guest feed row on first feed read and cleanup is default-off.

Runtime could not confirm abuse because the tested personalized-feed routes were catch-all/unavailable in this cockpit and no new rows were created. Therefore spoofable guest-id write amplification is **artifact-only conditional**, not runtime-proven. It depends on route/bean availability, proxy configuration and header trust.

Shared personalized feed refill is default-on. Artifact refill deletes existing shared contents before refill and resets page tokens, with no visible transaction. That creates possible empty/partial-feed windows. If no new contents are available, older seen contents can be reset to NEW. Per-user NEW contents are marked SEEN before decoration/filtering; invisible/passworded posts are later dropped, so stale rows starve the feed rather than directly leaking protected content.

## 12. Media, menus, Template Explorer and public surfaces

Media positive controls in the cockpit:

- public media fixture downloaded anonymously;
- private media fixture returned 404 on the public content endpoint and exact bytes through admin-authenticated download;
- missing media returned 404.

Boundary defects remain:

- `/api/v1/media/{name}/contains` returned true for the private fixture, creating an exact-name existence oracle even though bytes stayed protected;
- `/api/v1/account/media/{name}` returned 500 NPE unauthenticated rather than a clean 401/403;
- media cross-user ownership semantics were not runtime-established;
- ezyarticle post-media association accepts media ids without local existence/ownership validation.

Custom-link validation uses core `DefaultValidator.isValidUrl`, which is only URI syntax validation. Runtime confirmed `javascript:window.__LANEC_MENU_CANARY=1` was accepted and persisted as a custom link. Menu item rendering could not be conclusively tied to ezyarticle menu rows in the cockpit, so browser execution remains unresolved. Since menu management is a separate feature from post/page management, a menu-only operator may be able to store active content if the active theme renders it unsafely; treat as a stored-XSS precondition chain requiring theme verification.

Template Explorer positive controls worked, but traversal controls were reassuring in runtime: encoded slash/dotdot child paths returned 400 `childPath:invalid`, encoded backslash returned 404, plugin-name traversal returned empty results, and benign canaries outside intended roots were not returned. Arbitrary file read is not proven. Artifact still shows plugin-name normalization is weaker than child-path validation and directory recursion follows Java-level symlinks, so the feature deserves continued scrutiny, but the runtime evidence does not support an arbitrary-file-read claim.

Public list/recent/shorted-post controls returned only published fixtures. Search, sitemap/rss/feed and question routes were inconclusive because freestyle/catch-all behavior prevented reliable route semantic verification. Do not treat catch-all HTML 200 as feature presence.

## 13. System events and cross-plugin integration boundaries

Ezyarticle exposes internal server-trusted events including `check_post_exists_by_id`, `fetch_post_by_id`, `ezyarticle_save_post`, `ezyarticle_get_page_fragment_map`, `ezyarticle_register_page_fragments`, `ezyarticle_validate_owner_admin_post_id` and `translate_templated_content`. Core `AbstractEventHandler` catches exceptions, logs/processes them and returns null, so callers often cannot distinguish missing handler, bad payload, validation failure or internal error.

The most important exact contract defects are:

1. **Misspelled admin attribution key.** `ezyarticle_save_post` reads/documents `byAminId`; ecommerce 1.6.2 sends correct `byAdminId`. The correct key is ignored, the handler falls back to 0, and acting-admin attribution is lost.
2. **Wrong existence event.** ecommerce `checkPostExistsById` invokes `fetch_post_by_id` but reads `existed`. Only ezyarticle `check_post_exists_by_id` returns `existed`; `fetch_post_by_id` does not. Existing posts therefore appear nonexistent to that ecommerce check.
3. **Repeated overwrite risk.** Product/category advanced edit invokes `ezyarticle_save_post` every time. Because the post actually exists it updates rather than duplicates, but it can overwrite independently edited description title/content and attribution becomes 0 due to the typo.
4. **Product creation failure collapse.** `ecommerce_create_product` null/absence becomes `CreatedIdResponse(0)` rather than a clear integration error.
5. **Status vocabulary mismatch.** ezyarticle statuses `INTERNAL_PUBLISHED`, `PRIVATELY_PUBLISHED` and `TRASH` are not valid ecommerce product statuses, but create-product passes post status verbatim. Ecommerce defaults only when status is absent, not when a nonnull invalid value is supplied.
6. **CRM data minimization is caller-dependent.** Ezyarticle author decoration requests only selected customer fields, but `fetch_customer_details` can return broad customer/company/detail maps. This is a trusted-server integration boundary, not direct public exposure.

`PostsActionEvent` uses the Java class name as its event name. No active consumer was found in the analyzed ezycrm/ezymarketing/ezymail artifacts; ecommerce contains a constant but no observed use beyond that. Do not rely on downstream audit/reaction behavior without verifying a consumer.

## 14. Operational guidance

Immediate operator guidance for existing deployments:

1. **Block or proxy-deny anonymous access to `POST /api/v1/convert-content` immediately** unless a verified platform patch disables server-side executable types there. If the endpoint is required, allow only non-executable content types at a trusted reverse proxy/application filter and reject exact `JAVASCRIPT`/`THYMELEAF` for untrusted callers.
2. Treat `post_management`, page/template editing, conversion tooling and menu management as high-privilege trust boundaries. Do not assign them to ordinary moderators or low-trust authors.
3. Keep comments disabled unless needed. If enabled, require authentication, do not allow anonymous commenting, narrow accepted user statuses, moderate before public display, and treat any historical comment `contentType` as executable until audited/reset.
4. Audit existing posts/pages/comments/templates for `contentType=JAVASCRIPT` or `THYMELEAF` and for active HTML. Convert untrusted content to TEXT/HTML subset manually; do not preview it in an operator browser or server-rendering path before sanitization.
5. Do not expose management port/routes through the public proxy. Confirm preview routes require SSO/admin in the actual deployment rather than relying on annotation assumptions.
6. Restrict extract-url/editor metadata features to trusted admins; do not feed them attacker-controlled URLs through automation. A redirect can bypass direct private-host validation.
7. Audit admin role assignments and `allowAccessAllPosts`. Until upstream fixes ownership checks, assume any post-management actor may mutate associations/metadata/schedules across posts and can search all draft titles.
8. Explicitly start schedule appenders only if scheduling is required; otherwise assume schedules are inert. Before enabling, understand nontransactional batch behavior.
9. Treat migration noise as expected but verify final table counts, unique keys and application boot after upgrades. Capture full SQL logs before/after upgrade; do not assume zero warnings means success.
10. Do not depend on personalized guest feeds until route availability, proxy client-IP semantics, cleanup appenders and feed rebuild behavior are verified in the actual theme/deployment.

## 15. Explicit unresolved boundaries

1. Runtime `fetch_post_by_id` exact invocation path, wrong-type behavior and draft/password access remain unresolved because no safe direct runtime invocation path was established.
2. `get_post_by_id` ezyfunction bypass remains artifact-strong but not runtime-proven; `ezyfunctions` was null in tested convert-content context.
3. Q&A question/answer contentType execution and pre-denial ordering were not runtime-proven because question routes were absent/unreachable in the cockpit.
4. Comment-update moderation bypass is artifact-strong but runtime-inconclusive due endpoint 500/NPE before controller logic.
5. Ordinary authenticated-user comment/media/deletion semantics remain unresolved because user authentication could not be established cheaply and endpoints produced NPEs.
6. Menu/custom-link rendering execution is unresolved; persistence of `javascript:` is confirmed but no browser exploit was proven.
7. Personalized-feed spoof/write amplification is unproven in this cockpit; tested routes were absent/catch-all.
8. Socket plugin behavior is untested; artifact structural evidence suggests no direct socket-client requests because `allowRequest=false`.
9. Page fragments, term/menu reference validation, complete theme-dependent rendering, sitemap/rss/feed behavior and exhaustive artifact-SQL equivalence beyond final converged schema remain incomplete.
10. Template Explorer arbitrary file read is not proven; tested traversal was rejected, though artifact symlink/plugin-name edge cases remain open.

## 16. Evidence log — 2026-12-10

1. **Independent artifact cross-check:** 60-claim artifact matrix and concise report archived in this repository; direct `javap` evidence for exact release delta, route registration/activation split, ownership matrix, migration/appender inventory, event contracts, personalized feeds, menus/media/deletion/socket boundaries and positive controls.
2. **Artifact comparison:** recursive 1.5.8/1.5.9 zip comparison, class-added/removed/changed inventory, sha256/size measurements, sdk/admin/web/socket jar comparison, resource/script/template diff and dependency metadata comparison.
3. **Artifact decompilation/bytecode:** CFR output plus selective direct `javap`/public-source checks for conversion decorators, template translation, JavaScript service, Thymeleaf rendering, comments, post authentication, management routing, appender defaults, migrations, menus/custom links, personalized feeds, system events, jsoup redirect handling and cross-plugin ecommerce contracts.
4. **Runtime cockpit:** disposable core 1.6.3 + ezyarticle 1.5.9 + freestyle 0.3.0 Docker environment; exact artifact hash matched; no real secrets/PII/external targets/destructive payloads.
5. **Runtime positive controls:** unauthenticated admin 401, valid admin success, published post/page rendering, CRUD/list/detail, draft/password visibility controls, exact password route, preview login separation, non-executing Rhino-labelled controls.
6. **Runtime security probes:** benign arithmetic-only server-side JavaScript/Thymeleaf proofs; no file/network/bean/process/credential escalation attempted; local-only extract-url redirect mock using public-range disposable addressing and loopback canary; browser canaries for stored HTML execution; dummy users/admins/content/comments/media only.
7. **Runtime database verification:** final 14-table inventory, DDL/index/unique-key capture, 43 migration-history rows, tolerated SQL warnings, DB-after-write validation matrix and fixture state captures.
8. **Negative/inconclusive results preserved:** ezyfunctions unavailable in convert context, personalized routes absent, question routes unavailable, comment-update endpoint 500, custom-link rendering unresolved, Template Explorer traversal rejected.
