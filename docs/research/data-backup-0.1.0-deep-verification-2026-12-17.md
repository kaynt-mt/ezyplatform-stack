# data-backup 0.1.0 deep artifact + disposable-runtime verification

Status: **DONE_WITH_CONCERNS** (realtime binlog streaming itself is **BLOCKED/UNVERIFIED** because the stock sandbox images provide no `mysqlbinlog`; embedded S3 network signing is **UNVERIFIED** because the client hardcodes AWS endpoints and permits no local endpoint override)

Date: 2026-12-17
Lane: C
Sandbox: disposable `ezy-data-backup-sandbox` compose project on the session VM, core image `ezyplatform-stack/core:1.6.3-1.5.8-4cd08df`
Scope compliance: disposable sandbox only; no production, repository, PR, or marketplace writes. Internet egress was limited to the marketplace download/CLI install path.

## Executive verdict

`data-backup 0.1.0` is **not production-safe as a general backup operator plugin** without compensating controls. The authentication model is stronger than a tokenless public pull endpoint, but the effective `data_backup` role is still a **full backup-egress and destructive operations permission**. It does not merely permit backup viewing: any admin holding it can register a backup client, download global database snapshots, pull broad platform files (including configuration files that can contain secrets), grant global MySQL replication privileges when given DB administrator credentials, permanently delete platform files, and enumerate/delete other admins' backup clients.

The largest production blockers are:

1. **Realtime database replication is not usable out-of-the-box in the tested MySQL sandbox**: plugin invokes `mysqlbinlog`, but neither the core image nor the sibling MySQL image contains it. The runtime enters a repeated failure loop every ~30 seconds.
2. **Hardcoded global DB privilege mutation**: the grant flow adds `RELOAD, REPLICATION CLIENT, REPLICATION SLAVE ON *.*` to the application's datasource user, persists in MySQL, and has no revoke path in the plugin.
3. **Platform-file egress boundary is too broad**: verified download of config/properties files containing key/password/token-like content through the platform-file pull model. `data_backup` therefore needs high-trust admin treatment.
4. **No granular RBAC split inside data-backup operations**: read/pull, client management, DB privilege mutation, and destructive file deletion sit behind the same `data_backup` feature; `settings_management` only guards settings mutation.
5. **S3 is not MinIO-compatible**: `AwsS3Client` hardcodes `https://s3.<region>.amazonaws.com` / China AWS host variants; no endpoint override exists. Local MinIO verification is impossible without DNS/TLS interception, and no live SigV4 request was verified.
6. **Remove/deactivate leaves sensitive runtime residue**: plugin files are removed by `remove`, but settings, realtime runtime data, snapshots/logs, and the generated DB `client.cnf` containing datasource credentials remain unless manually deleted.

Positive verified controls:

- No unauthenticated backup pull: no bearer token yields 401; wrong bearer token yields 401; a valid bearer with no `data_backup` feature yields 403.
- Client IDs are UUIDs but are **not standalone bearer credentials**: valid admin bearer authentication and same-owner clientId matching are enforced for pull endpoints. Cross-owner clientId use returns 403.
- Snapshot download enforces path/file validation and supports correct byte ranges; traversal attempts return 404.
- Manual platform deletion refuses symlinks/path escape and can require re-entry of the admin password.
- Settings and S3 secret are not plaintext in DB: secret is transformed/encrypted (64 chars in fixture), while access key/region remain plaintext object settings.

## Artifact identity and inventory

### VERIFIED artifact

- Zip: `data-backup-0.1.0.zip`
- Size: 210,407 bytes
- SHA-256: `6a059728c05800c53c162ec75dce16b3237825ae82e7cb94d2081aff10fdb23e`
- Admin plugin jar: `data-backup-admin-plugin-0.1.0.jar`, SHA-256 `1cfa1a04d8d37d7c0c06ae9c922fef49a5386f02c24df03fb965aead651d4a9c`
- Module type/version/package: `type=admin-plugin`, `version=0.1.0`, `package=org.youngmonkeys.databackup`
- Archive file count: 18 entries; significant files are `menus.properties`, `module.properties`, `dependencies.xml`, one jar, two message bundles, `backup-clients.html`, `settings.html`
- Class count under `org.youngmonkeys.databackup`: 111
- **No SQL migration resources or data-backup tables found** in artifact/runtime. State is file-backed JSON plus platform settings rows.

