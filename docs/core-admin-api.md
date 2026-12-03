# Core admin API — the platform's own REST surface (independent of plugins)

> **Track B — evidence / mechanism / gap.** Verified truth: answers "what does the platform actually do, verifiably?" For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

The platform core itself exposes a large REST surface on the **admin lane** that is independent of
any plugin: identity/admin management, user management, settings, media, the project/plugin
lifecycle, platform self-update, server control, and runtime introspection. This is the surface an
agent uses for almost all platform-level remote operations. **Verified 2026-12-01** by enumerating
live `/management/apis` on the dev runtime (core 1.6.1): **297 core (non-plugin) routes** out of
2097 total admin-lane routes. (For comparison: ecommerce alone contributes 424, ezyarticle 169.)

All endpoints are bearer-authenticated (`Authorization: Bearer <admin_access_token>`) unless noted.
The management/introspection family is the ground-truth source for route enumeration — always
enumerate it rather than guessing paths (the catch-all returns HTTP 200 for unmatched paths).

> This document is a capability-organized reference, not a field-by-field API spec. Route shapes
> are verified as registered; exact request/response payloads per endpoint are not individually
> reverse-engineered. Where a behavior is verified elsewhere in the corpus it is cross-referenced.

---

## Runtime introspection — `/management/*` (14 routes, the ground truth)

| Endpoint | What it gives |
|---|---|
| `GET /management/apis` | **the full route inventory** — the authoritative enumeration of every registered route (use it before drawing any presence/absence conclusion) |
| `GET /management/features` · `/feature-names` | registered feature flags (the `@EzyFeature` permission vocabulary) |
| `GET /management/health-check` · `/start-time` · `/live-time` | liveness/uptime |
| `GET /management/cpu-usage` · `/memory-usage` · `/disk-space` · `/thread-count` · `/active-threads` | resource telemetry |
| `GET /management/request-per-second` · `/response-per-second` · `/total-request` | traffic counters |

**Operational significance:** these double as a health/metrics surface for monitoring — you do not
need a separate APM for basic liveness. But note they are introspection-only; there is no REST log
tail (logs are filesystem-only — see remote-development.md).

