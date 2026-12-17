# s3-storage

S3-compatible object storage backend for the platform media library — public media served through unsigned object URLs, restricted media through short-lived SigV4 presigned URLs, with a local→S3 migration path.

- **Marketplace version on core 1.6.3:** `1.0.0` — runtime-verified `2026-12-16` on a disposable sandbox against **MinIO path-style** (compiled upstream `RELEASE.2024-12-18T13-15-44Z`); first appeared in the 2026-12-16 marketplace re-enumeration (67 items).
- **Full verification:** [../research/s3-storage-1.0.0-deep-verification-2026-12-16.md](../research/s3-storage-1.0.0-deep-verification-2026-12-16.md) — includes the complete production runbook (§5); redacted machine-readable matrix: [../research/s3-storage-1.0.0-evidence-2026-12-16.json](../research/s3-storage-1.0.0-evidence-2026-12-16.json).
- **Artifact:** `s3-storage-1.0.0.zip`, 283,613 bytes, SHA-256 `c4e8cf2e970536f041292f307375e8bee89265a16c7ec4fadf24a3f453a9550a`; admin-plugin + web-plugin, no plugin dependency beyond core.
- **Adoption verdict:** **conditional production candidate, not a default pin.** Functionally correct on the decisive security probes, but operationally non-turnkey — read the caveats before adopting.

## What runtime verification proved (MinIO path-style, core 1.6.3)

| Boundary | Result |
|---|---|
| Public media | anonymous web `302` → unsigned public object URL; exact bytes |
| Private/restricted media | owner-only `302` → SigV4 presigned URL (`X-Amz-Expires=60` in test); anonymous/second admin `404`; unsigned object `403`; expired presign `403` |
| Fail-closed sync | fault-injected missing visibility mapping → owner `404 media.notFound`, **not** a public redirect |
| Bucket-policy hygiene | "make public readable" scopes only `s3:GetObject` on `<bucket>/<prefix>/public/*`; broad anonymous policy detected as `PRIVATE_EXPOSED` |
| Secret custody | API exposes only `secretKeySet:true`; DB row is `PASSWORD`-type ciphertext, no plaintext fixture secret |
| Settings validation | bad endpoint/bucket/traversal prefix/expiry all `400` field errors; anonymous `401` |
| Connection test semantics | HTTP `200` even for failures — **`success:false` + reason (`accessDenied`/`bucketNotFound`/`unreachable`) is the real signal**; probe object write/delete observed and cleaned |
| Restart persistence | settings, migration progress, redirects, object keys survive core restart |

## Caveats that shape operations

1. **Restart is required around enable/disable.** Enable writes correct settings, but uploads did not use S3 until after a core restart; after disable+restart, S3-only media returns `404` as expected.
2. **Media deletion does not reclaim storage.** `DELETE /api/v1/media/{id}` is a soft `REMOVED`; objects are moved under `private/` and retained. Active private and removed media share the `private/` prefix — **never attach a blanket lifecycle-expiration rule to `private/`**.
3. **Uninstall is not a state wipe.** Settings, secret ciphertext, migration progress, media rows/mappings and remote objects all survive removal — useful for reinstall recovery, dangerous if assumed otherwise.
4. **Rollback is asymmetric.** Migration copies local→S3 and keeps local files, but files uploaded *while S3 was active* have no verified reverse migration. Plan rollback before enable.
5. **Verification scope is MinIO-only.** AWS S3, virtual-hosted style, CDN `publicBaseUrl`, large-migration interruption/resume, and least-privilege IAM minimization remain UNVERIFIED.

## Deployment runbook (summary — full version in the research doc §5)

