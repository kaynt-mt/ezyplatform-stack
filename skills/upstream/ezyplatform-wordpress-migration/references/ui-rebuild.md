# Rebuild the WordPress look on Freestyle

Freestyle is a blank theme made for building pages freely: its templates render EzyArticle content and let page fragments (EzyArticle posts of type `FRAGMENT`) replace each part. You write fragments and pages as local files in `migration/site/` and save them with `save-simply` (`references/api.md`), so everything is versioned and can be pushed again.

## 1. Capture WordPress first

- `node <skill>/scripts/compare_sites.mjs capture --urls migration/pairs.json --side wp --out migration/screens/wp`: full-page screenshots at 1440 and 390 px plus `styles.json` per page (computed colors, fonts, sizes of `body`, `header`, `nav`, `h1-h3`, links, buttons, `footer`; logo and favicon URLs; header/footer outer HTML trimmed).
- Read `styles.json`, not the whole HTML. From it write `migration/site/design.md`: palette (hex), fonts (family, weights, sizes), container width, spacing, header layout (logo left / menu right / sticky / search icon), footer columns, post card layout (image, category, date, excerpt, read more), single post layout (sidebar or not, author box, related posts, share buttons), breakpoints.
- Widgets (`sidebars_widgets`, `widget_*` options): list what each sidebar/footer area shows (recent posts, categories, search, text/HTML, social links) and rebuild them as HTML in the fragments.
- WordPress `custom_css` posts and the theme's Customizer settings (`theme_mods_<theme>`) hold colors, logo, header image: use them.

## 2. Site-wide parts: page `common`

| Fragment (`pageFragmentPageName="common"`, `pageFragmentName`) | Replaces |
|---|---|
| `header` | the site header (logo, menu, language switcher) |
| `footer` | the site footer |
| `styles` | global CSS (`<style>` / `<link>`): fonts, palette as CSS variables, base typography, post content styles (`.wp-block-*`, `figure`, `figcaption`, `blockquote`, `pre`, galleries, embeds) |
| `scripts` | global JS (mobile menu toggle, search toggle) |

`content` holds the HTML, `additionalHead` / `additionalFoot` extra head/foot code. Look at the default `fragments/header.html` of Freestyle (the `GET /ezyarticle/api/v1/pages/{pageName}/fragments/{fragmentName}` answer gives the default template and the variables) and keep its dynamic parts: menu items from the EzyArticle menu (`pageMetas`, menus), `webLanguages` switcher, signed-in user. Use Thymeleaf (`contentType:"THYMELEAF"`) only where data is dynamic; static HTML elsewhere.

Freestyle settings (admin `<admin>/freestyle/settings`): main navbar menu (the migrated primary menu), site copyright, layout style, default post menu. Site title, tagline, logo and favicon: admin settings (Dashboard / web settings) and the media library.

## 3. Pages and lists

| WordPress | EzyPlatform |
|---|---|
| front page (static `page_on_front`) | a page with slug `home` (Freestyle renders `/` from it); `TEMPLATED_PAGE` keeps the site header/footer and lets the page set its own `<head>`; `STANDALONE_PAGE` is a blank full HTML page |
| front page = latest posts | fragment `home` / `content`, or a `home` page with Thymeleaf that lists posts |
| single post | fragment `post_details` / `content` (title, meta line, featured image, `post.content`, tags, author box, comments block, related posts) |
| page | fragment `page_details` / `content` (or one `TEMPLATED_PAGE` per special page template) |
| blog index, category, tag, author archives | fragment `posts` / `content` (`/posts?term=<slug>`, `/posts?author=<uuid>`, keyword, pagination with page tokens) |
| search | fragment `post_search` / `content` |
| 404 | fragment `error` / `content` |

Always fetch the fragment's schema first (`GET /ezyarticle/api/v1/pages/<page>/fragments/<fragment>`) and use only the variables it lists; copy the default template's loops and change the markup and classes to the WordPress design. Do not invent variables or Thymeleaf helpers. Keep fragments small: one fragment per concern, styles in `common/styles`.

