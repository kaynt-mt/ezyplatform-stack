# ezylogin

Authentication and identity substrate — registration/login, password reset, optional anonymous/open registration, web and socket access tokens, 2FA, session inventory, CLI device authorization, inbound OAuth/SSO federation, and two OIDC-shaped provider lanes for users/admins.

- **Marketplace version verified:** `0.4.9` on core 1.6.x · dependencies `ezyarticle,ezymail` · Java 8 bytecode.
- **Deep evidence:** [ezylogin deep-dive 2026-12-10](../research/ezylogin-deep-dive-2026-12-10.md), [runtime cross-check](../research/ezylogin-0.4.9-runtime-crosscheck-2026-12-10.md), [artifact cross-check](../research/ezylogin-parent-artifact-crosscheck-2026-12-10.md).
- **Verification:** parent-only artifact + disposable-sandbox runtime; no independent lane evidence exists because child-session creation hit quota.

> **Operational verdict:** broad and useful, but **not safe to treat as a production-grade OAuth/OIDC provider or brute-force-resistant identity boundary without compensating controls**. The strongest lane is CLI device authorization; the weakest decisive lane is browser OIDC.

## What is real and positive

- Registration/login/reset routes are real. Core validation still rejects blank/short passwords, malformed email and invalid/overlong username even in open-register.
- Forgot-password does not directly reveal whether a well-formed email exists; reset tokens are overwritten, cleared after success, and successful reset invalidates the old access token.
- **End-to-end delivery proven (2026-12-15):** with ezymail SMTP configured, `POST /ezylogin/api/v1/forgot-password` produced a real captured email carrying `reset-password?uuid=…&token=…`; `reset-password` accepted it (`204`), rejected reuse and garbage tokens (`404`). Without a mail provider the token is still generated and stored but the mail never leaves — the `204` response gives no delivery signal. Delivery hard-depends on ezymail (`module.properties: dependencies=ezyarticle,ezymail`).
- **User-token custody is weaker than the admin lane:** the user forgot token sits **plaintext** (64-char) in `ezy_user_meta.forgotPasswordToken` — DB-read exposes an active token; admin reset tokens are SHA256-hashed instead.
- **No admin-side forgot-password exists:** ezylogin's forgot/reset flow is web-user-only; admin accounts have no self-service recovery lane (see [research/admin-credential-lifecycle-2026-12-15.md](../research/admin-credential-lifecycle-2026-12-15.md)).
- TOTP 2FA works end-to-end in the sandbox: encrypted secret storage, correct setup/enable/login/verify, `WAITING_2FA` token confinement for new logins, wrong-code rejection, timestep anti-reuse design, email-code expiry/failure design.
- CLI device flow is artifact-strong: loopback-only redirect, strict state/challenge/verifier shapes, S256-only, constant-time comparison, short expiry, single-use remove-before-validate semantics.
- OIDC client/redirect validation, userinfo, introspection and revocation execute. Access-token revocation blocks userinfo; refresh revocation blocks later refresh grants.
- User-session rows store access-token hashes, not raw web access tokens.
- 0.4.9 adds TOTP-secret re-encryption machinery for core encryption-key rotation.

## Decisive risks and corrections

1. **Anonymous exact account enumeration:** `POST /ezylogin/api/v1/users/contains` returns exact username/email/phone booleans without auth, CAPTCHA or visible rate limit.
2. **Password lockout is default-off, not absent:** seven wrong attempts did not block. Existing core evidence shows optional per-account lockout works when enabled but leaks exact counters/thresholds and enables account-lockout DoS; use proxy/IP-aware rate limiting as the primary control.
3. **Browser OIDC is not modern-safe:** authorization codes are persistent, replayable, plaintext at rest and have no expiry; the same code exchanged twice successfully.
4. **Browser OIDC access/refresh tokens are plaintext at rest; refresh tokens are reusable and not rotated.**
5. **Browser OIDC has no PKCE.** Do not use it as a public-client authorization-code flow.
6. **PAR is effectively unusable in 0.4.9:** valid `code` is rejected, invalid `token` is accepted, response uses `expires_ins`, and the resulting request URI is immediately expired. Creation is also not bound to client ownership/secret.
7. **Enabling TOTP does not revoke pre-existing fully activated tokens.** Operators must revoke/delete existing sessions when enforcing 2FA.
8. **Default repeated logins reuse one access token.** Session inventory is token-centric; two user agents can collapse into one session row.
9. **Deleting access tokens does not revoke the matching session row in the default DISABLED single-device policy path**; artifact shows the revocation call is guarded by that policy, so token validity and displayed session status can diverge.
10. **Geo/device session management is schema-capable, not active normal behavior.** Normal login writes IP/user-agent only.
11. **Cookies lack Secure/SameSite in runtime; socket access-token cookies are non-HttpOnly.** Web access-cookie HttpOnly is configuration-dependent/default-off in this sandbox. Modern browsers generally compensate absent SameSite with Lax-by-default, but that is not server hardening.
12. **Open/anonymous registration are off by default but dangerous when enabled:** both create durable ACTIVATED users; open-register bypasses activation by design and anonymous registration directly returns usable random credentials.
13. **Inbound non-SSO OAuth callback uses `state` as return URL rather than server-bound CSRF state** (artifact-decisive; no external provider runtime rehearsal).
14. **Swagger is stale/incomplete:** 10 documented paths versus 49 web API method handlers in the 0.4.9 annotation scan.
15. **0.4.9 is not a broad security rewrite:** 0.4.7→0.4.8 class bytecode is identical and 0.4.9 only adds the TOTP re-encryption classes.

## Schema and integration boundary

Runtime schema is exactly 6 `ezylogin%` tables / 66 columns / no foreign keys. `ezylogin_user_sessions` has privacy-sensitive IP/user-agent/device/geo-shaped fields, but only IP/user-agent are normally populated in 0.4.9. OAuth codes/access/refresh tokens and client secrets must be treated as credential-bearing database content.

Ezylogin is a dependency boundary for nearly every user-facing plugin. Ezychat stock support code uses `/users/contains`, open-register and login directly; meeting guest registration can create anonymous users before meeting passcode validation; ecommerce/support/marketing flows inherit its activation, token-cookie and enumeration properties. Do not evaluate downstream privacy or account-security posture without this plugin's exact settings.

## Safe-use guidance

- Put rate limiting/bot controls in front of `/users/contains`, login, register, forgot-password and reset endpoints.
- Keep anonymous/open registration disabled unless the product intentionally accepts durable account creation and add external abuse controls.
- Prefer CLI device flow for operator tooling; do not expose browser OIDC as a public-client IdP until upstream fixes auth-code custody, PKCE, rotation and PAR.
- When enforcing 2FA, revoke existing tokens/sessions and verify token status after enablement.
- Treat OAuth client secrets, auth codes, access tokens and refresh tokens as plaintext-equivalent database secrets. Existing verified core evidence also shows `ezy_user_access_tokens.token` / `ezy_admin_access_tokens.token` store exact bearer values.
- Configure exact external issuer/web URL; do not rely on localhost defaults.
- Back up OAuth/user-session/meta/settings state before upgrades, key rotation or settings writes; migration performs key/index/column surgery and has no down migration.

[Back to the plugin index](README.md)
