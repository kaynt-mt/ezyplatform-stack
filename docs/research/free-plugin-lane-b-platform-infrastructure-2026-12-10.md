# Lane B — Platform Infrastructure Deep-Dive (14 free plugins/themes)

**Corpus integration note (2026-12-10):** this report is preserved as artifact-level lane evidence. It is **not** runtime verification. Before inclusion, the coordinating session spot-checked the highest-impact claims against freshly downloaded marketplace artifacts: the `sites` row-deleting migration, `ezylogin` 2FA re-encryptor class, and PostgreSQL converter/message bundle were confirmed directly; the artifact hashes in the report match the downloaded artifacts. Treat all other lane-only claims as artifact evidence requiring runtime confirmation where marked.

**Scope:** artifact-level deep-dive of 14 free marketplace entries, artifacts downloaded for `platformVersion=1.6.3` on 2026-12-10, cross-checked against the existing corpus (`docs/plugins/*.md`, branch `devin/1796870019-ezy-release-research`).

**Method:** marketplace metadata API (`/api/v1/market/items?limit=100`) → exact artifact download (`/api/v1/released-projects/<name>/<version>/download?platformVersion=1.6.3`) → SHA256 + ZIP inventory → class-file constant-pool extraction (routes, URLs, SQL keywords, permissions) → full DDL/migration extraction from `resources/scripts/*.sql` → targeted `javap` decompilation of risk-critical classes → bytecode diff of consecutive versions where the corpus analyzed an older artifact.

**Artifact download result: 14/14 success (HTTP 200) for core 1.6.3** — every assigned free plugin has a downloadable artifact explicitly served for platform 1.6.3. This is a compatibility signal from the marketplace release channel, not runtime proof.

**Cross-plugin headline findings:**

1. **December 2025/2026 releases are rolling out encryption-at-rest key rotation infrastructure.** Three plugins in this lane now carry `*ReEncryptor` classes implementing the core SPI `org.youngmonkeys.ezyplatform.admin.encryption.AdminEncryptedDataReEncryptor`: `ezylogin 0.4.9` (new `AdminTwoFactorSecretReEncryptor` for TOTP secrets in meta keys `ezylogin2faAuthenticatorAppSecret` / `...PendingSecret`), `graphql 0.3.3` (`AdminGraphQLWebhookReEncryptor` for webhook bearer tokens), `mail-server 0.0.1` (`AdminMailServerTransportReEncryptor` for transport credentials). Bytecode diff proves ezylogin 0.4.8→0.4.9 added exactly these 3 classes and nothing else; graphql 0.3.2→0.3.3 changed exactly one class — the webhook re-encryptor. Implication: 2FA secrets, webhook tokens and mail transport passwords are encrypted at rest with a rotatable platform key; operators rotating keys must run the re-encryption pass or those secrets become unreadable.
2. **`postgresql` is miscategorized in the corpus**: it is not (only) a monitoring dashboard for external PostgreSQL — it bundles a complete MySQL→PostgreSQL DDL/DML converter (`MysqlSqlTokenizer`, `PostgresqlCreateTableConverter`, `PostgresqlAlterTableConverter`, `PostgresqlDmlConverter`, `PostgresqlSqlWriter`) plus a "SQL Converter" admin UI, and its own message bundle states statistics only work "when EzyPlatform uses a PostgreSQL datasource". Its real purpose is running/migrating the platform itself on PostgreSQL (matching its marketplace tagline "Run EzyPlatform on PostgreSQL").
3. **`file-manager 0.0.2` is a near-no-op repackaging of 0.0.1**: zero class additions/removals, zero bytecode changes in sdk and web-plugin jars; only `AdminFileManagerFileIndexAppender` and `AdminFileManagerFolderIndexAppender` bytecode-changed in the admin jar. All corpus findings for 0.0.1 carry forward.
4. **`graphql 0.3.3` is a repackaging of 0.3.2** except the webhook re-encryptor change above; the corpus's 0.3.1/0.3.2 runtime findings carry forward to 0.3.3.
5. **Migrations with destructive operations exist in 4 plugins** (details per-plugin): `sites` (deletes WEB/SOCKET server rows), `ezydefence` (drops primary keys/indexes on traffic-log tables), `ezymail` (drops/rebuilds indexes), `ezylogin` (drops PKs, drops `refresh_token` column). None are rollback-safe by themselves; no plugin ships down-migrations.

Per-plugin sections below. Evidence status legend: ✅ runtime-verified in corpus · 🫙 artifact-only (this lane) · ❓ open.

---

## 1. postgresql

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.1` (updated 2026-11-21), category DevOps, price 0, author Young Monkeys |
| Modules | `admin-plugin` only |
| Artifact analyzed | `postgresql-0.0.1.zip` for core 1.6.3 — SHA256 `92b96ab59d272da1…` (1,254,447 bytes), download OK |
| Jar payload | `postgresql-admin-plugin-0.0.1.jar` (44 classes) + bundled `postgresql-42.7.4.jar` JDBC driver + `checker-qual-3.42.0.jar` |

### Artifact/mechanism inventory
- `module.properties`: `type=admin-plugin`, `package=org.youngmonkeys.postgresql`, author `tvd12`.
- Admin menu entries (`menus.properties`): `top.postgresql` + `top.postgresql.dashboard`.
- Routes (constant-pool): `/api/v1` + `/dashboard`, `/dashboard/active-queries`, `/dashboard/connection-states`, `/dashboard/datasource`, `/dashboard/overview`, `/dashboard/tables` — confirms the corpus's 5-endpoint inventory.
- Key classes: `AdminApiDashboardController`, `AdminPostgresqlStatisticService` (with `ResultSetMapper`), `AdminPostgresqlDashboardControllerService`, view controllers `AdminDashboardController`/`IndexController`.
- **SQL converter subsystem (corpus gap):** `org.youngmonkeys.postgresql.admin.sql.*` — `MysqlSqlTokenizer`, `SqlTokenReader`, `PostgresqlCreateTableConverter`, `PostgresqlAlterTableConverter`, `PostgresqlColumnConverter`, `PostgresqlDmlConverter`, `PostgresqlIndexStatements`, `PostgresqlTableStatements`, `PostgresqlSqlWriter`. Constant pool contains the full MySQL DDL keyword set (`AUTO_INCREMENT`, `ENGINE`, `ROW_FORMAT`, `KEY_BLOCK_SIZE`, `STATS_PERSISTENT`…) mapped to PostgreSQL equivalents (`BIGSERIAL`, `SERIAL`, `SMALLSERIAL`, `BYTEA`…), i.e. a dialect translator handling type mapping, index conversion, identifier rewriting.
- Messages bundle (`messages.properties`): `sql_converter=SQL Converter` — a converter UI exists in `templates/postgresql/dashboard.html`; `datasource_not_postgresql=The current datasource is {0}. PostgreSQL statistics are only available when EzyPlatform uses a PostgreSQL datasource.`

### Data model and migrations
No own tables, no migration scripts. `scripts.sql` absent; monitoring queries are constant-pool SQL (`ACTIVE_QUERIES_SQL`, `CONNECTION_STATES_SQL`, `OVERVIEW_SQL`, `TABLES_SQL`) executed against the platform's own datasource.

### Integration/trust boundaries
- Reads live query text and connection states from the database — exposes whatever SQL other plugins execute (potential PII in query text) to any admin who can open the dashboard.
- Ships its own PostgreSQL JDBC driver: enabling a PostgreSQL platform datasource is a supported-by-design path, not a hack.
- Read-only surface confirmed at artifact level: no mutation endpoints in the constant pool.

### Upgrade/rollback risk
None — stateless.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Endpoint inventory (5 admin GETs) | ✅ runtime-verified in corpus (2026-11-30) |
| SQL converter existence + scope | 🫙 artifact-only (this lane, new evidence) |
| Platform actually booting on PostgreSQL end-to-end | ❓ unverified — needs sandbox with PostgreSQL datasource |
| Converter correctness on real core schema (migration fidelity) | ❓ unverified — high-risk area: wrong type mapping = data corruption |

### Corpus delta
- **Corrects** `postgresql.md`'s framing "a monitoring window into an external PostgreSQL datasource" / "marketplace anticipates polyglot persistence": the message bundle explicitly ties the dashboard to the platform's *own* datasource being PostgreSQL, and the converter subsystem (absent from corpus) shows the plugin's purpose is migrating/running EzyPlatform itself on PostgreSQL.
- **Confirms** the 5-endpoint inventory and zero-own-tables claims.
- **Adds** artifact hash for 1.6.3 and the bundled driver version `42.7.4`.

### Open questions
- Does the core support PostgreSQL as a datasource natively (core-level), or does this plugin ship conversion tooling for a one-time migration? Boundary unclear.
- Multi-datasource support (corpus ❓) remains unanswered.
- Converter coverage of MySQL-specific features used by the core schema (e.g. `utf8mb4_unicode_520_ci` collations, generated columns) unverified.

---

## 2. sites

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.4` (updated 2026-11-26), DevOps, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `sites-0.0.4.zip` — SHA256 `0d30e9de99ba7066…` (299,752 bytes), download OK |
| Jar payload | `sites-admin-plugin-0.0.4.jar` (68 classes), `sites-sdk-0.0.4.jar` (25), empty `sites-web-plugin-0.0.4.jar`, plus bundled `ezyfox-server-java-client-1.3.2.jar` (the socket client used for cross-node socket proxying) |

