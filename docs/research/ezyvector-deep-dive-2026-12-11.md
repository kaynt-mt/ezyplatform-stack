# Ezyvector 0.0.5 deep dive — 2026-12-11

Verdict: **DONE_WITH_CONCERNS — unsafe as an exposed or multi-tenant production vector database without compensating controls**. Ezyvector is real embedded vector storage, not a schema stub: cosine upsert/search/delete, exact file fallback, asynchronous HNSW indexing, restart persistence and Ezyrag HTTP integration all work. It is nevertheless a young single-node storage engine with a critical fresh-install authentication bypass, credential-logging and sparse-settings fail-open hazards, nontransactional DB/file/index writes, index-dependent correctness for point id zero, poisoned backfill after invalid rows, dead operational rollups, no collection lifecycle enforcement, no byte-level deletion erasure, and no horizontal-write coordination.

Independent-lane status: **No independent lane evidence exists**. Both child lanes were blocked by `out_of_quota`; this report is parent artifact + parent runtime evidence. Decisive claims are explicitly separated as runtime-confirmed or artifact-only.

Primary evidence files:

- [ezyvector-parent-artifact-crosscheck-2026-12-11.md](ezyvector-parent-artifact-crosscheck-2026-12-11.md) + [JSON matrix](ezyvector-parent-artifact-matrix-2026-12-11.json)
- [ezyvector-0.0.5-runtime-crosscheck-2026-12-11.md](ezyvector-0.0.5-runtime-crosscheck-2026-12-11.md) + [JSON matrix](ezyvector-0.0.5-runtime-matrix-2026-12-11.json)
- Official maintainer docs were read first. This report verifies/corrects them rather than re-narrating documented architecture as new findings.

## 1. Exact artifact identity and release delta

| Item | Exact evidence-backed fact |
|---|---|
| Marketplace latest | `0.0.5`, free, category `ai`, modules `web-plugin,admin-plugin` |
| Zip | sha256 `94283686a4b8df4ea2874f62f31a044fd054f5dad8b623434cae7345bb32842b`; 253,303 bytes; 34 entries; 18 extracted files |
| Packaging | zip entries use absolute `/ezyvector/...` paths and standard unzip strips the leading slash with warnings |
| Admin jar | sha256 `d2635f202965b74800088a1288d326c0bcb3481eb31b55d04a7073792450968b`; 32 `.class` |
| SDK jar | sha256 `0af62d1746352a0e33ddbde3d5b09060bdffeb508bb946f9989de0ee77180ebc`; 73 `.class`; identical across lanes |
| Web jar | sha256 `8436ce93d13b0c8206b059e2e35dbff404868c5c52aa9428b56127c64c90287c`; 54 `.class` |
| Tables | exactly 3 plugin-owned tables, no foreign keys |
| Route census | **web 5 routes; admin 8 routes = 4 API + 4 view**; no socket lane |
| Dependencies | no declared module dependencies; no third-party jars bundled beyond platform-provided libraries |

Public upstream git history shows `0.0.4..0.0.5` adds the delete-vector API/service/storage implementation plus tests, buffered HNSW save/load, version metadata and gitleaks workflow changes. No schema-changing alter script was observed. The REST documentation table still omits the delete endpoint even though 0.0.5 implements it.

## 2. What official docs already settled

Official docs already describe: MySQL metadata/payload plus filesystem vector/index storage, exact-scan fallback while HNSW builds, cosine normalization, memory sizing, IPv4 exact/CIDR/range allowlists, API key in Bearer/x-api-key/query parameter, existing-collection create not updating configuration, and `with_payload` being present but not suppressing payload. They also candidly explain the RAM cost of HNSW.

Those points are **verified documented behavior**, not new corpus discoveries. The corpus adds runtime proof and the contradictions/gaps below: blank-key bypass, query-key server logging, partial DB persistence, zero-id divergence, backfill poisoning, stale rollups, deletion retention, feature mismatch, error-shape contradictions and integration failure semantics.

## 3. Route/topology/auth boundary

Web routes are public HTTP surfaces under `/ezyvector/collections` with manual API-key/IP validation, not platform user authentication. There is one global key for all collections and all operations. Admin collection JSON APIs are authenticated but feature-gated as `rag`; views use `vector_database_management`; settings use `settings_management`; module index uses `ezyvector`. That split can make the UI unusable for a view-only operator or grant vector-payload API access to `rag` without the vector-database view feature.

