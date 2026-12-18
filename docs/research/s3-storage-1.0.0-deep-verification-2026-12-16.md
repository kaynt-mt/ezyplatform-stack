# s3-storage 1.0.0 — deep runtime verification and trial deployment

**Status:** `DONE_WITH_CONCERNS`
**Date:** 2026-12-16
**Scope requested by coordinator:** disposable deployment, real media upload/download, runtime verification matrix, cleanup, and production runbook draft.

## 1. Verdict

`s3-storage 1.0.0` is **functionally deployable with MinIO path-style access**, and its core security boundary behaved correctly in the decisive probes:

- public media redirects to an unsigned public object URL;
- restricted media is owner-only in the tested admin matrix and redirects only for the owner to a short-lived SigV4 presigned URL;
- unsigned private objects are not readable;
- presigned URLs expire;
- a synchronization failure for restricted media fails closed with `404` rather than exposing a public object;
- broad anonymous bucket policy is detected as `PRIVATE_EXPOSED`;
- the secret key is not returned by the API and was not stored as plaintext in the fixture database.

It is **not turnkey production-grade without operational controls**. The main concerns are:

1. **Restart is operationally required around enable/disable.** In a reinstall/reactivation sequence, `enable` wrote the correct settings but new uploads did not use S3 until after a core restart. After `disable`, the decisive restarted test made existing S3-only media return `404` as expected.
2. **Normal media deletion does not reclaim S3 storage.** `DELETE /api/v1/media/{id}` returned `204` but only marked rows `REMOVED`; objects were moved under `private/` and retained. Active private media and removed media share `private/`, so a blanket lifecycle rule there is unsafe.
3. **Uninstall is not a state wipe.** Plugin removal leaves settings, encrypted secret ciphertext, migration progress, media rows/mappings, and remote objects.
4. **Rollback is asymmetric.** Migration copies local files to S3 and keeps local files, but files uploaded while S3 was active have no automatic reverse migration back to local disk.
5. Runtime proof is **MinIO-only**. AWS S3, virtual-hosted style, custom CDN `publicBaseUrl`, large migration interruption/resume, and least-privilege IAM minimization remain unverified.

Recommendation: **catalog as a conditional production candidate**, not an automatic default pin. Use the runbook below, require a restore/rollback rehearsal, and keep the open verification gaps explicit.

---

## 2. Environment and artifact identity

| Item | Result |
|---|---|
| Plugin artifact | `s3-storage-1.0.0.zip` |
| SHA-256 | `c4e8cf2e970536f041292f307375e8bee89265a16c7ec4fadf24a3f453a9550a` |
| Size | 283,613 bytes |
| Core | EzyPlatform `1.6.3` |
| Modules | `admin-plugin` + `web-plugin`, both version `1.0.0` |
| Dependency closure | No plugin dependency beyond core found in artifact/install evidence |
| Backend | MinIO `RELEASE.2024-12-18T13-15-44Z`, path-style |
| Bucket | disposable fixture bucket |
| Runtime isolation | separate disposable compose project; production/LOCAL stack untouched |

Important environment caveat: public MinIO image/binary distribution endpoints were unavailable from this VM, so MinIO was compiled from the exact upstream source tag and packaged in a local disposable image. This does not affect EzyPlatform plugin evidence, but backend compatibility is **MinIO-only**, not AWS proof.

The sandbox was fully torn down afterward. Evidence copies of the compose file and probe outputs are included in the raw evidence bundle.

---

## 3. Runtime verification matrix

