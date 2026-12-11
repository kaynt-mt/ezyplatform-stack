# ezylogin

Authentication and identity — registration, login, **two full OAuth2/OIDC authorization servers** (one for users, one for admins), inbound SSO client federation, 2FA (email + authenticator app, both user and admin), geo-aware session management, CLI device flow, token lifecycle.

- **Marketplace version on core 1.6.1:** `0.4.8` · **Verified:** 2026-11-30 on sandbox (deps ezyarticle, ezymail).
- **Method:** dev-first — including a live register+login flow; complete endpoint extraction from runtime registrations; entity model from sandbox `information_schema`.

> **Headline:** ezylogin is not a login form plugin — it is a **complete identity provider**. Both the user lane and the admin lane expose full OIDC discovery (`/.well-known/openid-configuration` + `/jwks.json`), authorization-code flow with PAR (pushed authorization requests), introspect/revoke/userinfo/logout, and a consent screen. External applications can federate against an EzyPlatform instance exactly as they would against Keycloak or Auth0.

> **0.4.9 encryption migration:** the 0.4.8→0.4.9 artifact diff is encryption-focused, adding re-encryption support for TOTP/admin/user metadata used by core 1.6.3 key rotation. The prior 0.4.8 OIDC/PKCE bytecode analysis otherwise remains applicable because the rest of the classes are byte-identical. Rotation round-trip behavior remains unverified.

---

