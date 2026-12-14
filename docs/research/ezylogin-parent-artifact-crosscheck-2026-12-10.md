# Ezylogin parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY / DONE_WITH_CONCERNS. No independent lane evidence exists because child-session creation remained unavailable with `out_of_quota`. This report is a raw artifact cross-check, not publishable truth by itself; decisive claims were integrated only after parent comparison with runtime evidence.

## Artifact inventory and release delta

- 0.4.9 zip sha256 `2d4f94798232a8f3ddb087cd48202e840e73f07fdaed6de8eb24503b8ba9a642`.
- 0.4.8 zip sha256 `8864640d686301d676b64bc94eca01e8f10dc50252df9a6c99c7f58bb5c96283`; 0.4.7 zip sha256 `7e228c8232a23104a8f54b80ee9b0995f85dd320bf48a83af7bc2d34a5cc0f81`.
- Runtime modules are web/admin `0.4.9`; dependencies exactly `ezyarticle,ezymail`; Java target `1.8`.
- Jar sha256/class counts: admin plugin `de3b0dfebd361d46e79d1b227ac03be0f7da82218dcdd2d0202ce1017e0642d6` / 154 classes; web plugin `f1a4ae89954cbb1fb9bd2194577f83e2cf61b0ecb8b50a30c75ea46746c665c1` / 144; SDK `fda2e9dc4d2785b5594858ce0aeb9dfb053b77f16eca1cc01849e3d934bee805` / 163, byte-identical in admin and web copies.
- Normalized class-bytecode comparison: 0.4.7→0.4.8 has **zero class-bytecode differences** in SDK/admin/web. 0.4.8→0.4.9 adds exactly three admin classes and no web/SDK class-bytecode differences: `AdminTwoFactorSecretReEncryptor`, `AdminEzyLoginAdminMetaRepository`, `AdminEzyLoginUserMetaRepository`.
- The 0.4.9 release is therefore a narrow encryption-maintenance release. `AdminTwoFactorSecretReEncryptor` batch-walks admin/user meta keys `ezylogin2faAuthenticatorAppSecret` and `ezylogin2faAuthenticatorAppPendingSecret` in pages of 100 and rewrites each nonblank `meta_text_value` through the core `AdminEncryptedValueReEncryptor`.
- Annotation scan of 0.4.9 decompiled controllers: 53 admin API method handlers + 22 admin view handlers; 49 web API method handlers + 16 web view handlers. Counts are annotation-level inventory, not a guarantee that every page is reachable under every theme/config.
- Shipped `swagger.yaml` is stale/incomplete: only 10 paths/operations, while the controller annotation scan sees 49 web API handlers. Do not use it as the integration inventory.

## Schema and migration boundary

Runtime schema after activation: exactly 6 `ezylogin%` tables / 66 columns:

- `ezylogin_oauth20_client_ids` 14
- `ezylogin_oauth20_client_id_redirect_uris` 4
- `ezylogin_oauth20_users` 8
- `ezylogin_oauth20_user_refresh_tokens` 10
- `ezylogin_oauth20_user_access_tokens` 10
- `ezylogin_user_sessions` 20

Four SQL scripts ship: `scripts.sql`, `alter_oath_tables.sql` (upstream spelling), `alter_user_sessions_add_user_id_created_at_index.sql`, `user_session.sql`.

Migration is not a harmless additive-only lane:

- `alter_oath_tables.sql` performs primary-key surgery on redirect URIs/access/refresh tokens, renames token identifier columns, drops old indexes, drops `refresh_token` from access tokens after backfilling `refresh_token_id`, and adds broad composite indexes.
- Fresh `scripts.sql` already contains the final migrated shape, so the alter script is legacy-upgrade/noise-sensitive rather than a universally idempotent migration.
- `user_session.sql` creates a privacy-sensitive table containing IP address, user agent, device metadata fields, country/location text, `decimal(9,6)` latitude/longitude and location accuracy.
- No down migration ships. Backup and rehearsal are mandatory before a real 0.4.x upgrade.

## Security-relevant artifact facts