| # | Area | Status | Decisive runtime result |
|---|---|---|---|
| 1 | Install/activate | VERIFIED | admin/web plugin 1.0.0 active; `/s3-storage/api/v1/settings` mounted |
| 2 | Settings API auth | VERIFIED | anonymous `401 {"token":"invalid"}` |
| 3 | Settings validation | VERIFIED | endpoint path, bad bucket, traversal prefix, expiry out of range all `400` field errors |
| 4 | Correct connection test | VERIFIED | HTTP `200`, `{"success":true}` |
| 5 | Wrong secret | VERIFIED | HTTP `200`, `success=false`, `reason=accessDenied`, `detail=AccessDenied` |
| 6 | Missing bucket | VERIFIED | HTTP `200`, `success=false`, `reason=bucketNotFound` |
| 7 | Endpoint down | VERIFIED | HTTP `200`, `success=false`, `reason=unreachable`, `detail=ConnectException` |
| 8 | Probe write/delete | VERIFIED | probe object version + delete marker observed; no live probe object remained |
| 9 | Secret API non-exposure | VERIFIED | response contains `secretKeySet:true`, never `secretKey` |
| 10 | Secret DB storage | VERIFIED | `s3_storage_secret_key` row is `PASSWORD`, length 88, does not contain plaintext fixture secret |
| 11 | Make public readable | VERIFIED | bucket policy gained only `s3:GetObject` on `<bucket>/<prefix>/public/*` |
| 12 | Bucket-wide exposure detection | VERIFIED | broad anonymous bucket policy produced `PRIVATE_EXPOSED`; restoring scoped policy produced `READABLE` |
| 13 | Enable/migration | VERIFIED | one pre-enable local media migrated `1/1`, state `COMPLETED` |
| 14 | Public media flow | VERIFIED | anonymous web `302` to unsigned public URL; direct fetch `200` exact bytes |
| 15 | Private media flow | VERIFIED | owner `302` to SigV4 URL; anonymous web/second admin `404`; unsigned object `403` |
| 16 | Presign expiry | VERIFIED | `X-Amz-Expires=60`; immediate fetch `200`, post-expiry fetch `403` |
| 17 | Fail-closed restricted sync | VERIFIED | fault-injected missing public-key mapping produced owner `404 media.notFound`, not a redirect |
| 18 | Public/private toggle | VERIFIED | object moved public→private→public with new keys; stale opposite key absent |
| 19 | Key edge cases | VERIFIED_WITH_LIMITS | traversal/unicode/long original filenames accepted as metadata but object keys remained generated ASCII hashes |
| 20 | Restart persistence | VERIFIED | settings, migration progress, redirects, object keys survived core restart |
| 21 | Media deletion lifecycle | VERIFIED | API delete is soft `REMOVED`; objects retained and moved to `private/`, not deleted |
| 22 | Disable behavior | VERIFIED | new uploads go local; decisive post-restart behavior makes S3-only existing media `404` |
| 23 | Deactivation/uninstall | VERIFIED | module route becomes HTML shell `200 text/html`; settings/secret ciphertext/state remain in DB |
| 24 | Cleanup | VERIFIED | disposable containers/volumes/image/source/sandbox copy removed; no lane containers/volumes remained |

---

## 4. Detailed evidence and behavior

### 4.1 Settings and validation

Anonymous settings probe:

```http
GET /s3-storage/api/v1/settings
401
{"token":"invalid"}
```

Initial authenticated response showed empty/inactive settings, `secretKeySet:false`, `pathStyle:true`, `presignExpirySeconds:3600`.

Runtime validation results:

| Input mutation | Status | Body |
|---|---:|---|
| endpoint with path | 400 | `{"endpoint":"invalidEndpoint"}` |
| uppercase bucket | 400 | `{"bucket":"invalidBucketName"}` |
| prefix `../escape` | 400 | `{"prefix":"invalidPrefix"}` |
| expiry `59` | 400 | `{"presignExpirySeconds":"outOfRange"}` |
| expiry `604801` | 400 | `{"presignExpirySeconds":"outOfRange"}` |

The accepted fixture settings used endpoint `http://host.docker.internal:9000`, bucket `ezy-s3-fixture`, prefix `fixture`, path-style `true`, expiry `60` for the expiry probe.

### 4.2 Connection and readability probes

Connection-test failures are **not HTTP exceptions**. All returned HTTP `200` with a result object; automation must inspect `success` and `reason`.

| Scenario | Exact result |
|---|---|
| Correct | `{"success":true,"reason":null,"detail":null}` |
| Wrong secret | `{"success":false,"reason":"accessDenied","detail":"AccessDenied"}` |
| Missing bucket | `{"success":false,"reason":"bucketNotFound","detail":null}` |
| Endpoint down | `{"success":false,"reason":"unreachable","detail":"ConnectException"}` |

To make probe behavior externally visible, bucket versioning was temporarily enabled in the fixture. The successful connection test left this pattern in version history:

```text
fixture/.s3-storage-probe-<uuid>.txt  version       size 66
fixture/.s3-storage-probe-<uuid>.txt  deleteMarker
```

No probe object remained in the live object listing. Public/private readability checks similarly wrote and deleted small probe objects under `fixture/public/` and `fixture/private/`.

Operational note: with versioning enabled, probe write/delete leaves versions and delete markers even though live objects disappear. This is normal S3 semantics, but it means versioned buckets accumulate small probe versions over time.

### 4.3 Secret handling

API after save:

```json
{
  "endpoint": "http://host.docker.internal:9000",
  "bucket": "ezy-s3-fixture",
  "accessKey": "s3fixture",
  "secretKeySet": true,
  "pathStyle": true,
  "prefix": "fixture",
  "presignExpirySeconds": 60,
  "complete": true,
  "active": false
}
```

There is no `secretKey` value in the response.

Database shape:

| Row | Observed shape |
|---|---|
| `s3_storage_secret_key` | `data_type=PASSWORD`, stored length 88, did not contain plaintext fixture secret |
| `s3_storage_settings` | `data_type=JSON`, length 206, did not contain plaintext fixture secret, no `secretKey` field |

This verifies non-plaintext/encrypted-at-rest behavior and API non-exposure. It does **not** verify the encryption algorithm, key custody, or rotation procedure.

### 4.4 “Make public readable”

Initial:

```json
{"status":"NOT_READABLE","publicPrefix":"ezy-s3-fixture/fixture/public/"}
```

After `POST /s3-storage/api/v1/settings/public-read`:

```json
{"status":"READABLE","publicPrefix":"ezy-s3-fixture/fixture/public/"}
```

