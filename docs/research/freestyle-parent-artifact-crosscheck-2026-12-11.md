# Freestyle parent artifact cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** Independent artifact/runtime lanes could not be created: `out_of_quota`. This report is therefore not independent cross-check evidence; it is the parent spot-check record against the exact `0.3.0` zip, CFR output, and older `0.2.5`/`0.2.6` zips.

## Exact artifact identity

`freestyle-0.3.0.zip` is 1,208,613 bytes, 68 entries, sha256 `e8f5f621c979f1abac12f2cf1c800da02b67543fd4d2ead1daaa3557a6031986`. It contains an admin plugin and theme for package `org.youngmonkeys.freestyle`, both versioned `0.3.0`, both declaring dependency `ezyarticle`.

Jar hashes and class counts:

| artifact | sha256 | classes |
|---|---|---:|
| `freestyle-admin-plugin-0.3.0.jar` | `6839dbb1fc50db42b310f9d0e83d8445abedefa7ea22d988e79b4a1810f582c0` | 13 |
| `freestyle-sdk-0.3.0.jar` | `570c58569d3ed2d04f8f5099b6b00e44dbb40604eed97c4fcd032bd1a5ff9aab` | 8 |
| `freestyle-theme-0.3.0.jar` | `e903d9c76be8cc1437ea52e6beae092664449a733ab2fadec3460a8114a4d930` | 48 |

The dependency descriptor pins ezyarticle source paths to `1.5.8` while the current deep-dived ezyarticle line is `1.5.9`; this is stale metadata, not proof of incompatibility, because the disposable sandbox ran freestyle `0.3.0` successfully with the installed ezyarticle runtime.

## Release archaeology

Versions `0.2.5`, `0.2.6`, and `0.3.0` are downloadable through the same marketplace URL pattern; `0.1.0`–`0.2.4` returned 404 for that exact versioned URL shape.

Important path correction: `0.2.x` zips use leading-slash entry names, while `0.3.0` uses relative entries. A naive path comparison therefore invents add/remove churn. After normalizing `lstrip('/')`:

- `0.2.5 → 0.2.6`: all class bytes are identical in all three jars; metadata/dependency versions change, plus `account/register-success.html` and `account/reset-password.html`.
- `0.2.6 → 0.3.0`: admin and sdk class bytes remain identical. Theme adds `WebRandomSameTermsPostsByPostIdEzyFunctionEventSchemaFetcher` and changes four theme classes: `WebFreestylePostControllerService`, `WebRandomSameTermsPostsByPostIdEzyFunctionEventHandler`, `WebFreestylePostTermRepository`, `WebFreestylePostService`. It also adds Arabic messages and `styles.rtl.css` and updates selected messages/templates/CSS.

Conclusion: `0.3.0` is packaging/i18n/function-surface expansion. It is not a security-hardening release for status filtering, output encoding, menu links, or settings semantics.

## Admin API and feature authorization

Exactly three freestyle-owned admin API mutations exist:

1. `PUT /freestyle/api/v1/settings` — `@EzyFeature("freestyle_theme_settings")`
2. `PUT /freestyle/api/v1/pages/{pageId}/settings` — `@EzyFeature("page_management")`
3. `PUT /freestyle/api/v1/posts/{postId}/settings` — `@EzyFeature("post_management")`

The settings page is `GET /freestyle/settings`, feature-gated by `freestyle_theme_settings`; the module index is gated by `freestyle_theme`. This is stronger than logs-monitor because freestyle uses explicit feature annotations. A seller-only fixture admin received 403 on both tested write surfaces in runtime.

The global settings mutation is replace-style, not patch-style: it registers six writes in one reactive operation and assumes `layoutStyle` is non-null and valid. Runtime sparse `{}` returned 500 while clearing copyright/menu-position state.

## Public theme API surface

Direct freestyle web APIs:

- `GET /freestyle/api/v1/posts/{slug}/children`
- `GET /freestyle/api/v1/shorted-posts`
- `GET /freestyle/api/v1/shorted-posts-by-ids`
- `GET /freestyle/api/v1/users/{uuid}/shorted-posts`

