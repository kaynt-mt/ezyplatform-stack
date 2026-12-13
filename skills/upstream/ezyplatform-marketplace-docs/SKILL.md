---
name: ezyplatform-marketplace-docs
description: Write, pull, edit and push the marketplace documentation of the current EzyPlatform plugin/theme project to ezyplatform.com (the docs at https://ezyplatform.com/account/projects/<project>/docs) using a local `marketplace/` folder (one sub-folder per doc with content.md, meta.json, media/). Also pulls and updates the project's marketplace description, short description, tags and intro YouTube video (the "Edit" page at https://ezyplatform.com/account/projects/<project>/edit). Use when the user asks to write/update/translate plugin docs for the marketplace ("viết docs", "docs lên chợ", "marketplace docs"), to update the plugin description ("cập nhật mô tả plugin", "mô tả trên chợ"), to pull existing docs, to preview a doc locally in the ezyplatform.com layout, to take annotated screenshots for a doc, to save a doc as draft or to publish it.
---

# EzyPlatform marketplace docs

Manage the docs of the project in the current working directory on https://ezyplatform.com through `ezydocs.js` (Node 18+, no npm dependency). All server calls go through the script; never call the API by hand. The user must own the project on ezyplatform.com (the project is created when the plugin/theme is submitted to the marketplace).

```bash
D=<the folder that contains this SKILL.md>
node $D/ezydocs.js <command> ...   # run from the project root
```

Optional tools, only for some features: Java (JDK 8+) and a local EzyPlatform installation with the `markdown` and `ezyarticle` web plugins for `preview`; Playwright for screenshots.

## Local layout

```
marketplace/
  project.json            {"baseUrl","projectId","projectName","displayName"}
  <slug>/                 folder name = slug when first created/pulled, never renamed afterwards
    content.md            default-language version (no `language` sent to server)
    content.vi.md         optional translation, sent with language "vi" (any <lang> works)
    meta.json
    media/                images used by the doc, named by their server media name
```

`meta.json` (written by the script, edit only `type`, `priority`, `titles`):

```json
{
  "id": 123,
  "type": "PROJECT_DOCUMENT",
  "status": "DRAFT",
  "priority": 0,
  "slug": "getting-started",
  "titles": { "default": "Getting started", "vi": "Bắt đầu" },
  "media": [{ "original": "login-screen.png", "name": "a1b2c3.png", "id": 55 }],
  "sync": { "updatedAt": 1761456000000, "hashes": { "default": "...", "vi": "..." } }
}
```

- `type`: `PROJECT_DOCUMENT` (user docs) or `PROJECT_TECHNICAL_DOCUMENT` (technical/developer docs).
- `id` links the folder to the server doc. The server resets the slug when the title changes, so the folder name and `slug` may differ: always match by `id`.
- `media` maps the original file name to the server media name/id. Look up `original` here when you need to know which server file is which picture.
- `sync` is the state of the last pull/push; do not edit it.

## Rules

- Language: `content.md` is the default version, shown to every visitor whose language has no translation. Write it in the language the user asks for; when they did not say, ask once (English reaches the most marketplace visitors). Translations go in `content.<lang>.md` (`content.vi.md`, `content.ar.md`...). Never send a `language` for the default version (the script never does).
- Content is Markdown (stored as `MARKDOWN`). Title 3..150 chars, content 3..50000 chars, no `<script>`.
- Images: put the file in `<slug>/media/` and reference it in Markdown as `media/<file>` (or `/api/v1/media/<file>`). `push`/`upload-media` uploads every file in `media/` that is not in `meta.media` yet, renames it locally to the server name, rewrites the links in all `content*.md` to `/api/v1/media/<server-name>` and records `{original, name, id}` in `meta.media`. Final content always uses `/api/v1/media/<server-name>`.
- Draft means status `DRAFT`. Updating a doc that is already `PUBLISHED` changes the live doc immediately (there is no separate draft revision): tell the user and get confirmation before pushing changes to a published doc. `--draft` on a published doc unpublishes it.
- Never delete docs on the server. If a local folder was removed, just report it.
- Before any `push`/`publish`, run `push ... --dry-run`, show the plan to the user and wait for approval unless the user already said to push/publish.
- Do not commit `~/.ezyplatform/credentials.json` or print the token.
- Before asking the user to approve a push, run `preview <folder>` so they can review the doc in the real site layout. When preview is not available (no Java or no local EzyPlatform), push as `--draft` and give the user the edit link to review it on ezyplatform.com before publishing.

## Writing guidelines

Audience: docs, the project description and the demo images are written for the people who install and use the plugin/theme (site owners, admins, operators of their own EzyPlatform site), never for us or the project's internal team. So:

- Describe what the user sees and does (screens, settings, buttons, results) and why it helps them, using the labels shown in the UI in the doc's language (the value in the project's `messages_<lang>.properties`, or `messages.properties` for English).
- Leave out internal details that do not help the user operate the product: class/package names, internal APIs and endpoints, file layouts of the source, implementation choices, refactoring history, test setup, the README's developer notes. Mention a technical detail only when the user needs it to configure or troubleshoot (a required database privilege, a CLI tool, a setting value), and explain it in user terms.
- Do not copy the README (it is for developers of the project); use it only to understand the behaviour, then write from the user's point of view.
- Use "you"/"bạn" for the reader; never "we will implement", "our code", "internally we...".

