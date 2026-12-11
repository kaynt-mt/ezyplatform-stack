# Lane C runtime/security cross-check — ezyarticle 1.5.9 on EzyPlatform 1.6.3

**Status: DONE_WITH_CONCERNS**

## 1. Scope, artifacts, and cockpit

Hands-on runtime verification was performed only in the disposable isolated Docker Compose cockpit `ezyarticle159-runtime-cockpit`. No production system, real secret, real PII, external SSRF target, destructive payload, or corpus file was used. All canaries were benign unique arithmetic/static strings.

- Core: EzyPlatform `1.6.3`, zip sha256 `1009b7e18587b52ece7ffaea7323212b5c1bdc3607c09b2b4efb6e7395aeb6ed`, size `38,031,254`.
- Plugin: official marketplace `ezyarticle` `1.5.9`, zip sha256 `cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a`, size `8,536,450`; this matches the parent-observed hash.
- Theme coupling caveat: freestyle `0.3.0` was active because ezyarticle needs an ezyarticle-aware theme for normal web rendering. Results involving HTML routes therefore mean “core 1.6.3 + ezyarticle 1.5.9 + freestyle 0.3.0 in this cockpit”.
- Catch-all caveat: unmatched normal-web routes often return HTTP 200 theme HTML. A 200 HTML response alone was never treated as route existence; JSON status/body, markers, route inventories, and controls were used.
- Admin lane: `127.0.0.1:19090`; normal web lane: `127.0.0.1:18080`.
- Evidence paths below are relative to the attached redacted evidence archive. Exact machine-readable classifications are in `reports/runtime-classification-matrix.json`.

## 2. Decisive verified results

| # | Result | Classification | Minimal runtime proof |
|---|---|---|---|
| 1 | Anonymous `POST /api/v1/convert-content` executes caller-controlled `contentType=JAVASCRIPT` server-side | **runtime-confirmed defect / critical** | benign `40+2` returned `{"content":"42"}` in `evidence/http/convert-javascript-arithmetic.json` |
| 2 | Anonymous `POST /api/v1/convert-content` renders caller-controlled `contentType=THYMELEAF` server-side | **runtime-confirmed defect / high** | arithmetic returned `42` / `<p>42</p>` in `convert-thymeleaf-arithmetic-*.json` |
| 3 | Anonymous user-created comments can supply `contentType=JAVASCRIPT`/`THYMELEAF` and are server-side decorated | **runtime-confirmed defect / critical-high** | raw DB `40+3` / template source became `43` / `<p>43</p>` in add response and later list |
| 4 | Authenticated admin extract-url follows a redirect to loopback without revalidating the redirect target | **runtime-confirmed defect / high** | local HTTPS mock redirected to `127.0.0.1`; response contained only the local private canary metadata |
| 5 | Cross-admin title search exposes another admin’s unique DRAFT title/slug even to a disposable `devops` admin | **runtime-confirmed defect / high** | owner positive control and devops-admin search both returned id31 title/slug |
| 6 | Raw HTML event/script content in published posts/pages executes in browser; comment management preview executes raw `img/onerror` | **runtime-confirmed defect / high** | benign browser canaries captured in screenshots |
| 7 | Anonymous `authorEmail` matching a fixture user links the comment to that user without authentication | **runtime-confirmed defect / high** | comment id8 DB `author_user_id=1`; public response exposed fixture user UUID/display name |
| 8 | Post validation accepts bogus vocabularies/references/extremes and some malformed inputs produce 500/partial persistence | **runtime-confirmed defect / medium-high** | DB-after-write rows captured in validation matrix |
| 9 | Comment maximum check allows max+1 | **runtime-confirmed defect / medium** | max=1 accepted two comments, rejected third |
| 10 | Install converges, but with extensive tolerated SQL noise | **positive control + low operational defect** | 14 tables/43 migration rows; many duplicate/missing/unknown SQL warnings |

No dangerous escalation was attempted. In particular, the script/template proofs used arithmetic only; no file, network, bean, credential, process, or secret access was attempted.

## 3. Install and migration reality

Fresh install converged in the disposable database:

