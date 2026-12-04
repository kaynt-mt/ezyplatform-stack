# freestyle — the reference theme implementation

The platform's general-purpose theme — what most EzyPlatform sites actually render with — plus
per-page/per-post display settings in the admin. Freestyle is the **canonical reference for how
platform themes work**: understanding freestyle is understanding the theme system itself. Custom
themes should copy its architecture.

> **Foundation first (the leverage rule).** The *authoring* side of themes — how to write fragments,
> light/dark tokens, server-rendered menus, language switching — is documented in the maintainer's
> [`ezy-author`](../../skills/upstream/ezy-author/SKILL.md) skill and its
> [`authoring-patterns.md`](../../skills/upstream/ezy-author/references/authoring-patterns.md) reference,
> and the *build* workflow in [`ezy-develop`](../../skills/upstream/ezy-develop/SKILL.md). Read those
> first for how to author and build a theme. **This document does not re-teach that.** Its contribution
> is the verified *mechanism* layer the maintainer does not document: how a theme is actually packaged,
> scanned, activated, and wired into rendering at runtime — the part you need when a theme fails to
> load, when you integrate a plugin with it, or when you want to know what a theme can actually do.

- **Marketplace version on core 1.6.1:** `0.3.0` (admin-plugin + theme) · **Verified:** 2026-11-30 —
  activated as the sandbox's running theme (every web-lane probe in the program rendered through it).
  Deepened 2026-12-02 from the dev-site artifact. Dependency: ezyarticle.
- **Method:** dev-first — freestyle has been the live rendering layer of every web probe in the
  verification program; artifact scan of the installed theme on the dev-site folded in.

> **Core 1.6.3 live note:** with only freestyle active, `/` returned HTTP 200 and the full sandbox exposed 934 web routes, but the delivered root HTML contained unresolved `${...}` markers including `${content}` and `${title}`. These may be intentional client-side template placeholders or true rendering defects; inspect before promising a clean render.

---

## 1. How a theme is packaged — the two-jar split

A theme is **not** just templates. On disk under `web/themes/<theme>/` it is:

```
freestyle/
├── module.properties          # theme descriptor
├── lib/
│   ├── freestyle-sdk-0.3.0.jar     # the SHARED contract jar (8 classes)
│   └── freestyle-theme-0.3.0.jar   # the theme implementation jar (48 classes)
└── resources/
    ├── templates/             # Thymeleaf: fragments/ + account/ + posts/ + pages/ + home-*.html …
    ├── static/                # css/ + js/ + images/
    └── messages/              # messages.properties + messages_vi + messages_ar …
```

**The `lib/` jar-layout is load-bearing and is the single most important operational fact about themes:**
jars must sit **directly** under `web/themes/<theme>/lib`. If they end up one level too deep (a nested
`lib/lib/` from a mis-extracted zip) the web lane boots *without error* but silently skips the theme's
classes — and the symptom surfaces far away (ezyarticle pages failing to render because the
theme-coupled beans were never created). This is the trap documented in
[ezyarticle.md — the catch-all/root-cause mechanism](ezyarticle.md) and
[troubleshooting.md](../troubleshooting.md). **Verified on the dev-site 2026-11-30.**

### SDK jar vs theme jar — the separation of concerns

| Jar | Classes | Holds |
|---|---|---|
| `freestyle-sdk` | 8 | the **shared contracts** other modules compile against: `FreestyleConstants`, `LayoutStyle`, `MenuPosition`, `AdditionalPostSettingsModel`, `FreestylePostService`, `FreestyleSettingService`, `PageFragmentConfig` |
| `freestyle-theme` | 48 | the **implementation**: 15 controllers, 5 function-event handlers + 1 function-schema fetcher, converters, repos, services, validators, views |

This split is the reuse contract: the **SDK jar is the stable surface** — a plugin or an admin module
that wants to read freestyle's per-post settings or layout constants depends on the SDK jar, not on the
theme internals. When you build a custom theme, replicate this: keep constants/models/services that
others consume in a thin SDK artifact, keep controllers/views in the theme artifact.

---

## 2. How a theme renders — fragments, controllers, function handlers

Freestyle renders through three cooperating mechanisms, all verified in the artifact:

### Template fragments (the composition layer)
`resources/templates/fragments/` holds the reusable page regions; page templates
(`home-default.html`, `page.html`, `posts/`, `pages/`, `account/`, `orders/`) compose them. This is the
platform's theme-fragment pattern — the same pattern the maintainer's `ezy-author` reference documents
from the *authoring* side (`theme`/`header`/`footer` fragments with `head`/`content`/`foot` regions).
Freestyle is the in-the-box exemplar of that pattern.

