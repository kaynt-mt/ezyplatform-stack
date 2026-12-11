# Ezyvector 0.0.5 parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent lane evidence exists because both child-session creations were blocked by `out_of_quota`. Machine-readable matrix: [ezyvector-parent-artifact-matrix-2026-12-11.json](ezyvector-parent-artifact-matrix-2026-12-11.json).

## Artifact identity

- Marketplace: `ezyvector`, latest `0.0.5`, free, category `ai`, modules `web-plugin,admin-plugin`, Java 8.
- Zip sha256 `94283686a4b8df4ea2874f62f31a044fd054f5dad8b623434cae7345bb32842b`, size 253,303 bytes, 34 zip entries, 18 extracted files.
- Packaging anomaly: zip entries begin with absolute `/ezyvector/...` paths. Standard `unzip` strips the leading slash with warnings; the CLI install still succeeded. Treat this as packaging hygiene debt, not proof of exploitability.
- Jar hashes/class counts: admin plugin `d2635f202965b74800088a1288d326c0bcb3481eb31b55d04a7073792450968b` / 32 `.class`; SDK `0af62d1746352a0e33ddbde3d5b09060bdffeb508bb946f9989de0ee77180ebc` / 73 `.class`; web plugin `8436ce93d13b0c8206b059e2e35dbff404868c5c52aa9428b56127c64c90287c` / 54 `.class`. SDK jar bytes are identical across admin/web.
- Module metadata declares no dependencies in either lane. No socket lane exists. No third-party dependency jars are bundled; the plugin relies on platform-provided libraries.
- Public upstream source exists at `youngmonkeys/ezyvector`; main history has no tags. The `0.0.4..0.0.5` delta is version metadata plus the delete-vector API/service/storage implementation and tests, buffered HNSW save/load, and gitleaks workflow metadata. No schema-changing alter script was observed.

## Route and feature census

Exact runtime-backed route census:

- **Web: 5 routes** — `PUT/GET /ezyvector/collections/{collectionName}`, `PUT /points`, `POST /points/search`, `POST /points/delete`.
- **Admin: 8 routes = 4 API + 4 view** — collection/point/segment listing APIs plus settings API; index/list/detail/settings views.

Feature split is inconsistent:

- collection JSON APIs: `rag`;
- collection views: `vector_database_management`;
- settings API/view: `settings_management`;
- module index: `ezyvector`.

A role can therefore hold the view feature without the API feature, or hold `rag` and read all vector payloads through API without the intended view feature. This is an authorization-shape defect even though all admin routes are authenticated.

## Schema and storage model

Exactly 3 plugin-owned tables: `ezyvector_collections`, `ezyvector_collection_segments`, `ezyvector_collection_points`. There are no foreign keys. Uniqueness exists on collection name, `(collection_id, point_id)` and `(collection_id, segment_no)`.

The storage model is broader than “vectors in MySQL”:

1. MySQL stores collection metadata, payload JSON, status/version, and the original vector as a Java-serialized `float[]` in `mediumblob`.
2. `data/ezyvector/collections/<collectionId>/segments/000001/vectors.dat` stores normalized little-endian float32 vectors at sparse slot offsets.
3. `point_ids.dat` stores little-endian int64 point ids; deletion writes zero rather than erasing vector bytes.
4. `hnsw.dat` stores the HNSW graph, including normalized vectors and deleted flags.
5. `backfill.progress` stores the last backfilled database row id.

Thus backup/restore and privacy erase span MySQL, multiple filesystem files, and in-memory async index state.

## Decisive artifact findings

