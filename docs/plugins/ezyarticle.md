# ezyarticle

The platform's **content operating system** — not a blog plugin. Posts with row-based i18n, pages, hierarchical taxonomy (terms), menus, page fragments, a personalization engine with feed refill, comments with moderation, post-level password authentication, EditorJS/TinyMCE authoring, scheduling, content versioning, and realtime access over the socket lane.

- **Marketplace version on core 1.6.1:** `1.5.8` · **Verified:** 2026-12-01 on the native dev runtime (`C:\ezyplatform-dev-site`, admin `9190` / web `8180`, all 3 lanes active) and the Docker sandbox.
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete route extraction from live `/management/apis` registrations on both lanes, entity model from `information_schema` on the dev MySQL (MariaDB), live probes with content seeded through the DB, bytecode analysis of `ezyarticle-{admin,web,socket}-plugin-1.5.8.jar` + `ezyarticle-sdk-1.5.8.jar`.
- **Runtime census:** 168 ezyarticle handler routes on the admin lane (135 under `/ezyarticle/api/v1/`, 33 view routes under `/ezyarticle/`); 28 on the web lane when an ezyarticle-aware theme is present; 14 tables + 43 migration files — the most-migrated plugin in the ecosystem.

---

## December 2026 release delta — `1.5.9` (✅ runtime+artifact deep-dived 2026-12-10)

Marketplace latest is now `1.5.9`; the artifact diff is intentionally narrow: `fetch_post_by_id` now includes `summary` in its result/schema, so integrations can read title+summary+content together. No migration file, template, static resource, route-bearing class, or other ezyarticle class changed. It is a narrow system-event schema enrichment, not a security hardening or reliability release.

**Read the full [1.5.9 deep dive](../research/ezyarticle-deep-dive-2026-12-10.md) before operating this plugin.** It corrects several older statements in this document. The decisive new evidence is: anonymous `POST /api/v1/convert-content` executes exact `contentType=JAVASCRIPT` server-side and renders exact `THYMELEAF` server-side; comments can also control `contentType` when commenting is enabled; admin extract-url follows redirects to loopback despite direct private-host rejection; cross-admin title search exposes other admins' draft titles/slugs; and raw HTML/server-side content types make post/page editing a high-trust boundary. Anonymous comment execution is not default because comments ship disabled and auth-required, but it is confirmed once anonymous commenting is enabled.

The verified route/theme/entity inventory below remains useful as the 1.5.8/1.5.9 structural baseline, but security-sensitive rows are annotated with the corrected evidence. Where this page and the deep dive conflict, the deep dive wins.

Additional independent-artifact correction: do not treat every web artifact declaration as intrinsically live. Core `@Controller` scanning directly registers only the small tooling/API set plus comment preview; most other web API classes require an external subtype-scan/activation path and many view controllers require theme/plugin subclasses. Runtime-confirmed rows below remain valid for the freestyle cockpit, but unverified route reachability is activation/theme-dependent. Hard deletion also retains post history (including content/password) as a `DELETED` tombstone even though the post row/meta are removed.

---

## Immediate operator safety posture (2026-12-10)