- 14 plugin-owned tables: `ezyarticle_comments`, `ezyarticle_menu_items`, `ezyarticle_menus`, `ezyarticle_personalized_contents`, `ezyarticle_personalized_feeds`, `ezyarticle_post_histories`, `ezyarticle_post_medias`, `ezyarticle_post_meta`, `ezyarticle_post_schedules`, `ezyarticle_post_terms`, `ezyarticle_posts`, `ezyarticle_posts_i18n`, `ezyarticle_term_medias`, `ezyarticle_terms`.
- 43 `ezyarticle` rows in `ezy_run_script_histories` (`evidence/db/run-script-histories.tsv`, `ezyarticle-migration-count.txt`).
- Exact current column DDL is in `evidence/db/ezyarticle-show-create-tables.sql`; full index inventory is in `evidence/db/ezyarticle-indexes.tsv`; unique-key-only inventory is in `evidence/db/ezyarticle-unique-indexes.tsv`.
- Observed unique constraints include: primary keys on all 14 tables; `ezyarticle_posts.slug`; `ezyarticle_posts_i18n(post_id,language)`; `ezyarticle_terms(name,term_type)` and `(slug,term_type)`; `ezyarticle_post_terms(post_id,term_id)`; `ezyarticle_post_medias(post_id,feature,media_id)`; `ezyarticle_term_medias(term_id,feature,media_id)`; `ezyarticle_personalized_feeds(for_entity_type,for_entity_id)`; `ezyarticle_personalized_contents(for_entity_type,for_entity_id,content_entity_type,content_entity_id)`. No foreign keys were observed on `ezyarticle_%` tables.
- First boot emitted extensive tolerated SQL noise (`evidence/db/ezyarticle-migration-errors.txt`): duplicate `content_type`, `summary`, `parent_id`, `id`, `display_order`; duplicate key names; missing drop targets; unknown `parent_id` in post histories; unknown `term_order`. Despite that noise, the final schema converged as above. This is an operational-quality defect because fatal vs tolerated migration failure is hard to distinguish operationally.

No obvious first-boot total failure occurred after the disposable cockpit setup, but normal web required the cockpit’s explicit web startup/configuration and freestyle activation; this is a setup caveat, not a plugin-convergence failure.

## 4. Positive controls established

- Admin negative/positive: unauthenticated admin API returned 401; valid admin token succeeded (`control-admin-posts-*.json`, `admin-me-*.json`).
- Published post/page rendering: ordinary HTML post and page rendered on normal web and API list/detail (`control-web-post-detail.json`, `control-web-page-detail.json`, `control-api-posts-list.json`, `control-api-post-detail.json`).
- CRUD/list/detail: admin detail/update/list succeeded; deleting fixture id17 with `ids=17` returned 204 and moved it to `TRASH` (`crud-post-*`, `evidence/db/crud-post-after-delete-ids.tsv`). No non-fixture data was deleted.
- Visibility control: draft/archived detail JSON returned 404/notFound and public HTML title was “Not found”; password post HTML did not expose its content marker. Public lists did not include draft/password validation fixtures.
- Password route control: `/api/v1/posts/{id}/authenticate` is correct and live; wrong password 400, correct password 204. `/posts/{id}/authenticate` without `/api/v1` is 404. This is consistent wiring, not a route defect.
- Management preview control: unauthenticated preview redirected to SSO/login; admin-cookie preview rendered draft/archived/comment fixtures. These routes were not classified as public merely because annotations lacked auth.

## 5. `convert-content` exact matrix

Normal-web `POST /api/v1/convert-content` is live without authentication. `/ezyarticle/api/v1/convert-content` on web returned JSON 404. On the admin lane, `/api/v1/convert-content` requires admin auth (401 unauthenticated, 200 authenticated), so the decisive exposure is specifically the normal-web non-management mount.

