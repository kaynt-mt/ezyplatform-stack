# ezyvector

Embedded vector collections and similarity search — the local vector store backing ezyrag's `EZYVECTOR` adapter.

- **Marketplace version on core 1.6.1:** `0.0.5` (admin+web lanes) · **Verified:** 2026-12-11 on the disposable sandbox.
- **Deep evidence:** [deep-dive](../research/ezyvector-deep-dive-2026-12-11.md) · [artifact cross-check](../research/ezyvector-parent-artifact-crosscheck-2026-12-11.md) · [runtime cross-check](../research/ezyvector-0.0.5-runtime-crosscheck-2026-12-11.md).
- **Independent-lane status:** none — child lanes blocked by `out_of_quota`; parent artifact/runtime evidence only.
- **Verdict:** **unsafe as an exposed or multi-tenant production vector database without compensating controls**. It is real vector storage/search, but not fail-closed, tenant-isolated, transaction-safe, erasure-complete or horizontally coherent.

## What is proven

| Capability | Status | Evidence |
|---|---|---|
| Collection create/read | ✅ runtime | `PUT/GET /ezyvector/collections/{name}`; existing collection creation does not update dimensions, matching docs |
| Point upsert/update | ✅ runtime | duplicate same-id upsert last-write-wins, version increments as a mutation counter |
| Cosine similarity search | ✅ runtime | exact direction score 1.0, orthogonal score 0.0; exact scan fallback and HNSW indexed path both exist |
| Point delete visibility | ✅ runtime | deleted point disappears from search and DB row is removed |
| Restart persistence | ✅ runtime | HNSW file reload preserves search behavior after restart |
| Admin inspection | ✅ runtime | collections/points/segments list APIs and views; inspected templates escape names/payloads |
| Ezyrag integration | ✅ runtime-corrected | ezyrag uses HTTP `/collections` API with `api-key` header, not direct DB access |

## Critical boundaries

1. **Fresh install is open.** Before the first API key is saved, absent presented key equals absent configured key and runtime unauthenticated create/upsert/search succeed. Configure a strong key before exposing web lanes.
2. **Query-string keys leak into logs.** `api-key`, `api_key` and `apikey` parameters authenticate, and runtime server logs captured the fake key plaintext. Use only `Authorization: Bearer` or `x-api-key`/`api-key` headers.
3. **One global all-powerful key.** No per-collection scope, read/write split, expiry, audit identity or rate limit. `settings_management` can view/copy the decrypted key in the admin page.
4. **IP allowlist depends on proxy hygiene.** A single spoofed `X-Forwarded-For` bypassed the loopback allowlist in sandbox. Strip untrusted forwarding headers at the edge; do not rely on the plugin parser alone.
5. **Rotation is eventually consistent.** Old keys can remain valid through the 15-second settings cache window after rotation.
6. **Sparse settings fail open.** Runtime proves `{}` preserves the key but clears a nonempty IP allowlist, silently disabling IP filtering. Never treat settings PUT as patch semantics.
7. **No collection lifecycle enforcement.** `INACTIVATED` does not block upsert/search; there is no collection delete/resize/status-transition API.
8. **Payload is always returned.** `with_payload:false` does not suppress payload; camel-case `withPayload` is rejected.

## Consistency and correctness boundaries

- Wrong-dimension upsert returns 400 **but persists the invalid row**. Backfill then fails repeatedly on that row and progress stalls, while HNSW build skips only the bad point.
- Point id zero is accepted and omitted ids silently deserialize to zero; runtime proves the resulting divergence: exact file fallback omits it as a tombstone, HNSW indexes and returns it.
- `version` is not optimistic locking; there is no `@Version` evidence. Concurrent/duplicate writes are last-write-wins.
- Rollups are dead in 0.0.5: collection/segment `points_count` remains 0, min/max point ids null, indexVersion 1 despite writes.
- Deletes remove DB rows/search visibility but retain vector bytes in `vectors.dat`; normal HNSW delete nodes remain serialized as deleted until a rebuild. There is no operator compaction or point-level byte-erasure API.
- Writes are nontransactional across MySQL, vector files and HNSW. Reconcile after failures.
- HNSW and write locks are JVM-local. Do not run multiple independent web writers and expect coherent vector state.

## Storage model operators must back up

MySQL rows contain metadata, plaintext JSON payload and Java-serialized original vectors. Filesystem state under `data/ezyvector/collections/<id>/segments/000001/` contains normalized vectors, point-id mappings/tombstones, backfill progress and HNSW graph. Deleted-node/vector residue persists. Backup/rollback must capture DB + settings + filesystem atomically; MySQL-only restore is incoherent.

## Safe-use checklist

1. Set a long random API key before exposing the web lane; verify unauthenticated requests fail.
2. Use header authentication only; block query-string key aliases at the reverse proxy if possible.
3. Strip/sanitize `X-Forwarded-For` at a controlled edge and restrict network access to trusted callers.
4. Restrict `rag`, `vector_database_management` and `settings_management` roles; understand their mismatch. Never sparse-PUT settings because omitted allowlist becomes empty.
5. Validate positive point ids, correct dimensions, batch/dimension/payload/search-limit caps in the calling service.
6. Treat every payload/vector as sensitive plaintext at rest in DB/files/index.
7. Reconcile DB rows, file slots, backfill progress and HNSW visibility after failures or migrations.
8. Do not represent deletion as privacy erasure until compaction/rebuild/erasure exists upstream.
9. Use a single writer/web replica unless upstream documents a multi-node architecture.
10. Rehearse backup/restore before production-like use.

## Integration notes

Ezyrag's EZYVECTOR adapter uses this web HTTP API. Correct configuration creates both sides, but stale credentials leave an `ACTIVATED` ezyrag row without the backing ezyvector collection. Use private HTTPS/trusted service-network base URLs and reconcile cross-plugin rows after failures.

## Evidence log — 2026-12-11

- Exact hashes/routes/schema/release delta: [artifact matrix](../research/ezyvector-parent-artifact-matrix-2026-12-11.json).
- Positive/negative runtime probes, file-byte inspection, restart and cleanup evidence: [runtime matrix](../research/ezyvector-0.0.5-runtime-matrix-2026-12-11.json).
- Full synthesis: [deep dive](../research/ezyvector-deep-dive-2026-12-11.md).

[Back to the plugin index](README.md)