> **Round-2 OAuth correction (artifact cross-review, 2026-12-04):** the CLI lane remains exemplary PKCE, but the browser OIDC lane has zero `code_verifier` usage and its auth-code entity has no expiry column. Browser token issuance validates client secret and redirect URI as well as client ID/code. Refresh tokens are reused rather than rotated, though revocation machinery exists. Whether used browser codes are invalidated by status transition still needs a live exchange-twice probe. See [../verification/ezyplatform-1.6.3-runtime-runbook.md](../verification/ezyplatform-1.6.3-runtime-runbook.md) §12.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Registration + login | ✅ live-tested | `POST /ezylogin/api/v1/register` → 200; `POST /login` → 200. **Correction (arbiter byte-level verified 2026-12-01):** the JSON `accessToken` is a **cleartext 128-char hex** string, never masked at the API byte level — the `***` masking seen in earlier notes was a display-layer redaction artifact of the terminal/log tooling, which varies by tool and can make the same token *appear* sometimes-masked-sometimes-not. (Caution: never trust console output when inspecting secrets — capture the raw response bytes.) The register response, first login, and every re-login return the **same underlying credential** for a user (not a fresh token each time). The token is directly usable as a bearer **once the user is ACTIVATED**; INACTIVATED-user tokens authenticate as `401 {"token":"invalid"}`. A fresh user starts `INACTIVATED` and (without SMTP) must be activated manually in the DB on a test instance |
| Email activation flow | ✅ live-tested | `activationRequired:true` in `/login/settings`; fresh user token INACTIVATED until activated; `POST /resend-activation-email` |
| Registration variants | ✅ routes | `/register` (standard), `/open-register` (reduced requirements), `/anonymous/register` (guest pattern) + `POST /users/contains` (pre-check availability) |
| Password recovery | ✅ routes | `/forgot-password` + `/reset-password` |
| **2FA — users** | ✅ routes | email code (`/users/me/2fa/email/send-code` `/enable` `/disable`) + **authenticator app TOTP** (`/users/me/2fa/authenticator-app/setup` `/enable` `/disable`); login-time `/2fa/email-code` `/2fa/verify` `/2fa/cancel`; qrcode.min.js asset ships for TOTP setup display |
| **2FA — admins** | ✅ routes | mirror surface under `/admins/me/2fa/...` + admin-enforced `/admins/{username}/2fa` DELETE (admin resets another admin's 2fa) |
| **OAuth2/OIDC server — user lane** | ✅ routes | `/sso/user/oauth2/authorize` `/token` `/introspect` `/jwks` `/userinfo` `/par` `/revoke` `/logout` + `/.well-known/openid-configuration` + `/.well-known/jwks.json` + consent pages (`/sso/user/consent` + `/consent/approve`) — **full modern OIDC including PAR** |
| **OAuth2/OIDC server — admin lane** | ✅ routes | the same complete surface under `/sso/admin/` — **administrative identity federates separately from end-user identity** — correct security architecture |
| OAuth client management | ✅ routes+schema | `/sso/user/clients` CRUD + per-client `redirect-uris` management (GET/POST/DELETE) + `sso/user/audit-logs`; tables `oauth20_client_ids` (14 cols: client_type, approval_prompt, application_type, owner_type/owner_id — polymorphic client ownership) + `oauth20_client_id_redirect_uris` |
| **Inbound SSO client federation** | ✅ routes | `GET /{providerName}/oauth20-url` `/sso-url` + `/callback/{providerName}` + `/sso/callback/{providerName}`; admin UI settings pages exist for **google + facebook + ezyplatform** providers — the platform can delegate login outward AND serve identity inward |
| Admin SSO | ✅ routes | `settings/admin-sso-providers/save` + per-provider PUT/DELETE + `/admin-sso/context` — staff can log into admin via external IdP |
| **CLI device flow** | ✅ routes | `POST /cli/token` + `/cli/me/token` + `/cli/authorize` + `/cli/authorize/approve` — device-authorization-style: browser-approve → CLI receives token (what the ezy-* skills use) |
| **Session management with geo tracking** | ✅ routes+schema | `user_sessions` table: `ip_address, user_agent, login_device_id/type/name, login_country_code, login_location, login_latitude/longitude/accuracy` — **per-session device+geo fingerprinting**; `/user-sessions` list + `/logout` + `/{id}/logout` + `/user-session/revoked-reason` + `revoked_reason`/`revoked_at` columns; `allowLogoutOtherDevicesOnLogin` setting |
| Token lifecycle | ✅ routes | `PUT /access-token/renew` + `DELETE /access-tokens` + `GET /access-token/fetch-to-cookie` + `/socket-access-token` (dedicated socket auth); admin tokens `/admin-access-tokens` CRUD + `/details` + `allow-auto-renewal-access-token` per-admin |
| JWT key management | ✅ routes | `PUT /settings/jwt` + `POST /settings/jwt/private-key/random` — key rotation support built in |
| **SSO audit logs** | ✅ routes | `GET /sso/user/clients` + `/sso/user/audit-logs` — federation activity is auditable |
| Login confirm step | ✅ routes | `POST /login/confirm` — additional confirmation flow (device verification shape) |
| Scale | measured | 143 route lines total (incl. static assets), 6 tables, 66 columns |

### What ezylogin does NOT do / gaps

| Gap | Status |
|---|---|
| Token scope granularity model | ❓ scope semantics of user tokens undocumented — OQ-009 residual |
| Social providers beyond google/facebook/ezyplatform | ❓ settings pages exist for those three; others unknown |
| Password policy enforcement (strength/expiry) | ❓ unextracted |
| Account lockout / brute-force protection | ✅ mechanism exists in core, **disabled by default** — OQ-39 resolved |
| **Browser-flow PKCE / auth-code hygiene** | ⚠️ **confirmed gap** — see "OIDC internals" below — OQ-94 |

---

## OIDC internals — bytecode-verified security posture (2026-12-03)

Deep `javap -p -c` analysis of `ezylogin-web/admin-plugin-0.4.8` + `ezylogin-sdk-0.4.8`. The headline
for builders: **ezylogin is two asymmetric security postures in one plugin** — a production-grade CLI
flow and a browser OIDC flow with meaningful gaps. Full citations in
`<sandbox>/core-dive/w-plugin-eco/REPORT.md`.

### The CLI device flow — exemplary, textbook PKCE ✅

The `/cli/authorize` → browser-approve → `/cli/me/token` path (what the ezy-* skills use) is done
right, verified in bytecode:

- **S256-only** — `codeChallengeMethod` must be `S256`; `plain` rejected (`CliAuthorizationValidator`).
- **Strict shapes** — `codeChallenge` must match `^[A-Za-z0-9_-]{43}$`; verifier 43–128 chars per RFC 7636.
- **Constant-time comparison** — `toCodeChallenge(verifier)` compared with `java.security.MessageDigest.isEqual`.
- **Single-use** — code read-and-deleted atomically (`removeAuthorizationCode`); second use finds nothing.
- **2-minute expiry** — `expiredAt = now + 120000`, re-checked at token time.
- **Hash-at-rest** — only `SHA256(code)` stored (meta row), never the raw code.
- **Loopback-only redirect** — strict allowlist: scheme `http`, host in `CLI_REDIRECT_URI_HOSTS`, explicit port, no user-info/fragment.

This is the gold-standard reference for how the platform *can* do OAuth correctly.

### The browser OIDC authorization-code flow — confirmed gaps ⚠️

The same care was **not** wired to the browser OIDC lane. Verified in bytecode (`SsoTokenControllerService#createToken`,
`Oauth20ClientUserTokenValidator#validateUserAuthCode`, `Oauth20UserService#getOrGenerateUserAuthCode`):

1. **No PKCE in the browser flow.** `createToken` validates only `(clientId, code)`. A bytecode-wide search for
   `code_challenge`/`codeVerifier` hits **only** CLI classes — PKCE exists in the codebase but was never wired to OIDC.
2. **Authorization codes are persistent, NOT single-use, NOT expiring.** `getOrGenerateUserAuthCode` returns the *same*
   code if the row exists ("get **or** generate"); nothing deletes it or checks expiry. OAuth2 §4.1.2 requires
   single-use short-lived codes — **verified absent**. A leaked/intercepted code is directly redeemable.
3. **Refresh tokens not rotated** — `getOrCreateRefreshToken` reuses the live row; no reuse detection possible.
4. **PAR does not authenticate the client** — `PushedAuthorizationRequestValidator.validate` checks only client_id
   existence + registered redirect_uri, **no client_secret validation** (RFC 9126 requires it). Anyone knowing a
   public client_id can push authorization requests.
5. **Single-key JWKS** — `wellKnownJwksJsonGet` returns a singleton list, so key rotation hard-invalidates all
   outstanding id_tokens at once (no overlapping-key rollover).

**Operational consequence:** treat ezylogin browser-flow tokens as **long-lived bearer secrets** and front them with
short upstream sessions of your own. The OIDC *verification* side (`verifyIdToken`) is genuinely careful — alg-pinning
to RS256, JWKS re-fetch, kid match, issuer/audience/expiry/nonce checks — so *consuming* ezylogin identity is safer
than *relying on the browser issuance flow's* code hygiene. See OQ-94.

### What IS solid — do not re-verify

- **Real RS256 JWT** — `JwtService` derives the RSA public key from the stored private key's CRT params (only one
  secret persisted). `kid` = SHA-256 thumbprint of modulus+exponent; correct base64url with sign-bit
  zero-byte stripped. Key rotation supported via a watched setting. **At-rest encryption correction:** an earlier
  reading of this section said the persisted key is "encrypted" — superseded by execution evidence in
  [security-hardening.md](../security-hardening.md) §1a: the `ezy_settings.ezylogin_jwt_private_key` value IS the
  raw base64 PKCS#8 key and loads directly with `password=None`, so **no decryption layer is applied at rest**
  (the `data_type=PASSWORD` label is cosmetic).
