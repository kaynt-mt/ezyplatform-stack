# ezyplatform-mail-server-check (skill)

A **marketplace AI skill** (not a plugin) — a diagnostic runbook plus a Python engine that checks
whether a live EzyPlatform **Mail Server** plugin installation actually works end to end, through the
admin API. This is the first deep-dive in the corpus of a *skill* rather than a runtime plugin. The
subject was chosen because it is **new and not yet vendored** in this repository (skill-library id
`1680`, published 2026-12-02) and because it is the operational verification companion to the
already-deep-dived [`mail-server`](../plugins/mail-server.md) plugin — the highest-leverage new item.

- **Skill library:** id `1680`, slug `kiem-tra-cai-dat-mail-server`, package name
  `ezyplatform-mail-server-check`, author Young Monkeys, free (`forSale:false`), published/updated
  2026-12-02. `https://ezyplatform.com/api/v1/skill-library/skills/1680/package` (zip, 11,222 bytes,
  SHA-256 `850ee9f435e2d3f142a07fb73b889c1dd577eb10da9453441d23f9dc7c405539`).
- **Depends on skill:** `ezyplatform-ezylogin-cli-login` (id `1679`) — analyzed in the same document
  below because 1680 cannot function without it.
- **Verified:** 2026-12-03 on the sandbox compose project (admin `127.0.0.1:19090`, web
  `127.0.0.1:18080`, core 1.6.1, with `mail-server` 0.0.1 + `ezylogin` 0.4.8 installed and active).
