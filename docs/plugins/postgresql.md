# postgresql

PostgreSQL operational dashboard — datasource inspection, active queries, connection states, table browsing. A monitoring plugin for deployments running PostgreSQL-backed components.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Datasource inspection | ✅ routes | `GET /dashboard/datasource` — configured connection info |
| Cluster overview | ✅ routes | `GET /dashboard/overview` — health/statistics summary |
| **Active query visibility** | ✅ routes | `GET /dashboard/active-queries` — live query inspection (pg_stat_activity-shaped) |
| Connection state monitoring | ✅ routes | `GET /dashboard/connection-states` — pool/connection health |
| Table browsing | ✅ routes | `GET /dashboard/tables` — schema/table inventory |

## Complete endpoint inventory — 5 admin API routes

All under `/postgresql/api/v1/dashboard/`:

| Method+Path | Purpose |
|---|---|
| `GET /active-queries` | currently executing queries |
| `GET /connection-states` | connection pool states |
| `GET /datasource` | datasource configuration info |
| `GET /overview` | database overview/health |
| `GET /tables` | table listing |

Admin-only; no web lane. That is the entire API surface.

## Entity model

No own tables — it's a monitoring window into an **external** PostgreSQL datasource (configured in settings). Note: EzyPlatform core runs MySQL; this plugin monitors PostgreSQL instances used by adjacent services or custom plugins.

## Integration surfaces + composable behaviors

- Admin APIs only; the dashboard endpoints are automation-consumable for external monitoring aggregation.
- Notable architectural signal: the marketplace anticipates **polyglot persistence** — PostgreSQL alongside the core MySQL for workloads that want it (the `ezyrag`/`ezyvector` pgvector-style use cases, or custom analytics).

## Known gaps

- How the datasource is configured (settings keys) — unextracted ❓.
- Read-only vs intervention (can it kill queries?) — no mutation endpoints in inventory, so read-only ✅ by absence of evidence otherwise.
- Whether multiple datasources are supported — singular "datasource" endpoint suggests one ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 5 admin API routes, 0 web-lane.
2. Zero own tables.

[Back to the plugin index](README.md)