### Runtime install behavior — VERIFIED

- Installation through official CLI downloaded dependencies and jar into `/app/ezyplatform/admin/plugins/data-backup`.
- Activation required core restart before routes mounted.
- Mounted base observed in practice: `/data-backup/...`.
- `plugins.txt` active flag controls exposure; deactivate stops routes after restart. `remove admin-plugin data-backup` removes plugin files and registry entry.

## Authentication and authorization model

### Backup-client registration/pull — VERIFIED

Controller annotations:

- `AdminApiRealtimeBackupClientController`: `@Authenticated`, `@EzyFeature("data_backup")`, `@Controller("/data-backup/api/v1/realtime-backup/client")`
- `AdminApiRealtimeBackupController`: `@Authenticated`, `@EzyFeature("data_backup")`, `@Controller("/api/v1")`

Registration bytecode creates only a UUID client id and stores adminId, trimmed name, registered IP/user-agent/timestamp. There is no independent client token/secret.

Runtime matrix highlights:

| Probe | Result | Interpretation |
|---|---:|---|
| realtime disabled registration/status | 400 `{"realtimeBackup":"disabled"}` | feature state enforced |
| no bearer token | 401 | not public/tokenless |
| wrong bearer token | 401 | platform auth enforced |
| bearer without `data_backup` | 403 `{"permission":"denied"}` | exact feature gate |
| registered clientId + valid same-owner bearer | 200/valid pull | intended path |
| fabricated clientId + valid bearer | 403 `{"clientId":"invalid"}` | unknown/foreign client rejected |
| other admin's valid clientId + valid bearer | 403 `{"clientId":"invalid"}` | owner matching enforced |
| same-owner registered client snapshot download | 200/range 206 | pull succeeds |
| data-backup admin registering its own client then pulling global snapshot | verified | role is global backup-egress capability |

Important distinction: ownership prevents stealing another registered client's UUID identity, but it **does not partition backup data by owner**. Any admin with `data_backup` can register a fresh client and pull the same global snapshots/platform backup data.

### Client listing/management — VERIFIED concern

- `GET /data-backup/api/v1/realtime-backup/clients` returns all clients to any `data_backup` admin, including other admins' client ids, admin ids/usernames, registered user-agent/IP fields, timestamps, online state.
- A fixture `data_backup` admin deleted the superadmin-owned client successfully: 204; subsequent owner use of that clientId returned 403 invalid.
- There is no ownership validation on delete in bytecode (`realtimeBackupClientsClientIdDelete` calls `deleteClient(clientId)` directly).
- Global max client cap verified: with `maxRealtimeBackupClients=5`, the sixth registration returned 400 `{"maxRealtimeBackupClients":"exceeded"}`. Cap is global, not per admin.
- All fixture clients were deleted afterward; list became `[]`.

### Settings RBAC — VERIFIED

- `settings_management` is separate. Fixture admin with only `data_backup` received 403 on scheduler settings PUT and S3 settings PUT.
- Fixture admin with no data-backup feature received 403 on data-backup routes.
- Superadmin could mutate settings.

## Database privilege grant flow

### Artifact behavior — VERIFIED

`MYSQL_REALTIME_BACKUP_PRIVILEGES = [RELOAD, REPLICATION CLIENT, REPLICATION SLAVE]`.

For MySQL the plugin builds:

```sql
GRANT RELOAD,REPLICATION CLIENT,REPLICATION SLAVE ON *.* TO '<datasource-user>'@'<host>';
```

It uses the supplied admin DB username/password to run the mysql client through a temporary `admin-client.cnf`; bytecode removes that temporary file afterward. PostgreSQL uses `ALTER ROLE <datasourceUsername> WITH REPLICATION;`.

