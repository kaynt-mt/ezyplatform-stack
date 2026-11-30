# ezyrag

RAG administration: vector collections, embedding services, vector-database services, data chunks — the retrieval half of the platform's AI pipeline.

- **Marketplace version on core 1.6.1:** `0.0.7` (admin+web+socket lanes) · **Verified:** 2026-11-30 on sandbox (socket lane depends on ezyai).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no embedding or LLM provider was called. Earlier artifact scan (170/142/129 top-level classes per lane) folded in where marked.
- **Maturity note:** `0.0.7` — young plugin; treat every feature as requiring a pilot before production reliance.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Vector collections** | ✅ routes | 6 admin API routes — collection lifecycle management; collections are the unit documents/chunks organize into |
| **Vector-database services** | ✅ routes | 4 admin API routes, including `PUT /vector-database-services/EZYVECTOR/connection-properties` **and `.../QDRANT/connection-properties`** — **Qdrant confirmed as a second built-in backend** alongside embedded EZYVECTOR; pluggable registry keyed by service name + per-service `set-as-default` + per-collection default binding (`{serviceName}/vector-collections/{collectionName}/set-as-default`) |
| Embedding services | ✅ routes | `GET /embedding-services/{serviceName}/model-names` — **per-service model catalogs queryable** — + `PUT .../settings` + `set-as-default` |
| **Embedding services** | ✅ routes | 3 admin API routes — pluggable embedding-provider registry (which providers ship: ❓ unverified) |
| Data chunks | ✅ routes | chunk listing/management + `POST` chunk-data ingestion endpoint — documents enter collections as chunks |
| Own state | ✅ measured | 2 tables in information_schema (artifact DDL: `ezyrag_data_chunks`, `ezyrag_vector_collections`) — chunk text/metadata local, vectors delegated to the configured vector-database service |
| Ingestion pipeline machinery | 🫙 artifact | notable packages `builder`, `chunker`, `cleaner` on all lanes — a document → clean → chunk → embed → store pipeline exists in code; stage behavior unverified |
| Scale | measured | 19 admin API routes; socket lane present (depends on ezyai), unexercised in dev compose |

## Entity model — 2 tables (extracted 2026-11-30)

**`ezyrag_vector_collections`** (10 cols) — collection registry: `id` PK · **`vector_db_service`** (which backing store: EZYVECTOR/QDRANT/…) · `name`/`display_name` · **`base_url`** (external store endpoint — empty for embedded) · `vector_size` + `distance` (collection physics, mirroring the backing collection) · status, timestamps.

**`ezyrag_data_chunks`** (10 cols) — chunked source data: composite-ish key `id` PK · **`source_type` + `source_id`** — polymorphic source references (chunks point back at whatever entity they were extracted from — posts, products, any content type) · `collection_id` logical parent · **`embedding_service`** (which embedding model produced the vector — multi-model collections possible) · `chunk_index` (ordering within source) · **`content` mediumtext + `content_hash` char(128)** — content-addressable storage: hash enables dedup/re-embedding detection · **`embedding` mediumblob** — the vector itself stored in MySQL alongside content.

Architectural significance: embeddings are stored **in the chunk rows** (not only in the vector store), so re-indexing into a different vector backend doesn't require re-embedding — a migration-friendly design. The vector store is then a search index over these embeddings.

## Integration surfaces

- **Admin APIs:** 19 routes under `/ezyrag/api/v1/` — collections, vector-database services (incl. connection-properties per service), embedding services, data-chunk ingestion.
- **Admin UI:** menus for data-chunks, embedding-services, vector-database-services + collection add/details/list templates.
- **Socket plugin:** entry loader present; artifact scan records the zone as `chat` — meaning retrieval handlers plug into the shared chat socket zone alongside ezyai's handlers (zone semantics unverified — no socket service in dev compose).

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Depends on ezyai (socket lane)** | the socket plugin declares ezyai — ezyrag plugs its retrieval into ezyai's knowledge-search tool handlers: chat (ezychat) → AI service (ezyai) → knowledge tools → vector retrieval (ezyrag) |
| **Uses ezyvector as the built-in vector store** | the `EZYVECTOR` service key in the connection-properties route ties the two plugins: ezyvector supplies collection/segment/point storage; ezyrag orchestrates embedding and retrieval over it. Both must be installed for the zero-external-dependency RAG setup |
| **Embedding providers** | pluggable service registry — an external embedding API (OpenAI-compatible etc.) is the realistic production configuration; the built-in path is ❓ unverified |
| **Completes the ezyai pipeline** | ezyai alone is chat+skills with no memory; ezyrag supplies retrieval — together they are the platform's answer to "chatbot over my own content" without custom code |

## Known gaps + open questions

- **No end-to-end ingestion verified:** no document was chunked, embedded, stored, or retrieved. Route inventory only.
- Which embedding providers are supported out of the box — registry exists, provider catalog ❓ unknown.
- Which vector stores besides `EZYVECTOR` are implemented (artifact scan hints at pluggability; external-store adapters unverified).
- The chunker/cleaner stage semantics (chunk size, overlap, format support — jsoup ships in ezyai's socket lane, suggesting HTML ingestion somewhere in the stack) — unverified.
- How retrieval results return to a chat session (synchronous tool call? streaming?) — the socket-zone integration shape is unverified.
- Whether chunk ingestion enforces embedding dimensions per collection or tolerates mixed vectors — unverified, matters for multi-collection design.
- Relationship version skew risk: ezyrag 0.0.7 and ezyvector 0.0.5 are both young; compatibility of the EZYVECTOR service contract unverified beyond co-installation success.

## Evidence log — 2026-11-30

1. Installed ezyrag 0.0.7 on the sandbox compose project, activated, restarted; admin+web 200, migrations applied.
2. Route inventory: **19 admin API routes** from live admin-server.log — families: vector-collections 6, vector-database-services 4, embedding-services 3, data-chunks + chunk-data POST, settings.
3. Tables: **2 `ezyrag_*` tables** in information_schema, matching artifact DDL exactly.
4. Earlier artifact scan (carried forward): builder/chunker/cleaner packages on all lanes; `RagDataChunkService`, `RagEmbeddingService` classes; socket entry loader in zone `chat`.

[Back to the plugin index](README.md)
