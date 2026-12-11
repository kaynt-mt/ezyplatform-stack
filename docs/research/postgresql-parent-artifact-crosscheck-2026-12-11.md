# PostgreSQL 0.0.1 parent artifact cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).**

Evidence class: exact zip/resource/bytecode decomposition. Independent child-session cross-check was attempted but session creation failed with `out_of_quota`; this file is parent-only and intentionally does not claim independent QA.

## Artifact identity

- Marketplace project: `postgresql`, free, latest observed version `0.0.1`, Java 8, admin-plugin only (`adminPluginId=3277`; no web/socket/theme module ids).
- Zip: sha256 `92b96ab59d272da195a7fad84ef15246cb5f4f3067d6bd42ee68e5e4598eff8a`, 1,254,447 bytes, 26 zip entries / 13 files.
- Payload jars:
  - `postgresql-admin-plugin-0.0.1.jar` sha256 `dbececef06134ba0b6d5e5b41ef4ca1c08dd879cf59d83be2364691d9fd38342`, 80,420 bytes, 34 decompiled Java files
  - PostgreSQL JDBC `42.7.4` sha256 `188976721ead8e8627eb6d8389d500dccc0c9bebd885268a3047180274a6031e`
  - `checker-qual-3.42.0.jar` sha256 `ccaedd33af0b7894d9f2f3b644f4d19e43928e32902e61ac4d10777830f5aac7`
- `module.properties`: `type=admin-plugin`, `version=0.0.1`, `package=org.youngmonkeys.postgresql`.
- No plugin-owned SQL migration scripts. The plugin's power is a `SqlScriptsConverter` singleton plus dashboard controllers.

## Official claims baseline

The marketplace description says the plugin automatically converts platform/plugin startup SQL from MySQL syntax when the admin server starts, was tested on PostgreSQL 16 with all plugins/themes enabled and more than 1,300 admin screens, and is inert on MySQL/MariaDB. It also explicitly says two important limits: MySQL-only native queries inside other plugins' code are not converted, and existing MySQL data is not copied into PostgreSQL.

Those official claims are the baseline. This deep-dive verifies mechanism and boundaries; it does **not** reproduce the full all-plugins/all-screens boot claim.

## Route and authorization inventory

All observed routes are read-only GETs and carry both `@Authenticated` and `@EzyFeature("postgresql")`:

- `GET /postgresql/dashboard` — admin HTML page
- `GET /postgresql/api/v1/dashboard/datasource`
- `GET /postgresql/api/v1/dashboard/overview`
- `GET /postgresql/api/v1/dashboard/tables`
- `GET /postgresql/api/v1/dashboard/connection-states`
- `GET /postgresql/api/v1/dashboard/active-queries`

No kill-query, arbitrary-SQL, write, backup, or migration-trigger endpoint was found.

## Dashboard privacy and resource behavior

The dashboard SQL is static constants; no request input is concatenated into SQL. Positive controls:

- JDBC URL query strings are stripped before API response.
- Dynamic query/user/application/table/JDBC values are passed through `ezyadmin.escapeHtml` in the stock frontend; CSS state classes are letter-sanitized.

Sensitivity remains high:

- `/datasource` exposes database product/version, driver, JDBC base URL, and DB username.
- `/active-queries` exposes pid, DB username, application name, state, duration, and the first 300 characters of query text. PostgreSQL `pg_stat_activity` can expose SQL literals/PII to the application DB user; therefore the `postgresql` feature must be treated as a sensitive observability grant.
- Every statistics API call uses `AdminJdbcProxy.createConnection()` and closes it. There is no dashboard mutation, but auto-refresh is enabled by default every 10 seconds. On PostgreSQL the page fans out into five API calls per refresh, each opening a fresh direct JDBC connection. This is connection churn/observability overhead rather than a leak because connections are closed.

## Converter activation and migration blast radius