The doc page already shows the title (`post-title`), a left menu with every doc of the project and an auto-numbered table of contents built from `#`/`##`/`###` (the convention of the existing docs, e.g. `#Tổng quan về tính năng`). So:

- Headings are auto-numbered (1., 1.1., ...) starting from `#`, so top-level sections use `#`, sub-sections `##`, then `###`. Never write the numbers yourself.
- Do not repeat the doc title as a `#` heading: the page already shows it. Start with an intro paragraph, then the first `#` section.
- Every heading that has sub-headings needs a lead paragraph right below it (what the section covers and how it connects to the previous one) before the first sub-heading. Never put two headings back to back.
- No "Related docs" / "Tài liệu liên quan" section: the left menu already lists the docs. When a link to another doc is really needed inline, use `/market/items/<projectName>/docs/<slug>`.
- Write so the doc reads as one story: explain the user-facing screen first, then the admin setting that controls it, and refer back between them ("controlled by **Allow login by** in the admin").
- Annotated screenshots: right below each image explain every red number as a numbered list, in the same order as the numbers on the image.
- Mention only behaviour verified in the code or on the running app; do not invent options.

## Screenshots

Take real screenshots of the running admin/web instead of reusing old images when the doc describes UI:

1. Ask the user for the URLs of their running admin and web (a local or test installation with the plugin/theme installed, never a production site with real customers) and an admin account to use. Drive the browser with Playwright (`npm i playwright` in a scratch folder, `npx playwright install chromium`, or `playwright-core` with the installed Chrome via `channel: 'chrome'`).
2. Show only sample data: create it through the admin UI or the plugin's own API with neutral names (`Demo User`, `demo@example.com`), documentation IPs (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`) and example domains (`example.com`). Turn on the settings the screen needs. When done, delete the sample data and restore every setting you changed. Never write to the database directly unless the user asks.
3. Use `shots-lib.js` from this skill to crop and annotate:

```js
const path = require('path');
const { chromium } = require('playwright');
const { installShots, createShooter } = require(path.join('<skill folder>', 'shots-lib.js'));
const browser = await chromium.launch({ headless: false });
const context = await browser.newContext({ viewport: { width: 1366, height: 860 }, deviceScaleFactor: 2 });
await installShots(context);
const page = await context.newPage();
// log in and open the screen to shoot
const shoot = createShooter(page, '<temp folder>/shots');
await page.setViewportSize({ width: 1600, height: 2400 });
await shoot('admin-google', [
  { n: 1, sels: ['#clientId', '#clientSecret'], closest: '.form-group', rightOf: '#clientId' },
  { n: 2, sels: ['#redirectUri'], closest: '.form-group', rightOf: '#clientId' },
], { sels: ['h1', '#loginOauth20SettingsForm'], margin: 32, blur: ['#clientId'] });
```