1. Browser OIDC authorization codes are persistent reusable rows, not one-time expiring codes. `getOrGenerateUserAuthCode` returns the existing row for the same client/admin/user tuple. The table has no expiry column.
2. Browser OIDC token exchange validates client id+secret and redirect URI, but does not invalidate the code. Runtime integration must therefore test replay rather than assume single use.
3. Browser OIDC authorization codes, access tokens and refresh tokens are stored in plaintext-shaped 64-character values in their token tables; session access tokens are separately SHA-256 hashed in `ezylogin_user_sessions`.
4. Browser OIDC has no PKCE parameters in the authorize/token path.
5. Refresh-token grant is reusable and returns existing unexpired access/refresh material rather than rotating it.
6. PAR has two independent implementation defects: response-type validation is inverted (`code` rejected, non-code accepted), and the PAR lifetime seconds value is compared directly with epoch milliseconds, making a correctly created request effectively expired immediately.
7. PAR creation is authenticated-user based and validates client/redirect shape but not client secret or ownership of that client by the calling user. Because PAR is broken upstream of successful authorization, exploitability is currently bounded; the trust model is still wrong if the response-type/expiry defects are fixed in isolation.
8. OIDC discovery advertises `openid,email,profile`, but a newly created client with no scope meta rows falls back to only `email`; runtime matrix must not conflate discovery with per-client authorization.
9. Inbound OAuth `/ezylogin/callback/{provider}` treats `state` only as a return URL after provider verification; no server-generated OAuth state is stored or compared. The SSO callback lane (`/ezylogin/sso/callback/{provider}`) does carry a nonce cookie and validates it. These lanes must not be conflated.
10. CLI device flow is much stronger: exact loopback host allowlist, required state, 43-character challenge shape, mandatory `S256`, verifier length/pattern validation, `MessageDigest.isEqual`, exact redirect URI equality, owner activation check, and remove-before-validate semantics.
11. TOTP uses 20 random bytes from `SecureRandom`, Base32 secret material, encrypted meta values, last-timestep anti-reuse, five-minute email-code expiry, five failure threshold and 15-minute repeated-failure block. Runtime must verify end-to-end behavior before positive claims.
12. Forgot-password tokens are stored as plaintext meta values, overwritten per generation, compared using normal string equality, and have no expiry timestamp in ezylogin code. Reset clears the token.
13. Web access-token cookies have no Secure or SameSite attributes in artifact code; socket cookies explicitly pass `false` for HttpOnly. Web access-cookie HttpOnly is configuration-dependent. No cookie encryption exists. Modern browsers generally default absent-SameSite cookies to Lax, but that is browser compensation rather than server hardening.
13a. Existing verified core evidence shows `ezy_user_access_tokens.token` and `ezy_admin_access_tokens.token` store exact bearer values. Ezylogin session rows hash access tokens, but the authoritative core token tables remain plaintext-equivalent.
13b. SSO audit-log builders call `.status("success").status("from ...")`; the second call overwrites the first in the inspected model chain, so audit rows can lose the logical success/failure status while retaining IP/user-agent/source text. Treat this as artifact-confirmed audit-quality risk pending runtime row inspection.
14. Anonymous registration creates durable activated users and returns username/password directly when enabled. Open registration bypasses activation by design when enabled.
15. `/users/contains` is anonymous, unvalidated and has no visible rate limit/CAPTCHA in the controller.
16. Session schema has device/geo columns, but the normal login service writes only IP/user-agent. No artifact writer for latitude/longitude/country/device fields was found in ezylogin code; do not describe geo-awareness as active behavior.
17. Login access-token reuse means repeated default logins reuse one token; session creation checks existing token hash and therefore does not create one row per browser/device in the default policy path.
18. Single-device policy changes the flow materially: it revokes/expels old sessions and creates a new access token rather than reusing the existing one.
19. `DELETE /access-tokens` deletes access-token rows but leaves corresponding session rows in the default DISABLED single-device policy path because logout-driven session revocation is guarded by that policy.
20. Regular settings require URI fields, so `{}` is rejected; however primitive booleans in otherwise valid submissions still reset omitted toggles to false. SSO settings use primitive longs and can zero TTLs in sparse updates.

## Boundary classifications

- Runtime-confirmed: see the runtime matrix/report; artifact alone does not prove exploitability.
- Artifact-confirmed but not runtime-proven: inbound provider state behavior, admin lane symmetry, encryption key-rotation trigger, exact sparse-settings blast radius, and geo/device writers.
- Refuted stale claims: geo-aware session behavior is schema-capable but not active in the normal login writer; OIDC is not a correct modern PAR implementation in 0.4.9 because PAR is effectively unusable; swagger.yaml is not complete.