MinIO bucket policy after mutation:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "S3StoragePublicRead",
      "Effect": "Allow",
      "Principal": {"AWS": ["*"]},
      "Action": ["s3:GetObject"],
      "Resource": ["arn:aws:s3:::ezy-s3-fixture/fixture/public/*"]
    }
  ]
}
```

The mutation is scoped to the public prefix only. It is a bucket-policy mutation, not an object ACL operation.

When the fixture policy was temporarily broadened to anonymous read over the entire bucket, the plugin reported:

```json
{"status":"PRIVATE_EXPOSED","publicPrefix":"ezy-s3-fixture/fixture/public/"}
```

After restoring the scoped policy, the status returned to `READABLE`.

### 4.5 Enable and migration

`POST /s3-storage/api/v1/settings/enable` returned `active:true`. Database settings showed:

```text
ezyplatform_media_up_down_loader_name    s3-storage
s3_storage_previous_media_up_down_loader_name    <empty>
```

A public image uploaded before enable was migrated:

```json
{
  "state": "COMPLETED",
  "running": false,
  "interrupted": false,
  "total": 1,
  "processed": 1,
  "migrated": 1,
  "skipped": 0,
  "missing": 0,
  "failed": 0
}
```

Resulting object shape:

```text
fixture/public/images/<version>/<generated-sha256-like-name>.png
```

The pre-migration local file still existed in the runtime upload directory afterward. Migration **copies** local files; it does not delete local copies.

Only a one-file successful migration was tested. Large migration interruption/resume and failure retry remain unverified.

### 4.6 Public media flow

Upload response generated a fixed-length hash-like media name, not the original filename.

Anonymous web request:

```http
GET /api/v1/media/<public-name>
302 Found
Location: http://host.docker.internal:9000/ezy-s3-fixture/fixture/public/images/<version>/<name>.png
Cache-Control: public, no-cache
```

The redirect target had **no query string**. Fetching it anonymously returned:

```text
200, 73 bytes, SHA-256 equal to uploaded fixture bytes
```

The object response itself carried:

```text
Cache-Control: public, max-age=31536000, immutable
```

Admin lane results for the same public media:

| Caller | Result |
|---|---|
| unauthenticated | `401 {"token":"invalid"}` |
| owner admin | `302` same public URL |
| second ordinary admin | `404 {"media":"notFound"}` |

The second-admin result is important for operators: the admin media endpoint is not a general cross-admin read endpoint in this matrix. Public consumption belongs on the web lane.

### 4.7 Private/restricted media flow

Private object key shape:

```text
fixture/private/images/<version>/<generated-name>.png
```

Access matrix:

| Caller/lane | Result |
|---|---|
| anonymous web | `404 {"media":"notFound"}` |
| unauthenticated admin | `401 {"token":"invalid"}` |
| owner admin | `302` to presigned URL |
| second ordinary admin | `404 {"media":"notFound"}` |

Owner redirect:

```http
302 Found
Cache-Control: private, no-store
Location: http://host.docker.internal:9000/ezy-s3-fixture/fixture/private/images/<version>/<name>.png?...
```

Presigned query keys:

```text
X-Amz-Algorithm
X-Amz-Credential
X-Amz-Date
X-Amz-Expires=60
X-Amz-Signature
X-Amz-SignedHeaders
```

Direct object tests:

| URL | Result |
|---|---|
| presigned URL immediately | `200`, exact 73 bytes |
| same object without signature | `403` |
| same presigned URL after expiry wait | `403` |

The private object response carried:

```text
Cache-Control: private, max-age=0, no-store
```

Only admin-owner restricted media was tested. End-user ownership and payment/owner-only combinations remain untested.

### 4.8 Visibility synchronization

Toggling an initially public media item:

1. `PUT /api/v1/media/{name}/unpublic` → `204`.
2. Object moved from `fixture/public/...` to a new `fixture/private/...` key.
3. Owner download then redirected to a private presigned URL.
4. `PUT /api/v1/media/{name}/public` → `204`.
5. Object moved back to a new `fixture/public/...` key.
6. Anonymous web download again redirected to the unsigned public URL.
7. The stale opposite-visibility key was absent after synchronization.

### 4.9 Fail-closed behavior for restricted media

A deliberate fault injection changed the private media's object mapping to a missing `public/` key without copying the object there. This simulates a state where the mapping says public but the remote object cannot be synchronized.

Owner request result:

```http
GET /api/v1/media/<private-name>
404
{"media":"notFound"}
```

The platform did **not** redirect to the public key. The corrupt mapping remained unchanged after the failed sync. This verifies the fail-closed branch under synchronization failure. It was synthetic fault injection, so it proves the branch, not every possible operational cause.

### 4.10 Object-key edge cases

Uploaded original filenames included:

- `../evil.png`
- `tệp-đặc-biệt-Ảnh.png`
- a filename with 290 `a` characters plus `.png`

All uploads returned `200`, but generated media names were fixed-length ASCII hashes. Observed object keys:

- contained no original filename;
- contained no unicode;
- contained no path traversal segment;
- were 117–118 characters long with prefix `fixture`.

Runtime validation separately rejected a traversal **prefix** with `400 invalidPrefix`.

Artifact bytecode independently enforces object-key maximum length 300 and normalized-path rejection of `..`. However, ordinary admin upload could not reach a >300-character generated key because core generates fixed-length hash names. Therefore the >300 branch is artifact-verified but runtime-unverified.

### 4.11 Restart persistence

After restarting only the EzyPlatform container:

- settings remained complete/active;
- migration progress remained `COMPLETED` with `migrated=1`;
- public web media still returned `302` to public URL;
- private owner media still returned `302` to presigned URL;
- MinIO object key list was unchanged.

### 4.12 Media deletion and storage lifecycle — major operational finding

`DELETE /api/v1/media/{id}` returned `204` for fixture media, but database rows remained with status:

```text
REMOVED
```

After deletion, live object listing did **not** become empty. Instead, formerly public objects appeared under new private keys:

```text
fixture/private/images/<new-version>/<generated-name>.png
```

Artifact bytecode explains this: the media-removed event handler only invokes visibility synchronization; it is not a hard remote-object purge.

Consequences:

- normal media deletion does not reclaim S3 storage;
- removed media remains restorable/retained, but there is no verified automatic purge path;
- active private media and removed media both live under `private/`;
- **do not apply blanket lifecycle expiration to `private/`**, because that would also delete live private media;
- production needs an explicit reconciliation/purge procedure before storage costs are predictable.

### 4.13 Disable/enable restart behavior

Supported disable endpoint:

```http
POST /s3-storage/api/v1/settings/disable
200
active=false
```

The active media loader setting was cleared. A new upload while disabled:

- returned `200`;
- created no new MinIO object;
- was stored locally;
- anonymous web fetch returned exact bytes with HTTP `200`.

Restart-sensitive behavior was then tested decisively:

| Sequence | Result |
|---|---|
| enabled + restarted; existing S3 public object | web/admin `302` to S3 |
| `POST /disable` + restart; same object | web/admin `404` |
| reinstall/reactivate; `POST /enable` then upload **without restart** | upload stayed local, no S3 object |
| restart after enable; upload again | upload created an S3 object |

The initial fresh-install activation appeared to work without an extra restart, so this is sequence-dependent. The production-safe conclusion is unambiguous: **restart after enable and after disable; do not rely on hot reload.**

### 4.14 Module deactivation/removal

After deactivating both module types, the plugin API path did not return a JSON `404`; it returned the admin HTML shell:

```http
GET /s3-storage/api/v1/settings
200
Content-Type: text/html;charset=utf-8
```

Admin and web remained healthy. Uploads succeeded to local storage while modules were deactivated.

After a clean disable+deactivation and then module `remove`, the same HTML-shell behavior remained and admin login returned `200`.

Five plugin state rows remained in settings after removal:

```text
s3_storage_migration_progress
s3_storage_previous_media_up_down_loader_name
s3_storage_secret_key
s3_storage_settings
s3_storage_settings_last_updated_time
```

Therefore module removal:

- removes runtime module files/routes;
- does not purge settings;
- does not purge secret ciphertext;
- does not purge migration state;
- does not purge media rows/mappings;
- does not purge remote objects.

This is useful for reinstall recovery but must be explicit in rollback and data-retention procedures.

---

## 5. RUNBOOK DRAFT — production-grade s3-storage deployment

This draft is written for a production operator. Commands are intentionally generic because exact installation is stack-specific; use the stack's pinned-artifact installation procedure rather than blindly installing “latest”.

### 5.1 Prerequisites

1. **Core/version**
   - Verified baseline: EzyPlatform core `1.6.3`.
   - Plugin artifact: `s3-storage-1.0.0.zip`, SHA-256 `c4e8cf2e970536f041292f307375e8bee89265a16c7ec4fadf24a3f453a9550a`.
   - Confirm both admin-plugin and web-plugin are installed/activated.

2. **Maintenance window**
   - Plan at least one controlled core restart after activation/enable.
   - Plan another restart for rollback/disable tests.

3. **Backup**
   - Take a consistent backup of DB + local media/runtime volume before migration.
   - Do not treat the S3 bucket as a backup until restore has been rehearsed.

4. **S3 backend**
   - Create a dedicated bucket.
   - Block public access at the account/bucket level initially.
   - Use a dedicated access key, never root credentials.
   - Use path-style for MinIO; for AWS prefer the vendor-recommended virtual-hosted style unless endpoint constraints require otherwise. Only path-style MinIO was verified here.
   - Use the correct region for AWS. Empty region was only acceptable in this MinIO fixture.
   - Synchronize clocks on the platform host and S3 backend; SigV4/presigned URLs are time-sensitive.

5. **Recommended settings choices**
   - `endpoint`: URL without a path.
   - `prefix`: short lowercase prefix, no `..`, no leading sensitive path semantics.
   - `pathStyle`: `true` for MinIO fixture; verify for the chosen backend.
   - `presignExpirySeconds`: choose the smallest operationally acceptable value; plugin range is 60–604800. A typical starting point is 300–3600, not the maximum.
   - `publicBaseUrl`: leave blank only when direct endpoint/bucket object URLs are acceptable. CDN behavior was not verified.

### 5.2 Inferred least-privilege permission starting point

The exact minimum was not runtime-minimized; this is inferred from observed operations. Test in staging before production.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BucketMetadataAndPolicy",
      "Effect": "Allow",
      "Action": [
        "s3:ListBucket",
        "s3:GetBucketPolicy",
        "s3:PutBucketPolicy"
      ],
      "Resource": "arn:aws:s3:::<bucket>"
    },
    {
      "Sid": "ObjectReadWriteDeleteUnderPrefix",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::<bucket>/<prefix>/*"
    }
  ]
}
```

