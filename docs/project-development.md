# Developing a project and syncing local ↔ production

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

This guide explains what a local project folder looks like and how work moves
between your machine and a live (production) EzyPlatform site. It applies
whether your production instance runs on Dokploy/Docker or anywhere else —
because content sync happens **over HTTPS through the admin API**, not through
file access to the server.

There are **two different kinds of EzyPlatform projects**. Pick the right one —
they have different local structures and different sync mechanisms:

| | Content project | Java theme/plugin project |
|---|---|---|
| What it is | Pages, fragments, media, UI strings, mail templates | A coded theme/plugin/module (Java + Thymeleaf) |
| Tooling | `ezy-*` skills + VS Code EzyArticle extension | `ezydev` (JDK 8 + Maven + SDK) |
| Local folder | `environment.json` + `pages/` + `page-fragments/` + … | a Maven multi-module project |
| Sync to prod | admin API over HTTPS — **works against Docker prod** | build a zip → install/activate in the target admin |
| Needs native install? | **No** — only needs the admin URL + token | **Yes** — for the dev build loop (`export`); deploy to prod separately |

---

## Part 1 — Content project (the common case)

Use this when you are writing/restyling pages, fragments, copy and translations
for a site — not writing Java.

### 1.1 What the local folder looks like

Created by `ezy new` / the `ezy-new` skill (or the VS Code extension's "Create
Project"). After setup it contains:

```
my-site/
├── environment.json          # git-ignored, chmod 600 — the connection secret
├── .gitignore                # ignores environment.json, .artifacts/, *.pyc
├── AGENTS.md                 # EzyArticle conventions (agent rules)
├── AGENTS_UPDATED.md         # refreshed extension instructions
├── README.md                 # your site notes
├── api/v1/media/             # media library files (images, css, js)
├── pages/
│   └── home/
│       ├── content.html      # main markup (Thymeleaf/HTML)
│       ├── head.html         # extra <head> content
│       ├── foot.html         # before-</body> content
│       ├── meta.json         # title, summary, slug, status, contentType...
│       ├── content.en.html   # optional: English version
│       └── meta.en.json      # optional: localized title
├── page-fragments/
│   └── <page>/<fragment>/    # reusable fragments (header, footer, theme...)
├── posts/                    # blog posts (optional)
├── web/messages/             # EzySupport i18n messages*.properties
├── mail-templates/           # EzyMail templates
└── .artifacts/               # git-ignored: backups, previews, evidence
```

**`environment.json`** is the only secret. Shape:

```json
[
  {
    "name": "production",
    "default": true,
    "admin_url": "https://site-a-admin.example.com",
    "admin_access_token": "<paste the token here yourself>"
  }
]
```

### 1.1a Multiple environments — the promotion mechanism

`environment.json` is an **array**, and the sync tooling (`ezy_client.py`)
selects the active entry in two ways: the entry with `"default": true`, **or**
the entry named by the **`$EZY_ENV` environment variable**. This is the key to
promoting content across environments — but it is easy to miss because it lives
in the tooling, not in most guides.

Set up one entry per environment:

```json
[
  {
    "name": "dev",
    "default": true,
    "admin_url": "https://dev-site-admin.example.com",
    "admin_access_token": "<dev token>"
  },
  {
    "name": "staging",
    "admin_url": "https://staging-site-admin.example.com",
    "admin_access_token": "<staging token>"
  },
  {
    "name": "production",
    "admin_url": "https://site-a-admin.example.com",
    "admin_access_token": "<prod token>"
  }
]
```

Then target a non-default environment for any sync/publish command by setting
`EZY_ENV` for that run:

```bash
# pull the latest into local from dev (the default), edit, then:
# dry-run what would go to STAGING
EZY_ENV=staging python3 ezy_publish.py plan fragment:cppai/theme page:home
# apply to STAGING
EZY_ENV=staging python3 ezy_publish.py apply fragment:cppai/theme page:home --yes
# verify on staging, get approval, then promote the SAME local files to PROD
EZY_ENV=production python3 ezy_publish.py plan fragment:cppai/theme page:home
EZY_ENV=production python3 ezy_publish.py apply fragment:cppai/theme page:home --yes
```

On Windows PowerShell, set it for one command with `$env:EZY_ENV='staging';` in
the same invocation.

**This gives a real promotion path: one local source of truth, pushed to dev →
staging → production in order, each with a dry-run + backup + verify.** Exactly
one entry should carry `"default": true` (the safest default — usually `dev`,
so an accidental bare command never writes to production). The rest are selected
explicitly with `EZY_ENV`.

> **What this does NOT move:** pages, fragments, posts, media, mail templates,
> content templates, terms, and i18n messages all sync this way. **Plugin
> operational settings do not.** Things like started appenders, payment-service
> configs, the graphql whitelist, feature flags, and plugin-specific settings
> live in the database and have **no** content-sync path — but they **can** be
> replicated through the admin settings API. See
> [environment-sync.md](environment-sync.md) for the full environment-synchronization
> lifecycle (settings replication with `scripts/settings_sync.py`, cloning, drift,
> go-live ordering) and [open-questions.md](open-questions.md) for what is still missing.
> Treat "re-apply operational settings" as an explicit step in every environment
> promotion, not an automatic one.

### 1.2 Connect it to production

The whole local↔prod link is **one admin URL + one access token**. No SSH, no
file access, no Docker exec. Steps:

1. Open `https://<your-admin-domain>/admins/me` and sign in as an admin.
2. Reveal the **Access Token** (confirm with your admin password).
3. Paste it into `environment.json` → the `"default": true` entry →
   `admin_access_token`, and set `admin_url` to the admin URL. **Never paste
   the token in chat or commit it** — it carries that admin's full rights.
4. Validate the connection (from the project root):
   ```bash
   python3 <skills>/ezy-new/scripts/ezy_new.py check .
   ```
   `401` = wrong/expired token; `403` = wrong URL or not an admin token.

> Security: create a **dedicated admin account** with only content/media
> rights for day-to-day sync, not the super admin. Regenerate the token if it
> ever leaks.

### 1.3 The sync workflow (local ↔ prod)

**Server → local (pull), read-only for the site** — `ezy-sync`:

```bash
# Is local up to date? (exit 1 = drift, pull before editing)
ezy_sync.py status

# First pull of a whole site
ezy_sync.py pull-all --langs en --write        # add --skip-placeholders for a clean first pull

# Pull one thing
ezy_sync.py pull fragment:cppai/header --lang en --write
```

**Local → server (publish), changes what visitors see** — `ezy-publish`:

```bash
ezy_publish.py plan fragment:cppai/theme page:home   # dry run: what will change
#  -> show the plan, get explicit approval
ezy_publish.py apply fragment:cppai/theme page:home --yes   # backs up, PUTs, verifies
# rollback if needed:
ezy_publish.py restore .artifacts/backups/<timestamp> --yes
```

**The standard loop for any change:**

```
ezy-sync status        # 1. someone else edit it? pull first
  → ezy-author         # 2. edit locally
  → ezy-verify preview # 3. preview locally
  → human approves
  → ezy-publish apply  # 4. push live (backup + verify)
  → ezy-verify live    # 5. check the real site
```

Every server write is a dry run first and needs explicit approval. Backups go
to `.artifacts/backups/`.

### 1.4 Why this works against a Docker/production instance

The sync scripts call `https://<admin_url>/ezyarticle/api/v1/...` over HTTPS.
They never touch the server's filesystem, Docker, or SSH. So as long as your
production admin domain is reachable and you hold a valid token, the exact same
workflow manages a Dokploy/Docker production instance, a VM install, or a local
dev stack. There is no difference from the content project's point of view.

### 1.5 Read the gotchas before scripting

`skills/upstream/ezy-guide/references/platform-gotchas.md` lists verified
server behaviors that silently break naive scripts — read it before any API
work. The important ones for sync:

- Fragment language reads need the `/posts/{id}?i18n_lang=` endpoint, not the
  fragment endpoint (gotcha 2) — the skill handles this; naive scripts won't.
- `PUT` bodies must omit `metadata`/`terms`/`priority`/… or the server returns
  400 (gotcha 3).
- Localized writes need `"language"` in the body (gotcha 4).
- A removed page returns HTTP 200 with the theme's not-found page, not 404
  (gotcha 14) — verify by content, not status code.
- Media files must be uploaded to the media library before markup referencing
  them goes live (gotcha 8) — use `ezy-media`.
- Cloudflare in front of the admin API blocks the default Python user agent
  (gotcha 1) — the shared `ezy_client.py` already sends a browser UA.

---

## Part 2 — Java theme/plugin project

Use this when you are building a coded theme, plugin, module, API, or admin
screen. This is a different workflow from content.

### 2.1 The key constraint

**Java development needs a native EzyPlatform install** (files on disk with JDK
8 + Maven + the SDK). A Docker-only install **cannot** be the dev machine — you
cannot hot-build/export into it. So the development loop is:

```
native dev install (local)  --build/export/test-->  iterate fast
        |
        |  when ready: package a zip
        v
install/activate the zip in the target admin  -->  production (Docker or native)
```

For a pure content site you do not need any of this — use Part 1.

### 2.2 Setup and structure

`ezy-develop` (via `ezydev`) installs JDK 8, Maven, the SDK and dev libraries,
then creates a Maven multi-module project:

```
ezydev check          # is EzyPlatform installed natively? tools present?
ezydev setup          # install JDK8/Maven/SDK/dev-libs (once per machine)
ezydev create my-shop --group com.mycompany --modules theme,web-plugin,admin-plugin
```

Generated project (per module type):
- `theme` — website pages (Thymeleaf, CSS, JS, page controllers); one active theme per site
- `web-plugin` — public APIs/logic for the site
- `admin-plugin` — admin screens, settings, SQL table-creation scripts
- (optional) `socket-plugin`/`socket-app` — realtime

**Read the generated `AGENTS.md`/`SKILL.md` at the project root before coding**
— they are the project's coding rules.

### 2.3 The dev loop

```bash
ezydev link ezyarticle ecommerce   # install+link market plugins you build on
ezydev export                       # build + copy into native install + activate + restart
```

`export` is the safe repeatable build. After the first export, iterate:
edit code → `ezydev export` → check the local admin/web. Fix checkstyle errors;
never disable it.

### 2.4 Getting it to production

When the project is ready, `ezy.sh package` (run inside `export`) builds
distributable zips in `target/`. To put it on production:

- **Manual:** upload/install the zip through the target's admin UI (Modules →
  upload), then activate. Or use the marketplace if publishing (`ezy-market-submit`).