- A mark is `{n, sels, closest?, rightOf?, pad?, side?}`: `sels` are CSS selectors or `text:<exact text>`, the box is the union of the matched elements (`closest` climbs to a container; `closest: '.form-group'` boxes only the visible label + field), `rightOf` aligns the right edge with that element, `side: 'right'` puts the badge on the right.
- The clip is `{sels, closest?, margin, blur?}`: crop to the content area only (form/table + its `h1`, or the modal content), never the whole admin with unrelated plugin menus. Use margin >= 20 so badges are not cut. For the admin menu call `page.evaluate(() => __shotsOnlyAdminMenu('<PluginMenuLabel>'))` and clip `['.main-sidebar .brand-link', '#shotsMenu']`.
- Admin pages scroll inside the layout, so `fullPage` screenshots break: use a tall viewport (`1600x2400`) and clip instead. Wide tables: box them with `closest: '.card'`.
- Blur client ids, secrets, keys, license codes, emails of real people. Floating toolbars at the right edge are hidden automatically.
- Number marks in reading order (top to bottom); the same number may mark two places that belong together.
4. Open every PNG and check: nothing cut, boxes aligned, no real data, non-ASCII text not garbled. Re-shoot until clean.
5. Keep every PNG under ~800 KB: `media/add` answers 400 `{"uploadSize":"over"}` for ~1 MB files. Shrink a tall shot (e.g. PIL `resize` by 0.6-0.75, LANCZOS, `optimize=True`); do not quantize to 256 colors, it shifts colors. Then copy the PNGs into `<slug>/media/` with descriptive names (e.g. `<project>-<doc>-admin-google.png`), reference them as `media/<file>`, `preview`, then `push`.

## Login

The script authenticates with `Authorization: Bearer <accessToken>` stored in `~/.ezyplatform/credentials.json` (mode 600, keyed by base URL). When there is no token or the server answers 401/403 it runs the ezylogin CLI login (OAuth 2.0 authorization code + PKCE, loopback redirect, no extra dependency):

1. Start a temporary HTTP server on `127.0.0.1:<random port>`, generate `code_verifier`, `code_challenge = BASE64URL(SHA256(verifier))` and `state`.
2. Open the default browser at `<baseUrl>/ezylogin/cli/authorize?client_name=ezydocs&redirect_uri=http://127.0.0.1:<port>/callback&state=...&code_challenge=...&code_challenge_method=S256`. The user logs in if needed (2FA included) and clicks Approve.
3. The server redirects to the loopback callback with a one-time `code` (valid 2 minutes); the script checks `state` and calls `POST <baseUrl>/ezylogin/api/v1/cli/token` with `{code, codeVerifier, redirectUri}` to get a new user access token.

Tell the user a browser tab is waiting for approval; the script waits up to 10 minutes and also prints the URL in case the browser does not open. The CLI token appears as a signed-in session of the user and can be signed out there. Requires ezylogin with CLI login and the admin setting "Allow user CLI login" (`ezylogin_allow_user_cli_login`) enabled on the site; a 403 `{"cliLogin":"notAllowed"}` means it is disabled.

## Commands

| Command | What it does |
|---|---|
| `login [--force]` | Validate the saved token, otherwise run the browser CLI login (PKCE) |
| `init <projectName> [--base-url URL]` | Call `GET /api/v1/account/projects/<name>/simple` and write `marketplace/project.json` |
| `list` | All server docs: id, type, status, priority, slug, linked local folder, title |
| `status [--offline]` | Per folder: `new`/`clean`/`modified` per content file, `server-changed`, media to upload, and `(server only)` docs |
| `pull [id\|slug\|folder]... [--langs vi] [--force]` | Download docs (all when no selector) into folders, plus referenced media. Skips folders with local changes unless `--force`. Translations are pulled for languages already present locally/in meta or listed in `--langs` |
| `new <slug> [--type T] [--title "..."] [--priority N]` | Scaffold a new doc folder |
| `upload-media <folder>... [--dry-run]` | Only upload new media and rewrite links |
| `push <folder>... [--draft\|--publish] [--langs default,vi] [--all] [--dry-run]` | Upload media, validate, create (`POST .../docs/create`) or update (`PUT .../docs/{id}`) changed languages, then `PUT .../publish` with `--publish`. New docs are created as `DRAFT`; without flags an existing doc keeps its status. `--all` pushes unchanged languages too |
| `publish <folder>...` | Publish docs that are already on the server without changing content |
| `priority <folder> <N> [--dry-run]` | Change only the doc's priority (`PUT .../docs/{id}/priority`), without resending content. The left menu sorts docs by priority ascending, so to insert a doc after another one, shift the following docs up by one |
| `preview <folder> [--lang vi] [--port 8765] [--no-open] [--ezyplatform-home DIR] [--layout-url URL]` | Serve a local preview at `http://127.0.0.1:8765/` in the real ezyplatform.com doc layout. When the project has no published doc yet, pass `--layout-url` with a published doc page of another project (e.g. `https://ezyplatform.com/market/items/ecommerce/docs/bat-dau-nhanh`) |
| `project-pull [--force]` | Download the project's description, short description, tags and intro YouTube id into `marketplace/_project/` (plus media used in the description). Refuses to overwrite local changes unless `--force` |
| `project-push [--dry-run] [--force]` | Show the changed fields (`--dry-run`), then update them with `PUT /api/v1/account/projects/{id}`; every other field is sent back exactly as the server returned it. Refuses when the server changed since the last pull unless `--force` |
| `gallery-pull [--force]` | Download the list of demo images (`{id, name}` in display order) into `marketplace/_project/gallery.json` |
| `gallery-push [--dry-run] [--force]` | Make the server gallery match `gallery.json` (same images, same order): uploads new files, removes the server images from the first mismatch on and adds the rest in order. Refuses when the server gallery changed since the last pull unless `--force` |