Admin is read-only for collections/points/segments except settings. There is no admin/web collection delete, rename, resize, compaction, reindex or status-transition endpoint.

## 4. Authentication and credential custody — decisive findings

1. **Fresh install is unauthenticated.** Runtime before the first key save: unauthenticated collection creation, point upsert and search all returned HTTP 200. Artifact root cause is exact: no `@Authenticated`, manual key extraction, then `Objects.equals(apiKey, apiKeyInDb)`; null equals null. Official deployment docs tell operators to create a key, but 0.0.5 does not enforce fail-closed startup.
2. **Key transport determines log exposure.** Header/Bearer authentication works and keeps the key out of request parameters. Query aliases `api-key`, `api_key` and `apikey` also work, and sandbox runtime request logs wrote the fake key plaintext. Never use query-string keys outside a controlled diagnostic.
3. **Rotation has a cache window.** Initial save is immediate because cache miss falls back to DB. After rotation, the old key remained valid and new key invalid until the scheduled refresh elapsed; runtime inverse result appeared after 16 seconds. Operationally plan for at least the configured 15-second cache window plus scheduling slack.
4. **IP allowlist is not a standalone trust boundary.** Exact IPv4/CIDR/range parsing exists, but in the sandbox a single spoofed `X-Forwarded-For: 127.0.0.1` bypassed the loopback allowlist. Exact multi-header behavior depends on core Jetty/proxy handling; terminate untrusted forwarding headers at the edge.
5. **Credential visibility is coarse.** The key is encrypted as a password setting in the sandbox, but the settings page renders the decrypted key for copying. Anyone with `settings_management` effectively holds full vector API access. Blank/masked input preserves the key; there is no UI disable/delete path.
6. **Sparse settings fail open.** Runtime supplemental proof: after seeding `127.0.0.1` as the allowlist, `PUT /settings/collections` with `{}` returned 204, preserved the encrypted key but rewrote allowed IPs to empty. Empty means no IP restriction, so a sparse/partial settings write silently removes the network-control layer.
7. **No least privilege.** One key reads and writes every collection. There are no per-collection credentials, read-only keys, write-only ingestion keys, user identities, expiration, rotation audit or per-client rate limits.

## 5. Validation and write consistency — decisive findings

Runtime validation matrix:

| Probe | Result | Meaning |
|---|---|---|
| missing `vectors` object | HTTP 500 `NullPointerException` | validator records but does not throw in that branch |
| zero/negative size or bogus distance | clean 400 | basic scalar validation exists |
| lowercase `cosine` | 200 and persisted lowercase | enum comparison is case-insensitive but storage preserves input case |
| recreate same collection with different size | 200, original config retained | documented create-if-absent behavior |
| wrong-dimension upsert | 400 `request:invalid`, row still `LIVE` | DB write precedes file validation; partial persistence confirmed |
| point id zero | 200 | accepted on upsert though delete rejects it |
| negative point id | 500 `PersistenceException` | unsigned DB schema, not clean validation |
| empty/missing vector or empty points | clean 400 | positive validation control |
| nonexistent collection | GET 404; upsert/search 500 | inconsistent error contract |
| huge collection vector size metadata 100000 | 200 | no upper-bound validation |

The most important write-path correction is that `version` is not optimistic locking. It increments on every merge, and duplicate same-id upserts in one batch end as one row at version 2 with the second payload, but there is no `@Version` evidence or conditional write. Concurrent writes are last-write-wins under a JVM-local lock.

## 6. Search correctness — exact fallback vs HNSW divergence

Positive cosine behavior is real: exact match score 1.0 and orthogonal score 0.0. Search persists across restart. HNSW uses maxM 16, efConstruction 200 and search ef `max(limit*8,64)`; exact search scans memory-mapped vector chunks when HNSW is not ready.

Runtime proved a semantic divergence beyond normal approximate-nearest-neighbor error:

1. Point id zero was upserted successfully.
2. With `hnsw.dat` moved aside and after restart, exact fallback omitted id 0 because exact scan treats `pointId <= 0` as tombstone.
3. After asynchronous HNSW rebuild, search returned id 0 with score 1.0 and payload.

