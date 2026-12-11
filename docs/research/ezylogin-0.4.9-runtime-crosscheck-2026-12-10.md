# Ezylogin 0.4.9 runtime cross-check — 2026-12-10

Status: DONE_WITH_CONCERNS. Runtime probes ran only in the disposable sandbox at `127.0.0.1:18080`/`19090`; no real OAuth provider, real email delivery, production identity data, destructive host operation or secret value was used. Token values were handled internally and are intentionally absent. No independent lane evidence exists; parent spot-checked raw responses/database state.

## Runtime-confirmed positive controls

1. Password/open-register validation still enforced core constraints despite open-register not invoking the plugin request validator itself: empty password → `400 password.required`, one-character password → `400 password.invalid`, invalid email → `400 email.invalid`, overlong username → `400 username.invalid`.
2. `/forgot-password` does not directly reveal absent accounts: absent well-formed email and existing-email requests both return 204-shaped behavior; malformed email returns 400. This positive non-enumeration control is defeated in practice by the separate exact `/users/contains` oracle.
3. Correct forgot/reset flow is single-active/single-use in practice: regeneration overwrites the token, correct reset clears it, wrong or reused token returns 404. Password reset invalidated the old access token.
4. TOTP setup generates a 20-byte/Base32-shaped 32-character secret and stores pending/enabled values encrypted-shaped in meta (`meta_text_value` length 88, not plaintext). Correct setup enable returned 204; wrong code returned `400 {"code":"invalid"}`.
5. TOTP login partition is real: after enable, password login returned 200 with `accessTokenStatus=WAITING_2FA`; that waiting token could not call normal authenticated APIs (`401 token.waiting2fa`). Correct TOTP verify returned `ACTIVATED_2FA`; wrong verify returned 400.
6. TOTP anti-reuse is timestamp/step based in artifact and runtime did not accept replay against the already-consumed waiting token (`400 token.notWaiting2fa`). This proves token-state rejection, not a full fresh-login cryptographic replay matrix.
7. OIDC discovery/JWKS/userinfo/introspection/revocation endpoints are real. Wrong client secret failed, correct authorization-code exchange succeeded, userinfo returned scoped claims, access-token revocation made userinfo fail and introspection return `active:false`; refresh-token revocation blocked later refresh grants.
8. CLI artifact validation remains strong, but no end-to-end browser approval was replayed in this pass; treat CLI as artifact-strong plus prior evidence, not a fresh full success proof.
9. Access/session token custody is mixed: user session rows store only SHA-256 token hashes, not raw web access tokens.

## Runtime-confirmed defects and corrections