`<folder>` is a folder name under `marketplace/` or a path.

### Preview

`preview` renders `content*.md` with the same Java `MarkdownToHtmlConverter` the server uses (jars from `$EZYPLATFORM_HOME/web/plugins/markdown/lib`, `.../ezyarticle/lib` and `$EZYPLATFORM_HOME/lib`, set `EZYPLATFORM_HOME` or pass `--ezyplatform-home DIR`, ask the user where their EzyPlatform is installed; `preview/MdToHtml.java` is compiled once with `javac` into `~/.ezyplatform/ezydocs-preview/classes`). It puts the result into the live page of this doc (or of any published doc of the project when this one is not published yet), serves local `media/` files, self-hosts the site fonts (cross-origin fonts are blocked), strips Google Analytics and applies the relative TOC numbering fix. The page is rebuilt on every reload, so edit and refresh. Run it in the background (`run_in_background`), give the user the URL, and stop it when done (`lsof -tiTCP:8765 -sTCP:LISTEN | xargs kill`).

## Project description

The project page on the marketplace (`/market/items/<projectName>`) shows the project's description, short description and tags. They are edited at `/account/projects/<projectName>/edit` and stored in `marketplace/_project/`:

```
marketplace/_project/
  description.md          Markdown (same editor as the web page), 100..6000 chars, no <script>
  project-info.json       {shortDescription (9..40 chars), introYouTubeVideoId, tags (2..32 chars each), media, readonly, sync}
  media/                  images used in description.md, uploaded on project-push like doc media
```

- Edit only `description.md`, `shortDescription`, `tags`, `introYouTubeVideoId` and, to replace the banner, `bannerFile` (path relative to `marketplace/_project/`, PNG 1640x720, e.g. drawn as an HTML page and captured with Playwright at a 1640x720 viewport, keep it under ~800 KB): `project-push` uploads it, sends its id as `bannerImageId` and removes `bannerFile` after the push. Tags must match `[a-z0-9-\s]+` (server `PATTERN_TAG`: lowercase ASCII, no Vietnamese accents), otherwise the PUT answers 400 `{"tags":"invalid"}`. `readonly` (display name, package, category, price, icon, banner) is informational: `project-push` always sends the server values for those fields, because the server PUT replaces the whole project. Never change price, project name or package name through this skill: renaming changes the project URL and the price changes the product.
- The project has one description for all languages (the PUT has no language field). Write it in English unless the user asks otherwise, since it is the marketplace listing.
- The changes are live as soon as `project-push` runs (there is no draft): always run `project-push --dry-run`, show the plan and get the user's approval first.
- Requires `GET /api/v1/account/projects/{projectName}` on ezyplatform.com (returns the same data as the Edit page, `WebAccountProjectEditResponse`). A 404/405 on that call means the server is not deployed with it yet.

## Demo images (gallery)

The market item page (`/market/items/<projectName>`) shows the banner followed by a strip of demo images. They are the project's product medias, managed on `/account/projects/<projectName>` (section "Media"), max 12, images only. Stored in `marketplace/_project/gallery.json`:

```json
{
  "items": [
    { "from": "tong-quan-Mzk=/ecommerce-overview-products.png" },
    { "file": "gallery/shop-home.png" },
    { "id": 9376, "name": "dd4f...png" }
  ],
  "sync": { "ids": [9375, 9376] }
}
```