### Artifact/mechanism inventory
- Routes confirmed: `/servers` CRUD, `/nodes/{nodeId}/servers/{serverType}/proxy` (all verbs), `/nodes/{nodeId}/socket-proxy`, `/socket-proxy/permissions`, `/settings/server-heartbeat/start|stop`, `/settings`.
- Key classes: `AdminSiteServerHeartbeatAppender` (background heartbeat), `AdminSocketConnector`/`AdminSocketConnectorManager` (persistent socket connections to peer nodes), `AdminSocketProxyPermissionChecker`/`AdminSocketMonitorProxyPermissionChecker` (authorization of proxied socket commands), `AdminProxyForwardedHttpServletRequest` (HTTP proxy request wrapping), `AdminSiteServerProxyValidator`/`AdminSocketProxyValidator`, `AdminServerPropertiesUpdatedEventHandler`.
- The bundled ezyfox java client confirms the socket proxy is a real client bridge: the admin node logs into remote nodes' socket lanes and forwards frames.

### Data model and migrations
Full DDL extracted (`resources/scripts/scripts.sql`): **`sites_servers`** — 14 columns: `id` PK, `node_id`+`server_type` UNIQUE KEY `key_node_id_server_type`, `node_name`, `host`, `public_host` (nullable), `server_type` default `NODE`, `url` varchar(1024), `version`, `admin_status`/`web_status`/`socket_status` (web/socket nullable), `last_heartbeat_at`, `created_at`, `updated_at`; indexes `index_node_name_id`, `index_server_type_admin_status_id`, `index_admin_status_id`. No foreign keys (consistent with platform-wide no-FK convention).

**Migrations — two scripts, one destructive:**
1. `alter_servers_public_host.sql` — adds `public_host` (additive, safe).
2. `alter_servers_node_statuses.sql` — renames `status`→`admin_status`, adds web/socket status columns, **renames indexes**, then **`DELETE FROM sites_servers WHERE server_type IN ('WEB','SOCKET')`** and rewrites `ADMIN`→`NODE`. Upgrading from a pre-0.0.4 schema **silently deletes all WEB/SOCKET-typed server registrations**. No rollback script exists; rollback also breaks because the reverse column rename is not provided.

### Integration/trust boundaries
- **This is the highest lateral-movement surface in the lane**: one authenticated admin session can issue arbitrary HTTP and socket traffic to every registered node. The permission model (`/socket-proxy/permissions`) is the only boundary; corpus already flags this. Artifact adds: the HTTP proxy validators exist (`AdminSiteServerProxyValidator`) but the depth of URL/method restriction needs bytecode-level review ❓.
- Node URLs are operator-supplied — SSRF-by-configuration if a malicious/typo'd node is registered.

### Upgrade/rollback risk
Medium-high: destructive migration deletes rows; no down-migration; heartbeat/socket connectors change runtime behavior after upgrade.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Route inventory (15 admin routes) | ✅ corpus runtime-verified |
| Destructive migration content | 🫙 artifact-only (this lane) — execution not sandbox-verified |
| Socket proxy end-to-end across two real nodes | ❓ never verified multi-node |

### Corpus delta
- Confirms endpoint inventory, table shape (14 cols), empty web module.
- **Adds**: exact unique key `key_node_id_server_type` (node_id,server_type), the destructive DELETE migration content, the bundled socket client library as the mechanism behind socket proxying.

### Open questions
- What exactly does `socket-proxy/permissions` restrict — command ids? target apps? per-node? Bytecode review needed.
- Does the HTTP proxy forward admin auth or strip credentials?

---

## 3. logs-monitor

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.5` (2026-11-14), DevOps, free |
| Modules | `web-plugin` + `socket-plugin` + `admin-plugin` |
| Artifact analyzed | `logs-monitor-0.0.5.zip` — SHA256 `08f31777b1fb07e3…` (65,091 bytes) |
| Jar payload | admin 19 classes, socket 3 (+`PluginEntryLoader`), web 1 class, shared sdk 3 classes |

### Artifact/mechanism inventory
- **Architecture correction/refinement vs naive reading:** the web and socket modules are nearly empty shells whose only job is installing the Slack logback appender in their own lane: `WebSlackLogbackAppenderConfig`, `SocketSlackLogbackAppenderConfig`, `SocketSlackLogbackAppenderConfig` + `PluginEntryLoader` in socket zone `admin`. The sdk jar carries `SlackLogbackAppender` itself — a Logback appender POSTing WARN/ERROR log events to a configurable webhook.
- Admin lane routes: `/console`, `/log-folder`, `/log-files`, `/log-files/content`, `/log-files/content/search`, `/logs/tail`, `/logs/search`, `/logs/before`, `/slack-logs`, `/test`, `/settings`, `/api/v1/settings`, `/api/v1/slack-logs`.
- `AdminLogFilesDeletionScheduleConfig` — scheduled deletion of log files (destructive-by-design housekeeping; retention-driven).
- `AdminLogsMonitorSettingValidator` — settings validation.
- Menus: console, log-folder, settings entries.

### Data model and migrations
No tables, no SQL. State in `ezy_settings` + the log files it reads.

### Integration/trust boundaries
- Reads arbitrary files in the platform log folders — the console/log-file endpoints expose whatever any plugin writes to logs (tokens, PII in stack traces) to admin users. Corpus verified the tail/search behavior and the 500-NPE-on-missing-targetType defect.
- Slack/webhook forwarding ships log content to an external endpoint — log egress control depends on the webhook URL setting; warn-only vs warn+stack modes verified by corpus with a mock webhook.
- `SlackLogbackAppender` in **all three lanes** means socket-lane internals also egress — broader than a naive "admin log viewer" reading.

### Upgrade/rollback risk
Low; log deletion scheduler could delete operator-wanted logs if misconfigured (irreversible but external to the platform DB).

### Runtime verification matrix
| Claim | Status |
|---|---|
| tail/search/before behavior incl. defects | ✅ runtime-verified corpus 2026-12-07 |
| Slack forwarding end-to-end | ✅ verified against mock webhook (corpus) |
| Lane coverage of the appender (web+socket+admin) | 🫙 artifact-only |
| Log deletion scheduler firing/retention semantics | ❓ unverified |

### Corpus delta
Confirms everything in `logs-monitor.md`; **adds**: the per-lane appender config classes proving the Slack appender is installed into web+socket lanes (not just admin), the file-deletion scheduler class, artifact hash for 1.6.3.

### Open questions
- Deletion schedule default retention and exact cron.
- Whether the appender rate-limits or can flood the webhook on error storms.

---

## 4. data-backup

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.9` (2026-11-17), DevOps, free |
| Modules | `admin-plugin` only |
| Artifact analyzed | `data-backup-0.0.9.zip` — SHA256 `d3fc63219d7d867a…` (208,706 bytes) |

