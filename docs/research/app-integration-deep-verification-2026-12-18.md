# Lane B — App-Integration Foundation Verification (2026-12-18)

**Status: DONE_WITH_CONCERNS**

Headline: **desktop/mobile app backend integration is feasible TODAY via the CLI device flow lane** — the full OAuth2 Authorization Code + PKCE S256 + loopback round-trip (RFC 7636/8252) now has end-to-end live evidence on both admin and user lanes, settling open questions OQ-80/81/82. The browser-OIDC lane must NOT be used for public clients (no PKCE, replayable codes — prior artifact findings stand). CORS defaults are objectively misconfigured (reflect-any-origin + credentials) and must be fixed at the reverse proxy for any browser-client deployment.

## 1. OIDC PKCE round-trip end-to-end (OQ-80/81/82) — VERIFIED LIVE

Executed with the upstream skill client `ezylogin.py` (real desktop-client stand-in) driving the disposable sandbox admin lane, plus a fully scripted second matrix (requests-level, no browser) on both lanes.

**Positive round-trip (admin lane, browser-approved, VERIFIED):**
1. `GET /ezylogin/cli/authorize?client_name&redirect_uri&state&code_challenge&code_challenge_method=S256` → approval page renders (requires existing browser login session; unauthenticated → 302 to login)
2. Approve → `POST /ezylogin/cli/authorize/approve` → 302 to `http://127.0.0.1:<port>/callback?code=<128hex>&state=<same>`
3. `POST /ezylogin/api/v1/cli/me/token {code, codeVerifier, redirectUri}` → 200 `{accessToken (128 chars), accessTokenExpiredAt, accessTokenStatus}` — **no client_id/client_secret needed** (public client + PKCE design)
4. Token works immediately: `GET /api/v1/admins/me` 200 with admin identity
5. TTL ~7 days (issued 2026-12-18, expires 2026-12-25); credentials file written mode 600

**Negative/security matrix (all VERIFIED live, admin lane):**

| Probe | Result |
|---|---|
| Wrong `code_verifier` | 400 `{"code":"invalid"}` — PKCE enforced |
| Replay consumed code | 400 `{"code":"invalid"}` — single-use confirmed |
| Wrong-verifier attempt, then retry same code with CORRECT verifier | 400 both times — **remove-before-validate confirmed live**: a failed attempt burns the code |
| `redirect_uri=https://evil.example.com/cb` | 400 `{"redirectUri":"invalid"}` — loopback-only |
| `redirect_uri=http://127.0.0.1/callback` (no explicit port) | 400 invalid — explicit port required |
| `redirect_uri` with userinfo / with fragment | 400 invalid |
| `code_challenge_method=plain` | 400 `{"codeChallengeMethod":"invalid"}` — S256 mandatory |
| Missing `state` | 400 `{"state":"required"}` |
| Never-issued correctly-shaped code | 400 `{"code":"invalid"}` |
| `redirectUri` mismatch at exchange (different port) | 400 `{"code":"invalid"}` — exact binding |

**User lane symmetric verification (web :18080, VERIFIED):** same flow end-to-end via `POST /ezylogin/api/v1/cli/token`; issued token `accessTokenStatus: ACTIVATED`, usable on user API. Requires CLI login enabled for users (`allowUserCliLogin`) and an ACTIVATED account.

**OQ-80 settled (VERIFIED):** the 3-way discriminator is exactly as the skill assumes — enabled: empty POST → **400** `{"redirectUri":"required","code":"required","codeVerifier":"required"}`; disabled: **403** `{"cliLogin":"notAllowed"}`; not-installed: 404.

**OQ-82 settled (VERIFIED):** DOM ids `#allowAdminCliLogin` / `#allowUserCliLogin` / `#saveLoginRegularSettingsButton` are real on `/ezylogin/settings/regular`; the browser automation path works (used it for this verification).

**Gaps/frictions documented:**
- `ezylogin.py` lane auto-detection fails for non-standard hostnames: `http://127.0.0.1:19090` is neither `admin.*` nor `*/admin` → it probed the web path on the admin port and misreported "EzyLogin is not installed". `--admin`/`--web` flag required. Cosmetic but confusing for desktop developers targeting nonstandard deployments.
- CLI login is **disabled by default**; enabling is an admin settings write (full replacement form — submit complete state).
- No refresh token in CLI flow: expiry means re-doing the browser approval loop (acceptable for device flow; document in app UX).

