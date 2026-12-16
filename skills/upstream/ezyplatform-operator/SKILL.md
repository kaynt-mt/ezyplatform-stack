---
name: ezyplatform-operator
description: Operate a live EzyPlatform site for its administrator - any admin feature of the platform or of its installed plugins (users, roles, admins, posts, products, orders, settings, modules, media, mail, data...) - through the site's own admin/web API with an EzyLogin CLI token, discovering what the site has (platform version, installed plugins/themes, features -> URIs, the admin's permissions); when the API alone does not explain the business, download the same platform and plugin versions locally (not started), get their source code from the market or decompile the jars, and index controllers/request bodies/tables to understand the rules before acting; SSH only as a last resort with explicit consent. Also finds reusable plugins and AI skills on the ezyplatform.com market and suggests packaging repeated operations as skills. Use when an admin asks to "vận hành ezyplatform", "thao tác trên trang admin", "làm giúp tôi trên hệ thống ezyplatform", "quản trị site ezyplatform bằng AI", "tìm hiểu nghiệp vụ plugin", or any operation on a live EzyPlatform site that no more specific ezy* skill covers.
---

# Operate an EzyPlatform site

Script: `python3 -I ${CLAUDE_SKILL_DIR}/scripts/ezyops.py <command>` (written `$OPS` below; other agents: replace `${CLAUDE_SKILL_DIR}` with this folder). It needs the EzyLogin CLI skill (`ezyplatform-ezylogin-cli-login`, "Đăng nhập EzyPlatform bằng EzyLogin CLI" in the market skill library) installed next to this one (or `EZYLOGIN_PY=<path to ezylogin.py>`); API calls and login go through it: `python3 -I <skills>/ezyplatform-ezylogin-cli-login/scripts/ezylogin.py ...` (written `$EZ`). Follow that skill for the first login (it also checks that the site has EzyLogin with CLI login enabled). Per-site data is kept in `~/.ezyplatform/ops/<host>/` (`EZYOPS_HOME` to change); the market is `https://ezyplatform.com` (`EZY_MARKET_URL`).

Work in this order and stop at the first level that is enough:

1. **API through EzyLogin CLI** (default, nothing installed on the server, the admin's own rights).
2. **Read the code locally** when the API does not explain the business: same versions downloaded, not started.
3. **SSH** only when 1 and 2 cannot do it (server files, logs, service restart, broken login) and the user explicitly agrees.

Before building anything custom, check the market (step 0 of each task): a plugin or an AI skill may already do it.

## 0. Reuse first

- `$OPS skill-search "<keywords>"`: AI skills in the market skill library (`https://ezyplatform.com/skill-library/<slug>`). If one fits, read it and follow it (or tell the user to install it) instead of re-discovering the workflow.
- `$OPS market-search "<keywords>" [--module-type admin-plugin|web-plugin|theme|socket-plugin|socket-app]`: plugins/themes. When the request is a missing feature (not an operation), suggest installing a plugin rather than scripting around the platform; installing is the user's decision (admin **Modules** page or `POST /api/v1/projects/{name}/{version}/install?marketUrl=`).
- Also use the specialised ezy* skills when installed (site pages/fragments, media, i18n, mail, marketplace...): this skill is the general fallback.

## 1. Operate through the API

1. **Sites**: ask for the admin URL (usually `https://admin.<domain>`, sometimes `<name>-admin.<domain>`; pass `--admin` when the host has no admin marker) and the web URL if web data is involved.
2. **Login**: `$EZ whoami --base-url <admin>`; if not logged in, explain the EzyLogin CLI login (browser approval, token = the admin's own rights, stored in `~/.ezyplatform/credentials.json`) and run `$EZ login --base-url <admin>` only after the user agrees. Never ask for or print passwords, 2FA codes or tokens.
3. **Discover**: `$OPS discover --base-url <admin>` prints the admin, roles, super-admin flag, platform version, every admin/web/socket module (project, version, active, available update) and the feature names, and saves everything to `~/.ezyplatform/ops/<host>/site.json`. Run it once per session (again after installs/upgrades).
4. **Find the endpoint**: `$OPS features --base-url <admin> --grep <word>` lists `feature -> METHOD uri` from the site itself (`/api/v1/admin/features`, or your own permissions when that needs `admin_management`), flagged `[NOT ALLOWED for you]` when your roles lack it. Admin plugin URIs carry the plugin name prefix (`/ezyarticle/api/v1/posts`); without it the admin answers its HTML page with HTTP 200. Common core endpoints: see [references/core-api.md](references/core-api.md).
5. **Know the body**: copy the shape from a `GET` of an existing object; if the request class, validation or side effects are still unclear, go to level 2 before writing.
6. **Act** with `$EZ call METHOD PATH [--json ... | --json-file f.json] --base-url <admin>` following the rules below, then read the object back to verify.

### Rules for writes (live data)

- Read first (`GET`), reuse existing data, never create duplicates.
- Before any create/update/delete/install/restart: state method, path, body and the visible effect (emails sent, payments, stock, published content, who loses access), and wait for the user's approval unless they already asked for that exact change. Bulk changes: show the count and a sample, run one item first, then the rest.
- Save the current state before overwriting or deleting: `GET` it into `~/.ezyplatform/ops/<host>/backups/<date>-<what>.json`, so it can be restored with the matching `PUT`/`POST`.
- Append each write to `~/.ezyplatform/ops/<host>/journal.md` (time, method, path, summary, result) - never tokens, passwords or personal data beyond ids.
- Prefer the platform's own actions (activate/archive, roles, settings API) over direct database edits; never touch the database through the API's SQL export endpoints for writes.
- Errors: `401` log in again (`$EZ login --force`); `403` the admin lacks that feature (name it, the fix is a role change by a super admin) or `{"cliLogin":"notAllowed"}` = CLI login disabled on the site (stop, tell the user); `400` with a map like `{"email":"duplicated"}` = validation: fix the field, do not retry blindly; `404` wrong id/prefix; HTML with `200` = missing plugin prefix.

## 2. Understand the business from the code

Use it when: the request body/validation is unknown, the operation has side effects to predict, a setting name or background job is involved, the feature is not exposed in the API, or the user asks how something works.

1. If the user has the project's source code locally, use it. Otherwise:
2. `$OPS local-setup --base-url <admin>` downloads into `~/.ezyplatform/ops/<host>/local/` the platform version the site runs and every project the site has installed at the same versions: the **source code** first (needs a market login: `$EZ login --base-url https://ezyplatform.com`; available when the author uploaded it and the user may download the project), else the release bundle (paid projects only if the user bought them). `--projects name[@version],...` for a subset, `--skip-platform`, `--dir`. It does not start anything: no Java process, no database. Projects that fail (paid, unlisted, custom) are reported: ask the site owner for the bundle or the code.
3. `$OPS decompile <local dir>` turns the platform jars (`ezyplatform-*.jar`) and each plugin's own jars into Java sources with CFR (downloaded once to `~/.ezyplatform/tools/`, needs `java`); `-sources.jar` files are unzipped instead. Third-party libraries are skipped (`--include <regex>` to add jars).
4. `$OPS index <dir>` writes `api-index.md`: every API and page (method, URI with the admin plugin prefix, `@EzyFeature`, handler, `@RequestBody` class, file:line) and every table -> entity. `grep -i <word> api-index.md`, then read the chain described in [references/reading-code.md](references/reading-code.md).
5. Write down what you learned that the code does not say plainly (required fields, side effects, ordering) in `~/.ezyplatform/ops/<host>/notes.md`; it is the raw material for a skill.

Start the local copy only if behaviour must really be observed and the user agrees: use a separate local database, never the production one, and stop it afterwards. Decompiled or downloaded code is for understanding the user's own installation: do not publish it, paste large parts of it to third parties, or put it into skills.

## 3. SSH (last resort)

Only for what the API cannot do (server logs, files under the EzyPlatform home, service restart when the admin is down, disk/memory checks) and only after the user explicitly agrees for that session. Follow [references/ssh.md](references/ssh.md): read-only by default, show each changing command first, back up before editing, never read secrets aloud.

## 4. Turn repeated operations into skills

After a multi-step operation succeeded and is likely to be repeated (monthly report, onboarding a customer, bulk price update, moderating content...), suggest packaging it as a skill, in one short proposal (name, what it would do, inputs). When the user agrees:

- Check `$OPS skill-search` again to extend an existing skill rather than duplicate it.
- One folder with `SKILL.md` (frontmatter `name`, `description` with the phrases a user would say) describing: sites/roles it needs, discovery checks (`$OPS discover`, required plugins and versions), the exact endpoints and bodies, the approval and backup points, verification; plus small scripts for the mechanical parts. It depends on the EzyLogin CLI skill and may call `ezyops.py` instead of copying them.
- Keep it generic: no tokens, passwords, emails, customer names, internal hosts, personal paths or decompiled code; site URLs become parameters.
- Publish: on `https://ezyplatform.com/account/ai-skill-library` (any market account; reviewed before it is public), or with the `publish-ezyplatform-ai-skill` skill for market operators. Keep private skills local when they encode one company's process.