Thus the same data can disappear or reappear depending on index readiness. This is runtime-confirmed and must be fixed upstream by rejecting nonpositive point ids consistently. Artifact inspection strengthens the input-side defect: `id` is primitive `long`, so an omitted point id silently deserializes as zero rather than failing validation.

`with_payload:false` still returns payload, as official docs already disclose. Camel-case `withPayload` is rejected as unknown fields. Treat every search response as payload-bearing.

## 7. Deletion, retention and privacy

Delete validation requires positive ids and physically removes DB rows. It does not erase vector bytes:

- `point_ids.dat` gets zero tombstones;
- `vectors.dat` retains normalized vector bytes;
- HNSW nodes are only marked `deleted=true` and remain in memory plus serialized `hnsw.dat`;
- no compaction, erasure or rebuild API exists.

Runtime file inspection directly confirmed the first two facts; source evidence proves the HNSW serialization behavior and unchanged file size is consistent. Search visibility is removed, but byte-level retention remains. A full HNSW rebuild from DB can omit rows already deleted from MySQL, but there is no point-level erasure or vector-file compaction API. Do not represent delete as GDPR-style erasure. Payloads are plaintext JSON in MySQL, vectors are duplicated in MySQL/file/HNSW, and admin APIs can read payloads. Backup and incident response must treat all three vector copies as sensitive.

## 7a. Stale-index/file results can surface orphaned ids

Artifact-only but structurally important: both exact and HNSW result conversion tolerate a missing MySQL point row and emit the hit id with `payload:null` rather than filtering it. Therefore stale file/index entries can surface orphaned point ids after partial failure, manual DB deletion or restore skew. This was not runtime-reproduced; it is a source-derived reconciliation hazard.

## 8. Backfill, HNSW durability and operational consistency

Backfill is not robust after bad rows:

1. Wrong-dimension row id 3 persisted through the partial-write defect.
2. `backfill.progress` remained 2.
3. Every later search/write logged another `Vector dimension mismatch` backfill failure.
4. HNSW build skipped only point 3 and continued with valid points.

Therefore exact-file recovery is poisoned by the first bad row while indexed search can still look mostly healthy. Direct upserts may mask the problem because they write their own rows directly. Reconciliation must compare DB rows, point-id slots, vector-file slots, backfill progress and HNSW visibility.

Artifact-only durability concern: initial HNSW build and concurrent upsert persistence can race. Upserts during the build update memory, but `updateHnswIndex` saves only when the ready flag is already set. Depending on whether the final build save happens before/after an upsert, a restart can load an index missing a point even though MySQL/file storage have it. This was not runtime-reproduced; treat as an unresolved race requiring upstream test or operational rebuild/reconciliation.

Delete ordering is also nontransactional: file tombstone → HNSW removal/save → DB delete. A mid-flow failure can produce invisible-but-present DB rows or resurrectable index entries. Upsert ordering is DB rows → file writes → HNSW update/save. Neither path is atomic.

## 9. Rollups, lifecycle and scale boundaries

Runtime admin API after several writes still showed collection and segment `points_count=0`, min/max point ids null and `indexVersion=1`. Source grep found no writes to those fields after creation. Segment enum values (`BUILDING`, `COMPACTING`, `OBSOLETE`, `CORRUPTED`, immutable/mutable) are therefore lifecycle vocabulary, not implemented operational truth in 0.0.5.

Collection `INACTIVATED` is not enforced. Runtime manual status flip did not block upsert or search. There is also no collection delete endpoint, so manual DB deletion would orphan points/segments because no foreign keys exist.

Scale boundaries are strict:

- HNSW lives fully in the web JVM memory and local filesystem;
- write/build/ready locks are per-JVM;
- multiple web replicas would diverge without external coordination;
- exact fallback scans local files and allocates `PriorityQueue` with caller-controlled limit capacity;
- no collection dimension cap, batch cap, payload cap, search-limit cap, quota or rate limit exists in the plugin;
- no benchmarking was performed.

The official memory-sizing docs are useful, but they do not make the implementation horizontally scalable.

## 10. Ezyrag integration boundary

Ezyrag's EZYVECTOR adapter is now exact: it is an HTTP client to `{baseUrl}/collections/...` and sends `api-key` as a header. It does not use direct DB/service access.

