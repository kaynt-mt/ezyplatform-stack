# Verification playbook — how to verify any marketplace plugin dev-first

> **Track B — evidence / mechanism / gap.** The evidence-production methodology underpinning the whole evidence track: how verified truth about the platform is produced ("no claim without evidence"). Though a method/runbook in form, its purpose is establishing verified truth, not operating a site. For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

This is the standard runbook for producing **behavior-verified** knowledge about a
marketplace plugin. It exists because static artifact analysis (jar inspection)
tells you what classes exist, but not what the system actually does. The method
here is dev-first: install the plugin on a live sandbox, exercise the behavior,
capture evidence. Artifact inspection is a supplement when behavior is ambiguous
(e.g. an endpoint exists but its trigger is unclear — open the jar to read the logic).

**The iron rule: no claim without evidence.** Every statement in a plugin deep-dive
must be traceable to either (a) a dev-verified observation with concrete evidence
output, or (b) an explicit citation of static artifact analysis labeled as such.
Anything you cannot verify goes into [open-questions.md](open-questions.md) — do
not guess.

---

## 0. The sandbox — never touch LOCAL

All verification happens on the **sandbox** compose project at
`D:\ezyplatform-sandbox`, never on the LOCAL project (`D:\ezyplatform-stack`).
Compose derives the project name from the directory, so the two are automatically
isolated: separate containers, volumes, networks.

| | LOCAL (do not touch) | Sandbox (verify here) |
|---|---|---|
| Directory | `D:\ezyplatform-stack` | `D:\ezyplatform-sandbox` |
| Compose project | `ezyplatform-stack` | `ezyplatform-sandbox` |
| Admin | <http://127.0.0.1:9090> | <http://127.0.0.1:19090> |
| Web | <http://127.0.0.1:8080> | <http://127.0.0.1:18080> |
| MySQL container | `ezyplatform-stack-mysql-1` | `ezyplatform-sandbox-mysql-1` |

**Sandbox bootstrap (one-time, already done — reference for rebuilds):**

```powershell
# copy minimal runtime files (compose.yaml, scripts/{up.sh,up.ps1,up.bat,
# sync-upstream.py,docker-image-fallback.py,install-plugins.py,plugin-versions.tsv,
# ezy,ezy_runner.py,ezy-plugin.py,lib/}, .upstream/ezyplatform-docker, upstream.lock.json)
# generate .env with fresh random passwords + ports:
#   MYSQL_ROOT_PASSWORD=<random64>
#   MYSQL_PASSWORD=<random64>
#   EZY_ADMIN_PORT=19090
#   EZY_WEB_PORT=18080
cd D:\ezyplatform-sandbox
docker compose up -d --build
# wait for admin (~5 min first boot), then create the super admin:
curl.exe http://127.0.0.1:19090/setup-admin   # 200 = form available
# POST username/email/password/retypePassword/agreeWithTerms to /setup-admin
```

Admin credentials live in `D:\ezyplatform-sandbox\admin-credentials.txt` (outside
git, never committed). Verified working on 2026-11-30: admin login + `GET
/api/v1/admins/me` returned 200 with the created admin's JSON.

**Sandbox rules:**
- Anything goes on the sandbox — install, activate, break, reset (`docker compose
  down -v` is allowed *only here*). If you corrupt it, rebuild from scratch; it
  holds no valuable data.
- Never point sandbox commands at LOCAL ports or containers. Every command in this
  playbook either runs `cd D:\ezyplatform-sandbox` first or uses
  `--project-directory`.
- Do not commit sandbox credentials, `.env`, or any file under
  `D:\ezyplatform-sandbox` to the stack repository.

---

## 1. Installing a marketplace plugin on the sandbox

The stack's installer script handles version pinning, dependency closure, and
activation. Run it from the sandbox directory so `docker compose` targets the
sandbox project:

```powershell
cd D:\ezyplatform-sandbox
python scripts\install-plugins.py --only ezypayment
```