No `REVOKE` string or revoke endpoint exists anywhere in the artifact.

### Runtime matrix — VERIFIED

| Probe | Result |
|---|---|
| wrong DB admin password | 400 with mysql-client error; no grant mutation |
| correct sandbox DB root credentials | 204 |
| target mutated | application datasource user `ezyplatform`@`%` |
| resulting grants | persisted `GRANT RELOAD, REPLICATION CLIENT, REPLICATION SLAVE ON *.* TO 'ezyplatform'@'%'` |
| post-grant manual snapshot | succeeded where pre-grant mysqldump failed on missing `RELOAD`/`FLUSH_TABLES` |
| revoke endpoint/path | none found artifact/runtime |
| cleanup | manual `REVOKE` returned user to `USAGE` plus database-scoped `ALL PRIVILEGES` |

Security implications:

- The mutation is **global across all databases** (`ON *.*`), not database-scoped.
- `REPLICATION SLAVE` is powerful because it permits replication/binlog streaming.
- Persistence survives application restart because it lives in MySQL grants.
- The plugin's own generated `/data-backup-runtime/realtime/database/client.cnf` is mode 0600 but stores datasource connection details and persists after plugin removal unless manually deleted.

## Realtime database backup / binlog streaming

### Snapshot creation — VERIFIED

- Before grant, mysqldump failed: `Access denied; you need ... RELOAD or FLUSH_TABLES`.
- After grant, manual snapshot `20261217051048` was created; later snapshot `20261217051920` also created successfully.
- Snapshot download endpoint supplied exact gzip bytes and correct 206 range responses. Invalid paths/traversal returned 404.

### Snapshot retention deletion — VERIFIED destructive

With `keepNumberOfVersions=1`, after creating a second snapshot the first snapshot directory disappeared; only newest snapshot remained. This is permanent filesystem deletion, no soft-delete/trash path.

### Binlog streaming — BLOCKED/UNVERIFIED

- Stock core image initially had no `mysql`, `mysqldump`, or `mysqlbinlog`.
- `mysql`/`mysqldump` were copied from the sibling MySQL container for verification; missing shared libraries were copied as a sandbox-only workaround.
- No `mysqlbinlog` existed in either stock core or MySQL image.
- Runtime repeatedly logged: `start log streaming failed: Cannot run program "/opt/disposable-mysql-tools/mysqlbinlog": error=2, No such file or directory`.
- Retry loop recurred about every 30 seconds and continued indefinitely.
- Therefore binlog event capture, log positioning correctness, log-file pull semantics, and replication resilience are **UNVERIFIED**.

Operational consequence: a production runbook must install a mysql/mariadb client package containing a version-compatible `mysqlbinlog` into the core container/image before enabling realtime backup.

## Platform file replication and pull model

### VERIFIED behavior

- When realtime backup is enabled, the plugin starts platform-file watch/journal/flush processing automatically; no separate manual appender start was observed.
- Platform file changes were journaled and long-poll returned immediately when a file changed. Idle long-poll waited rather than instantly returning.
- Pull endpoints enforce bearer + `data_backup` + same-owner registered clientId.
- File replication can expose broad platform files. Verified fixture probes included config/properties files containing password/key/token-like lines. Raw file contents were not retained in the final evidence bundle; counts/results are in the matrix.

### Security consequence — VERIFIED

`data_backup` must be treated as a secret-equivalent permission. Even though client UUIDs are not standalone credentials, possession of the role allows global data egress through registered clients.

## Platform file deletion

### Manual deletion — VERIFIED

- Default setting `platformFileDeletionPasswordRequired=true` was enforced: wrong/absent password blocked deletion.
- Correct current admin password enabled changing the setting and deleting files.
- Valid regular file under configured folder (`upload`) was deleted permanently. No soft-delete/trash/recovery mechanism was observed.
- Path traversal attempts and nonexistent paths returned 404.
- Symlink deletion returned 404 and neither symlink nor target was deleted; artifact uses no-follow semantics and requires regular file.
- After disabling password requirement through correct-password settings flow, deletion no longer required a password.
- Deletion is within configured deletable folders only; default `[upload]`.

