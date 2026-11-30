# freestyle

The platform's general-purpose theme — what most EzyPlatform sites actually render with — plus per-page/per-post display settings management in the admin.

- **Marketplace version on core 1.6.1:** `0.3.0` (admin-plugin + theme) · **Verified:** 2026-11-30 — activated as the sandbox's running theme (all web-lane probes in the program rendered through it). Dependency: ezyarticle.
- **Method:** dev-first — freestyle has been the live rendering layer of every web probe in the verification program; artifact scan folded in.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Full-site theme rendering | ✅ live | every web probe of the program (18080) rendered through freestyle — posts, pages, account flows; zero Thymeleaf errors observed |
| Theme fragments architecture | ✅ artifact | fragment-based composition: header/footer/post-menu/posts/comments fragments + account templates (register-success, reset-password) — the reference implementation of the platform's theme-fragment pattern |
| **Per-page/per-post display settings** | ✅ routes | `PUT /freestyle/api/v1/pages/{pageId}/settings` + `PUT .../posts/{postId}/settings` + `PUT .../settings` — admin-controlled per-content display customization beyond global theme settings |
| Content APIs for theme rendering | ✅ routes | `GET /freestyle/api/v1/posts/{slug}/children` `/shorted-posts` `/shorted-posts-by-ids` `/users/{uuid}/shorted-posts` — **the theme consumes content through its own API layer** — navigation hierarchies (children), list rendering (shorted = summary-shaped posts), author archives |
| RTL support | ✅ artifact | `styles.rtl.css` — right-to-left language support ships in the theme |
| **Theme function event handlers** | 🫙 artifact | `WebGetChildrenListBySlug...EzyFunctionEventHandler`, `WebGetMostViewPostsByAuthorUserId/UserUuid`, `WebGetPostTitleAndChildrenListByMenuName`, `WebRandomSameTermsPostsByPostId` — **the theme registers template-callable functions through the platform's event mechanism**: related-posts logic, most-viewed-by-author, menu-driven navigation — themes are not just HTML, they ship behavior |
| Own data | ❌ none | zero tables — settings live in core stores; content is ezyarticle's |

## Complete endpoint inventory

**Admin API (4):** `PUT /freestyle/api/v1/settings` · `PUT /freestyle/api/v1/pages/{pageId}/settings` · `PUT /freestyle/api/v1/posts/{postId}/settings` · admin settings page `GET /freestyle/settings`

**Theme web APIs (5):** `GET /freestyle/api/v1/posts/{slug}/children` · `GET /freestyle/api/v1/shorted-posts` · `GET /freestyle/api/v1/shorted-posts-by-ids` · `GET /freestyle/api/v1/users/{uuid}/shorted-posts` · `GET /` (home controller — the storefront entry)

Plus template/static assets: ~15 templates, css ×3 (incl. RTL), js, images.

## Entity model

No own tables — pure presentation layer. Configuration persists through core settings mechanisms; content lives in ezyarticle.

## Integration surfaces + composable behaviors

- **The reference theme implementation** — understanding freestyle is understanding how platform themes work: fragments, function event handlers, per-content settings, API-backed rendering. Custom themes should copy this architecture (the ezy-author/ezy-develop skills build on these primitives).
- **Theme function handlers are the non-obvious extension point**: template functions (most-viewed posts, related content, menu hierarchies) register as event handlers — meaning a plugin can augment what any freestyle-based theme can render without touching the theme.
- Per-page/per-post settings APIs mean display customization is scriptable (bulk operations, migrations).

## Known gaps

- The exact per-page/per-post settings schema (what's customizable) — unextracted ❓.
- Menu/navigation management — where menus are defined (admin UI? content structure?) ❓.
- RTL coverage completeness — which components actually flip ❓.

## Evidence log — 2026-11-30

1. Live rendering: freestyle served every web-lane probe in the verification program without template errors.
2. Route extraction: admin/theme API surface as listed.
3. Artifact scan: 20/49 classes per lane, function event handlers, fragment architecture.

[Back to the plugin index](README.md)