What it does (from `scripts/install-plugins.py`):
1. Reads `scripts/plugin-versions.tsv` — the pinned tested versions per plugin.
2. For each plugin in the dependency closure: checks whether the module is already
   installed by reading `admin/plugins/<name>/module.properties` inside the
   container; if absent, runs the CLI installer (`bash cli.sh "install <name>"`)
   inside the container, which downloads from the marketplace.
3. Verifies installed version matches the pin (ZIP version vs `module.properties`
   version).
4. Resolves transitive dependencies (e.g. ezypayment depends on ecommerce).
5. Activates modules via `cli.sh` activate commands, restarts the platform,
   waits for Admin+Web readiness.

**Marketplace install without authentication** works for free plugins — the CLI
inside the container downloads from `https://ezyplatform.com` directly. The
`--admin-cookie-jar` path (signed marketplace installer) is only needed for paid
plugins, which are out of verification scope.

**Useful variations:**
- `--only ecommerce,ezypayment,ezyoa` — install several at once (dependency-closed).
- `--theme freestyle` — switch the web theme (some plugins need a theme to render).
- `--browser-auth` — seed disposable `/login` + `/register` pages and disable
  email activation, required when testing web-user-authenticated endpoints
  (requires `ezylogin` in the installed set).

**Verify installation succeeded:**

```powershell
cd D:\ezyplatform-sandbox
# module.properties inside the container shows the installed version
docker compose exec -T ezyplatform cat admin/plugins/ezypayment/module.properties
docker compose exec -T ezyplatform cat web/plugins/ezypayment/module.properties
# active modules list
docker compose exec -T ezyplatform cat .runtime/admin-plugins.txt 2>$null
docker compose exec -T ezyplatform cat .runtime/web-plugins.txt 2>$null
```

### Installing a plugin that is NOT yet in the manifest (post-manifest release)

`install-plugins.py` installs only what is pinned in `scripts/plugin-versions.tsv`, and it
**refuses any dependency outside the pinned set** (`install_closure` raises
`<name>: dependencies outside the tested set`). A brand-new marketplace plugin is not pinned, so a
naive `--only <new-plugin>` fails. This is the correct procedure (verified 2026-12-03 installing
`ezyerp`):

1. **Pin the new plugin** into the sandbox copy of `scripts/plugin-versions.tsv`:
   `<name>\t<version>\t<module-types>` (tab-separated; read module types from the marketplace listing).
   Pin it in the **sandbox copy** — the research sandbox manifest is a working file, not the stack's
   curated pin set.
2. **Align dependency pins with installed reality, not the curated pins.** The manifest pin for a
   dependency may lag the marketplace (e.g. it pinned `ecommerce 1.5.9` while the sandbox already had
   `1.6.0` installed). Because the installer enforces exact-version match against what is installed, a
   stale pin fails the closure. Read the already-installed dependency versions from the container
   (`docker compose exec -T ezyplatform cat admin/plugins/<dep>/module.properties`) and set the pins to
   match **those**, then install. (This is the version-drift trap: the marketplace serves *latest*, the
   manifest pins a tested version — see [maintenance-playbook.md](maintenance-playbook.md).)
3. Then run `python scripts\install-plugins.py --only <new-plugin>` as normal; the dependency closure
   now resolves because every dependency is pinned at an installed-compatible version.

---

## 1b. Research tooling recipes — the last-mile operational knowledge

These are the operational recipes a research agent needs that are easy to miss because they are
scattered across other docs (or were, until consolidated here). Read them before deep-diving; they
save the reverse-engineering they cost the first time.

### How to enumerate the marketplace (detect what is NEW)

The marketplace catalog is a **public, unauthenticated JSON API** — you do not need the native
`ezydev` toolchain (which requires a JDK8/Maven/SDK native install a Docker-only sandbox does not
have) just to list plugins:

```
GET https://ezyplatform.com/api/v1/market/items?limit=100
GET https://ezyplatform.com/api/v1/skill-library/skills?limit=100   # the skill library
```

