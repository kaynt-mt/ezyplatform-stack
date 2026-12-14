# Plan for `docs/plans/plan-wordpress-migration.md`

Follow the structure of the token-saving workflow's `references/plan-template.md` (status line, decisions, steps, test phases, task queue, notes). Fill the decisions from the interview; adapt the steps and queue to the scope (drop stages the user did not choose, split big stages: `B5.1 posts`, `B5.2 comments`).

## Decisions to record

Source access (DB host/dump, prefix, uploads location; env var names for passwords, never the values), target admin URL and web URL, mode `sql` or `api` (and who allowed direct writes, date), backup location, scope (types, statuses, users → admins rule, comments, menus, languages, custom types, WooCommerce), URL strategy, password policy, look (match closely / refresh), pages that define the look, timezone, plugins/theme to install.

## Steps

- B0 Connect: fetch skills, ezylogin CLI login, install ezyarticle + freestyle (+ ezyseo, ezysupport, ezymail as decided), read site languages; `sql` mode: DB connection check and `SHOW CREATE TABLE` of target tables into `migration/target-schema.sql`.
- B1 Inventory tool and `migration/inventory.md`.
- B1.5 Advanced features: `features.md`, market search, candidates installed on the test site, `plugin-fit.md`, user decision per feature (`references/plugin-matching.md`); add one migration stage + page tasks per chosen plugin.
- B2 Tool skeleton: config, WP reader, target writer (`sql`/`api`), state, reports, `--dry-run/--limit/--only/--since`, backup command.
- B3 Content transformer + tests on samples from the inventory.
- B4 Media stage + URL map.
- B5 Terms, users, posts/pages (+ featured images, post-terms, i18n), comments, menus, settings stages.
- B6 Real run: backup, `--limit 10`, user check, full run, index appenders restart, web restart.
- B7 Capture WordPress: screenshots, `styles.json`, `design.md`, widgets list.
- B8 Common fragments (styles, header, footer, scripts), Freestyle settings, logo, favicon.
- B9 Home, post details, posts list/category, page details, search, 404.
- B10 URLs: uri patterns, redirects file, ezyseo sitemap/robots.
- B11 Delta run and cut-over checklist.

Way B (own theme) replaces B8-B10 with: B8 tools (`ezydev setup`) + theme project (`create`, `link ezyarticle`, first `export`); B9 layout, header/footer/sidebar, home, single, page, archive, search, 404, comments; B10 WordPress URL controllers (permalinks, archives with child terms and `/page/{n}`, `?p=`, feed, uploads 301, real 404); split them per template when they grow.

## Test phases

- T0 Access: WP read works, EzyPlatform login works, (sql) backup + restore of one table tested on a copy.
- T1 Inventory: counts match the WordPress admin screens (Posts, Pages, Media, Comments, Users).
- T2 Dry run: no errors, every shortcode/block in the inventory handled, transformer tests pass.
- T3 Data: counts per type/status equal WordPress (minus planned skips, listed); 20 random posts: title, slug, date, author, categories/tags, featured image, content images load, internal links point to the new site; comment threads and counts; menus; re-run creates nothing new (idempotent).
- T4 Look: `compare_sites.mjs compare` on `pairs.json`: every pair same title/H1, text similarity ≥ 0.9, no broken images, no console errors, desktop + mobile; user approves the look.
- T5 URLs: `compare_sites.mjs urls` on the whole URL map: all 200 or 301 to the right target.
- T6 Acceptance: delta run, search finds migrated posts, comment form, contact form, password reset mail, admin sign-in, sitemap, HTTPS after DNS.

## Queue

```
- [ ] B0 | scaffold | connect, login, install plugins/theme, target schema, ref: Steps B0
- [ ] T0 | test | access checks, ref: Test T0
- [ ] B1 | code | inventory tool + inventory.md, ref: Steps B1
- [ ] T1 | test | inventory vs WordPress admin counts, ref: Test T1
- [ ] B1.5 | code | advanced features -> market plugins, fit report, user decision, ref: Steps B1.5
- [ ] B2 | scaffold | migration tool skeleton, ref: Steps B2
- [ ] B3 | code | content transformer + tests, ref: Steps B3
- [ ] B4 | code | media stage + URL map, ref: Steps B4
- [ ] B5 | code | terms, users, posts, comments, menus, settings stages, ref: Steps B5
- [ ] T2 | test | dry run, ref: Test T2
- [ ] B6 | code | real run (backup, limit 10, user check, full), ref: Steps B6
- [ ] T3 | test | data checks, ref: Test T3
- [ ] B7 | code | capture WordPress look, ref: Steps B7
- [ ] B8 | code | common fragments + settings, ref: Steps B8
- [ ] B9 | code | page kinds, ref: Steps B9
- [ ] T4 | test | compare loop until it matches, ref: Test T4
- [ ] B10 | code | URLs and redirects, ref: Steps B10
- [ ] T5 | test | URL check, ref: Test T5
- [ ] B11 | code | delta run + cut-over checklist, ref: Steps B11
- [ ] T6 | test | acceptance, ref: Test T6
```

B6 and T4 need the user (approval of the first 10 posts, approval of the look): the session marks the task `[!]` with the question when it reaches that point, so the runner stops and notifies the user.

In this migration, `code` tasks may run the tool in `--dry-run` and the transformer tests (they touch nothing); real writes happen only in B6/B11 after the backup and the user's OK.
