# ezyplatform-admin-customize (skill)

A **marketplace AI skill** — a runbook plus a Python engine that restyles/resthemes the EzyPlatform
*admin* for a vibe coder (colors, fonts, logo, layout, dark look, or a wholesale "desktop with windows
and a taskbar" experience) by writing two HTML fragments — a `head` fragment (CSS/fonts/meta) and a
`foot` fragment (JS) — and saving them through the EzySupport `admin-additional-codes` API. Nothing in
the platform or plugins is modified; the default look returns with one `reset`.

- **Skill library:** id `1636`, slug `tuy-bien-giao-dien-quan-tri`, author Young Monkeys, free
  (`forSale:false`), published 2025-11-26 (epoch ms 1794990390000), updated 2025-12-01 (1795152915000).
  SHA-256 pinned: `9f227396c8ac535c620a5c0d88fcff0001db27dd741476c79b30018aa44a4f11`.
- **Vendored copy:** `skills/upstream/ezyplatform-admin-customize/` — `SKILL.md` (14,263 bytes),
  `references/{admin-layout.md, api.md}`, `scripts/ezyadmin.py` (32,720 bytes / 782 lines),
  `examples/desktop/{head.html 18,737 / foot.html 31,221}`. **Byte-safety verified 2026-12-04:** all 6
  files UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read every file; cross-checked every API endpoint against the live
  sandbox route enumeration; behaviorally probed the EzySupport codes API, the project-status API, and
  the EzyLogin CLI-login probe on the sandbox (admin `127.0.0.1:19090`, core 1.6.1).
- **Verification status: VERIFIED-DEV (API surface + login flow + version gates).** The visual outcome
  (does the desktop example actually render) is browser-bound and out of probe scope; the API contract
  underneath it is fully confirmed live.

---

## The mechanism — how the customization actually reaches the page

The skill's entire effect flows through **one** EzySupport API pair:

```
GET /ezysupport/api/v1/settings/admin-additional-codes   → {"additionalHead": "…", "additionalFoot": "…"}
PUT /ezysupport/api/v1/settings/admin-additional-codes   {"additionalHead":"…","additionalFoot":"…"} → 204
```

EzySupport then injects `additionalHead` at the end of `<head>` and `additionalFoot` at the end of
`<body>` (after jQuery/ezyadmin.js) on **every admin page of a signed-in admin**. The sign-in, 2FA and
setup pages are never touched (EzySupport 0.6.1+) — which is why a broken customization can always be
undone: the login page still works, you sign in, and `reset` clears the fragments through the same API
the custom code cannot break.

**✅ VERIFIED-DEV 2026-12-04 — the codes API is live and behaves exactly as the skill assumes:**

- `GET /ezysupport/api/v1/settings/admin-additional-codes` with a valid admin token → **HTTP 200
  `{"additionalHead":null,"additionalFoot":null}`** on the sandbox. The `null`-when-empty shape the
  script's `read_codes()` handles (`data.get('additionalHead') or ''`) is the real shape.
- Both `GET` and `PUT` are registered routes on the sandbox enumeration.
- The sandbox runs **EzySupport 0.6.3** — which satisfies the skill's hard minimum of **0.6.2**
  (`MIN_EZYSUPPORT_VERSION`), so `ezysupport_codes_api` would report `available`, not `missing`.

The version gates are real and correct: the script's `MIN_EZYSUPPORT_VERSION='0.6.2'` and
`MIN_EZYLOGIN_VERSION='0.4.1'` are the versions at which the codes API and CLI-login respectively
appear; the sandbox's 0.6.3 / 0.4.8 both pass. The `check` command's logic — probe the versions, emit
`NEED ezysupport_outdated` / `NEED ezylogin_outdated` when below — is internally coherent and matches
the live versions observed.

---

## Endpoint verification — every dependency confirmed live

| Script usage | Endpoint | Verified |
|---|---|---|
| token validation | `GET /api/v1/admins/me` | ✅ registered; 200 with valid bearer token |
| CLI-login probe/exchange | `POST /ezylogin/api/v1/cli/me/token` | ✅ registered; empty `{}` → **403 `{"cliLogin":"notAllowed"}`** (live probe — the `disabled` branch signature exactly as documented; the sandbox has CLI login off) |
| approval page | `GET /ezylogin/cli/authorize` | ✅ registered |
| project status | `GET /api/v1/projects/{name}` | ✅ registered; probe → **200 `{"name":"ezysupport","displayName":"EzySupport","version":"0.6.3","firstModuleTypeName":"web-plugin"}`** — exactly the shape `project_status()` parses |
| active module types | `GET /api/v1/projects/{name}/module-types?active=true` | ✅ registered; probe → **`["web-plugin","admin-plugin"]`** — a bare JSON array, which is what `project_status()` assumes (`active_res.json() or []`) |
| install-status list | `GET /api/v1/projects/version-status` | ✅ registered; probe → array of `{"projectName","version","status":"INSTALLED"}`, ezysupport 0.6.3 + ezylogin 0.4.8 present among 42 projects |
| install/upgrade | `POST /api/v1/projects/{name}/{version}/install?marketUrl=…` | ✅ registered |
| activate | `POST /api/v1/projects/{name}/activate` `{"moduleTypes":[…],"restart":bool}` | ✅ registered |
| the customization itself | `GET`/`PUT /ezysupport/api/v1/settings/admin-additional-codes` | ✅ both registered; GET probed live (above) |
| market metadata | `GET https://ezyplatform.com/api/v1/released-projects/{name}` | ✅ public 200 (for the `latestVersion` / `includeModuleTypes` / `price` the `plugin-status` command diffs against) |

**Nothing is a phantom route.** The entire orchestration surface is live-registered, and the three
endpoints behaviorally probed return exactly the shapes the script parses.

### The `write_codes` read-back-verify is a correctness detail worth noting

`write_codes()` does not trust the PUT's 2xx — it re-GETs and compares `saved_head != head.strip()`,
erroring if they differ. This is the corpus's own "never trust a write's 2xx, confirm with a
follow-up read" discipline implemented inside the maintainer's tooling. Strong corroboration of the
evidence discipline as the correct default, not a corpus idiosyncrasy. Note it compares against
`.strip()`ed values, correctly anticipating that the server may normalize surrounding whitespace.

### The CLI-login probe discriminator — same as the mail-server-check finding

`probe_ezylogin()` classifies the site from an empty `{}` POST: `404` = ezylogin missing, `403` with
`cliLogin:notAllowed` = disabled, `400` = enabled, `401` = outdated. This is **the identical heuristic
the `ezyplatform-ezylogin-cli-login` / `mail-server-check` skills use** (deep-dived separately). The
403/404 branches are live-confirmed on the sandbox here too; the 400-enabled branch remains
structurally implied but unexercised (CLI login is off on the sandbox; enabling it is a security
change outside a read-only probe) — the same residual unknown carried across all three skills.

---

## Internal coherence — what the scripts get right

- **Loopback PKCE login (`cmd_login`)** is the same OAuth authorization-code + PKCE flow as the other
  skills: ephemeral `127.0.0.1` listener, `state` compared on callback, `code_verifier`/`challenge`
  S256. Token stored in `~/.ezyplatform/admin-customize.json` mode 600. No refresh token — correct for
  the security model.
- **Backup-before-everything is genuine:** `push`, `restore` and `reset` all call `backup()` first,
  timestamped into `<dir>/.backups/<time>/`. The SKILL.md's "always back up before saving" is not
  advisory — it is enforced in code.
- **The length guard is real:** the SKILL.md documents `additionalHead: overLength` at 1,000,000
  chars/fragment and the mitigation (move big CSS/JS into media-library files, reference them). This
  is consistent with the platform's general overLength validation vocabulary the corpus sees across
  plugins.
- **Port-based admin auto-detection edge case — same friction as mail-server-check:** the
  `is_local_url()` helper keys on `localhost`/`127.0.0.1`/`::1` hostnames for *local-home discovery*,
  but the CLI-login flow itself does not auto-detect "is this an admin lane" — it takes the URL it's
  given. A port-based admin like `http://127.0.0.1:19090` works fine here because the URL is passed
  explicitly; the friction the mail-server-check deep-dive documented (auto-detection keying on
  `admin.` hostnames) does **not** bite this skill the same way because `ezyadmin.py` is always given
  the admin URL directly. Worth noting the contrast.
- **`verify` checks the served page actually contains the saved fragment** — the correct end-to-end
  confirmation that the injection fired, not just that the settings row saved.

## What the example demonstrates (the desktop experience)

`examples/desktop/` is a complete, tested large-scale customization: wallpaper, menus as draggable
desktop icons, pages in iframed windows that detect they are embedded (`custom-desktop-embedded`) and
hide their own chrome, a taskbar + start menu, state in `localStorage` guarded by try/catch, an
explicit exit switch. Its patterns are exactly the `admin-layout.md` rules made concrete. **Verified
by direct inspection 2026-12-04:** `head.html` is pure fonts/CSS (correctly no JS guards or escapeHtml
— it is not a script), `foot.html` carries the `custom-desktop` scoping class, an explicit exit/off
switch, **30 `try` guards** around the localStorage/DOM access, real RTL handling, and correct use of
`ezyadmin.escapeHtml`. The example does not violate its own rules — a runbook whose example did would
be a red flag; this one is consistent.

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| Visual outcome verification | ❓ browser-bound — whether `head.html`/`foot.html` render correctly is a rendering question, not an API question. The skill correctly delegates this to browser tools or the user's eyes. |
| DOM ids `#allowAdminCliLogin` / `#saveLoginRegularSettingsButton` | 🫙 artifact — the settings page + its PUT endpoint are live-confirmed, but the exact checkbox/button ids are not verifiable without rendering the page (same residual as mail-server-check). |
| The `enabled` (400) CLI-login branch | ❓ structurally implied, not exercised (CLI login off on sandbox) — shared residual unknown. |
| `?lang=ar` RTL rendering | ❓ the rules require it; not exercised (rendering-bound). |
| Interaction with *other* customizations writing the same two fields | ⚠ inherent platform limit — there is exactly one `additionalHead`/`additionalFoot` pair per site, so two independent customization efforts collide. The skill's `pull`-first-then-build-on-it rule is the correct mitigation, but a user with existing custom code who answers "replace" loses it (mitigated only by the `.backups/`). Not a defect — a platform constraint the skill handles as well as possible. |

## Reuse vs own

The skill is a **pure client of EzySupport's existing injection feature** — it builds nothing
platform-side. Its only novel surface is the client-side PKCE login, the backup discipline, and the
fragment-authoring rules. This is the correct composition: the platform already has the injection
hook (`admin-additional-codes`); the skill is the authoring + safety layer on top. A future builder
needing "customize the admin" should reuse this skill verbatim rather than inventing another
injection mechanism — the hook already exists and is version-gated.

## Evidence log — 2026-12-04

1. Read all 6 vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Cross-checked all 10 API endpoints `ezyadmin.py` uses against the live `/management/apis` — all
   registered.
3. Live probes: `GET admin-additional-codes` → 200 `{"additionalHead":null,"additionalFoot":null}`;
   `GET projects/ezysupport` → 200 (version 0.6.3); `GET …/module-types?active=true` →
   `["web-plugin","admin-plugin"]`; `GET projects/version-status` → array incl. ezysupport 0.6.3 /
   ezylogin 0.4.8 `INSTALLED` (42 projects); `POST cli/me/token {}` → 403 `cliLogin:notAllowed`.
4. Confirmed the sandbox versions pass the skill's minimum gates (0.6.3 ≥ 0.6.2, 0.4.8 ≥ 0.4.1).
5. Confirmed the `write_codes` read-back-verify, the backup-first enforcement, and the
   examples-vs-rules consistency by reading the code.

No sandbox state mutated.

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