Send an explicit `User-Agent` header (the marketplace edge blocks bare-curl/no-UA requests). Parse the
JSON, take the set of plugin `name`s, and **diff against the covered set** — the 40 pinned in
`scripts/plugin-versions.tsv` plus the post-manifest plugins already deep-dived in
[plugins/README.md](plugins/README.md). Anything in the marketplace set but not in the covered set is
NEW and is a deep-dive candidate. (Verified 2026-12-03: this is how `ezyerp` was found — total went
63 → 64 → 65 across three days.) `ezydev market search` is a thin curl wrapper over this same endpoint;
calling it directly is equivalent and needs no native install.

**For skills specifically** (two traps, both verified 2026-12-03 — see
[skills/README.md](skills/README.md) for the full detail):

- **Downloading a skill zip:** `GET /api/v1/skill-library/skills/{id}/package`. There is an equivalent
  alias `/skills/{id}/download` (used by `ezydev.sh`) — both return the identical zip; they are aliases,
  not different resources. Prefer `/package` (the form `sync-upstream.py` uses).
- **The skill-library JSON shape differs from the plugin marketplace — do not parse it the same way.**
  Skill items have **no top-level `name`** (use `title`/`slug`/`productCode`) and use
  `forSale`/`originalPrice` for pricing instead of the plugin-style `price` alone. Diff skills by `id`
  or `slug`, not `name`.

### Where appender/processor start-stop state actually lives

**Not a database table.** There is no `ezy_data_appenders` table — do not look for one. Appender
start/stop state is read and toggled through the settings REST surface:

```
GET /api/v1/settings/data-appenders        # per-processor `started` flags — the authoritative census
```

and it **persists in `ezy_settings`** across restarts. So: to enumerate which appenders run by
default, query that endpoint, not the schema. (Full census and the default-OFF analysis:
[maintenance-playbook.md](maintenance-playbook.md) §1b.) This is the single most common dead-end when
deep-diving a plugin with background/periodic jobs.

### The request-schema discovery loop (when a probe returns `400 <field> invalid`)

Live-probing a write endpoint almost always hits a wall of `400` validation errors because the exact
request vocabulary is not documented. The correct loop — probe → read the validator → retry — is:

1. Fire a best-guess payload; read the exact `400` error body. It names the offending field
   (`status invalid`, `direction invalid`, `partnerType invalid`, …).
2. **Decompile the validator/enum for that field** to get the exact accepted vocabulary instead of
   guessing: `javap -p -c -constants` the plugin jar (see §5), or read the enum constants
   (`ErpContractDirection` is `SELL/BUY` not `OUTBOUND`; status is `ACTIVATED` not `ACTIVE`). The field
   name in the error usually maps to a `<Plugin>...Validator` class or an `Erp*/Ezy*` enum.
3. Retry with the discovered vocabulary; repeat per field. Some fields are not enums but references —
   `currencyId required` means a rows-must-exist foreign key; `sourceType invalid` may be a
   per-contract-type registered vocabulary that is NOT the raw table name (register what you cannot
   crack as an open question rather than brute-forcing — see ezyerp OQ-78).
4. Some mutation endpoints require **re-auth**: master-key generation takes the admin `password` in the
   body and returns `password incorrect` otherwise.

This loop is normal, not a failure — budget for it. Never present the discovered schema as documented
fact; it is reverse-engineered, so mark it ✅-verified-by-probe with the exact accepted values as evidence.

### Byte-safe shell into the container from Windows (the stdin corruption trap)

Piping a script into `docker compose exec -T ezyplatform bash -s` from PowerShell is **broken in a
non-obvious way**: PowerShell does not pipe raw bytes — a byte-array or here-string becomes
*formatted decimal text* (`$'102\r': command not found` and similar garbage), and even when bytes pass,
CRLF line endings corrupt bash (`set: pipefail: invalid option name` — see OQ-68). Do not fight it.
The reliable pattern is a small Python helper that feeds UTF-8 bytes to the process stdin:

```python
import subprocess
script = "bash commands here, LF endings\n"
subprocess.run(["docker","compose","exec","-T","ezyplatform","bash","-s"],
               input=script.encode("utf-8"), cwd=r"D:\ezyplatform-sandbox", check=True)
```