## Server lifecycle control — the REST start/stop/restart family

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/restart` | restart the platform (or a lane — takes a target param per the corpus) |
| `POST /api/v1/stop` · `POST /api/v1/start` | stop/start |
| `POST /api/v1/enable` · `POST /api/v1/disable` | enable/disable |
| `GET /api/v1/targets/status` | lane/target status |

**This answers open question #70:** a bare platform restart **does** exist as a REST endpoint —
`POST /api/v1/restart` — independent of plugin activation. So even the "restart is shell-only"
limitation in remote-development.md has a REST escape hatch for the restart operation specifically
(though it restarts, it cannot read logs or run the build). The in-process restart scan can be lossy
(open question #62) — a full restart via ctl/cli is safer when route completeness matters.

## Identity — admins (60 routes)

The largest core domain. Admin (back-office operator) management:

- **CRUD + lifecycle:** `GET/POST /api/v1/admins[/add]`, `PUT/DELETE /api/v1/admins/{username}`, `PUT .../activate` `/archive` `/block`, simple-search.
- **Self-service (`/me`):** profile, avatar/cover, password update, **`access-token` management** (`POST /api/v1/admins/me/access-token/fetch`, `/fetch-to-cookie`, `PUT .../renew`, `DELETE /api/v1/admins/me/access-tokens`), login-tickets, socket-access-token.
- **RBAC:** `GET/PUT /api/v1/admins/me/roles`, `/permissions` (+`/version`), `GET .../me/features`; role CRUD under `/api/v1/admin/roles` + `/role-names` + per-role `features` save — **this is the granular permission model** (relevant to open question #7: roles are feature-granular).
- **Internal messaging:** admin **letters** (`/api/v1/admins/me/letters` — an internal admin-to-admin inbox) and **notifications** (`/me/notifications`) with read/unread counts.
- **Password reset:** `POST .../generate-reset-password-uri`, `/request-reset-password`.
- **Activity audit:** `GET /api/v1/admins/activities`, `/me/activities`, `/{adminId}/activities` — the admin audit trail.

## Identity — users (26 routes) + user roles

End-user (customer-facing account) management, parallel to admins but smaller:

- **CRUD + lifecycle:** `GET/POST /api/v1/users[/add]` (+`/add-many` bulk), `PUT/DELETE .../{username}`, `activate`/`archive`/`block`/`erase`. **`DELETE .../erase` is the GDPR-style erase endpoint** (see security-hardening — it is broken, T10).
- **Password:** `POST .../generate-forgot-password-uri`, `PUT .../update-password`.
- **User roles:** `/api/v1/user/roles` + `/role-names` + per-role features — separate role namespace from admins.

## Settings (60 routes) — the configuration backbone

Two families:

- **Generic settings CRUD:** `GET /api/v1/settings?limit=100000` (the `limit`-not-`size` trap is verified), `POST .../add`, `PUT/DELETE .../{id}`, `GET/DELETE .../names/{name}`. **Casing trap verified:** input is camelCase, storage is snake_case.
- **Encryption + secrets:** `GET/PUT .../encryption-key`, `POST .../encrypt` `/decrypt`, `/random-aes-key`, `/change-encryption-key`, `admin-access-token-encryption-key`, `user-access-token-encryption-key`. (See security-hardening on the JWT-key-in-settings exposure.)
- **Server/socket/web configuration:** `.../socket-configuration`, `/set-socket-properties` `/set-socket-vm-options` `/set-socket-ssl-configuration`, `/set-web-properties` `/set-web-urls` `/set-web-vm-options` `/set-admin-properties` `/set-admin-url` `/set-admin-vm-options`, `/websocket-url`, `/current-server-urls`, `/web-url`, `/website`.
- **Data appenders (the automation runtime):** `GET .../data-appenders`, `PUT .../data-appenders/{name}/start|stop|restart|reload` — **the on/off switch for every background processor** (the default-off census is in maintenance-playbook).
- **Branding/locale:** `/app-logo`, `/admin-login`, `/admin-sso-allowed-origins`, `/admin-datetime-formats`, `/web-datetime-formats`.

## Media library (18 + 9 `/me` routes)

`POST /api/v1/media/add` (multipart) + `/add-from-url`, `GET .../list`, `GET/PUT/DELETE .../{id}`, `POST .../replace` (+`/replace-history`), `/reduce-file-size`, `/restore`, **public/private toggle** `PUT .../{name}/public|unpublic`, `/contains`. The `/api/v1/me/media/*` family is the same surface scoped to the caller's own media. The `ezy-media` skill already operates this surface.

## Project / plugin lifecycle (10 routes) — the deploy surface

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/projects/upload` | upload a plugin/theme zip (multipart) — **the pure-REST deploy entry** |
| `POST /api/v1/projects/{name}/{version}/install` | install an uploaded project |
| `POST /api/v1/projects/{name}/activate` · `/deactivate` | activate/deactivate (activate takes `{"moduleTypes":[...],"restart":true}`) |
| `DELETE /api/v1/projects/{name}` | remove a project |
| `GET /api/v1/projects/{name}` · `/module-types` · `/sql` | inspect project, its module types, its migrations |
| `GET /api/v1/projects/check-dependencies` · `/version-status` | dependency/version checks |

This is the surface remote-development.md §2.4 builds the pure-REST deploy path on. Verified in
`scripts/ezy-plugin.py`.

## Platform self-management (8 routes) — self-update + versioning

`GET /api/v1/platform/version` · `/sql`, `POST .../download` `/prepare-to-install` `/install`, `POST /api/v1/platform/backups/{versionName}/recover`, `DELETE .../backups/{versionName}`, `DELETE /api/v1/platform`. **The platform can download+install+rollback its own core updates over REST** — the `/recover` is core self-update versioning (distinct from data-backup, see OQ-42). Plus `/api/v1/platforms/guides` + `/{version}/release-notes` for upgrade intelligence.

## Marketplace integration (5 + related)

`GET /market/sso` `/sso-callback` + `POST /api/v1/market/sso-tickets` — SSO into the ezyplatform.com marketplace from the admin. `/api/v1/released-projects` + `/released-projects-simple-data` + `/released-projects-existing-filter` — browse marketplace releases. `/api/v1/market-urls`. The `ezy dev market` CLI tooling wraps this.

## Cross-cutting smaller surfaces

- **Module/theme browsing:** `GET /api/v1/modules` + `/{moduleType}/{moduleName}`, `/themes` + `/{themeName}`, `/admin-plugins` `/web-plugins` `/socket-plugins` `/socket-apps` (+`/{name}`) — inspect installed modules per lane.
- **Localization:** `/api/v1/web-languages` CRUD + `set-as-default`, `/api/v1/admin-languages`, `/api/v1/messages`.
- **Auth/session:** `POST /api/v1/login` + `POST /login` (form), `POST /logout`, `/sso-login` `/sso-web`, `/login-tickets/{ticket}`, `/2fa` + `/2fa/cancel`, `/setup-admin` (first-admin), `POST /api/v1/setup-properties/fetch`.
- **Dashboard views:** `/dashboard` `/admin` `/web` `/socket` — the ops overview pages.
- **Search:** `GET /api/v1/search` — global admin search.

---

## What this means for remote operations

The core admin API is the **platform-control plane**. Combined with the plugin APIs it means an
agent can do essentially everything except compile code, read raw logs, and run database operations
over authenticated HTTPS — no SSH. This is the empirical foundation of the minimize-SSH recommendation
in [remote-development.md](remote-development.md). The only platform-level operations NOT in this
surface are: log tailing, the build/compile toolchain, and direct database access — exactly the
irreducible-SSH list.

**Security note:** this entire surface is admin-lane, which the security-hardening guide says must
never be exposed to the open internet (no brute-force lockout by default, weak CORS). Put it behind
a reverse proxy with an additional access layer, and use scoped named tokens rather than the raw
superadmin token. See [security-hardening.md](security-hardening.md) and [remote-development.md](remote-development.md) §1.4/§7.
