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

## 0. Round-2 operational hardening additions

- **Encryption keys are mandatory, not optional:** artifact cross-review found no install/boot path that auto-creates `encryption-keys.txt`; only manual key rotation writes it. Every fresh deployment must create a strong random key file or perform rotation before storing secrets. Rotation keeps values it cannot decrypt (`can not decrypt value by old encryption key, keep it`), so rotation is not a repair mechanism for already-misencrypted rows.
- **Treat admin MCP as potentially root-shell-equivalent network surface:** MCP is graphql-plugin-hosted at `/graphql/mcp` on the admin lane and, when explicitly enabled, on the web lane. Admin MCP is authenticated but runtime proves inconsistent per-tool authorization can still chain an `ai_tools`-only principal into public script deployment. Network-restrict the admin lane and do not expose `/graphql/mcp` broadly.
- **Websocket TLS is configurable but not secure-by-default:** websocket SSL is disabled and keyless in stock settings. It only becomes available after operators provision JKS key material and enable the socket SSL setting. Plaintext websocket and plaintext MQTT may remain available even when TLS is enabled.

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

## 2. Brute-force / login lockout — machinery works when enabled, but is OFF by default and leaks state

**Behavioral-verified 2026-12-04:** the lockout machinery is **fully functional once enabled** — it is
not a dead feature. Setting `user_max_login_failures=3` + `user_login_failure_block_durations=60`
(unit: **seconds**) in `ezy_settings` and brute-forcing produced, per attempt:
```
1: {"password":"incorrect","loginBlockDuration":0, "loginFailures":1,"maxLoginFailures":3}
2: {"password":"incorrect","loginBlockDuration":0, "loginFailures":2,"maxLoginFailures":3}
3: {"password":"incorrect","loginBlockDuration":60,"loginFailures":3,"maxLoginFailures":3}  ← threshold hit
4: {"loginBlockDuration":60}   ← blocked before password check
5: {"loginBlockDuration":60}
correct-password afterward: 400 BLOCKED  ← lockout is hard (correct credentials do NOT bypass)
```
So enabling it is a real, working hardening step. **But it is OFF by default:** the compile-time
default for `user_max_login_failures` / `admin_max_login_failures` is hardwired `0` (no-default
`getIntValue`), no migration seeds the rows, so a stock install has unlimited online guessing
rate-limited only by network. (Test rows were removed after verification; the sandbox is back to default-off.)

**Two secondary problems when it IS enabled:**
- **Information disclosure in the error response:** every failed attempt returns the exact
  `loginFailures` count, the `maxLoginFailures` threshold, and the `loginBlockDuration`. An attacker
  learns precisely how many attempts remain and when the lock engages — enough to stop one short of
  locking, or to time a lock deliberately.
- **Account-lockout DoS:** because correct credentials are ALSO blocked once locked, an attacker can
  deliberately brute-force a victim's account to lock them out for `loginBlockDuration` seconds —
  a cheap harassment/denial vector against a known username (e.g. the admin). There is no CAPTCHA or
  per-IP dimension visible in the mechanism, so the lock is per-account and trivially triggerable.

**Operational mitigations:**
- The strongest available control is **not exposing the admin login to the internet at all**
  (SECURITY.md: Cloudflare Access / IP allowlist / VPN / BasicAuth). This is the recommended posture.
- Rate-limit at the reverse proxy (Traefik/nginx) as a compensating control.
- **The lockout CAN be enabled** — insert `user_max_login_failures` / `admin_max_login_failures` and
  the matching `*_login_failure_block_durations` into `ezy_settings` (no upstream documentation, but
  verified working). Weigh the account-lockout-DoS tradeoff: a low threshold protects against guessing
  but makes the lockout-DoS easier; combine with reverse-proxy rate-limiting so the per-account lock
  is a backstop rather than the primary control.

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

## 7e. The compromise cascade — how the CRITICAL findings chain into total compromise

Artifact-verified 2026-12-03 (worker security deep-dive; threat-model precision corrected 2026-12-04).
The individual findings above are severe on their own, but their real danger is that **they chain**.
**Read this section with the two distinct threat models separated** — conflating them overstates what
the fallback key buys on one path and understates it on the other:

### Path A — RCE to datasource creds (read-WRITE): game over before the fallback key matters

```
authenticated script-authoring (graphql/marketing/accounting — even ONE content-editor account)
        │
        ▼  unsandboxed Rhino (7d): beanContext + getBean + properties in scope
read any application bean + all config properties (incl. datasource credentials)
        │
        ▼  direct DB access with the recovered datasource creds  == READ **AND WRITE**
   *** TOTAL COMPROMISE IS ALREADY AVAILABLE HERE ***
```