- **Block or proxy-deny anonymous access to `POST /api/v1/convert-content`** unless a verified patch/filter rejects executable content types. Exact `JAVASCRIPT` arithmetic executed server-side in runtime; exact `THYMELEAF` arithmetic rendered server-side. `MOZILLA_RHINO_JAVASCRIPT` did not execute in the tested path, but that negative control does not make the endpoint safe.
- Treat `post_management`, page/template editing, conversion tooling and menu management as high-privilege boundaries. Published raw HTML and server-side template/script content are not sanitized away; broad CMS permissions are not suitable for low-trust authors.
- Keep comments disabled unless needed. If enabled, require authentication, avoid anonymous comments, narrow user statuses, and audit existing comment `contentType` values before rendering or previewing them.
- Do not expose management routes/ports publicly. Preview routes are management-port/proxy separated, not ordinary anonymous web routes; runtime unauthenticated preview redirected to SSO/login.
- Restrict extract-url/editor metadata tooling to trusted admins. Direct localhost/private targets were rejected, but runtime proved redirect-to-loopback extraction through the authenticated admin route.
- Assume post-management actors can search all draft titles and may mutate cross-post associations/metadata until the ownership inconsistencies are fixed upstream.

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Post CRUD + rich publishing model | ✅ | routes `POST /ezyarticle/api/v1/posts/add`, `PUT /posts/{id}`, `GET /posts` etc. live-registered; a seeded post rendered at `/posts/{slug}` (200, 15 KB) and listed in `GET /api/v1/posts` JSON |
| **21 post types** | ✅ routes+schema | `PostType` enum in sdk jar: `POST, PAGE, MENU, ASK, QUESTION, ANSWER, REPLY, FAQ, FRAGMENT, NEWS, BLOG, NOTIFICATION_POST, ENTITY_DISCUSSION, LIBRARY, VIDEO, PODCAST, EPISODE, PUBLICATION, STANDALONE_PAGE, TEMPLATED_PAGE, WIKI, FILE` — one table serves every content archetype |
| Row-based i18n translations | ✅ schema+artifact | `ezyarticle_posts_i18n` (7 cols: `post_id` MUL, `language`, `title`, `content`, `shorted_content`, `summary`) — translations are first-class rows, not JSON blobs. `PostI18nService` exposes `getPostI18nByPostIdAndLanguage(postId, language)` etc. Whether the web `?language=vi` param actually switches rendered content at runtime is ❓ (see open questions) |
| Content versioning | ✅ schema+routes | `ezyarticle_post_histories` (21 cols incl. `language`, `notes`, `updated_by_admin_id/user_id`, `post_parent_id`); routes `GET/POST /posts/{id}/histories`, `POST /posts/{id}/history` — full revision history at the data layer |
| Hierarchical taxonomy (terms) | ✅ | `ezyarticle_terms` (13 cols: `term_type` default `CATEGORY`, `parent_id`, `featured_image_id`); routes `POST /terms/add`, `POST /terms/add-or-update`, `PUT /terms/{id}/languages/{language}` (terms are translatable too), term-post linking `POST /terms/{id}/posts/add` |
| Menus + menu items | ✅ | `ezyarticle_menus` (11 cols, hierarchical `parent_id`, `menu_type`) + `ezyarticle_menu_items` (14 cols, polymorphic `link_type`+`link_id`+`custom_link`, `menu_item_level`); routes `POST /menus/add`, `PUT /menus/{id}/data`. A seeded `extension` menu exists install-time |
| Page fragments (theme composition slots) | ✅ | `GET /ezyarticle/api/v1/pages/fragments` → live JSON map of 20 page names → fragment slots (37 total): `post_details: [container, content]`, `common: [footer, header, scripts, styles]`, `post_authentication: [container, content]`, plus commerce-shaped slots (`checkout`, `order`, `product`, `affiliate`, `commission`) — **the fragment contract themes must implement** |
| Personalization engine (feeds) | ✅ | `ezyarticle_personalized_feeds` + `ezyarticle_personalized_contents` tables; routes `GET /personalized-contents`, `/personalized-feeds`; **polymorphic subscribers** — live rows show `forEntityType: "guest"` and `forEntityType: "ezy_users"`, so feeds target arbitrary entity types, not just users. See the refill engine below |
| **Feed refill appenders** | ✅ | live `/api/v1/settings/data-appenders`: `ezyarticle_personalized_shared_feed_refill` **started=true** (one of the few ON by default), plus `ezyarticle_personalized_feed_refill`, `ezyarticle_personalized_guest_feed_cleanup`, `ezyarticle_personalized_invisible_post_cleanup` (off). Feed rows carry `refill_requested_at`, `last_refilled_at`, `source_page_tokens`, `status: IDLE` — a cursor-based refill pipeline |
| Comments with moderation | ✅ + ⚠️ corrected 1.5.9 | `ezyarticle_comments` (14 cols: polymorphic `comment_type` default `COMMENT`, `status`, threaded `parent_id`, guest `author_name/email/url`); admin moderation routes `PUT /comments/status`, `DELETE /comments/trash`, `PUT /comments/trash/restore`; defaults deny guest comments (`postComment:notAllowed` / `mustAuthenticate`). **Corrected risk:** when comments+anonymous submission are enabled, callers control `contentType`; runtime confirmed anonymous `JAVASCRIPT`/`THYMELEAF` comments are server-side decorated (`40+3`→`43`). Anonymous `authorEmail` matching a user also links the comment to that user without verification. See the deep dive before enabling comments |
| **Entity discussions** (admin review threads) | ✅ routes | `ApiEntityDiscussionController`: `POST /entity-comments/add`, `/entities/{entityType}/{entityId}/count`, `PUT /entity-comments/{id}/resolve`, `/reopen` — a polymorphic internal review/discussion system attachable to any entity, distinct from public comments |
| Post-level password authentication | ✅ | routes `POST /api/v1/posts/{id}/authenticate` on web+socket+admin; a wrong password → `400 {"password":"invalid"}`, correct flow issues a per-post cookie `ezyarticle_post_password` via `cookieNameOfPostPassword(postId)` with a `PostPasswordTokenService` validating tokens. Mechanism verified in bytecode; exact hash scheme ❓ (below) |
| EditorJS authoring + JSON→HTML | ✅ | `POST /api/v1/editorjs-json-to-html` live: `{"blocks":[{"type":"paragraph","data":{"text":"Hello EditorJS world"}}]}` → `200 {"html":"<div class=\"block-wrapper\" type=\"paragraph\"><p>Hello EditorJS world</p></div>"}`. Handles header/list/code blocks; wraps each in `<div class="block-wrapper" type="...">`. List items render correctly when `items` use the object form `{"content":"..."}` (plain-string items render as empty `<li>` — a payload-shape gotcha, not a bug) |
| Content conversion endpoint (templating / server-side execution) | ✅ + ⚠️ critical correction | `POST /api/v1/convert-content` is anonymous on normal web. Unknown/HTML/TEXT-like types do flat substitution, but exact `contentType=JAVASCRIPT` executes server-side (`40+2`→`42` runtime-confirmed) and exact `THYMELEAF` renders server-side. `MOZILLA_RHINO_JAVASCRIPT` remained literal in the tested path. This is **not merely a templating endpoint**; block untrusted access. MARKDOWN still does not become HTML; real Markdown rendering lives in the separate `markdown` plugin |
| Multi-editor support | ✅ artifact+settings | settings keys `ezyarticle_post_editor`, `ezyarticle_page_editor`, `ezyarticle_comment_editor` (values like `tinymce`/`visual`/`text`); static resources ship TinyMCE full distribution + EditorJS + KaTeX + qrcode.js on both lanes |
| Post scheduling | ✅ schema+routes | `ezyarticle_post_schedules` (9 cols: `issue_at` indexed, `post_status`, `status`); routes `POST/DELETE /posts/{id}/schedule`, `GET /post-schedules`; the `ezyarticle_schedule_post_status_appender` (off by default) is the executor |
| Post meta (key-value extensibility) | ✅ | `ezyarticle_post_meta` (6 cols: typed values — `meta_value` varchar, `meta_number_value` bigint, `meta_text_value` mediumtext); routes `POST /posts/{id}/meta/add`, `PUT/DELETE /post-meta/{id}`; web read `GET /api/v1/posts/{postId}/meta/{metaKey}` live → `404 {"postMeta":"notFound"}` for absent key. Schema-governed via `ezyarticle_post_metadata_schema` setting |
| Post media attachments | ✅ routes+schema | `ezyarticle_post_medias` (`feature` default `COVER`, `display_order`); routes `GET/PUT /posts/{postId}/medias`, `PUT/DELETE .../medias/{mediaId}` — multi-media per feature slot |
| Related posts | ✅ routes | `ApiPostRelationshipController`: `POST/DELETE /posts/{id}/related-posts/{relatedPostId}[/add]` — explicit post↔post linking |
| Post slug history + URI patterns | ✅ routes | `ApiPostSlugHistoryController`: `GET /posts/slug-histories`, `GET /posts/uri-patterns`, `PUT /posts/uri-patterns/{id}` — slug changes are tracked and old URIs can be remapped (SEO preservation) |
| User co-authors | ✅ routes | `ApiPostUserAuthorController`: `GET /posts/{id}/user-authors`, `POST /posts/{postId}/user-authors/{userId}/add` — multi-author posts mixing admin + web-user authors |
| Custom links | ✅ routes | `ApiCustomLinkController` CRUD `/custom-links` — nav/redirect link management feeding menus |
| System data tags | ✅ routes | `ApiSystemDataTagController`: `/system-data-tags` CRUD + `POST .../add-data`, `/contains`, `GET /tagged-system-data` — cross-entity tagging; `ezyarticle_tagged_system_data_index` appender **started=true** |
| Content templates | ✅ routes | `ApiEzyArticleContentTemplateController`: `GET /templates/search`, `/templates/suggest` — reusable content templates |
| Template explorer | ✅ routes | `ApiTemplateExplorerController` — browse/download plugin and deploy-resource template files (`/template-explorer/{moduleType}/plugins/{pluginName}/files`) — admin-side template inspection/editing tooling |
| QR-code integration hook | ✅ artifact | `AdminGetLogoInQrCodeUrlEzyFunctionEventHandler` + `getLogoInQrCodeUrl` setting — ezyarticle feeds branding into the platform QR-code generation; `qrcode.min.js` ships in static resources |
| Answer/Question subsystem (Q&A) | 🫙 artifact-only / ❓ runtime-unresolved | `AnswerControllerService`, `SaveAnswerRequest`, `SaveQuestionRequest`, `PostType.QUESTION/ANSWER/REPLY/ASK` exist, but question routes were absent/unreachable in the 1.5.9 freestyle cockpit. It remains infrastructure for themes/paid `stackask`, not verified turnkey free Q&A. Passworded-question direct response exposure is artifact-refuted because validation exists after decoration; ordering-only pre-denial execution remains unresolved |
| Realtime socket access | 🫙 artifact-negative corrected | socket jar contains only `PluginEntryLoader`; its config is empty and `allowRequest()` returns false. Shared sdk event handlers may register internally, but **no direct socket-client request surface is proven**. Socket client verification remains a platform-wide gap |
| Post lifecycle action events | ✅ artifact | `PostAction` constants `CREATED, UPDATED, PUBLISHED, UNPUBLISHED, TRASHED, RESTORED, DELETED` — lifecycle events fire for plugin/theme consumers |
| Search | ✅ routes+live | `GET /search` (view) + `POST /terms/search-keywords/recognize`; settings `ezyarticle_searchable_post_types`, `ezyarticle_allow_recognize_search_keyword`, `ezyarticle_search_by_like_operation` — configurable search behavior |

