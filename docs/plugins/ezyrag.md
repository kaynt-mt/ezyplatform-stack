# ezyrag

RAG administration and retrieval integration: vector collections, embedding services, vector-database services, chunk ingestion/search, and the socket-side bridge into EzyAI.

- **Marketplace version on core 1.6.3:** `0.0.7` (admin+web+socket lanes) · **Deep dive:** [../research/ezyrag-deep-dive-2026-12-11.md](../research/ezyrag-deep-dive-2026-12-11.md) · **Verified:** 2026-12-11 with controlled fake embedding/vector providers, no real secrets.
- **Verdict:** **unsafe as an unattended production RAG/memory layer without compensating controls**. The pipeline works end-to-end, but collection lifecycle is nontransactional, draft/private content can egress to embedding providers, collection/backend consistency is not enforced, cross-collection embeddings can go stale, and credential handling has redirection/log-leakage boundaries.
- **Independent cross-check:** none — child lanes were blocked by `out_of_quota`; decisive claims distinguish parent artifact evidence from parent runtime evidence.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Vector collection management | ⚠️ runtime-corrected | 7 admin API routes exist and basic create/list/delete work, but unknown services, zero vector size, bogus distance/status and malformed URLs can persist; create is DB-first/nontransactional; delete is internal-row-only |
| Vector-database services | ⚠️ runtime-corrected | Qdrant and EzyVector adapters exist. Runtime proves the execution path uses the **global configured service**, not the collection row's `vector_db_service` label |
| Embedding services | ✅ controlled runtime | OpenAI adapter works against a controlled fake endpoint; only `OPENAI` exists artifactually. Default model fallback/error handling is narrow |
| Chunk ingestion | ⚠️ runtime-corrected | End-to-end ingestion works, but TEXT creates a published post before pipeline execution; invalid chunker failure leaves published residue; DRAFT post and private DELETED media content were sent to the fake embedding provider |
| Vector search | ⚠️ runtime-corrected | Direct admin search returns `chunkId`, score and payload. Inactive status is not enforced; zero/negative limits pass through; empty query is embedded/searched |
| Embedding reuse | ⚠️ runtime-corrected | Hash-based reuse avoids provider calls, but it is positional/global per source rather than collection/model/service/dimension-scoped; runtime proved cross-collection stale-vector divergence |
| EzyAI/socket bridge | 🫙 partial runtime | Correct CLI socket startup loads ezyrag in chat zone and plugin info is visible; exact end-to-end EzyAI chat/tool invocation remains unverified |
| Credential custody | ⚠️ runtime-corrected | Keys use password settings/masking positive controls, but masked-key endpoint mutation can redirect the preserved key to a new vector endpoint; provider error responses can make logs key-bearing |
| Own state | ✅ measured | exactly 2 plugin-owned tables plus core `ezy_data_meta`; external vector backend state is mandatory for backup/consistency |

## Complete endpoint inventory

**Counting convention:** exact method+URI. **25 unique admin routes = 19 API + 6 view**. Web lane: **zero annotated routes**. Runtime admin route logs matched the API census.

### Admin API — `/ezyrag/api/v1/` (19)

**Vector collections (7)**

| Method+Path | Purpose / corrected behavior |
|---|---|
| `GET /vector-collections` | paginated collection list |
| `POST /vector-collections/add` | create row then try backend create; validation is minimal and failure can leave row/default residue |
| `GET /vector-collections/{id}` | collection detail |
| `PUT /vector-collections/{id}` | update row then try backend create; also overwrites default because if-absent check is broken |
| `DELETE /vector-collections/{id}` | **internal row only** — no backend delete, no chunk cleanup |
| `PUT /vector-collections/{id}/activate` | set `ACTIVATED` |
| `PUT /vector-collections/{id}/deactivate` | set `INACTIVATED`; runtime proves this does not block ingestion/search |

**Vector-database services (4)**

| Method+Path | Purpose / corrected behavior |
|---|---|
| `PUT /vector-database-services/EZYVECTOR/connection-properties` | configure EzyVector endpoint/key |
| `PUT /vector-database-services/QDRANT/connection-properties` | configure Qdrant endpoint/key; masked-key update can preserve key while redirecting endpoint |
| `PUT /vector-database-services/{serviceName}/set-as-default` | choose global runtime adapter; this global choice drives ingestion/search even when a collection row names another service |
| `PUT /vector-database-services/{serviceName}/vector-collections/{collectionName}/set-as-default` | set default collection; arbitrary missing names are accepted |

**Embedding services (3)**

| Method+Path | Purpose / corrected behavior |
|---|---|
| `GET /embedding-services/{serviceName}/model-names` | model catalog; OpenAI positive control passed against fake server, invalid names can produce upstream 500/NPE behavior |
| `PUT /embedding-services/{serviceName}/settings` | OpenAI key/model settings |
| `PUT /embedding-services/{serviceName}/set-as-default` | choose global embedding adapter |

