# PostgreSQL 0.0.1 deep-dive — 2026-12-11

**Status: DONE_WITH_CONCERNS.** Evidence class: exact artifact decomposition + disposable sandbox runtime controls + isolated PostgreSQL 16 converter rehearsal. Independent sessions could not be created because `out_of_quota`; this report does **not** claim independent cross-check.

## Executive verdict

PostgreSQL 0.0.1 is not merely a monitoring dashboard. It is a high-blast-radius database-compatibility plugin: a PostgreSQL JDBC driver bundle, a startup migration SQL converter, and a sensitive read-only observability dashboard. The implementation is more serious than the old thin profile suggested, but it is not yet evidence-safe to treat as a production migration/rollback solution.

Most decisive corrections:

1. **The SQL converter is migration-critical.** Core `AdminJdbcProxy` invokes the plugin-provided `SqlScriptsConverter` for every semicolon-split migration fragment. This is not a dashboard convenience.
2. **The converter is real and broader than expected.** Exact-class rehearsal converted 4,940 first-party artifact script fragments with zero converter exceptions; in the current core+23-module sandbox corpus all 301 non-`alter` fragments executed successfully on PostgreSQL 16.
3. **That positive result is not full PostgreSQL compatibility proof.** It does not prove version-to-version ALTER chains, runtime SQL in plugin code, data migration, all marketplace versions, or the official 1,300-screen boot claim.
4. **ALTER failure handling is the sharpest migration hazard.** Core swallows per-fragment errors for filenames containing `alter`, continues, and can still mark the script as run. A conversion or schema failure can become a permanently skipped migration unless operators inspect logs/schema.
5. **The converter has semantic-loss edges.** tinyint is heuristic; JSON becomes TEXT; enum/set lose constraints; FULLTEXT/SPATIAL become ordinary btree; `ON UPDATE` disappears; unsigned bigint range is truncated into signed BIGINT; regex conversion is syntactic rather than semantics-preserving.
6. **Several MySQL constructs remain invalid.** Runtime PostgreSQL 16 controls proved unconverted `ON DUPLICATE KEY UPDATE`, boolean `&&`, and null-safe `<=>` fail. `UPDATE ... LIMIT` also remains unconverted by artifact output.
7. **The dashboard is read-only but sensitive.** It exposes JDBC base URL/database username and the first 300 characters of active query text to anyone with the `postgresql` feature. Positive controls exist: static SQL, no arbitrary query endpoint, query-string stripping, and careful stock frontend escaping.
8. **No data migration or rollback automation exists.** Official documentation already says existing MySQL data is not copied. The official VPS tooling also currently refuses PostgreSQL backup automation and tells operators to use `pg_dump` manually.

## What is verified

### Artifact/module identity

The free marketplace artifact is admin-plugin only. Zip sha256 `92b96ab59d272da195a7fad84ef15246cb5f4f3067d6bd42ee68e5e4598eff8a`; plugin jar sha256 `dbececef06134ba0b6d5e5b41ef4ca1c08dd879cf59d83be2364691d9fd38342`. It bundles PostgreSQL JDBC `42.7.4`, has 34 decompiled plugin Java files, no web lane, no socket lane, and no plugin-owned SQL migration scripts.

Route inventory is small and read-only: one dashboard HTML GET plus five dashboard API GETs, all `@Authenticated` and `@EzyFeature("postgresql")`. No arbitrary SQL, kill-query, write, backup, or migration-trigger endpoint was found.

### Runtime negative/positive controls

On the disposable sandbox still running MariaDB/MySQL:

- anonymous datasource API: `401`;
- authenticated dashboard page: `200`;
- datasource API: `postgresql=false`, `converterEnabled=false`;
- overview: `404 postgresql datasource not found`;
- tables/connection-states/active-queries: `200 []`.

On isolated PostgreSQL 16.16:

- all four exact dashboard SQL constants executed;
- converted guarded `CREATE TABLE IF NOT EXISTS` + index block executed;
- PostgreSQL JDBC executed multi-statement converted SQL;
- controlled multi-statement ALTER failure rolled back earlier statements in that JDBC call;
- `ON DUPLICATE KEY UPDATE`, `&&`, and `<=>` failed exactly as invalid PostgreSQL.

Detailed evidence: [parent artifact cross-check](postgresql-parent-artifact-crosscheck-2026-12-11.md), [runtime cross-check](postgresql-0.0.1-runtime-crosscheck-2026-12-11.md), [artifact matrix](postgresql-parent-artifact-matrix-2026-12-11.json), [runtime matrix](postgresql-0.0.1-runtime-matrix-2026-12-11.json).

## Dashboard security/privacy posture

Positive controls are real:

- SQL is static, with no request-input interpolation;
- output values are escaped in the stock JS;
- JDBC URL query strings are stripped before response;
- there are no mutation actions.

The residual exposure is still operationally sensitive:

- JDBC base URL and DB username are exposed to feature-authorized admins;
- active query inspection exposes database usernames, application names, and query prefixes. Query text can contain literals, tokens, personal data, or migration/business data;
- auto-refresh is enabled by default every 10 seconds and fans out to five APIs on PostgreSQL, each using a fresh direct JDBC connection. Connections are closed, but this is avoidable connection churn.

Treat `postgresql` as a high-sensitivity observability feature, not a harmless dashboard grant.

## Converter/migration correctness

### What works

The converter implements a real tokenizer/writer and substantial DDL/DML rewriting:

- identifiers are quoted/lowercased and long index names are hash-shortened;
- serial types, primary keys, unique indexes, ordinary indexes, renames, table-like creation and guarded create-if-not-exists are implemented;
- `IFNULL`, `IF`, `INSERT IGNORE`, `DELETE ... LIMIT`, common inner/left join updates, `CREATE/DROP INDEX`, and `RENAME TABLE` are handled;
- first-party scripts avoid the most dangerous unsupported constructs; exact-artifact batch conversion found zero exceptions across 4,940 fragments.

### What is lossy or wrong at the edges

Do not infer general MySQL compatibility:

- `tinyint` uses a name/shape heuristic. `qty tinyint(2) DEFAULT 2` becomes boolean true; `tinyint(1)` always becomes boolean even when numeric.
- `json` loses JSON type/validation because it becomes `TEXT`.
- enum/set become unconstrained `VARCHAR(255)`.
- unsigned bigint can overflow signed PostgreSQL `BIGINT`.
- `ON UPDATE` is discarded.
- `FULLTEXT`/`SPATIAL` silently degrade to ordinary btree indexes.
- regex conversion does not preserve dialect/case semantics.
- `INSERT IGNORE` is not a complete equivalent of MySQL `IGNORE` error/data-conversion behavior.
- `ON DUPLICATE KEY UPDATE`, `UPDATE ... LIMIT`, boolean `&&`, and `<=>` remain invalid or unconverted.
- lexical semicolon splitting happens before conversion and cannot represent stored procedures/functions or semicolon-bearing string bodies safely.

### Core migration failure semantics

Even a correct converter cannot compensate for core migration semantics:

- scripts are split into fragments and each fragment is executed without a surrounding per-file transaction;
- non-`alter` failure can leave earlier fragments committed, then be retried as a partial migration;
- `alter` fragment failures are logged and swallowed, yet the file can still be marked run. This is the most important operational trap;
- PostgreSQL JDBC can execute multi-statement converter output and controlled failure was atomic within that one call, but that does not create a transaction across separate migration fragments/files.

## Deployment and rollback guidance

Before using this plugin beyond experimentation:

1. **Do not treat plugin activation as migration.** Official quick-start requires a PostgreSQL database/user, JDBC settings, and driver placement through the platform installation flow. Existing MySQL data is not copied.
2. **Rehearse a full boot from empty PostgreSQL** with the exact plugin/theme set and exact core version before trusting the marketplace all-plugins claim. This corpus did not reproduce that boot.
3. **Inventory runtime SQL in every enabled plugin.** Converter coverage applies to startup migration scripts, not native SQL embedded in plugin code.
4. **Back up with PostgreSQL-native tooling.** The official VPS helper currently does not automate PostgreSQL backup. Define `pg_dump`/WAL/PITR and restore drills separately.
5. **Never rely on alter-script “success” from run history.** Compare expected schema/objects after upgrade and inspect logs for swallowed fragment failures.
6. **Load/convert data explicitly.** Boolean tinyint, JSON, unsigned ranges, enum/set invariants, binary/string escaping, regex semantics, and upserts require a data-migration plan rather than blind converter trust.
7. **Restrict the `postgresql` feature.** It can expose query literals and datasource metadata. Give it only to database/platform operators.
8. **Consider disabling auto-refresh for busy databases.** Five fresh JDBC connections per 10-second page refresh can add avoidable overhead.
9. **Do not mix production cutover with first rehearsal.** Use a disposable PostgreSQL instance, capture exact converter output, execute migrations, boot all lanes, run smoke tests, then decide.

## Open limits / unresolved questions

Tracked in `docs/open-questions.md` rows 378-383:

- full platform boot/runtime compatibility matrix on PostgreSQL;
- real version-to-version alter-chain correctness;
- runtime SQL portability across every enabled plugin;
- low-privilege dashboard authorization matrix;
- production-grade backup/restore/PITR procedure;
- upstream remediation contract for converter semantics and alter failure visibility.