- **Method:** downloaded both skill zips from the public skill-library API; read every shipped file
  byte-for-byte; **cross-verified every API endpoint the scripts depend on against the live
  `/management/apis` route enumeration** on the sandbox; live-probed the CLI-login status-detection
  logic (the script's core decision point) and the browser-target pages.
- **Verification status: VERIFIED-DEV (API surface + status logic).** The end-to-end diagnostic
  *outcome* (a real mail landing in Gmail) is NOT reproducible on the sandbox — that requires public
  DNS/MX/ports — but every API assumption the skill makes is confirmed live-registered, and its
  central detection heuristic is confirmed behaviorally correct.

> **Scope honesty:** a skill is a runbook + scripts an *agent* executes, not software the platform
> runs. There is nothing to "install and activate" — verification here means (a) the scripts are
> internally coherent, (b) every platform endpoint they call exists and behaves as the scripts
> assume, and (c) the documented decision logic matches observed behavior. That is what this
> deep-dive establishes. Whether the *advice* is correct sysadmin practice is out of scope.

---

## What these two skills are

| | `ezyplatform-ezylogin-cli-login` (id 1679) | `ezyplatform-mail-server-check` (id 1680) |
|---|---|---|
| **Role** | Foundation: passwordless CLI sign-in to any EzyPlatform admin/web site | Consumer: uses 1679's token to diagnose a Mail Server install |
| **Files** | `SKILL.md` + `scripts/ezylogin.py` + `scripts/enable_cli_browser.js` | `SKILL.md` + `scripts/mail_check.py` |
| **Engine size** | `ezylogin.py` 14,455 bytes / 380 lines; `enable_cli_browser.js` 7,077 bytes | `mail_check.py` 20,911 bytes / 446 lines |
| **Runtime deps** | Python 3 stdlib only (`ezylogin.py`); Node 18+ + `playwright-core` + Chrome/Edge (`enable_cli_browser.js`) | Python 3 stdlib; `openssl` binary for `dkim-verify` |
| **Writes anything?** | Only `~/.ezyplatform/credentials.json` (mode 600) | Read-only except `send-test` (one real mail), the DNS check (can flip a domain `PENDING_VERIFY`→`ACTIVE`), and the external port probe |

The relationship is explicit in `mail_check.py`: it dynamically imports `ezylogin.py` (via
`importlib.util`) and **forces `mod.SITE_MODE = 'admin'`**, then routes every API call through
`ezylogin.py`'s `call()` function so the bearer token is attached. `find_ezylogin()` searches, in
order: `$EZYLOGIN_PY`, a sibling `ezyplatform-ezylogin-cli-login` folder, then
`~/.claude/skills`, `~/.agents/skills`, `~/.codex/skills`, `~/.cursor/skills`, `~/.gemini/skills`.

### Byte-safety of the distributed packages

All five shipped files are clean UTF-8, **no BOM, LF-only line endings** (verified byte-level
2026-12-03): no CRLF anywhere. This matters because the scripts are meant to run through `bash` on a
server — a CRLF-corrupted transfer would break them (the corpus's documented CRLF trap). As
*distributed* they are correct; the risk is only in how a Windows agent re-transfers them.

---

## How `ezylogin.py` works (the foundation) — VERIFIED against live routes

This is a self-contained OAuth-2.0-style **Authorization-Code + PKCE** client with a loopback
redirect, implemented in pure stdlib. It is the same "CLI device flow" the [`ezylogin` plugin
deep-dive](../plugins/ezylogin.md) catalogs at the route level — this skill is the *client* that
actually exercises that flow.

### The login flow (artifact → verified against routes)

1. **PKCE generation:** `verifier = base64url(32 random bytes)`;
   `challenge = base64url(sha256(verifier))`; `state = base64url(16 random bytes)`.
2. **Loopback listener:** binds `http.server.HTTPServer` on `127.0.0.1` port 0 (ephemeral), so
   `redirect_uri = http://127.0.0.1:<ephemeral>/callback`.
3. **Browser approval:** opens `<base>/ezylogin/cli/authorize?client_name=ezylogin-cli&redirect_uri=…&state=…&code_challenge=…&code_challenge_method=S256`.
   - **✅ VERIFIED-DEV 2026-12-03:** `GET /ezylogin/cli/authorize` exists on the live route
     enumeration and returns **302** unauthenticated (redirects to the login page — correct SSO-gate
     behavior). `GET /ezylogin/cli/authorize` + `POST /ezylogin/cli/authorize/approve` are both
     registered routes.
4. **Token exchange:** `POST` the `{code, codeVerifier, redirectUri}` to the exchange path —
   `/ezylogin/api/v1/cli/me/token` for admin, `/ezylogin/api/v1/cli/token` for web.
   - **✅ VERIFIED-DEV 2026-12-03:** `POST /ezylogin/api/v1/cli/me/token` is registered on the admin
     lane (see the behavioral probe below).
5. **Storage:** token saved to `~/.ezyplatform/credentials.json` keyed by base URL, file created
   `os.open(..., 0o600)` then `os.chmod(..., 0o600)`. **No refresh token** — expiry means re-login.

### The status-detection heuristic — the script's core decision logic — VERIFIED behaviorally

`cli_status()` sends an empty `POST {}` to the token endpoint and reads the *error* to classify the
site **without logging in**. This is the most clever and least-obvious part of the skill, and it is
**confirmed correct against the live sandbox**:

| Script branch | Trigger condition | Live sandbox observation 2026-12-03 |
|---|---|---|
| `enabled` | HTTP **400** (missing fields) | not directly reproducible here because CLI login is OFF on the sandbox — but see the discriminator logic below |
| `disabled` | HTTP **403** with `cliLogin` in body | **✅ CONFIRMED:** `POST /ezylogin/api/v1/cli/me/token` → **HTTP 403 `{"cliLogin":"notAllowed"}`** with `Content-Type: application/json`. Exactly the documented signature. |
| `not-installed` | HTTP **404** | **✅ CONFIRMED (on the web path):** `POST /ezylogin/api/v1/cli/token` → **HTTP 404 `{"error":"404"}`** (the web exchange path is not mounted on the admin lane). |
| `not-ezyplatform` / `unreachable` | non-JSON content-type / connection failure | consistent with the catch-all trap the corpus documents |

**Why this matters:** the discriminator relies on the platform returning *distinct* error codes for
"feature off" (403) vs "plugin absent/path absent" (404) vs "feature on but you sent no fields"
(400). The 403/404 pair is verified live; the 400-enabled branch is structurally implied by the
distinguisher but was **not** exercised (the sandbox has CLI login disabled, and enabling it is a
security-posture change outside a read-only probe). Registered as a residual unknown below.

### `token_works` probe and admin detection

- `token_works()` validates a saved token with `GET /api/v1/admins/me` (admin) or
  `/api/v1/me/media/list?limit=1` (web). **✅ VERIFIED-DEV:** `/api/v1/admins/me` returns 200 with a
  valid bearer token on the sandbox.
- **⚠ Operational friction (verified):** admin auto-detection keys on the hostname —
  `host.startswith('admin.')` or `'-admin.' in host` or base endswith `/admin`. A **port-based admin
  like `http://127.0.0.1:19090` or `http://localhost:9090` does NOT auto-detect as admin** (returns
  `is_admin=False`), so direct `ezylogin.py` use against a local/port admin needs the `--admin` flag.
  `mail_check.py` is immune because it forces `SITE_MODE='admin'` programmatically — but a human
  using `ezylogin.py` directly against the sandbox admin would hit this. This is a real, verified
  edge case the SKILL.md does not call out for port-based admins.

### `enable_cli_browser.js` — browser-automation fallback

When CLI login is disabled, this Node script uses `playwright-core` + the installed Chrome/Edge to
open `<base>/ezylogin/settings/regular` in a *visible* window, injects a banner asking the user to
sign in themselves (the AI never sees the password), waits for the `#allowAdminCliLogin` /
`#allowUserCliLogin` checkbox, ticks it, and clicks `#saveLoginRegularSettingsButton`.

- **✅ VERIFIED-DEV:** `GET /ezylogin/settings/regular` exists and returns **200 `text/html`** (the
  real settings form), and the save round-trips through `PUT /ezylogin/api/v1/settings/regular`
  (registered route). The DOM ids the script waits on (`#allowAdminCliLogin`,
  `#saveLoginRegularSettingsButton`) are not verifiable without rendering the page, but the page and
  its API endpoint are confirmed present.
- Security posture is correct: ephemeral temp profile deleted afterward (`fs.rmSync(profile,
  {recursive:true, force:true})`), password never touches the terminal, 10-minute timeout, `--hold`
  for debugging.

---

## How `mail_check.py` works (the diagnostic engine) — endpoints VERIFIED

`mail_check.py` is a subcommand CLI: `overview`, `ports`, `send-test`, `queue`, `inbox`,
`wait-inbox`, `headers`, `dkim-verify`. Every command calls the Mail Server admin API under the
prefix `API = '/mail-server/api/v1'`. **Every single endpoint it depends on is confirmed
live-registered on the sandbox** (extracted from `/management/apis`, 78 mail-server routes present):

| Script usage | Endpoint | Live status 2026-12-03 |
|---|---|---|
| `overview` → domains | `GET /mail-server/api/v1/domains?limit=50` | ✅ registered |
| `overview` → mailboxes | `GET /mail-server/api/v1/mailboxes?limit=100` | ✅ registered |
| `overview` → aliases / lists | `GET …/aliases`, `GET …/mailing-lists` | ✅ registered |
| `overview` → transports | `GET /mail-server/api/v1/transports` | ✅ registered |
| `overview` → my webmail boxes | `GET /mail-server/api/v1/webmail/mailboxes` | ✅ registered |
| `overview`/`queue` → counts | `GET /mail-server/api/v1/outbound-queue/status-counts` | ✅ registered |
| `overview`/`queue` → queue rows | `GET /mail-server/api/v1/outbound-queue?limit=N` | ✅ registered |
| `overview` → **server-side port-25 test** | `POST /mail-server/api/v1/transports/port-25-check` | ✅ registered |
| `overview` → per-domain DNS | `POST /mail-server/api/v1/domains/{id}/dns-check` | ✅ registered |
| `send-test` → synchronous send | `POST /mail-server/api/v1/transports/{id}/test` | ✅ registered |
| `inbox`/`wait-inbox` → list msgs | `GET …/webmail/mailboxes/{mailboxId}/messages?folder=…` | ✅ registered |
| `headers`/`dkim-verify` → raw eml | `GET …/webmail/mailboxes/{mailboxId}/messages/{id}/raw` | ✅ registered |

**This is the decisive verification result.** The two endpoints that were only *artifact*-evidenced
in the original `mail-server` deep-dive — `POST /transports/port-25-check` and
`POST /transports/{id}/test` — are **confirmed live-registered** here. The skill's entire API surface
is real; nothing is a guessed or phantom route. The skill author (Young Monkeys, the platform
creator's team) clearly wrote it against the real plugin.

### The diagnostic logic — what it teaches

Beyond endpoint plumbing, the skill encodes genuine mail-operations expertise:

- **A curated error-hint knowledge base** (`HINTS`): 10 regex→remedy mappings covering Spamhaus
  PBL/block-list, Gmail `NotAuthorizedError` (PTR/reputation), PTR/reverse-DNS requirements, SPF/DKIM/
  DMARC misconfiguration, greylisting (4xx temporary), unknown-recipient (5.1.1), port-25-timeout
  (VPS egress block), and TLS handshake problems. This is the institutional knowledge of "why did my
  mail not arrive" distilled into the script.
- **The FCrDNS check:** for each MX host IP it does `reverse_dns(ip)` then forward-resolves the PTR
  result again and requires the IP to be in the forward set *and* the PTR to match the mail hostname
  — forward-confirmed reverse DNS, the actual Gmail/Microsoft acceptance criterion, not a naive PTR
  presence check.
- **A correct relaxed/relaxed DKIM verifier** (`cmd_dkim_verify`): canonicalizes the body per
  relaxed rules (collapse WSP, strip trailing WSP, ignore trailing empty lines, ensure CRLF),
  recomputes the body hash, reassembles the signed-header list in order, strips the `b=` tag, fetches
  the domain's public key from the admin API (`dkimPublicKey`), and verifies the RSA-SHA256 signature
  via the `openssl` binary. It refuses non-`rsa-sha256`/`relaxed/relaxed` rather than mis-verifying.
- **Honesty about environmental limits:** `print_ports` self-checks whether *this* computer can even
  reach Gmail on port 25 and prints "closed here proves nothing — use `--external-port-check`" when
  the local network blocks 25. The external check posts the server IP to `portchecker.io`.

### What the runbook adds (SKILL.md)

The markdown is the operational procedure: sign in (via 1679) → overview table with a "good / if
not" column → DNS record expectations (MX/SPF/DKIM/DMARC/PTR with exact values) → how to diagnose
closed ports (`ss -ltnp`, `ufw`, the socket-plugin `mail-server-protocol-settings.xml` + the sub-1024
bind-permission trap) → outbound test → DKIM proof → inbound test (`wait-inbox` in background, read
`Authentication-Results`) → a final PASS/FAIL/NOT-TESTED table with per-FAIL owner attribution (user
at DNS provider / VPS provider / server firewall / admin page). It correctly instructs the agent to
*ask before* `send-test` and before the external port probe, and to never print tokens/passwords/mail
content.

---

## Reuse vs own — the composable-behavior analysis

The corpus's highest-value question is "what does this reuse vs rebuild."

- **`ezylogin.py` reuses the platform's existing CLI device flow entirely** — it builds nothing
  platform-side. It is a pure client of routes the `ezylogin` plugin already exposes. Its only novel
  surface is the client-side PKCE/loopback machinery (which any OAuth public client needs).
- **`mail_check.py` reuses the entire Mail Server admin API** — it is a read/orchestration layer with
  zero platform-side footprint. The one thing it *implements itself* rather than delegating is the
  DKIM verification (correctly — there is no server-side "verify my own signature" endpoint, so it
  recomputes client-side from the raw `.eml` + the admin-held public key).
- **The composition insight for a future builder:** these two skills demonstrate the correct pattern
  for *agent-driven operations* against EzyPlatform — a small foundation auth skill (PKCE loopback)
  plus a domain-specific read-only diagnostic that layers on the admin API. This is the template to
  copy for any "verify my X installation" agent workflow (a `ezyplatform-<plugin>-check` family).
  The `find_ezylogin()` sibling-resolution mechanism is the reusable coupling contract.

---

## Portability / dependency friction (VERIFIED on this Windows machine)

These are real, verified-on-this-host frictions a Windows agent hits when running the skill — they
are not in either SKILL.md:

| Dependency | Needed for | Status on this Windows host 2026-12-03 |
|---|---|---|
| `openssl` binary | `mail_check.py dkim-verify` (shells out to `openssl dgst`) | **❌ NOT on PATH** — `dkim-verify` degrades to "signature: not checked (openssl not installed)". Git-Bash bundles an `openssl` (`C:\Program Files\Git\usr\bin\openssl.exe`) but the script uses bare `openssl`, so it must be on PATH. |
| `node` 18+ | `enable_cli_browser.js` | ✅ present (`C:\Program Files\nodejs\node.EXE`) |
| `playwright-core` npm pkg | `enable_cli_browser.js` | not preinstalled — the SKILL.md correctly documents the `npm i playwright-core` step in a temp work folder |
| `python`/`python3` | both `.py` scripts | ⚠ resolve to the **WindowsApps Store stub** (`C:\Users\HP\AppData\Local\Microsoft\WindowsApps\python*.EXE`) on this host — the script's advice "use `python` on Windows if `python3` does not exist" is necessary but not sufficient if only the Store stub is present (it is not a real interpreter). A real Python 3 install is required. |
| Chrome/Edge | `enable_cli_browser.js` | the script's `findChrome()` covers the standard Windows/macOS/Linux paths + `$CHROME_PATH` |

---

## What these skills do NOT do / gaps

| Gap | Status |
|---|---|
| Actually proving a mail reaches a real inbox | ❓ requires public DNS/MX/open port 25 — structurally impossible on the sandbox; the skill targets *live* sites only |
| The `enabled` (HTTP 400) CLI-login branch | ❓ structurally implied by the 403/404 discriminator but not exercised (sandbox has CLI login OFF; enabling it is a security change outside a read-only probe) — registered as an open question |
| DOM ids `#allowAdminCliLogin` / `#saveLoginRegularSettingsButton` | 🫙 artifact — the settings page + its PUT endpoint are confirmed live, but the exact checkbox/button ids are not verifiable without rendering the page in a browser |
| `ezylogin.py` against a port-based admin | ⚠ verified friction — needs `--admin`; auto-detection only keys on `admin.` hostnames |
| Token refresh | ❌ by design absent — no refresh token; expiry forces re-login (documented, correct for the security model) |

---

## Evidence log — 2026-12-03

1. Enumerated the marketplace (`GET /api/v1/market/items?limit=100`, User-Agent header): **65 items,
   zero new plugin names** since the 2026-12-03 re-enumeration — no new installable plugin exists.
2. Enumerated the skill library (`GET /api/v1/skill-library/skills?limit=100`): **11 skills**. Diffed
   against the vendored set (9 pinned in `upstream.lock.json`) → **two NEW non-vendored skills: id
   1679 `ezyplatform-ezylogin-cli-login` and id 1680 `ezyplatform-mail-server-check`**, both published
   2026-12-02 by Young Monkeys, both free.
3. Downloaded both zips byte-safely, extracted, read all 5 files; confirmed UTF-8/no-BOM/LF-only.
4. Cross-verified all 12 mail-server endpoints `mail_check.py` uses against the live
   `/management/apis` enumeration on the sandbox (3,979 total routes, 78 mail-server routes) — **all
   present**. Confirmed the ezylogin CLI exchange/authorize/settings routes present.
5. **Live behavioral probe:** `POST /ezylogin/api/v1/cli/me/token` (empty `{}`) → HTTP 403
   `{"cliLogin":"notAllowed"}`; `POST /ezylogin/api/v1/cli/token` → HTTP 404 — confirming the
   `disabled`/`not-installed` branches of the status heuristic. `/api/v1/admins/me` → 200 with valid
   token. `/ezylogin/cli/authorize` → 302 (SSO gate). `/ezylogin/settings/regular` → 200 HTML.
6. Verified host auto-detection edge case (`127.0.0.1:19090` → not auto-admin) and Windows dependency
   availability (openssl absent, node present, python Store-stub caveat) on this machine.

No sandbox state was mutated — all probes were read-only or empty-POST error elicitations.

[Back to the plugin index](../plugins/README.md) · [Skill catalog](../../skills/README.md)
