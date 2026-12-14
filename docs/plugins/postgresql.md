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

No own tables. **Correction after the 2026-12-10 artifact refresh:** this is not primarily a monitor for an external PostgreSQL server. Its message bundle says statistics require EzyPlatform's **own datasource** to be PostgreSQL, and the artifact bundles a PostgreSQL JDBC driver plus a MySQL→PostgreSQL DDL/DML converter. The original interpretation below as polyglot/external-service monitoring is therefore superseded.

## Integration surfaces + composable behaviors

- Admin APIs only; the dashboard endpoints are automation-consumable for operational monitoring when the platform itself is running on PostgreSQL.
- The SQL Converter UI is a migration aid for moving MySQL-flavored platform schemas/data toward PostgreSQL, but conversion fidelity on the real core schema is unverified and must not be trusted without rehearsal.

## Known gaps

- How the datasource is configured (settings keys) — unextracted ❓.
- Read-only vs intervention (can it kill queries?) — no mutation endpoints in inventory, so read-only ✅ by absence of evidence otherwise.
- Whether multiple datasources are supported — singular "datasource" endpoint suggests one ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 5 admin API routes, 0 web-lane.
2. Zero own tables.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`postgresql 0.0.1` for core 1.6.3 is not merely a monitor for an external PostgreSQL server: the artifact bundles `postgresql-42.7.4.jar` plus a full MySQL→PostgreSQL DDL/DML converter (`MysqlSqlTokenizer`, create/alter/column/DML converters, SQL writer) and a SQL Converter admin UI. Its own message bundle says dashboard statistics are available only when EzyPlatform's **own datasource** is PostgreSQL. Whether the platform boots end-to-end on PostgreSQL, and whether conversion is faithful on the real core schema, remains unverified; do not use the converter for migration without a sandbox rehearsal. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#1-postgresql).


[Back to the plugin index](README.md)
