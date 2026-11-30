# wordpress

WordPress migration tooling — connect to an existing WordPress database and migrate its content into EzyPlatform, with start/stop/restart control over the migration process.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| WordPress DB connection management | ✅ routes | `POST /connect-database` + `PUT /disconnect-database` + `DELETE /clear-database-information` — full lifecycle of the source-DB link |
| **Migration execution control** | ✅ routes | `POST /start-data-migration` + `PUT /stop-data-migration` + `PUT /restart-data-migration` — migrations are long-running background processes with operator control, including restart (resume-shaped) |
| Settings | ✅ routes | `PUT /settings` — migration behavior configuration |

## Complete endpoint inventory — 7 admin API routes

All under `/wordpress/api/v1/`:

| Method+Path | Purpose |
|---|---|
| `POST /connect-database` | configure + test the WordPress source database connection |
| `PUT /disconnect-database` | sever the source connection |
| `DELETE /clear-database-information` | wipe stored connection details |
| `POST /start-data-migration` | begin migration |
| `PUT /stop-data-migration` | halt migration |
| `PUT /restart-data-migration` | restart (resume-shaped) migration |
| `PUT /settings` | migration settings |

Admin-only; no web lane. That is the entire surface.

## Entity model

No own tables — migration state in settings; migrated content lands in **ezyarticle** posts/pages (the import target, by composition logic — unverified in detail since no source DB was connected on sandbox ❓).

## Integration surfaces + composable behaviors

- One-shot tooling rather than a permanent integration: connect → migrate → disconnect → clear. The operational shape implies the intended use is a **one-time content migration** when moving a site from WordPress to EzyPlatform.
- Target content presumably becomes ezyarticle posts (composable with the CMS) — the exact mapping (posts→articles? pages? media? categories→tags?) is the key composition question when actually migrating ❓ OQ candidate.
- Restart-shaped control means migrations are resumable — important for large WordPress sites.

## Known gaps

- Content mapping detail (what WordPress entities map to what EzyPlatform entities) — unverified, needs a fixture WP database ❓ OQ candidate.
- Media migration (images/files) handling — unextracted ❓.
- Whether migration is idempotent / how duplicates are handled on restart — unverified ❓.
- Supported WordPress versions — unextracted ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 7 admin API routes, 0 web-lane.
2. Zero own tables.

[Back to the plugin index](README.md)