For one-shot commands prefer `docker compose exec -T ezyplatform bash -c "..."` with the command as a
single argument (no stdin involved). For transferring files use `docker cp` or write the file
byte-safely then copy — never `scp`/pipe a shell script through PowerShell. (This Windows-specific
friction is exactly what [reference-plugin-build.md](reference-plugin-build.md) catalogs for the build
loop; the same byte-safety rules apply to runtime container access.)

---

## 2. Getting an admin access token (system-account pattern)

Almost every admin API in every plugin is callable programmatically with
`Authorization: Bearer <token>`. There are **two** ways to get a working admin token:

- **Programmatic (verified 2026-12-02 on a real VPS / homedell):** `POST /api/v1/login`
  with the admin username/password returns a ready-to-use access token —
  response shape `{"accessToken":...,"renewalCount":0,"status":"ACTIVATED","expiredAt":...}`.
  The token then authenticates `GET /api/v1/admins/me` (200) and `/management/apis` (200).
  Because the installer sets the admin password non-interactively (`EZY_ADMIN_PASSWORD`),
  this makes the **whole bootstrap scriptable with no manual UI step** — the correct pattern
  for automation and pure-remote operation. (Note: `/api/v1/login` is the real endpoint;
  `/api/v1/admins/login`, `/admins/access-token`, `/tokens/login` do **not** exist — probe
  returns 404.) See [remote-development.md](remote-development.md) §8.4.
- **Manual UI (the long-standing pattern):** reveal the token in the admin UI. Still the
  simplest for a one-off local sandbox, and documented below. The older claim that "there is
  no API to create the first token" is imprecise — there is no token-*creation CRUD* endpoint,
  but `/api/v1/login` yields a token programmatically.

### One-time manual step (per sandbox rebuild)

1. Open <http://127.0.0.1:19090/admins/me> and sign in as `admin`.
2. Find **Access Token**, click to reveal it, confirm with the admin password.
3. Store it in `D:\ezyplatform-sandbox\admin-token.txt` (outside git).

### Programmatic token (no UI — correct for scripts/automation)

```powershell
# returns {"accessToken":"...","status":"ACTIVATED",...} — extract accessToken
curl.exe -s -X POST -H "Content-Type: application/json" `
  -d '{"username":"admin","password":"<admin-password>"}' `
  http://127.0.0.1:19090/api/v1/login
```

### Using the token

```powershell
$token = Get-Content D:\ezyplatform-sandbox\admin-token.txt
curl.exe -s -H "Authorization: Bearer $token" http://127.0.0.1:19090/api/v1/admins/me
# 200 = valid; 401 = expired/revoked — repeat the manual step
```

For Python automation, the login-form session also works (see §6), but bearer
tokens are the correct pattern for anything scripted, and the only pattern for
web-user lane testing. **Do not use the superadmin token for integration design
verification when testing RBAC** — create a limited-role admin (see open question
on role granularity).

### EzyLogin token management (when ezylogin is installed)

EzyLogin adds first-class token management: multiple named tokens per admin with
type/status fields (`PUT /api/v1/admin-access-tokens/{id}`), plus auto-renewal
(`PUT /api/v1/admins/{username}/allow-auto-renewal-access-token`). Prefer a named,
scoped token over the raw superadmin token for repeatable verification.

---

## 3. Inspecting the database schema

### Direct MySQL queries

The mysql container exposes the database to internal docker network only. Query
via `docker compose exec`:

```powershell
cd D:\ezyplatform-sandbox
# list tables (note the quoting pattern — PowerShell needs the SQL piped in)
echo "SHOW TABLES;" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>$null'

# describe a table
echo "DESCRIBE ezypayment_payment_plans;" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" 2>$null'

# extract a full entity model for a plugin's tables
echo "SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_DEFAULT FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='ezyplatform' AND TABLE_NAME LIKE 'ezypayment%' ORDER BY TABLE_NAME, ORDINAL_POSITION;" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>$null'

# foreign keys / relationships
echo "SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA='ezyplatform' AND REFERENCED_TABLE_NAME IS NOT NULL AND TABLE_NAME LIKE 'ezypayment%';" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>$null'
```