### Web controllers (15 in the theme jar)
The theme ships its own controllers — it is not passive HTML. Verified classes include
`FreestyleHomeController` (the storefront entry `GET /`), `FreestylePageController`,
`FreestylePostController`, `FreestylePostManagementController`, `FreestyleErrorController`. **The theme
consumes content through its own API layer** rather than the page template pulling everything.

### Function event handlers — the non-obvious extension point (5 functions + 1 schema fetcher, exact reference verified 2026-12-03)
This is the part that makes themes *behavioral*, not just presentational. Freestyle registers
template-callable functions through the platform's **event mechanism**. Correction to the earlier
"6 verified": bytecode inventory shows **exactly 5 `*EzyFunctionEventHandler` classes + 1
`*EzyFunctionEventSchemaFetcher`** — the 6th was the schema fetcher (OQ-90).

Each handler extends `EzyArticleFunctionEventHandler`, whose `getEventName() = "ezy_function_" + getFunctionName()`.
The string you pass to `ezyfunctions.call('<name>', ...)` is the `getFunctionName()` literal. **Copy-paste reference:**

| function name string | required arg | optional args (default) | returns |
|---|---|---|---|
| `get_children_list_by_slug_sort_by_priority_asc_id_asc` | `slug` | `language`(null), `skip`(0), `limit`(0) | child posts of the slug's post, priority asc/id asc |
| `get_post_title_and_children_by_menu_name` | `menuName` | `language`, `limit`, `limitChildren`, `limitTerm` | navigation hierarchy (titles + children) for the menu |
| `get_most_view_posts_by_author_user_id` | `userId` (long) | `parentId`, `language`, `limit` | most-viewed posts of author |
| `get_most_view_posts_by_author_user_uuid` | `uuid` | `parentId`, `language`, `limit` | same, keyed by author uuid |
| `random_same_terms_posts_by_post_id` | `postId` (long) | `postType`/`postTypes`, `language`, `limit`, `limitTerm` | related-posts list |

Only `random_same_terms_posts_by_post_id` ships a self-describing schema (`...SchemaFetcher`) with copy-paste
usage examples; for the other four the table above (bytecode-extracted) is the authoritative reference. Args are
passed as a `Map` — the schema fetcher's documented example form:
`ezyfunctions.call('random_same_terms_posts_by_post_id', '{postId:' + post.id + ', limit:5, limitTerm:1}')`.
**[UNVERIFIED]:** the browser-side `ezyfunctions` JS→event-bus bridge mechanism is not in the freestyle/ezyarticle
jars — freestyle's own templates render navigation server-side via view decorators; these functions are offered
for owner-authored custom pages/fragments.

**Per-post/page menu assignment (`AdditionalPostSettingsModel`)** — the payload behind
`PUT /freestyle/api/v1/posts/{id}/settings` and `/pages/{id}/settings` (admin-side, `204`, gated by
`post_management`/`page_management` feature) is a flat 3-field schema: `menuId` (long), `menuPosition` +
`menuPositionOnMobile` (enum `TOP/RIGHT/BOTTOM/LEFT`, nullable/empty-string clears). Persisted as ezyarticle
post meta keys `menu_id`/`menu_position`/`menu_position_on_mobile`. So assigning content into the menu system
is a plain 3-field PUT — scriptable in bulk with plain HTTP, no DB writes.

**Why this matters for integration:** because these are *event handlers*, a plugin can register its own
function handlers and augment what any freestyle-based theme can render **without touching the theme**.
This is the cleanest plugin↔theme integration surface — and it is the same mechanism ezyarticle uses to
couple itself to an aware theme (the root cause behind the catch-all behavior). If you build a custom
theme, these handlers are how you expose related-posts / most-viewed / menu logic to templates — extend
`EzyArticleFunctionEventHandler`, implement `getFunctionName()` + `doHandleEventData(Map)`, optionally ship
a schema fetcher; registration is automatic under `ezy_function_<yourName>`.

---

