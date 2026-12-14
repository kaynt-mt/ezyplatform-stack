# freestyle — behavioral reference theme + admin settings plugin

Freestyle is the platform's general-purpose ezyarticle-aware theme **and** an admin settings plugin. It is not passive templates: it re-exposes inherited ezyarticle public controllers, adds public content APIs, writes shared settings/post-meta state, and intentionally renders active HTML in trusted regions.

> **Foundation first (the leverage rule).** Use the maintainer's [`ezy-author`](../../skills/upstream/ezy-author/SKILL.md), [`ezy-develop`](../../skills/upstream/ezy-develop/SKILL.md), and [`ezy-verify`](../../skills/upstream/ezy-verify/SKILL.md) skills for authoring/build/preview workflows. This document adds the verified mechanism and risk layer those skills do not document.

- **Marketplace version:** `0.3.0` on core 1.6.x · **deep-dived:** 2026-12-11 · dependency: `ezyarticle`
- **Evidence:** exact zip/bytecode decomposition + disposable sandbox runtime + real browser controls
- **Independent cross-check:** unavailable; artifact/runtime child sessions were blocked by `out_of_quota`
- **Deep-dive:** [freestyle deep-dive](../research/freestyle-deep-dive-2026-12-11.md)

## 1. What freestyle actually is

On disk a correctly installed theme keeps jars directly under `web/themes/freestyle/lib/`:

- `freestyle-sdk-0.3.0.jar` — 8 shared-contract classes
- `freestyle-theme-0.3.0.jar` — 48 implementation classes

The admin plugin jar adds 13 classes. Both module descriptors declare dependency `ezyarticle`. Freestyle owns no tables and no SQL migrations.

The `lib/` layout remains load-bearing: a nested `lib/lib` extraction can boot without a clear error while theme classes are not scanned. After any manual install, verify the actual route/log behavior rather than assuming file presence means activation.

## 2. Release delta — what 0.3.0 did and did not fix

Available verified versions are `0.2.5`, `0.2.6`, and `0.3.0`. Older `0.2.x` zips used leading-slash entry names; `0.3.0` uses normal relative zip entries.

- `0.2.5 → 0.2.6`: class bytes identical; metadata/dependency versions and two account templates changed.
- `0.2.6 → 0.3.0`: admin and sdk class bytes identical; theme adds one schema fetcher, changes random-related-post logic/post type filtering, adds Arabic messages and RTL CSS.
- `0.3.0` is **not** a hardening release for status filtering, output encoding, menu-link schemes, or settings semantics.

`dependencies.xml` still references ezyarticle `1.5.8` paths while the current deep-dived ezyarticle line is `1.5.9`; runtime worked in the sandbox, so treat this as stale metadata, not incompatibility proof.

## 3. Admin boundary

Freestyle-owned admin mutations are exactly three routes:

| route | feature |
|---|---|
| `PUT /freestyle/api/v1/settings` | `freestyle_theme_settings` |
| `PUT /freestyle/api/v1/pages/{pageId}/settings` | `page_management` |
| `PUT /freestyle/api/v1/posts/{postId}/settings` | `post_management` |

The settings screen is `GET /freestyle/settings`. A seller-only fixture admin received 403 on tested write APIs, so these feature gates are effective. Do not infer access from HTML 200 responses on GET paths because admin shell/catch-all responses are non-decisive.

Global settings are replace-style, not patch-style. Runtime sparse `{}` returned HTTP 500 while clearing copyright/menu-position state. Always send the complete intended payload.

The endpoint writes shared `ezyarticle_site_copyright` as well as freestyle keys; freestyle therefore mutates ezyarticle-global rendering state, not just private theme configuration.

## 4. Public API boundary and metadata disclosure

Direct freestyle APIs:

- `GET /freestyle/api/v1/posts/{slug}/children`
- `GET /freestyle/api/v1/shorted-posts`
- `GET /freestyle/api/v1/shorted-posts-by-ids`
- `GET /freestyle/api/v1/users/{uuid}/shorted-posts`

