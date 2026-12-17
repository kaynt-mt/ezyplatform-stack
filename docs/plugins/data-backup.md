# data-backup

Backup infrastructure — **a realtime backup client-server system**: the platform acts as a backup client registering to a backup server, streaming database snapshots + platform-file changes, with S3 destination settings, scheduler control, and snapshot/log browsing APIs.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated, no fatal startup errors).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Realtime-backup client registration** | ✅ routes | `POST /realtime-backup/client/register` + `POST .../client/ping` + `GET .../client/status` — the platform enrolls itself as a backup client with a server and heartbeats |
| **Database snapshot streaming** | ✅ routes | `GET .../client/database/snapshots` + `GET .../snapshots/{snapshotId}/files/{fileName}` (download individual snapshot files) + `GET .../database/logs` + `.../logs/{fileName}` — snapshots are file-based artifacts the client exposes |
| Server-side snapshot trigger | ✅ routes | `POST /realtime-backup/database/snapshots` — admin-triggered snapshot creation; `GET .../database/tool-logs` — logs of the underlying dump tool |
| Database privileges management | ✅ routes | `GET/POST /realtime-backup/database/privileges` — **the plugin manages DB-level privileges** for backup accounts (mysql grant-style operations) |
| **Platform-file replication** | ✅ routes | `GET .../client/platform-files` + `.../platform-files/changes` + `.../platform-files/download` — incremental file-change tracking with change-feed; server side `POST /realtime-backup/platform-files/delete` + `GET .../platform-files/deletion-setting` |
| Multi-client fleet view | ✅ routes | `GET /realtime-backup/clients` + `DELETE .../clients/{clientId}` — the server end manages multiple registered platform clients — **one backup server can cover a fleet of EzyPlatform instances** |
| S3 destination | ✅ routes | `PUT /settings/s3` — object-storage backup destination configuration |
| Scheduler control | ✅ routes | `PUT /settings/scheduler` — backup scheduling configuration |
| Global status | ✅ routes | `GET /realtime-backup/status` — one-shot operational overview |

### What data-backup is NOT

| Gap | Status |
|---|---|
| Restore/rollback execution | ❓ no restore endpoints in the inventory — restoration is presumably manual/server-side; restore-time behavior unverified (OQ-42) |
| Encryption at rest / in transit for backups | ❓ not visible in route surface |
| The backup server/pull client itself | 🫙 external tool identified — not part of this plugin; the free marketplace CLI `ezyplatform-backup` is the pull-based counterpart. CLI surface verified at 0.0.5, live replication/PITR not yet verified here |

---

## Complete endpoint inventory — 23 admin API routes

All under `/data-backup/api/v1/`. No web-lane routes (admin-only operational surface — correct for backup infrastructure).

### Client-side (this platform as backup client) — 11

| Method+Path | Purpose |
|---|---|
| `POST /realtime-backup/client/register` | enroll this platform with a backup server |
| `POST /realtime-backup/client/ping` | heartbeat/keepalive to server |
| `GET /realtime-backup/client/status` | registration + sync state |
| `GET /realtime-backup/client/database/snapshots` | list local db snapshots |
| `GET /realtime-backup/client/database/snapshots/{snapshotId}/files/{fileName}` | download one snapshot file |
| `GET /realtime-backup/client/database/logs` · `.../logs/{fileName}` | dump-tool log access |
| `GET /realtime-backup/client/platform-files` | list replicated platform files |
| `GET /realtime-backup/client/platform-files/changes` | incremental change feed |
| `GET /realtime-backup/client/platform-files/download` | file content download |

### Server-side / admin operations — 8

| Method+Path | Purpose |
|---|---|
| `GET /realtime-backup/clients` · `DELETE .../clients/{clientId}` | fleet of registered clients |
| `GET/POST /realtime-backup/database/privileges` | DB privileges for backup access |
| `POST /realtime-backup/database/snapshots` | trigger a snapshot now |
| `GET /realtime-backup/database/tool-logs` | dump tool output |
| `POST /realtime-backup/platform-files/delete` | delete replicated files |
| `GET /realtime-backup/platform-files/deletion-setting` | deletion policy read |
| `GET /realtime-backup/status` | global operational status |

### Settings — 4

`PUT /settings/ezyplatform-backup` · `PUT /settings/platform-file-deletion` · `PUT /settings/s3` · `PUT /settings/scheduler`

---

## Entity model

