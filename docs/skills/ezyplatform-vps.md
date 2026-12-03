# ezyplatform-vps (skill)

A **marketplace AI skill** — the maintainer's production tooling for operating an EzyPlatform website
that lives on the user's own VPS, driven entirely over SSH from the user's (weak) computer, for a
non-technical vibe coder. Content/theme/plugin operations only; custom Java is explicitly out of scope.

- **Skill library:** id `1676`, slug `lam-website-ezyplatform-truc-tiep-tren-vps`, author Young
  Monkeys, free (`forSale:false`), published/updated 2025-12-01 (epoch ms 1796133688000). SHA-256
  pinned in `upstream.lock.json`: `e79c70cbfaf063ba3eb7d8cc6e655151b7a30c59a64332ca3325f473ba600bbc`.
- **Vendored copy:** `skills/upstream/ezyplatform-vps/` — `SKILL.md` (25,429 bytes),
  `references/{content,interview,ssh-access}.md`, `scripts/{vps.py 27,437 / ezyvps_remote.py 96,087 /
  browser.js 10,880}`. **Byte-safety verified 2026-12-04:** all 7 files UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — vendored files re-read; the helper's API surface re-extracted and
  cross-checked against the live sandbox route enumeration (admin `127.0.0.1:19090`, core 1.6.1).

---

## IMPORTANT — read the existing analysis first

This skill is **already deeply analyzed** in
[`../remote-development-maintainer-skill.md`](../remote-development-maintainer-skill.md), written
2026-12-02 when the skill zip was first downloaded and validated against the corpus's independent
real-VPS (homedell) remote-development work. That document is the authoritative deep-dive for:

- the SSH-control + loopback-REST architecture (§2) and why the admin lane needs neither public
  exposure nor TLS in the SSH-mediated model (§3.1 — the corpus's key correction);
- the EzyLogin CLI-login vs `/api/v1/login` auth trade-off (§3.2);
- signed-module tamper-detection (§3.3), direct-SQL-as-last-resort (§3.4), backup discipline (§3.5);
- the compile-side being the corpus's unique contribution (§5.4).

**This document does not duplicate that analysis.** It exists for three narrower purposes: (1) to
confirm the *vendored* copy matches what was analyzed (version drift check), (2) to verify the
helper's admin-API surface against the *live route enumeration* — evidence the original analysis did
not capture because it read the scripts without a sandbox cross-check, and (3) to register what
remains unverifiable.

---

## 1. Vendored copy vs analyzed zip — no drift in the checked surface

The original analysis examined a zip downloaded 2026-12-02; the vendored copy is SHA-pinned in
`upstream.lock.json`. **Every load-bearing claim from the original analysis is still present in the
vendored `ezyvps_remote.py`** (verified by direct string search 2026-12-04):

| Original claim | Present in vendored copy? |
|---|---|
| `POST /ezylogin/api/v1/cli/me/token` CLI-login exchange | ✅ yes |
| `admin_base()` talks to `http://127.0.0.1:<port>` (loopback) | ✅ yes (`127.0.0.1` + `admin_base` both present) |
| signed-module refusal: "signed and must never change … tampering" | ✅ yes, verbatim |
| `GET /api/v1/settings/current-server-urls`, `/web-url`, `PUT set-web-urls`, `set-admin-url` | ✅ yes, all four |
| `POST /ezyarticle/api/v1/posts/save-simply` content save | ✅ yes |
| multipart `POST /api/v1/media/add` | ✅ yes |
| `nextPageToken` pagination continuation shape | ✅ yes |
| direct-SQL sensitive-column refusal (`password\|secret\|token`) | ✅ yes, the regex string is present |
| direct `ezy_settings` writes as a backed-up last resort | ✅ yes |

The vendored helper is 96,087 bytes / 2,292 lines — consistent with the "93.8 KB VPS-side helper" the
original analysis cites (minor size delta is zip-compression vs raw byte counting, not content drift).
**Verdict: the vendored copy is the same skill the corpus already validated; the original analysis
stands.**

## 2. The helper's admin-API surface — NOW cross-checked against the live route enumeration

The original analysis read the endpoints off the script but did **not** confirm them against a live
`/management/apis`. That gap is now closed. Every distinct API path extracted from the vendored
`ezyvps_remote.py` is confirmed live-registered on the sandbox (2026-12-04):

| Helper usage | Endpoint | Live on sandbox |
|---|---|---|
| token validation | `GET /api/v1/admins/me` | ✅ registered (returns 200 with a valid bearer token — probe) |
| CLI-login exchange/probe | `POST /ezylogin/api/v1/cli/me/token` | ✅ registered; empty `{}` → **HTTP 403 `{"cliLogin":"notAllowed"}`** (live probe — CLI login is off on the sandbox, exactly the documented signature) |
| content save | `POST /ezyarticle/api/v1/posts/save-simply` | ✅ registered |
| read a page by slug | `GET /ezyarticle/api/v1/post-by-slug/{slug}` | ✅ registered; missing slug → **404 `{"post":"notFound"}`** as JSON (live probe — a real API 404, not the HTML-shell trap) |
| list posts | `GET /ezyarticle/api/v1/posts` | ✅ registered |
| page fragments | `GET /ezyarticle/api/v1/pages/fragments`, `GET …/pages/{pageName}/fragments/{fragmentName}` | ✅ both registered |
| media upload / exists | `POST /api/v1/media/add`, `GET /api/v1/media/{name}/contains` | ✅ both registered; `/contains` probe on a nonexistent name → **200 `{"contains":false}`** — exactly the contract the helper relies on before deciding add-vs-replace |
| plugin install status | `GET /api/v1/projects/{projectName}`, `…/module-types`, `POST …/activate` | ✅ all registered |
| site URLs | `GET /api/v1/settings/web-url` (probe → **200, plain-text body `http://localhost:8080`** — confirms the helper's plain-string parse, not JSON), `GET …/current-server-urls`, `PUT …/set-web-urls`, `PUT …/set-admin-url` | ✅ all registered |
| market info passthrough | `GET /api/v1/released-projects/{projectName}` | ✅ registered (the helper proxies market lookups through the admin; the public marketplace form also answers 200 — verified for `ezyarticle`) |

**This is the decisive new evidence of this document.** The entire admin-API surface the VPS helper
orchestrates is real, live-registered, and — where behaviorally probed — returns the exact shapes the
helper parses. Nothing in the helper is a phantom route. Combined with the original analysis's
real-VPS validation of the SSH/backup/domain machinery, confidence in this skill is high.

### One behavior worth singling out: `web-url` returns plain text, not JSON

`GET /api/v1/settings/web-url` returns the bare string `http://localhost:8080` (no JSON envelope) —
confirmed live. The helper correctly reads it with `.text()` and strips quotes rather than parsing
JSON. A naive integrator who assumed all `/api/v1/` responses are JSON would mis-parse this. The
`ezyplatform-landing-page` skill's `web_url_of()` does the same correct thing. This is a small but
real API-shape fact the corpus had not previously isolated.

## 3. What remains unverified / gaps (honest ceiling)

| Item | Status |
|---|---|
| The SSH automation itself (`vps.py` local orchestrator: key generation, `~/.ssh/config` block append, connection sharing) | 🫙 artifact-only here — validated on a real VPS in the original analysis (homedell); not re-run because the sandbox is local Docker, not an SSH host. No reason to doubt it. |
| `domain-setup` (Nginx + Certbot), `autostart` (systemd), `swap` | 🫙 artifact — require a real root VPS; structurally untestable on the sandbox. The original analysis cites them as first-class; the scripts implement them with dry-run + `--yes` + backup-first discipline. |
| `browser.js` Playwright visible-Chrome verification | 🫙 artifact — client-side tooling, no platform surface to verify against. |
| The `enabled` (HTTP 400) CLI-login branch | ❓ unchanged from the mail-server-check deep-dive — the sandbox has CLI login OFF, so only the 403/404 branches are live-confirmed; the 400-enabled discriminator is structurally implied but not exercised. Same residual unknown, same reason (enabling it is a security change outside a read-only probe). |
| Whether the helper's `content-push` correctly round-trips a multi-language page through `save-simply` with `?i18n_lang` | ✅ **now VERIFIED-DEV** (settled in the landing-page deep-dive 2026-12-04): a `"language":"vi"` save stores a separate translation retrievable via `?i18n_lang=vi` while the default language is untouched, and `DELETE /posts` moves to TRASH rather than hard-deleting — exactly as `references/content.md` documents. The helper's content model matches verified platform behavior. |

## 4. Integration note — updated

The original analysis ended by asking whether the corpus should vendor this skill. **That question is
now answered by fact: it IS vendored** (pinned in `upstream.lock.json`, present in `skills/upstream/`).
The recommendation in `remote-development-maintainer-skill.md` §5 — elevate the SSH-mediated
loopback-helper posture to a first-class primary model in `remote-development.md`, adopt the backup
discipline, document both auth paths, never edit signed module files — remains the correct guidance
and is unchanged by anything found here. The vendored copy being byte-clean (no CRLF/BOM) means it
can run through `bash` on a server without the corpus's documented CRLF trap, provided a Windows
agent does not corrupt it in transfer.

## Evidence log — 2026-12-04

1. Read all 7 vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Re-verified every load-bearing string/endpoint claim from `remote-development-maintainer-skill.md`
   against the vendored `ezyvps_remote.py` — all present, no drift.
3. Extracted the helper's distinct admin-API paths and cross-checked all 13 against the live
   `/management/apis` enumeration (2,609 non-resource routes) — all registered.
4. Live behavioral probes (read-only / empty-POST error elicitation): `POST cli/me/token {}` → 403
   `cliLogin:notAllowed`; `GET media/{x}/contains` → 200 `{"contains":false}`; `GET settings/web-url`
   → 200 plain-text `http://localhost:8080`; `GET post-by-slug/{missing}` → 404 `{"post":"notFound"}`.
5. Confirmed the public `GET /api/v1/released-projects/ezyarticle` answers 200.

No sandbox state mutated.

[Back to the skill catalog](README.md) · [remote-development-maintainer-skill.md](../remote-development-maintainer-skill.md) · [remote-development.md](../remote-development.md)
