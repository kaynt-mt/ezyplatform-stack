# WordPress → EzyPlatform mapping

`wp_` is the WordPress prefix from `wp-config.php`. EzyPlatform core tables start with `ezy_`, EzyArticle tables with `ezyarticle_`. Check the live columns with `SHOW CREATE TABLE` before writing; the lists below are the columns the migration fills. Every EzyPlatform table has `id bigint unsigned AUTO_INCREMENT`; enum-like columns are upper-case strings. The official `wordpress` EzyPlatform plugin uses the same meta keys (`wpPostId`, `wpUserId`, `wpCommentId`, `wpAuthorId`, `wpPostParent`, `wpUserPassword`, `wpUserNiceName`), so keep them.

## Id tracking (idempotency)

| WordPress row | Stored on | Where |
|---|---|---|
| `wp_posts.ID` (post, page) | the post | `ezyarticle_post_meta` (`post_id`, `meta_key='wpPostId'`, `meta_value`, `meta_number_value` = same id) |
| `wp_posts.post_author`, `post_parent` | the post | `ezyarticle_post_meta` `wpAuthorId`, `wpPostParent` |
| `wp_terms.term_id` | the term | `ezy_data_meta` (`data_type='ezyarticle_terms'`, `data_id`, `meta_key='wpTermId'`) |
| `wp_users.ID` | the user / admin | `ezy_user_meta` / `ezy_admin_meta` `wpUserId` |
| `wp_comments.comment_ID` | the comment | `ezy_data_meta` (`data_type='ezyarticle_comments'`, `meta_key='wpCommentId'`) |
| attachment `wp_posts.ID` | the media | `ezy_data_meta` (`data_type='ezy_medias'`, `meta_key='wpAttachmentId'`) |

Before creating a row, look the WordPress id up there; found → skip (or update when `--since` and WordPress `post_modified` is newer). In API mode keep the same map in `migration/state.json` (and also save `wpPostId` in the post `metadata` field of `save-simply` when the API accepts it).

## Terms (`wp_terms` + `wp_term_taxonomy`)

Join `wp_terms t JOIN wp_term_taxonomy tt ON tt.term_id = t.term_id`. One WordPress term can exist in several taxonomies: the key is `tt.term_taxonomy_id`.

| taxonomy | EzyPlatform |
|---|---|
| `category` | `ezyarticle_terms.term_type='CATEGORY'` |
| `post_tag` | `term_type='TAG'` |
| `nav_menu` | `ezyarticle_menus` (see Menus) |
| `post_format`, `wp_theme`, `wp_template_part_area`, `link_category` | skip |
| custom taxonomy | ask; usually `CATEGORY`/`TAG`, or another `TermType` (`SERIES`, `POST_GROUP`, ...) |

`ezyarticle_terms`: `name` (t.name, HTML-decoded), `slug` (t.slug, URL-decoded: WordPress stores accented slugs percent-encoded), `term_type`, `parent_id` (EzyPlatform id of `tt.parent`, insert parents first), `description` (tt.description), `display_order` (`term_order` if a plugin sets it, else 0), `status='ACTIVATED'`, `creator_admin_id`, `created_at`/`updated_at` = now. Unique keys: (`name`,`term_type`) and (`slug`,`term_type`): two WordPress categories with the same name under different parents collide → suffix the name with the parent name and report it.

Post ↔ term: `wp_term_relationships(object_id, term_taxonomy_id)` → `ezyarticle_post_terms(post_id, term_id, display_order=0, status='ADDED')`. Map `term_taxonomy_id` → `term_id` through `wp_term_taxonomy` (the official plugin uses `term_taxonomy_id` as a term id, which is wrong whenever they differ).

## Users (`wp_users`, `wp_usermeta`)

Role: `wp_usermeta` `meta_key = '<prefix>capabilities'` (serialized PHP array, e.g. `a:1:{s:13:"administrator";b:1;}`).