- **Minimal correct grant subset** — only `AUTHORIZATION_CODE` + `REFRESH_TOKEN`; no `client_credentials`/`password`/`implicit`. Deliberate and correct.
- **SSO audit trail** — every token lifecycle event writes an audit row with proxy-aware client IP + truncated user-agent.
- **Sessions hashed at rest** — `access_token_hash` on `ezylogin_user_sessions`, plus device+geo fingerprinting.

---

## Complete endpoint inventory

**143 route lines total** — this figure counts every registered route line including static assets (css/js/images/svg ×7 files, each registered as GET+HEAD pairs) and UI pages. The section counts below enumerate **endpoint families** (logical route groups), not raw lines — they sum to less than 143 because the remainder is static assets and UI page registrations not itemized here. Treat 143 as the total registration footprint and the cluster counts as the API-grouping.

### End-user auth API (`/ezylogin/api/v1/`) — 44

| Cluster | Routes |
|---|---|
| Registration | `POST /register` `/open-register` `/anonymous/register` · `POST /users/contains` |
| Login | `POST /login` `/login/confirm` · `GET /login/settings` |
| Password | `POST /forgot-password` `/reset-password` `/resend-activation-email` |
| User 2FA | `GET /users/me/2fa` · `POST .../2fa/email/send-code` `/enable` `/disable` · `POST .../2fa/authenticator-app/setup` `/enable` `/disable` · login-time `POST /2fa/email-code` `/2fa/verify` `/2fa/cancel` · admin reset `DELETE /users/{username}/2fa` |
| Tokens | `GET /access-token/fetch-to-cookie` · `PUT /access-token/renew` · `DELETE /access-tokens` · `GET /socket-access-token` |
| Sessions | `POST /login/user-sessions` (create) · `GET /user-sessions` · `POST /user-sessions/logout` `.../{userSessionId}/logout` · `GET /user-session/revoked-reason` |
| Inbound SSO | `GET /{providerName}/oauth20-url` `/sso-url` |
| CLI | `POST /cli/token` `/cli/me/token` |
| OIDC client mgmt (user) | `GET /sso/user/audit-logs` · `POST /sso/user/clients` · `GET/PUT/DELETE /sso/user/clients/{clientId}` · `GET/POST .../redirect-uris` · `DELETE .../redirect-uris/{redirectUri}` |