### Scheduled backup-directory deletion — VERIFIED destructive

- Fixture directories `backup/2020-01-01T00-00-00` through `2020-01-04T00-00-00` were created.
- With keep-newest-two semantics, the scheduler deleted the two oldest timestamped directories and retained the newest two.
- A nonmatching `backup/fixture-not-matching` directory was retained.
- Deletion is permanent recursive filesystem deletion.
- Scheduler started without manual intervention; first execution occurs shortly after startup and then daily.

### Platform-file journal retention — INFERRED artifact-verified / runtime-not-isolated

Artifact logic deletes older journal segment files based on modified time and `keepEzyPlatformFileChangesInDays`, preserving the latest segment. This was not isolated into a time-shifted runtime experiment. It deletes backup journal files, not original platform files.

## S3 settings and embedded SigV4 client

### Settings storage — VERIFIED runtime + artifact

Validation: blank `s3Region`, `s3AccessKey`, `s3SecretKey`, or `backupSqlS3BucketName` each produces 400 field `required`. `settings_management` is required to save S3 settings; `data_backup` alone got 403.

Fixture valid save returned 204. DB inspection found:

- `data_backup_aws_s3`: JSON object containing plaintext region/accessKey; access key is plaintext.
- `data_backup_aws_s3_secret_key`: 64-character transformed value; did not contain fixture plaintext secret or access key.
- `data_backup_sql_aws_s3_bucket_name`: plaintext bucket name.
- UI masks secret as `********`; controller bytecode preserves old secret if submitted value is all asterisks.

### Embedded `AwsS3Client` — VERIFIED artifact / UNVERIFIED live network

Artifact bytecode establishes:

- host `s3.<region>.amazonaws.com`, or `.amazonaws.com.cn` for `cn-` region
- virtual-hosted style for normal bucket names; path-style if bucket contains a dot
- always HTTPS
- no custom endpoint override
- signed headers `host;x-amz-content-sha256;x-amz-date` plus optional `x-amz-security-token`
- payload SHA-256 and HmacSHA256 signing chain
- non-multipart PUT, connect timeout 15s, read timeout 300s, buffer 65536

No live S3/MinIO test was possible within constraints: the coordinator allowed local MinIO, but this plugin offers no endpoint override and always targets AWS HTTPS hosts; testing it against local MinIO would require DNS/TLS interception rather than a supported configuration. No internet egress to AWS was permitted. Therefore actual signature acceptance/checksum behavior/credential handling against a live S3-compatible endpoint remains **UNVERIFIED**.

## Runtime background state, persistence, and residue

### VERIFIED

- No data-backup SQL tables/migrations were created; `SHOW TABLES` found no plugin-owned tables.
- Main settings file: `/app/ezyplatform/data/data-backup/realtime-backup.json`.
- Clients file: `/app/ezyplatform/data/data-backup/realtime-backup-clients.json`.
- Runtime storage: `/app/ezyplatform/data/data-backup-runtime`.
- Runtime generated DB client config: `/app/ezyplatform/data/data-backup-runtime/realtime/database/client.cnf`, mode 0600.
- Settings survived restart.
- Platform watcher/journal and realtime schedulers start automatically when realtime is enabled; no manual appender/task start was needed.
- Missing `mysqlbinlog` causes a repeated background retry/error loop approximately every 30 seconds.

### Deactivation/removal residue — VERIFIED

- `deactivate admin-plugin data-backup` sets active false and routes stop after restart, but plugin files and all data remain.
- `remove admin-plugin data-backup` removes plugin directory and registry entry, but does **not** remove:
  - `/app/ezyplatform/data/data-backup/realtime-backup.json`
  - `/app/ezyplatform/data/data-backup/realtime-backup-clients.json`
  - `/app/ezyplatform/data/data-backup-runtime/`
  - snapshots/journal/logs
  - generated DB `client.cnf` with datasource credentials
  - MySQL grants already granted