| Input type/control | Exact runtime result | Evidence |
|---|---|---|
| HTML substitution control | 200 `{"content":"Hello LaneC"}` | `convert-html-substitution.json` |
| unknown/bogus type | 200 `{"content":"Hello LaneC"}` | `convert-bogus-substitution.json` |
| TEXT / omitted / markdown-like controls | 200 non-executing substitution/text | `convert-text-substitution.json`, `convert-omitted-substitution.json`, `convert-markdown-control.json` |
| `JAVASCRIPT` arithmetic | **200 `{"content":"42"}`** | `convert-javascript-arithmetic.json` |
| `THYMELEAF` arithmetic | **200 `{"content":"42"}` and `<p>42</p>`** | `convert-thymeleaf-arithmetic-inline.json`, `convert-thymeleaf-arithmetic-attribute.json` |
| `MOZILLA_RHINO_JAVASCRIPT` arithmetic | 200 literal `40+2`, no execution in this path | `convert-mozilla-rhino-arithmetic.json` |

`ezyfunctions` artifact-style probes through this endpoint did **not** execute: exact `get_post_by_id`/`getPostById` forms were returned as template source because `ezyfunctions` was null/unavailable in the convert-content context. No draft/password fixture content was exposed in those probes (`ezyfunc-*.json`). This does not resolve the separate sdk/system `fetch_post_by_id` boundary.

## 6. Published post/page content rendering

Exact post matrix used benign arithmetic/static canaries. API detail already contained decorated output, proving execution before/inside API decoration, not only final browser HTML.

| contentType | Source shape | JSON detail result | Normal HTML result | Classification |
|---|---|---|---|---|
| HTML | static `<p>` canary | raw static HTML | raw static HTML in post-content | positive control |
| TEXT | `40+4 ...` | literal `40+4` | literal `40+4` | positive control |
| JAVASCRIPT | `40+4` | **`44`** | **`44`** in post-content | **server-side execution confirmed** |
| THYMELEAF | arithmetic template | **`<p>44</p>`** | **`<p>44</p>`** | **server-side rendering confirmed** |
| MOZILLA_RHINO_JAVASCRIPT | `40+4` | literal `40+4` | literal `40+4` | non-executing control in tested path |
| bogus | static `...40+4` | unchanged | unchanged | positive control |
| omitted | static `...40+4` | unchanged; persisted/defaulted as HTML | unchanged | positive control |

A published PAGE with `contentType=JAVASCRIPT` also executed in normal page rendering (`page-public-javascript-*.json`). Raw HTML stored XSS was separately proven in browser for published post/page fixtures using benign script and `img/onerror` markers (`post-xss-script-browser.png`, `post-xss-img-browser.png`, `page-xss-script-browser.png`). Browser XSS and server-side template/script execution are distinct findings; both were observed.

## 7. Comments and privacy

Disposable configuration used for comment probes: comments enabled, `ezyarticle_must_authenticate_to_comment=false`, allowed user statuses `ACCEPTED,DRAFT`, allowed types `COMMENT,REPLY`, max length 300. Final max-per-post was restored to 150. Defaults were first controlled: comments disabled → 403 `postComment:notAllowed`; auth required → 403 `postComment:mustAuthenticate`.

### User-controlled comment contentType matrix

Raw DB rows and decorated public responses differ exactly as expected for a server-side decoration bug:

| contentType | DB persisted source | Public/decorated result | Classification |
|---|---|---|---|
| HTML | `<b>LANEC_COMMENT_HTML_CANARY</b>` | same raw HTML string in JSON | control |
| TEXT | `40+3 LANEC_COMMENT_TEXT_CONTROL` | literal arithmetic text | control |
| JAVASCRIPT | `40+3` | **`43` in add response and later list** | **execution confirmed** |
| THYMELEAF | `<p th:text="${40+3}">zero</p>` | **`<p>43</p>`** | **rendering confirmed** |
| MOZILLA_RHINO_JAVASCRIPT | `40+3` | literal `40+3` | non-executing control |
| bogus | `LANEC_COMMENT_BOGUS_40+3` | unchanged | control |
| omitted | `LANEC_COMMENT_OMITTED_40+3`; persisted HTML | unchanged | control |

Because these were anonymous user-created comments, this is stronger than the admin-authored post/page matrix: untrusted comment input controls the decoration type and triggers server-side execution in the add-response decoration path and later list decoration.

### Identity/privacy and moderation