- An item is one of: `from` = `<doc folder>/<original or server name>` of an image already used by a doc (reuses its server media id from that doc's `meta.json`, no re-upload), `file` = a path relative to `marketplace/_project/` (uploaded on push), or `id`/`name` = a server media (what `gallery-pull` writes). After a push the items are rewritten with `id` and `name`.
- The order in `items` is the display order. The server always appends a new image at the end, so `gallery-push` keeps the common prefix and removes/re-adds the rest.
- Prefer the screenshots already taken for the docs: wide, readable screens that show the main features (product list/details, variants, order details, cart/checkout, settings). Skip images with real people's data, blurred blocks, or anything the user asked not to show. Narrow images (a menu) look bad in the strip.
- Changes are live immediately: run `gallery-push --dry-run`, show the plan and get approval unless the user already asked to replace the images.
- There is no JSON API to list the gallery: the script reads the ids from the HTML of `/account/projects/<projectName>` (`id="mediaItem<id>"`) with the same bearer token. Add/remove use `PUT`/`DELETE /api/v1/account/projects/{projectId}/medias/{mediaId}` (`WebApiAccountProjectMediaController`).

## Workflows

**Start in a project**: `status --offline`; if `marketplace/project.json` is missing run `init <projectName>` (the project name is the one in the URL `/account/projects/<name>/docs`, ask the user if unsure), then `pull` to get all existing docs.

**Write a new doc**: read the project code/README to understand the feature, `new <slug> --type ... --title "..."`, write `content.md` following the writing guidelines (and screenshots in `media/`, see Screenshots), `preview <slug>`, `push <slug> --dry-run`, then `push <slug> --draft` (or `--publish` when the user asks).

**Edit existing docs**: `status` first; if a doc is `server-changed`, `pull <folder>` before editing (ask before `--force` when it also has local changes). Edit, `preview <folder>`, then `push <folder>` with the flag the user wants.

**Translate**: write `content.<lang>.md`, add `titles.<lang>` in `meta.json`, `push <folder> --langs <lang>`.

**Update the project description**: `project-pull`, read the project code/README and the existing docs, edit `marketplace/_project/description.md` (and short description/tags if asked), `project-push --dry-run`, show the plan, then `project-push` after approval and give the user the view link it prints.

**Update the demo images**: `gallery-pull`, look at the current images (download `/api/v1/media/<name>` and open them) and at the doc screenshots in `marketplace/*/media/`, write the wanted `items` in `gallery.json`, `gallery-push --dry-run`, then `gallery-push` and check `/market/items/<projectName>`.

After a push, give the user the edit link the script prints (`<baseUrl>/account/projects/<project>/docs/<id>/edit`).

## Server API reference (ezyplatform-website, `WebApiAccountProjectDocsController`, `WebApiAccountProjectController`)

- `GET /api/v1/account/projects/{projectName}` → `{id, name, displayName, packageName, shortDescription, description, iconImage, bannerImage, introYouTubeVideoId, category, tagNames, price, originalPrice}`
- `PUT /api/v1/account/projects/{projectId}` body `{projectName (display name), packageName, iconImageId, bannerImageId, introYouTubeVideoId, categoryId, tags, price, originalPrice, description, shortDescription}`: replaces all fields

- `GET /api/v1/account/projects/{projectId}/docs?type&keyword&sortOrder&nextPageToken&limit` → `{items:[{id,title,type,priority,updatedAt,status,slug}], pageToken:{next,prev}, continuation:{hasNext}}`
- `GET .../docs/{docId}/simple[?docLang=vi]` → `{title, content}` (falls back to the default version when the translation does not exist)
- `POST .../docs/create`, `PUT .../docs/{docId}` body `{title, content, status, postType, priority, language?}`
- `PUT .../docs/{docId}/publish`, `.../archive`, `.../priority`, `DELETE .../docs/{docId}` (never used)
- `POST /api/v1/media/add` multipart `file` → `{id, name, url, ...}`; media is served at `/api/v1/media/{name}`
- `GET /api/v1/account/projects/{projectName}/simple` → `{id, name, displayName, status}`
- `PUT /api/v1/account/projects/{projectId}/medias/{mediaId}` adds a demo image at the end, `DELETE` the same URI removes it (gallery list only in the HTML of `/account/projects/{projectName}`)

If an API answers 404/405 or behaves differently from this reference, stop and tell the user (the marketplace may have changed); do not guess other endpoints.