Once the attacker holds the **application's own datasource credentials** they have write access, and
write access alone is game-over **regardless of any encryption key**: insert an access-token row
directly (any digest for the revocable half), reset a bcrypt password hash, insert a new admin, or
flip role grants. None of that needs the fallback encryption key or the token-encryption keys. The
split-token design correctly means *neither the AES key alone nor DB-read alone mints a token* — but
the cascade hands the attacker DB-**write**, which is the half that does suffice by itself. So on this
path the fallback key is **not the linchpin**, and presenting token-forge as the culminating step
misattributes the takeover to the keys.

### Path B — DB read-only exposure (backup / read-replica / snapshot leak): the fallback key IS the linchpin

```
leaked database backup / rogue read replica / exfiltrated settings table (READ-ONLY, no write)
        │
        ▼  hardcoded fallback encryption key (OQ-93) — encryption-keys.txt absent by default
decrypt everything "encrypted-at-rest": SMTP password, Mailgun/Mailchimp/SES/MS-Graph/Gmail API keys,
TOTP secrets, webhook bearer tokens, AND the access-token encryption keys themselves
        │
        ▼  plaintext secrets + token-encryption keys recovered
reuse live third-party credentials immediately; combine token keys with any later write/row to mint tokens
```

Here the attacker never gets write access, so the only thing standing between ciphertext and total
compromise **is the encryption key** — and that key is a hardcoded, public-in-bytecode constant
(`KSYzjcc8nqrBk8jXtW4QaMpr2suBU9vY`) unless `encryption-keys.txt` overrides it. This is the threat
model where the fallback key does the damage, and it is the more common/realistic exfiltration vector
(a stolen backup is far easier than achieving Rhino RCE).

**The mitigation is correct and high-value for both paths, but for different reasons.** The
minimum-cost circuit breaker:

1. **Create `<ezyHome>/settings/encryption-keys.txt` with a strong random key on every deployment**
   — this single file breaks Path B outright (the secrets stay encrypted even if the settings
   table is read). It is the cheapest, highest-value hardening in the entire platform. Verify it
   exists; the sandbox does NOT have it. **Note it does nothing for Path A** — once the attacker has
   write-capable datasource creds, no encryption key helps; Path A is stopped earlier, at the Rhino
   and script-authoring layer.
2. **Network-restrict the MCP admin endpoint (see 7f)** — it is the remote fetcher-authoring channel
   that starts Path A.
3. **Minimize who can author scripts** (7d) — every script-authoring account is a potential Path A
   entry point, and this is where Path A is actually stopped.
4. **Protect DB + backups (1a/1b) — this is the primary defense for Path B.** Backup/snapshot hygiene
   and least-privilege DB access are what keep the read-only exposure from happening in the first place.

---

## 7f. Treat the MCP endpoint as potentially root-shell-equivalent — network-protect it

Runtime-verified 2026-12-11 on graphql 0.3.3 (correcting the older absolute wording while preserving the operational verdict). The graphql plugin's admin MCP server is `GET/POST /graphql/mcp` on the admin lane; the web lane has a separate default-off `/graphql/mcp` endpoint. Admin 0.3.3 exposes **78 tools**, including schema discovery, database reads, content/template writes, fetcher authoring and event-handler authoring.

**Structural facts:**
- **Central dispatch has no authorization layer.** `tools/call` dispatches `<tool>_mcp_tool_event` handlers directly.
- **Per-tool authorization is inconsistent, not uniformly absent.** Some handlers correctly check registered feature URIs; runtime proved `admin_graphql_data_fetching` and `search_posts` denied an ai_tools-only fixture. But several high-impact authoring checks use unregistered URIs missing `/api/v1`, and core `AdminRolesProxy` allows when no feature exists.
- **Runtime privilege escalation is proven.** A fixture whose only permission was `ai_tools` on `/graphql/mcp` was denied direct REST fetcher authoring, yet MCP `save_graphql_fetcher` saved/published a public Rhino fetcher and anonymous `/graphql` executed it. MCP therefore chains directly into remote public code deployment even for a narrowly scoped transport principal.
- **Read-shaped tools can mutate or disclose content.** Runtime proved fragment lookup can create published content, and fetcher lookup returns full script source.

**Operational consequence:** treat the admin MCP endpoint as potentially root-shell-equivalent.
- **Network-restrict it** — IP allow-list, a separate admin host, mTLS, or a filtering proxy that allows only specific tool names.
- Do not issue broad `ai_tools` tokens to lower-trust agents in 0.3.3; `ai_tools` is a transport grant, not a least-privilege capability boundary.
- ezydefence can provide exact-IP emergency restrictions in front of some lanes, but it is not MCP-specific, lacks CIDR semantics and cannot protect the XFF path in the stock Jetty runtime, and does not mitigate Rhino/fallback-key/CORS/CSRF.
- The web-lane MCP is narrower (5 commerce/skill tools) but is intentionally anonymous-accessible when explicitly enabled. Keep it disabled unless that public utility surface is intended.