**Known quoting pitfall on Windows PowerShell:** `-e "SQL"` with inline quotes
breaks. Pipe the SQL via stdin (`echo "SQL" | docker compose exec -T mysql bash
-lc 'mysql ... -N'`) as shown. `-N` strips column headers for machine parsing;
drop it for human-readable output. `-t` gives ASCII tables for evidence snippets.

### `/graphql/api/v1/sql-scripts` — migration SQL from active modules

```powershell
curl.exe -s -H "Authorization: Bearer $token" http://127.0.0.1:19090/graphql/api/v1/sql-scripts
```

**Path verified 2026-11-30:** the `/graphql/`-prefixed form returns `text/plain` SQL
(~681 KB); the unprefixed `/api/v1/sql-scripts` returns the HTML error page (HTTP 200 trap).

Returns concatenated migration SQL declared by all active modules — the canonical
schema-discovery mechanism. Compare against `information_schema` to distinguish
"declared" from "actually applied" (migrations run once by filename; check
`ezy_run_script_histories`):

```powershell
echo "SELECT module_name, script_name, created_at FROM ezy_run_script_histories WHERE module_name LIKE '%payment%';" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>$null'
```

---

## 4. Exercising APIs and capturing evidence

### Admin lane (port 19090)

**Plugin admin APIs mount at `/<plugin>/api/v1/...`, NOT `/api/v1/...`** — this is
the single most common probe failure (the unprefixed form returns the HTML error
page with HTTP 200, a silent trap). Only core platform APIs live at the root
`/api/v1/`. Authenticate with the bearer token. Probe
systematically — the plugin deep-dive template requires testing the endpoints
that matter to the verification questions, not all of them:

```powershell
$headers = @{ Authorization = "Bearer $token" }
# list payment plans — note the /ezypayment/ mount prefix
curl.exe -s -H "Authorization: Bearer $token" "http://127.0.0.1:19090/ezypayment/api/v1/payment-plans?size=5"
# create a payment plan. CORRECTED 2026-11-30 (execution-validated): the real
# AdminSavePaymentPlanRequest schema is itemType/itemId/planType/categoryName/
# subscriptionType/paymentProductId/periodUnit/periodValue/autoRenew/status — there is
# NO name/price/currency field on a plan (price lives on the linked ecommerce product,
# and itemType must be the literal table name 'ecommerce_products' for a product plan):
curl.exe -s -X POST -H "Authorization: Bearer $token" -H "Content-Type: application/json" -d '{"itemType":"ecommerce_products","itemId":1,"planType":"default","categoryName":"saas","subscriptionType":"RECURRING","paymentProductId":1,"periodUnit":"MONTH","periodValue":1,"autoRenew":"YES","status":"PUBLISHED"}' http://127.0.0.1:19090/ezypayment/api/v1/payment-plans/add
```

### Web lane (port 18080)

Web APIs serve end users, authenticated by web-user session or token. For
verification you usually need a registered web user — use `--browser-auth` during
install, then register via the fixture page or API:

```powershell
# register a web user (ezylogin)
curl.exe -s -X POST -H "Content-Type: application/json" -d '{"displayName":"Test User","email":"user@test.local","username":"testuser","password":"Test!Pass123"}' http://127.0.0.1:18080/ezylogin/api/v1/register
# login -> response carries accessToken fields for subsequent calls
curl.exe -s -X POST -H "Content-Type: application/json" -d '{"username":"testuser","password":"Test!Pass123"}' http://127.0.0.1:18080/ezylogin/api/v1/login
```

### Evidence capture rules

For every behavior claim, capture:
- the exact request (method, URL, relevant payload — **redact tokens/passwords**);
- the HTTP status;
- the response body (trimmed to the decision-relevant part);
- for state changes: the before/after DB rows or a follow-up GET proving the effect.

Save bulky evidence (long JSON, full table dumps) under `docs/plugins/evidence/`
as `<plugin>-<topic>.txt` if it exceeds a few lines, and reference it inline.
Never paste access tokens, password hashes, or secrets into evidence files —
redact as `<redacted>`.

---

## 5. Artifact inspection as supplement

