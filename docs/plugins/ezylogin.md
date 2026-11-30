# ezylogin

Authentication and identity: registration, login, 2FA, OAuth2/SSO (both client and **server**), tokens, sessions.

- **Marketplace version on core 1.6.1:** `0.4.8` · **Verified:** 2026-11-30 on sandbox (deps ezyarticle, ezymail).
- **Method:** dev-first — including a live register+login flow.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Registration + login | ✅ live-tested | `POST /ezylogin/api/v1/register` → 200 with accessToken fields; `POST /login` → 200. **Response tokens are masked** (`***...suffix`) — the real token must be taken from the login flow's cookie session or the DB; plan automation accordingly |
| Email activation flow | ✅ | `activationRequired:true` in `/login/settings` by default; `POST /resend-activation-email`; activation required before token becomes ACTIVATED (observed: fresh user token `INACTIVATED` until user activated) |
| **2FA** | ✅ routes | `/2fa/email-code`, `/2fa/verify`, `/2fa/cancel` — email-code two-factor built in |
| Password recovery | ✅ routes | `/forgot-password`, `/reset-password` |
| **Token lifecycle** | ✅ routes | `PUT /access-token/renew`, `DELETE /access-tokens` (partially answering OQ-011 — renewal/revocation exist), `GET /access-token/fetch-to-cookie`, `GET /socket-access-token` |
| **SSO/OAuth2 client** | ✅ routes | `GET /{providerName}/oauth20-url`, `/{providerName}/sso-url` — pluggable external providers (Facebook settings seen in admin UI) |
| **OAuth2 server (the platform AS an identity provider!)** | ✅ routes | admin-lane: `/ezylogin/sso/admin/oauth2/authorize`, `/token`, `/introspect`, `/jwks`, `/userinfo`, `/par`, `/revoke`, `/logout` — **a complete OAuth2/OIDC authorization server**. Plus user-side client management `/sso/user/clients/{clientId}` CRUD + redirect-uris. This means other applications can federate identity against an EzyPlatform instance — a major architectural surface |
| **CLI token flow** | ✅ route | `POST /cli/token` — the device-authorization-style flow the ezy-* skills use (browser-approve → CLI receives token) |
| Anonymous registration | ✅ route | `/anonymous/register` — guest-account pattern |
| Open registration | ✅ route | `/open-register` — registration without full profile requirements |
| Session management | ✅ routes | `/login/user-sessions` + per-session logout; `allowLogoutOtherDevicesOnLogin` setting observed in login/settings response |
| Admin token management | ✅ verified earlier | named tokens with type/status, auto-renewal appender `ezylogin_renew_admin_access_token` observed STARTED in the data-appenders list |
| Scale | measured | 6 tables, 43 admin API routes, 84 total admin routes |

## Integration surfaces

- **Web APIs** under `/ezylogin/api/v1/` — the end-user auth surface for any client.
- **Admin APIs** under `/ezylogin/api/v1/` (admin lane) — provider settings, OAuth client registrations, token administration.
- **OAuth2/OIDC server endpoints** — federation surface: external apps can use an EzyPlatform instance as their identity provider. Jwks/par/introspect present → modern OIDC feature level.

## Known gaps

- OQ-011 residual: exact token scopes model for user tokens — routes exist; scope semantics undocumented.
- Which external OAuth providers have ready configurations — Facebook seen; others unverified.

## Evidence log — 2026-11-30

1. Live registration: `POST /ezylogin/api/v1/register` → 200, token status INACTIVATED; after DB activation (sandbox shortcut), login → ACTIVATED token.
2. `/ezylogin/api/v1/login/settings` → `{"activationRequired":true,"allowLogoutOtherDevicesOnLogin":true,...}`.
3. Route inventory from live web/admin logs (all routes above).
4. `ezylogin_renew_admin_access_token` appender observed in STARTED state (one of the few on-by-default appenders).

[Back to the plugin index](README.md)
