# Testing Marketplace packages on EzyPlatform 1.6.1

See the [index of 39 free Marketplace packages](README.md) for JARs, APIs, data, menus, templates, and potential extension points.

On November 28, 2026 (UTC), the [public catalog](https://ezyplatform.com/api/v1/market/items?limit=100&type=plugin) was re-checked against core **1.6.1**: it listed **61** items — 56 plugins, 2 themes, and 3 desktop/CLI applications. Of those, **39 free entries** are tracked in the [installer manifest](../../scripts/plugin-versions.tsv): **38 installable on core 1.6.1** (37 free plugins, including 3 plugin+theme hybrids `consulting`, `freestyle`, `lucky-wheel`, plus 1 standalone free theme `ezyblog`) and **1 blocked on core 1.6.1** (`semi-theme`). The ZIP endpoint with `platformVersion=1.6.1` returned `200 application/zip` for the 38 installable entries and `403` for **18 paid** entries. `meeting` and `ezyblog` were installed and runtime-verified on an isolated core 1.6.1 sandbox; 20 bumped free ZIPs were statically inspected with `javap -v` against the 1.6.1 artifacts; 16 unchanged entries were confirmed to serve the identical version through HTTP 200 HEAD responses on `platformVersion=1.6.1`; and detailed route checks carry forward from the original November 26, 2026 sandbox run on core **1.5.9** (Java 11, MySQL 8.0.46). A 403 is not evidence of incompatibility.

## Reproduce in a sandbox

```sh
./scripts/up.sh
# Create a super admin at http://127.0.0.1:9090/setup-admin; there is no default password.
python3 scripts/install-plugins.py --theme freestyle
```

The script only runs against the stack's pinned core on the loopback-bound Compose port. It discovers the host bindings through Compose and inherits `COMPOSE_PROJECT_NAME`, so sandbox port overrides need no script arguments. It uses `cli.sh "install <name>"` with the [current tested version list](../../scripts/plugin-versions.tsv), checks the Marketplace version before downloading, and stops if the installed version differs from the manifest. The CLI's `install` command has no version selector. The script reads `dependencies=` from `module.properties`, activates **only module types that are actually present** in dependency order, checks the `.runtime` cache, and restarts Admin and Web. Do not use `activate all`: in the sandbox it created theme and socket cache entries for `ezyaccount` even though the package had neither module. When switching themes, the script clears the cache flag for any theme that no longer has a module; the CLI does not accept deactivation for such entries. Without `--theme`, the script preserves the active theme. Try `consulting` or `lucky-wheel`, or switch back to `welcome`. `semi-theme` is in the script's `BLOCKED_PLUGINS` list on core 1.6.1 and the script refuses to install it.

For a custom plugin, do not install every tested project. Pass the direct Marketplace dependencies declared by its modules, for example `python3 scripts/install-plugins.py --only ezylogin` or `--only ezylogin,ezysupport`. The script installs the transitive closure and activates it in dependency order, so the EzyLogin example also handles EzyMail. Declare only direct dependencies in the custom plugin's `module.properties`; the platform itself resolves transitive dependencies during activation.

For browser signup/login smoke tests, use `python3 scripts/install-plugins.py --only ezylogin --theme freestyle --browser-auth`. EzyLogin provides JSON APIs and page fragments but no `GET /login` or `GET /register` browser controllers. `--browser-auth` is a local-only QA fixture: it seeds Freestyle-rendered EzyArticle pages at `/login` and `/register`, disables email activation in the sandbox database, restarts once, and fails unless both rendered forms and `activationRequired: false` are verified. Product authentication UI belongs in the product theme, not in this fixture.

If the CLI download fails, install the exact version from the Admin Modules page and rerun the script. Alternatively, use `--admin-cookie-jar /path/to/local-cookie.txt` with the Netscape cookie file for a **sandbox** Admin session so the script uses the signature-verified Marketplace endpoint `POST /api/v1/projects/<name>/<version>/install`. Keep the cookie file outside the repository and use only a local account. The Admin route installed `ezyrag` and `ezyblockchain` successfully (`204`) after the CLI raised `NoSuchFileException` for the `.zip.downloading` file. Retrying the CLI succeeded for `ezymail` after a similar failure. Do not use Upload Project as a workaround because that route does not verify Marketplace signatures.

Compose starts only Admin and Web by default. To test Socket, enable it in Admin and run `docker compose exec -T ezyplatform bash cli.sh 'start socket'`. If Socket does not start after a Compose restart, inspect `socket/.runtime/ezyfox_server_instance.pid` in the container: `socket/start-service.sh` only checks the PID file. Remove a stale PID file only after confirming that the process no longer exists. Do not rely on “Start socket server successfully” alone; check the internal port and startup logs.

## Installable packages and HTTP tests

Module key: **A** = admin-plugin, **W** = web-plugin, **S** = socket-plugin, **G** = socket-app, **T** = theme. Admin URLs were called with a local authenticated session. HTTP 200 responses containing “Not Found” or “Server error” pages did not count as passing. Web and API URLs below use Freestyle unless noted. These are local functional smoke tests, not full feature or production compatibility certification.

**Evidence honesty on core 1.6.1.** Each row states its evidence class:

- **Runtime-verified on 1.6.1** — installed and exercised on an isolated core 1.6.1 QA sandbox on November 28, 2026: `meeting`, `ezyblog`, and `ezyarticle`; additionally `ecommerce`, `ezyaccount`, `ezychat`, `ezylogin`, and `ezymail` installed and activated cleanly on isolated core 1.6.1 as part of `meeting`'s dependency closure with zero startup errors, while their detailed route checks carry forward from the 1.5.9 run.
- **Statically inspected on 1.6.1** — 20 bumped ZIPs (`consulting 0.1.7`, `ecommerce 1.5.9`, `ezyai 0.2.0`, `ezyarticle 1.5.8`, `ezyblockchain 0.0.4`, `ezychat 0.3.9`, `ezydefence 0.1.6`, `ezydelivery 0.7.8`, `ezygame 0.1.0`, `ezyiot 0.0.4`, `ezylogin 0.4.8`, `ezymail 0.3.4`, `ezymarketing 0.3.8`, `ezyoa 0.4.3`, `ezyrag 0.0.7`, `ezyrating 0.4.6`, `ezysupport 0.6.3`, `freestyle 0.3.0`, `game-master-server 0.0.8`, `sites 0.0.4`) were downloaded on `platformVersion=1.6.1` and inspected with `javap -v`; their detailed route checks carry forward from the 1.5.9 run except where the row states 1.6.1 runtime evidence. Notable changes: `ezygame 0.1.0` adds the `socket-plugin` lane and expands its schema to 51 tables; `sites 0.0.4` adds a headless `web-plugin` lane; `game-master-server 0.0.8` reorganizes its packages and adds a `sites` dependency.
- **Unchanged on 1.6.1** — 16 entries (`accounting`, `data-backup`, `ezyaccount`, `ezycrm`, `ezyocr`, `ezypayment`, `ezyseo`, `ezyvector`, `graphql`, `logs-monitor`, `lucky-wheel`, `markdown`, `omnichannel`, `postgresql`, `socket-monitor`, `wordpress`) returned HTTP 200 HEAD on `platformVersion=1.6.1` serving the identical version, so the 1.5.9 route checks carry forward unchanged.

Arithmetic check: of the 38 installable entries, 16 are unchanged on 1.6.1 and 22 are new or bumped (`meeting` and `ezyblog` are new to the manifest; the other 20 are the bumped ZIPs above). The 39th manifest entry, `semi-theme`, is blocked on 1.6.1.

| Package | Release | Modules | Installation | Checks and limitations |
|---|---|---|---|---|
| accounting | 0.3.8 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/accounting/overview` and `/accounting/accounts` → 200. No entries posted or vouchers exported. |
| consulting | 0.1.7 | A, W, T | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/consulting/customers` → user list; Web `/api/v1/documents` → 200; the Consulting theme rendered `/services` and `/documents`. |
| data-backup | 0.0.9 | A | Passed (1.5.9; unchanged on 1.6.1) | Admin `/data-backup/backup-clients` → 200. Automatic backup failed because the app container lacked the MySQL/MariaDB CLI; restore was not tested. |
| ecommerce | 1.6.0 | A, W, S | Passed; activated cleanly on 1.6.1; **re-verified 2026-12-10** | Admin `/ecommerce/orders` and `/ecommerce/products` → 200 (re-probed 2026-12-10 on the 1.6.1 sandbox), 98 `ecommerce_*` tables present, 141 migration scripts recorded in `ezy_run_script_histories`, zero ecommerce errors in `admin-server.log` (only the known unrelated `data-backup` WARN). Freestyle does not provide the Web `/products` page. No real order or payment placed. |
| ezyaccount | 0.2.4 | A, W | Passed; activated cleanly on 1.6.1 | Admin `/ezyaccount/settings` → 200; unauthenticated Web `/ezyaccount/api/v1/account` → 401 (1.5.9 checks). |
| ezyai | 0.2.0 | A, W, S | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyai/ai-chat-services` and Web `/ezyai/skill-library` → 200. No AI provider called. |
| ezyarticle | 1.5.8 | A, W, S | **Runtime-verified on 1.6.1** | On the isolated 1.6.1 sandbox, a post created through `POST /ezyarticle/api/v1/posts/add` was published and rendered on Web over HTTP 200, including `/posts/qa-smoke-ezyblog-post` under the `ezyblog` theme, with zero Thymeleaf 3.1.7 errors. Bundled in the core stack. |
| ezyblockchain | 0.0.4 | A, W | Passed via Admin (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyblockchain/control-panel` and Web `/ezyblockchain/api/v1/chains/current` → 200. Admin logs warned that a migration tried to drop a nonexistent index. No wallet connected or transaction executed. |
| ezyblog | 0.1.1 | T | **Runtime-verified on 1.6.1** | Installed via `--only ezyblog` (leaving `welcome` active), activated with `--theme ezyblog`: `/` and `/posts/qa-smoke-ezyblog-post` → 200 with the expected title and body, zero Thymeleaf errors; `--theme welcome` restored the default theme cleanly. Theme-only package; no Admin or Web plugin lane. |
| ezychat | 0.3.9 | A, W, S, G | Passed; activated cleanly on 1.6.1 | Admin `/ezychat/channels` → 200; unauthenticated Web channels API → 401 (1.5.9 checks). `/ezychat/widget` without an embed key returned an error page with status 200; logs showed `NullPointerException` while reading the chat profile. |
| ezycrm | 0.6.3 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/ezycrm/customers` and `/ezycrm/user-groups` → 200. No notifications sent or customer data imported. |
| ezydefence | 0.1.6 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezydefence/blacklist` and `/ezydefence/whitelist` → 200. No policy changed. |
| ezydelivery | 0.7.8 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezydelivery/scan-delivery-order-codes` → 200. Freestyle does not provide `/track-shipment`. No carrier called. |
| ezygame | 0.1.0 | A, W, S | Passed (1.5.9 vs 0.0.8; ZIP inspected on 1.6.1) | Admin `/ezygame/metrics` → 200. Version 0.1.0 adds the `socket-plugin` lane and expands the schema to 51 tables covering characters, guilds, items, market listings, and rooms; the 1.5.9 run tested 0.0.8 without the Socket lane. |
| ezyiot | 0.0.4 | A, W, S | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyiot/devices` → 200. No physical device tested. |
| ezylogin | 0.4.8 | A, W | Passed; activated cleanly on 1.6.1 | Admin `/ezylogin/settings/regular` → 200. Browser fixture `/register` and `/login` created and signed in a unique user with `Access token status: ACTIVATED` (1.5.9 checks). No external OAuth or SSO connected. |
| ezymail | 0.3.4 | A, W | Passed on retry; activated cleanly on 1.6.1 | Admin `/ezymail/templates` and `/ezymail/sent-mails` → 200 (1.5.9 checks). No real email sent. |
| ezymarketing | 0.3.8 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezymarketing/advertisements` and Web `/ezymarketing/api/v1/advertisements` → 200. |
| ezyoa | 0.4.3 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyoa/oa-services` and `/ezyoa/templates` → 200. No Official Account integrated. |
| ezyocr | 0.0.3 | A | Passed (1.5.9; unchanged on 1.6.1) | Admin `/ezyocr/ocr-business-scripts` → 200. No external OCR configured. |
| ezypayment | 0.2.5 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/ezypayment/payment-services` and Web `/api/v1/payment-plans` → 200. No payment gateway called. |
| ezyrag | 0.0.7 | A, W, S | Passed via Admin (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyrag/settings` → 200. Depends on `ezyai`; no embedding or LLM provider called. |
| ezyrating | 0.4.6 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezyrating/dashboard` and Web `/ezyrating/user-ratings` → 200. |
| ezyseo | 0.1.2 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/ezyseo/sitemaps`, Web `/robots.txt`, and `/api/v1/sitemaps` → 200. |
| ezysupport | 0.6.3 | A, W | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/ezysupport/contact-us` and Web `/contact-us` and `/faq` → 200. No outbound request sent. |
| ezyvector | 0.0.5 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/ezyvector/vector-collections` → 200. No dataset loaded or vector queries measured. |
| freestyle | 0.3.0 | A, T | Passed (1.5.9; ZIP inspected on 1.6.1) | Admin `/freestyle/settings` → 200. The theme rendered an EzyArticle post on Web. |
| game-master-server | 0.0.8 | A, W, S | Passed (1.5.9 vs 0.0.7; ZIP inspected on 1.6.1) | Admin `/game-master-server/game-master-server` → 200; unauthenticated Web instances API → 401. No game instance run. Version 0.0.8 reorganizes the module around game servers and instances and adds a `sites` dependency in the admin lane, so the exact 1.5.9 paths may differ. |
| graphql | 0.3.1 | A, W, S | Passed (1.5.9; unchanged on 1.6.1) | Admin `/graphql/system-endpoints` → 200. `/rest/swagger` and the tested schema URLs returned “Not found” pages on Freestyle. No GraphQL query run. |
| logs-monitor | 0.0.5 | A, W, S | Passed (1.5.9; unchanged on 1.6.1) | Admin `/logs-monitor/console` and `/logs-monitor/log-folder` → 200. |
| lucky-wheel | 0.0.1 | A, W, T, S, G | Passed (1.5.9; unchanged on 1.6.1) | Admin `/lucky-wheel/settings` → 200. Lucky Wheel theme sent `/` to `/index.html` (200). `/api/v1/lucky-wheel` → JSON 200, but `/lucky-wheel` displayed “Not found.” Prize-bearing spins were not tested. |
| markdown | 0.2.6 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/markdown/` displayed the Markdown page (200). |
| meeting | 0.0.1 | A, W | **Runtime-verified on 1.6.1** | Installed via `--only meeting` with its full transitive closure; all 8 `meeting_*` MySQL tables created; authenticated Admin `/meeting/meetings`, `/meeting/meeting-rooms`, `/meeting/create-meeting`, `/meeting/meeting-providers`, `/meeting/settings` → 200; unauthenticated Web `/meeting/m/testroom` → 401 (auth-gated); zero startup/Thymeleaf errors. LiveKit/Jitsi not connected; joining a room as an end user not exercised. |
| omnichannel | 0.0.4 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/omnichannel/social-networks` → 200. No external channel connected. |
| postgresql | 0.0.1 | A | Passed (1.5.9; unchanged on 1.6.1) | Admin `/postgresql/dashboard` → 200 on the MySQL stack. No datasource changed or actual PostgreSQL instance tested. |
| semi-theme | 1.0.2/1.0.1 | A | **Blocked on 1.6.1** | `scripts/install-plugins.py` refuses to install it (`BLOCKED_PLUGINS`): the `1.0.2` ZIP ships 5 Thymeleaf 3.1.7 incompatible `th:attr="onclick=\|...\|"` expressions in `semi-theme/admin/plugins/semi-theme/resources/templates/modules/list.html` (lines 62, 65, 69, 97, 101). On 1.5.9, Admin `/semi-theme/` → 200. ZIP `1.0.2` declares `version=1.0.1` in `module.properties`. This is an Admin module, not a Web theme. |
| sites | 0.0.4 | A, W | Passed (1.5.9 vs 0.0.3; ZIP inspected on 1.6.1) | Admin `/sites/servers` and `/sites/settings` → 200. No new site or host created. Version 0.0.4 adds a headless `web-plugin` lane (29 classes, no HTTP endpoints). |
| socket-monitor | 0.0.3 | S | Bundled (1.5.9; unchanged on 1.6.1) | The entry loader registered `AdminLoginController` at Socket startup; there is no separate Web page. |
| wordpress | 0.1.4 | A, W | Passed (1.5.9; unchanged on 1.6.1) | Admin `/wordpress/migration` → 200. No WordPress data imported. |

**Theme checks (1.5.9 run):** Welcome did not render article content at the URL (“Not found”). With Freestyle, `GET http://127.0.0.1:8080/posts/plugin-smoke-fixture` → 200, title `Plugin Smoke Fixture`, body `Sandbox plugin smoke test`. We switched to Consulting, then Lucky Wheel, then back to Freestyle. Multiple themes were not active at the same time. On 1.6.1 the `ezyblog` standalone theme was verified separately as described in its row above.

**Socket checks (1.5.9 run):** After the final restart, the Java process listened on internal TCP ports 3005 and 2208. Logs showed registration of all socket plugins in the 1.5.9 manifest and both Socket apps (EzyChat and Lucky Wheel). On core 1.6.1 the `ezygame` manifest entry now also carries a `socket-plugin` lane. Client-level protocol checks and end-to-end messaging were not tested on either core.

## Packages blocked by Marketplace permissions

Each entry below returned HTTP 403 for the unauthenticated ZIP request targeting core 1.6.1. None were purchased, installed, or activated, and compatibility with this core remains unverified. The versions and modules are from the catalog, not verified against ZIP contents; 7 entries were bumped since the 1.5.9 check (`elearning 0.8.6`, `ezysmashers 0.2.4`, `fashion 0.4.0`, `publishing 0.2.8`, `stackask 0.3.1`, `story 0.0.8`, `tournament 0.0.8`).

| Plugin | Listed version | Listed modules | Result |
|---|---|---|---|
| ai-skill-marketplace | 0.0.4 | A, W, T | Not installed (403) |
| code | 1.0.3 | A | Not installed (403) |
| community | 0.0.3 | A, W, T | Not installed (403) |
| dropship | 0.0.5 | A, W, T | Not installed (403) |
| elearning | 0.8.6 | A, W, T | Not installed (403) |
| enhancement | 1.0.1 | A | Not installed (403) |
| ezysmashers | 0.2.4 | A, W, S, G, T | Not installed (403) |
| ezytank | 0.1.6 | A, W, S, G, T | Not installed (403) |
| fashion | 0.4.0 | A, W, T | Not installed (403) |
| logistics | 0.3.9 | A, W, T | Not installed (403) |
| official-shipping | 0.0.8 | A, W, T | Not installed (403) |
| publishing | 0.2.8 | A, W, T | Not installed (403) |
| retail | 0.0.3 | A, W, T | Not installed (403) |
| stackask | 0.3.1 | A, W, T | Not installed (403) |
| story | 0.0.8 | A, W, T | Not installed (403) |
| tournament | 0.0.8 | A, W, T | Not installed (403) |
| viettel-post-sandbox | 0.0.6 | A, W | Not installed (403) |
| zalo-sandbox | 0.1.2 | A, W | Not installed (403) |

## Pin drift — the recurring issue-48 failure mode

The installer can only download the marketplace **latest** release, so the moment the marketplace publishes a newer version of a pinned plugin, `scripts/plugin-versions.tsv` is no longer installable: `check_release` fails with `marketplace release changed`. This first bit on 2026-11-30 (ecommerce 1.5.9 → 1.6.0, tracked in [#48](https://github.com/kaynt-mt/ezyplatform-stack/issues/48)), and the same drift recurs because the marketplace keeps moving.

**2026-12-10 re-scan** (`scripts/scan-pin-drift.py`, HEAD-only probes against `platformVersion=1.6.3`; read-only, nothing installed): of the 39 manifest entries, **4 pins drifted behind the marketplace latest** —

| Plugin | Pin | Marketplace latest |
|---|---|---|
| ezyarticle | 1.5.8 | **1.5.9** |
| ecommerce | 1.6.0 | **1.6.2** |
| ezypayment | 0.2.5 | **0.2.6** |
| accounting | 0.3.8 | **0.3.9** |

The remaining 35 entries serve the pinned version as latest; `semi-theme` is blocked. These four form the commerce core dependency chain (`ezyarticle` is a root node; `ezypayment`/`accounting` depend on `ecommerce`), so they should be re-tested and bumped **together** — bumping only some of them leaves the others uninstallable. None of the newer ZIPs have been tested yet; the pinned versions remain the tested ones. Run `python3 scripts/scan-pin-drift.py` to re-check drift at any time; the improved `check_release` error message now prints this same how-to-proceed guidance when a pin drifts.

**How to proceed when a pin drifts** (the procedure the improved error message prints):

1. Re-test the newer ZIP per this report on the sandbox.
2. If it passes, bump the pin in `scripts/plugin-versions.tsv` and update the version notes in `docs/plugins/<name>.md` and `docs/plugins/README.md`.
3. If it fails, keep the pin and record the regression in the deep-dive and [open-questions.md](../open-questions.md).

## Dependency order notes

- `ezyarticle` and `ecommerce` are the two root nodes. Activate `ecommerce` before `accounting`, then `ezydelivery`, which also needs `ezyarticle`. `graphql` needs both `ezyarticle` and `ecommerce`.
- `ezyarticle` → `ezymail` → `ezysupport`, `ezylogin`, and (with `ecommerce`) `ezycrm` and `ezyrating`. `ezymarketing` also needs EzySupport. `omnichannel` needs Ecommerce, EzyArticle, EzyRating, and EzySupport. Activating EzyLogin before EzyMail fails validation with HTTP 403 and `projectMissingDependencies: ezymail`; this is the platform's transitive dependency check, not a reason to add EzyMail to a custom plugin that only uses EzyLogin.
- `ezyarticle` → `ezychat`; `graphql` + `ezychat` → `ezyai` → `ezyrag`. `ezyoa` needs EzyArticle, EzySupport, and EzyChat. `consulting` needs CRM, OA, Account, Login, Support, Article, and Ecommerce.
- `meeting` needs `ecommerce` + `ezychat` in its Admin lane and `ezyaccount` + `ezychat` + `ezylogin` in its Web lane; the transitive closure also includes `ezyarticle` and `ezymail`, so `python3 scripts/install-plugins.py --only meeting` installs and activates seven packages in dependency order.
- `ezyblog` is a theme-only package depending on `ezyarticle`; it has no Admin or Web plugin lane to activate.
- `game-master-server` 0.0.8 declares a `sites` dependency in its Admin lane; install or activate `sites` first.
- On the first bulk activation, Admin and Web started in parallel. The logs showed missing tables (`ecommerce_product_categories`, `ecommerce_shops`, `ecommerce_product_currencies`, `ezydefence_white_uri_ips`, and `ezygame_metrics`) and some Web requests failed. After Admin and Web were fully up, retrying the test post route returned the expected content. The sandbox did not meet a clean-log criterion: Admin still logged EzyBlockchain SQL warnings and periodic Data Backup failures. Assess the logs for each startup; HTTP 200 does not prove that migrations or backups succeeded.

## General lessons for plugin development

1. Use each Admin, Web, or Socket lane as needed. Keep business data and permissions separate from system permissions, and authorize access per resource even after authentication.
2. Test both fresh-install and upgrade migrations before confirming that Web is stable. Review each boot's logs rather than checking HTTP 200 alone.
3. Test the UI with the active theme. The default Welcome theme did not render the EzyArticle post, while Freestyle and EzyBlog rendered the same class of fixture.
4. Keep SMTP, OAuth, AI, payments, meetings media, and backups out of smoke tests; test integrations with a suitable adapter, mock, or sandbox.
