---
name: ezyplatform-wordpress-migration
description: Migrate a WordPress site to EzyPlatform for a non-technical user (vibe coder), end to end - organizes the work into a plan of small tasks with the token-saving workflow skill (one task per fresh session), signs in to the EzyPlatform admin with EzyLogin CLI login, installs EzyArticle and the other plugins the site needs, inventories the WordPress database (post types, taxonomies, menus, plugins, permalinks, shortcodes, blocks), finds EzyPlatform market plugins for the advanced features the WordPress plugins provide (shop, forms, courses, forums, newsletters...), installs them on a test site and checks how well they fit before the user decides, writes its own migration tool that reads the WordPress SQL directly and writes straight into the EzyPlatform database (only when the user allows it and has DB access, after a backup) or else through the EzyPlatform admin APIs, moves media, users, categories, tags, posts, pages, comments, menus and site settings, keeps the old URLs working, rebuilds the look (header, footer, home, post, category, page) either as page fragments on the Freestyle theme or as the user's own EzyPlatform theme project built with the ezyplatform-develop skill, then opens both sites in a browser, compares screenshots and content page by page and fixes until the EzyPlatform site matches the WordPress one. Use when the user asks to "chuyển WordPress sang EzyPlatform", "migrate wordpress", "chuyển web wordpress", "chuyển dữ liệu từ wordpress", "làm lại trang wordpress trên ezyplatform", "move my WordPress blog/site to EzyPlatform", or to import WordPress posts, pages, users or comments into EzyPlatform.
---

# Migrate a WordPress site to EzyPlatform

The user has a WordPress site and wants the same site (content, URLs, look) running on EzyPlatform. They are usually a vibe coder: they know their site, not SQL or EzyPlatform internals. You do every technical step; ask only for access, decisions that belong to them and approvals. Talk in their language, briefly. Done means the EzyPlatform site shows the same content at the same URLs and looks like the WordPress site on desktop and mobile, checked in a browser, not that a script ran.

`<skill>` is the folder of this file.

| File | When |
|---|---|
| `references/plan-queue.md` | step 2: the plan and its task queue |
| `references/wp-inventory.md` | step 4: SQL that describes the WordPress site |
| `references/plugin-matching.md` | step 4b: advanced features → market plugins, install on a test site, fit report |
| `references/mapping.md` | step 5: WordPress → EzyPlatform tables, fields, statuses, content cleanup |
| `references/api.md` | step 5 in API mode, step 3 plugin install |
| `references/ui-rebuild.md` | step 6, way A: Freestyle, pages, page fragments, `ezyfunctions`, menus, URL patterns |
| `references/theme-rebuild.md` | step 6, way B: own theme project with ezyplatform-develop |
| `scripts/fetch_skills.py` | step 1: download the helper skills |
| `scripts/compare_sites.mjs` | steps 6-7: screenshot and compare WordPress vs EzyPlatform pages, check every old URL |

## Rules

- **WordPress is read-only.** Never write to the WordPress database or files. Prefer a read-only DB user or a SQL dump imported into a local MySQL/MariaDB (`wp_source` database).
- **Direct writes to the EzyPlatform database only with explicit consent**, and only after `mysqldump` of every EzyPlatform table into `migration/backups/<time>.sql` (tell the user where it is and how to restore it). No consent or no DB access → API mode. Ask once; record the answer in the plan.
- Secrets (DB passwords, admin token, `wp-config.php` salts) only in environment variables (`WP_DB_PASSWORD`, `EZY_DB_PASSWORD`) or files outside the project with mode 600. Never print them, never write them into the plan, the tool's config, logs or chat.
- Run every write first as a dry run on a small sample (10 posts), show the counts, then the full run. The tool must be idempotent (re-running skips what exists) and resumable, so a delta sync before switching DNS is just another run.
- Only real content. Never invent posts, images, authors or comments. If something cannot be migrated (a WordPress plugin feature with no EzyPlatform equivalent, a premium theme widget, an unknown shortcode), list it and ask **before** dropping or replacing it; the same for roles (who becomes which kind of admin).
- Do not create extra admin accounts (a "migration bot") for yourself: use the user's approved token or the database. If one is unavoidable, say so and delete it when the migration is done.
- The migration is not done, and you do not report it as done, before step 7 (compare in a browser and URL check) has run.
- Installing plugins, switching the theme, restarting and changing DNS affect the live site: say what and why, then do it after the user agrees.
- Keep the plan's queue true even when you do several tasks in one interactive session: mark `[x]` and add a note per task as you finish it, so a new session can continue.
- Save tokens with the token-saving workflow: one task per fresh session, the plan is the memory, generators and scripts over hand-written repetitive code, narrow reads (`grep -n`, line ranges), never dump whole SQL dumps, logs or HTML pages into the context (query counts and samples instead).