`AdminPostgresqlSqlScriptsConverterConfig` registers a `SqlScriptsConverter` at minimum configuration priority. It returns the real converter when `datasource.jdbc_url` contains `jdbc:postgresql:` or `datasource.driver_class_name` contains `postgresql`; otherwise it returns identity `sql -> sql`.

Core `AdminJdbcProxy` then:

1. reads a migration script and strips only lines whose trimmed start matches SQL comment prefixes;
2. splits the whole script naively on `;`;
3. converts each fragment through the singleton;
4. executes each converted fragment with JDBC `Statement.execute`.

Consequences:

- Converter correctness is startup/migration-critical, not a UI convenience.
- A converter may return several PostgreSQL statements joined by semicolons; PostgreSQL JDBC does execute such multi-statement strings (runtime-verified).
- Non-`alter` failures propagate. Earlier fragments in the same file may already be committed because there is no per-file transaction. Run history is not saved for the failed file, so startup retries the partial migration.
- For any filename containing `alter`, per-fragment failures are only logged and the loop continues; `runScriptFile` can still return true and the file can be marked as run even when important fragments failed. This is a permanent silent-skip hazard.
- Input semicolon splitting is lexical and pre-conversion. Semicolons inside string bodies/procedure-like text or MySQL `DELIMITER` scripts are outside this migration model.

## Converter correctness matrix

Positive mechanisms artifact-verified:

- backtick identifiers become lower-case quoted PostgreSQL identifiers; long index names are deterministic prefix+MD5 truncations;
- `CREATE TABLE IF NOT EXISTS` with indexes becomes a `DO $ezy$` guard;
- `CREATE TABLE LIKE` maps to PostgreSQL `LIKE ... INCLUDING ALL`;
- `AUTO_INCREMENT` maps to serial types;
- common `IF`/`IFNULL`, `INSERT IGNORE`, `DELETE ... LIMIT`, `UPDATE ... JOIN`, `CREATE/DROP INDEX`, `RENAME TABLE`, column add/modify/rename paths exist.

Semantic-loss or correctness hazards:

- `tinyint` boolean/numeric conversion is heuristic. Example artifact-harness output: `qty tinyint(2) NOT NULL DEFAULT 2` becomes `BOOLEAN NOT NULL DEFAULT TRUE`. Conversely `tinyint(1)` always becomes boolean even if the column is numeric.
- `json` becomes `TEXT`; enum/set become unconstrained `VARCHAR(255)`; `char` becomes `VARCHAR`; unsigned bigint becomes signed `BIGINT`; `ON UPDATE` is read and discarded.
- `FULLTEXT`/`SPATIAL` indexes silently become ordinary btree indexes; index prefix lengths are ignored.
- `REGEXP`/`RLIKE` become PostgreSQL `~`, but regex dialect and case semantics are not equivalent.
- `ON DUPLICATE KEY UPDATE`, `UPDATE ... LIMIT`, boolean `&&`, and null-safe `<=>` are not converted into valid PostgreSQL.
- MySQL string unescaping/re-emitting is not a complete bytea/bit-string migration; NUL/control-byte payloads need custom review.
- DDL parser runtime exceptions fall back to generic DML conversion after a warning. This can produce invalid SQL rather than fail conversion clearly.

## First-party migration corpus scan

Using the exact artifact converter class:

- 4,940 semicolon fragments across 61 downloaded artifact `resources/scripts` directories converted with zero converter exceptions.
- No scanned residual unsupported markers (`ON DUPLICATE KEY UPDATE`, `INSERT IGNORE`, `AUTO_INCREMENT`, raw backticks, `ENGINE=`, `UNSIGNED`, `COLLATE`, `FULLTEXT`, `REGEXP`, `&&`, `<=>`) remained in outputs.
- This includes duplicate versions and is syntax/marker coverage only. It is not proof of semantic equivalence or version-to-version correctness.

## Release delta

No earlier postgresql marketplace artifact was analyzed. `0.0.1` is treated as the initial public artifact; no release-to-release class delta is claimed.