See [research/graphql-deep-dive-2026-12-11.md](research/graphql-deep-dive-2026-12-11.md) for the exact matrix.


---

## 7g. Do not mistake ezydefence for a complete WAF or safe telemetry layer

Runtime-verified 2026-12-11 on ezydefence 0.1.6. Exact blacklist, URI-whitelist, low-rate temporary bans and admin exact-IP restrictions do work. The corrections are operational:

- Policy entries are exact strings, not CIDRs; invalid literals are accepted.
- Rate limiting is a fixed one-second local non-atomic window with default 1000 requests/second/IP, not distributed/sliding-window protection.
- Forwarded-header trust is deployment-critical. Artifact logic is proxy-aware, but runtime/artifact prove Jetty rewrites `remoteAddr` from XFF before ezydefence, so custom `trustedProxies` cannot protect that path; enforce header sanitization at the edge and verify with positive controls.
- Region restrictions are asynchronous, fail-open while data is absent/unsupported, and bypass local/private/CGNAT/ULA addresses. Region scripts are hot server-side Rhino posts.
- Client-controlled strings can enter traffic telemetry unvalidated and reach unescaped admin dashboard sinks. Restrict dashboard access and sanitize upstream until output encoding is fixed.
- Defence tokens are plaintext settings, browser-history/query-string exposed, and mint long-lived cookies without observed Secure/SameSite attributes.
- Monitored-service URLs are privileged SSRF/probing configuration; loopback/private targets are accepted, `ok_condition` is ignored, 404 counts as UP, and restart-after-stop can hang.

Use ezydefence as a coarse emergency brake behind correct edge controls, not as the primary trust boundary. See [research/ezydefence-deep-dive-2026-12-11.md](research/ezydefence-deep-dive-2026-12-11.md).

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
| 7e | compromise cascade — Rhino → DB read → fallback-key decrypt → token-forge = total compromise from ONE script-authoring account | **CRITICAL** | chain of defects | break it: create `encryption-keys.txt` (cheapest), restrict MCP, minimize script authors |
| 7f | MCP endpoint = potential root-shell-equivalent — inconsistent per-tool authz + fetcher-authoring is remote code deployment | **CRITICAL** | platform design | network-restrict the endpoint; no framework-level least-privilege possible |
| OQ-93 | hardcoded fallback encryption key — encryption-keys.txt absent by default; encrypts SMTP/mail-provider keys, TOTP, token-encryption keys | HIGH (CRITICAL in cascade) | platform defect | create `<ezyHome>/settings/encryption-keys.txt` with a strong random key on every deployment |
| 1a | JWT private key unencrypted at rest | CRITICAL | platform defect | upstream; mitigate via DB/backup protection |
| 1b | Access tokens cleartext at rest | HIGH | platform defect | upstream; mitigate via DB/backup protection + short TTL |
| 2 | No brute-force lockout (default off) | HIGH | platform gap | upstream; mitigate via admin-domain protection + proxy rate-limit |
| 3 | CORS reflect-any-origin + credentials | MEDIUM-HIGH | platform misconfig | reverse-proxy header override (real fix); modern browsers partly mitigate cookies |
| 4 | TRACE enabled | LOW | compliance | reverse proxy |
| 5 | No security headers | MEDIUM | missing hardening | reverse proxy |
| 6 | Jetty version disclosed | LOW | info disclosure | reverse proxy / upstream |

**Bottom line:** the network-edge guidance in SECURITY.md is necessary but not sufficient. The most
severe findings chain into a single total-compromise cascade (7e): **one script-authoring account →
unsandboxed Rhino (7d) → DB read → fallback-key decrypt (OQ-93) → forge access tokens**. The cascade
makes severity multiplicative. The cheapest, highest-value circuit breaker is a single file: **create
`<ezyHome>/settings/encryption-keys.txt` with a strong random key on every deployment** — the sandbox
does not have it, and without it the entire secret chain is protected by a world-known key. Second,
**network-restrict the MCP admin endpoint (7f)** — it is a potentially root-shell-equivalent remote code-deployment
channel with inconsistent/ineffective per-tool authorization. Third, the two standing CRITICALs: never grant ezysupport
host-control (7a), and treat all script-authoring access as code-execution-equivalent (7d). The
at-rest credential findings (1a/1b) mean protecting the database and backups as if they were the keys
themselves. Everything in sections 3–6 can be meaningfully improved at a reverse proxy you control.
