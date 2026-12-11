# Freestyle 0.3.0 runtime cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** Independent runtime lane creation failed with `out_of_quota`; this report records parent-controlled positive/negative controls in the disposable ezyblog sandbox. No production system or real credentials were used.

## Positive installation and rendering controls

Manual install/activation of freestyle `0.3.0` succeeded. After restart, admin and web health returned 200/200 and the web lane registered the four `/freestyle/api/v1/...` routes. `/` rendered through freestyle, and `/posts/ezb-positive-post` rendered a normal published post. Existing `${...}` strings in root HTML were inspected in context and are JavaScript template literals, not unresolved Thymeleaf output.

`GET /freestyle/api/v1/shorted-posts?limit=2`, `/shorted-posts-by-ids?postIds=1`, and `/posts/home/children?limit=2` returned 200 JSON for the published fixture set.

## Negative controls and decisive findings

### Public metadata disclosure through `shorted-posts-by-ids`

The endpoint returned `INTERNAL_PUBLISHED` skill-library post id 11 without authentication. A fresh `DRAFT` fixture post was then created only inside the disposable database; unauthenticated `GET /freestyle/api/v1/shorted-posts-by-ids?postIds=41` returned 200 with draft title, shorted content, slug, status, timestamps, and admin author uuid. This is runtime-confirmed public metadata disclosure, not just artifact inference.

### Authorization positive control

A seller-only fixture admin (`fs_seller_fixture`) received `403 {"permission":"denied"}` for both `PUT /freestyle/api/v1/settings` and `PUT /freestyle/api/v1/pages/8/settings`. Feature enforcement works for these freestyle-owned write APIs. HTML-shaped 200 responses from GET probes were not treated as access because admin catch-all/shell behavior makes them non-decisive.

### Sparse settings destructive partial write

A valid super-admin settings PUT returned 204 and wrote six settings keys. A subsequent sparse `{}` PUT returned HTTP 500 with an RxException while still changing state: `ezyarticle_site_copyright` became empty and menu-position settings were emptied; layout/menu ids retained earlier values according to operation ordering. This proves sparse write is destructive/partial rather than patch semantics.

When a valid copyright was restored, public post rendering contained literal `fs-canary <b>copyright</b>` in the footer, confirming copyright is intentionally active HTML.

### Orphan metadata write

`PUT /freestyle/api/v1/posts/999999/settings` with valid enum positions and nonexistent `menuId=999999` returned 204 and created `ezyarticle_post_meta` rows for nonexistent post id 999999. A separate bogus enum value was rejected 400. Validation therefore checks enum shape but not referential existence.

### Stored menu link execution

The page fixture `/ezb-page-menu` rendered server-side `.post-menu` anchors with exact href `javascript:window.__EZB_MENU_LINK=1`. Browser inspection initially saw no marker. Clicking the anchor set `window.__EZB_MENU_LINK` to `1`. This proves freestyle does not neutralize stored `javascript:` menu links in the server-side post-menu renderer.

The emitted menu fallback JSON exists, but no `#menuList` element exists in the freestyle page DOM. Thus the client fallback renderer is broken/dead in the stock page and cannot be used as evidence that linkText HTML executes through that path. The server-side renderer entity-encodes link text while leaving href dangerous.

### Stored comment DOM XSS and author mismatch

The inherited comments API returned stored raw HTML. In a real browser on `/posts/ezb-post-html-script`, freestyle rendered comments and `window.__EZB_COMMENT_XSS` became `1`, proving the stored `onerror` fixture executed through the client-side `.html()` insertion chain. The same render displayed author labels as `undefined` because the template reads `comment.authorName` while the API shape uses nested `authorUser` data.

## Cleanup verification

After probes:

- original admin plugin/theme activation files were restored
- `admin/plugins/freestyle` and `web/themes/freestyle` were removed and the container restarted
- seller fixture admin/token/role rows were removed
- freestyle settings and copyright rows were removed
- draft fixture post id 41 was removed
- nonexistent-post metadata rows for post 999999 were removed
- freestyle-created post-8 snake-case meta rows were removed while legacy pre-existing rows were left untouched
- final counts for fixture admin/settings/draft/orphan meta were all zero
- admin/web health was 200/200

## Not runtime-proven

- Direct function-event invocation through an external browser-side `ezyfunctions` bridge.
- Mobile-breakpoint positioning behavior beyond desktop DOM inspection.
- Whether every inherited ezyarticle subtype route remains conflict-free in every theme/plugin combination.
