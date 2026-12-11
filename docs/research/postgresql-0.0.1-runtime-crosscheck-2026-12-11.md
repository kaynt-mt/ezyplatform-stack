# PostgreSQL 0.0.1 runtime cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).**

Evidence class: disposable EzyPlatform sandbox on MySQL/MariaDB plus an isolated disposable PostgreSQL 16 container. No production system or real database was migrated. Independent sessions were unavailable because `out_of_quota`.

## Platform controls on a non-PostgreSQL datasource

After installing/activating only the plugin payload in the disposable sandbox:

| Probe | Result |
|---|---|
| anonymous `GET /postgresql/api/v1/dashboard/datasource` | `401` |
| authenticated admin `GET /postgresql/dashboard` | `200` |
| authenticated admin `GET datasource` | `200` with `productName=MySQL`, driver `MariaDB Connector/J`, `postgresql=false`, `converterEnabled=false` |
| authenticated admin `GET overview` | `404` body `postgresql datasource not found` |
| authenticated admin `GET tables` / `connection-states` / `active-queries` | `200 []` each |

This runtime-confirms the official “inert on MySQL/MariaDB” shape for statistics and converter activation. The datasource endpoint still exposes non-secret sandbox JDBC metadata and username to an authorized feature admin.

Cleanup: activation entry and plugin directory were removed, admin restarted healthy, and no token/secret was copied into evidence files.

## Isolated PostgreSQL 16 harness controls

The exact plugin classes and bundled PostgreSQL JDBC driver were exercised outside the platform against disposable PostgreSQL 16.16:

1. All four dashboard SQL constants executed successfully.
2. The converted `CREATE TABLE IF NOT EXISTS ...` + index `DO $ezy$` block executed successfully and created the expected table/index. This refutes the overly strong suspicion that the missing final semicolon necessarily makes the block invalid.
3. PostgreSQL JDBC executed a multi-statement converted string (`CREATE TABLE`; `INSERT`) in one `Statement.execute` call.
4. A controlled converted ALTER sequence that failed in its trailing `DO` guard rolled back the earlier `ADD COLUMN`/`CREATE INDEX` in the same JDBC call; the original primary key remained. PostgreSQL multi-statement execution is therefore atomic in this controlled shape.
5. Current core plus 23 sandbox module script directories produced 1,651 fragments: zero converter exceptions and all 301 non-`alter` fragments executed successfully. Legacy `alter` files were not scored as pass/fail because many intentionally target absent older/pre-final schema shapes; their failures illustrate why the core swallow-and-mark-history behavior is dangerous but are not themselves proof of converter regression.
6. Integer insertion into a heuristic-converted boolean tinyint column failed exactly as PostgreSQL type safety predicts (`column ... boolean but expression is integer`). First-party migration scripts inspected here do not contain INSERT seed fragments, so this is a custom-script/data-loading hazard rather than a proven first-party startup failure.
7. `ON DUPLICATE KEY UPDATE` remained invalid PostgreSQL (`syntax error at or near "DUPLICATE"`).
8. Boolean `&&` remained invalid (`operator does not exist: boolean && boolean`).
9. Null-safe `<=>` remained invalid (`operator does not exist`).

## Positive conversion outputs observed

Exact harness outputs included:

- `IFNULL(a,0)` -> `COALESCE("a", 0)`
- `IF(x>1,'yes','no')` -> `CASE WHEN "x" > 1 THEN 'yes' ELSE 'no' END`
- `name REGEXP '^a'` -> `"name" ~ '^a'`
- `INSERT IGNORE` -> `INSERT ... ON CONFLICT DO NOTHING`
- `DELETE ... LIMIT` -> `DELETE ... WHERE ctid IN (SELECT ctid ... LIMIT ...)`
- inner and left join update shapes rewritten into PostgreSQL `UPDATE ... FROM` / `ctid` self-join forms

These are syntax/mechanism positives. They do not prove MySQL/PostgreSQL semantic equivalence, especially for regex dialect/case behavior, conflict semantics, or overlapping multi-row joins.

## Not runtime-proven

- full EzyPlatform admin/web/socket boot on PostgreSQL;
- the marketplace claim that all plugins/themes and 1,300+ admin screens work on PostgreSQL 16;
- real version-to-version ALTER-chain correctness from old deployments;
- runtime SQL portability of every plugin query after startup;
- backup/restore with `pg_dump`/`pg_basebackup`/WAL or rollback;
- low-privilege feature-matrix behavior beyond the coarse anonymous/authenticated controls above.