**No own tables** — the schema census shows zero `data_backup*`/`realtime_backup*` tables in the sandbox. State lives in `ezy_settings` (S3/scheduler/deletion policies) plus the on-disk snapshot/log artifacts the file-oriented endpoints expose. This is consistent with the plugin's shape: an operational integration layer, not a data owner.

## Integration surfaces

- **Admin APIs:** the complete inventory above — automation-complete for fleet backup monitoring and ad-hoc snapshot triggering.
- **File transfer surface:** snapshot files + platform-file downloads stream through these APIs — meaning backups can be pulled by an external server over authenticated HTTP, no SSH/agent needed on the platform host.
- **DB privileges management:** the privilege endpoints imply the plugin can provision least-privilege backup accounts in MySQL — operationally significant (backup without handing over root).

## Composable behaviors

- Complements [logs-monitor](logs-monitor.md) (operational visibility) and [ezysupport](ezysupport.md) (host control) — together they form the platform's ops triangle: host config + log visibility + data protection.
- The client-fleet model means multi-instance operators (the `sites` plugin audience) get central backup coverage.

## Known gaps

- **⚠ VERIFIED DEFECT (test-report): automatic backup fails out-of-the-box on the standard Docker deployment** — the app container lacks the MySQL/MariaDB CLI (`mysqldump`/`mysql`), so the snapshot tool cannot execute ([test-report.md](test-report.md) data-backup row). "No fatal startup errors" is true but misleading: the failure surfaces at backup-run time, not startup. **Anyone relying on this plugin for database snapshots must install the MySQL client into the app container or use the volume-level backup procedure in [../backup-restore.md](../backup-restore.md) instead.** Restore was not tested for the same reason.
- ~~Restore execution path~~ — **resolved 2026-12-01, VERIFIED (OQ-42): NO programmatic restore exists at all.** Artifact scan of `data-backup-admin-plugin-0.0.9.jar` shows backup is strictly **one-directional** — every operation is outbound (`createDump`/`createSnapshot`/`uploadSnapshot`/`deleteOldSnapshots` shelling to `mysqldump`/`mariadb-dump`/`pg_dump`/`mysqlbinlog` → GZIP). There is no `restore`/`import`/`writeback` method and no `ProcessBuilder.redirectInput` (stdin-from-file) anywhere in the jar; the `mysql`/`psql` clients are invoked only for account-detection/GRANT, never to pipe a dump back in. Route-inventory confirms zero restore/import routes under `/data-backup/`. **Restoration is entirely a manual/external operation** — use the manual `mysqldump`/`mysql` procedure in [../backup-restore.md](../backup-restore.md). There is no server-side restore mechanism in the plugin; DR planning must not assume one exists.
- Exact wire protocol between client and `ezyplatform-backup` — partially answered by the CLI surface: the external tool pulls snapshots, change logs, platform files, and change feeds through authenticated admin APIs; the exact payload semantics remain unextracted.
- MySQL binlog continuous replication and manual point-in-time database replay were **sandbox-verified on 2026-12-05** after provisioning exact-version Oracle MySQL 8.0.46 client binaries plus `RELOAD`, `REPLICATION CLIENT`, and `REPLICATION SLAVE`: snapshot `20261205072107` restored 354 tables in scratch MySQL and bounded binlog replay recovered a probe row before its DROP. However, the full `ezyplatform-backup` CLI pull/verify/restore-files disaster-recovery loop remains unverified (OQ-102). **2026-12-06 full regression added a durability caveat:** after sandbox container recreation the realtime backup directory had no snapshot files and status again reported missing database tools, proving those client binaries/grants were ephemeral container mutations rather than repeatable image/compose infrastructure. Production or repeatable sandbox operation must bake exact-version tools and privilege provisioning into deployment automation. A deeper 2026-12-06 infra probe sharpened this: the pinned MySQL server image contains `mysql` and `mysqldump` but **not** `mysqlbinlog`, while the EzyPlatform app image has none of these tools. Therefore copying clients from the database image is insufficient; realtime backup requires deliberately packaging exact-version Oracle MySQL client/binlog tooling into the app image or mounted tools directory. Bytecode confirms the plugin shells out to `mysql`/`mysqldump`/`mysqlbinlog` (or MariaDB equivalents), writes a protected defaults file, and requires `RELOAD`, `REPLICATION CLIENT`, `REPLICATION SLAVE`. Platform-file watching still works independently while database backup is degraded.