1. **Prereqs:** dedicated bucket with public access blocked; dedicated (never root) access key; path-style for MinIO; synchronized clocks (SigV4 is time-sensitive); DB+volume backup before migration; plan two controlled core restarts.
2. **Least-privilege starting point (inferred, test in staging):** `s3:ListBucket`/`GetBucketPolicy`/`PutBucketPolicy` on the bucket; `s3:GetObject`/`PutObject`/`DeleteObject` on `<prefix>/*`. `PutBucketPolicy` is only needed for the plugin's own "make public readable" action.
3. **Install/activate** exact pinned artifact → **restart core** → verify `/s3-storage/api/v1/settings` returns JSON authenticated and `401` anonymous (not HTML).
4. **Configure** endpoint/region/bucket/keys/prefix/expiry (`presignExpirySeconds` 300–3600, not max) → verify readback shows `secretKeySet:true` and no plaintext → test connection, treating only `success:true` as success.
5. **Public policy decision:** run "make public readable" only if anonymous direct downloads are wanted; verify the policy is scoped to `<prefix>/public/*` and unsigned private objects still `403`.
6. **Enable → restart → smoke test:** public upload lands under `<prefix>/public/...` and serves exact bytes anonymously; private upload lands under `<prefix>/private/...`, owner-only presigned, `404` for others.
7. **Migration:** run at low traffic; monitor `/s3-storage/api/v1/migration/progress`; nonzero `missing`/`failed` means not done; keep local files (they are rollback).
8. **Rollback:** identify S3-active-era uploads first (they exist only in S3); reverse-copy anything needed locally *before* disabling; disable → restart → verify new uploads local; never purge DB state/bucket objects before backup + business approval.

## Open questions

- AWS/virtual-hosted-style/CDN behavior: unverified — verify before any non-MinIO production deployment.
- Large-migration interruption/resume semantics: unverified.
- Whether reverse migration for S3-era uploads exists at all: none was found or verified.
- Exact least-privilege IAM minimization: inferred starting point only.

## Release delta 1.0.2 — restart-required FIXED, manual migration trigger; most defects unfixed (2026-12-17)

`s3-storage-1.0.2.zip` SHA-256 `439324397f179978` (full hash in evidence; 294,397 bytes; 1.0.1 does not exist on the release endpoint). Full verification: [../research/s3-storage-1.0.2-deep-verification-2026-12-17.md](../research/s3-storage-1.0.2-deep-verification-2026-12-17.md); machine-readable matrix: [../research/s3-storage-1.0.2-deep-verification-2026-12-17.json](../research/s3-storage-1.0.2-deep-verification-2026-12-17.json). **Runtime-verified on disposable MinIO.**

Defect scoreboard vs the 1.0.0 findings:

| 1.0.0 defect | 1.0.2 status |
|---|---|
| enable/disable requires restart | **FIXED** — loader hot-swaps both ways without restart, BUT with a 2–15s propagation window (upload at T+2s after re-enable still local, T+15s in S3) |
| DELETE soft-delete, objects moved to shared `private/` | NOT FIXED — identical behavior; blanket lifecycle on `private/` still forbidden |
| uninstall purges nothing | NOT FIXED — settings rows, secret ciphertext, migration progress, remote objects all retained; NEW: `ezyplatform_media_up_down_loader_name` keeps dangling `s3-storage` reference after removal |
| no reverse migration | NOT FIXED — disabling makes S3-era media 404 |
| migration copies, never moves | NOT FIXED — originals stay in `/upload` |

New in 1.0.2 (positive): migration is now **manual-trigger** (`POST /migration/start`, state NOT_STARTED after enable — a required runbook step), selective/idempotent (skips media already on S3), new `GET /settings/pending` drift-detection endpoint, memoized public-read probe. No SQL migration in the artifact.

NEW HAZARD: after module removal but BEFORE restart, uploads keep writing to S3 through the dangling cached loader — orphan objects nobody manages. Safe uninstall procedure: disable → wait ≥15s → restart → verify local loader → remove. Also: exposure detection only lives in `GET /settings/public-read` — `test-connection` returns success even for a wide-open bucket, so monitoring must use the public-read endpoint.

### 1.0.0 → 1.0.2 upgrade rehearsal runbook additions

1. Still restart core after activate (avoids propagation-window ambiguity) even though hot-swap exists.
2. **New required step:** `POST /s3-storage/api/v1/migration/start`, poll `/migration/progress` to COMPLETED with `failed=0`; reconcile via `GET /settings/pending` zeros.
3. After any enable/disable, expect a 2–15s propagation window — restart or pause writes briefly.
4. Environment caveat for evidence interpretation: verification used `bitnamilegacy/minio` DEVELOPMENT image because public MinIO distribution (dl.min.io) is dead; AWS/virtual-hosted/CDN paths remain UNVERIFIED.
5. All other 1.0.0 runbook items (private/ lifecycle ban, lossy rollback, per-key reconciliation, no batch local deletes) unchanged.

[Back to the plugin index](README.md)