## 3. Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Full-site theme rendering | ✅ live | every web probe of the program (18080) rendered through freestyle — posts, pages, account flows; zero Thymeleaf errors observed |
| Two-jar packaging (SDK + theme) | ✅ artifact | `freestyle-sdk-0.3.0.jar` (8 classes) + `freestyle-theme-0.3.0.jar` (48 classes) directly under `lib/` — **dev-site 2026-12-02** |
| Fragment composition architecture | ✅ artifact | `templates/fragments/` + page templates (`home-default`, `page`, `posts`, `pages`, `account`, `orders`) — the reference fragment pattern |
| **Per-page/per-post display settings** | ✅ routes | `PUT /freestyle/api/v1/pages/{pageId}/settings` + `PUT .../posts/{postId}/settings` + `PUT .../settings` — admin-controlled per-content display customization beyond global theme settings |
| Content APIs for theme rendering | ✅ routes | `GET /freestyle/api/v1/posts/{slug}/children` `/shorted-posts` `/shorted-posts-by-ids` `/users/{uuid}/shorted-posts` — navigation hierarchies, list rendering (shorted = summary-shaped), author archives |
| **Theme function event handlers** | ✅ artifact | 6 verified `...EzyFunctionEventHandler` classes (related-posts, most-viewed-by-author, menu hierarchies) — themes ship behavior through the event mechanism |
| RTL support | ✅ artifact | `styles.rtl.css` ships in the theme |
| i18n bundles | ✅ artifact | `messages.properties` + `messages_vi` + `messages_ar` — the theme carries its own translatable strings |
| Own data | ❌ none | zero tables — settings live in core stores; content is ezyarticle's |

---

## 4. Complete endpoint inventory

**Admin API (4):** `PUT /freestyle/api/v1/settings` · `PUT /freestyle/api/v1/pages/{pageId}/settings` ·
`PUT /freestyle/api/v1/posts/{postId}/settings` · admin settings page `GET /freestyle/settings`

**Theme web APIs (5):** `GET /freestyle/api/v1/posts/{slug}/children` ·
`GET /freestyle/api/v1/shorted-posts` · `GET /freestyle/api/v1/shorted-posts-by-ids` ·
`GET /freestyle/api/v1/users/{uuid}/shorted-posts` · `GET /` (home controller — the storefront entry)

Plus template/static assets: ~8 template areas, css ×3 (incl. RTL), js, images, i18n ×3 languages.

---

## 5. Entity model

No own tables — pure presentation layer. Configuration persists through core settings mechanisms
(`AdditionalPostSettingsModel` in the SDK jar shapes the per-post settings payload); content lives in
ezyarticle. This is why freestyle has zero migration surface of its own.

---

## 6. Integration surfaces + composable behaviors

- **The reference theme implementation** — copy this architecture for custom themes: fragment
  composition, function event handlers, per-content settings, API-backed rendering, the SDK/theme jar
  split. The maintainer's `ezy-author`/`ezy-develop` skills build on these primitives.
- **Function event handlers are the cleanest plugin↔theme extension point** — register your own
  `...EzyFunctionEventHandler` to expose new template-callable functions to any freestyle-based theme
  without touching the theme's code.
- **Per-page/per-post settings APIs mean display customization is scriptable** — bulk operations,
  migrations, and per-content layout control can be driven through the REST surface.
- **The SDK jar is the compile-time contract** — depend on `freestyle-sdk`, never on the theme jar's
  internals.

---

## 7. What the corpus verified that the maintainer does not document

This is the value-add layer — the mechanism truths established by evidence, not in any maintainer skill:

- **The `lib/` jar-layout trap and its silent-skip failure mode** — boots clean, fails far away.
- **The scan/boot interaction** — the web lane's boot scan can miss theme classes in a way the admin
  lane does not (see [troubleshooting.md](../troubleshooting.md) — cold-boot vs in-process divergence).
- **Theme function handlers as the ezyarticle theme-coupling mechanism** — the reason ezyarticle needs
  exactly one correctly-installed aware theme (see [ezyarticle.md](ezyarticle.md)).

---

## 8. Known gaps

- The exact per-page/per-post settings schema (`AdditionalPostSettingsModel` fields — what's
  customizable) — class confirmed present in SDK jar, fields unextracted ❓.
- Menu/navigation management — where menus are defined and how `menuId` links (see maintainer gotcha
  #6) — partially documented upstream, the freestyle-specific wiring unextracted ❓.
- RTL coverage completeness — `styles.rtl.css` exists; which components actually flip unverified ❓.
- The full list of template-callable function *names* the 6 handlers expose (the strings templates use
  in `ezyfunctions.call(...)`) — unextracted ❓.

## Evidence log

- **2026-11-30** — live rendering: freestyle served every web-lane probe without template errors; route
  extraction of the admin/theme API surface.
- **2026-12-02** — dev-site artifact scan: two-jar `lib/` layout confirmed; SDK jar 8 classes /
  theme jar 48 classes; 6 function-event handler classes named; 15 controllers; templates/static/messages
  structure enumerated; i18n ×3 confirmed.

[Back to the plugin index](README.md)