| WordPress | EzyPlatform |
|---|---|
| roles the user chose (usually administrator, editor, author) | `ezy_admins` (+ `ezy_admin_meta`) and an admin role; ask, never make everyone an admin |
| everyone else (subscriber, customer, contributor) | `ezy_users` (+ `ezy_user_meta`) |

`ezy_users`/`ezy_admins`: `uuid` (new random UUID), `username` (`user_login`; must be unique, lower-case it if the platform requires), `display_name`, `email` (trimmed, unique, null if empty), `url` (`user_url`), `status='ACTIVATED'` (`user_status`=0) else `'INACTIVATED'`, `created_at`/`updated_at` = `user_registered`, `password` (below). Meta: `wpUserId`, `wpUserNiceName` (`user_nicename`, the `/author/<nicename>` slug), `wpUserPassword` (the original hash), first/last name, description, avatar (Gravatar: leave empty).

Passwords: EzyPlatform checks `BCrypt.checkpw` (jBCrypt).
- `$2y$..` / `$2a$..` / `$2b$..` (plain bcrypt, some plugins): store with the prefix changed to `$2a$`, works as is.
- `$P$..` (phpass, WordPress < 6.8) and `$wp$2y$..` (WordPress 6.8+, bcrypt of an HMAC-SHA384 pre-hash): not compatible. Store a random bcrypt hash (unusable), keep the original in `wpUserPassword`, and the user resets the password (EzyLogin forgot password, EzyMail must be configured). Tell the user before migrating.

API mode: `POST /api/v1/users/add` (username, displayName, email, password, website, roleNames): password must be a real password, so generate a random one per user and never store it; users reset it. Admins are created by the user in the admin UI or with direct SQL.

## Posts and pages (`wp_posts`)

Select `post_type IN ('post','page')` (plus custom types in scope), `post_status` in scope. Skip `revision`, `auto-draft`, `inherit`, `trash`, `nav_menu_item` (Menus), `attachment` (Media), `wp_block`, `wp_template`, `wp_template_part`, `wp_navigation`, `wp_global_styles`, `customize_changeset`, `oembed_cache`, `custom_css` (read it for the UI step).

| WordPress | `ezyarticle_posts` |
|---|---|
| `post_type` `post` / `page` | `post_type` `POST` / `PAGE` (pages render at `/<slug>`, posts at `/posts/<slug>`) |
| `post_title` | `title` (HTML entities decoded) |
| `post_content` | `content` after the content transform; `content_type='HTML'` |
| `post_excerpt` | `summary` (empty → first ~160 characters of the text) |
| `post_name` | `slug` (URL-decoded; unique across all posts and pages: a page and a post with the same slug, or child pages `about/team` vs `team`, collide → suffix and add a redirect) |
| `post_status` | `publish`→`PUBLISHED`, `private`→`PRIVATELY_PUBLISHED`, `draft`/`pending`→`DRAFT`, `future`→`DRAFT` + `ezyarticle_post_schedules` (or ask), `trash`→skip |
| `post_password` | `password` (plain text in both) |
| `comment_status` | `comment_status` `open`→`OPEN`, `closed`→`CLOSE` |
| `comment_count` | `comment_count` (recount after comments: approved only) |
| `post_parent` (pages) | `parent_id` (EzyPlatform id, second pass) |
| `menu_order` | `priority` only if the theme sorts by it |
| `post_date` / `post_modified` / `post_date` | `created_at` / `updated_at` / `published_at` (use `*_gmt` + the platform zone) |
| `post_author` | `author_admin_id` if the author became an admin, else `author_user_id`; fallback: the migrating admin |
| postmeta `_thumbnail_id` | `featured_image_id` = media id of that attachment |
| postmeta `_wp_page_template` | note it; pick the EzyPlatform page type/fragment in the UI step |
| Yoast `_yoast_wpseo_title`, `_yoast_wpseo_metadesc`, Rank Math `rank_math_title`, `rank_math_description`, AIOSEO table | `summary` for the description; the SEO title into post meta (`seoTitle`, `seoDescription`) and render them in the fragments' `<head>`; check what ezyseo reads first |

