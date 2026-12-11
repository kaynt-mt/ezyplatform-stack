# Ezyvector 0.0.5 runtime cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS PARENT-ONLY**. No independent lane evidence exists because child lanes were blocked by `out_of_quota`. Machine-readable matrix: [ezyvector-0.0.5-runtime-matrix-2026-12-11.json](ezyvector-0.0.5-runtime-matrix-2026-12-11.json). Runtime used only fake keys/fixture vectors in the disposable sandbox; no real credential or personal data was used.

## Positive controls

1. Install/activation succeeded. Runtime logs matched exactly 5 web routes and the admin API/view census.
2. With a configured key, `api-key` header, `x-api-key` header and Bearer token all succeeded; no key failed 401. Header-authenticated requests did not put the key in request parameters.
3. Cosine behavior is real: exact direction scored `1.0`, orthogonal vectors scored `0.0`, duplicate same-id batch upsert ended as one row at version 2 with the second payload.
4. Search survived container restart through the persisted HNSW index. A deleted point stayed hidden after restart.
5. `GET` for a nonexistent collection returned clean 404 `{"vectorCollection":"notFound"}`.
6. Existing-collection recreate returned 200 but retained the original vector size, matching official docs.
7. API key setting rows were ciphertext-like in the sandbox.
8. Admin list templates inspected/rendered through escaped HTML construction for collection names/payloads.
9. Ezyrag's EZYVECTOR adapter created an ezyvector collection through the HTTP API when correctly configured.

## Runtime-confirmed defects and boundaries

### Authentication, credential custody and network position

1. **Fresh install is open.** Before any API key was saved, unauthenticated create collection, upsert and search all returned HTTP 200. The validator's null/null equality is not hypothetical.
2. Query parameters `api-key`, `api_key` and `apikey` are all accepted. Sandbox runtime logs wrote the fake key plaintext in `web-server.log` and `web-console.log`. Treat query-key use as credential leakage even though official docs mention the parameter option.
3. Initial key save worked immediately because cache miss falls back to DB. Rotation did **not**: immediately after rotation the old key still returned 200 and the new key 401; after 16 seconds the inverse held. Expect at least the configured 15-second cache refresh window plus scheduling slack.
4. With allowlist `127.0.0.1`, a correct-key request without XFF failed 401 `clientIp:notAllowed`; a single spoofed `X-Forwarded-For: 127.0.0.1` succeeded in the sandbox. Exact multi-header behavior is entangled with core Jetty/proxy handling, but IP allowlists must not be treated as proof against spoofed forwarding headers unless the edge/proxy chain is controlled.
5. IPv4 exact/CIDR/range parsing exists artifact-side; IPv6 is not supported by this parser.
6. **Sparse settings fail open.** A supplemental runtime probe seeded `127.0.0.1` in the allowlist and then sent `{}` to the settings endpoint. It returned HTTP 204, preserved the encrypted key, and rewrote `ezyvector_vector_collections_allowed_ips` to empty. Empty means no IP filtering, so sparse writes silently weaken network control.

### Collection and point validation

7. Missing `vectors` returned HTTP 500 `java.lang.NullPointerException` because the validator fails to throw its accumulated error in that branch.
8. Zero/negative size and bogus distance returned clean 400; lowercase `cosine` was accepted and persisted lowercase.
9. Wrong-dimension upsert returned HTTP 400 `{"request":"invalid"}` but still persisted a `LIVE` row. The admin API displayed that row as vectorSize 2 inside a size-3 collection.
10. Empty/missing point vectors and empty point arrays returned clean 400. Negative point id returned 500 `PersistenceException` because schema is unsigned. Point id **zero** returned 200.
11. Point id zero creates index-dependent correctness: exact file fallback omitted it, while the asynchronously rebuilt HNSW returned it with payload. This is a direct runtime contradiction between fallback and indexed search.
12. Nonexistent collection behavior differs by operation: GET is clean 404; upsert/search returned 500 `java.lang.IllegalStateException`.
13. Collection metadata with vector size 100000 was accepted. Search limit 100000 on a tiny collection succeeded. No upper-bound conclusion is safe beyond the artifact evidence; deliberately destructive memory probes were not run.

### Payloads, deletion, storage and consistency

14. Snake-case `with_payload:false` still returned payload, as official docs already state. Camel-case `withPayload` is rejected as unknown fields. Payload suppression does not exist.
15. Delete requires positive ids and physically removes DB rows. Runtime file inspection directly confirmed vector bytes remain in `vectors.dat` and zero tombstones in `point_ids.dat`; source evidence proves the normal delete path marks HNSW nodes deleted and serializes them, with unchanged file size consistent with retention. Deletion is visibility removal, not byte erasure/compaction.
16. Collection/segment `points_count` stayed zero, min/max point ids stayed null and indexVersion stayed 1 after multiple writes/deletes.
17. A manually `INACTIVATED` collection still accepted upsert and search. There is no web/API collection delete or status-transition lifecycle.
18. Backfill progress stayed at row id 2 once a wrong-dimension row id 3 existed. Logs showed repeated `Vector dimension mismatch` backfill failures on subsequent searches/writes, while HNSW build logged a skip for only that bad point and continued.
19. File layout and encoding were directly verified: sparse little-endian float32 `vectors.dat`, little-endian int64 `point_ids.dat`, 8-byte `backfill.progress`, and `hnsw.dat` beginning with magic `EZHW`/version 1.
20. Exact fallback and indexed search are not semantically identical beyond approximation: exact scan ignores point ids <=0, HNSW does not; HNSW retains deleted nodes internally while exact scan ignores zeroed slots.

### Ezyrag integration

21. Ezyrag's EZYVECTOR adapter is an HTTP client, not direct DB/service access. It sends `api-key` as a header and appends `/collections/...` to the configured base URL.
22. Positive control: configured with the correct fake key and internal base URL, ezyrag collection creation returned 200 and created both the ezyrag row and ezyvector collection.
23. Negative control: after rotating the ezyvector key without updating ezyrag, ezyrag returned 401 but still persisted its local collection row as `ACTIVATED`; no ezyvector collection existed. This cross-plugin lifecycle is nontransactional.
24. Because ezyrag can be pointed at arbitrary base URLs by privileged settings, use HTTPS/private trusted network paths and rotate keys after endpoint/operator changes.

## Cleanup verification

All fixture rows were removed from `ezyvector_collections`, `ezyvector_collection_points`, `ezyvector_collection_segments`; ezyrag rows `vragit`/`vragunauthorized` and fake ezyrag/ezyvector settings were deleted. `/app/ezyplatform/data/ezyvector` was removed. Ezyvector admin/web plugins were deactivated and the sandbox restarted. Post-cleanup verification: admin HTTP 302, web HTTP 200, ezyvector probe route HTTP 404, all fixture DB counts zero, fixture filesystem tree absent. After the supplemental sparse-settings proof, the additional fake key/allowlist rows were deleted, admin plugin deactivated again, and settings count verified zero with admin 302/web 200.