1. **Blank-key bypass by construction.** Web routes have no `@Authenticated`; a manual validator compares the presented key with the configured key using `Objects.equals`. If both are absent/null, they are equal. Runtime confirmed full unauthenticated create/upsert/search before the first key save.
2. **Single global credential.** One API key and one IP allowlist protect every collection. There is no per-collection ACL, read-only token, write-only token, tenant boundary or audit identity.
3. **Credential-in-URL support.** `api-key`, `api_key` and `apikey` request parameters are accepted. Official docs mention this and advise headers, but sandbox runtime proves request logging writes those parameter values. Header/Bearer use is the positive control.
4. **Collection validator null bug.** When `vectors` is missing, the validator records `vectors.required` but does not throw because the throw is nested in the `else` branch. Runtime result is a 500 `NullPointerException`, contradicting the documented validation shape.
5. **Nontransactional upsert ordering.** Every point row is saved to MySQL before file-storage dimension validation and vector writes. A wrong-dimension upsert therefore returns 400 while leaving a `LIVE` row. Batch writes are also nontransactional across rows/files/HNSW.
6. **Point id zero divergence.** Upsert validation does not require positive ids, and `id` is primitive `long` so an omitted id silently becomes zero; delete validation requires positive ids. `pointId <= 0` is a tombstone sentinel in exact file scan, while HNSW treats id 0 as a normal node. Runtime proved exact fallback omits id 0 and rebuilt HNSW returns it.
7. **Rollups are dead.** Source has no service writes to collection/segment `pointsCount`, min/max point id, segment lifecycle or index version after creation. Runtime lists stayed at zero/null despite live rows. `version` on points is a mutation counter, not optimistic locking: there is no `@Version` evidence.
8. **Status is display-only.** Collection status is never checked in create/upsert/search. Runtime SQL flipping a collection to `INACTIVATED` did not block either operation.
9. **Deletion is logical in storage but physical in DB.** DB rows are physically deleted; file vectors remain, point-id slots are zeroed, HNSW nodes are marked deleted and serialized on the normal delete path; a full rebuild from DB can omit already-deleted rows, but there is no operator compaction or point-level erasure API and `vectors.dat` residue remains.
10. **Backfill poison.** Backfill batches fail on the first wrong-dimension row. Runtime logs showed repeated failures and progress stuck at row id 2, while HNSW build skipped only the invalid point. Direct upserts can mask this by writing later rows directly, but recovery from DB is not reliable.
11. **HNSW durability race (artifact-only).** During initial build, upserts update the same in-memory index but are persisted only if the ready flag is already set. The final build save can race concurrent upserts; a restart can then load an index missing those points. Not runtime-reproduced.
12. **No horizontal-write coordination.** `writeLock` and ready/building sets are per-JVM. HNSW state is memory/file-local. Multiple web replicas would not provide coherent writes/search without external serialization/shared-state design.
13. **Resource limits absent.** Collection vector size, batch size, payload size and search limit have no plugin upper bound. Exact search allocates `PriorityQueue` with the caller's limit. A size-100000 collection metadata row was accepted. Do not expose this API without network/resource controls.
14. **Stale-index null-payload leakage.** Result conversion does not filter a hit whose MySQL point row is missing; it emits the id with `payload:null`. Thus partial failure/restore skew can surface orphaned point ids. Artifact-only, not runtime-reproduced.
15. **Ezyvector does not itself make outbound provider calls.** The privacy/egress concern is inbound API exposure and local data retention; provider egress belongs to ezyrag/ezyai.
16. **Settings/key custody.** API key is password-setting encrypted at rest in the sandbox and cache-refreshed every 15 seconds. The admin settings view renders the decrypted key into a password input for copying; treat `settings_management` as full vector API credential access. Blank/masked key input preserves the old key, so the UI cannot intentionally disable the key. However the request object converts absent allowed IPs to an empty set and the controller always writes it; runtime proved sparse `{}` clears a nonempty allowlist and therefore disables IP filtering.
17. **Data-dir naming anomaly.** The vector data-dir setting key is `ezyrag_vector_data_dir`, not `ezyvector_*`. It is not exposed in the ezyvector settings page.
18. **Admin output encoding positive.** Inspected collection list/details escape collection names and payload strings before HTML insertion. No stored-XSS claim is made for those stock admin templates.
19. **Dead/copy-paste residue.** An unused admin fragment references `/chunk-data`; admin API descriptions copy “data chunks” wording. Low severity but consistent with a young artifact.

## Official-documentation boundary

Official maintainer docs were read first. They already document the core architecture, exact-scan fallback, cosine normalization, HNSW memory cost, API-key/IP model, existing-collection no-update behavior, dimension requirement, and that `with_payload` currently does not suppress payload. This report does not count those as new discoveries.

The corpus adds/corrects what the docs do not settle:

- fresh-install blank-key bypass despite “all APIs require API key”;
- server logs capture query-string API keys;
- wrong-dimension partial DB persistence and backfill poisoning;
- zero-id exact-vs-HNSW divergence;
- dead rollups/status enforcement and deletion retention;
- feature split mismatch;
- delete endpoint presence in 0.0.5 despite omission from the REST table;
- actual error contradictions: missing `vectors` is 500, dimension mismatch is 400, nonexistent upsert/search is 500 while GET is 404;
- ezyrag uses the HTTP API path and inherits its credential/network failure modes.