When behavior is ambiguous — typically: an endpoint exists but nothing in the UI
triggers it, or a flow's intended trigger is unclear — open the jar. Marketplace
artifacts are already analyzed in `docs/plugins/*.md` (class inventories), but the
jars themselves live only inside the container:

```powershell
cd D:\ezyplatform-sandbox
# locate plugin jars inside the container
docker compose exec -T ezyplatform bash -lc "ls web/plugins/ezypayment/lib/ 2>/dev/null | head"
# copy a jar out for inspection (to a scratch dir, never committed)
docker compose cp ezyplatform:/app/ezyplatform/web/plugins/ezypayment/lib/ezypayment-web-plugin-0.2.5.jar $env:TEMP\ezp-web.jar
# list classes
jar tf $env:TEMP\ezp-web.jar 2>$null | Select-String "WebApiEzyPaymentSePay"
# decompile with javap for bytecode-level logic
javap -c -p -classpath $env:TEMP\ezp-web.jar org.youngmonkeys.ezypayment.web.controller.WebApiEzyPaymentSePayController
```

Windows note: `jar`/`javap` require a JDK on PATH; alternatively copy the jar into
the container's own JDK-less filesystem is useless — run javap locally or use a
Python class-file parser. The containers themselves ship a JRE (no javap).

**Reading bytecode:** look for string constants (`ldc` referencing event names,
URLs, setting keys), method calls (`invokevirtual`/`invokestatic` showing which
services get called), and annotation metadata (`javap -v` exposes annotations with
their values — the source of route and permission truth).

---

## 6. Admin session automation (alternative to token)

Some admin endpoints are UI-form-oriented. Python with the login form works for
those — pattern from `scripts/ezy-plugin.py`:

```python
import http.cookiejar, urllib.parse, urllib.request

def open_admin_session(admin_url, username, password):
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    body = urllib.parse.urlencode({"username": username, "password": password}).encode()
    req = urllib.request.Request(admin_url.rstrip("/") + "/login", data=body, method="POST")
    opener.open(req, timeout=30)
    return opener
```

Use for form posts and UI endpoints that don't consume bearer tokens. Prefer
bearer tokens wherever they work.

---

## 7. The evidence format — every deep-dive uses one mold

Each `docs/plugins/<name>.md` deep-dive rewrite follows this structure:

```markdown
# <plugin>

**Marketplace version on core 1.6.1:** x.y.z · **Verification date:** YYYY-MM-DD
**Verification environment:** sandbox compose project, core 1.6.1, ezyarticle 1.5.8
(+ dependency list actually installed)

## Feature inventory
What it does / does not do. Each feature: ✅ dev-verified (evidence) ·
🫙 artifact-only (class/jar evidence, not run) · ❌ confirmed absent ·
❓ unknown → open-questions.md

## Entity model
Tables (from information_schema on the sandbox, not from the jar's DDL),
columns, relationships. Note declared-vs-applied gaps via ezy_run_script_histories.

## Integration surfaces
Admin APIs / web APIs / webhooks / events consumed+published / settings keys.
Each endpoint: method, path, auth requirement as observed (401/403/200 evidence).

## Composable behaviors
Dependencies on other plugins, events it fires that others can consume,
beans/services other plugins could reuse.

## Known gaps + open questions
Anything unverifiable → registered in docs/open-questions.md with an ID.

## Evidence log
Date-stamped list of the concrete verification actions performed, with key outputs.
```

Feature-status markers keep the honesty discipline: artifact evidence is
explicitly distinguished from runtime evidence, and absence of evidence is never
papered over.

---

## 8. Feeding results back

- **Verified** items: write into the deep-dive with evidence; if the item came
  from [open-questions.md](open-questions.md), mark it answered there (don't
  delete — the trail matters).
- **Unverifiable** items: register in open-questions.md with the cheapest
  verification path and what hinges on it. Never guess.
- **Contradictions with existing docs**: update the existing doc and note the
  correction in the deep-dive. Integration-surfaces.md and infrastructure-vietnam.md
  carry known-unverified claims that verification will confirm or overturn.