The decisive risk is public id-based metadata disclosure through `shorted-posts-by-ids`: freestyle does not apply publication/visibility filtering after fetching posts by ids. Runtime confirmed unauthenticated responses for:

- an `INTERNAL_PUBLISHED` skill-library post
- a fresh `DRAFT` fixture post, including title, shorted content, slug, timestamps, and admin author uuid

Treat numeric post ids as non-secret. Do not use freestyle for private/draft-sensitive content until this path is hardened upstream or constrained at a reverse proxy.

## 5. Rendering trust boundaries

### Intentional active HTML

Freestyle intentionally emits active HTML for post/page content, fragments, additional head/foot, and footer copyright using `th:utext`/`ezy:utext`. Runtime confirmed valid copyright HTML appears unencoded. This is a trust boundary: only trusted operators should control those fields.

### Runtime-confirmed unsafe chains

- **Comments:** freestyle client code concatenates raw `comment.content` into HTML and inserts it with `.html()`. A real browser executed the stored `onerror` fixture.
- **Menu custom links:** server-side post-menu rendering emits `customLink` verbatim into `href`. A browser click executed a stored `javascript:` URL.

Related functional defects:

- comment author names render as `undefined` because the template expects `comment.authorName` while the API returns nested `authorUser` data
- page-menu fallback JS emits menu JSON and raw HTML construction, but stock freestyle page DOM has no `#menuList`; that fallback renderer is broken/dead

Do not use the broken fallback as proof that linkText executes; the proved runtime click path is the server-side `href`.

## 6. Inherited ezyarticle behavior

Freestyle subclasses ezyarticle public post/comment/term API controllers and page/post/search/error view controllers. This makes it behavioral and is why it can satisfy ezyarticle's aware-theme requirement. It also means active-content/API semantics are partly inherited from ezyarticle while the concrete DOM sinks can be freestyle-specific. Keep exactly one compatible aware theme active.

## 7. Function events

Freestyle exposes five function event handlers plus one schema fetcher:

- `get_children_list_by_slug_sort_by_priority_asc_id_asc`
- `get_post_title_and_children_by_menu_name`
- `get_most_view_posts_by_author_user_id`
- `get_most_view_posts_by_author_user_uuid`
- `random_same_terms_posts_by_post_id`

They are query/render helpers, not direct script executors. Direct invocation through a browser-side `ezyfunctions` bridge remains unverified.

## 8. Persistence, migration, backup, rollback

No plugin-owned tables or migrations exist. Persistent state is limited to:

- core settings: `freestyle_layout_style`, `freestyle_main_navbar_menu_id`, `freestyle_default_post_menu_id`, `freestyle_default_post_menu_position`, `freestyle_default_post_menu_position_on_mobile`, shared `ezyarticle_site_copyright`
- post meta: `menu_id`, `menu_position`, `menu_position_on_mobile`

Per-post/page settings do not validate referential existence. Runtime accepted valid-looking values for nonexistent post/menu ids and created orphan metadata. Validate ids before writing.

Rollback is manual: deactivate/remove admin plugin and theme, restart runtimes, and restore/remove settings plus post meta. There is no automated rollback script.

## 9. Operational guidance

- Treat post/page/fragment/copyright editing as trusted-operator-only.
- Audit menu items for `javascript:` before enabling freestyle; enforce `http`, `https`, and `/` schemes in authoring/import workflows.
- Treat comments as untrusted; disable them or add sanitization/output-encoding until upstream fixes the sink.
- Never use sparse settings PUTs as patches.
- Do not assume draft/internal post metadata is private when ids are known or guessable.
- After theme/plugin changes, restart and verify routes/content rendering rather than relying on activation file edits alone.

## Evidence log

- **2026-12-11:** exact `0.2.5/0.2.6/0.3.0` artifact comparison; runtime install/activation; seller 403 controls; sparse-settings destructive write; public draft/internal metadata disclosure; orphan post/meta write; browser-confirmed comment XSS and javascript menu-link click; cleanup verified. Full details in the [deep-dive](../research/freestyle-deep-dive-2026-12-11.md).

[Back to the plugin index](README.md)