### Browser-OIDC lane — do not use for public clients (INFERRED from prior verified repo evidence)
Repo evidence (deep-dive 2026-12-10, verified): browser OIDC has no PKCE, persistent replayable plaintext auth codes (same code exchanged twice successfully), plaintext tokens at rest, non-rotating reusable refresh tokens, broken PAR. Not re-executed this pass; nothing contradicts it. **Contract: native/public clients use CLI device flow only; browser OIDC only for confidential server-side clients behind a secret, and even then with compensating controls.**

## 2. Socket client SDK — INFERRED (artifact/registry-verified), round-trip UNVERIFIED

- Browser/RN JS client: **`ezyfox-es6-client` npm 1.2.1** (verified on npm registry) + `ezyfox-server-react-native-client` 1.0.3 for React Native mobile.
- Native clients on Maven Central (verified): `com.tvd12:ezyfox-server-java-client` 1.2.7 (desktop Java), `com.tvd12:ezyfox-server-android-client` 1.0.5, netty variant 1.2.3. EzyFox ecosystem historically also ships Unity/C# clients (not re-verified).
- Documented flow (official ezychat doc): fetch socket access token via HTTP API → open WebSocket → login with `accessToken` → access app (`zone 'chat'`, app `ezychat`) → command exchange. Login response shape includes `socketAccessToken`/`socketAccessTokenExpiredAt`/`socketAccessTokenStatus` fields — but `allowUserGetSocketAccessToken` defaults **false**, so socket tokens are null until enabled.
- **Realtime round-trip UNVERIFIED in this sandbox**: the standard compose runtime does not run/expose the socket server (only admin 9090 + web 8080 mapped; socket startup documented as fragile in the ezychat deep-dive). Wiring console.sh + port mapping is possible but was out of budget. This is the top remaining gap for a realtime mobile client — recommend a dedicated follow-up lane.

## 3. CORS & token surface — VERIFIED (misconfigured-by-default)

Re-verified live on both lanes, identical to repo security-hardening §3:
- Preflight reflects **any** Origin verbatim incl. `null` + `Access-Control-Allow-Credentials: true` + explicitly allows `authorization` header. Methods include TRACE.
- Implication for browser-based apps: **must terminate at a reverse proxy that overrides CORS** (strict origin allowlist). Non-browser clients (desktop/mobile) don't care about CORS — bearer token in `Authorization` header works regardless (verified throughout this lane).
- Cookie surface (browser clients): web login sets `accessToken` + `accessTokenExpiredAt` cookies with Path/Expires/Max-Age but **no HttpOnly/Secure/SameSite** observed; cookie value is the plaintext bearer token. Modern browsers default-Lax mitigates cross-site sending, but this is not server hardening.
- Token semantics for mobile apps: 128-char bearer, ~7-day TTL, `Authorization: Bearer` header; renewal endpoint `PUT /ezylogin/api/v1/access-token/renew` exists (route-verified previously, not re-run); revocation `DELETE /access-tokens`. Default repeated logins **reuse** the same token — session inventory is token-centric.

## 4. GraphQL / dynamic REST as app API backend — VERIFIED smoke

- `POST /graphql` live on both lanes; latency 6–10ms on sandbox. It is a **named data-fetcher RPC**, not freeform GraphQL: no `__schema` introspection (404 `{"dataFetcher":"notFound"}`); fetcher names are exact snake_case. Auth enforced: anon 401 `{"authentication":"required"}`, user 200.
- Dynamic REST exposure works: `GET /api/v1/products` → 200 proper pagination envelope (scanned ecommerce controllers).
- Suitability verdict for mobile primary API: usable for read-heavy CRUD-ish surfaces with published fetchers, BUT the plugin carries serious documented security findings (MCP authoring privilege escalation, mismapped permission checks, sparse-settings unmount footgun — see graphql deep-dive). Recommend: fine behind a gateway for trusted first-party app traffic with strict roles; do not expose authoring/MCP surface.
- Registration shape note: `POST /ezylogin/api/v1/register` returns an access token immediately, but with `activationRequired` default true the status is `INACTIVATED` — mobile apps must handle the activation wall (email activation requires mailer config; without it users cannot activate — operations dependency).