### What ezyarticle does NOT do

| Gap | Status |
|---|---|
| Markdown→HTML rendering | ❌ — `convert-content` echoes content unchanged for `MARKDOWN`; real MD rendering lives in the separate `markdown` plugin. ezyarticle stores/renders HTML and EditorJS JSON |
| Web content pages without an ezyarticle-aware theme | ❌ **VERIFIED 2026-12-01 — by design.** With only the stock `welcome` theme, NO content routes register (see the catch-all finding below). The plugin is a content engine, not a turnkey site — it requires a theme that implements the page-fragment contract |
| Dedicated per-entity tables for business data | ❌ — pages/posts are generic. The platform guidance stands: do not use CMS posts in place of separate business entities |

---

## The catch-all behavior — attribution and the root-cause mechanism

> **Attribution (corrected 2026-12-02).** The *generic* catch-all behavior — a removed/unmatched page's
> URL renders the theme's "not found" page with HTTP **200**, not a 404, so HTTP 200 + HTML can look
> like success — was **documented first by the maintainer** as **gotcha #14** in
> [`../../skills/upstream/ezy-guide/references/platform-gotchas.md`](../../skills/upstream/ezy-guide/references/platform-gotchas.md)
> (verified on payfs.vn, 2026-10-11), and is reinforced in the `ezyplatform-vps` and `ezy-publish`
> skills. **This corpus did not discover that trap; it is the maintainer's.** What follows is the
> corpus's genuine addition, which the maintainer does *not* document: **why** content routes are
> absent in the first place on a stock install (the theme-coupling root cause), verified here. The
> heading previously called this a "mystery — RESOLVED", conflating the maintainer's generic trap
> with the corpus's mechanism; that framing was wrong and is corrected here.

**The corpus's actual contribution — the root cause of the missing content routes.** Probing `/posts`, `/blog`, `/news`, `/api/v1/posts` on a fresh install returns a ~5000-byte themed HTML shell with `<title>Not found</title>` and HTTP **200** — not content, and not a 404 (this is the maintainer's catch-all, gotcha #14). The non-obvious question the maintainer does not answer is *why those routes are missing at all*: it is the theme, not the plugin, not content absence, not the scan defect. Established by controlled bidirectional experiment on the dev runtime:

| State | `/posts` probe | ezyarticle web routes registered | startup warning |
|---|---|---|---|
| `welcome` theme only (stock) | 200 / **5000 bytes** (catch-all) | **6** (only `authenticate`, `convert-content`, `editorjs-json-to-html`, `i18n-messages`, `comment-preview`) | `WARN skip configuration class ...WebRegisterPageUriPatternHandlersConfig due to missing bean dependency: can't load singleton ... can't set (pageController, PageController)` |
| `freestyle` theme present | 200 / **14492 bytes** (real list page) | **28** (full inventory) | warning gone |