Post content HTML from WordPress keeps its classes (`wp-block-image`, `aligncenter`, `alignwide`, `has-text-align-center`, `wp-block-columns`, `wp-block-button`...): add the CSS for the ones the inventory found (a short port of WordPress' block library styles for those blocks only), so migrated content looks the same without editing it.

## 4. Data in fragments: `ezyfunctions`

Fragments (`contentType:"THYMELEAF"`) load data with `${ezyfunctions.call('<name>', '<arguments as a JSON-like string>')}`; build the argument string with `&quot;` around values, for example `${ezyfunctions.call('get_post_by_slug', '{slug: &quot;' + s + '&quot;}')}`. Functions of EzyArticle web: `get_post_pagination` (`postType`, `postTypes`, `postIdsExclusive`, `author`, `termType`, `term`, `termId`, `keyword`, `sortOrder`, `nextPageToken`, `prevPageToken`, `lastPage`, `limit`, `language`; result has `items` and `pageToken.next/prev`), `get_post_by_slug`, `get_post_by_id`, `get_post_title_by_slug`, `get_post_summary_by_slug`, `get_post_meta`, `get_posts_by_term_id`, `get_posts_by_term_type_and_slug`, `get_latest_published_posts_by_type`, `get_latest_published_posts_by_term_id`, `get_previous_published_post_by_priority` / `get_next_published_post_by_priority` (previous/next post links), `get_activated_term_by_type_and_slug`, `get_activated_terms_by_type`, `get_term_pagination`, `get_posts_by_menu_name`, `get_terms_by_menu_name`, `get_post_authors_by_id_or_slug`, `get_user_author_by_uuid`, `get_user_avatar_by_uuid`; platform: `get_request_parameter` (`{name: ...}`). The fragment schema API lists the view variables; `requestURI` is available to split the path. Each post item has `terms` (filter with `${p.terms.{? #this.type == 'CATEGORY'}}`), `publishedAt` (epoch ms), `type`, `slug`.

Dynamic Gutenberg blocks such as `wp:latest-posts` become a placeholder in the content during migration; render them in the fragment with `get_post_pagination` / `get_latest_published_posts_by_type`.

## 5. URLs

Goal: every URL the WordPress site had answers on EzyPlatform with the same content (200) or a 301 to it.

| WordPress URL | EzyPlatform |
|---|---|
| `/<page-slug>/` | `/<page-slug>` (pages) |
| `/<post-slug>/` (`/%postname%/`) | posts live at `/posts/<slug>`: either give each post a `uri_pattern` or put a redirect `/<slug>` → `/posts/<slug>` (Nginx map generated from the URL map) |
| `/%year%/%monthnum%/%postname%/`, `/%category%/%postname%/` | Nginx `map` of old path → new path (301), generated from the URL map; or `uri_pattern` on a page that renders the post by slug |
| `/category/<slug>/`, `/tag/<slug>/` (and `category_base`) | a `TEMPLATED_PAGE` with `uri_pattern` `/category/{slug}` that lists posts of that term, or 301 to `/posts?term=<slug>` |
| `/author/<nicename>/` | 301 to `/posts?author=<uuid>` (user uuid from the map) |
| `/page/2/`, `/category/x/page/2/` | 301 to the list (cursor pagination has no page numbers) |
| `/?p=123`, `/?page_id=5` | 301 by id from the map (Nginx `if ($arg_p)` map) |
| `/feed/`, `/category/x/feed/` | ask: drop (410) or a feed page |
| `/wp-content/uploads/YYYY/MM/file.jpg` | 301 to `/api/v1/media/<name>` (map), so old image links and Google Images keep working |
| `/wp-admin`, `/wp-login.php` | 301 to the EzyPlatform admin / login |
| `/sitemap.xml`, `/sitemap_index.xml`, `/robots.txt` | ezyseo |

A pattern that worked well: one empty `TEMPLATED_PAGE` per WordPress URL shape, each with a `uri_pattern`: `/{year}/{month}/{slug}` (posts), `/category/{slug}`, `/category/{parent}/{slug}`, `/tag/{slug}`, `/author/{slug}`, `/blog` (posts page), `/<parent>/<child>` for child pages; the `page_details/content` fragment switches on `page.slug`, takes the last segment of `requestURI` and loads the post/term/author with `ezyfunctions`. Links rendered by the fragments use the WordPress shapes, so old and new URLs are the same. `/wp-content/uploads/...` must be a real 301 (Nginx), not a page with a JavaScript redirect. Unknown URLs answer 200 with EzyPlatform's not-found page: tell the user, and return 404 at the Nginx level if it matters for SEO.

`uri_pattern`: post meta of a page, `GET/PUT /ezyarticle/api/v1/posts/uri-patterns`; patterns are registered when the web server starts, so restart web after changing them, and check duplicates in the web log. Redirects: write `migration/site/redirects.nginx` from the URL map and, with the user's OK, add it to the site's Nginx config (EzySupport Load balancing → Nginx: Save, **Check**, then Reload; keep the old config to paste back). Slug changes inside EzyPlatform are handled by its slug history.

## 6. Check list per page kind

Same title and meta description, same H1, same text, all images load, same menu entries and footer links, same order of sections, readable at 390 px without horizontal scroll, works with `?lang=<each language>` and right-to-left languages if the site has them (logical CSS properties), no console errors, no raw `[shortcode]` or `<!-- wp:` text.
