# Security hardening guide — application layer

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
- **Platform fix needed upstream:** encrypt this key at rest with the platform key.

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

## 7. What is already correct — do not "fix" these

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
| 1a | JWT private key unencrypted at rest | CRITICAL | platform defect | upstream; mitigate via DB/backup protection |
| 1b | Access tokens cleartext at rest | HIGH | platform defect | upstream; mitigate via DB/backup protection + short TTL |
| 2 | No brute-force lockout (default off) | HIGH | platform gap | upstream; mitigate via admin-domain protection + proxy rate-limit |
| 3 | CORS reflect-any-origin + credentials | MEDIUM-HIGH | platform misconfig | reverse-proxy header override (real fix); modern browsers partly mitigate cookies |
| 4 | TRACE enabled | LOW | compliance | reverse proxy |
| 5 | No security headers | MEDIUM | missing hardening | reverse proxy |
| 6 | Jetty version disclosed | LOW | info disclosure | reverse proxy / upstream |

**Bottom line:** the network-edge guidance in SECURITY.md is necessary but not sufficient. The two
at-rest credential findings (1a/1b) are the ones that should drive real operational change: protect
the database and its backups as if they were the keys themselves, and push for upstream fixes.
Everything in sections 3–6 can be meaningfully improved at a reverse proxy you control.