Notes:

- `PutBucketPolicy` is needed for the plugin’s “make public readable” action. If bucket policy is managed externally, test whether this permission can be omitted.
- Copy/move visibility synchronization uses read+write/delete behavior; do not remove object permissions after migration.
- If bucket versioning is enabled, additional version permissions may be needed depending on backend policy.

### 5.3 Installation and activation

1. Install exact pinned `s3-storage 1.0.0` artifact using the stack’s controlled plugin-install procedure.
2. Activate both modules:

```text
activate admin-plugin s3-storage
activate web-plugin s3-storage
```

3. Restart the core runtime even if routes appear immediately.
4. Verify:
   - admin healthy;
   - web healthy;
   - authenticated `GET /s3-storage/api/v1/settings` returns JSON;
   - unauthenticated same route returns `401`, not HTML.

### 5.4 Configure and validate before enable

1. Fill settings: endpoint, region, bucket, access key, secret key, pathStyle, prefix, expiry, optional publicBaseUrl.
2. Save.
3. Confirm response/API readback contains `secretKeySet:true` and no plaintext `secretKey`.
4. Run test connection with the saved/unsaved form values.
5. Treat the test as failed unless the JSON body has `success:true`; HTTP `200` alone is not success.
6. Confirm failure handling by tabletop/runbook checks:
   - `accessDenied` → credentials/permission problem;
   - `bucketNotFound` → wrong bucket or missing bucket;
   - `unreachable` → network/endpoint problem.