**Data chunks / ingestion / search (4)**

| Method+Path | Purpose / corrected behavior |
|---|---|
| `GET /data-chunks` | paginated chunk list |
| `DELETE /data-chunks/{id}` | normal path deletes backend point then DB row; core metadata remains; orphaned chunks can become undeletable if collection row is missing |
| `POST /chunk-data` | ingestion into selected/default collection; no publication/private-media guard before provider egress |
| `POST /chunk-data/search` | direct vector search over default collection; returns score/payload, unlike final knowledge context |

**Settings (1)**

| Method+Path | Purpose |
|---|---|
| `PUT /settings` | chunker/retriever/builder/chunk-size settings; sparse writes are destructive |

### Admin views (6) and web lane

Admin views cover module index, chunk list, embedding-service list/detail, vector-database-service list/detail, and settings. The web plugin registers zero routes; end-user retrieval is intended through socket/EzyAI rather than REST.

## Entity model

**`ezyrag_vector_collections`** — collection registry: `id`, `vector_db_service`, `name`, `display_name`, `base_url`, `vector_size`, `distance`, `status`, timestamps. Unique key `(vector_db_service,name)`; no foreign keys.

**`ezyrag_data_chunks`** — chunk content: `id`, polymorphic `source_type/source_id`, `collection_id`, `embedding_service`, one-based `chunk_index`, full `content`, `content_hash`, Java-serialized `embedding` mediumblob, timestamps. No foreign keys. Runtime confirmed serialized embeddings begin with `ACED0005`.

**Core metadata** — chunk title/slug/dataUrl/product metadata lives in `ezy_data_meta` with `data_type='ezyrag_data_chunks'`. Normal chunk deletion does not clean these rows.

**External vector state** — vector points use the same id as the chunk and payload only `sourceType/sourceId/chunkIndex`. This minimal payload is a positive privacy control, but it also means backend state cannot be fully interpreted or reconciled without MySQL/core metadata.

## Integration surfaces

- **EzyAI:** ezyrag supplies a `KnowledgeDataSource` and high-priority `KnowledgeSearchStrategy`; `rag_collection_name` is artifact-backed. Exact chat/tool invocation remains unverified.
- **Socket:** socket plugin depends on ezyai and loads in zone `chat` only when started through the CLI with generated plugin classpath. Manual startup without that classpath produces plugin `ClassNotFoundException`s.
- **EzyArticle/ecommerce/media:** post/product/media loaders ingest content. Runtime proves draft posts and private/deleted media are not blocked before provider egress.
- **Vector backends:** Qdrant and EzyVector only. MySQL stores serialized embeddings but is not a vector-search adapter. **2026-12-11 correction/addition:** the EZYVECTOR adapter is an HTTP client to ezyvector `/collections` using an `api-key` header, not direct DB/service access; stale credentials can leave an ezyrag row without the backing ezyvector collection.

## Security/privacy notes for operators

1. Treat `rag` as a sensitive provider-egress and lifecycle capability, not a read-only admin feature.
2. Do not index drafts, private media, personal data or regulated content into third-party embeddings unless provider retention/legal terms permit it.
3. Restrict/audit Qdrant/EzyVector endpoint changes; rotate keys after operator or endpoint changes.
4. Treat admin logs as credential-bearing after provider authentication failures because provider error bodies may echo incorrect keys.
5. Do not rely on collection `INACTIVATED`, collection deletion, or the collection row's service label as enforcement/retention boundaries.
6. Reconcile MySQL chunks, core metadata and external vector points after failures, collection deletion, re-ingestion or rollback.
7. Treat collection names/statuses as untrusted active content in admin templates until the artifact-only stored-XSS candidates are browser-tested/fixed.

## Migration/backup/rollback essentials

Backup atomically: both ezyrag tables, core chunk metadata, source posts/products/media/files, complete settings metadata, and external vector collections. MySQL-only rollback is incoherent because vectors and embeddings live across systems. Fresh install migration emits duplicate-column noise but converges; no rollback scripts exist.

## Evidence log — 2026-12-11

1. Exact zip/jar hashes/class counts and upstream diff recorded in the parent artifact matrix.
2. Runtime installed ezyrag 0.0.7 and dependency closure in the disposable sandbox; route census matched artifact.
3. Controlled fake OpenAI/Qdrant providers proved model catalog, authenticated embedding/upsert/search/delete behavior without real secrets.
4. Runtime probes proved default overwrite, unknown/bogus collection persistence, malformed-URL partial write, global-service mismatch, inactive search/ingestion, draft/private provider egress, stale cross-collection embeddings, deletion/orphan residue, sparse settings corruption, credential redirection and provider-error log leakage.
5. Cleanup verified zero fixture rows/settings; fake servers/processes, hosts override, fake CA and socket state were removed/restored.

[Back to the plugin index](README.md)