Positive control: with correct internal base URL/key, ezyrag collection creation returned 200, created the ezyrag row and created the ezyvector collection. Negative control: after rotating ezyvector's key without updating ezyrag, ezyrag returned 401 but still persisted its own `ACTIVATED` collection row while no ezyvector collection existed. Cross-plugin collection creation is therefore nontransactional.

Use private HTTPS/trusted service-network URLs. Rotate keys after endpoint or operator changes because ezyrag settings can redirect preserved credentials to a new endpoint, a boundary already documented in the ezyrag deep dive.

## 11. Migration, backup and rollback

Install schema is final-shape `scripts.sql` with 3 tables and no foreign keys. No rollback/drop scripts exist. The 0.0.4→0.0.5 change is API/code-level and does not add schema migration. Because HNSW format is versioned (`EZHW`, file version 1), corrupt/mismatched files are rejected and rebuilt from DB, but the rebuild inherits invalid-row and race limitations.

Backup must be atomic across:

1. `ezyvector_collections`, `ezyvector_collection_points`, `ezyvector_collection_segments`;
2. ezyvector settings rows, including encrypted key and allowed IPs;
3. `data/ezyvector/collections/...` files (`vectors.dat`, `point_ids.dat`, `backfill.progress`, `hnsw.dat`);
4. dependent ezyrag collection/settings rows when the EZYVECTOR adapter is used.

MySQL-only backup is not coherent. Filesystem-only backup is not coherent either because payloads/metadata/live rows live in MySQL. Deletion tombstones, vector-file residue and — until any rebuild — serialized deleted HNSW nodes mean restored artifacts may retain vectors operators believe were deleted. Manual collection deletion can orphan rows because no foreign keys exist.

## 12. Positive controls worth keeping

- Real cosine vector behavior with exact fallback and asynchronous HNSW.
- Restart persistence through `hnsw.dat`.
- Atomic temp-file/replace attempt for HNSW save.
- Corrupt/mismatched HNSW load failure triggers rebuild rather than blindly trusting the file.
- Header/Bearer key authentication works when configured.
- Key encrypted as a password setting in the sandbox.
- Basic scalar validation for many malformed inputs.
- Clean GET 404 shape.
- Admin collection/payload rendering escapes inspected fields.
- No outbound provider egress from ezyvector itself.
- Small artifact with no bundled third-party dependency sprawl.

## 13. Corrections to the old thin profile

1. “No vector data loaded or queried” and access-control uncertainty are superseded by controlled runtime evidence.
2. `version` is not proof of optimistic concurrency; it is a mutation counter only.
3. Segment cardinality/index bookkeeping is not maintained despite schema appearance.
4. `distance`/`index_type` are not real pluggable physics in 0.0.5: `EzyVectorDistance` has only `COSINE` and the converter hardcodes `HNSW`.
5. The old “freshly saved API key initially returns 401” observation did not reproduce: initial save is effective immediately because cache miss falls back to DB. Rotation is the case with a cache window.
6. Backup advantage is narrower than expected because DB/file/HNSW state must be consistent and deleted bytes can persist.
7. `withPayload` is not the documented request field; snake-case `with_payload` parses but is ignored, while camel-case is rejected.

## 14. What remains open

Registered in [../open-questions.md](../open-questions.md) as 354–358: horizontal/multi-replica correctness, backup/rebuild/reconciliation rehearsal, upstream remediation contract, resource/performance abuse matrix, and exact retention/compaction/privacy-erasure semantics.

### Exact correction ledger

These exact corrections supersede the old thin profile: query-string keys leak into server logs; Wrong-dimension upsert returns 400 while persisting a row; exact fallback omitted id 0, but after asynchronous HNSW rebuild, search returned id 0; deletion is visibility removal, not byte erasure; MySQL stores a Java-serialized `float[]` per point; and the implementation is not horizontally coherent across independent web writers.

## 15. Bottom line

Ezyvector is useful as a small embedded vector store for a trusted single-web-node deployment **only if** the operator configures a strong key before exposure, terminates untrusted forwarding headers, uses header auth, never sparse-PUTs settings, restricts network access, and accepts single-node storage/index semantics. Do not use it as a multi-tenant vector database, do not treat inactive/status fields as enforcement, do not trust rollups, do not rely on delete for byte erasure, and do not back up only MySQL. For sensitive RAG data, reconcile lifecycle state and consider external vector stores or upstream fixes before production reliance.