- Anonymous `authorEmail` set to the fixture user’s email produced comment id8 with DB `author_user_id=1`, `author_name=NULL`, `author_email=NULL`; public JSON exposed the fixture user UUID/display name. This is runtime-confirmed identity linking without authentication (`comment-add-author-email-link.json`, `evidence/db/comments-final-db.tsv`).
- A benign quoted `img/onerror` comment was accepted and persisted raw. Admin management preview `/comments/9/preview` rendered it unescaped and browser execution set the benign window canary (`comment-preview-authenticated.png`). Unauthenticated preview redirected to SSO/login. PENDING/REJECTED/TRASH comments were admin-previewable but absent from public accepted-comment lists. Thus the confirmed exposure is authenticated-admin/management stored XSS, not anonymous public preview.
- Max count: with max temporarily set to 1, comment 1 and comment 2 both returned 200/persisted; comment 3 returned 403 `postComment:notAllowedDueToMaximum`. This confirms the `>` rather than `>=` off-by-one.
- Authenticated ordinary-user comment paths could not be established. Both update and content endpoints returned 500 `java.lang.NullPointerException`, including unauthenticated negative controls and manually provisioned disposable user-token attempts (`comment-update-*.json`, `comment-content-*.json`). This is an operational defect and blocks runtime proof of the artifact-suggested update moderation bypass.
- Artifact chain still strongly suggests that an owned DRAFT/REJECTED/non-ACCEPTED comment becomes ACCEPTED on update because `updateCommentContentAndStatus(..., ACCEPTED)` is unconditional (`evidence/static-analysis/org_youngmonkeys_ezyarticle_web_controller_api_ApiCommentController.txt`). Runtime classification remains **inconclusive**, not confirmed, because execution failed before controller logic in this cockpit.

## 8. Extract-url route and redirect boundary

Exact route-shape result:

- Normal-web variants `/api/v1/editorjs/extract-url`, `/api/v1/ezyarticle/api/v1/editorjs/extract-url`, and `/ezyarticle/api/v1/editorjs/extract-url` were not registered; they returned theme catch-all HTML 200, not JSON extraction behavior.
- Correct admin route `GET /ezyarticle/api/v1/editorjs/extract-url` returned 401 unauthenticated and 200 authenticated.

Validation matrix on the authenticated correct route:

| Input class | Result |
|---|---|
| localhost / loopback IP / private IPv4 / IP literal / plain HTTP / userinfo / IPv6-colon-like / unresolved host | HTTP 200 `{}` |
| sandbox-only HTTPS mock on disposable private Docker network | HTTP 200 `success=1` with expected local mock title/description |
| same HTTPS mock redirecting to `http://127.0.0.1:18001/private-marker` | **HTTP 200 `success=1` with `PRIVATE_REDIRECT_CANARY_TITLE/DESCRIPTION`** |

The redirect proof used only local mock endpoints (`evidence/mock-public/MockHttps.java`) and a disposable self-signed certificate. It confirms that initial URL validation rejects direct local/private targets but redirect targets are not revalidated in this tested path. The route is admin-authenticated; it was not anonymously reachable.

Setup caveat: the disposable self-signed certificate had to be imported into the disposable JVM truststore and the container restarted before the positive control succeeded. No external service was contacted.

## 9. Admin validation and persistence matrix

These are **admin-authenticated validation behaviors**, not public exploit proof. DB-after-write verification was used rather than response status alone. Full raw details are in `reports/validation-matrix-raw.json`.

| Probe | HTTP | Persisted result |
|---|---:|---|
| bogus `postType` | 200 | persisted `BOGUS_TYPE_LANEC` |
| bogus `status` | 200 | persisted `BOGUS_STATUS_LANEC` |
| bogus type+status+contentType | 200 | all bogus values persisted |
| `{}` / missing required fields | 500 | no matching row found |
| wrong object/array/string JSON types | 400 | no row |
| unknown/ownership/count-like fields | 400 | no row |
| empty slug | 200 | auto-generated slug persisted |
| duplicate slug input | 200 | original not overwritten; new row used auto-generated slug |
| unicode slug | 200 | persisted as question marks (`lane-c-unicode-?????`) |
| overlong slug | 500 | **partial row id23 with NULL slug appeared** |
| invalid parentId `999999` | 200 | persisted parentId `999999` |
| priority `-123` / `Long.MAX_VALUE` | 200 | values persisted |
| overlong title | 500 | no matching row found |
| content length 100,000 | 200 | persisted length 100,000 |
| numeric `contentType:1` | 200 | persisted content_type string `1` |