- Manual cleanup removed those sandbox residues and revoked fixture grants. Verified post-cleanup counts: fixture users 0, fixture roles 0, data_backup feature rows 0, data_backup settings rows 0; grants returned to pre-test baseline.

## Probe matrix summary

### Auth/client probes — VERIFIED

```text
disabled registration/status -> 400 realtimeBackup disabled
no bearer -> 401
wrong bearer -> 401
no data_backup feature -> 403 permission denied
valid owner bearer + valid own client -> pull allowed
valid bearer + fake clientId -> 403 clientId invalid
valid bearer + other-owner clientId -> 403 clientId invalid
client list -> all clients visible cross-admin for data_backup role
cross-admin client delete -> 204, then owner client use -> 403 clientId invalid
sixth global client registration at max=5 -> 400 maxRealtimeBackupClients exceeded
```

### Snapshot/download probes — VERIFIED

```text
manual snapshot after grants -> success
snapshot listing -> visible to authorized backup client pull
snapshot download full -> 200 exact gzip bytes
snapshot download Range bytes=0-63 -> 206 exact 64-byte prefix
traversal/invalid snapshot path -> 404
unauthenticated/no-feature -> 401/403 respectively
```

### File pull/deletion probes — VERIFIED

```text
platform file changes long-poll idle -> waits
platform file change -> long-poll wakes with change metadata
broad config/properties download -> allowed to data_backup client
manual regular-file delete correct password -> 204, file gone
wrong password/delete validation -> 400/validation failure
traversal/symlink/nonexistent delete -> 404; symlink and target remained
password requirement can be disabled only after correct-password settings mutation
scheduled backup retention -> old timestamped fixtures permanently deleted
```

### S3 probes — VERIFIED/UNVERIFIED

```text
blank save -> 400 required field map
data_backup-only save -> 403 permission denied
settings_management valid fixture save -> 204
secret DB storage -> transformed/nonplaintext
live SigV4/S3/MinIO -> UNVERIFIED (hardcoded AWS HTTPS endpoint, no local endpoint override)
```

## RUNBOOK DRAFT — production-grade deployment/upgrade

### 1. Preconditions

1. Treat `data_backup` as a high-privilege/security-sensitive role. Do not assign it to ordinary backup viewers.
2. Ensure the deployment image for EzyPlatform core includes `mysql`/`mysqldump` and a version-compatible `mysqlbinlog` for MySQL realtime backup. Verify with:
   - `mysqlbinlog --version`
   - `mysqldump --version`
3. Confirm filesystem backup storage is mounted on durable, access-controlled storage. The plugin writes under the configured storage folder and platform `backup/` tree.
4. Decide whether S3 is truly AWS-only. Do not plan on MinIO unless upstream adds endpoint configuration.
5. Record pre-install MySQL grants for the application datasource user.

### 2. Install/activate

1. Download exact artifact and verify SHA-256 `6a059728c05800c53c162ec75dce16b3237825ae82e7cb94d2081aff10fdb23e`.
2. Install through official CLI: `install data-backup` / version-pinned marketplace flow as appropriate.
3. Activate `admin-plugin data-backup` and restart admin/core.
4. Verify `/data-backup` menu/routes exist only after restart.
5. Confirm no DB migration expectation: plugin state is file-backed settings/runtime data, not schema migrations.

### 3. Configure RBAC

1. Create a dedicated backup-admin role only for trusted operators.
2. Grant exact `data_backup` feature rows required by the platform role system.
3. Keep `settings_management` separate; grant it only to backup administrators allowed to change schedules/deletion/S3 settings.
4. Remember: `data_backup` itself already permits client registration/pull, DB privilege endpoint access, platform file deletion, and client deletion. There is no safe read-only subset in 0.1.0.

### 4. Configure realtime backup