7. Check public readability status before changing policy. If `PRIVATE_EXPOSED`, stop and remove any broad public bucket policy.

### 5.5 Public-read policy decision

If public media should be anonymously downloadable through direct S3/MinIO URLs:

1. Run “make public readable”.
2. Verify the resulting bucket policy grants only:

```text
s3:GetObject on arn:aws:s3:::<bucket>/<prefix>/public/*
```

3. Confirm the private prefix remains non-readable:
   - public-read status is `READABLE`, not `PRIVATE_EXPOSED`;
   - an unsigned private object URL returns `403`.

If using a CDN or externally managed object exposure, do not assume equivalence; verify the full redirect and object-fetch path first. This phase did not runtime-test `publicBaseUrl`.

### 5.6 Enable and smoke test

1. Enable the plugin.
2. Restart the core runtime.
3. Upload a small public media file.
4. Verify in the S3 backend:
   - object exists under `<prefix>/public/<type-folder>/<version>/<generated-name>`;
   - no local-only fallback is being mistaken for S3 operation.
5. Verify anonymous web download:
   - first response is `302`;
   - `Location` is the expected unsigned public object URL;
   - fetching the target returns exact bytes.
6. Upload a small private/restricted media file.
7. Verify:
   - object is under `<prefix>/private/...`;
   - anonymous web gets `404`;
   - unauthorized/non-owner admin gets `404` where applicable;
   - owner gets `302` to a presigned URL;
   - unsigned object URL returns `403`;
   - presigned URL returns exact bytes before expiry and `403` after expiry.

### 5.7 Migration execution

1. Run migration during low traffic.
2. Monitor `/s3-storage/api/v1/migration/progress` until `running:false`.
3. Record `total`, `processed`, `migrated`, `skipped`, `missing`, `failed`, and `recentErrors`.
4. Do not treat `COMPLETED` as sufficient if `missing` or `failed` is nonzero.
5. Verify sampled media across:
   - migrated old local media;
   - newly uploaded public media;
   - newly uploaded private media;
   - public→private and private→public visibility toggles.
6. Keep local files after migration. They are intentionally retained by the plugin and are part of rollback.
7. Before production scale-up, separately test a large migration with interruption/resume; this was not proven in the one-file runtime matrix.

### 5.8 Routine operations

Monitor at minimum:

- core admin/web health;
- S3 endpoint reachability;
- upload failure rate;
- object count/size growth by visibility prefix;
- migration state and recent errors;
- bucket policy drift;
- unexpected public exposure of `<prefix>/private/`;
- clock skew;
- versioned-object/delete-marker growth if bucket versioning is enabled.

Do not assume object count decreases when media is deleted. It normally does not.

### 5.9 Rollback procedure

Rollback is asymmetric and must be planned before enable.