The first endpoint validates `limit` as 1..300; the other list endpoints reuse common search/page-size validators. The decisive exception is `shorted-posts-by-ids`: the freestyle decorator calls `postService.getPostsByIds(postIds)` and decorates whatever is returned without applying a `PUBLISHED`/visibility predicate in freestyle code. Runtime confirmed the consequence: the public endpoint returned both `INTERNAL_PUBLISHED` skill-library metadata and a fresh `DRAFT` post fixture by numeric id.

Freestyle also declares empty subclasses of ezyarticle's public post/comment/term API controllers and page/post/search/error view controllers. Activating freestyle is therefore not passive template selection; it re-exposes inherited ezyarticle routes through theme subtype scanning.

## Rendering and output encoding

Intentional active-HTML trust boundaries:

- post body: `th:utext="${post.content}"`
- page body: `th:utext="${page.content}"`
- common/page fragments and additional head/foot: `ezy:utext`
- footer copyright: `th:utext="${ezyarticle_site_copyright}"`

These are template design choices, not unresolved Thymeleaf variables. Root `${content}`/`${title}` markers observed in older probes are JavaScript template literals inside client-side toast/rendering code.

Unsafe or broken client composition:

- `fragments/comments.html` concatenates `comment.content` into an HTML template string and inserts it with `.html()`. Browser runtime executed the stored `onerror` fixture in freestyle.
- The same comment template reads `comment.authorName`, but the API response exposes author data under nested `authorUser`/`displayName`/`name`; runtime rendered `undefined`.
- `fragments/post-menu.html` emits `menuItem.customLink` verbatim into `href`; runtime browser click of a stored `javascript:` custom link executed.
- `pages/details.html` emits menu JSON and a fallback renderer that concatenates raw `customLink`/`linkText` into `innerHTML`, but the freestyle page DOM has no `#menuList`; the fallback renderer is therefore broken/dead rather than a reliable menu renderer.

## State, schema, migration

Freestyle owns no database tables and ships no SQL/migration scripts. Its persistent state is:

- settings: `freestyle_layout_style`, `freestyle_main_navbar_menu_id`, `freestyle_default_post_menu_id`, `freestyle_default_post_menu_position`, `freestyle_default_post_menu_position_on_mobile`, plus shared `ezyarticle_site_copyright`
- post meta: `menu_id`, `menu_position`, `menu_position_on_mobile`

`PUT /freestyle/api/v1/posts/{postId}/settings` does not validate that the post id exists, that it is a post rather than another post type, or that `menuId` references an existing menu. Runtime created rows for `post_id=999999`. Invalid enum values are rejected 400; valid enum + nonexistent ids are accepted 204.

Removal/rollback is simple in schema terms but operationally stateful: deactivate/remove the theme and admin plugin, restart to unload classloaders, and manually remove freestyle settings/meta keys if a clean restore is required. There is no plugin-owned rollback script.

## Function event surface

Exactly five function event handlers plus one schema fetcher are present:

- `get_children_list_by_slug_sort_by_priority_asc_id_asc`
- `get_post_title_and_children_by_menu_name`
- `get_most_view_posts_by_author_user_id`
- `get_most_view_posts_by_author_user_uuid`
- `random_same_terms_posts_by_post_id`

The handlers validate required identifiers and do not directly execute scripts. They can still expose content/query behavior to any template or integration able to invoke platform function events. Direct browser-side invocation of an `ezyfunctions` bridge remains unverified.

## Artifact conclusions requiring correction in older corpus text

1. Freestyle is not “zero Thymeleaf errors” evidence just because pages render; unresolved-looking `${...}` strings in root are JS template literals.
2. The admin surface is exactly three freestyle-owned API mutations, not four; `GET /freestyle/settings` is a view.
3. The function inventory is five handlers plus one schema fetcher.
4. Public `shorted-posts-by-ids` is not publication-safe.
5. Freestyle inherits ezyarticle public controllers; it is a behavioral route-taking theme, not only a reference template package.