## Steps

### 1. Get the helper skills

```bash
python3 -I <skill>/scripts/fetch_skills.py            # into ~/.claude/skills (use --dest for another AI tool)
python3 -I <skill>/scripts/fetch_skills.py --with-install   # also ezyplatform-install, when EzyPlatform is not installed yet
python3 -I <skill>/scripts/fetch_skills.py --with-develop   # also ezyplatform-develop, for an own theme (step 6, way B)
```

It downloads `token-saving-workflow` (plan → scaffold → one task per session → self test, runner `run_tasks.py`, notifications) and `ezyplatform-ezylogin-cli-login` (`ezylogin.py login/call/upload`), and prints `RESULT_<NAME>=<folder>`. Read each `SKILL.md` when you reach the step that uses it. If a skill with the same name is already available to you, use that one.

No EzyPlatform yet: install it with `ezyplatform-install` (native mode for a local test; on the user's VPS for production), then come back.

### 2. Interview and plan (interactive session)

Ask one group at a time, with suggested answers the user can accept:

1. **Source**: WordPress URL; how you can read the data: DB host/port/name/user (password typed into an env var by the user, or a `.sql` dump file); table prefix (from `wp-config.php` `$table_prefix`, default `wp_`); where `wp-content/uploads` is (folder, zip, SSH/SFTP, or download over HTTP from the live site).
2. **Target**: EzyPlatform admin URL; is it a fresh site or does it already have content; can you reach its MySQL (host, db name, user) and **may you write into it directly** (explain: faster, keeps dates/authors/comments exactly, needs a backup first; otherwise everything goes through the admin API, slower, and comments cannot keep their original authors/dates).
3. **Scope**: posts, pages, categories, tags, media, comments, users (and which WordPress roles become EzyPlatform admins), menus, site title/logo/favicon; custom post types and WooCommerce products (ask: skip, migrate later with the E-Commerce plugin, or turn into posts); multilingual (WPML/Polylang); drafts and private posts.
4. **URLs and look**: keep the same URLs (default yes); the pages that matter most for the look (home, a post, a category, a page, search, 404); match the current theme closely or take the chance to refresh it; how to build the look (step 6): **A** page fragments on Freestyle (no programming tools, changes are instant, URLs through URL patterns and Nginx redirects, archives limited to what the template functions give) or **B** an own theme project (exact WordPress behaviour: real 404, `/page/2/`, RSS, child-category archives, previous/next; the user owns a reusable theme; needs JDK/Maven/SDK on this computer and a few minutes per build). Recommend A for a simple blog, B when exact behaviour or future features matter.
5. **Features EzyPlatform does differently** (ask now, not after the build): comments (visitors without an account can comment only when **EzyArticle → Settings → must authenticate to comment** is off; ask which they want), parent category archives (WordPress also lists posts of child categories), page numbers `/page/2/` (EzyPlatform pages with next/previous tokens), RSS `/feed/`, password-protected posts (EzyPlatform's own password page), contact forms (EzySupport form).
6. **Passwords**: WordPress hashes do not work on EzyPlatform (see `references/mapping.md`): users must set a new password (EzyLogin forgot-password) unless the hash is plain bcrypt. Get an OK on the announcement wording.

Then follow the token-saving workflow phase 1: write `docs/plans/plan-wordpress-migration.md` in the working folder (`migration/` holds the tool, config, reports, screenshots, backups) with the decisions, the steps and test phases from `references/plan-queue.md`, and the task queue. Offer to set up notifications and to run the queue with `run_tasks.py`.

### 3. Connect and install (task B0)

1. EzyLogin missing on a fresh site (`status` = `not-installed`): the admin API cannot install it without a login. If EzyPlatform runs on this computer (installed by `ezyplatform-install`: `<dir>/ezyplatform/cli.sh`, JDK in `<dir>/jdk`, on macOS `<dir>/jdk/Contents/Home/bin`), install every plugin there without the browser: `PATH=<jdk bin>:$PATH sh cli.sh "install <name>"` for each, then `sh cli.sh "activate all <name>"` for each, then `sh cli.sh "restart"` once and wait until admin and web answer (Docker install: `docker compose exec -T -w /app/ezyplatform ezyplatform bash cli.sh "<command>"`). Remote site: the user installs EzyLogin in **Modules** (or you do it in the browser after they sign in).
2. CLI login is off by default: the user ticks it once in `<admin>/ezylogin/settings/regular` (or you in the browser after they sign in; direct DB only with consent). Then sign in with the ezylogin-cli skill: `status`, `login` (user approves in the browser), `whoami`. When you cannot show the approval link while `login` waits (non-interactive run), ask the user to run the login themselves and continue when `whoami` works.
3. Install and activate through the API, after telling the user the site restarts for 1-3 minutes: **ezylogin** (already needed for the login), **ezyarticle**, theme **freestyle**; optional **ezyseo** (sitemap, robots), **ezysupport** (contact form), **ezymail** (mails for password reset and comments), **ecommerce** only if products are in scope. API in `references/api.md` (install from the market, activate with dependencies, one restart at the end).
4. Read the site's languages and URLs (`GET /api/v1/settings`, `/api/v1/settings/web-url`); for direct DB mode also run `SHOW TABLES` on the EzyPlatform DB and `SHOW CREATE TABLE` for the tables in `references/mapping.md` (the scripts may have new columns; trust the live DB).

### 4. Inventory WordPress (task B1)

Write `migration/tools/wp_inventory.py` (or `.sh` with the `mysql` client) that runs the queries in `references/wp-inventory.md` and writes `migration/inventory.md`: counts per post type and status, taxonomies and term counts, users per role, comments per status, menus and locations, active plugins and theme, permalink structure, front page settings, shortcodes and Gutenberg blocks in use (with counts), page builders (Elementor, WPBakery, Divi: their content is in postmeta, not `post_content`), SEO plugin, multilingual plugin, upload size. Show the user a short summary and confirm the scope again for anything surprising.

### 4b. Advanced features → market plugins (task B1.5)

For every WordPress plugin that gives the site a feature the user still needs (shop, forms, memberships, courses, events, bookings, forums, ratings, newsletters, social login...), follow `references/plugin-matching.md`: list the features really in use, search the EzyPlatform market catalog, install the candidates on a **test** EzyPlatform, check the fit feature by feature and try the main flow with a few real records, then write `migration/plugin-fit.md` and let the user choose per feature: use the plugin, build the missing part (own theme or plugin with ezyplatform-develop), or drop it. Never buy a paid plugin or install on the live site without the user's yes. Each chosen plugin adds its own migration stage, pages and URL checks to the plan.

### 5. Migration tool (tasks B2-B6)

Write the tool yourself in `migration/tools/wp2ezy/` (Python 3 + `pymysql`, or the language the user prefers), from `references/mapping.md`:

- `config.json` (no secrets): source DB, prefix, uploads location, target mode `sql` or `api`, admin URL, table prefixes, timezone, scope, batch size.
- Stages, each idempotent and resumable, in this order: `media` → `terms` → `users` → `posts` (posts and pages, featured images, post-terms) → `comments` → `menus` → `settings` → `redirects`. Every stage reads WordPress in id order with `WHERE id > :last LIMIT :batch`, records the WordPress id on the created row (`wpPostId`, `wpTermId`, `wpUserId`, `wpCommentId`, `wpAttachmentId` meta, see mapping) and stores `last id` in `migration/state.json`.
- `--dry-run` (read + transform + report, no write), `--limit N`, `--only <stage>`, `--since <datetime>` (delta: rows modified after a time).
- `migration/reports/<stage>.json`: created, skipped (exists), failed (with reason), plus the WordPress-URL → EzyPlatform-URL map for every post, page, term and media file.
- The content transformer (`references/mapping.md` "Content") is its own module with tests on real samples from the inventory (classic editor post, Gutenberg post, each shortcode found, a gallery, an embed).

Mode `sql`: back up first; one transaction per batch; insert parents before children; set the same `created_at`/`updated_at`/`published_at` as WordPress in the timezone EzyPlatform uses (create one test post through the API, read its row, compare with the admin's display to learn the zone; delete it). After the run: start (or restart) the EzyArticle index appenders so search finds the posts, `PUT /api/v1/settings/data-appenders/<name>/start` (`/restart` when already started) for `ezyarticle_post_title_index`, `ezyarticle_post_author_index`, `ezyarticle_terms_index` (or the rows on the EzyArticle settings page), then restart web so menus, settings and URL patterns reload. Check `/?s=<a word from a post>` finds it.

Mode `api`: token from ezylogin-cli (`ezylogin.py call`), endpoints in `references/api.md`; throttle (5-10 requests/second), retry on 5xx, log every non-2xx response body to the report.

Media in both modes goes through the media API (`/api/v1/media/add`), so files land in the right folder with the right record; the tool keeps a map from every WordPress upload URL (including the resized `-300x200` variants and `srcset` entries) to `/api/v1/media/<name>`.

Run order: dry run → `--limit 10` real run → user checks those 10 in the admin and on the site → full run → T3 data checks.

### 6. Rebuild the look (tasks B7-B9)

Way B (own theme): follow `references/theme-rebuild.md` instead of the list below; the capture (1) and the URL goals (4) are the same.

Way A: read `references/ui-rebuild.md`. In short:

1. Capture the WordPress site first: `compare_sites.mjs capture` for the key pages at 1440 px and 390 px into `migration/screens/wp/`, plus colors, fonts, logo, favicon, header/footer structure and menu (read the theme's CSS variables / computed styles, do not copy minified theme code blindly; copying the theme's own CSS/images is fine when the theme's license allows it, most WordPress themes are GPL, premium ones may not be).
2. Freestyle settings: main navbar menu, footer copyright, layout.
3. Pages and fragments through `save-simply`: the home page (slug `home`), page fragments for post details, post list / category, page details, search and error pages (Thymeleaf content using the view variables the admin lists for each fragment), header and footer.
4. Keep the URLs: same slugs; URL patterns (`uri_pattern`) or redirects for date-based permalinks, `/category/<slug>`, `/tag/<slug>`, `/author/<name>`, `/page/2`, `/feed`, `/wp-content/uploads/...`.

### 7. Compare and fix until it matches (tasks T4, T5)

```bash
cd migration/tools && npm init -y >/dev/null && npm i playwright-core --silent   # once; pixelmatch + pngjs optional for pixel diff
node <skill>/scripts/compare_sites.mjs compare --pairs migration/pairs.json --out migration/screens/run-<n>
node <skill>/scripts/compare_sites.mjs urls --urls migration/reports/url-map.json --base https://<new-site> --out migration/screens/urls
```

- `pairs.json`: `[{"name":"home","wp":"https://old/","ezy":"https://new/"}, ...]`, one entry per page kind plus 10-20 random posts and pages from the URL map.
- `compare` writes `report.html` (side by side, desktop and mobile) and prints one line per pair: HTTP status, title, H1, text similarity, image counts and broken images, links, console errors, pixel difference when pixelmatch is installed. Read the printed lines; open only the screenshots of pairs that fail; shrink an image before reading it and never read one twice.
- Fix the biggest difference first (missing content > broken images/links > layout > spacing/colors), re-run only the pairs it affects. Stop when every pair has the same content (text similarity ≥ 0.9, no broken images, same H1/title) and the user agrees the look matches on desktop and mobile; show them `report.html` and the live pages.
- `urls` requests every old URL path on the new site and fails anything that is not 200 or a 301/302 to the right page.

### 8. Cut over (task B11, T6)

Before DNS changes: delta run (`--since` the first run), `urls` check again, sitemap (`/sitemap.xml` with ezyseo) and robots, contact forms and comments work, admins can sign in, password-reset mail arrives (EzyMail configured by the user). Then point the domain (EzySupport Nginx/Certbot, or the user's hosting), check HTTPS, and keep WordPress read-only for a few weeks as a fallback. Tell the user to submit the new sitemap in Google Search Console.

## Report

In the user's language: what was migrated (counts per type, from the reports), what was not and why, the old → new URL handling, the plugins/theme installed, where the backup is, what the users must do (new password), the compare report, and the switches left for them (mail service, payment, DNS). No logs, no passwords, no token.

## Later requests

| User says | Do |
|---|---|
| WordPress got new posts | `wp2ezy --since <last run>`, then `compare` on the new posts |
| one page looks different | add it to `pairs.json`, compare, fix that fragment/page only |
| migrate WooCommerce products | install `ecommerce`, add a `products` stage, map products, variations, categories, prices; ask about orders and customers separately |
| restore after a bad direct run | `mysql <ezy db> < migration/backups/<time>.sql` after the user agrees, then restart web and admin |