1. **Before rollback:** identify which media were uploaded while S3 was active. Those files may exist only in S3 and will not automatically return to local disk.
2. If those files must remain available offline/local, perform a separately verified reverse-copy/reconciliation first. No plugin reverse migration was verified.
3. In admin settings, disable s3-storage.
4. Restart core.
5. Verify new uploads are local.
6. Verify expected media behavior:
   - migrated media whose local files still exist should fall back to local serving — this is inferred from retained files and core behavior, but should be sampled in staging;
   - S3-only media returns `404` after restart unless manually copied back.
7. Only after successful disable+restart, deactivate/remove modules if required.
8. Do not delete bucket objects immediately. Keep them for recovery until retention policy permits.
9. If permanently uninstalling, decide explicitly whether to retain or purge:
   - `s3_storage_settings` state;
   - encrypted secret row;
   - migration progress;
   - object mappings;
   - remote objects.
10. Never purge DB state before backup and business approval.

### 5.10 Emergency response

| Symptom | First response |
|---|---|
| `PRIVATE_EXPOSED` | Remove broad public bucket policy immediately; re-run public-read check; audit access logs |
| `accessDenied` on test | Verify access/secret key, object permissions, bucket policy, region/endpoint |
| `bucketNotFound` | Verify bucket name/region/endpoint; do not create production bucket blindly during incident |
| `unreachable` | Check network egress, DNS, firewall, MinIO/S3 service health |
| presigned URLs failing early | Check host clock skew and configured expiry |
| public redirects return `403` | Check scoped public bucket policy or CDN/publicBaseUrl configuration |
| private media redirects to public-looking URL | Treat as incident; verify mapping/object visibility and disable serving if uncertain |
| storage growth after deletes | Expected by design; reconcile retained `REMOVED` media separately |

---

## 6. Cleanup and residue

Fixture cleanup performed:

- fixture media deleted through API where possible;
- second admin fixture deleted;
- disposable compose project stopped with `down -v` limited to the lane-created project;
- lane-created volumes removed: MySQL, MinIO, EzyPlatform runtime;
- lane-created local MinIO image removed;
- lane-created MinIO source checkout/build context removed;
- disposable sandbox copy removed;
- credential/token files deleted before evidence packaging.

Post-cleanup state:

```text
containers: none matching ezy-s3-sandbox
volumes: none matching ezy-s3-sandbox_*
sandbox directory: removed
MinIO source/build directories: removed
```

Residue intentionally kept:

- raw probe-output files and final reports in temporary evidence storage;
- the public marketplace artifact zip used for hash/evidence;
- no production systems or public repository files were touched.

---

## 7. Remaining UNVERIFIED / open questions

1. AWS S3 behavior, including real region constraints, virtual-hosted-style URLs, AWS error taxonomies, and clock skew.
2. Custom `publicBaseUrl` or CDN-fronted public object flow.
3. Large migration behavior: interruption, resume, pagination, missing files, partial failure, retry ordering.
4. End-user/private ownership combinations beyond admin-owner media.
5. Runtime reachability of the >300-character object-key validation branch.
6. Exact encryption algorithm/key custody/rotation for stored secret ciphertext.
7. Behavior when S3 writes fail mid-upload or visibility copy partially fails at scale.
8. Exact least-privilege IAM permission minimization.
9. Safe automated purge/reconciliation for `REMOVED` media without deleting live private media.
10. Reverse migration of S3-only files back to local disk before rollback.

---

## 8. Evidence package

Machine-readable consolidated evidence: `s3-storage-1.0.0-evidence.json`.

Raw evidence bundle includes:

- `stage1-evidence.raw.json` — settings, validation, connection tests, secret shape, public policy, enable, migration;
- `stage2-evidence.raw.json` — public/private flows, expiry, visibility, fail-closed fault injection, restart persistence;
- `stage3-evidence.raw.json` — deletion lifecycle, disable, deactivation/remove, state residue;
- `stage4-evidence.raw.json` — restart-sensitive disable/enable sequence;
- `stage4-disable-decisive.raw.json` — decisive active-vs-disabled-after-restart results;
- `stage4-reenable-restart-probe.raw.txt` — exact re-enable/no-restart/after-restart output;
- sandbox compose/plugin-pin evidence and MinIO local image Dockerfile;
- cleanup state output.

No repository files were modified, no PR was opened, and no marketplace/production writes were performed.