1. **Anonymous account enumeration is exact and unauthenticated.** `POST /ezylogin/api/v1/users/contains` returned exact booleans for username/email/phone fixtures and false for absent/empty values. The controller has no auth, validation, CAPTCHA or rate-limit visible.
2. **Open-register default is off; enabling it creates durable ACTIVATED users.** Empty-request probe returned 403 while disabled. Once enabled, registration returned usable access tokens and activation was immediate. Duplicate/blank collision emails are randomized to generated `@localhost.com` values while original contact data is stored in meta.
3. **Anonymous registration is disabled by default.** Empty probe returned `403 {"anonymousRegister":"notAllowed"}`. Artifact proves that enabling it returns random usable username/password and creates durable ACTIVATED users.
4. **Password brute-force lockout is effectively absent by default.** Seven wrong-password attempts did not block. Existing core evidence shows the optional lockout machinery works when explicitly enabled, but it leaks exact counters/thresholds and can lock out even the correct password; this pass only reconfirmed the stock default-off posture.
5. **Default repeated password logins reuse the same access token.** Renewal extends rather than rotates the token. Enabling always-save-session produced only one session row for two user agents because both logins shared the same token hash. Device/session inventory is therefore not one-row-per-login in the default policy path.
6. **Deleting access tokens leaves session residue in the default policy path.** `DELETE /access-tokens` removed token rows and made old tokens return 401, but the corresponding `ezylogin_user_sessions` row remained ACTIVATED/unrevoked. Artifact shows logout-driven session revocation is intentionally skipped unless single-device policy is enabled.
7. **Session geo/device fields are not active in the normal login writer.** Runtime rows contained IP/user-agent only; artifact has no normal writer for latitude/longitude/country/device fields. Geo-awareness is schema-capable, not current behavior.
8. **Enabling 2FA does not invalidate pre-existing fully activated tokens.** A token issued before TOTP enablement remained able to call authenticated APIs after enablement, alongside the newer `ACTIVATED_2FA` token. This is a session-confinement gap even though new password logins correctly require TOTP.
9. **Browser OIDC authorization codes are persistent and replayable.** Repeated authorize calls for the same client/user returned the same code. The same code succeeded in token exchange twice; both exchanges returned the same access token and same refresh token.
10. **Browser OIDC tokens are plaintext at rest.** Exact database equality checks confirmed plaintext-shaped storage for the authorization code, access token and refresh token. Access-token TTL was 300 seconds; refresh-token TTL was 31,536,000 seconds.
11. **Browser OIDC does not use PKCE.** No code challenge/verifier exists in the authorize/token browser lane. Client secret and redirect URI are validated, but public-client/browser authorization-code protection is absent.
12. **Refresh tokens are reused, not rotated.** Two refresh grants succeeded with the same refresh token and returned the same access token while it remained unexpired. Revocation works, but theft exposure lasts until revocation/expiry.
13. **PAR is unusable in 0.4.9 for two independent reasons.** Runtime matrix: `responseType=code` or `CODE` returned `400 responseType.invalid`; `responseType=token` was accepted and returned a request URI with typo key `expires_ins`; using that PAR in authorize immediately returned `400 {"requestUri":"expired"}`. Unauthenticated PAR returned 401.
14. **PAR creation does not require client ownership/secret.** Any authenticated fixture user could create a syntactically accepted PAR for the fixture client when using the incorrectly accepted `token` response type. Successful authorization is blocked by the PAR expiry/response-type defects, so this is a trust-model defect rather than a proven end-to-end exploit chain in 0.4.9.
15. **OIDC discovery is broader than actual default client authorization.** Discovery advertises `openid,email,profile`, but a fresh client with no scope meta rows accepts only `email` (or blank, normalized to email) and rejects `openid`.
16. **Issuer is configuration-sensitive.** Sandbox discovery emitted issuer root `http://localhost:8080/ezylogin/sso/user` while runtime was `127.0.0.1:18080`; deployments must set web/issuer URL correctly or tokens/discovery become operationally inconsistent.
17. **Cookies lack modern browser defenses.** With socket tokens enabled, login emitted access/socket token cookies with `Path`, `Expires`, `Max-Age`, but no `Secure`, no `SameSite`; artifact confirms socket token cookies are non-HttpOnly and web cookie HttpOnly is configuration-dependent/default-off in this runtime. Do not expose this over plaintext HTTP or untrusted browser script contexts.
18. **Inbound non-SSO OAuth state is artifact-confirmed unsafe.** `/ezylogin/callback/{provider}` uses callback `state` only as a post-login return URL and does not compare it with server-generated state. No external provider runtime rehearsal exists; this is bytecode-decisive, not runtime exploit proof.
19. **Swagger/integration documentation is incomplete.** Shipped swagger contains only 10 web paths/operations and omits most 0.4.9 routes.

## Runtime matrix summary

| Probe | Result |
|---|---|
| `/users/contains` anonymous exact oracle | confirmed |
| open-register disabled / enabled | 403 off; activated durable user on |
| anonymous register default | 403 |
| weak/blank open-register validation | rejected 400 |
| wrong-password repeated attempts | no lockout after 7 |
| default repeated login token | same token reused |
| always-save sessions with two UAs | one row because same token |
| delete all access tokens | tokens 401; session row still ACTIVATED |
| TOTP setup/enable/login/verify | positive end-to-end |
| pre-existing token after TOTP enable | still valid |
| OIDC bad redirect/response type | 400 invalid |
| OIDC repeated authorize | same code |
| OIDC same-code token exchange twice | both 200, same access/refresh |
| OIDC refresh grant twice | both 200, no rotation |
| OIDC revoke access/refresh | positive enforcement |
| PAR `code` / `token` / use | `code` rejected; `token` accepted; use expired |
| cookies Secure/SameSite/socket HttpOnly | absent/non-HttpOnly; modern-browser Lax-by-default nuance documented in security-hardening |

## Limits

No external Google/Facebook/EzyPlatform provider was configured, no real email delivery occurred, no admin-lane OIDC end-to-end exchange was replayed, no key-rotation rehearsal was run, no distributed deployment or proxy/IP-spoof matrix was tested, and no fresh-login TOTP replay matrix was completed after the first consumed waiting token.
