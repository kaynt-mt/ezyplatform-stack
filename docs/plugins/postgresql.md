# postgresql

PostgreSQL compatibility/migration infrastructure plus a read-only operational dashboard. **Runtime-corrected 2026-12-11:** this plugin is not merely an external PostgreSQL monitor. It bundles the PostgreSQL JDBC driver, installs a startup MySQL→PostgreSQL migration-script converter when the platform datasource is PostgreSQL, and exposes sensitive datasource/active-query observability in admin.

- **Marketplace version analyzed:** `0.0.1` on core 1.6.3 evidence wave.
- **Method:** exact artifact decomposition + disposable sandbox controls + isolated PostgreSQL 16 converter rehearsal.
- **Deep-dive:** [postgresql deep-dive](../research/postgresql-deep-dive-2026-12-11.md)
- **Cross-check status:** parent-only; independent child session blocked by `out_of_quota`.

## Corrected verdict

Useful but high-blast-radius database infrastructure. It is credible compatibility machinery, not a proven production migration or rollback solution. The converter is real and handles much of the first-party migration corpus, but runtime SQL portability, real version-to-version ALTER chains, data migration, and PostgreSQL backup/PITR remain unproven.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| PostgreSQL datasource inspection | ✅ runtime | authenticated datasource endpoint returned MySQL metadata with `postgresql=false` on non-PostgreSQL sandbox |
| Cluster/database overview | ✅ runtime negative + SQL-positive | non-PostgreSQL returns `404 postgresql datasource not found`; exact PostgreSQL overview SQL executes on PostgreSQL 16 |
| Active query visibility | ⚠️ sensitive | static `pg_stat_activity` query exposes first 300 chars of query text plus usernames/application names |
| Connection state monitoring | ✅ runtime negative + SQL-positive | non-PostgreSQL returns `[]`; exact SQL executes on PostgreSQL 16 |
| Largest-table statistics | ✅ runtime negative + SQL-positive | non-PostgreSQL returns `[]`; exact SQL executes on PostgreSQL 16 |
| MySQL→PostgreSQL startup SQL conversion | ⚠️ partial/high-blast-radius | real converter integrated into core migration runner; broad first-party coverage but semantic-loss and unsupported edges |
| Arbitrary SQL execution / query kill | ❌ absent | no mutation or arbitrary-query endpoint found |

## Endpoint inventory — 6 admin routes

All are read-only GETs with `@Authenticated` and `@EzyFeature("postgresql")`:

| Method+Path | Purpose |
|---|---|
| `GET /postgresql/dashboard` | dashboard HTML |
| `GET /postgresql/api/v1/dashboard/datasource` | datasource product/driver/JDBC-base-url/username/converter state |
| `GET /postgresql/api/v1/dashboard/overview` | database health/statistics |
| `GET /postgresql/api/v1/dashboard/tables` | largest user tables/vacuum statistics |
| `GET /postgresql/api/v1/dashboard/connection-states` | connection counts grouped by state |
| `GET /postgresql/api/v1/dashboard/active-queries` | active query/user/application/duration/query prefix |

## Entity model

No plugin-owned tables or migration scripts. Its state is the core datasource configuration plus live PostgreSQL statistics. The artifact contains one admin plugin jar, PostgreSQL JDBC `42.7.4`, and `checker-qual`.

## Security and privacy boundaries

- Static SQL only; no request input is interpolated.
- JDBC URL query strings are stripped, but the base JDBC URL and DB username are still exposed.
- Active query text can contain literals/PII. Treat the `postgresql` feature as sensitive database observability access.
- Stock frontend uses `escapeHtml` for dynamic database values; no stored-XSS defect was identified in this plugin's dashboard rendering.
- Auto-refresh is on by default every 10 seconds and fans out to five APIs on PostgreSQL, each opening/closing a fresh direct JDBC connection.

## Migration/conversion boundaries

The converter is registered as a core `SqlScriptsConverter` only when JDBC URL/driver indicates PostgreSQL; otherwise it is identity. Core migration scripts are stripped of whole-line comments, split naively on semicolons, converted fragment-by-fragment, and executed through JDBC.

Critical rules:

1. Non-`alter` migration failure can leave earlier fragments committed and is retried without a per-file transaction.
2. `alter` migration fragment failures are logged/swallowed and the file can still be marked run. Operators must compare schema manually after upgrades.
3. Exact-class rehearsal converted 4,940 first-party artifact fragments with zero converter exceptions; in the current core+23-module sandbox corpus all 301 non-`alter` fragments executed on PostgreSQL 16. This is positive but not full compatibility proof.
4. Runtime PostgreSQL controls prove `ON DUPLICATE KEY UPDATE`, boolean `&&`, and null-safe `<=>` are not converted into valid PostgreSQL. `UPDATE ... LIMIT` also remains unconverted.
5. tinyint conversion is heuristic (`qty tinyint(2) DEFAULT 2` became boolean true); JSON→TEXT, enum/set→unconstrained varchar, FULLTEXT/SPATIAL→ordinary btree, `ON UPDATE` discarded, unsigned bigint narrows to signed BIGINT.
6. Runtime/native SQL inside plugin code is not converted. Existing MySQL data is not copied.

## Operational guidance

Before production-like use:

1. rehearse a complete empty-database PostgreSQL boot with the exact core/plugin/theme set;
2. inventory all runtime SQL in enabled plugins;
3. build an explicit MySQL→PostgreSQL data migration plan for boolean tinyint, JSON, binary/string escaping, enums/sets, unsigned ranges and upserts;
4. verify post-upgrade schema object-by-object because ALTER failures can be silently marked run;
5. define PostgreSQL-native backup/restore/PITR (`pg_dump`, WAL, snapshots) separately — official VPS backup automation currently refuses PostgreSQL;
6. restrict the `postgresql` feature to database operators and avoid exposing active-query contents broadly;
7. never cut over production on the first converter rehearsal.

## Evidence log — 2026-12-11

1. Anonymous datasource API returned 401; authenticated non-PostgreSQL sandbox returned datasource 200, overview 404, stats empty arrays, `converterEnabled=false`.
2. Exact dashboard SQL constants executed on disposable PostgreSQL 16.16.
3. Guarded CREATE TABLE/index conversion executed successfully.
4. PostgreSQL JDBC multi-statement execution succeeded; controlled ALTER failure rolled back within the same call.
5. Cleanup removed plugin activation/files and restarted the sandbox healthy.
6. Independent cross-check unavailable because child session creation returned `out_of_quota`.

[Back to the plugin index](README.md)
