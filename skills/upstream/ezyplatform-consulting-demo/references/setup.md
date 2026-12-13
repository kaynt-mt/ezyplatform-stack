# Setup: where the demo runs

## Ask the consultant (one message, with a recommendation)

1. **Where should the demo run?**
   - **A prepared VPS (recommended).** The client can open the link on their own phone, the level 3 demo can be sent as a link, and nothing heavy runs on the consultant's laptop. Use the `ezyplatform-vps` skill (`fetch-skills vps`).
   - **An existing demo server of the consulting team.** Ask for the admin and web addresses.
   - **The consultant's computer.** Only for a dry run or when there is no internet; the client cannot open the links. Use `ezyplatform-install` (`fetch-skills install`), preferably `--docker` on free ports (`--admin-port 19090 --web-port 18080 --name <client>`) so it never touches another EzyPlatform on the machine. A fresh install has no plugin at all: run `local-bootstrap --dir <RESULT_DIR>`, then log in and install the base plugins.
2. **One demo site per client, or a shared one?** Recommend one site per client: data never mixes, and the site can be kept or deleted after the deal. A shared site must be restored to a clean baseline before each client (`vps.py backup --label baseline --full` once, `restore` before the next client).
3. **Client name, language of the client, industry** (for the preset and sample data).
4. **Domain** for the demo (`<client>.demo.<consulting-domain>`), if the team has one. Otherwise use the VPS IP and ports.

## Prepare a VPS (ezyplatform-vps)

Follow the `ezyplatform-vps` SKILL.md:

1. `connect`.
2. `probe`. If it says `NEED ezyplatform_missing`, install EzyPlatform with `install-platform`.
3. `ezylogin-bootstrap` when EzyLogin is missing, then `enable-cli-login`. Turning on EzyLogin CLI login is what lets the AI do everything afterwards without asking.
4. `site-url`, then `domain-setup` when there is a domain.
5. `autostart enable`, and `swap enable` on small VPSes. A demo site that is down in the morning is the worst outcome.
6. Run `backup --label baseline` right after the base plugins are in.

Then come back here: `init <client> --admin-url ... --web-url ...` and `check`.

## NEED codes of `check`

| NEED | What to do |
|---|---|
| `client` | `init <client> --admin-url ...` |
| `admin_down` | VPS: `vps.py service start all`. Local: start it with `ezyplatform-install`. Or fix the address with `init --admin-url`. |
| `ezylogin_missing` | VPS: `vps.py ezylogin-bootstrap --yes`. Install made by `ezyplatform-install` on this computer (native or Docker): `local-bootstrap --dir <RESULT_DIR>` (installs EzyLogin, enables CLI login, restarts). Otherwise `install ezylogin` cannot run without a token, so install EzyLogin in **Modules → Market**, activate admin-plugin + web-plugin, restart. |
| `cli_login_disabled` | VPS: `vps.py enable-cli-login`. Local/Docker install: `local-bootstrap --dir <RESULT_DIR>`. Otherwise use the ezylogin skill's `enable_cli_browser.js`, or tick **Allow admins to sign in from the command line (CLI)** in `<admin>/ezylogin/settings/regular`. |
| `login` | `python3 -I <ezylogin>/scripts/ezylogin.py login --base-url <admin> --admin`. The consultant approves in the browser with a **super admin**. The token is saved in `~/.ezyplatform/credentials.json` and this tool reads it. |
| `plugin_permission`, `content_permission` | The approving account lacks rights: log in again with a super admin. |
| `ezyarticle_missing` | `install ezyarticle`. Page apps need it. |

## Base plugins (every demo site, one batch)

`install ezyarticle ezylogin ezymail ezysupport freestyle`, then the industry preset from `capability-catalog.md`. Install in one call so there is only one restart. `freestyle` is a theme: activating it changes the look of the whole demo site, which is fine on a fresh demo site.

After the restart:

- Set the site name and logo, if the consultant has the client's logo. Otherwise use a neutral one.
- Set the languages.
- Create 2-3 admin accounts with different roles for role demos (manager, staff), only if the client wants to see permissions.
- Take a VPS backup (`backup --label ready-<client>`).

## Sample data

Sample data must look like the client's business: their product kinds, departments, document types, cities. It must stay obviously fake: no real names of their customers, no real phone numbers or emails (use `example.com`). Seed through the plugin admin APIs:

1. `api-scan` the plugin's jars to find the "add" endpoints and their bodies.
2. `call POST <path> --json-file seed/x.json`.

Keep the seed files in `consulting/<client>/notes/seed/` so the data can be loaded again.

Getting plugin jars for `api-scan`:

- **VPS:** `vps.py jars --module <m>`, then `vps.py get <home>/admin/plugins/<m>/lib/<jar> <local>`. Or decompile there with `vps.py decompile`.
- **Local or Docker install of `ezyplatform-install`:** `local-jars <m> --dir <RESULT_DIR> --out notes/jars`, then `api-scan notes/jars/<m>/admin-plugin` (or `web-plugin`). Any other local EzyPlatform: `<EZYPLATFORM_HOME>/admin/plugins/<m>/lib` and `<EZYPLATFORM_HOME>/web/plugins/<m>/lib`.

Admin plugin APIs are called on the admin URL **with the module prefix**: the admin serves every controller of an admin plugin under `/<module-name>` (`/api/v1/faqs` in `ezysupport` is `/ezysupport/api/v1/faqs`). `api-scan` adds it when the path shows the module (`.../admin/plugins/<m>/...`, `.../<m>/admin-plugin`, `<m>-admin-plugin-x.jar`); otherwise pass `--admin-module <m>`. Web plugin APIs have no prefix and are called on the web URL, from page apps (`credentials: same-origin`).