- **Baking into many instances:** for a fleet, add the plugin to your golden
  image bundle (`deploy/golden/base-modules.tsv`) so new instances ship with it.
  See [docs/dokploy-deployment.md](dokploy-deployment.md). **Existing instances
  are not upgraded by an image bump** — upgrade them through their own admin or
  the in-app upgrade workflow (the volume rule).

Do not edit files of installed plugins/platform in place — extend them from
your project. Never commit `settings/setup.properties`, `encryption-keys.txt`,
or built `target/classes/setup.properties`.

### 2.5 Building plugins that coexist with others (internal apps)

If your plugin will share a host with other plugins — the common case when
EzyPlatform is the base for an **internal enterprise app** (content + CRM +
support + work management + chat side by side over one user directory) — there
is a set of architectural rules beyond "make it build". Two guides cover them
in depth (being added in PR #47):

- **`docs/plugins/coexistence.md`** — multi-plugin coexistence: route-prefix
  discipline, CSS/JS namespace isolation, no duplicate Bootstrap/jQuery,
  service-worker prefix scoping (never scope `/`), light/dark coordination via
  `html[data-theme]`, shared auth/user-directory reuse, and — critically — how
  sibling plugins integrate **without circular dependencies** (default: versioned
  REST API + scoped tokens; reactive: signed webhook/outbox events; in-process
  Java SPI only sparingly).
- **`docs/research/core-service-reuse-boundaries.md`** — when to reuse a core
  service (media storage, settings, mail transport, batch backfills) versus own
  your pipeline (notifications with dedup/ACL, ACL-scoped search, mail
  queue/digest, distributed cron). The framing question is never "is the core
  service good?" but "does its contract match what my feature needs?"

Two traps worth knowing even before reading those:

- **Native link-time vs Docker runtime divergence:** `ezydev link`/`ezy.bat link`
  resolves compile dependencies against the native `EZYPLATFORM_HOME`, which may
  carry few or no marketplace plugins. A plugin can compile cleanly yet fail to
  activate in Docker because its declared dependencies were never installed
  there. Install the dependency closure in the runtime before your artifact.
- **`@EzyTransactional` is not proof of rollback** on a plain service method —
  use an explicit `EntityTransaction` for rollback-critical writes and test both
  paths (verified in `pilot-verification.md`).

---

## Which one do you need?

- "I want to write/restyle pages and content for a site" → **Part 1** (content
  project). No Java, no native install; syncs to prod over HTTPS.
- "I want to build a new feature/API/admin screen in code" → **Part 2** (Java
  project) plus usually a content project for the pages that use it.
- Most real sites use **both**: a Java project for the plugin/theme, and a
  content project for day-to-day pages/copy.

## References

- `ezy-guide` — skill index, safety rules, platform gotchas
- [docs/credentials-setup.md](credentials-setup.md) — where to create the admin access token / keys
- [README "Create an application on the core"](../README.md#create-an-application-on-the-core) — `ezy new --mode live` / `--mode local`
- [docs/dokploy-deployment.md](dokploy-deployment.md) — production instances and the volume upgrade rule
