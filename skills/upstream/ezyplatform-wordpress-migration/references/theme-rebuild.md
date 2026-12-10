# Rebuild the WordPress look as an own EzyPlatform theme

The other way to rebuild the look (the first is page fragments on Freestyle, `references/ui-rebuild.md`): write a real EzyPlatform theme project (Java + Thymeleaf) that ports the WordPress theme, with the skill **ezyplatform-develop** (`ezydev`). Read that skill's `SKILL.md` before starting; it owns the tooling (setup, create, link, export, decompile) and the generated project's `AGENTS.md` / `SKILL.md` own the coding rules. This file only says what to build for a WordPress migration.

## When to choose it

| | Freestyle + fragments | Own theme |
|---|---|---|
| Needs | the admin API only | a native EzyPlatform on this computer + JDK 8, Maven, SDK (`ezydev setup`, 5-15 min once) |
| Speed of a change | save a fragment, instant | `ezydev export` (1-5 min) |
| WordPress URLs | `uri_pattern` pages + Nginx redirects | real controllers: `/{year}/{month}/{slug}`, `/category/...`, `/page/{n}`, `/feed/`, `/?p=`, `/wp-content/uploads/...` 301, real 404 |
| Archives | what `ezyfunctions` give | any query (child categories, page numbers, counts) |
| Result | content in the site's database | a theme the user owns, versioned, reusable on other sites, extendable with more features |

Recommend it when the user wants WordPress behaviour exactly (404 status, numbered pages, RSS, child-category archives), plans to add features later, or wants the theme as their own product. The data migration (`references/mapping.md`) is the same for both ways.

## Steps

1. **Tools.** `fetch_skills.py --with-develop`, then `ezydev check` and `ezydev setup` (tell the user it downloads the development tools). Development needs the EzyPlatform files on disk: a local native install (the one from ezyplatform-install is fine). For a remote production site, develop against a local copy (install EzyPlatform locally and run the migration tool against it too), then ship the theme.
2. **Project.** `ezydev create <site-name> --group <reversed domain or com.mycompany> --modules theme --out <workspace>` (add `web-plugin` only when the site needs its own public APIs, e.g. a feed endpoint that is not a view, `admin-plugin` for settings screens). From the project root: `ezydev link ezyarticle` (+ `ezysupport` for the contact form, `ezyseo`), `ezydev export` once (the project theme becomes the active theme, Freestyle is deactivated: say so first). Read the generated `AGENTS.md` and `SKILL.md`.
3. **Learn from Freestyle, do not copy it.** Freestyle is a working EzyArticle theme: its templates are in `$EZYPLATFORM_HOME/web/themes/freestyle/resources/templates`; read its controllers with `ezydev find-class FreestylePostController` + `ezydev decompile ...`. The pattern:
   - `templates/page.html` defines the `head` and `body` fragments that the platform layout `ezytheme` includes; page templates use `layout:decorate="~{ezytheme}"`.
   - View controllers extend EzyArticle's web controllers (`PageController`, `PostController`, `HomeController`, `SearchController`, `EzyArticleErrorController`) and only add data through the hooks `decoratePageDetailsView`, `decoratePostDetailsView`, `decoratePostsView`. Reuse EzyArticle services (inject them, read the decompiled class for methods) before writing queries.
   - `module.properties` of the theme has `dependencies=ezyarticle` (plus every plugin the theme uses).
4. **Port the WordPress theme** (from `migration/screens/wp/*-styles.json`, `design.md`, the theme's own `style.css` when its license allows copying it, most WordPress themes are GPL):

   | WordPress template | Theme |
   |---|---|
   | `header.php`, `footer.php`, sidebars/widgets | `fragments/header.html`, `fragments/footer.html`, `fragments/sidebar.html` (menus from EzyArticle menus, widgets as real data: recent posts, categories, search) |
   | `front-page.php` / `home.php` | home template (static front page from the migrated `home` page, or the latest posts) |
   | `single.php` | `posts/details.html`: title, meta line, featured image, content, tags, author box, previous/next post, comments |
   | `page.php` + page templates | `pages/details.html` (+ one template per WordPress page template in use) |
   | `archive.php`, `category.php`, `tag.php`, `author.php` | one archive template with a title block per kind |
   | `search.php`, `404.php` | search template, 404 template served with HTTP 404 |
   | `comments.php` | `fragments/comments.html`: threaded list + form that posts to `POST /api/v1/posts/{postId}/comments/add` (web, JSON `{content, authorName, authorEmail, authorUrl, parentId}`); visitors without an account can comment when **EzyArticle → Settings → must authenticate to comment** is off |
   | `style.css`, `functions.php` enqueues, block styles | `static/css/<site>.css`, `static/js/<site>.js`; the WordPress block classes found in the content (`wp-block-*`, `align*`, `has-*`) |

5. **WordPress URLs as controllers** (a `@Controller` in the theme, `@DoGet` per shape, extend or call EzyArticle's controllers/services):
   - `/{year}/{month}/{slug}` (and the other permalink structures found in the inventory): render the post; when year/month do not match its `publishedAt`, 301 to the right URL.
   - `/category/{slug}`, `/category/{parent}/{slug}`, `/tag/{slug}`, `/author/{nicename}` (the `wpUserNiceName` user meta), each with `/page/{n}`: posts of the term **and its child terms** for categories, numbered pages with `posts_per_page` from WordPress. EzyArticle's list API pages with tokens; for numbers add a count + offset query (a repository method on `ezyarticle_posts` / `ezyarticle_post_terms` that follows an existing index, see the project's `SKILL.md`).
   - `/?p=<id>`, `/?page_id=<id>`, `/?cat=<id>` (by the stored WordPress ids), `/?s=<keyword>` on the home controller: 301 / search.
   - `/feed/`, `/category/{slug}/feed/`: RSS 2.0 (`application/rss+xml`) of the latest posts.
   - `/wp-content/uploads/{year}/{month}/{file}`: 301 to `/api/v1/media/<name>` from the media map (keep the map in the database, e.g. `ezy_data_meta` `wpUploadPath`, or a JSON resource generated by the migration tool).
   - Unknown slugs: HTTP 404 with the theme's 404 template (`curl -sI` must say 404).
   - Check every route after export: EzyArticle already owns `/{slug}`, `/pages/{slug}`, `/posts`, `/posts/{slug}`; a duplicated URI shows in `web-server.log`.
6. **Build loop.** Group template/CSS changes, `ezydev export`, then `compare_sites.mjs compare --only <pairs touched>` and `urls`. Fix build errors from the `[ERROR]` lines only; never disable checkstyle.
7. **Ship.** `ezydev export` builds the theme zip in the project's `target`. For a remote production site, ask the user how to install it there: publish it on the ezyplatform.com market (private or paid, skill `ezyplatform-market-submit`/`release-ezyplatform-plugin` if available) and install from **Modules**, or copy the module to the server's `$EZYPLATFORM_HOME/web/themes/<name>` and activate it with `cli.sh "activate theme <name>"` + restart. Run the data migration against production after the theme is active, then the compare and URL checks against the production URL.
