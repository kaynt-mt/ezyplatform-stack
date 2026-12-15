# Admin credential lifecycle — creation, reset and recovery (2026-12-15)

Verification of the complete admin credential story on EzyPlatform `1.6.3`:
how the first admin is created, what exists when a password is forgotten, and
which recovery paths actually work — with artifact (bytecode) evidence plus
end-to-end runtime rehearsal on the sandbox including a real SMTP capture.

Sandbox: `ezyblog-sandbox` (admin `127.0.0.1:19090`, web `127.0.0.1:18080`),
core `1.6.3`, ezymail `0.3.4`, ezylogin `0.4.9`.

## Verdict

| Lane | Question | Answer |
|---|---|---|
| First admin | Supported? | Yes — `/setup-admin` wizard; **unauthenticated until the first super admin exists**, then 302 → `/` |
| Admin self-service forgot-password | Supported? | **No.** No link on the admin login page, no unauthenticated endpoint anywhere in the admin lane (artifact) |
| Admin-to-admin reset | Supported? | **Yes, three ways** — direct password set (no old password), generated reset URI (email-independent), emailed reset link (needs mail plugin + SMTP) |
| Sole-super-admin loss | Supported? | **Only via database** — the upstream `ezyplatform-reset-admin-password` skill (BCrypt `$2a$10`) is the official recovery |
| User-lane forgot-password | Supported? | Yes via ezylogin, but **delivery depends entirely on ezymail SMTP** — end-to-end now proven with a real SMTP mock |

## 1. First-admin creation — `/setup-admin`

Artifact (`AdminSetupController`, `ezyplatform-admin-0.0.2.jar`):

- `GET/POST /setup-admin` renders the first-admin form (`username`, `email`,
  `password`) while **no admin exists**; once one exists it returns
  `Redirect.to("/")`.
- Runtime-verified: `GET /setup-admin` → `302 → /` on an instance that already
  has admins.

Operational meaning: the window between "container healthy" and "first admin
created" is unauthenticated — anyone who reaches the admin URL first becomes
the super admin. On internet-facing deployments create it immediately (see
`dokploy-deployment.md`).

