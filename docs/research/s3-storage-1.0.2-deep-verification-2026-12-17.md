# Lane B — s3-storage 1.0.2 Deep Verification Report (2026-12-17)

**Status: DONE_WITH_CONCERNS**

## 1. Verdict summary

Upstream did **not** fix defects 2–5 in 1.0.2. Defect 1 (restart-required enable/disable) **is fixed** — loader hot-swaps within a seconds-scale cache window. The release instead delivers a substantially better **operations layer**: manual migration controller (start/stop/progress), selective idempotent migration, a `/settings/pending` drift endpoint, and a memoized public-read probe (`canServePublicUrl`). One **new hazard** discovered: removing the module leaves a dangling loader setting under which uploads keep writing to S3 until the next restart.

Catalog recommendation remains: **conditional production candidate**, not a default pin. Runbook draft in §6.

### Defect scoreboard (the core question)

| # | 1.0.0 defect | 1.0.2 status | Label |
|---|---|---|---|
| 1 | Enable/disable needs core restart | **FIXED (with caveat)** — hot swap both directions, propagation window 2–15s observed | VERIFIED |
| 2 | DELETE soft-deletes; object moved to `private/`; active+removed share prefix | **NOT FIXED** — identical behavior reproduced | VERIFIED |
| 3 | Uninstall leaves settings/secret/progress/mappings/objects | **NOT FIXED** — 5 settings rows + ciphertext secret + migration progress + all remote objects remain; loader setting dangles | VERIFIED |
| 4 | No reverse migration for S3-era uploads | **NOT FIXED** — disabled+restarted, S3-only media returns 404; migration is one-way | VERIFIED |
| 5 | Migration copies, keeps local files | **NOT FIXED** — original local file present in container upload dir after COMPLETED migration | VERIFIED |

## 2. Artifact identity and diff

| Item | Value |
|---|---|
| Artifact | `s3-storage-1.0.2.zip`, 294,397 bytes |
| SHA-256 | `439324397f17997874e907b8ba1b7ef343174e14c3b707a84cc1bb765df061c3` |
| 1.0.0 baseline SHA-256 | `c4e8cf2e970536f041292f307375e8bee89265a16c7ec4fadf24a3f453a9550a` |
| Chain | 1.0.0 → 1.0.2 direct (1.0.1 never existed on download endpoint) |
| SQL migrations | **None** — no scripts in artifact; all state in `ezy_settings` JSON rows |

**Class-level diff 1.0.0→1.0.2** (byte-level, javap follow-up):
- admin-plugin jar: **byte-identical** (37 classes) — all admin controller surface unchanged
- web-plugin jar: **byte-identical** (10 classes)
- sdk jar: added `S3StoragePublicReadMemo(+$Outcome)`; changed 9 classes incl. `S3ClientUtils`, `S3HttpClient`, `S3Request` (new `timeoutMillis`), `S3StorageClient` (**`removeObjectQuietly` REMOVED**), `S3StorageMediaUpDownloader`. New memoized background probe `canServePublicUrl()`.

Note: the admin jar being byte-identical means migration controller endpoints existed in 1.0.0 too — what changed is the sdk behavior beneath them (manual start now required; see §3.1).

## 3. Runtime verification — environment

- Disposable compose sandbox, core 1.6.3, admin `127.0.0.1:19090`, web `127.0.0.1:18080`. Production/LOCAL untouched.
- **Backend substitution caveat**: public MinIO distribution is dead (`dl.min.io` 410 Gone; docker.io/quay pulls unauthorized). Used `bitnamilegacy/minio:latest` = MinIO `DEVELOPMENT.2025-05-24T17-08-30Z` — NOT baseline's `RELEASE.2024-12-18T13-15-44Z`. Evidence is MinIO-only, never AWS.

### 3.1 New operational behavior in 1.0.2 (VERIFIED)

1. **Migration is now manual-trigger.** After `POST /settings/enable` → migration state `NOT_STARTED`. `POST /migration/start` required. In 1.0.0 enable auto-migrated. **Runbook must add an explicit migration step.**
2. **Migration is selective/idempotent.** Run 1: total=2, migrated=1, skipped=1 (skipped media already on S3). Run 2 (after gap-window uploads): total=8, migrated=3, skipped=5, missing=0, failed=0. Progress endpoint exposes full counters + recentErrors.
3. **`GET /settings/pending`** returns `pendingMedia/pendingObjects/failing/mediaCapped/objectsCapped` — real drift detection between DB and object storage. New operational tooling.
4. **Hot loader swap.** Enable: upload at T+2s after re-enable still local, T+15s hit S3. Disable: T+10s upload local. No restart needed either direction, but a multi-second propagation window exists after each toggle.

### 3.2 Standard matrix (VERIFIED)

| Probe | Result |
|---|---|
| Public anon web | 302 → unsigned public URL, no query string; object fetch 200 exact 73 bytes sha256 match |
| Public owner admin / unauth admin | 302 / 401 |
| Private owner admin | 302 SigV4 presigned, `X-Amz-Expires=60` |
| Private anon web / unauth / second admin | 404 / 401 / 403 (empty-role admin) |
| Unsigned private object direct | 403 |
| Presign expiry | immediate fetch 200; post-expiry (t+63s) 403 |
| Toggle public↔private | 204; object moves keys, stale opposite key absent |
| PRIVATE_EXPOSED detection | intact via `GET /settings/public-read` (`READABLE`↔`PRIVATE_EXPOSED`↔`READABLE`); wide-open policy exposure proven (anon private object fetch 200). **Caveat: `test-connection` returns success:true reason:null even under wide-open policy — detection lives only in the public-read endpoint** |
| Secret handling | PASSWORD data_type ciphertext in DB, never plaintext, never returned by API |
| Restart persistence | settings/active state/migration progress survive restart |
| Object-level fault injection | private object deleted in MinIO → owner still 302 to dead presigned URL (no sync existence check). Mapping-level injection NOT replicated — see UNVERIFIED |

