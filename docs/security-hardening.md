# Security hardening guide — application layer

> **Track B — evidence / mechanism / gap** *(mixed — primary B)*. Primarily execution-verified security findings about what the application actually does (at-rest credentials, lockout, CORS, headers). Those findings directly inform the Track A how-to-harden task — read before exposing any instance. See the [docs index](README.md#the-two-research-tracks).

This guide covers the **application-level** security posture of a running EzyPlatform
instance — the things [SECURITY.md](../SECURITY.md) (network edge: admin-domain protection,
port exposure, first-admin urgency, backups) does **not** cover. Every finding here was
**execution-verified against a live instance (2026-12-01)**, not read from documentation.

Read this together with SECURITY.md: that file covers the network perimeter; this one covers
what the application itself does once traffic reaches it.

> **How to read the severity labels:** each item is marked with its *practical* severity
> after adversarial review — including whether modern browsers/defaults already mitigate it.
> Do not treat every item as equally urgent.

---

## 1. At-rest credential storage — the most important findings

These two are the genuinely damning findings, and both are **platform-level** — you cannot
fully fix them as an operator, only reduce exposure.

### 1a. The ezylogin JWT private key is stored unencrypted in the database — CRITICAL

`ezy_settings.ezylogin_jwt_private_key` holds the RSA private key as **base64-encoded PKCS#8
DER, with no encryption** (`data_type=PASSWORD` is a cosmetic label only — the value is the
raw key, merely base64-encoded). Verified: the base64 decodes to a valid PKCS#8 RSA-2048 key
that loads directly (`load_der_private_key(..., password=None)` succeeds) and can sign JWTs
with no decryption step.

**Consequence:** anyone with read access to the database — SQL injection, a leaked backup, a
rogue read replica, or the `/graphql/api/v1/sql-scripts` console reachable with any admin
token — can extract the signing key and **forge valid JWTs for any user**.

**Operational mitigations (partial only):**
- Treat database backups as sensitive as the key itself — encrypt them at rest, restrict access.
- Restrict who can reach the admin panel and the sql-scripts console (see SECURITY.md admin-domain protection).
- Rotate the JWT key if you ever suspect DB exposure (ezylogin has JWT key rotation endpoints —
  different mechanism from the immutable platform key).
- **Platform fix needed upstream:** encrypt this key at rest — **but NOT with the platform key as
  naively suggested. Verified amplification (2026-12-01 verification-pass):** `platform-key.txt`
  sits at mode **644 (world-readable) inside the same container filesystem**, and the host-control
  command injection (§7) can read it directly (`wc`/`cat` through the injected shell). Since the app
  also runs as **root in-container**, encryption-at-rest keyed by a co-located root-readable key is
  **theater against this exact threat** — the same RCE that motivates the encryption defeats it.
  The correct upstream fix is **key isolation**: an env-injected key or external KMS/secret store
  that never touches the container filesystem, so a container compromise does not yield the
  encryption key. Do not treat "encrypt with the platform key" as a fix.

### 1b. Access tokens are stored in cleartext-equivalent form — HIGH

`ezy_user_access_tokens.token` / `ezy_admin_access_tokens.token` store the exact bearer token
verbatim (128-char lowercase hex). Verified: a freshly issued token matches the DB row
byte-for-byte, and it is **not** a hash (sha256/sha512/md5 of the token do not match). These are
high-entropy random values (good — not predictable), but they are not hashed at rest.

**Consequence:** database read access = immediate impersonation of every active session, no
cracking needed.

**Operational mitigations:** same as 1a (protect the DB + backups); short token TTLs limit the
window (`admin_token_expired_in_day`, `user_token_expired_in_day` — default 1 day).
**Platform fix needed upstream:** store a hash (e.g. SHA-256) of the token, not the token itself.

---

## 2. Brute-force / login lockout — present but disabled by default

The login response schema carries `loginFailures` / `maxLoginFailures` / `loginBlockDuration`,
and the account meta rows (`login_failures`, `login_blocked_util`) exist — but by default
`maxLoginFailures` stays `0` and the counter never increments. Verified: 11+ consecutive wrong
passwords produce identical `401` responses with no lockout, no backoff, no CAPTCHA, and a correct
password immediately succeeds afterward.

**Consequence:** unlimited online password guessing against the admin (and web) login, rate-limited
only by network.

**Operational mitigations:**
- The strongest available control is **not exposing the admin login to the internet at all**
  (SECURITY.md: Cloudflare Access / IP allowlist / VPN / BasicAuth). This is the recommended posture.
- Rate-limit at the reverse proxy (Traefik/nginx) as a compensating control.
- **Platform gap:** there is no documented setting to enable the built-in lockout
  (`maxLoginFailures`). Track as an open question; if a setting is found upstream, enabling it is
  a high-value hardening step.

---

## 3. CORS — misconfigured, but understand the real exploitability

Both lanes **reflect any `Origin` verbatim** into `Access-Control-Allow-Origin` — including
`null` — **and** send `Access-Control-Allow-Credentials: true`, and preflight explicitly allows
the `authorization` header. Verified live: `Origin: https://attacker.tld` →
`ACAO: https://attacker.tld` + `ACAC: true`; `Origin: null` → `ACAO: null` + `ACAC: true`.

**This is objectively wrong and should never ship.** However, the practical exploitability is
nuanced (this is where naive assessments overstate it):

- The credentialed-CORS attack requires the victim's browser to actually **send** the credential
  cross-site. The session cookies are set **without a `SameSite` attribute**, and modern
  Chrome/Edge/Firefox default absent-SameSite cookies to **`Lax`** — which means they are **not**
  attached to cross-site XHR/fetch. For the dominant modern-browser victim population, the
  cookie-based attack is largely neutralized **by browser defaults, not by the platform**.
- **However:** API tokens here are typically held in `localStorage` / JS and sent as
  `Authorization: Bearer` headers — and the preflight **explicitly allows the `authorization`
  header cross-origin**. If any client flow lets an attacker-influenced origin read or supply
  tokens, the reflection + credentials combination is dangerous. The `null`-origin reflection is
  a genuine defect regardless (enables sandboxed-iframe / data: URL attacks).

**Operational mitigation:** terminate TLS at a reverse proxy you control and **override the CORS
headers there** — strip the reflected `Access-Control-Allow-Origin` and only allow your real
origins. Do not rely on the platform's defaults. **Platform fix needed upstream:** strict origin
allowlist, never reflect `null`, and never combine reflected origins with `Allow-Credentials: true`.

---

## 4. HTTP TRACE enabled — compliance item, not an exploitable surface

`TRACE /` returns `200 message/http` and reflects request headers back verbatim on both lanes.
**But** browsers have blocked `TRACE` from XHR/fetch since ~2010, and the Java/Flash plugins that
once enabled cross-site tracing are dead — there is no modern-browser exploit path.

**Verdict:** disable it at the reverse proxy as a hygiene/compliance item (every scanner flags it),
but do not treat it as a live vulnerability. Most reverse proxies can simply not forward TRACE.

---

## 5. Missing security headers — cheap, real, fix at the proxy

No `X-Frame-Options`, `X-Content-Type-Options`, `Strict-Transport-Security`,
`Content-Security-Policy`, or `Referrer-Policy` are emitted on either lane. This matters most for
the **admin panel** (no clickjacking protection, no CSP defense-in-depth for a token-handling UI).

**Operational mitigation — add at the reverse proxy (example nginx/Traefik):**
```
X-Frame-Options: DENY            # or frame-ancestors in CSP for the admin panel
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Strict-Transport-Security: max-age=31536000   # only once HTTPS is permanent
Content-Security-Policy: <scoped to the app's real needs — start with report-only>
```

## 6. Server version disclosure — minor

Every response carries `Server: Jetty(9.4.58.v20250814)` — exact version + build date, which aids
targeted CVE lookup. Low severity on its own. Can be suppressed at the reverse proxy
(`proxy_hide_header` / server tokens off) or upstream.

---

## 7. The ezysupport host-control surface — CRITICAL authenticated command injection

This is the most severe finding in this guide. The ezysupport plugin exposes host-control endpoints
(nginx/certbot/crontab) on the admin lane, and adversarial testing confirmed a **command injection
that yields remote command execution as root**.

### 7a. Command injection in `certbot/{domain}/ssl` — CRITICAL

`POST /ezysupport/api/v1/certbot/{domain}/ssl` concatenates the `{domain}` path parameter
**unsanitized** into a shell command executed via `bash -lc`. Verified live with proof-of-execution
payloads (not mere reflection):
- arithmetic expansion `$((1337*3))` → `4011` in the response (only a real shell evaluates this)
- multi-command injection `x; echo A123; echo B456` → both injected commands execute, output on
  separate lines
- `x; echo WHOAMI-$(whoami)-PWD-$(pwd)` → `WHOAMI-root-PWD-/app/ezyplatform` — **injected commands
  run as root**, non-blind, with stdout/stderr reflected in the HTTP response

Bytecode confirms the root cause: `'certbot --nginx -d '+domain+' -m '+email+' ...'` built by raw
string concatenation, executed with `ProcessBuilder("bash","-lc",...)`, validated only for blankness —
no shell escaping anywhere. A **second injection vector** exists via the certbot contact-email setting
(`PUT /settings/certbot` accepts any string with no format validation; it is concatenated unescaped
into the same shell command).

**Precise reachability — read this before panicking:** the injection is reachable only by a caller
who **already holds a host-control-granted credential** (superadmin, or the `devops` role, or any
custom role assigned that URI). It is NOT unauthenticated exposure. What it does is **amplify** a
scoped operational capability ("manage certs") into **unrestricted root shell** — a genuine privilege
escalation. In the sandbox the impact is masked only because the container lacks the
`certbot`/`nginx`/`systemctl` binaries; on a real host deployment these commands execute as root.

**Platform fix needed upstream:** validate/escape the domain (and email) — never interpolate into a
shell command. As an operator, you cannot fix this; you can only refuse to grant host-control.

### 7b. The `devops` role is an immutable, un-scopable second root — HIGH

Host-control is gated by a single built-in `devops` role that is a `specialAdmin` — it **implicitly
bypasses per-feature enforcement for all ~123 features** (verified live: a devops-only token reached
`admin_management`/`user_management` endpoints not in the devops feature map). Critically:
- The role is **immutable and undeletable**: `DELETE /api/v1/admin/role-names/devops` →
  `403 {"deleteUnmodifiableRoles":"forbidden"}`; feature-stripping → `403 {"saveUnmodifiableRoles":"forbidden"}`
  even for superadmin.
- **There is no granular host-control feature** — unlike ordinary features (faq/contact/template
  management), no `nginx_management`/`certbot_management` feature exists. You cannot grant
  "manage nginx but not certbot" or "host-control but not platform admin."

**Consequence:** least-privilege host-control is **architecturally impossible**. Any devops-role
credential is root-equivalent (via the injection in 7a). **Operational guidance: never assign the
devops role operationally**; if host ops are genuinely required, treat that credential as a root
credential and protect it accordingly (and prefer doing host ops outside the platform entirely).

**Compounding gap (verification-pass 2026-12-01):** even if you could revoke a host-control grant,
**route deactivation does not take effect until a platform restart** — routes stay live (200) after
deactivation. So there is no immediate way to revoke already-granted access; the blast radius of a
granted credential persists until restart. See instance-lifecycle.md §1.

### 7c. No password reconfirmation on host-control mutations — HIGH

The ezysupport host-control mutation endpoints execute with a **bearer token alone — no password
reconfirmation** — unlike the core DevOps controller which validates `isCorrectPassword`. Verified:
`POST /ezysupport/api/v1/nginx/install`, `/certbot/install`, `/nginx/reload` with an **empty body**
still trigger shell execution (`bash: ... command not found` proves the shell ran). So a stolen or
leaked devops token is immediately usable with no second factor.

### 7d. Reconnaissance assist — the route inventory leaks the surface

`GET /management/apis` (any admin token) returns the full route inventory including every
host-control endpoint — useful for defenders, but it also means any admin-level token holder can
enumerate the exact attack surface. The web lane additionally exposes its own `/management/*`
telemetry (cpu/memory/threads/apis) to any valid admin token — a lesser information-disclosure
surface. The host-control API itself is **admin-lane only** (the web lane returns soft-404) — it is
not directly internet-exposed unless you expose the admin lane.

---

## 7d. The shared script engine is unsandboxed Rhino — CRITICAL code-execution surface

Artifact-verified 2026-12-01 (full analysis in the open-questions registry, rows 8/19/22): every
user-influenced script in the platform is evaluated by **Mozilla Rhino** (`rhino-1.7.15.1`) through
core `org.youngmonkeys.ezyplatform.util.JavascriptExecutors` / `service.JavascriptService`, using
`Context.enter()` → `initStandardObjects()` → `evaluateString`.

**There is no sandboxing whatsoever.** Across the entire core SDK there are zero references to
`ClassShutter`, `initSafeStandardObjects`, `SecurityController`, `WrapFactory`, or any
optimization/instruction/timeout/memory limit — even though Rhino ships these mechanisms. The full
unsafe `initStandardObjects()` exposes Rhino LiveConnect top-level objects (`Packages`, `java`,
`javax`, `org`, `com`, …), so **`java.lang.Runtime` and arbitrary Java reflection are reachable from
any script that reaches the engine**. There is no timeout, memory cap, or instruction limit.

**Amplifier — the `getBean` bridge:** `JavascriptService` registers a JS global (`GetBeanFunction`)
that calls `EzyBeanContext.getBean(name)` — **a script can pull any application-context bean by
name**, turning script execution into full server-side control with application-context access.

**Who feeds user-influenced scripts into it:**
- **Accounting pricing formulas** — literal JS like `if (weightInKg < 10) { 23000; }` evaluated
  directly by `AFormulaService`/`AFormulaValidator`.
- **ezymarketing** — segment `fetch_participants_script` and workflow-step `handler_script` are
  stored scripts executed through the same engine.
- **graphql** — `JavascriptGraphQLDataFetcher`/`JavascriptEventHandler` execute scripts **stored as
  ezyarticle posts** (loaded via `GraphQLPostRepository`), so anyone who can write a script-post
  drives execution.

**Consequence:** any actor who can author a pricing formula, a marketing script, or a graphql
script-post can execute arbitrary Java on the server with full application-context access — this is
a remote-code-execution surface comparable in severity to the host-control injection (7a), reachable
through *content/operational* authoring surfaces rather than host-control. The reachability depends
on which roles can write those artifacts — but the engine itself provides **zero isolation** as a
second line of defense.

**Operational mitigations (partial only):**
- Treat write-access to accounting formulas, ezymarketing scripts/segments/workflows, and graphql
  script-posts as **code-execution-equivalent** — grant it only to fully trusted operators.
- Do not expose any of these authoring surfaces to less-trusted admins, and never to end users.
- **Platform fix needed upstream:** sandbox Rhino (`ClassShutter`/`initSafeStandardObjects`/a
  `WrapFactory`/instruction+timeout caps) or migrate to an isolated engine, and remove or tightly
  constrain the `getBean` bridge. Until then the only real defense is strict control of who can
  author scripts.

---

## 8. What is already correct — do not "fix" these

Verified correct on a default deployment:

- Passwords hashed with **BCrypt** (cost 10) at rest.
- `/setup-admin` **closes** (redirects) once the first admin exists — but still create the first
  admin immediately (SECURITY.md).
- Core/plugin data APIs correctly return `401` to anonymous callers. (Note the HTML-error-trap:
  some endpoints return `200` + the SPA HTML shell instead of a clean `401` — a correctness wart,
  not a data leak.)
- Socket ports and MySQL are **not** host-published (internal-only). Keep it that way (SECURITY.md).
- OIDC discovery/JWKS being publicly readable is **by design** — they expose only public keys.
  (But note: the OIDC *issuer* is derived from the `web_url` setting, so on a real deployment you
  must set `web_url` to the real public HTTPS origin or the issuer will be wrong — see
  environment-sync.md.)

---

## Summary table

| # | Finding | Severity | Type | Where to fix |
|---|---|---|---|---|
| 7a | certbot host-control command injection → root | **CRITICAL** | platform defect | upstream; mitigate by never granting host-control |
| 7b | devops role immutable un-scopable second root | HIGH | platform design | upstream; mitigate by never assigning devops |
| 7c | no password reconfirmation on host-control | HIGH | platform defect | upstream; protect devops tokens as root-equivalent |
| 7d | unsandboxed Rhino script engine + `getBean` bridge → arbitrary Java via formulas/marketing/graphql scripts | **CRITICAL** | platform defect | upstream (sandbox Rhino); mitigate by treating script-authoring as code-execution-equivalent |
| 1a | JWT private key unencrypted at rest | CRITICAL | platform defect | upstream; mitigate via DB/backup protection |
| 1b | Access tokens cleartext at rest | HIGH | platform defect | upstream; mitigate via DB/backup protection + short TTL |
| 2 | No brute-force lockout (default off) | HIGH | platform gap | upstream; mitigate via admin-domain protection + proxy rate-limit |
| 3 | CORS reflect-any-origin + credentials | MEDIUM-HIGH | platform misconfig | reverse-proxy header override (real fix); modern browsers partly mitigate cookies |
| 4 | TRACE enabled | LOW | compliance | reverse proxy |
| 5 | No security headers | MEDIUM | missing hardening | reverse proxy |
| 6 | Jetty version disclosed | LOW | info disclosure | reverse proxy / upstream |

**Bottom line:** the network-edge guidance in SECURITY.md is necessary but not sufficient. The most
severe findings are the two CRITICAL code-execution surfaces: the ezysupport host-control command
injection (7a) — which turns any host-control-granted credential into root, so **never grant
host-control through the platform** — and the unsandboxed Rhino script engine (7d), which turns
anyone who can author accounting formulas, ezymarketing scripts, or graphql script-posts into an
arbitrary-Java executor, so **treat script-authoring access as code-execution-equivalent**. The two
at-rest credential findings (1a/1b) are next: protect the database and its backups as if they were
the keys themselves, and push for upstream fixes. Everything in sections 3–6 can be meaningfully
improved at a reverse proxy you control.