### Admin auth API — 21

`GET/POST /admin-access-tokens` `[/add]` · `PUT/DELETE .../{id}` · `POST .../{id}/details` · `GET /admin-sso/context` · `GET /admins/me/2fa` + email/authenticator-app setup-enable-disable mirror · `DELETE /admins/{username}/2fa` · `PUT /admins/{username}/allow-auto-renewal-access-token` · settings: `PUT /settings/admin-sso` `/auth20` `/jwt` `/regular` `/sso` `/oauth20/save` `/{providerName}` + DELETE · `POST /settings/jwt/private-key/random` · provider admin: `PUT /settings/admin-sso-providers/save` + `{providerName}` PUT/DELETE · `PUT /settings/user-sso-providers/save` + same · `PUT /settings/allow-login-by-fields` `/register-required-fields`

### OIDC server — user lane (`/ezylogin/sso/user/`) — 11

`GET /.well-known/openid-configuration` `/.well-known/jwks.json` · `GET /oauth2/authorize` · `POST /oauth2/token` `/introspect` `/par` `/revoke` · `GET /oauth2/userinfo` `/jwks` `/logout` · `GET /consent` + `POST /consent/approve`

### OIDC server — admin lane (`/ezylogin/sso/admin/`) — 12

Same complete surface + `GET /sso/admin/login` (the federated admin login entry) + `GET /sso/admin/callback/{providerName}`.

### SSO callbacks + UI — 8

`GET /callback/{providerName}` `/sso/callback/{providerName}` · `GET /cli/authorize` + `POST /cli/authorize/approve` · admin UI pages `/ezylogin/oauth20-client-ids` `[/add]` `/{id}` `/edit` · settings pages ×8 (regular/sso/oauth20/google/facebook/ezyplatform/admin-sso/sso-providers)

---

## Entity model — 6 tables (66 cols)

**`ezylogin_user_sessions`** (21 cols) — the session record: `user_type/user_id` polymorphic identity, `access_token_id` + **`access_token_hash`** (tokens hashed at rest — correct), full device fingerprint (`login_device_id/type/name`, `user_agent`), **geo** (`login_country_code/location/latitude/longitude/accuracy`), `revoked_reason`/`revoked_at`. → Sessions are first-class security objects, not just token rows.