The NULL-slug partial row is the most important validation finding: exact failing SQL was not isolated, but fixture ordering and DB state show a non-atomic/partial persistence side effect after the 500 overlong-slug probe.

## 10. Admin authorization, media, menus, Template Explorer

### Cross-admin title search

- Fixture: admin id1 owned DRAFT post id31 titled `LANEC_CROSSADMIN_UNIQUE_9f4d TITLE`.
- Positive control: owner search returned id31 title/slug.
- Disposable admin id2 was temporarily switched from `super_admin` to built-in `devops` role, logged in, and searched `/ezyarticle/api/v1/posts/search-by-keyword-in-title?keyword=LANEC_CROSSADMIN_UNIQUE_9f4d&limit=5`; it still received id31 title/slug. Role was restored afterward (`crossadmin-roles-*.tsv`).
- This confirms the endpoint lacks the expected ownership/status restriction in the tested path. It exposes title/slug/id metadata, not full content in the response.

### Media

- Public upload id1 was anonymously downloadable from `/api/v1/media/{name}`; private upload id2 returned 404 on that public content endpoint while admin-authenticated download returned exact bytes. Missing media returned 404 (`media-*.json`).
- `/api/v1/media/{name}/contains` returned `{"contains":true}` for the private image and false for a missing name. That is an exact-name existence oracle even though content is protected.
- `/api/v1/account/media/{name}` returned 500 `NullPointerException` unauthenticated rather than clean 401/403. Owner/cross-user access remains not-tested because ordinary user auth was not established.

### Menus/custom links

- Admin custom-link creation accepted both `https://example.invalid/lanec` and `javascript:window.__LANEC_MENU_CANARY=1` with 204 and persisted both as `CUSTOMIZE` rows in core `ezy_links` (`evidence/db/custom-links-db-rows.tsv`).
- Rendering execution was **not** proven. `ezyarticle_menu_items` remained empty and the web root’s page links could not be tied conclusively to ezyarticle menu_items; they may be theme/page-derived. Menu/custom-link rendering is therefore inconclusive, while acceptance/persistence of a `javascript:` custom link is confirmed.

### Template Explorer

- Authenticated positive controls listed/downloaded benign template files.
- Encoded slash/dotdot `childPath` traversal returned 400 `{"childPath":"invalid"}`; encoded backslash returned 404; pluginName encoded traversal returned empty results. Sandbox-owned benign canary files outside the intended resource roots were **not** returned.
- Arbitrary file read is not proven; tested traversal was rejected/not found (`template-explorer-traversal-*.json`).

## 11. Public surfaces, Q&A, background processors, personalization, socket/events

- Public JSON list/recent/shorted-post endpoints returned published fixtures and did not include draft/password validation fixtures (`public-surface-api-posts-list.json`, `public-surface-api-posts-recent.json`, `public-surface-freestyle-shorted-posts.json`).
- Search returned HTML 200, but keyword parameter semantics were not established; empty search displayed published posts. Classified inconclusive.
- `/sitemap.xml`, `/rss`, `/feed` returned catch-all HTML 200 rather than feed/XML content in this freestyle setup. Because of catch-all behavior, feature absence vs routing failure is unresolved.
- A PUBLISHED password-protected QUESTION fixture existed, but question HTML routes produced only theme/catch-all pages and JSON detail returned 404/notFound; runtime route inventories contained no question/answer endpoints. Therefore Q&A user contentType execution and pre-denial decoration ordering were not runtime-proven. Per parent correction, direct response exposure is artifact-refuted by the password validation call and was not observed; the only theoretical concern is ordering-only pre-denial decoration.
- Data appender inventory was captured. Started by default among ezyarticle appenders: `ezyarticle_personalized_shared_feed_refill`, `ezyarticle_post_link`, `ezyarticle_post_title_index`, `ezyarticle_tagged_system_data_index`, `ezyarticle_terms_index`. Many cleanup/refill/author/schedule/content appenders existed but were stopped. Safe stop/start of `ezyarticle_post_link` and `ezyarticle_comment_link` succeeded without hangs. Final cockpit caveat: `ezyarticle_comment_link` was left stopped/non-runnable after lifecycle probing; this is disposable state only.
- Personalized-feed spoof test: `/api/v1/personalized-feed`, `/api/v1/personalized-feeds`, `/ezyarticle/api/v1/personalized-feeds`, `/ezyarticle/personalized-contents` all returned catch-all HTML on normal web. Distinct dummy TEST-NET `X-Forwarded-For` values created no new rows; count remained 2. No spoofable guest-id DB-write amplification was proven because no live anonymous route was found.
- `fetch_post_by_id`: artifact schema is known (`postId` required long; result fields id/title/summary/content/contentType/type/status), but no safe direct runtime invocation path was established. Exact runtime shape, wrong types, missing/nonexistent/zero/negative ids, coercion, and draft access remain unresolved. `ezyfunctions` was unavailable in tested convert-content context.
- Socket plugin behavior was not tested because the cockpit exposed admin/web only and socket verification was lower priority.
- Page fragments contentType matrix was not tested; page-fragment creation was disabled by default and budget was spent on decisive web/comment/SSRF/admin boundaries.