### Artifact/mechanism inventory
- Routes confirmed exactly as corpus inventory (23 admin routes): client register/ping/status, snapshots, platform-files, privileges, scheduler/S3/deletion settings.
- Background workers (new class-level evidence): `AdminRealtimeBackupScheduler`, `AdminRealtimeDatabaseSnapshotWorker`, `AdminEzyPlatformBackupDeletionScheduler`, `AdminEzyPlatformBackupDeletionWorker`, `AdminDataBackupWorker` — i.e., three distinct background loops: snapshot creation, external-CLI backup pull coordination, and retention deletion of old backups.
- `/dev/null` constant confirms shell-out redirection of tool output (consistent with corpus's mysqldump/binlog findings).

### Data model and migrations
No tables, no SQL — settings-only plugin. Confirmed at artifact level.

### Integration/trust boundaries
- Shells out to `mysqldump`/`mysqlbinlog`/`pg_dump` — the verified out-of-the-box failure (missing client binaries in app image) is the dominant operational risk; corpus has already verified this end-to-end including the repeatable packaging fix.
- **Deletion worker**: retention logic deletes old snapshot/binlog files — correct sizing of the storage volume and retention settings is a data-loss surface (deleting the only good backup).
- Database privilege endpoints can issue GRANTs in MySQL — writes to the database server's privilege system.

### Upgrade/rollback risk
Low for schema; operationally the deletion worker is irreversible.

### Runtime verification matrix
| Claim | Status |
|---|---|
| No-restore (one-directional) | ✅ bytecode+runtime verified in corpus (OQ-42) |
| File PITR via external CLI | ✅ runtime-verified 2026-12-07 |
| Database snapshot/binlog pull with provisioned tools | ✅ runtime-verified 2026-12-07 |
| Snapshot scheduling firing correctly over multiple days | ❓ partially verified only |

### Corpus delta
This plugin is the most deeply runtime-verified in the corpus; artifact analysis **confirms all of it** and **adds**: exact worker/scheduler class names, SHA256 for the 1.6.3 artifact. No corrections.

### Open questions
- S3 destination end-to-end (corpus gap persists — settings exist, upload path unverified live).
- Backup encryption at rest — nothing in artifact suggests encryption; snapshots are plaintext SQL (corpus verified probe row readable in plaintext). Treat backup storage as sensitive as the database itself.

---

## 5. markdown

### Metadata
| | |
|---|---|
| Marketplace latest | `0.2.6` (2026-11-21), Editor, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `markdown-0.2.6.zip` — SHA256 `75ff0d95d67ad8a7…` (159,564 bytes) |

### Artifact/mechanism inventory
- Web lane: `WebApiMarkdownController` with `/markdown/api/v1/convert-to-html` (+ alias `/api/v1/markdown/convert-to-html`); `WebConvertMarkdownToHtmlEventHandler`.
- Admin lane: `AdminApiMarkdownController` `/api/v1/convert-to-html`; `AdminConvertMarkdownToHtmlEventHandler`; shared `ConvertMarkdownToHtmlEventHandler` in sdk (38 classes — parser/renderer).
- The event-handler pair is the integration contract: other plugins convert markdown by firing a platform event rather than calling the controller — composable behavior worth documenting for builders.

### Data model and migrations
None — stateless converter.

### Integration/trust boundaries
- **XSS**: corpus runtime-verified (OQ-41) that sanitization is blacklist-only — `<script>`/`<img onerror>`/`<svg onload>` escaped, but `javascript:` URLs, event-handler attributes (`onclick`, `onmouseover`) and `<iframe>` pass through verbatim. Nothing in the 0.2.6 artifact contradicts this; treat renderer output as unsafe unless the consumer re-sanitizes. This is the single most security-relevant fact about this plugin.
- Conversion endpoint is unauthenticated web-lane surface ❓ (needs runtime check whether it requires login — CSRF/abuse as a rendering oracle is low-impact but noise).

### Upgrade/rollback risk
None — stateless.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Sanitization policy (blacklist-only) | ✅ runtime-verified corpus 2026-11-30 |
| Event-handler conversion contract | 🫙 artifact-only |
| Endpoint auth requirements | ❓ |

### Corpus delta
Confirms corpus; **adds** exact web+admin event handler class names, artifact hash.

### Open questions
- Is the conversion endpoint rate-limited?
- Which markdown flavor/extensions (tables, footnotes) — constant pool suggests a full flexmark-style pipeline but extension list unextracted.

---

## 6. socket-monitor

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.3` (2026-11-15), DevOps, free |
| Modules | `socket-plugin` only |
| Artifact analyzed | `socket-monitor-0.0.3.zip` — SHA256 `4f36871d327b5523…` (27,560 bytes), byte-identical to the artifact the corpus scanned for 1.6.1 era (version unchanged since) |

### Artifact/mechanism inventory
- `module.properties`: `zone.name=admin`, `entry_loader=com.ezyplatform.socket.monitor.plugin.EntryLoader`, **`listen_events=USER_LOGIN`** (new evidence — it hooks socket logins, consistent with its admin-login controller).
- 27 classes: `AdminLoginController`, `ModuleRequestController`, `SettingsRequestController`, `StatisticsRequestController`, `SocketMonitorAdminRequestInterceptor`, `SocketMonitorAdminPermissionService`, `SocketMonitorAdminRoleRepository/Service`, `AbstractController`.
- Depends on `com.tvd12:ezyfox-monitor` (provided) — statistics come from the ezyfox server core itself.

### Data model and migrations
No tables in package; role storage unresolved (corpus ❓ stands) — likely socket-zone storage or core tables.

### Integration/trust boundaries
- Corpus runtime facts (2026-12-01) dominate: socket lane auth is token-only, default `admin/admin` credential in `ezy-settings.xml`, websocket without TLS by default. This plugin is the *management surface* of that lane — its permission service is the only thing between a socket-authenticated user and module/settings/statistics inspection.
- `USER_LOGIN` event hook + own role repository means the socket lane has a parallel admin model decoupled from HTTP admin — a role assignment here does not appear in the HTTP admin user management.

### Upgrade/rollback risk
None — stateless artifact.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Socket lane enable/handshake/login behavior | ✅ runtime-verified corpus 2026-12-01 |
| socket-monitor statistics/permission semantics | ❓ still unverified (corpus gap confirmed) |
| listen_events=USER_LOGIN wiring | 🫙 artifact-only |

### Corpus delta
Confirms corpus scan (same 0.0.3). **Adds**: `listen_events=USER_LOGIN` and the `ezyfox-monitor` dependency as the statistics source, artifact hash.

### Open questions
- Where admin roles persist.
- What commands Module/Settings/Statistics controllers expose exactly (frame-level).

---

## 7. ezydefence

### Metadata
| | |
|---|---|
| Marketplace latest | `0.1.6` (2026-11-27), Security, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `ezydefence-0.1.6.zip` — SHA256 `48009174e81b2b72…` (343,791 bytes) |
| Jar payload | `ezydefence-admin-plugin-0.1.6.jar` + `ezydefence-sdk-0.1.6.jar` (116 classes) |

### Artifact/mechanism inventory
- Admin routes (~24 constants): `/blacklist` CRUD, `/whitelist` + `/whitelist/edit-item`, `/admin-ips` CRUD, `/ip-regions` + `/ip-regions/selected`, `/monitored-services` CRUD, `/requested-ips`, `/requested-uris`, `/requested-ip-uris`, `/requests`, `/settings`, `/settings/admin`, `/settings/monitored-service-status-appender/start|stop|restart`.
- `AdminEzyDefenceInterceptor` — the in-process enforcement point (blocks at request interception, per corpus).
- `AdminEMonitoredServiceStatusAppender` — background appender tracking health of monitored services.
- **External network dependency (new evidence):** constant pool contains `https://ftp.apnic.net/stats/apnic/delegated-apnic-latest` — the plugin downloads APNIC delegation statistics to build IP→country/region mapping for the `/ip-regions` feature. This is an outbound fetch to a third-party operated file; if the operator relies on region blocking, its freshness depends on this download succeeding (and it is plaintext-integrity-unverified HTTPs to an FTP mirror host — no checksum/signature mechanism visible at artifact level ❓).
- CIDR constants `/32`, `/128` in sdk — per-IP and subnet matching logic.

### Data model and migrations
Tables across 6 SQL scripts (schema assembled cumulatively): `ezydefence_blocking_ips` (with `blocked_by_admin_id`, `blocked_at`, `blocked_until` — time-bounded bans, corpus-confirmed), `ezydefence_white_uri_ips`, `ezydefence_requested_ips`, `ezydefence_requested_ip_uris`, `ezydefence_requested_uris`, `ezydefence_admin_ips`, `ezydefence_monitored_services`.

**Migrations — high-risk index surgery:**
- `alter_to_add_domain_name.sql` (150 lines): on the three high-volume traffic tables (`requested_ips`, `requested_ip_uris`, `requested_uris`) it **drops the primary key, drops 4 indexes, adds a surrogate `id` AUTO_INCREMENT column, re-adds PK + unique keys** — on a busy production table this is a long-locking operation; on multi-domain upgrades it rewrites what used to be the natural key (`uri`,`ip`) into `key_uri_ip` UNIQUE etc. If the migration fails midway (timeout), the table is left without its original PK — **backup before upgrade is mandatory**.
- `alter_truncate_uri.sql` widens `uri` to varchar(300) on 4 tables.
- `alter_varchar_25_to_50.sql` widens status columns.
- No data-deleting migrations, but the PK/index rebuild pattern is the riskiest migration shape in this lane besides sites' DELETE.

### Integration/trust boundaries
- **Admin IPs list (`/admin-ips`)**: the artifact confirms a separate allowlist of admin-source IPs — misconfiguration can lock operators out of the admin panel entirely (self-inflicted denial).
- Enforcement is platform-wide once installed: every web/admin request passes the interceptor — false positives in region blocking take the whole site down for those users.
- Privacy: the requested-ip/uri tables are a **full traffic log** (IP × URI × counts) — personal data under GDPR/ Vietnamese decrees on personal data; retention is unbounded by default ❓ no cleanup scheduler class visible (contrast logs-monitor/file-manager which do have cleanup workers — ezydefence does not).

### Upgrade/rollback risk
High migration risk (see above); rollback impossible without DB backup because PK restructure is not reversible by script.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Endpoint inventory (27 admin) | ✅ corpus runtime-verified |
| Blocking actually denies traffic | ❓ never enforcement-tested (corpus admits) — **the single most important missing experiment for this plugin** |
| APNIC region download behavior/freshness | 🫙 artifact-only (new) |
| Traffic-log growth/retention | ❓ |

### Corpus delta
Confirms inventory and schema claims. **Adds**: APNIC delegated-stats external dependency, exact migration risk analysis of `alter_to_add_domain_name.sql` (PK drop/rebuild), the absence of any traffic-log cleanup worker.

### Open questions
- Does blocking enforcement actually return 403 (corpus's own open item)?
- APNIC fetch: schedule? failure behavior? Does region blocking fail open or closed?
- Maxmind-style geo data vs APNIC delegation — accuracy expectations.

---

## 8. graphql

### Metadata
| | |
|---|---|
| Marketplace latest | `0.3.3` (2026-12-03), Website, free |
| Modules | `web-plugin` + `socket-plugin` + `admin-plugin` |
| Artifact analyzed | `graphql-0.3.3.zip` — SHA256 `a23a869c5398974a…` (1,963,579 bytes). Also downloaded `0.3.2` (1,963,728 bytes) for diffing |
| Jar payload | sdk 93 classes, admin 277, web 68, socket plugin; zone `chat` for socket lane (`entry_loader=org.youngmonkeys.graphql.socket.plugin.PluginEntryLoader`) |

### Version diff 0.3.2 → 0.3.3 (this lane, bytecode-verified)
**Zero class additions/removals in all four jars. Exactly ONE class bytecode-changed: `org.youngmonkeys.graphql.admin.encryption.AdminGraphQLWebhookReEncryptor`.** All other differences are Maven pom metadata. Every runtime finding the corpus made on 0.3.1/0.3.2 carries forward to 0.3.3 unchanged. The release exists solely to ship/adjust webhook-secret re-encryption for the platform's key-rotation infrastructure.

### Artifact/mechanism inventory
- The artifact confirms the corpus's deep picture (script-executing fetcher platform, everything-is-an-event, MCP server). Scale correction: the admin jar contains **~280 classes of which well over 150 are `AdminMcp*ToolEventHandler` / `*SchemaEventHandler` pairs** — the MCP surface is much larger than a "few tools": class inventory covers schema introspection (GraphQL/event/class/view/singleton/ezyfunction/template-parameters), content access (posts/pages/products/categories/terms/skills, mail+content templates, page fragments with chunked reading), authoring (create-fetcher drafts for both web+admin, cron-expression authoring guide, event-handler authoring guide), commerce (generate-checkout-link prompt), and system (server-start-time, swagger, SQL scripts, view URLs).
- `AdminApiMcpToolsController` + `AdminMcpServerController` + `AdminApiSqlScriptsController` + `AdminGraphQLApiSystemEndpointController` among the REST controllers.
- Socket lane in zone `chat` — GraphQL-over-realtime in the public chat zone, not the admin zone: exposure semantics differ sharply from socket-monitor.

### Data model and migrations
`tables.sql`: single table **`graphql_webhooks`** — `id` PK, `event_name` varchar(120), `webhook_type` default `DEFAULT`, `endpoint_url` varchar(2048), **`bearer_token` mediumtext** — this is what `AdminGraphQLWebhookReEncryptor` re-encrypts; `description`, `status` default `ACTIVATED`, timestamps; indexes on (event_name,status,id), (event_name,id), (webhook_type,status,id). No destructive migrations. Corpus's "entity model verified 2026-11-30" remains accurate.

### Integration/trust boundaries
- Webhook bearer tokens at rest: mediumtext, now covered by the re-encryption machinery — implies tokens are stored encrypted with the platform key in current releases. Pre-rotation key compromise = all outbound webhook credentials compromised.
- Corpus's security verdict (bytecode-verified 2026-12-03) stands unmodified for 0.3.3: script execution sandbox absence, MCP exposure caveats, empty-fetcher-manager execution block. Nothing in the diff weakens or strengthens it.
- Fetcher authoring = **remote code authoring as a feature**: any admin (or any MCP client with admin token) can create executable fetchers — the plugin is deliberately a code-execution surface; the trust boundary is entirely the admin auth layer.

### Upgrade/rollback risk
Low for 0.3.2→0.3.3 (no schema change, one class). Key rotation without running re-encryption makes existing webhook bearer tokens unreadable — operational ordering matters.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Corpus runtime picture (endpoints, MCP internals, script execution) | ✅ verified for 0.3.1/0.3.2 — proven applicable to 0.3.3 by bytecode identity |
| `/graphql` execution 404 issue | ✅ corpus-verified; artifact unchanged |
| Webhook dispatch end-to-end | ❓ |

### Corpus delta
**Adds**: exact 0.3.2→0.3.3 diff (repackaging + re-encryptor), webhook table DDL evidence, MCP handler scale quantification (~150+ handler classes), artifact hashes. No corrections — corpus is accurate.

### Open questions
- Does the re-encryption run automatically on upgrade or require an explicit admin action?
- Webhook delivery retries/signing — unextracted.

---

## 9. ezyaccount

### Metadata
| | |
|---|---|
| Marketplace latest | `0.2.4` (2026-11-08), Utilities, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `ezyaccount-0.2.4.zip` — SHA256 `19e0513defaa0f0c…` (2,750,232 bytes) |

### Artifact/mechanism inventory
- Web lane (the real surface, corpus-correct): `WebApiAccountController`, `WebApiAccountMemberController`, `WebApiCommonAccountController`, `WebApiEzyAccountLetterController`, `WebApiEzyAccountMediaController`, `WebApiEzyAccountNotificationController`; routes include `/account`, `/account/members`, `/account/members/add`, `/account/member-activity-histories`, `/account/inbox/{letterId}`, `/media/settings`, `/account/update`.
- Admin lane is thin as corpus states: only settings controllers + `AdminAccountMemberEntityIndexAppender` (background index builder).
- `EzyAccountValidateUserUpdateEventHandler` (web) — validation hook into user updates from other plugins.

### Data model and migrations
Full DDL extracted — 3 tables, no destructive migrations:
- **`ezyaccount_account_member_entities`** (10 cols): polymorphic account/member/entity triple typing (`account_type`,`account_id`,`member_type`,`member_id`,`entity_type`,`entity_id`); UNIQUE KEY `key_account_member_entity` over all six; status indexes. This is a generic membership/ACL backbone — any entity type can be a member of any account type.
- **`ezyaccount_account_member_entity_roles`** (7 cols): `role_type`+`role_id` per member-entity; UNIQUE KEY `key_member_entity_role`.
- **`ezyaccount_account_member_entity_activity_histories`** (10 cols): `feature`, `method`, `uri` varchar(350), `uri_type`, `parameters` **mediumtext** — a full activity audit log with request parameters. 10 indexes incl. pagination composites.

### Integration/trust boundaries
- **Privacy-sensitive by design**: the activity history table stores request URIs + parameters (mediumtext) of member actions — query strings frequently carry PII/tokens. No cleanup/retention worker class exists in the artifact ❓ — unbounded PII accumulation.
- The polymorphic type system means other plugins (ERP/CRM in other lanes) can hang their own entity types off this backbone — it is identity/tenancy infrastructure, not a standalone feature. Integration boundary with ezyerp-type plugins: they reference these accounts; nothing in this artifact enforces referential integrity (no FKs anywhere).
- Roles are typed but not permission-checked here — enforcement is the consumer plugin's job (artifact shows no permission interceptor). Misunderstanding this = broken object-level authorization in dependent apps.

### Upgrade/rollback risk
Low — additive schema only.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Route inventory + entity model | ✅ corpus runtime-verified |
| Activity-history parameter capture content | 🫙 artifact-only (table shape proves capability, not what is written) |
| Retention/cleanup | ❓ no evidence of any |

### Corpus delta
Confirms corpus (which already had the 3-table model). **Adds**: exact unique keys and index list, the index-appender class, artifact hash, the no-retention observation.

### Open questions
- What exactly writes into `parameters` — full query strings including tokens?
- Who consumes `ezyaccount` roles downstream (needs cross-lane evidence).

---

## 10. ezymail

### Metadata
| | |
|---|---|
| Marketplace latest | `0.3.4` (2026-11-27), Utilities, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `ezymail-0.3.4.zip` — SHA256 `af8ddaa038da9baf…` (1,968,330 bytes) — **same version the corpus analyzed** |

### Artifact/mechanism inventory
- **Seven delivery providers confirmed by constant-pool endpoints + settings routes**: SMTP, Gmail API (OAuth2 flow incl. `https://www.googleapis.com/auth/gmail.send` scope + refresh appender), Mailgun (`https://api.mailgun.net` `/v3/`, `/messages`), Mailchimp/Mandrill (`https://mandrillapp.com/api/1.4` `/messages/send`), Microsoft Graph (`https://graph.microsoft.com/v1.0/users/` `/sendMail`, `login.microsoftonline.com` `/oauth2/v2.0/token`), AWS SES (`aws4_request` signing constants, `email.ap-southeast-1.amazonaws.com` `/v2/email/outbound-emails`), plus a sandbox provider.
- Routes (~30 admin): `/compose`, `/draft-mails`, `/mails` send/resend, `/mails/{id}/actions|histories`, `/mails/{id}/mark-as-spam`, `/templates` full CRUD + `/template-by-name/{name}` + `/templates/{id}/make-a-copy` + preview, `/settings/mail-delivery-services/{code}` incl. `/send-test-mail` + `/set-as-default`, `/users/{userId}/mails`.
- Web lane: `/mail/click`, `/mail/read` (**open/click tracking endpoints**), `/mail/unsubscribe`, `/mail/resubscribe`, `/ezymail/mail/unsubscribe`.
- Background appenders: `AdminAbstractMailClickTrackAppender`, `AdminAbstractMailHistoryAppender`, `AdminAbstractUnsubscribedMailAppender` (async event persistence), `AdminUpdateMailRecipientAppender`, `AdminGmailApiAccessTokenRefreshAppender` (token refresh loop).

### Data model and migrations
Tables: `ezymail_mails` (+ migration-added `number_of_to/cc/bcc_emails` counters and `composer_type` polymorphism), `ezymail_mail_participants` (+`participant_entity_type`,`participant_id` migration), `ezymail_mail_actions`, `ezymail_mail_histories` (by_admin_id/by_user_id attribution), **`ezymail_mail_click_tracks`** (`mail_id`, `url` mediumtext — every clicked link per recipient), `ezymail_unsubscribed_emails` (suppression list).
**Migrations**: 10 alter scripts — drop/rebuild indexes (`alter_mail_add_template_index.sql` drops 3 indexes), add UNIQUE KEY `key_mail_participant` (mail_id,participant_type,participant_email) — the unique-key addition **will fail on existing duplicate data**; no pre-cleanup script ships ❓. No row-deleting migrations.

### Integration/trust boundaries
- **Privacy**: click+read tracking per recipient is behavioral surveillance data; combined with `participant_entity_type/participant_id` it ties tracking to CRM-style entities. Vietnamese/EU privacy regimes treat this as personal data — operators need consent/notice, and there is no consent-management surface in the plugin ❓.
- **Credentials**: SMTP passwords, Gmail refresh tokens, AWS SES signing keys, Mailgun/Mailchimp/MS Graph secrets all live in settings storage — protection depends on platform settings encryption; no `*ReEncryptor` class in this artifact (contrast ezylogin/graphql/mail-server) — mail provider credentials are **not** covered by the new key-rotation machinery ❓ (potentially plaintext or non-rotatable).
- Unsubscribe endpoints are public by design (unauthenticated) — enumeration/abuse surface but standard practice.
- The store-and-forward reliability ceiling (at-most-once, in-memory) is corpus bytecode-verified — confirmed unchallenged by this artifact scan.

### Upgrade/rollback risk
Medium: unique-key migration can fail on dirty data; index rebuilds on large mail tables lock.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Endpoint inventory, provider set, delivery internals | ✅ corpus runtime+bytecode verified (same 0.3.4) |
| Event-contract payload caveats | ✅ corpus-verified |
| Credential encryption at rest | ❓ not verifiable from artifact — depends on core settings encryption; absence of ReEncryptor noted |
| Tracking endpoints live behavior | ❓ not runtime-probed in corpus |

### Corpus delta
Confirms corpus comprehensively. **Adds**: exact provider endpoint URLs/scope constants, the absence of re-encryption coverage for provider credentials, unique-key migration data-conflict risk, click-track table shape.

### Open questions
- Are provider secrets encrypted in `ezy_settings`? Needs runtime inspection of a configured instance.
- Does SES signing use stored long-term AWS keys (yes per `aws4_request` constants — no SESv2 SMTP alternative)?

---

## 11. ezylogin

### Metadata
| | |
|---|---|
| Marketplace latest | `0.4.9` (2026-12-03), Utilities, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `ezylogin-0.4.9.zip` — SHA256 `2d4f94798232a8f3…` (957,790 bytes); `0.4.8` also downloaded for diff (954,836 bytes) |

### Version diff 0.4.8 → 0.4.9 (bytecode-verified)
Exactly **+3 classes, −0**: `AdminTwoFactorSecretReEncryptor`, `AdminEzyLoginAdminMetaRepository`, `AdminEzyLoginUserMetaRepository`. Decompilation (`javap`) shows `reEncrypt(AdminEncryptedValueReEncryptor)` walking meta keys **`ezylogin2faAuthenticatorAppSecret`** and **`ezylogin2faAuthenticatorAppPendingSecret`** for both admin and user metas — proof that TOTP secrets (a) live in user/admin meta storage, (b) are encrypted at rest, (c) participate in platform key rotation. This release exists purely for encryption hygiene.

### Artifact/mechanism inventory
The artifact confirms the corpus's picture and quantifies its breadth — web+admin constant pools contain **~180 route constants**:
- **End-user auth** (`/ezylogin/api/v1/`): login/register/forgot/reset/activate/resend, anonymous users (`/anonymous`), `/access-token/renew`, `/access-token/fetch-to-cookie`, `/socket-access-token`, `/users/contains`.
- **Full OAuth2/OIDC provider** (both lanes): `/oauth2/authorize|token|introspect|revoke|userinfo|jwks|par|logout`, `/.well-known/openid-configuration`, `/.well-known/jwks.json` — **including PAR (pushed authorization requests)**, rare in small platforms.
- **SSO client**: `/callback/{providerName}` for Google/Facebook (constants for `accounts.google.com`, `graph.facebook.com` v11 + `www.googleapis.com/oauth2/v2/userinfo`), consent flow `/consent|approve`, admin-lane SSO (`/ezylogin/sso/admin/...`) — the admin panel itself can be SSO-protected.
- **2FA**: `/users/me/2fa` + `/admins/me/2fa` — authenticator-app setup/enable/disable AND email-code variants; `/2fa/verify|cancel`.
- **CLI device flow**: `/ezylogin/cli`, `/ezylogin/api/v1/cli/me/token` — corpus verified this as textbook PKCE.
- **Session management**: `/login/user-sessions`, `/user-sessions/{id}/logout`, `/user-session/revoked-reason`, admin `/user-sessions` + `/admin-access-tokens` CRUD + `/admins/{username}/allow-auto-renewal-access-token`.
- Background appenders: `AdminRenewAdminAccessTokenAppender` (auto-renewal loop), `AdminRevokeExpiredUserSessionAppender` (hygiene).
- `/audit-logs` + `AdminSsoAuditLogController` — SSO audit surface.

### Data model and migrations
6 tables, full DDL extracted:
- `ezylogin_oauth20_client_ids` (14 cols): `client_id`/`client_secret` varchar(256) each with own UNIQUE KEY — **client_secret stored reversibly** (has to be, for confidential clients) — whether encrypted at rest depends on field-level handling ❓ artifact cannot confirm.
- `ezylogin_oauth20_client_id_redirect_uris` — per-client redirect allowlist (good).
- `ezylogin_oauth20_users` — code grants, polymorphic admin/user (`admin_id`+`user_id` migration).
- `ezylogin_oauth20_user_access_tokens` / `_refresh_tokens` — token varchar(256) UNIQUE, `expired_in_seconds`+`expired_at`, refresh_token_id linkage. Tokens indexed by value — lookup requires either plaintext or deterministic hashing ❓ bytecode needed.
- **`ezylogin_user_sessions`** (21 cols) — the privacy-critical table: `access_token_hash` varchar(128) UNIQUE KEY (access tokens stored as hashes — good), `ip_address`, `user_agent` mediumtext, **`login_latitude`/`login_longitude` decimal(9,6) + `login_location_accuracy` + `login_country_code`/`login_location`** — per-session GPS-grade geolocation storage. 6-decimal lat/long is ~0.1m precision — far beyond what's needed for security UX; collection minimization questionable, and operators must disclose this in privacy notices.
- Migrations: `alter_oath_tables.sql` drops PKs/indexes, **drops column `refresh_token`** (data-losing but schema-correct cleanup of a deprecated design), adds polymorphic owner typing. `alter_user_sessions_add_user_id_created_at_index.sql` additive. No rollback scripts.

### Integration/trust boundaries
- This plugin **is** the platform's identity perimeter: everything else in the lane (file-manager shares, ezyaccount membership, mail ownership) trusts its tokens/sessions.
- Corpus-verified gaps stand for 0.4.9 (browser-flow PKCE/auth-code hygiene OQ-94 — bytecode unchanged in web jar).
- Admin access tokens are renewable automatically (`/allow-auto-renewal-access-token`) — long-lived machine credentials; combined with corpus's cleartext token-at-rest finding for the core, the secrecy of this store is the whole security of API automation.
- Geolocation: see above — the most privacy-sensitive storage in the lane after ezymail tracking.

### Upgrade/rollback risk
Medium — PK/index surgery plus one dropped column; no down-migrations. Key rotation without re-encryption pass invalidates existing TOTP secrets (users locked out of 2FA).

### Runtime verification matrix
| Claim | Status |
|---|---|
| Endpoint inventories (44+21+11+12+8) | ✅ corpus runtime-verified |
| OIDC internals security posture | ✅ corpus bytecode-verified for 0.4.8/0.4.9-era artifact; web jar bytecode-identical so still valid |
| 2FA secret re-encryption execution path | 🫙 artifact-only (new, decompiled) |
| Geolocation capture actually happening at runtime | ❓ table proves capability; capture conditions unverified |

### Corpus delta
**Adds**: the 0.4.8→0.4.9 diff and its proof, exact session-table geolocation columns (corpus entity model did not highlight lat/long precision), PAR endpoint presence, artifact hashes. Confirms everything else.

### Open questions
- Token-at-rest format in `ezylogin_oauth20_user_*_tokens` (plaintext vs hash) — the session table uses hashes, the oauth tables unclear.
- Where does login lat/long come from — browser-provided or IP-geo lookup? Consent?

---

## 12. mail-server

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.1` (2026-12-01), Utilities, free |
| Modules | `web-plugin` + `socket-plugin` + `admin-plugin` |
| Artifact analyzed | `mail-server-0.0.1.zip` — SHA256 `21b8c68ef06a1bcd…` (2,739,511 bytes) |
| Jar payload | sdk 291 classes across lanes — the largest codebase in this lane |

### Artifact/mechanism inventory
- **A complete pure-Java SMTP + IMAP server inside the EzyFox socket lane.** `module.properties` (socket): `zone.name=mail-server`, `entry_loader=org.youngmonkeys.mail.server.socket.plugin.PluginEntryLoader`, custom `zone.setting_file=mail-server-zone-settings.xml` + custom **`protocol.setting_file=mail-server-protocol-settings.xml`** — it defines its own wire protocol server through the platform's protocol-server SPI. Socket classes include a full IMAP4 implementation (`ImapServer`, `ImapConnection`, `ImapSession`, `ImapCommand`, `ImapFetchProcessor`, `ImapSearchProcessor`, `ImapMimeParser`, `ImapBodyStructures`, folder/selected-state machines) and SMTP (`SmtpSession`, `SmtpAuthenticatedUser`, protocol constants `220 2.0.0 Ready to start TLS`, `354 End data with <CR><LF>.<CR><LF>`, `* BYE Too many authentication failures`, `* ID ("name" "EzyPlatform Mail Server")`, `* NAMESPACE`).
- **Outbound delivery**: `SocketMailServerOutboundWorker` (+Config) — a background queue drain worker; transport providers `SocketDirectMailServerTransportProvider` (direct MX delivery!) and `SocketSmtpRelayMailServerTransportProvider` (relay/smarthost), managed by `SocketMailServerTransportProviderManager`. `/transports/port-25-check` and `/transports/{id}/test` routes confirm operator tooling for outbound connectivity verification.
- Admin routes (~40): domains CRUD + `/domains/{id}/dns-check` (MX/SPF verification tooling), mailboxes, aliases + destinations, mailing lists + members, app-passwords, transports + transport-rules, outbound-queue inspect + `/outbound-queue/retry`, webmail full message API (read/flags/move/send/attachments/conversation/raw).
- Web lane: webmail UI shell (`/mail-server/webmail`) + `/api/v1/mail-server/lists/unsubscribe` (list management).
- Encryption: `AdminMailServerTransportReEncryptor` — transport credentials (relay passwords) join the platform key-rotation machinery (third plugin in lane).

### Data model and migrations
`scripts.sql` — **14 tables**, the largest schema in the lane: `mail_server_domains`, `mail_server_addresses` (domain_id+local_part), `mail_server_mailboxes`, `mail_server_messages` (`message_id_header` — RFC Message-ID), `mail_server_mailbox_messages` (mailbox×message×thread×folder), `mail_server_mailbox_folder_states` (IMAP UID validity/state per folder), `mail_server_transports`, `mail_server_outbound_queue` (envelope_from…), `mail_server_aliases` + `mail_server_alias_destinations`, `mail_server_mailing_lists` + `mail_server_mailing_list_members`, `mail_server_app_passwords` (owner_type polymorphic), `mail_server_transport_rules`. Single migration script only (initial schema for 0.0.1); no destructive statements. Message content storage model (blob vs file) unresolved at DDL level — `mail_server_messages` columns beyond the header need deeper extraction ❓.

### Integration/trust boundaries
- **This plugin turns the platform into a public-internet mail server** — the most operationally dangerous capability in the lane: SMTP receivers are spam/abuse magnets, direct-MX outbound delivery requires correct PTR/SPF/DKIM or all mail lands in spam, and an open-relay misconfiguration is a legal liability in many jurisdictions. `/transports/port-25-check` exists precisely because most cloud/VPS providers block outbound 25.
- Corpus runtime-verified TLS end-to-end and the empty-body activation NPE core bug — still valid for this artifact.
- Anti-spam: corpus notes constant-pool evidence of SPF/DKIM-ish machinery and jsoup-sanitized webmail; confirmed consistent with artifact. Whether inbound rejection actually works under attack load is untested ❓.
- App passwords = additional credential store beside ezylogin — covered by re-encryption for transports but mailbox/app-password credential storage format unverified ❓.
- Mailing lists with public unsubscribe — abuse vector if lists are open-posting (moderation model unextracted ❓).

### Upgrade/rollback risk
Low now (single-schema plugin), but schema is big and young — expect heavy migration churn in upcoming versions. Outbound queue rows in flight during upgrade — worker shutdown/ordering behavior unverified.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Install/activate + core NPE bug | ✅ corpus runtime-verified 2026-12-01 |
| TLS authenticated end-to-end | ✅ corpus runtime-verified |
| Full IMAP semantic correctness (FETCH/SEARCH edge cases) | ❓ artifact shows implementation depth, not correctness |
| Direct MX delivery working in practice (reputation, port 25) | ❓ environment-dependent |
| Security under real spam load | ❓ |

### Corpus delta
Confirms corpus's "reference implementation" reading. **Adds**: exact socket protocol wiring evidence (`protocol.setting_file`, zone name), outbound worker/transport-provider class structure, 14-table inventory with names, the re-encryptor presence, artifact hash.

### Open questions
- Message body storage (DB blob vs filesystem) and growth management.
- DKIM signing present or only verification?
- Rate limiting / anti-abuse controls on inbound SMTP.

---

## 13. file-manager

### Metadata
| | |
|---|---|
| Marketplace latest | `0.0.2` (2026-12-02), Utilities, free |
| Modules | `web-plugin` + `admin-plugin` |
| Artifact analyzed | `file-manager-0.0.2.zip` — SHA256 `70411d35a85d296f…` (910,676 bytes); `0.0.1` also downloaded for diff (911,121 bytes) |

### Version diff 0.0.1 → 0.0.2 (bytecode-verified)
**Zero class additions/removals/bytecode changes in sdk (198 classes) and web-plugin (120 classes). Admin jar: exactly 2 classes bytecode-changed — `AdminFileManagerFileIndexAppender` and `AdminFileManagerFolderIndexAppender`.** Everything the corpus verified on 0.0.1 (security model, media-type restriction, `/view` bypassing `downloadAllowed`, copy-then-delete moves) applies to 0.0.2 unchanged. The release tunes file/folder index building only.

### Artifact/mechanism inventory
- Scale: ~100 route constants per lane — a full Google-Drive-shaped system: personal space (`/my/files`, `/my/folders`, versioning `/files/{fileId}/versions` incl. `/versions/{versionId}/restore`), system space (admin-only `/system/...` mirror), **sharing** (`/my/shares`, `/share-recipients/suggest`, `/shared-with-me`, target-shares), **public share-links** (`/s/{shareToken}`, `/share-links/{shareToken}/password` — password-protected links), trash with `/trash/restore`, `/trash/empty`, `/trash/delete`, quotas (`/quotas/{ownerType}/{ownerId}/usage/recalculate`), copy/move transfers, search.
- Background: `AdminFileManagerFileIndexAppender`/`AdminFileManagerFolderIndexAppender` (search indexing), **`AdminFileManagerTrashCleanupScheduleConfig` + `AdminFileManagerTrashCleanupWorker`** (new evidence — automatic permanent deletion of trashed items).
- Web lane mirrors personal+share surface for end users (`/file-manager/my/...`, `/file-manager/s/{shareToken}`).

### Data model and migrations
9 tables, no destructive DDL: `file_manager_folders`, `file_manager_files` (both owner-polymorphic `owner_type`+`owner_id`), `file_manager_folder_histories` + `file_manager_file_histories` (audit/versions metadata), `file_manager_shares` (target_type polymorphic), `file_manager_share_recipients`, `file_manager_quotas`, `file_manager_storage_usages`, `file_manager_recent_accesses` (**per-user access tracking — privacy notice needed**). No FKs (platform convention).

### Integration/trust boundaries
- Corpus-verified security concerns (2026-12-02) carry forward: `/view` bypasses `downloadAllowed=false`; upload restricted to JPEG/PNG via platform MediaService; cross-owner move = copy-then-delete (non-atomic — crash window loses data).
- **Trash cleanup worker is irreversible deletion**: retention misconfiguration = permanent user data loss. The worker class exists in admin jar; default retention unextracted ❓.
- Public share links: token in URL (`/s/{shareToken}`) — link-sharing is capability-security; anyone with the URL reads content. Password protection optional. No expiry/max-uses visible at route level ❓.
- Media storage backend is the platform media library — file-manager inherits whatever storage/egress properties it has (integration boundary).

### Upgrade/rollback risk
Low schema-wise; operational risk dominated by trash cleanup irreversibility.

### Runtime verification matrix
| Claim | Status |
|---|---|
| Corpus 0.0.1 verification (security model, media limits) | ✅ — proven applicable to 0.0.2 by bytecode identity |
| Trash cleanup worker firing + default retention | ❓ |
| Index appenders (0.0.2 change) behavior | ❓ the only genuinely new runtime surface in 0.0.2 |
| Share-link password enforcement | ❓ |

### Corpus delta
**Adds**: the 0.0.1→0.0.2 diff proof (corpus analyzed 0.0.1; this settles whether re-verification is needed — it is not, except the two index appenders), trash-cleanup worker existence, recent-accesses privacy note, artifact hashes. Corrects nothing.

### Open questions
- Default trash retention period; configurability.
- Share-link expiration/revocation semantics.
- What changed inside the two index appenders (bytecode diff doesn't explain intent).

---

## 14. semi-theme

### Metadata
| | |
|---|---|
| Marketplace latest | `1.0.2` (2026-05-23 — **stale, ~7 months old**), category Utilities (miscategorized — it is a theme), free, author **Lâm Tấn Lộc** (third-party, not Young Monkeys — the only non-first-party artifact in this lane) |
| Modules | `admin-plugin` (it is an **admin** theme skin, not a web theme) |
| Artifact analyzed | `semi-theme-1.0.2.zip` — SHA256 `313e7610507d86ba…` (4,284,915 bytes — largest zip in lane, mostly static assets) |

### Artifact/mechanism inventory
- `module.properties`: `type=admin-plugin`, **`version=1.0.1`** — the zip is 1.0.2 but the inner module still declares 1.0.1 (corpus already caught this version skew; confirmed in the 1.6.3 artifact).
- 3 classes only: `AdminSettingsController` (`GET /settings`), `IndexController`, `SemiDecorator` — the mechanism is a **view decorator** that re-skins the admin panel (CSS `css/semi/index.css`, `css/semi/theme.css`, `css/recursive.css`, `js/semi/worker.js` + dashboards templates for admin/web/socket/settings screens). 29 static/template files.
- `dependencies.xml` leaks the author's local absolute path `/Users/locgorilla/Ezy/ezyplatform` — hygiene issue (minor information disclosure: developer machine username).
- menus.properties is fully commented out — no menu entries.

### Data model and migrations
None.

### Integration/trust boundaries
- **Blocked on core 1.6.x** — corpus-verified: 5 Thymeleaf 3.1.7-incompatible `th:attr="onclick=|...|"` expressions in `templates/modules/list.html` (lines 62/65/69/97/101) break rendering under restricted expression evaluation. Verified still present in this artifact: core 1.6.3 ships Thymeleaf 3.1.x and the template is unchanged → **do not activate**; activating breaks the modules list page of the admin panel.
- Theme CSS/JS injection into admin = full restyle authority including potential clickjacking-adjacent visual deception — acceptable for a theme but note third-party authorship: supply-chain trust is personal-author level, not Young Monkeys.
- ZIP entries carry a leading slash (corpus-noted) — naive extraction can write outside target dir in some tools.

### Upgrade/rollback risk
No data risk; activation failure risk as above. Project appears unmaintained (7 months stale, version skew, incompatible templates).

### Runtime verification matrix
| Claim | Status |
|---|---|
| Thymeleaf incompatibility | ✅ static-verified by corpus; artifact unchanged in 1.6.3 download |
| `/semi-theme/` 200 on old core | ✅ corpus (1.5.9-era, carried forward) |
| Anything behavioral on 1.6.3 | ❌ blocked — do not activate |

### Corpus delta
Confirms corpus exactly (leading-slash zip, version skew, 5 incompatible expressions). **Adds**: artifact hash for 1.6.3, the leaked developer absolute path in dependencies.xml, third-party authorship emphasis.

### Open questions
- None worth spending on unless upstream ships a fix — recommend treating as **do-not-install** until then.

---

## Cross-cutting synthesis

### A. The encryption-at-rest key rotation wave (new cross-plugin finding)
Core 1.6.x exposes `org.youngmonkeys.ezyplatform.admin.encryption.AdminEncryptedDataReEncryptor`/`AdminEncryptedValueReEncryptor` SPI. Plugin implementations found in this lane: ezylogin 0.4.9 (TOTP secrets), graphql 0.3.3 (webhook bearer tokens), mail-server 0.0.1 (transport credentials). **Notably absent**: ezymail 0.3.4 (provider credentials — SMTP passwords, Gmail refresh tokens, AWS keys — have no re-encryption hook visible), data-backup (S3 credentials), sites (socket access tokens for peer nodes). Either those plugins store secrets unencrypted, encrypted non-rotatably, or re-encryption coverage is incomplete — needs runtime verification of `ezy_settings` values. **Operational rule derived: before any platform encryption-key rotation, inventory which plugins store secrets and verify each one's re-encryption participation, or those secrets silently brick.**

### B. Privacy-sensitive data accumulation without retention (cross-plugin)
Multiple plugins accumulate personal data with no visible cleanup machinery: ezyaccount activity histories (URI+parameters mediumtext), ezydefence full traffic logs (IP×URI), ezymail click/read tracking per recipient, ezylogin session geolocation (0.1m-precision lat/long), file-manager recent accesses. Only file-manager (trash) and logs-monitor (log files) have cleanup workers — and those delete operational data, not personal data. Operators subject to Vietnamese personal-data rules or GDPR need their own retention jobs; the platform does not provide them.

### C. Migration risk ranking (upgrade safety)
1. **ezydefence** — PK/index rebuilds on high-volume traffic tables; backup mandatory, downtime window on big tables.
2. **ezylogin** — PK drops + dropped `refresh_token` column; irreversible.
3. **sites** — row-deleting migration (WEB/SOCKET server rows silently dropped).
4. **ezymail** — index rebuilds + unique key that fails on duplicate legacy data.
5. **graphql/mail-server/file-manager/ezyaccount** — additive-only, low risk.
No plugin in the lane ships rollback/down-migration scripts. Universal rule: database snapshot before any plugin upgrade (and per data-backup findings, that snapshot must be made externally since restore is manual).

### D. External network dependencies (egress inventory)
| Plugin | Endpoint | Purpose |
|---|---|---|
| ezydefence | `ftp.apnic.net` (HTTPS) | IP-region delegation data |
| ezymail | googleapis, graph.microsoft.com, api.mailgun.net, mandrillapp.com, email.*.amazonaws.com | mail delivery providers |
| ezylogin | accounts.google.com, graph.facebook.com, googleapis.com | SSO user info/token exchange |
| logs-monitor | operator-configured webhook | log egress |
| graphql | operator-configured webhook endpoints | event webhooks |
| sites | peer node URLs | fleet proxying |
| mail-server | arbitrary MX hosts port 25 | direct mail delivery |
A network-egress-restricted deployment breaks or degrades several of these silently — failure-open vs failure-closed mostly unverified.

### E. What artifact analysis cannot settle (lane-wide honest limits)
- Runtime authz on every endpoint (which require auth, which roles) — constant pools show routes, not interceptor chains.
- Retention defaults for the cleanup workers that do exist.
- Whether settings-stored secrets are encrypted at rest (needs live DB inspection).
- Correctness of the pure-Java SMTP/IMAP implementation under real client diversity.