**`ezylogin_oauth20_client_ids`** (14) — registered OIDC clients: `target`, `client_type`, `approval_prompt`, `application_type`, `application_id`, polymorphic ownership (`owner_type/owner_id` — clients can belong to users or other entities).

**`ezylogin_oauth20_client_id_redirect_uris`** (5) — per-client redirect URI whitelist.

**`ezylogin_oauth20_users`** (8) — federated-user records per client: `oauth20_client_id` + `admin_id`/`user_id` + `code` — tracks which platform identities have authorized which clients (the consent state).

**`ezylogin_oauth20_user_access_tokens`** / **`_refresh_tokens`** (10 each) — issued token material: `token` + `oauth20_client_id` + `oauth20_user_id` + expiry (`expired_in_seconds`, `expired_at`); refresh tokens carry the authorization `code` linkage.

**Relationships:** client 1—N redirect-uris; client 1—N oauth_users; oauth_user 1—N access/refresh tokens. User sessions link to `access_token_id` (core token table). All logical references, platform-standard no-FK style.

## Integration surfaces

- **OIDC discovery** — standard `.well-known` endpoints mean off-the-shelf OIDC client libraries can integrate without custom code.
- **CLI device flow** — `cli/authorize` browser-approval pattern; the automation-friendly path (used by ezy CLI/skills).
- **Inbound federation** — google/facebook/ezyplatform providers configurable; admin SSO separate.
- **JWT settings** — key rotation endpoint supports operational key hygiene.
- **Events:** `ezylogin_renew_admin_access_token` appender verified STARTED by default (token auto-renewal active).

## Composable behaviors

- **The identity substrate for everything**: every plugin's user-auth APIs depend on ezylogin sessions/tokens. Web user tokens observed TTL ~7 days.
- **ezyaccount** builds org membership on top of ezylogin identities.
- **Cross-instance federation**: the OIDC server + the `ezyplatform` inbound provider means **one EzyPlatform instance can be the identity provider for other EzyPlatform instances** — the federation pattern for multi-instance operators (composes with `sites` fleet management).
- Socket lane authentication has a dedicated token type (`/socket-access-token`) — realtime services auth through ezylogin.

## Known gaps

- Token scope model (OQ-009 residual) — what scopes/claims user tokens carry.
- Brute-force protection / lockout — no evidence either way; security-relevant ❓.
- Password policy — unextracted ❓.
- Geo data source for login_location (ip resolution service?) — unextracted ❓.

## Evidence log — 2026-11-30

1. Live registration: `POST /ezylogin/api/v1/register` → 200, token INACTIVATED; DB-activated (no SMTP in sandbox), login → ACTIVATED; response tokens masked.
2. `/login/settings` → `{"activationRequired":true,"allowLogoutOtherDevicesOnLogin":true}`.
3. Complete route extraction: 143 route lines incl. both OIDC server surfaces with `.well-known` discovery.
4. Schema extraction: 6 tables / 66 cols — session geo-fingerprinting + hashed token storage confirmed.
5. `ezylogin_renew_admin_access_token` appender STARTED by default.
---

## Lane-B artifact refresh — 2026-12-10 (bytecode diff)

`ezylogin 0.4.9` is 0.4.8 plus exactly the 2FA re-encryption machinery: `AdminTwoFactorSecretReEncryptor` and admin/user meta repositories. Artifact decompilation shows TOTP authenticator secrets in meta keys participate in platform key rotation, so key rotation must run the re-encryption pass or users can be locked out of 2FA. The release also makes the privacy surface explicit: `ezylogin_user_sessions` stores per-session IP/user-agent plus `decimal(9,6)` latitude/longitude (~0.1m precision) and location accuracy. Migration risk is real (PK/index surgery and dropped `refresh_token` column; no down-migration). PAR/OIDC endpoints are present, but token-at-rest format in OAuth token tables still needs verification. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#11-ezylogin).


[Back to the plugin index](README.md)