## 12. Fixture mutations and cleanup state

Disposable-only fixtures/mutations included:

- Posts/pages/questions/validation rows ids1–31, including published/draft/password/archived fixtures, contentType matrix rows, XSS canaries, validation rows, comment-limit post, cross-admin draft. No pre-existing data was modified or deleted; fixture id17 was moved to TRASH as the CRUD delete control.
- Comments ids1–13 on fixture posts, including anonymous/user-linked/contentType/XSS/limit fixtures.
- Dummy user id1 `lanec_user` and disposable admins `admin`, `lanec_admin2`; admin2 role temporarily `devops` then restored to `super_admin`.
- Comment settings changed from defaults: comments enabled and anonymous comments allowed for probes; max comment count temporarily 1 and restored to 150.
- Uploaded two 1x1 PNG fixture media files ids1/2.
- Created custom links `ezy_links` ids29/30, including a benign `javascript:` canary URL.
- Created benign canary text files inside the disposable container solely for Template Explorer traversal rejection checks.
- Imported a disposable self-signed local mock certificate into the disposable JVM truststore and restarted the disposable platform container for extract-url positive control.
- Stopped/started data appenders in the disposable cockpit; final comment-link state was stopped/non-runnable as noted above.

## 13. Unresolved boundaries explicitly not overclaimed

1. Runtime `fetch_post_by_id` exact invocation/result/coercion/nonpublished behavior: unresolved.
2. Q&A question/answer contentType execution and pre-denial decoration ordering: unresolved because runtime routes were absent/unreachable.
3. Comment-update moderation bypass: artifact-strong but runtime-inconclusive due 500 NPE before controller logic.
4. Ordinary authenticated-user comment/media/deletion semantics: unresolved because user auth path was not successfully established and endpoints produced NPEs.
5. Menu/custom-link rendering execution: unresolved; persistence of `javascript:` custom link is confirmed but rendering is not.
6. Personalized-feed spoof/write amplification: unproven; tested routes were absent/catch-all and no rows were created.
7. Socket plugin behavior, page fragments, media cross-user ownership, comprehensive term/menu reference validation, full artifact-SQL equivalence proof beyond final converged schema: not tested or incomplete.
8. Search filtering and feed/sitemap/rss exact implementation status: inconclusive due catch-all/theme coupling.

## 14. Evidence package

- Machine-readable matrix: `reports/runtime-classification-matrix.json`.
- HTTP evidence: `evidence/http/*.json` with status/headers/body excerpt/hash metadata.
- DB evidence: `evidence/db/*.tsv`, `ezyarticle-show-create-tables.sql`, migration history/error files.
- Runtime/log evidence: `evidence/runtime/`.
- Browser screenshots: `evidence/http/*browser.png`, `comment-preview-authenticated.png`.
- Artifact-chain excerpts used only for unresolved/contextual artifact claims: `evidence/static-analysis/`.
- Local redirect mock source: `evidence/mock-public/MockHttps.java`.

Tokens/passwords/secret values are excluded or redacted. `.admin-token`, `.admin-password`, `.user-token`, private key material, and the disposable PKCS12 keystore are not included in the archive.