There is **no env-var/image-level way to pre-seed an admin** — creation is
always through `/setup-admin` (manually or programmatically, e.g. the upstream
installer's `setup_admin()` POST).

## 2. No self-service admin forgot-password

Artifact-verified absence:

- `admin/resources/templates/authen/login.html` contains no forgot/reset link —
  confirmed both in the template and on the rendered page (runtime grep:
  `forgot`/`reset-password` absent).
- The admin API/view controllers contain **no** unauthenticated
  forgot-password endpoint; every reset route requires either a valid token
  (`/admins/{username}/reset-password`) or an authenticated caller with
  `admin_management` feature.

## 3. Admin-to-admin recovery (in-app, three lanes)

All in core (`AdminApiAdminsController`), all gated by `admin_management`:

| Endpoint | Effect | Runtime-verified |
|---|---|---|
| `PUT /api/v1/admins/{username}/update-password` | Sets a new password **without** the old one when the caller can access `generate-reset-password-uri`; sends a "your profile was updated" mail if a mail plugin exists | `204`, new password login `200` |
| `POST /api/v1/admins/{username}/generate-reset-password-uri` | Returns the reset link as `text/plain` — **no email needed**; hand it over out-of-band | `200` + URI; link used end-to-end below |
| `POST /api/v1/admins/{username}/request-reset-password` | Creates the token and **emails** the link via the mail plugin | `204`; real email captured via SMTP mock |

The reset link itself (`GET/POST /admins/{username}/reset-password?token&tokenExpiredAt`)
is unauthenticated but token-gated.

### Token custody — sound design

- Stored as `SHA256(token + tokenExpiredAt)` in `ezy_admin_meta` — **not
  plaintext**, so DB-read does not expose a usable token.
- Single-use: success clears the meta row and removes admin access tokens.
- Runtime matrix (live): correct token `200`+login-works; reused token fails
  (old password keeps working); garbage token fails; past `tokenExpiredAt`
  fails; **tampered** `tokenExpiredAt` fails (hash covers the expiry).

### Email lane end-to-end proof (first in corpus)

Configured ezymail SMTP → local `aiosmtpd` capture, triggered
`request-reset-password`, captured a real `Subject: Reset your password` mail
carrying the reset link, then used that emailed link to reset and log in —
full loop verified.

### The silent-drop trap

With **no mail plugin provider reachable**, `request-reset-password` still
returns `204` while `AdminMailServiceProxy` only logs
`there is no mail plugin, please install one` — nothing reaches the user.
Similarly, without SMTP configured the mail lands in ezymail as `SEND_ERROR`.
The HTTP status gives the caller **no delivery signal** — always verify mail
works before relying on the email lane.

## 4. Sole-super-admin loss — DB reset is the only path

If the only super admin loses the password, every in-app lane requires an
already-authenticated admin — so recovery is out-of-band only:

- The upstream **`ezyplatform-reset-admin-password`** skill (shipped with the
  official skill set) rewrites `ezy_admins.password` with a BCrypt `$2a$10$`
  hash — the same format the platform writes — clears login failures and old
  sessions, and works inside Docker via the container/volume. Its own
  description states there is no working forgot-password email for admins.
- Anyone with DB-write access can equivalently mint a new BCrypt hash.
  `AdminMailServiceProxy`/`ezy_admin_meta.resetPasswordToken` offers no
  shortcut: admin reset tokens are SHA256'd (not reversible), and no
  self-service endpoint exists.

## 5. User lane (ezylogin `0.4.9`) — forgot-password exists but is delivery-bound

Artifact: `WebApiAuthenticationController` exposes
`POST /ezylogin/api/v1/forgot-password` and `/reset-password`;
`WebLoginMailService` hard-depends on `ezymail`'s `WebMailDeliver`
(`module.properties`: `dependencies=ezyarticle,ezymail`). There is no fallback —
no SMTP configured means the token is still generated and stored but the mail
never leaves (later `SEND_ERROR`).

Runtime-verified end-to-end with real SMTP capture:

| Step | Result |
|---|---|
| `forgot-password` existing email | `204`, real email captured (`Subject: Reset Your Password`, link `reset-password?uuid=…&token=…`) |
| `forgot-password` absent well-formed email | `204` — non-enumerating |
| `forgot-password` malformed email | `400 {"email":"invalid"}` |
| `reset-password` correct uuid+token | `204` — password changed |
| Reuse same token | `404 {"forgotPasswordToken":"notFound"}` |
| Garbage token | `404` |

**Custody weakness (artifact + DB-verified):** the user token is a 64-char
**plaintext** value in `ezy_user_meta.forgotPasswordToken` — DB-read exposes an
active reset token (unlike the admin lane's SHA256 custody). Regeneration
overwrites, success clears, and a successful reset invalidates the old access
token.

## 6. Docker restart trap discovered during rehearsal

Restarting the admin app inside the container the naive way silently drops
**all** admin-plugin APIs:

- `admin/start-service.sh` takes the plugin classpath as `$1`; running it bare
  yields a classpath without `admin/plugins/*/lib/*` → plugin routes never
  register (verified: 0 `/ezymail/api/*` mappings, HTML catch-all on every
  plugin API) — including the mail sender, so `request-reset-password`
  silently 204-drops.
- Correct restart: `cd /app/ezyplatform && bash cli.sh "restart admin"` (the
  CLI enumerates plugins), or `bash admin/restart-service.sh "<plugin
  classpath>"` from the ezyplatform home, not from `admin/`.
- First boot after a VM/compose restart can also race MySQL (admin JVM dies
  with a socket error if the DB is not ready) — check `logs/admin-console.log`
  rather than trusting the healthcheck alone.

## Open residuals

- Whether `request-reset-password`'s 204 is reachable without `admin_management`
  for *another* admin's account was not probed (permission matrix
  assumed from annotation only).
- `getAdminResetPasswordTokenExpiredInDay` default value unextracted (expiry
  observed ≈ 1 day in generated URIs).
- The `fixturevictim` sandbox user's password was changed during rehearsal;
  it is a throwaway fixture (value intentionally not recorded here).

*Evidence class: artifact (CFR decompile of `ezyplatform-admin-0.0.2.jar`,
`ezymail-sdk-0.3.4.jar`, ezylogin `0.4.9` sources) + runtime-confirmed
(sandbox HTTP + real SMTP capture + DB reads). No independent cross-check
(child-lane quota).*