## External pull client — ezyplatform-backup 0.0.5 (2026-12-04)

✅ CLI live-verified end-to-end for pull/verify/file PITR, with database snapshot+log pull also live-verified after repeatable tool provisioning. The free marketplace tool is a static cross-platform Go binary. Version `0.0.5` reduces server load (`--wait-seconds` default 60, `--snapshot-check-seconds` default 120) and keeps the backup format unchanged. `0.0.4` added `restore-files --time-source downloaded`, which compares the restore point against the backup machine's download time so a hacked server cannot forge older change times. Commands verified in `--help`: continuous pull, `verify`, `restore-files`, and `purge-files`; options include `--node-id` through the sites proxy, `.gitignore`-like file exclusions, `--once`, retention milestones, and database/file skip switches. Database restore is still an external/manual replay operation; the CLI does not write a database back to the server.

## Evidence log — 2026-11-30

1. Complete route extraction: 23 admin API routes, 0 web-lane routes (listed in full above).
2. Schema census: zero own tables — settings-based plugin.
3. Plugin installed + activated on sandbox core 1.6.1, no fatal startup errors in logs.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`data-backup 0.0.9` remains settings-only (no own tables) and confirms separate background loops for realtime scheduling, database snapshots, backup deletion, and backup-worker coordination. This reinforces the operational rule that retention deletion and plaintext snapshot storage are data-loss/confidentiality surfaces; S3 end-to-end upload and backup encryption at rest remain unverified. Existing runtime-verified no-restore and external-CLI findings carry forward unchanged. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#4-data-backup).



## Release delta 0.1.0 — runtime-verified: NOT production-safe without compensating controls (2026-12-17)

`data-backup-0.1.0.zip` SHA-256 `6a059728c05800c53c162ec75dce16b3237825ae82e7cb94d2081aff10fdb23e` (210,407 bytes). Runtime-verified on a disposable sandbox (core 1.6.3): admin-plugin only, 111 classes, no SQL migrations — state is file-backed JSON plus platform settings rows. Full evidence: [data-backup 0.1.0 deep verification](../research/data-backup-0.1.0-deep-verification-2026-12-17.md).

**Verdict: do not deploy as a general backup operator plugin without compensating controls.** The auth model is stronger than tokenless public pull, but the `data_backup` role is effectively a **full backup-egress + destructive operations permission**: any admin holding it can register a client, download global DB snapshots, pull broad platform files (verified: config/properties containing password/key/token-like lines), grant global MySQL replication privileges, permanently delete platform files, and enumerate/delete other admins' backup clients.

Verified findings:

1. **Client pull auth**: no bearer/wrong bearer → 401; no `data_backup` feature → 403. Client UUID is not a standalone bearer credential — same-owner admin bearer required; fake/cross-owner clientId → 403. BUT ownership does not partition data: any `data_backup` admin can register its own client and pull the same global data. Client list visible cross-admin; DELETE has no ownership validation (fixture admin deleted a superadmin-owned client, 204). Max clients cap is global.
2. **DB privilege grant**: correct DB admin credentials persist `RELOAD, REPLICATION CLIENT, REPLICATION SLAVE ON *.*` on the application's datasource user — global across all databases, survives restarts, **no revoke path in plugin** (manual `REVOKE` required). Wrong password → 400, no mutation.
3. **Realtime binlog streaming BLOCKED out-of-the-box**: plugin invokes `mysqlbinlog` but neither the stock core image nor the sibling MySQL image contains it — runtime retries/fails every ~30s indefinitely. Runbook must install version-compatible mysql client tools into the core image before enabling realtime backup. Snapshot creation itself verified working post-grant; download enforces path validation, correct 206 ranges, traversal → 404.
4. **Destructive deletion, no soft-delete anywhere**: snapshot retention (keep-number-of-versions) permanently deletes old snapshot directories; scheduled backup-directory retention permanently recursive-deletes; manual platform file deletion is permanent. Password protection exists by default but can be disabled through correct-password settings mutation. Positive: traversal/symlink delete attempts → 404, no-follow semantics verified.
5. **S3 is AWS-only**: embedded `AwsS3Client` hardcodes `https://s3.<region>.amazonaws.com` (and `.com.cn` variants), no endpoint override — MinIO/local verification impossible without DNS/TLS interception; live SigV4 behavior UNVERIFIED. Secret stored transformed/nonplaintext in DB; access key/region/bucket plaintext.
6. **Removal residue**: `remove` deletes plugin files but leaves settings rows, runtime backups/snapshots/logs, generated `client.cnf` (mode 0600, contains datasource credentials), and MySQL grants — manual cleanup required.
7. **No granular RBAC split**: read/pull, client management, DB privilege mutation, and destructive deletion all sit behind the single `data_backup` feature; only settings mutation is separately gated by `settings_management`.

