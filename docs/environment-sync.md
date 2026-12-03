# Environment synchronization — moving work between local, dev, staging, and production

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" This runbook is evidence-disciplined, but its primary purpose is to guide a task, not to establish mechanism truth. For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

How to move work between EzyPlatform environments: local machine ↔ dev ↔ staging ↔
production. This is the runbook for **promotion** (pushing finished work forward),
**replication** (copying configuration between instances), **cloning** (copying a whole
instance for a safe test), and understanding what does **not** move automatically.

Everything here is verified against a core 1.6.1 sandbox unless marked otherwise.
Where the platform offers no mechanism, this doc says so honestly and points at the
open question instead of guessing.

> **Read this first: the one-sentence mental model.** Content (pages, fragments,
> posts, media, mail/content templates, terms, i18n) moves through the **sync tooling
> over HTTPS**; configuration (settings, appenders, feature flags) moves through the
> **admin settings API**; a whole instance moves through **backup → restore into empty
> volumes**. There is no single "promote everything" button — a real promotion combines
> all three, in the right order.

---

## The three kinds of state, and how each moves

Not everything in an instance is the same kind of state. The correct tool depends on
which kind you are moving:

| Kind of state | Examples | How it moves | Verified |
|---|---|---|---|
| **Content** | pages, fragments, posts, media files, mail templates, content templates, terms, i18n messages | `ezy-sync` / `ezy-publish` over HTTPS, targeted per-environment with `$EZY_ENV` | ✅ tooling + `$EZY_ENV` verified in `ezy_client.py` |
| **Configuration / settings** | graphql whitelist, payment-service configs, feature flags, plugin settings | admin **settings API** — full export + targeted re-apply (script below) | ✅ round-trip verified 2026-11-30 |
| **Runtime automation state** | which appenders/processors are started | `PUT /api/v1/settings/data-appenders/{name}/start` per appender | ✅ verified in maintenance-playbook §1b |
| **A whole instance** | database + media + encryption keys + installed binaries, all together | backup → restore into a fresh instance's empty volumes | ✅ procedure in backup-restore.md |

