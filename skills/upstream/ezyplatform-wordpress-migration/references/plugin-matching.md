# Advanced features: find EzyPlatform market plugins that fit

WordPress sites get most of their advanced features from plugins (shop, forms, memberships, courses, events, bookings, forums, ratings, newsletters, social login, multilingual, SEO, backups). For each feature the user really uses, find the EzyPlatform market plugin that does the same job, install it on a **test** EzyPlatform, check how well it fits, and let the user decide before anything is migrated or installed on the live site.

## 1. List the features in use

From the inventory: `active_plugins` (decoded), their tables (`SHOW TABLES LIKE '<prefix>%'` beyond the core ones: `wc_*`, `woocommerce_*`, `gf_*`, `wpforms_*`, `learndash_*`, `bp_*`...), their options (`SELECT option_name FROM <prefix>options WHERE option_name LIKE '<plugin>%'`), their custom post types and taxonomies (`post_type` counts), their shortcodes and blocks in the content, and the pages that show them. For each plugin write one line in `migration/features.md`: plugin, what it does on this site (not in general), how much data (rows), which pages use it, and whether the user still needs it (ask; dead plugins are common). Plugins that EzyPlatform does not need at all (cache, minify, security hardening, backups to a WordPress host, page builders, classic editor, importers) are listed as "not needed" with the reason.

## 2. Search the market

The market API is public (`https://ezyplatform.com`):

| Request | Result |
|---|---|
| `GET /api/v1/market/items?limit=100[&keyword=<k>][&category=<c>]` | the catalog: `name`, `displayName`, `shortDescription`, `category`, `tags`, `price`, `formattedPrice`, `includeModuleTypes`, `latestVersion`, `downloadCount`, `ratingScore`; page with `pageToken` |
| `GET /api/v1/released-projects/<name>` | details: description, latest version, module types, price |
| `GET /api/v1/projects/<name>/docs`, `GET /api/v1/projects/<name>/docs/<slug>/markdown` | the plugin's documentation |

With the ezyplatform-develop skill the same is `ezydev market search --limit 100`, `ezydev market info <name>`, `ezydev market docs <name>`, `ezydev market doc <name> <slug>`. Keyword search matches names mostly: read the whole catalog once (save it to `migration/market-catalog.json`, do not paste it into the chat) and match by description, category and tags. Candidates to check first (verify each on the market, names change):

| WordPress | EzyPlatform candidates |
|---|---|
| WooCommerce, Easy Digital Downloads | `ecommerce` (+ `ezypayment`, `ezydelivery`, `accounting`, `graphql`) |
| Contact Form 7, WPForms, Gravity Forms (contact) | `ezysupport` (Contact Us, captcha) |
| Yoast SEO, Rank Math, AIOSEO, XML sitemaps | `ezyseo` |
| WPML, Polylang | built-in web languages + EzyArticle translations |
| Nextend Social Login, login/registration plugins | `ezylogin` |
| Newsletter, Mailchimp for WP, MailPoet | `ezymail`, `ezymarketing` |
| LearnDash, LifterLMS, Tutor LMS | `elearning` |
| bbPress, BuddyPress, wpDiscuz, Q&A plugins | `community`, `stackask`, `ezychat` |
| WP-PostRatings, review plugins | `ezyrating` |
| Download Monitor, file managers | `file-manager` |
| Wordfence, Akismet | `ezydefence` |
| UpdraftPlus, backup plugins | `data-backup` |
| CRM / lead plugins | `ezycrm`, `ezysupport` user creator |

## 3. Download and check the fit (test site only)

For each candidate the user wants to consider:

1. **Install it on the local/test EzyPlatform**, never first on the live site: `cli.sh "install <name>"` + `activate all <name>` + restart (local install), or `ezydev install-plugin <name>` / `ezydev link <name>`, or the admin API (`references/api.md`). Dependencies come with it. A paid plugin: read its market page and docs only, tell the user the price and ask before buying.
2. **Read what it really does**: its docs; its tables (`ezydev tables <name>` or `SHOW TABLES LIKE '<name>%'` + `SHOW CREATE TABLE`); its admin menu and screens (open them, take screenshots); its web pages and public APIs (templates in `$EZYPLATFORM_HOME/web/plugins/<name>/resources/templates`, `ezydev find-class` + `ezydev decompile` for controllers and request classes); its settings.
3. **Compare feature by feature** with what the WordPress plugin does **on this site** (step 1), and check the data can move: for each WordPress table/option, the EzyPlatform table/API that receives it, and what has no place.
4. **Try the main flow** on the test site with 2-3 real records migrated (a product and an order, a course and a lesson, a form submission...): the visitor path and the admin path, in a browser.

Write `migration/plugin-fit.md`, one block per feature:

| Field | Content |
|---|---|
| WordPress plugin | name, what it does here, data size |
| EzyPlatform plugin | name, version, price, module types, dependencies |
| Fit | full / partial / none, one line per sub-feature (e.g. variable products: yes; subscriptions: no) |
| Data | what migrates (tables → tables/APIs), what is lost |
| Gaps | what is missing and how to fill it: setting, own theme template, own web/admin plugin with ezyplatform-develop, or drop |
| Effort and cost | price, extra tasks for the plan |
| Recommendation | use / use + build the gap / build own / drop |

## 4. Decide with the user, then plan

Show the user a short summary of `plugin-fit.md` (one line per feature with the recommendation and the price) and ask for each: use the plugin, build the missing part, or drop the feature. Record the answers in the plan's decisions, then add tasks to the queue: install on the live site (with the user's OK, restart), a migration stage per plugin (same rules as the core stages: idempotent, WordPress ids in meta, dry run first, reports), pages/templates that show the feature (way A or B), redirects for its URLs (`/product/<slug>/`, `/shop/`, `/courses/...`), and a compare/URL check for its pages. Uninstall the candidates the user rejected from the test site.