Positive controls verified: no unauthenticated pull; ownership enforced on clientId use; snapshot path/file validation with exact byte ranges; symlink/traversal deletion refused; schedulers/watchers start automatically (no manual appender start needed, unlike task recurrence generator).

Runbook essentials: treat `data_backup` as secret-equivalent high-privilege role; install mysql client tools (`mysqlbinlog`/`mysqldump` version-compatible) into core image first; record pre-install MySQL grants and revoke manually on uninstall; never plan on MinIO; manual cleanup of residue after removal.

UNVERIFIED remainder: binlog event capture/positioning/resilience (blocked by missing mysqlbinlog), live S3 SigV4 signing, PostgreSQL replication path, journal retention time-shifted behavior, HA/multi-instance coordination.
[Back to the plugin index](README.md)

## Official CLI file-pull/PITR verification — 2026-12-07

The external `ezyplatform-backup 0.0.5` CLI is now live-verified for the **file half** of the DR loop on the operations-hub sandbox:

- First `--once` pull completed exit `0` and pulled **3488 platform files/versions** into a local content-addressed store (~130 MB).
- A disposable probe file was created, changed and deleted inside the sandbox platform home. Incremental pulls captured v1, v2 and deletion as journal entries while retaining old versions.
- `restore-files --time-source downloaded` restored exactly v1 before the v2 timestamp, exactly v2 before deletion, and zero files after deletion. This is real file point-in-time recovery evidence, not merely CLI-surface evidence.
- `verify` passed on the clean store (3174 objects, no corruption/missing objects). Corrupting one object in a copy made verification exit `1` and identify exactly that object.
- In that first run, database pulling remained empty because the stock app image still lacked exact-version MySQL client/binlog tooling; server status showed `database:-` and `logStreaming:false`. This confirmed the packaging gap that the repeatable provisioning below later closed.

Therefore the file half of OQ-102 is settled: pull/verify/PITR works live.

## Repeatable sandbox packaging verification — 2026-12-07

The database half is now also repeatable in the operations-hub sandbox, but only after deliberate infrastructure provisioning; it is still not out-of-the-box in the stock app image:

- Exact Oracle MySQL `8.0.46` `mysql`, `mysqldump`, and `mysqlbinlog` binaries were extracted from checksum-verified official RPMs into a host runtime directory and bind-mounted read-only at `/opt/mysql-client-tools`. Wrapper scripts under `/opt/mysql-client-tools/wrappers` set `LD_LIBRARY_PATH`; Oracle's `mysql` binary also needs a `libncurses.so.6` compatibility symlink because the pinned Ubuntu-based app image ships only the wide ncurses soname.
- The application database user was granted `RELOAD`, `REPLICATION CLIENT`, and `REPLICATION SLAVE` durably in the MySQL volume.
- Data-backup settings use `mysqlHome=/opt/mysql-client-tools/wrappers` and a durable storage folder inside the platform volume (`/app/ezyplatform/data/data-backup/realtime-storage`) rather than ephemeral container `/tmp`.
- After `docker compose up -d --force-recreate ezyplatform`, the exact tools remained available at version `8.0.46`; realtime backup immediately reported `logStreaming:true` and retained snapshot `20261207041151` across recreation. A further API-triggered snapshot `20261207041900` completed with `lastSnapshotError:null`.
- Official `ezyplatform-backup 0.0.5 --once` then pulled both snapshots and `binlog.000015` into the local store, alongside 3489 platform files. `verify` exited `0` with 3174 objects, zero corruption, and zero missing objects. The pulled snapshot `20261207041151` contains the probe row `deep-full-1796616526` in plaintext SQL, and row-decoded mysqlbinlog output independently shows the same mutation earlier in the binlog.

This means the sandbox now has a reproducible database backup path. The remaining boundary is restore/writeback: the plugin and CLI are still one-directional, so database recovery remains an external `mysql` restore plus bounded binlog replay procedure, not a platform restore button.