The mechanism, verified against the running process classpath and theme jars:

1. The web startup classpath includes **every** `web/themes/*/lib/*` directory present on disk, regardless of which theme is marked active (`java -cp ...web\themes\freestyle\lib\*;web\themes\freestyle\resources;web\themes\welcome\lib\*;...`).
2. ezyarticle's web view controllers (`PageController`, `PostController`, `BlogController`, `NewsController`, `SearchController`, `PageManagementController`, `PostManagementController`, `HomeController`, `NotificationPostController`, `QuestionController` — all present in `ezyarticle-web-plugin-1.5.8.jar`) depend on page-fragment infrastructure (`WebPageFragmentManager` → `WebPageFragmentService`/`WebPostMetaService`).
3. The **fragment registrations** that make the page composition work are contributed by an ezyarticle-aware theme. Freestyle's `org.youngmonkeys.freestyle.config.PageFragmentConfig` (an `EzyBeanConfig`) injects `org.youngmonkeys.ezyarticle.sdk.manager.PageFragmentManager` and calls `registerFragmentNames` for `home, content, posts, post_details, page_details, post_search` plus `common` (`styles, scripts, header, footer, alert, loading, prompt, toast`). Freestyle declares `dependencies=ezyarticle` in its `module.properties`.
4. Without such a theme on the classpath, the bean dependency chain fails, `WebRegisterPageUriPatternHandlersConfig` is skipped, the page URI patterns never register, and **all** ezyarticle view+API content controllers fail to load. Requests fall through to the platform catch-all.

**Consequence for builders:** ezyarticle is **not** out-of-the-box rendering. You must install/activate a content-aware theme (`freestyle`, `ezyblog`, `consulting` — all ship fragment configs) or implement the fragment contract in a custom theme. The stock `welcome` theme is a marketing placeholder, not a CMS theme. This is why the earlier artifact-scan concluded "installation passed" yet nothing rendered — installation and routability are different things.

**Probe-safety rule (validated):** never conclude presence/absence from a guessed-path probe on the web lane. The catch-all returns HTTP 200 HTML for *any* unmatched path. Always check `content-type` and byte size, and enumerate `/management/apis` first.

**Correction / happy-path verification (2026-12-01, follow-up):** the original experiment's freestyle install was itself subtly broken — the jars sat in a nested `web/themes/freestyle/freestyle/lib/` instead of `web/themes/freestyle/lib/`, so the classpath glob matched nothing and freestyle's `PageFragmentConfig` never loaded (hence `commonFragments` null and 500s even on the error page). After placing the jars correctly and restarting the web lane, the **full happy path renders with zero manual seeding**: `/` → 200 (`<title>Trang chủ</title>`), `/posts` → 200 list, `/posts/{slug}` → 200 real post, `/pages/{slug}` → 200. **So the happy path is simply: install an ezyarticle-aware theme correctly (jars in `<theme>/lib/`) + activate it as the sole active theme.** Two operational traps surfaced: (1) the platform tolerates *multiple* themes marked `active:true` in `.runtime/web/themes.txt`, which is fragile — ensure exactly one; (2) the theme installer's health check hits `/` and aborts when it 500s, a chicken-and-egg trap (install fails because rendering is already broken). The core theme-coupling conclusion above stands: ezyarticle is not out-of-the-box rendering and needs an aware theme — but once that theme is correctly installed, no further seeding is required for posts/pages/home to render.

---

## Builder runbook — getting a content site rendering (verified 2026-12-01)

The exact steps to go from a fresh install to a rendering content site, with the traps called out. Verified end-to-end on core 1.6.1.

1. **Install ezyarticle** (all 3 lanes) **and an ezyarticle-aware theme** — `freestyle` (general), `ezyblog` (blog), or `consulting`. Installing ezyarticle alone gives you the engine but **no rendering**.
   ```
   ezy dev install-plugin ezyarticle --dir <site>
   ezy dev install-plugin freestyle --dir <site>
   ```