## 5. RUNBOOK DRAFT — backend integration contract for desktop/mobile/web clients

### 5.1 Authentication (the recommended path)
1. Admin enables CLI login once: EzyLogin → Regular settings → `allowUserCliLogin` (end users) and/or `allowAdminCliLogin` (operator tooling). Submit the full settings form — writes are replacement-style.
2. App implements RFC 8252 loopback flow (copy `ezylogin.py` — it is a working reference client):
   - generate `code_verifier` (32 random bytes, b64url), `code_challenge` = b64url(sha256(verifier)), random `state`
   - open temporary HTTP listener on `http://127.0.0.1:<random port>/callback`
   - open browser at `<base>/ezylogin/cli/authorize?client_name=<app>&redirect_uri=<loopback>&state=<state>&code_challenge=<c>&code_challenge_method=S256`
   - user logs in (incl. 2FA if enabled) and approves; browser redirects back with `code`+`state`
   - verify state equality; POST `<base>/ezylogin/api/v1/cli/token` (user lane) or `/ezylogin/api/v1/cli/me/token` (admin lane) with `{code, codeVerifier, redirectUri}` — exact same redirectUri string
   - store the 128-char access token securely (OS keychain; never plaintext in app data); TTL ~7 days, re-run flow on expiry
3. Use `Authorization: Bearer <token>` on all API calls. Handle 401 by re-running the device flow.
4. Mobile note: the loopback flow works on desktop; on mobile use a custom-tab/browser + loopback or claim-the-code pattern — the server side is identical. Alternatively embed a WebView login and harvest the `accessToken` cookie — works but weaker custody.
5. Never use browser-OIDC authorization-code flow for a public client.

### 5.2 API surface
- REST: core `/api/v1/...` + plugin surfaces (`/ezylogin/api/v1/...` etc.); pagination envelope `{items, pageToken{next,prev}, continuation, count,total}`.
- GraphQL plugin: `POST /graphql` with named snake_case fetchers only; treat as optional augmentation, not primary API, until its security findings are addressed.
- Media upload/download: `/api/v1/media/...` (core; note s3-storage findings if object storage is in play).

### 5.3 Realtime
- Socket token: enable `allowUserGetSocketAccessToken`; login response then carries `socketAccessToken` + expiry.
- Client libraries: npm `ezyfox-es6-client` (browser/RN), Maven `ezyfox-server-java-client`/`ezyfox-server-android-client` (desktop/Android). Wire protocol proven in prior research; a live socket round-trip on your deployment must be verified before launch (UNVERIFIED here).

### 5.4 Deployment hardening prerequisites (before any browser client)
- Reverse proxy: override CORS (strict origin allowlist, never reflect, never `null`); strip TRACE; add security headers (X-Frame-Options/frame-ancestors, nosniff, Referrer-Policy, HSTS when HTTPS permanent).
- Rate-limit `/users/contains`, login, register, forgot/reset endpoints (exact account enumeration is verified upstream behavior).
- HTTPS everywhere — bearer tokens and cookies are plaintext-equivalent credentials.
- Decide token-inventory policy: repeated logins reuse one token by default; review single-device policy if device confinement matters.

## 6. UNVERIFIED / gaps

- Live socket realtime round-trip (no socket server in standard compose) — biggest remaining gap
- Token renewal/refresh UX end-to-end; behavior of expired CLI tokens
- Mobile loopback constraints on real iOS/Android devices (browser-to-loopback is desktop-verified only)
- OIDC discovery endpoints (`/.well-known/openid-configuration`) returned 404 in this sandbox — routes exist in artifact but appear inactive/unmounted; JWKS/`openid-configuration` availability unresolved
- Account activation flow without mailer (INACTIVATED wall) operationally unresolved in default sandbox

## 7. Cleanup / residue

Done: CLI logins reverted to disabled (discriminator confirmed back to 403), fixture user `lanebappuser` + orphan access tokens deleted, no marketplace/repo/production writes. Residue: admin-lane CLI-issued access tokens for admin id 1 remain inside the stopped disposable sandbox DB (disposable volume); browser cookies in VM Chrome. Sandbox left running for coordinator follow-up — stop when lane closes.