### 3.3 New hazard — dangling loader after module removal (VERIFIED)

After `remove all s3-storage`:
- `ezyplatform_media_up_down_loader_name` remains `s3-storage` though the plugin is gone.
- **Before restart**: upload still wrote to S3 (object key `20261217044917805-d3043e87/...` created) and fetch redirected 302 — the platform kept using cached loader logic with no plugin installed.
- **After restart**: core gracefully fell back to local loader; upload id 11 stayed local, fetch 200 exact bytes. (Good resilience, but the pre-restart window writes objects nobody owns.)
- Residue: 5 `s3_storage_*` settings rows incl. secret ciphertext + migration progress; all remote objects retained.

## 4. UNVERIFIED items

- Mapping storage mechanism in 1.0.2: no `s3_*` tables exist, `ezy_medias.url` is NULL, not in `ezy_data_mappings` — where object keys persist is unknown; baseline's mapping-level fault injection could not be replicated.
- AWS S3, virtual-hosted style, `publicBaseUrl`/CDN path.
- Migration interruption/resume at scale; large files.
- Exact hot-swap propagation window (bounded 2–15s).
- 404-vs-403 nuance for second admin holding media permission (both fail closed).

## 5. Cleanup and residue

Done: laneb-minio container + volume removed, 9 bucket objects deleted, media rows soft-deleted, laneb-admin2 + laneb roles removed, sandbox compose stopped.
Residue (all inside stopped disposable sandbox): `s3_storage_*` settings rows intentionally preserved as defect-3 evidence; media rows are REMOVED not hard-deleted (platform behavior); fixture secret ciphertext in disposable DB volume. No lane containers/volumes remain.

## 6. RUNBOOK DRAFT — upgrade 1.0.0 → 1.0.2 (production-grade)

Prereqs: verified artifact SHA `43932439…f061c3`; bucket policy scoped to `<bucket>/<prefix>/public/*`; backup of DB `ezy_settings` + media tables + object listing.

1. **Pre-upgrade**: record current migration progress JSON and object count. If 1.0.0 migration never ran, decide now — manual migration is mandatory in 1.0.2.
2. Install 1.0.2 artifact, activate, **restart core** (still the safe path despite hot-swap — avoids propagation-window ambiguity).
3. `PUT /settings` (unchanged shape), `POST /settings/enable`.
4. **NEW REQUIRED STEP**: `POST /s3-storage/api/v1/migration/start`; poll `GET /migration/progress` until `COMPLETED`; verify `failed=0`, investigate `recentErrors` otherwise.
5. Reconcile: `GET /settings/pending` must read zeros; compare bucket object count vs expectation. Note skips are normal for media already on S3.
6. Smoke: upload public test media → expect 302 unsigned + exact bytes; private → owner-only presigned matrix; delete test media.
7. Accept defect-2 reality: decommissioned media objects accumulate under `private/`; do **not** attach blanket lifecycle rules to `private/` — it shares active private media. Budget storage growth or script per-key reconciliation.
8. Local storage growth: migration copies, never moves (defect 5). Plan manual/local cleanup of `/upload` only after verifying every migrated object exists remotely (per-key, never batch-delete).
9. **Rollback is lossy**: there is no reverse migration (defect 4). Files uploaded during S3-active era exist only in object storage; disabling makes them 404. To roll back you must script S3→local copy yourself keyed by media rows, or re-enable.
10. **Uninstall procedure** (defect 3): before removing the module, `POST /settings/disable`, wait ≥15s (hot-swap window), restart core, verify local loader active, then remove. After removal manually decide fate of `s3_storage_*` settings rows and remote objects — nothing is purged automatically. Never remove the module without the restart, or uploads keep writing to S3 in the dangling window.
11. Toggle caution: after any enable/disable, expect a 2–15s propagation window where uploads may still use the previous backend; either restart or pause writes briefly.
12. Detection limits: exposure detection only surfaces via `GET /settings/public-read` — include it in monitoring; `test-connection` alone will NOT catch a wide-open bucket.

## 7. PHỤ — data-backup 0.1.0 artifact triage (INFERRED, artifact-only)

SHA-256 `6a059728c05800c53c162ec75dce16b3237825ae82e7cb94d2081aff10fdb23e`, 210,407 bytes. Admin-plugin only, 111 classes `org.youngmonkeys.databackup`. Surface: realtime MySQL+PostgreSQL backup drivers (binlog-style streaming), platform-file journal + realtime file replication, S3 snapshot upload via its **own embedded AwsS3Client SigV4 implementation** (duplicates s3-storage), backup-client registration + long-poll pull model, scheduled deletion of backups and platform files, `AdminGrantDatabasePrivilegesRequest` (mutates DB user privileges). No SQL migrations.

Red flags: remote-client pull = data egress channel with unverified auth model; destructive scheduled deletion; DB privilege mutation; second independent S3 implementation.
**Recommendation: runtime verification REQUIRED before any adoption — do not pin blind.** No full runtime performed per instruction (no artifact-only red flag demanded it; the whole plugin IS the red flag).