2. **Verify the theme jars landed in the right place.** They must be at `web/themes/<theme>/lib/*.jar` — **not** nested deeper. If you see `web/themes/<theme>/<theme>/lib/*.jar` (double-nested), move the jars up one level and remove the empty nested dir; the classpath glob `web/themes/<theme>/lib/*` will otherwise match nothing, the fragment config never loads, and **every page (even the error page) 500s on null `commonFragments`**. This is the single most likely failure.
3. **Ensure exactly one theme is active.** `.runtime/web/themes.txt` can end up with several `active:true` entries — the platform tolerates it and the first correctly-configured one wins, but it is fragile. Deactivate the stock `welcome` theme via `POST /api/v1/projects/welcome/deactivate` (body `{}`) so your content theme is the sole active one.
4. **Restart the web lane** so the classpath re-scan picks up the theme jars (a full restart is safest; the in-process restart scan can be lossy — see open question #62). Confirm in `logs/web-server.log` that the `WebRegisterPageUriPatternHandlersConfig` skip warning is **gone**.
5. **Create content** through the admin UI (`/ezyarticle/posts/create`) or API. Then verify:
   - `GET /` → 200, themed home page (not the 5000-byte catch-all)
   - `GET /posts` → 200 list · `GET /posts/{slug}` → 200 your post · `GET /pages/{slug}` → 200 your page
   - **Probe-safety:** the catch-all returns HTTP 200 HTML for unmatched paths — always check the `<title>` / byte size, never trust a bare 200.

**No manual fragment-content seeding is required** — once the theme is correctly installed, home/posts/pages render out-of-the-box.

**Traps hit during verification (so you don't):**
- *Theme installer health-check chicken-and-egg:* the installer hits `/` after activating and **aborts if it 500s** — which it does when the jars are misplaced. A failed install health-check does not mean the theme is broken; check the jar layout first.
- *The stock `welcome` theme is a marketing placeholder, not a CMS theme* — it supplies no fragment contract, so with only welcome active you get zero content routes.
- *Language switching is cookie-based:* the `lang` cookie selects the translation (site-default when absent); the `?language=` query param does nothing. A language switcher must set the cookie.

---

## Complete endpoint inventory

Runtime-extracted from live `/management/apis` on both lanes, deduplicated. Admin mount prefix `/ezyarticle/api/v1/` (API) and `/ezyarticle/` (views); web lane at `/api/v1/` + root view paths. **Admin API: 135 routes. Admin views: 33. Web (with theme): 28.**

### Posts — admin API (the core, ~30 routes)

| Method+Path | Purpose |
|---|---|
| `GET /posts` | list/search posts (rich filter set: author, type, status, term, priority, keyword) |
| `POST /posts/add` · `PUT /posts/{id}` · `GET /posts/{id}` · `DELETE /posts` | post CRUD. **Verified contract:** only `title`+`content` required (omitting either → `500` not a clean `400`); `postType`/`contentType`/`slug` auto-default; **`status` defaults to DRAFT — pass `status:"PUBLISHED"` for public visibility**. Minimal working body: `{"title":"X","content":"<p>..</p>","contentType":"HTML","status":"PUBLISHED"}` |
| `POST /posts/save-simply` | simplified creation — **⚠ 500s even on valid payloads as of 1.5.8; use `/posts/add` instead** |
| `GET /post-by-slug/{slug}` · `.../web-uri` | fetch by slug; resolve public URL |
| `PUT /posts/publish` `/unpublish` `/status` `/type` `/content-type` `/comment-status` | bulk state transitions |
| `DELETE /posts/trash` · `PUT /posts/trash/restore` · `GET /posts/trash` | soft-delete lifecycle |
| `PUT /posts/{id}/priority` | ordering |
| `POST /posts/{id}/duplicate` | clone (with `duplicatePostI18ns`) |
| `POST /posts/{postId}/create-product` | convert a post into a commerce product — **CMS→commerce bridge** |
| `PUT /posts/{id}/children/add` · `DELETE /posts/parent` | post hierarchy |
| `DELETE /posts/{postId}/languages/{code}` | remove a translation |
| `GET /posts/search-by-keyword-in-title` | title search |

### Post histories / slugs / scheduling — admin API

`GET/POST /posts/{id}/histories` · `POST /posts/{id}/history` · `GET /post-histories/{id}` (versioning) · `GET /posts/slug-histories` · `GET/PUT /posts/uri-patterns[/{id}]` (slug/URI management) · `POST/DELETE /posts/{id}/schedule` · `GET /post-schedules` (scheduling)

### Post meta / media / authors / relationships — admin API

`POST /posts/{id}/meta/add` · `PUT/DELETE /post-meta/{id}` · `GET /posts/{id}/meta-list` · `GET/PUT /posts/{postId}/medias` · `PUT/DELETE .../medias/{mediaId}` · `GET /posts/{id}/user-authors` · `POST /posts/{postId}/user-authors/{userId}/add` · `POST/DELETE /posts/{id}/related-posts/{relatedPostId}[/add]`

### Terms — admin API (~15 routes)

`GET /terms` `/search` `/suggest` `/term-names` · `POST /terms/add` `/add-or-update` · `GET/PUT/DELETE /terms/{id}` · `PUT /terms/{id}/display-order` `/featured-image` `/status` `/private` `/unprivate` · `PUT /terms/{id}/languages/{language}` (term i18n) · `POST /terms/{id}/posts/add` · `DELETE /terms/{id}/posts` · `GET/PUT /terms/{termId}/medias` + media item ops · `GET /post-by-slug/{slug}/terms`

### Comments + entity discussions — admin API

`GET /comments` · `GET/PUT/DELETE /comments/{id}` · `PUT /comments/status` · `DELETE /comments/trash` · `PUT /comments/trash/restore` (public-comment moderation) · `POST /entity-comments/add` · `GET /entity-comments[/admins]` · `GET /entity-comments/entities/{entityType}/{entityId}/count` · `GET/PUT/DELETE /entity-comments/{discussionId}` · `POST .../comments/add` · `PUT .../resolve` `/reopen` (internal review threads)

### Menus / fragments / personalized — admin API

`GET /menus` · `POST /menus/add` · `GET/PUT/DELETE /menus/{id}` · `PUT /menus/{id}/data` · `GET /pages/fragments` · `GET /pages/{pageName}/fragments/{fragmentName}` (fragment contract) · `GET /personalized-contents` · `GET /personalized-feeds` (feed inspection)

### Misc admin API

`POST /convert-content` · `POST /editorjs-json-to-html` · `GET /editorjs/extract-url` (oEmbed/link extraction) · `PUT /settings` · `PUT /admins/{username}/allow-access-all-posts` (RBAC escape hatch) · custom-links CRUD · data-mappings + data-metas (generic key-value/meta on any data type) · system-data-tags family · templates search/suggest · template-explorer family

### Admin views (33 — the CMS UI)

`/ezyarticle/posts` `/posts/create` `/posts/{id}` `/posts/{id}/edit` `/posts/{slug}/preview` `/posts/trash` `/posts/uri-patterns` · `/pages` `/pages/create` `/pages/{id}` `/pages/{id}/edit` `/pages/fragments` `/pages/template-explorer` `/pages/trash` · `/comments` `/comments/{id}/edit` `/comments/{id}/preview` · `/menus` `/menus/{id}` · `/terms` `/terms/{id}` · `/personalized-contents` · `/post-schedules` · `/settings`

### Web lane (28 with theme — see catch-all finding)

| Method+Path | Purpose | Auth |
|---|---|---|
| `GET /posts` · `GET /posts/{slug}` | post list + details pages | no |
| `GET /posts/{slug}/preview` | preview | management-port/login separated — not ordinary anonymous web proof |
| `GET /pages/{slug}` · `GET /{slug}` | page rendering (catch-all slug route) | no |
| `GET /pages/{slug}/preview` | page preview | management-port/login separated — not ordinary anonymous web proof |
| `GET /search` | search page | no |
| `GET /api/v1/posts` `/recent` `/{slug}` | post JSON feed | no |
| `GET /api/v1/posts/{postId}/content` | post content | yes |
| `GET /api/v1/posts/{postId}/meta/{metaKey}` | public meta read | no |
| `POST /api/v1/posts/{id}/authenticate` | password unlock | no |
| `GET /api/v1/posts/{postId}/comments` `/comment-pagination` | comment read | no |
| `POST /api/v1/posts/{postId}/comments/add` | comment submit | no (gated by settings) |
| `DELETE/POST /api/v1/posts/{postId}/comments/{commentId}` `[/update|/content]` | comment edit/delete | yes |
| `GET /api/v1/comments/recent` | recent comments | no |
| `GET /comments/{id}/preview` | comment preview | management-port/login separated; authenticated admin preview can render stored active HTML |
| `GET /api/v1/terms` `/activated-term-list` | term feeds | no |
| `POST /api/v1/terms/search-keywords/recognize` | keyword recognition | no |
| `POST /api/v1/convert-content` · `/api/v1/editorjs-json-to-html` · `/ezyarticle/api/v1/editorjs-json-to-html` | content tooling | no |
| `GET /api/v1/i18n-messages` | client i18n strings | no |

*(With only the stock `welcome` theme, the web lane collapses to 6 registered routes: the two `editorjs`/`convert-content` tooling endpoints, `i18n-messages`, `authenticate`, and `comment-preview`. No content routes. Registration in `/management/apis` is not the same as normal-port reachability for management controllers; verify actual status/login behavior.)*

---

## Entity model — 14 tables, with relationships

Extracted from dev `information_schema` (key columns; indexes in parentheses). Platform-standard style: **no FK constraints** — logical references by id validated at the service layer. Composite covering indexes are heavily optimized for pagination (`index_type_status_priority_published_at_id` etc. — keyset pagination over filtered post lists).

**Content core:**
- **`ezyarticle_posts`** (20 cols) — PK `id`, UNIQUE `slug`. One row per content item regardless of type: `post_type` (21 values), `title` (varchar 1200), `content`/`shorted_content`/`summary` (mediumtext), `content_type` (HTML/EDITOR_JS_JSON/...), dual authorship `author_admin_id`+`author_user_id`, `parent_id` hierarchy, `featured_image_id`, `status` (default PUBLISHED), `comment_status` (default CLOSE), `priority`, `password` (nullable — presence = protected), `comment_count` denormalized counter, timestamps + `published_at`.
- **`ezyarticle_posts_i18n`** (7) — `post_id` (MUL) + `language` + translated `title`/`content`/`shorted_content`/`summary`. **Row-per-language** — translations are separate rows keyed on `(post_id, language)`, so a post can carry N translations with the base row as the default language.
- **`ezyarticle_post_histories`** (21) — full revision snapshots: `post_id` (MUL), `post_parent_id`, `title`, `content`, `language`, `status`, `updated_by_admin_id/user_id`, `notes`, `published_at`. Every save can snapshot — content versioning is structural.
- **`ezyarticle_post_meta`** (6) — `post_id` (MUL) + `meta_key` (MUL) with a **typed value triple**: `meta_value` varchar(300), `meta_number_value` bigint, `meta_text_value` mediumtext — small/large/numeric meta without serialization hacks.
- **`ezyarticle_post_medias`** (5) — `post_id` + `feature` (default COVER) + `media_id` + `display_order` — ordered media per named feature slot.
- **`ezyarticle_post_schedules`** (9) — `post_id`, `post_status` (target state), `issue_at` (indexed — the firing time), `status`, creator ids.

**Taxonomy + navigation:**
- **`ezyarticle_terms`** (13) — `name`+`slug`+`term_type` (default CATEGORY), `parent_id` hierarchy, `featured_image_id`, `description`, `display_order`, dual creator ids. The taxonomy backbone (categories/tags/custom types via `ezyarticle_additional_term_types`).
- **`ezyarticle_post_terms`** (5) — `post_id`+`term_id` join (both MUL) + `display_order` + `status` (default ADDED). Many-to-many post↔term.
- **`ezyarticle_term_medias`** (5) — term↔media mirror of post_medias.
- **`ezyarticle_menus`** (11) — `name` UNIQUE-ish (MUL), `menu_type`, `parent_id`, `display_order`, `status`.
- **`ezyarticle_menu_items`** (14) — `menu_id`+`parent_id` (nested items), `menu_item_level`, **polymorphic link**: `link_type` + `link_id` (point at a post/term/etc.) OR `custom_link` (free URL), `link_text`, `order_value`, `status`.

**Engagement:**
- **`ezyarticle_comments`** (14) — `post_id` (MUL), `comment_type` (default COMMENT — polymorphic, extensible via settings), `status` (moderation state), threaded `parent_id`, dual authorship + guest identity (`author_name/email/url` for anonymous comments), `content_type`.
- **`ezyarticle_personalized_feeds`** (10) — **polymorphic subscriber**: `for_entity_type`+`for_entity_id` (live data: `guest`, `ezy_users` — feeds are not user-only), `status` (IDLE/...), `last_read_at`, `refill_requested_at`, `last_refilled_at`, `source_page_tokens` (refill cursors).
- **`ezyarticle_personalized_contents`** (10) — feed entries: `for_entity_type`+`for_entity_id` (the subscriber) pointing at `content_entity_type`+`content_entity_id` (the content — polymorphic, can be posts or anything), `source` (default MANUAL), `priority`, `status` (default NEW).

**Relationship map:** `posts` 1—N `posts_i18n`/`post_histories`/`post_meta`/`post_medias`/`post_schedules`/`comments` · `posts` N—M `terms` via `post_terms` · `menus` 1—N `menu_items` (which polymorphically reference posts/terms) · `personalized_feeds` 1—N `personalized_contents` (both polymorphic on entity type) · everything user/admin-linked by bare id (no FK).

---

## Integration surfaces

- **Admin APIs:** the full inventory above — automation-complete for external CMS sync, content migration, moderation tooling, feed ops, scheduling.
- **Web APIs:** post/term/comment JSON feeds + content tooling — the headless-content sliver for SPAs or external consumers (theme-dependent for HTML).
- **Socket lane:** corrected 2026-12-10 — internal event-handler names exist (`fetch_post_by_id`, `check_post_exists_by_id`, `ezyarticle_get_page_fragment_map`), but the 1.5.9 socket jar is effectively empty and `allowRequest()` is false, so direct socket-client access is not proven.
- **Settings keys (35, prefix `ezyarticle_`):** editor selection (`post_editor`/`page_editor`/`comment_editor`), comment policy (`comment_enable`, `must_authenticate_to_comment`, `max_comment_per_post`, length caps), search behavior (`searchable_post_types`, `allow_recognize_search_keyword`, `search_by_like_operation`), type extensibility (`additional_post_types`, `additional_page_types`, `additional_term_types`, `additional_post_statuses`, `additional_comment_types`), personalization (`personalized_feed_post_types`, `personalized_feed_source_weights`), templates (`page_preview_template`, `post_preview_template`), metadata schema (`post_metadata_schema`, `post_metadata_can_be_retrieved`), short-content generation (`max_short_content_length`). **`PUT /ezyarticle/api/v1/settings` updates them.** (Note one typo key shipped in production: `ezyartile_allow_log_ezyfunction_exception`.)
- **Data appenders (16 ezyarticle ones):** indexing (`post_link`, `post_title_index`, `terms_index`, `tagged_system_data_index` — all ON by default), personalization (`personalized_shared_feed_refill` ON; `personalized_feed_refill`, cleanup appenders OFF), counters (`term_published_post_count`, `published_post_children_count`), scheduling (`schedule_post_status_appender` OFF), short-content (`shorted_post_content`). Managed via `/api/v1/settings/data-appenders/{name}/start|stop|restart|reload`.

## Composable behaviors — the function-event extension mechanism

**This is the canonical example of the platform's function-event pattern.** ezyarticle ships **27 `WebGet*EzyFunctionEventHandler` / `WebCheckPostExists*` extension points** on the web lane, each paired with a `...SchemaFetcher` that describes its contract. Themes and other plugins invoke these as *ezyfunctions* inside templates (the `ezyfunctions` model attribute) to inject content-query behavior without touching ezyarticle's code.

Verified handlers (web jar): `get_latest_published_posts_by_type` (params `postType`, `language`, `limit`), plus families for — `GetActivatedTermBySlug`/`ByTypeAndSlug`, `GetActivatedTermsByType`, `GetLatestPublishedPostsByType`/`ByTermId`, `GetNext/PreviousPublishedPostByPriority`/`ByMetaAndPriority` (post pagination for prev/next navigation), `GetPostById`/`BySlug`/`IdBySlug`/`SummaryBySlug`/`TitleById`/`TitleBySlug`, `GetPostAuthorsByIdOrSlug`, `GetPostMeta`, `GetPostPagination`, `GetPostsByMenuName`/`ByTermId`/`ByTermTypeAndSlug`, `GetTermPagination`, `GetTermsByMenuName`, `GetUserAuthorByUuid`, `GetAuthorAvatarByUuid`/`UserAvatarByUuid`/`AdminAvatarByUuid`. Each handler validates params (e.g. `post type is required`) and queries via the service layer.

**How a theme uses it:** freestyle registers additional handlers (`WebRandomSameTermsPostsByPostId...`, `WebGetMostViewPostsByAuthorUserId...`, `WebGetChildrenListBySlug...`) — proving the mechanism is **open for extension**: a theme/plugin contributes its own function-event handlers alongside ezyarticle's and they compose in templates. The view-decoration chain (`decoratePostsView`, `decoratePostDetailsView`) and `ViewSchema`/`ViewSchemaFetcher` interfaces formalize what data each template receives.

**The page-fragment contract is the other composition axis** (and the source of the theme coupling): a theme's `PageFragmentConfig` calls `PageFragmentManager.registerFragmentNames(...)` declaring which fragment slots its templates implement (`post_details: [container, content]`, etc.). ezyarticle then injects the matching content fragments at render time. This is why a non-aware theme leaves the controllers unloadable — the contract is unsatisfied.

**Dependency direction:** ezyarticle depends on nothing outside the platform core for its engine; themes depend on ezyarticle (`dependencies=ezyarticle` in `module.properties`); ecommerce events reference ezyarticle posts for rich descriptions (`description_post_id`); ezymail presumably uses posts for templates. Content is the leaf layer everything else builds on.

## Known gaps + open questions

- **Markdown is not rendered by ezyarticle** — `convert-content` echoes MARKDOWN unchanged (verified live) while doing mustache-style `{{var}}` parameter substitution. Real MD→HTML requires the separate `markdown` plugin. Builders must not assume convert-content renders Markdown; more importantly, exact `JAVASCRIPT`/`THYMELEAF` content types are server-side execution/rendering, not mere substitution. (corrected 2026-12-10)
- ~~Does ezyarticle render content out-of-the-box~~ — **resolved 2026-12-01: NO without an aware theme.** See the catch-all finding. This is the platform's biggest onboarding trap.
- ~~Post password hash scheme~~ — **resolved 2026-12-01 (VERIFIED-ARTIFACT): BCrypt via the platform `PasswordManager`.** `EzyArticleModelToEntityConverter` calls `PasswordManager.hashPassword` (BCrypt, `hashpw`/`gensalt` — same as ezyiot) immediately before `setPassword`. The 32-char hex seen in a seeded DB row was a manual MD5 inserted via direct SQL (bypassing the save flow), NOT real platform output. Protected posts are strongly hashed, not reversible. See OQ-64.
- ~~EditorJS list-item rendering~~ — **resolved 2026-12-01: works correctly.** List items must use the object form `items:[{"content":"apple"}]`; plain-string items (`items:["apple"]`) render as empty `<li>`. A payload-shape gotcha for API consumers, not a renderer bug.
- ~~`?language=` runtime switching~~ — **resolved 2026-12-01 (VERIFIED-DEV): row-based i18n renders at runtime, driven by the `lang` COOKIE, not the query param.** `lang=en` → English base, `lang=vi`/absent → vi (the site default), `lang=fr` (no translation) → falls back to base. `?language=`/`?lang=` params and `Accept-Language` have NO effect. The base post row is the default-language content; `posts_i18n` holds other languages. A language switcher must set the `lang` cookie. See OQ-65.
- ~~Q&A subsystem (QUESTION/ANSWER/REPLY)~~ — **resolved 2026-12-01 (VERIFIED-ARTIFACT+route): REAL web-lane subsystem, NOT turnkey.** `QuestionController` serves `GET /questions` (list) + `GET /questions/{slug}` (details) with full services/validators/pagination — but zero admin-lane UI and zero shipped templates (views are theme-supplied). Live: `/questions` registers (200) but renders not-found under freestyle because freestyle doesn't implement the `questions/*` templates. It is infrastructure the paid `stackask` builds on, not a turnkey free Q&A. See OQ-66.
- ~~Freestyle home-page `commonFragments` 500~~ — **resolved 2026-12-01 (VERIFIED-DEV): NOT a seeding problem — a broken jar layout.** The jars were nested in `freestyle/freestyle/lib/` so the classpath glob matched nothing. With jars correctly in `freestyle/lib/`, `/` renders with zero manual seeding. See OQ-67 and the correction note in the catch-all section above.
- Socket-lane client verification (connecting a real socket client) — platform-wide gap, not ezyarticle-specific.

## Evidence log — 2026-12-01

1. **Complete route extraction:** admin lane 168 ezyarticle handler routes (135 API + 33 view) from live `/management/apis` on `:9190`; web lane 28 routes with freestyle vs 6 with welcome-only, from `/management/apis` on `:8180`. Full inventories above.
2. **Catch-all experiment (bidirectional):** welcome-only → `/posts` = 200/5000-byte catch-all, 6 routes, `WebRegisterPageUriPatternHandlersConfig` skip warning in `web-server.log`; freestyle present → `/posts` = 200/14492 bytes, 28 routes, warning gone. Reverting to welcome-only reproduced the catch-all exactly. Classpath of the running web process confirms `web\themes\freestyle\lib\*` is loaded regardless of active flag.
3. **Schema extraction:** 14 tables, column/index detail from dev `information_schema` — entity model above. Live counts at verification: 3 posts, 1 i18n row, 1 menu, 2 personalized feeds.
4. **Live probes:** `POST /api/v1/editorjs-json-to-html` → 200 HTML (list items render with object-form `items`); `POST /api/v1/convert-content` → mustache `{{name}}`→`World` substitution works, MARKDOWN echoed unchanged, empty EditorJS→`""`; `POST /api/v1/posts/1/authenticate` wrong pw → `400 {"password":"invalid"}`; `POST /api/v1/posts/1/comments/add` guest on CLOSE post → `403 {"postComment":"notAllowed"}`; `GET /api/v1/posts` → JSON list of seeded posts; `GET /api/v1/posts/deep-dive-test-post` → full post JSON; `GET /ezyarticle/api/v1/pages/fragments` → 20-page/37-slot fragment map; `GET /ezyarticle/api/v1/personalized-feeds` → polymorphic `guest`/`ezy_users` rows; `/api/v1/settings/data-appenders` → refill/index appender states.
5. **Bytecode analysis (javap):** `PostType` (21 values), `PostI18nService` methods, `PostAuthenticationValidator` (PasswordManager + cookie token flow), 27 web function-event handlers, socket event names (`fetch_post_by_id` etc.), 35 settings keys, `WebConverterContentRequest` fields, freestyle `PageFragmentConfig` fragment registrations — jars `ezyarticle-{admin,web,socket}-plugin-1.5.8.jar`, `ezyarticle-sdk-1.5.8.jar`, `freestyle-theme-0.3.0.jar`, `freestyle-sdk-0.3.0.jar`.
6. Test content initially seeded directly via SQL (post id 1, page id 2, protected post id 3, vi translation).
7. **`posts/add` contract settled 2026-12-01 (follow-up, correcting an earlier wrong claim):** the endpoint **works** — the earlier "all payloads 400" was a measurement error. The minimal contract is just **`title` + `content`** (both required; omitting either → `500 PersistenceException` from the DB NOT-NULL constraint, not a clean 400). Everything else has working defaults: `postType`→POST, `contentType`→HTML, and critically **`status` defaults to DRAFT — you must pass `status:"PUBLISHED"` for the post to be publicly visible**. Verified end-to-end: `POST /ezyarticle/api/v1/posts/add` with `{"postType":"POST","title":"API Test","content":"<p>hi</p>","contentType":"HTML","status":"PUBLISHED"}` → 200 with the created post JSON, and the post then renders at `/posts/{slug}` with its real `<title>` (not catch-all). Auto-slug generated from the title when omitted (`api-test-5`). So programmatic content creation/migration works fully over the admin API. (Note `POST /posts/save-simply` 500s even on valid-looking payloads — use `/posts/add`.) This also means content seeding/promotion does NOT require direct SQL — the API is sufficient.

[Back to the plugin index](README.md)
