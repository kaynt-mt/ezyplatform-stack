# Freestyle 0.3.0 deep-dive — 2026-12-11

**Status: DONE_WITH_CONCERNS.** Evidence class: exact artifact decomposition + disposable sandbox runtime + real browser DOM controls. Independent artifact/runtime sessions could not be created because `out_of_quota`; therefore this report intentionally does **not** claim independent cross-check. It is stronger than artifact-only because the decisive runtime paths were executed and then cleaned up.

## Executive verdict

Freestyle is not a passive reference theme. It is an admin-plugin + behavioral theme package that depends on ezyarticle, re-exposes inherited ezyarticle public controllers, adds its own public content APIs, writes shared settings/post-meta state, and intentionally renders active HTML in several trusted regions. Its architecture is a useful reference for theme authors, but it is not safe-by-default for untrusted content or delegated low-privilege operation.

Most decisive runtime findings:

1. **Public metadata disclosure:** unauthenticated `GET /freestyle/api/v1/shorted-posts-by-ids` returns arbitrary post metadata by id regardless of publication status. Runtime returned `INTERNAL_PUBLISHED` skill-library content and a fresh `DRAFT` fixture with title, shorted content, slug, timestamps, and admin author uuid.
2. **Stored DOM XSS in comments:** freestyle's client-side comment renderer concatenates raw `comment.content` into HTML and inserts it with `.html()`; a real browser executed the stored `onerror` fixture (`window.__EZB_COMMENT_XSS=1`).
3. **Executable menu links:** server-side post-menu rendering emits stored `customLink` verbatim into `href`; a real browser click executed `javascript:window.__EZB_MENU_LINK=1`.
4. **Referential integrity failure:** post-menu settings accept nonexistent post ids/menu ids and persist orphan metadata.
5. **Sparse global settings write is destructive/partial:** `{}` returned 500 while clearing copyright/menu-position state. It is replace-style, not patch semantics.
6. **Active HTML is intentional:** post/page/fragment/footer-copyright output uses `th:utext`/`ezy:utext`. That is a trust boundary, not a missing-template-rendering defect.
7. **Functional breakage:** comment author names render as `undefined`; the page-menu client fallback emits menu JSON but no `#menuList` exists in the stock freestyle page DOM, making that renderer dead/broken.

Positive controls matter too: admin write endpoints are feature-gated and a seller-only admin was denied 403; valid settings/menu writes do work; invalid enum values are rejected; published-list endpoints return normal published content.

## Artifact and release delta

Exact artifact identity and matrices are in [freestyle-parent-artifact-crosscheck-2026-12-11.md](freestyle-parent-artifact-crosscheck-2026-12-11.md) and [freestyle-parent-artifact-matrix-2026-12-11.json](freestyle-parent-artifact-matrix-2026-12-11.json).

Key facts:

- zip sha256 `e8f5f621c979f1abac12f2cf1c800da02b67543fd4d2ead1daaa3557a6031986`, 1,208,613 bytes, 68 entries
- modules: admin plugin + theme, both `0.3.0`, package `org.youngmonkeys.freestyle`, dependency `ezyarticle`
- jars: admin plugin 13 classes, sdk 8 classes, theme 48 classes
- `0.2.5 → 0.2.6`: class bytes identical; metadata/templates only
- `0.2.6 → 0.3.0`: admin/sdk class bytes identical; theme adds one schema fetcher, changes random-related-post logic/post type filtering, adds Arabic messages and RTL CSS, and fixes leading-slash zip entry packaging
- `0.3.0` is not a security-hardening release for the decisive issues above

The `dependencies.xml` still references ezyarticle `1.5.8` source paths even though the current deep-dived ezyarticle line is `1.5.9`; sandbox runtime worked, so treat this as stale dependency metadata rather than incompatibility proof.

## Authorization and admin operations

Freestyle-owned admin mutations are exactly:

- `PUT /freestyle/api/v1/settings` — `freestyle_theme_settings`
- `PUT /freestyle/api/v1/pages/{pageId}/settings` — `page_management`
- `PUT /freestyle/api/v1/posts/{postId}/settings` — `post_management`

The settings view is `GET /freestyle/settings` and is feature-gated. Unlike logs-monitor, freestyle uses explicit feature annotations. Runtime seller-only denial confirms these are effective write boundaries. Do not infer access from HTML 200 responses on GET paths because admin shell/catch-all behavior can be misleading.

The global settings endpoint writes:

- `freestyle_layout_style`
- `freestyle_main_navbar_menu_id`
- `freestyle_default_post_menu_id`
- `freestyle_default_post_menu_position`
- `freestyle_default_post_menu_position_on_mobile`
- `ezyarticle_site_copyright`

This shared copyright key means freestyle settings can alter ezyarticle-global rendering, another sign that freestyle is not an isolated template package.

## Public API trust boundary

Direct freestyle APIs:

- `GET /freestyle/api/v1/posts/{slug}/children`
- `GET /freestyle/api/v1/shorted-posts`
- `GET /freestyle/api/v1/shorted-posts-by-ids`
- `GET /freestyle/api/v1/users/{uuid}/shorted-posts`

The dangerous outlier is `shorted-posts-by-ids`. Its controller validates collection shape, but the decorator then calls ezyarticle `postService.getPostsByIds(postIds)` without applying a freestyle publication/visibility predicate. Runtime verified status bypass. The response is “shorted” but still sensitive metadata: title, shorted content, slug, status, author uuid, timestamps. It does not expose full post bodies in the observed response.

Operationally: treat post ids as enumerable capabilities only if upstream ezyarticle hardens this path; freestyle itself does not. Do not expose private/draft posts in a freestyle site assuming numeric ids are secret.

## Rendering security boundary

### Intentional active HTML

Freestyle renders these as active HTML:

- post content
- page content
- common/page fragments and additional head/foot
- copyright footer (`ezyarticle_site_copyright`)

This behavior is intentional and runtime-confirmed for copyright. It is not automatically a vulnerability; it means only trusted operators should control those fields. Any workflow that lets lower-trust users influence page/post/fragment/copyright content creates a stored-XSS risk by design.

### Confirmed unsafe active-content chains

Comment rendering is not just active-by-design trusted content: it combines arbitrary stored comment data with client-side HTML concatenation and `.html()` insertion. Browser execution proved stored comment XSS in freestyle.

Menu rendering has two distinct facts:

- server-side `post-menu` entity-encodes `linkText` but emits `customLink` verbatim into `href`; clicking a stored `javascript:` URL executes
- client fallback additionally concatenates `customLink`/`linkText` raw into `innerHTML`, but in the stock freestyle page no `#menuList` exists, so that fallback is broken/dead rather than a reliable renderer

Do not collapse these into one claim. The runtime-click finding is server-side href execution; raw fallback HTML remains an artifact sink and broken functionality, not the proved execution path.

## Inherited ezyarticle coupling

Freestyle subclasses ezyarticle public API controllers for posts/comments/terms and page/post/search/error view controllers. This is how the theme participates in subtype scanning. Consequences:

- freestyle is behavioral and can re-expose ezyarticle routes even if its own direct API inventory looks small
- active-content and comment behavior inherits ezyarticle API semantics, but the DOM sink is freestyle-template-specific
- exactly one compatible aware theme should be active; multiple aware themes risk route/rendering conflicts outside this deep-dive's runtime proof

## Function events

Freestyle exposes five function event handlers plus one schema fetcher. They are query/render helpers, not direct script executors. The new `0.3.0` schema fetcher covers `random_same_terms_posts_by_post_id`. Direct invocation through a browser-side `ezyfunctions` bridge was not runtime-proven in this pass, so this remains an integration boundary rather than a confirmed public exploit primitive.

## Persistence, migration, backup, rollback

Freestyle has no tables and no migration scripts. It writes core settings and ezyarticle post meta. Therefore migration risk is concentrated in semantic compatibility and stale shared state rather than schema DDL.

Backup/rollback procedure:

1. back up activation files plus the freestyle rows in `ezy_settings` and relevant `ezyarticle_post_meta`
2. deactivate/remove the freestyle theme and admin plugin
3. restart web/admin runtimes to unload classloaders and subtype routes
4. remove/restore freestyle settings and post-meta keys explicitly if a clean previous state is required
5. verify no stale `ezyarticle_site_copyright` or menu metadata remains

There is no automated rollback script.

## Operational recommendations

- Treat post/page/fragment/copyright editing as trusted-operator-only; do not delegate it to low-trust content roles without an upstream sanitization boundary.
- Do not use freestyle for private/draft-sensitive content until `shorted-posts-by-ids` is hardened upstream or placed behind a reverse-proxy rule.
- Audit menu items for `javascript:` and other active URL schemes before enabling freestyle. A safe remediation is to enforce scheme allowlists (`http`, `https`, `/`) at authoring/import time.
- Treat comments as untrusted. Until upstream output encoding is fixed, disable comments or add a sanitizing/rendering layer.
- Always send complete global settings payloads; never use sparse `{}` or partial PUTs as patches.
- Validate post/menu ids before calling per-post/page settings APIs; freestyle accepts orphans.
- Keep exactly one compatible ezyarticle-aware theme active and restart after theme/plugin changes.

## Evidence files

- [freestyle-parent-artifact-crosscheck-2026-12-11.md](freestyle-parent-artifact-crosscheck-2026-12-11.md)
- [freestyle-parent-artifact-matrix-2026-12-11.json](freestyle-parent-artifact-matrix-2026-12-11.json)
- [freestyle-0.3.0-runtime-crosscheck-2026-12-11.md](freestyle-0.3.0-runtime-crosscheck-2026-12-11.md)
- [freestyle-0.3.0-runtime-matrix-2026-12-11.json](freestyle-0.3.0-runtime-matrix-2026-12-11.json)