Also create the `ezy_links` row EzyArticle uses for menus and sitemaps: `link_type` = `POST`/`PAGE`, `link_uri` = `/posts/<slug>` or `/<slug>`, `description` = title, `source_type='ezyarticle_posts'`, `source_id`, `created_at`, `updated_at` (unique `link_uri`). In API mode `save-simply` does it.

Multilingual: WPML (`<prefix>icl_translations`: `element_id`, `trid`, `language_code`) and Polylang (taxonomy `post_translations`): the default-language post becomes the post; each translation goes into `ezyarticle_posts_i18n(post_id, language, title, content, summary)` (API: `save-simply` with `language`). Languages must be enabled in the admin first.

## Media (`post_type='attachment'`)

Files: `wp-content/uploads/<_wp_attached_file>`; postmeta `_wp_attachment_metadata` (serialized) lists the sizes (`-150x150`, `-300x200`...), `_wp_attachment_image_alt` the alt text. Upload only the original file through `POST /api/v1/media/add` (multipart `file`); then set title (`post_title`), caption (`post_excerpt`), alt and description (`post_content`) through the media update API or `ezy_medias` (`title`, `caption`, `alternative_text`, `description`). Rename on upload to ASCII without spaces when the platform rejects the name; keep a map `uploads URL → /api/v1/media/<name>` for every size and for `?ver=` / `http`/`https`/`www` variants. Rejected types (`{"fileType":"invalid"}`: SVG, some documents) → report; ask whether to allow the type in the admin media settings.

Featured images of terms (`termmeta` `thumbnail_id`, WooCommerce) → `ezyarticle_term_medias` or `featured_image_id`.

## Comments (`wp_comments`)

Skip `comment_type` `pingback`/`trackback` and `comment_approved` `spam`/`trash`.

| WordPress | `ezyarticle_comments` |
|---|---|
| `comment_post_ID` | `post_id` (EzyPlatform id) |
| `comment_content` | `content` (wpautop it: comments are plain text with line breaks), `content_type='HTML'` |
| `comment_author`, `comment_author_email`, `comment_author_url` | `author_name`, `author_email`, `author_url` |
| `user_id` | `author_user_id` / `author_admin_id` when the user was migrated |
| `comment_approved` `1` / `0` | `status` `ACCEPTED` / `PENDING` |
| `comment_parent` | `parent_id` + `comment_type='REPLY'`; top level `comment_type='COMMENT'` |
| `comment_date_gmt` | `created_at`, `updated_at` |

Then recount `ezyarticle_posts.comment_count`. API mode: the only comment API is the web one, `POST /api/v1/posts/{postId}/comments/add` (`{content, authorName, authorEmail, authorUrl, parentId}`); without a token it accepts visitor comments (name + email) when **EzyArticle → Settings → must authenticate to comment** is off, so names and threads survive but dates do not; visitor comments are stored with the status EzyArticle allows (`ezyarticle_allow_user_comment_statuses`, a fresh install accepts them at once, WordPress usually held them for moderation: ask the user which they want and set it in EzyArticle settings; try one comment first). Offer: that API, direct SQL (exact), skip, or a static "old comments" block appended to the post.

## Menus