The mistakes operators make here are almost always category mistakes: trying to move
settings with the content sync (it doesn't), or assuming content sync carries appender
state (it doesn't), or assuming a database dump alone clones an instance (it doesn't —
you need the volume with the encryption keys too).

---

## E1 — Promote a finished content site dev → staging → production

**The mechanism: one local project, multiple environments in `environment.json`, selected
with `$EZY_ENV`.** This is fully documented in
[project-development.md §1.1a](project-development.md#11a-multiple-environments--the-promotion-mechanism).
The short version:

```json
[
  {"name":"dev","default":true,"admin_url":"https://dev-admin.example.com","admin_access_token":"..."},
  {"name":"staging","admin_url":"https://staging-admin.example.com","admin_access_token":"..."},
  {"name":"production","admin_url":"https://prod-admin.example.com","admin_access_token":"..."}
]
```

```bash
# pull latest from dev (the default), edit locally, then promote in order:
EZY_ENV=staging    python3 ezy_publish.py plan  page:home --yes   # dry-run on staging
EZY_ENV=staging    python3 ezy_publish.py apply page:home --yes   # apply on staging
# verify on staging, get approval, then the SAME local files to production:
EZY_ENV=production python3 ezy_publish.py apply page:home --yes
```

**The critical limitation — `ezy-publish` only updates, it does not create.** Publishing a
target that does not already exist on the server fails. **Error-contract correction
(verified 2026-11-30):** in practice you get `EzyError: HTTP 404 {"post":"notFound"}`
(exit 2), because the existence check in `fetch_live` raises on the 404 before the friendlier
`SystemExit '<target> does not exist on the server…'` message can fire — that message only
appears when the server returns 200 with an empty body. Either way the publish cannot create.
The publish path is `PUT /ezyarticle/api/v1/posts/{id}` — an update of an existing row.

This matters most for the **first** promotion to a fresh production instance, where
nothing exists yet. Two ways over it:

1. **Create each item once on the target** through the VS Code EzyArticle extension
   (or the admin UI), then the normal sync/publish loop keeps it in sync. Fine for a
   handful of pages.
2. **Bulk-create through the content API** — verified working 2026-11-30:
   `POST /ezyarticle/api/v1/posts/add` (and `/save-simply`) create a page/post and return
   the new id. A script can read the local project folders and create-then-publish each
   item. The exact request shape used successfully on the sandbox:
   ```json
   {"slug":"my-page","title":"My Page","content":"<p>...</p>","contentType":"HTML","status":"PUBLISHED","postType":"PAGE"}
   ```
   → `200 {"id":4,...}`. **Note:** posts use the same `/posts` endpoints with
   `postType:"POST"`; pages and posts share the posts API in ezyarticle.

**The bulk-create walker now exists: `scripts/content_create.py`.** It walks a local
project's `pages/`, `posts/`, and `page-fragments/` folders and creates every item on
the target — pages/posts via `POST /posts/add`, fragments via the verified
auto-vivify-then-PUT recipe. Usage:

```bash
python3 scripts/content_create.py <project_root> <admin_url> <token>           # dry-run scan
python3 scripts/content_create.py <project_root> <admin_url> <token> --yes --put-content
```

After creating, run `ezy-publish` for localized variants and to control status precisely.
**Validated caveats (found by checking the database directly, not visible from API
responses — read the script header):** slug conflicts are silently *renamed* by the
server (the item is not where you asked), some fragment names like `header` are
theme-owned and do not auto-vivify, and `posts/add` does not dedupe. The walker checks
existence first and verifies the returned slug.

> **Residual open gap (OQ-57):** the walker handles pages/posts/fragments. It does not
> yet create media files (use `ezy-media`), mail templates, content templates, terms, or
> i18n messages — those still move only through the sync tooling (which *can* create some
> of them) or by hand. And `header`-type theme-owned fragments are out of its scope.
> Track in [open-questions.md](open-questions.md).

### Verification traps when promoting content (all verified live 2026-11-30)

These three traps cost real time in an adversarial execution and none are obvious:

1. **The `web_url` trap — `ezy_verify` can test the WRONG instance.** `ezy_verify.py live`
   derives the web base URL from the instance's `web_url` *setting* (`ezy_settings` row).
   In a port-remapped or multi-instance deployment that setting still points at the stock
   ports (`http://localhost:8080` / `http://localhost:9090`). Worse, on a machine running
   more than one instance those ports may belong to a **different** instance — verified:
   the sandbox (host ports 18080/19090) had `web_url=http://localhost:8080`, which is the
   LOCAL checkout's web lane, so `ezy_verify` fetched the wrong server and reported
   "not found" for content that was actually live. **Always probe the instance's real
   host port directly** (e.g. `http://127.0.0.1:18080/<slug>`) instead of trusting
   `web_url`, or fix the `web_url`/`admin_url` settings first.

2. **`pageType`/`postType` key mismatch silently downgrades the post type.** `ezy_sync`
   writes the server's `postType` into `meta.json` under the key **`pageType`**, but
   `scripts/content_create.py` historically read **`postType`**. An item authored as
   `STANDALONE_PAGE` therefore came back as a plain `PAGE` after create-through-walker.
   Fixed in `content_create.py` (accepts both keys) — but if you use other tooling, check
   which key your `meta.json` actually carries.

3. **Round-trip is NOT byte-faithful on Windows.** `ezy_sync` writes pulled files in text
   mode, so LF line endings become CRLF. The server stores the original LF bytes exactly;
   the pulled local file differs only by `\n`→`\r\n` (e.g. 293→298 bytes). Content compares
   equal newline-insensitively, but git diffs will show noise and byte hashes will differ.
   Not a correctness bug, but know it before you diff pulled content byte-for-byte.

4. **Fragment `contentType` may not round-trip as declared.** A fragment authored with
   `contentType: THYMELEAF` was stored in `ezyarticle_posts` with `content_type=HTML`,
   yet still inlined correctly at render time. The inlining appears driven by the
   `<ezy:block>` reference/`postType=FRAGMENT` rather than the fragment's `contentType`.
   Mechanism not fully explained — treat fragment `contentType` as unreliable metadata
   until proven otherwise.

**Ordering within a content promotion** (from the ezy-publish skill): publish
theme/CSS fragments → shared fragments (header/footer) → pages; upload referenced media
**before** the markup that uses it; push i18n message keys **before** the markup that
references them. Getting this order wrong produces pages that reference missing media
or untranslated keys.

---

## E2 — Replicate plugin configuration / settings / feature flags between instances

**The mechanism exists and is scriptable — it just was never written down.** Verified
end-to-end 2026-11-30:

```
GET    /api/v1/settings?limit=100000     → full settings list, JSON {items:[{id,name,value,dataType,...}]}
POST   /api/v1/settings/add              → create {name,value,dataType}  → 200 with new id
PUT    /api/v1/settings/{id}             → update, requires full body {name,value,dataType}  → 204
DELETE /api/v1/settings/{id}             → delete  → 204
```

**Pagination trap (verified, re-confirmed adversarially against the DB):** the correct
page-size parameter is **`limit`, not `size`**. `size` is ignored entirely — `?size=10`,
`?size=30`, and `?size=100` all return exactly the default **30** rows, and the server's
`pageToken` is ignored on follow-up requests, so naive pagination re-reads the same first
page forever. `?limit=100000` returns everything in one page: on the sandbox it returned
all rows, matching the `ezy_settings` table count exactly (export completeness verified
against the database, not just the API's own `total` field).

**Round-trip verified:** exported all 87 settings → imported a 2-setting subset →
`created=1 updated=1 unchanged-skipped=0 failed=0` → both changes confirmed persisted
through the read-back API → cleaned up. The reusable script is
`scripts/settings_sync.py` (see below).

### Two different settings mechanisms — do not confuse them (verified 2026-11-30)

There are **two** distinct ways settings get written, and they use **different key
casings**. Confusing them produces silent failure:

1. **The generic settings CRUD** (`POST /api/v1/settings/add`, `PUT/DELETE
   /api/v1/settings/{id}`) uses the **snake_case storage keys** exactly as they appear in
   the database and in `GET` responses — e.g. `allowing_handling_system_event_names`.
   `scripts/settings_sync.py` uses this mechanism, so its export/import round-trip is
   internally consistent (verified: a snake_case `PUT /settings/{id}` succeeds and the
   value persists correctly).
2. **Plugin-specific settings endpoints** (e.g. `PUT /graphql/api/v1/settings`) may use
   **camelCase input keys** — e.g. whitelisting a system event is
   `{"allowingHandlingSystemEventNames":"..."}` and a snake_case body there is rejected
   with 400. The platform then stores it under the snake_case key. So the camelCase form
   is an **input** convention of that specific endpoint, not the storage form.

**Practical rule:** when replicating settings generically, use the snake_case storage
keys throughout (what `settings_sync.py` does). When a plugin document tells you to set
something through its own endpoint, follow that endpoint's documented input casing —
they are different layers.

### The settings replication procedure

```bash
# 1. export from the source instance
python3 scripts/settings_sync.py export  https://prod-admin.example.com   <prod-token>    prod-settings.json
# 2. edit out environment-specific values (see the warning below)
# 3. dry-run, then apply to the target
python3 scripts/settings_sync.py import  https://staging-admin.example.com <staging-token> prod-settings.json
python3 scripts/settings_sync.py import  https://staging-admin.example.com <staging-token> prod-settings.json --yes
```

### ⚠ The two traps that make naive settings-copying dangerous

1. **Not all settings are portable.** The export mixes three kinds of rows:
   - *portable config* — feature flags, whitelist entries, sender addresses, plugin
     configuration. These are what you want to replicate.
   - *environment-specific* — URLs (`web_url`, `admin_url`), host names, anything
     pointing at the source domain. Copying these verbatim makes the target instance
     reference the source. **Edit these out or override them per-target.**
   - *runtime state, not config* — rows like `*_appender_page_token`,
     `*_appender_started_at` (e.g. `ezyrating_journey_hourly_started_at=1796042127000`)
     are bookkeeping the platform writes, not configuration. Copying them can confuse
     the target's automation. **As a rule, replicate rows you recognize as config;
     leave `*_page_token`/`*_started_at`/`*_cache` rows behind.**

2. **Some settings may be encrypted with the instance's key.** EzyPlatform instances are
   cryptographically isolated per instance (each has its own `platform-key.txt` /
   `encryption-keys.txt`). Any setting whose value is stored encrypted with the source
   instance's key will not decrypt correctly on a target with a different key. The
   replication procedure copies the raw stored value — for encrypted values that means
   the target stores ciphertext it cannot read. **Treat unknown/encrypted-looking values
   as environment-specific and re-enter them on the target through the admin UI** rather
   than copying them. (Exactly which settings are encrypted at rest is an open question —
   see open-questions.md.)

### Appenders / feature-runtime state

Settings copy does **not** start appenders. The data-appenders started-state is separate.
After replicating settings, start the appenders your operating model uses on the target:

```
GET /api/v1/settings/data-appenders?size=200      → inventory
PUT /api/v1/settings/data-appenders/{name}/start  → 204
```

Start them **as a family** for plugins whose appenders depend on each other (e.g. all 22
ezyrating analytics appenders) — partial starts corrupt attribution. See
maintenance-playbook §1b for the full census.

---

## E3 — Clone a production instance into a safe staging copy

**The mechanism: backup production → restore into a fresh instance with empty volumes.**
The full backup/restore commands are in [backup-restore.md](backup-restore.md). This
section is about the clone-specific deltas that doc does not cover — the things that
differ because the clone is a *different* instance, not the same one restored in place.

### What heals automatically, and what does not

**Verified 2026-11-30 by reading `/app/entrypoint.sh`:** on every container start the
entrypoint **rewrites** `datasource.jdbc_url`, `datasource.username`,
`datasource.password`, **and `tables.create_manually`** in `settings/setup.properties`
from the environment variables `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USERNAME`,
`DB_PASSWORD` (and `DB_TABLES_CREATE_MANUALLY`). Consequence:

> **You do NOT need to fix database credentials after cloning.** Even though the restored
> `setup.properties` contains the *old* instance's DB password, the entrypoint overwrites
> it with the new instance's env-var credentials on first boot. DB passwords auto-heal.

What does **not** heal — must move with the clone or be fixed after:

| Item | Healing behavior |
|---|---|
| DB credentials | ✅ auto-healed by entrypoint from env vars |
| `encryption-keys.txt` / `platform-key.txt` | ❌ **must travel with the volume** — it is inside `ezyplatform-data`, so restoring the volume brings it. Without it, encrypted data is unreadable |
| `web_url` / `admin_url` settings | ❌ still point at **production** — fix immediately after clone (see checklist) |
| payment-service webhook configs | ❌ still point at production callback URLs |
| SMTP/mail credentials | ❌ clone inherits production mail config — **it can send real mail** |
| appenders | ❌ clone inherits whatever was started in prod — **it will run production automation**. Note the mechanism: `*_appender_started` flags persist **in the database itself** (verified 2026-11-30: 15 such rows physically present in a sandbox dump), so **even a db-only restore resurrects automation** — no volume restore needed for this hazard |
| server identity | ❌ `settings/server.properties` `server.id` and `settings/package-signing/signing-keys-*.jws` travel with the volume — the clone shares the source's server identity and package-signing trust material. Consequences of a duplicate `server.id` are unverified (no doc covers it), but treat identity-sharing as a trust consideration, especially if instances federate or exchange signed packages |

### The clone procedure

```bash
# 1. backup production — BOTH the db dump and the ezyplatform-data volume archive
#    (see backup-restore.md; you need db.sql AND ezyplatform-data.tar.gz together)

# 2. deploy a fresh instance (Dokploy template or compose) but do NOT let it finish
#    first-boot with real data — you are about to overwrite its empty state.
#    simplest: deploy it, then `docker compose stop` the platform container before
#    it creates content, or wipe to empty volumes deliberately.

# 3. restore the database dump into the clone's mysql
docker exec -i <clone>-mysql-1 mysql -u<user> -p<pass> <dbname> < db.sql

# 4. restore the volume (media + encryption keys) BEFORE starting the platform
docker run --rm -v <clone>_ezyplatform-data:/data -v $OUT:/backup \
  alpine sh -c "rm -rf /data/* && tar xzf /backup/ezyplatform-data.tar.gz -C /data"

# 5. start the platform — entrypoint rewrites DB creds from the clone's env automatically
docker start <clone>-ezyplatform-1
```

### ⚠ The post-clone safety checklist — do this BEFORE the clone is reachable

**The most dangerous part of cloning is not the mechanics — it is that a faithful clone
of production still thinks it *is* production.** Before letting it run:

1. **Repoint `web_url` / `admin_url`** to the clone's own domains (settings API or admin UI).
   (Caveat — see the web_url trap below: a *correct-looking* web_url does not prove the clone is
   otherwise scrubbed.)
2. **Stop mail-triggering appenders, or reconfigure mail to a sandbox provider** — otherwise
   ezymarketing/ezymail appenders can mail real production customers from the clone.
3. **Disable or repoint payment webhooks** — payment-service configs carry production
   callback URLs; a clone processing payments is a financial incident.
4. **Review started appenders** (`GET .../data-appenders`) and stop any that act on the
   outside world before they fire.
5. **Rotate/replace any stored third-party credentials** the clone should not share with prod.

> **CRITICAL — the secrets are NOT all in `ezy_settings` (execution-verified 2026-12-01).**
> Steps 2/3/5 above name *categories* but not *where the secrets actually live* — and several live
> in dedicated tables / token stores, NOT in `ezy_settings`, so a settings-only scrub misses them
> entirely. A faithful clone carries all of these live:
>
> | secret | actually lives in | form |
> |---|---|---|
> | payment service config | **`ecommerce_payment_service_settings`** table — `client_key`, `callback_url`, `payment_service_url`/`api_url` columns, `status=ACTIVATED` rows | plaintext, ACTIVATED |
> | payment secret keys | `ezy_settings` keys `ecommerce_payment_service_{CODE}_secret_key` | ciphertext-ish |
> | mail delivery credentials (SMTP password, Gmail OAuth refresh token + client secret, Mailchimp/Mailgun/MS-Graph/SES keys) | **`ezy_settings`** keys `ezymail_smtp_host/port/username/password`, `ezymail_gmail_api_client_id/client_secret/refresh_token`, etc. — written when configured (bytecode-verified surface; absent on a fresh sandbox) | plaintext / OAuth tokens |
> | **live admin/user sessions** | **`ezy_admin_access_tokens` / `ezy_user_access_tokens`** rows + the token-signing/encryption keys that travel with the volume | **live reusable sessions — the clone is a session-replay + token-minting oracle** |
> | user account credentials | **`ezy_users`** | bcrypt password hashes |
> | ezylogin JWT signing key | `ezy_settings.ezylogin_jwt_private_key` | unencrypted RSA private key — clone can forge valid JWTs (security-hardening.md §1a) |
>
> **The single biggest clone-scrub gap (previously undocumented): inherited live sessions.** A clone
> inherits working admin/user access tokens AND the keys that validate them — so anyone holding the
> clone DB has working production sessions (until expiry, ~7 days), and tokens minted on the clone
> validate on production. Scrubbing requires truncating both token tables AND rotating the JWT/encryption
> keys on one side — never mentioned in the original checklist.
>
> **A real scrub must therefore scrub TABLES + token stores, not just settings keys**: scrub
> `ecommerce_payment_service_settings`, the `ezymail_*` credential settings, truncate both access-token
> tables, rotate the JWT/encryption keys, and decide what to do about inherited user accounts. The
> checklist categories and named actions are correct, but as written they are **incomplete and
> inconvenient to execute**: they do not give the table locations, the endpoint shapes, or the SQL
> needed to actually perform the scrub — an operator must still figure out the mechanics. (The
> corrective work is tedious-but-doable, not impossible — but the dangerous-secret locations above
> were genuinely missing from the checklist entirely.)

> **Two more notes (corrected after byte-level ground-truth verification 2026-12-01):**
> - **`install-mockup-data` seeds NOTHING in the current plugin ecosystem.** Verified live: firing it
>   writes only the marker `ezysupport_mockup_data_installed=true` and inserts **zero** rows into any
>   business table. It is an extension point (an event with no shipped subscribers), not a working
>   seeder. (This corrects two earlier wrong claims — that it destructively deletes content, and that
>   it seeds ~51 demo rows; both were artifacts of corrupted report fragments, disproven by direct
>   before/after table counts.) There is effectively **no business-data seeding tool** — use
>   clone-and-scrub for realistic staging data.
> - **The `web_url` false-confidence trap:** a clone whose `web_url` looks correct (or matches what
>   you expect) tells you nothing about whether mail/payment/credentials were scrubbed — those live
>   in independent tables/settings. Verify the scrub by querying the tables above, not by checking
>   web_url.
> - **Appenders have TWO independent state stores (execution-verified 2026-12-01).** Appender started
>   state lives BOTH in `ezy_settings` (`*_appender_started` rows — 15 observed) AND in the volume file
>   `data/local-setting.properties` (52 `*_appender_started=true` lines observed — a superset). A scrub
>   that only nulls the DB flags does NOT stop the volume-side state, and a db-only clone resurrects the
>   DB's 15. To actually stop automation on a clone you must address both stores (and the sync direction
>   between them is itself an open question). The externally-facing dangerous appenders
>   (payment/marketing/crm/chat) appear in both.
> - **`websocket_url` is a third production-identifying URL** beyond `web_url`/`admin_url` — a clone's
>   socket clients can be directed at the production socket endpoint if it is not repointed too.

> **Open gap (OQ):** there is no automated scrub script that sanitizes a clone. The
> checklist above is manual. A `scrub-clone` script that nulls mail/payment/webhook config
> and stops external-facing appenders would be high-value and does not exist yet — track
> in open-questions.md.

---

## E4 — Detect and reconcile drift between two environments

**Honest answer: there is no multi-instance drift tooling in the corpus or the platform.**
The drift tooling that exists (`ezy-sync status`) compares *local ↔ one server*, not
*server ↔ server*.

What you can do today, composed from verified pieces:

- **Content drift** — pull both environments into two separate local clones (set
  `$EZY_ENV` or use two project folders each pointing at one instance), then `git diff`
  the two folder trees. Because content is files locally, git is the de-facto diff engine.
- **Settings drift** — export settings from both instances with `settings_sync.py export`
  into two JSON files and `diff` them. Both files are `{name,value,dataType}` sorted,
  so a plain diff is meaningful.
- **Schema/migration drift** — compare `ezy_run_script_histories` across the two
  instances (the migration-state query is in maintenance-playbook §2). Different rows =
  different migration histories = the instances are not the same shape.

**Reconciliation is manual and directional.** There is no merge concept anywhere in the
platform: `ezy-sync pull` overwrites local with server, `ezy-publish` overwrites server
with local. When two environments diverge you must decide which side wins per item, then
push that side. Nothing in the corpus or platform automates the decision.

> **Open gap (OQ):** no multi-instance drift/diff tool. The composition above works but
> is undocumented elsewhere and has no maintained script. Track in open-questions.md.

---

## E5 — Seed a dev/local instance with realistic test data safely

**Honest answer: there is no business-data seeding mechanism.** The corpus's seeding
surface is thin and scattered:

- The `--browser-auth` fixture (in `install-plugins.py` / verification-playbook) seeds
  `/login` + `/register` pages and disables email activation — strictly an auth-testing
  fixture, not business data.
- ezysupport has mockup-data endpoints `POST /settings/install-mockup-data` and
  `reinstall-mockup-data` — route-verified, but **what data they actually seed is
  undocumented** (cheap to verify on a sandbox: call it, diff the database before/after).
- There is no sample-orders/products/customers seeder anywhere in the corpus.

What you can do today, composed:

- **Users** — register test users through the ezylogin API `POST /ezylogin/api/v1/register`
  in a loop (verified route in verification-playbook §4).
- **Business data** — drive the public APIs in a loop (create products, then orders
  through the checkout flow) to manufacture realistic data. This is the safest seeding
  because it exercises real validation paths — but you write the seeder yourself.
- **Restore a sanitized production copy** — the clone procedure (E3) onto the dev
  instance, followed by the scrub checklist, gives realistic data with real relationships.
  This is the fastest way to *realistic* data but carries the scrubbing burden.

**Test-data separation:** there is no marker/flag system for test data in the platform.
The practical separation story is *instance-level*, not row-level: keep test data in
dev/staging instances, never in production. The corpus already treats the sandbox as
disposable ("anything goes on the sandbox — it holds no valuable data"). If you need
test rows inside a shared instance, you are on your own for tracking and cleaning them.

> **Open gap (OQ):** no seeding tooling, no documented mockup-data content, no test-data
> marker system. Track in open-questions.md.

---

## E6 — The unified go-live runbook (content + config + a custom Java plugin)

A realistic feature spans all three kinds of state plus a deployable artifact. Nothing
in the corpus sequences them into one runbook — this is that sequence, assembled from the
verified pieces. **Each step is verified independently; the *ordering* here is the
assembled guidance, not a separately-tested end-to-end run.**

```
ORDER MATTERS. The dependency direction is: artifact → runtime → config → content.

1.  Install the custom Java plugin zip (and its dependency closure) on the target.
    - native-link vs Docker-runtime trap: install the dependency closure in the RUNTIME,
      not just compile-time (project-development.md §2.5).
2.  Activate + restart. Verify plugin routes return JSON, not the HTML error page.
3.  Apply plugin SETTINGS via the settings replication procedure (E2) or by hand.
    - do this BEFORE content references plugin-provided output.
4.  Start the plugin's appenders as a family (E2 / maintenance-playbook §1b).
5.  Push i18n message keys (ezy-i18n) — before markup references them.
6.  Upload media (ezy-media) — before markup references the files.
7.  Publish content: theme/CSS fragments → shared fragments → pages (ezy-publish),
      creating items first if the target is fresh (E1 bulk-create).
8.  Verify live: pages render, no unrendered Thymeleaf markers, plugin output present,
      mail/automation behaving (ezy-verify live).
```

**Why this order:** content is the most fragile layer and depends on everything below
it. If you publish pages before the plugin is active, the markup that calls
plugin-provided functions renders broken. If you publish before media/i18n, the pages
reference missing assets. If appenders start before settings exist they may no-op or
error. The artifact must exist before anything can depend on it.

**Smoke-test per layer after go-live** (assembled from maintenance-playbook §7 +
verification-playbook): plugin routes 200/JSON, settings present, appenders `started:true`,
pages render with expected text, media loads, no 500s in `admin-server.log`/`web-server.log`.

---

## What is still missing (honest summary)

Environment synchronization is **not yet a first-class lifecycle** in this stack. The
individual mechanisms exist and are now verified and documented here, but these pieces
are genuinely absent — no amount of documentation can paper over them:

1. **No bulk-create promotion tool** — content creation on a fresh target is manual or
   hand-scripted (the create endpoints are verified, the walker script is not written).
2. **No automated clone-scrub script** — sanitizing a clone is a manual checklist.
3. **No multi-instance drift tool** — diff is a manual composition of per-env exports.
4. **No seeding tooling** — business test data is hand-built or cloned-and-scrubbed.
5. **No plugin uninstall path** — see below.

These are tracked in [open-questions.md](open-questions.md). If you build any of them,
that is a real contribution back into this corpus.

---

## Adjacent verified facts (from the same verification pass)

These were verified while building this doc and are recorded here so they are not lost;
each also lives in its own deep-dive.

- **Plugin uninstall is not exposed over REST.** Probed 2026-11-30: no uninstall /
  deactivate / delete endpoints under `/api/v1/modules` (all 404). Module listing works
  (`GET /api/v1/modules?target=admin|web|socket`) but there is no removal surface. Given
  migrations never roll back, **installing a plugin is effectively permanent** — treat
  the decision as one-way. There is no documented clean-removal procedure.
- **Encryption-key rotation has no safe path.** The platform key (`platform-key.txt`) is
  a single key, not a keyring with multiple generations. Rotating it would make data
  encrypted with the old key undecryptable. Treat the key as immutable for the life of
  the instance and protect it accordingly. (This is distinct from ezylogin's JWT keys,
  which DO have a rotation endpoint — different mechanism.)
- **The markdown renderer's sanitization is blacklist-only — a stored-XSS risk.** Resolved
  OQ-41. See [plugins/markdown.md](plugins/markdown.md).

---

## References

- [project-development.md §1.1a](project-development.md#11a-multiple-environments--the-promotion-mechanism) — `$EZY_ENV` multi-environment mechanics
- [backup-restore.md](backup-restore.md) — the backup/restore commands cloning builds on
- [maintenance-playbook.md §1b](maintenance-playbook.md#1b-the-default-off-automation-census-dev-verified-2026-11-30-176-appenders) — the appender census
- `scripts/settings_sync.py` — the settings export/import tool