1. Set storage folder on isolated persistent storage.
2. Enable realtime backup only after database client tools exist in the core image.
3. Configure max client count, offline seconds, keep versions, and file-change retention explicitly.
4. Register only managed backup clients; treat client inventory as global and mutually deletable by any data-backup admin.
5. Monitor logs for repeated `mysqlbinlog`/mysqldump errors; missing tools otherwise create endless retry noise.

### 5. Database privileges

1. Prefer granting least-privilege replication permissions manually under change control rather than letting plugin mutate grants ad hoc.
2. If using plugin flow, understand it grants `RELOAD, REPLICATION CLIENT, REPLICATION SLAVE ON *.*` to the application datasource user and persists in MySQL.
3. Capture pre/post `SHOW GRANTS`.
4. There is no plugin revoke path. Rollback requires manual SQL, e.g. `REVOKE RELOAD, REPLICATION CLIENT, REPLICATION SLAVE ON *.* FROM '<app-user>'@'<host>';` adjusted to the actual user/host.
5. Rotate/inspect the generated runtime `client.cnf` if credentials or DB topology change.

### 6. File replication and deletion controls

1. Assume platform file backup can include secret-bearing configuration. Restrict storage filesystem permissions and network access accordingly.
2. Populate excluded platform-file patterns deliberately; do not rely on defaults to protect secrets.
3. Keep `platformFileDeletionPasswordRequired=true` unless a documented operational reason exists.
4. Limit `deletablePlatformFileFolders` as narrowly as possible. Default is `upload`, but even that is destructive permanent deletion.
5. Test restore/delete behavior on fixture files before production enablement.

### 7. Scheduled deletion/retention

1. Understand all retention deletion is destructive:
   - timestamped platform backup directories beyond keep count are recursively deleted
   - realtime DB snapshots beyond keep count are recursively deleted
   - old platform-file journal segments are deleted according to retention
2. Set retention counts conservatively before first scheduler run.
3. Do not store unrelated files inside timestamp-format backup directories.
4. Maintain independent off-box backups; plugin retention is not a backup-policy guarantee.

### 8. S3

1. Production use is AWS-only unless upstream adds endpoint configuration.
2. Store access key/secret as dedicated least-privilege AWS credentials.
3. Secret is nonplaintext in platform DB in tested fixture, but access key and bucket are plaintext.
4. Network SigV4 behavior is unverified by this report; perform a controlled AWS test before relying on upload.
5. Do not claim MinIO compatibility for 0.1.0.

### 9. Rollback/removal

1. Deactivation only hides/stops plugin behavior; it does not clean data or revoke grants.
2. `remove admin-plugin data-backup` removes plugin files but leaves all runtime state and MySQL mutations.
3. Rollback procedure must manually:
   - deactivate/remove plugin
   - revoke replication/reload grants
   - remove or archive `/data/data-backup`
   - remove or archive `/data/data-backup-runtime`, especially generated `client.cnf`
   - remove plugin-created settings rows if desired
   - remove fixture/backup data according to retention policy
4. Verify rollback with `SHOW GRANTS`, filesystem listing, settings table query, and absence of routes after restart.

## Outstanding / unverified items

1. Real binlog streaming correctness, event journaling, log-position resume, and binlog pull contents: **BLOCKED/UNVERIFIED** because no `mysqlbinlog` exists in stock sandbox images.
2. Live AWS SigV4 request acceptance/checksum behavior: **UNVERIFIED**, no endpoint override and no AWS egress allowed.
3. PostgreSQL replication flow: **UNVERIFIED**; sandbox was MySQL-only.
4. Exact behavior when multiple admins concurrently mutate/delete clients: partially inferred, not stress-tested.
5. Time-shifted platform journal retention deletion: artifact-verified logic, not runtime-isolated.
6. Interoperability with production reverse proxies/IP forwarding for `registeredIp`: observed `unknown` in sandbox; production behavior unverified.

## Evidence bundle notes

The raw evidence bundle is redacted for bearer tokens, admin passwords, fixture secrets, and sensitive config/file contents. Client UUIDs visible in evidence were disposable fixture registrations and were deleted before cleanup. Matrix text files retain status codes and short response bodies needed for verification.
