# Troubleshooting index

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" (here: how to diagnose and fix). For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

A single place to start when something does not work. Find your symptom, follow
the linked detail. This index **points to** the authoritative sections rather
than duplicating them — the detail lives in the runbooks, skills, and gotchas.

> First rule: confirm the actual symptom before fixing. A guess that "it should
> work" is not evidence. Reproduce, read the real error, then fix the cause.

## Local dev stack (compose.yaml / up.sh)

| Symptom | Likely cause → where to look |
|---|---|
| Web `/` returns 404 right after start | Normal during first boot (Java + migrations). Wait for `up.sh` readiness; see [README](../README.md) first-start note. |
| `docker compose` fails pulling an image, HTTP 429 | Docker Hub rate limit. `up.sh` auto-falls back to `mirror.gcr.io`. See [README "Docker Hub rate limits"](../README.md). |
| A generated local project fails with `pull access denied` for `ezyplatform-stack/core:...` | That tag was local-only and was never published. Projects generated after the portable-image fix build the pinned image locally; repair older projects with `python3 scripts/repair-ezy-local-project.py /path/to/project` (`--check` previews). See [README "Create an application on the core"](../README.md#create-an-application-on-the-core). |
| Windows: `.sh` script does nothing / wrong env | You invoked the WSL shim `bash`. Use the `.ps1`/`.bat` wrappers. See [docs/cross-platform.md](cross-platform.md). |
| Port already in use | Set `EZY_ADMIN_PORT`/`EZY_WEB_PORT` in `.env` or for one run. See [README](../README.md). |
| Tests fail after a pin change | Re-run `./scripts/sync-agent-skills.sh`; check the pin matches `compose.yaml` build args. See [README "Update upstream pins"](../README.md). |
| Where are the logs | `docker compose logs -f ezyplatform mysql` |

## Plugin automation not running (the #1 operational trap)

**Most business automation is OFF by default.** A fresh install starts only ~41
of 176 appenders/processors. If a feature "isn't working," check whether its
appender is even started before debugging anything else. **→ Full census and
how to start them: [maintenance-playbook §1b](maintenance-playbook.md#1b-the-default-off-automation-census-dev-verified-2026-11-30-176-appenders).**

| Symptom | Likely cause → where to look |
|---|---|
| Marketing statistics / analytics are empty, nothing is tracked | All 18 ezymarketing appenders (conversion events, mail-open/click tracking, campaign/segment indexes) are OFF by default. Start them as a set — see maintenance-playbook §1b. |
| Mail stopped sending / recipients never update / Gmail OAuth fails | ezymail appenders `update_mail_recipient` and `gmail_api_access_token_refresh` are OFF by default. |
| Payment subscriptions not renewing / expired subs never close | ezypayment appenders `process_payment_subscription_order` + `expired_payment_subscription` are OFF by default. |
| Ratings/review statistics empty, no journey or conversion attribution | All 22 ezyrating appenders (journey rollups, statistics) are OFF by default — they must be started **as a set**, partial starts corrupt attribution. |
| "Feature X does nothing" on a fresh install | First suspect: its appender is OFF. Inventory with `GET /api/v1/settings/data-appenders`, then start the relevant family. maintenance-playbook §1b. |

## End-user / web-lane features missing (the #2 operational trap — boot-scan incompleteness)

**The web-lane boot package-scan can silently fail to register a plugin's web routes even when the
plugin is installed AND `active:true` on the web lane.** Verified 2026-12-01: on the sandbox every
plugin (ezydelivery, ecommerce, ezylogin, ezymarketing, accounting, …) is `active:true` in
`.runtime/web/plugins.txt`, yet the web scan registers **zero** `org.youngmonkeys.ezydelivery` routes
and only a fraction of the ecommerce API routes — with **no error and no skip warning** in the logs.
The scan result is also **not stable across restarts** (cold-boot vs in-process-restart scans differ;
a restart does not repair it).

| Symptom | Likely cause → where to look |
|---|---|
| A web/end-user route returns the HTML catch-all shell (200 + small HTML body) instead of JSON/data | The plugin's web routes may not have been scan-registered this boot — even if the plugin is active. **Diagnose with the authoritative inventory:** `GET /management/apis` on the web lane (admin bearer). If the route is absent there, check `.runtime/web/plugins.txt` for the plugin's `active` flag. If `active:true` but the routes are missing, you are hitting the silent scan-drop — **restarting usually does NOT fix it** (see the restart-scan defect below). Do NOT trust a 200 alone — the web lane has a catch-all that returns 200+HTML for any unmatched path. |
| Recipients can't self-track shipments (`/track-shipment` missing) | ezydelivery web scan-drop — its web classes depend transitively on `accounting` web-lane classes, and accounting itself contributes nothing to the web lane; the scan silently skips the whole package. Unresolved how to force registration. |
| Storefront/product endpoints partially present but thin | ecommerce scan is partial/non-deterministic across boots. |

**⚠ Cross-cutting defect — the in-process web restart scan is lossy.** `POST /api/v1/restart?target=web`
produces a boot registering FEWER routes than a cold boot (verified: 847 vs 939, silently dropping
most ecommerce API controllers — `/api/v1/orders`, `/api/v1/checkout/*`, `/api/v1/countries`, etc.).
Worse, even a full container restart did not restore the cold-boot scan on the sandbox. **Do not rely
on the restart endpoint to repair a degraded scan, and treat any web-lane route inventory as
potentially incomplete.** The root cause (in-process vs cold-boot scan difference, or a
non-deterministic/classloader-ordering scan bug) is unresolved — registered as an open question.

**Key discipline:** before concluding any web route "doesn't exist," enumerate the real inventory
(`GET /management/apis` on the web lane) — never infer absence from a guessed-path probe. But also
remember the inventory itself can be scan-incomplete on a given boot, so absence in the inventory is
not always proof a feature is unimplemented — cross-check the plugin jar's controllers if it matters.

## Socket lane not running / plugins' socket features dead

The socket lane is **not started by the container entrypoint** — `entrypoint.sh` starts only the admin and
web lanes. Any plugin whose features live in the socket lane (mail-server SMTP/IMAP, games, chat, IoT/MQTT)
will appear dead until you start the socket lane manually. Verified pitfalls (2026-12-01):

| Symptom | Cause → fix |
|---|---|
| Socket features dead, no socket process | Socket lane never started by entrypoint. Start it manually: `docker compose exec ezyplatform bash -lc 'cd /app/ezyplatform && bash cli.sh "start socket"'`. |
| `cli.sh "start socket"` prints "started successfully" but the JVM silently dies | Several distinct causes verified: (a) a **stale PID file** `socket/.runtime/ezyfox_server_instance.pid` blocks restarts — remove it first; (b) you started it from the wrong working directory — the CLASSPATH in `start-service.sh` is **relative** (`lib/*:…:socket/lib/*:socket/settings`), so it only resolves the ezyfox-server jars when launched with `/app/ezyplatform` as the working directory; starting from inside `socket/` yields `NoClassDefFoundError: com/tvd12/ezyfoxserver/EzyRunner`; (c) the console log is `logs/socket-console.log` relative to `/app/ezyplatform`, so `logs/` must exist there. **Correct procedure: `docker compose exec ezyplatform bash -lc 'cd /app/ezyplatform && bash cli.sh "start socket"'`.** |
| `BindException: Address already in use` when starting socket | A previous socket JVM is still running and holding the ports. There may be **two** socket processes if started twice (they do not detect each other across different invocations). `pkill -f SocketStartup`, remove the PID file, then start once. |
| Socket lane boots but a plugin's protocol server (MQTT/SMTP/game) never binds, and the zone appears but nothing works | The **modules classpath** is missing the plugin jars. Socket startup builds `CLASSPATH=…:socket/settings:$1` where `$1` is the modules classpath; if it lacks `socket/plugins/<name>/lib/*`, the plugin entry loader throws `ClassNotFoundException` (`can not get entry loader of packageName: …`) and the plugin never loads — **even though its `<protocol>` entries still register in the settings dump** (a misleading half-state). Fix: start through the platform cli/ctl (which assembles the classpath), or pass every `socket/plugins/*/lib/*` as the `SocketStartup` argument. Verify with `grep "added plugin" logs/socket-console.log` — the plugin must appear there, not just in the settings dump. See [socket-plugin-development.md](socket-plugin-development.md) §2. |
| Zones boot as only `[game, chat, admin, user]` (or a small subset) and most installed socket plugins never log an `added plugin` line | Same modules-classpath cause as above, or — on a long-mutated instance — the environment degradation tracked as open question #63. On a **clean** runtime with correct startup all plugins load (verified). If you see this on a fresh instance, suspect the classpath; if on a mutated instance, re-verify on a clean one before concluding anything. |
| Plugin protocol servers (e.g. mail-server SMTP/IMAP) bound inside container but unreachable | The default compose does not publish ports 25/587/465/143/993 — add port mappings (e.g. `127.0.0.1:10025:25`) to the compose file. |
| `POST /api/v1/projects/{name}/activate` returns 500 NPE on first activation | Small core bug: an empty request body NPEs at `DoProjectActionRequest.getModuleTypeEnums()`. Retry with a `{}` body — activation is idempotent and returns 204. |

## Moving work between environments

| Symptom | Likely cause → where to look |
|---|---|
| Need to promote content dev → staging → production | Use one local project + `$EZY_ENV` to target each environment. See [environment-sync](environment-sync.md) §E1. |
| `ezy-publish` says "does not exist on the server" | It only *updates*; it cannot create. Create once via the extension/UI, or bulk-create with `POST /ezyarticle/api/v1/posts/add`. See environment-sync §E1. |
| Need the same settings/feature flags on a second instance | Settings don't move with content sync — replicate them via the settings API with `scripts/settings_sync.py`. See environment-sync §E2. |
| Settings export returns only 30 rows / paginating forever | The page-size param is `limit`, not `size` (`?size` caps at 30 and ignores the page token). Use `?limit=100000`. environment-sync §E2. |
| Cloned instance is mailing real customers / hitting production webhooks | A clone thinks it *is* production — repoint URLs, sandbox mail, disable payment webhooks, stop external appenders. environment-sync §E3. |
| Database password wrong after cloning/restoring to a new instance | It auto-heals — the entrypoint rewrites datasource credentials from env vars on every boot. environment-sync §E3. |

## Production / Dokploy instances

| Symptom | Likely cause → where to look |
|---|---|
| HTTPS fails on `admin.site-x.example.com` (TLS handshake error) | Multi-level subdomain — Cloudflare Universal SSL does not cover it. Use single-level `site-x-admin.example.com`. See [dokploy-deployment](dokploy-deployment.md) naming lesson. |
| `404` with a tiny 19-byte body right after deploy | Traefik "no healthy backend yet" — app still booting, **not** an app failure. Wait, then re-check. |
| Cloudflare error 1010 on API calls | Bot protection blocking the default `Python-urllib` user agent. Send a browser UA. See gotcha 1 in platform-gotchas. |
| Changed the image tag, redeployed, but nothing updated | **The volume trap** — Docker only populates a named volume on first start. Existing instances keep old binaries. See [backup-restore volume trap](backup-restore.md#the-volume-upgrade-trap-read-before-any-restoreupgrade). |
| Private image won't pull at deploy | Compose deploy doesn't `docker login` by itself. Seed the registry once with `registry.create`. See [dokploy-deployment](dokploy-deployment.md). |
| `/setup-admin` is open to the internet | Normal until first admin is created — but it's a sensitive window. Create the admin immediately; then protect the admin domain. See [SECURITY.md](../SECURITY.md). |
| Can't reach MySQL/socket from internet | By design — no host port publishing, only internal `expose`. |

## Content sync (ezy-new / ezy-sync / ezy-publish)

| Symptom | Likely cause → where to look |
|---|---|
| `check` returns HTTP 401 | Wrong/expired token — copy it again from `/admins/me`. |
| `check` returns HTTP 403 | Wrong admin URL, or the token isn't an admin token. |
| A "synced" localized fragment overwrote the wrong language | The fragment endpoint ignores `?i18n_lang=` — must read via `/posts/{id}`. Gotcha 2. The skill handles this; a hand-rolled script won't. |
| Publish PUT returns `400 {"fields":"invalid"}` | Body contained `metadata`/`terms`/`priority`/etc. Omit them. Gotcha 3. |
| Localized publish overwrote the default language | Missing `"language"` in the PUT body. Gotcha 4. |
| Markup shows raw `ezy:block`/`th:` on the live page | `contentType` is `HTML`, must be `THYMELEAF`. Gotcha 9. |
| Referenced image 404s on the public site | Media not uploaded to the library yet. Run `ezy-media status`. Gotcha 8. |
| A "deleted" page returns HTTP 200 | It renders the theme's not-found page with 200, not 404. Verify by content. Gotcha 14. |
| Full list of verified server behaviors | [platform-gotchas.md](../skills/upstream/ezy-guide/references/platform-gotchas.md) — **read before scripting any API call** |

## Java plugin development

| Symptom | Likely cause → where to look |
|---|---|
| `Could not find artifact ezyplatform-parent` / `ezyplatform-test-sdk` | Dev libraries missing — run `ezydev setup`. See ezy-develop troubleshooting. |
| Plugin compiles but won't activate in Docker | **Native link-time vs Docker runtime divergence** — the dependency resolved at compile time isn't installed in the runtime. Install the dependency closure in Docker first. |
| Admin menu of the project missing | Not exported or not active — `ezydev export`, or `ezydev activate` + restart. |
| Website still shows old theme | Project theme not active — `ezydev activate` + restart. |
| Admin stops at start after export | Bad SQL script, missing `module.properties` dependency, or bean error — read `logs/admin-server.log`. |
| `@EzyTransactional` didn't roll back | It's not proof of rollback on a plain service method — use explicit `EntityTransaction`. See core-service-reuse / pilot-verification. |
| Messages fall back to title-cased keys after hand-copying a JAR | The packaged ZIP is correct, the clobbered JAR is not — judge i18n from the ZIP. See ezy-build-plugin. |
| Many plugins on one host breaking each other | Route/CSS/JS/service-worker collisions. See the multi-plugin coexistence rules in `docs/plugins/coexistence.md` (see note below). |

## Installation (ezyplatform-install)

| Symptom | Where to look |
|---|---|
| MySQL/admin/web won't start, NEED codes, platform issues | The install skill has a detailed troubleshooting table — logs locations, common causes, per-OS fixes. See `skills/upstream/ezyplatform-install/SKILL.md`. |
| Forgot the admin password | Use the `ezyplatform-reset-admin-password` skill. |

## Still stuck?

1. Read the real error/log — don't guess.
2. Check [platform-gotchas](../skills/upstream/ezy-guide/references/platform-gotchas.md) for content/API issues.
3. Check the relevant runbook: [getting-started](getting-started.md), [dokploy-deployment](dokploy-deployment.md), [backup-restore](backup-restore.md), [project-development](project-development.md).
4. For plugin internals, the [plugin index](plugins/README.md) and [deep research](research/ezyplatform-deep-research.md).

> **Note on multi-plugin docs:** `docs/plugins/coexistence.md` and
> `docs/research/core-service-reuse-boundaries.md` are being added in PR #47.
> If you don't see them yet, they're still in review — the rules above
> summarize their key points.