Menu: `nav_menu` term → `ezyarticle_menus(name=slug, display_name=name, menu_type, status='ACTIVATED', created_at, updated_at)`. Items: posts `post_type='nav_menu_item'` related to the menu term through `wp_term_relationships`, ordered by `menu_order`, with postmeta `_menu_item_type` (`post_type`, `taxonomy`, `custom`), `_menu_item_object` (`page`, `post`, `category`...), `_menu_item_object_id`, `_menu_item_url`, `_menu_item_menu_item_parent`, title in `post_title` (empty → the target's title).

`ezyarticle_menu_items`: `menu_id`, `parent_id` (item id of the parent, second pass), `menu_item_level` (depth from 0), `link_type` (`POST`, `PAGE`, `CATEGORY`... or `CUSTOM`), `link_id` (`ezy_links.id` of the target, 0 for custom), `custom_link` (the URI: `/<slug>`, `/posts/<slug>`, the category URL, or the external URL), `order_value` (`menu_order`), `link_text`, `status='ACTIVATED'`. Do not guess `link_type` values: create one item of each kind (page, post, category, custom link) in the admin menu editor first, read those rows (or `GET /ezyarticle/api/v1/menus/{id}`), copy their values, then delete the test menu. Locations: `wp_options` `theme_mods_<stylesheet>` → `nav_menu_locations` (serialized) tells which menu is the primary/footer one; set Freestyle's main navbar menu to the primary one.

## Site settings (`wp_options`)

`blogname`, `blogdescription` (site title/tagline), `site_icon` (attachment id → favicon), `custom_logo` in `theme_mods_<theme>`, `show_on_front` / `page_on_front` / `page_for_posts` (static home page → EzyPlatform page slug `home`; posts page → posts list), `permalink_structure`, `category_base`, `tag_base`, `posts_per_page`, `date_format`, `time_format`, `timezone_string` / `gmt_offset`, `WPLANG`, `template` / `stylesheet` (theme), `active_plugins`, `sidebars_widgets` + `widget_*` (sidebar/footer widgets to rebuild as HTML).

## Content transform (`post_content`)

Apply in this order and unit-test each on real samples:

1. **Page builders**: if `_elementor_data` (JSON), `_fl_builder_data`, WPBakery `[vc_row]`, Divi `[et_pb_section]` is used, `post_content` is not the real page. Prefer the rendered HTML: fetch the live page and take the article/main element (strip builder wrappers and inline scripts, keep the structure and classes you will style), or ask the user whether to simplify the layout.
2. **Gutenberg**: remove block comments `<!-- wp:... -->` / `<!-- /wp:... -->`, keep the inner HTML; dynamic blocks without HTML (`wp:latest-posts`, `wp:shortcode`, `wp:embed` with only a URL, `wp:block {"ref":N}` reusable blocks → content of that `wp_block` post) must be rendered or replaced.
3. **wpautop** for classic content (no block comments, no `<p>`): double line breaks → `<p>`, single → `<br>`, not inside `<pre>`, `<script>`, `<style>`, block-level tags. Port WordPress' `wpautop` logic; do not use a naive replace.
4. **Shortcodes**: `[caption]` → `<figure><img><figcaption>`; `[gallery ids=..]` → a grid of the migrated images; `[embed]URL[/embed]` and bare YouTube/Vimeo/Twitter URLs on their own line → responsive iframe/blockquote; `[audio]`, `[video]` → `<audio>`/`<video>`; contact form shortcodes (CF7, WPForms) → the EzySupport Contact Us form; unknown shortcodes → list them with counts and ask; never leave raw `[shortcode]` text on a page.
5. **URLs**: every `src`, `srcset`, `href` to `wp-content/uploads` → the media map (drop `srcset`/`sizes` or rebuild from the original); internal links (`https://old-domain/...`, `/?p=123`, `/?page_id=5`, `/category/x`) → the new URLs from the URL map; keep external links.
6. **Cleanup**: remove WordPress-only classes that carry no style (`wp-image-123`, `size-large` can stay if styled), emoji scripts, injected tracking/spam scripts (e.g. a `<script id='globalsway'>` tail found by the official plugin), empty paragraphs; keep `id`s used by anchors. Do not sanitize away iframes/embeds the user wants.
7. `shorted_content` / summary: plain text, entities decoded, ~160 characters, cut on a word.
