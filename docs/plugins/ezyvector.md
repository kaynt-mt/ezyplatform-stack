# ezyvector

Vector collections and data management — embedded vector storage for the platform, backing ezyrag's `EZYVECTOR` service.

- **Marketplace version on core 1.6.1:** `0.0.5` (admin+web lanes) · **Verified:** 2026-11-30 on sandbox (no declared dependencies).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no vector data loaded or queried. Earlier artifact scan (83/93 top-level classes per lane) folded in where marked.
- **Maturity note:** `0.0.5` — young plugin; pilot required before production reliance.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Vector collections admin | ✅ routes | 2 admin API routes — collection management plus `PUT /api/v1/settings/collections`; admin UI has collection list, details, **point list**, **segment list** templates — collections decompose into segments and points |
| **Vector point operations on the web lane** | ✅ routes (runtime-verified 2026-11-30) | `PUT /ezyvector/collections/{collectionName}` + `/points`, `POST .../points/search`, `POST .../points/delete`, `GET /ezyvector/collections/{collectionName}` — **upsert / similarity-search / delete / read over HTTP on the web lane**, i.e. the embedded vector store is directly usable by web-side code without admin access. **All 5 confirmed registered in live web-server.log** |
| Own state | ✅ measured | 3 tables in information_schema, exactly matching artifact DDL: `ezyvector_collections`, `ezyvector_collection_segments`, `ezyvector_collection_points` — a three-level storage model (collection → segment → point) |
| Similarity-search implementation | 🫙 artifact | `WebEzyVectorSearchControllerService`, `EzyVectorService` classes exist; schema confirms per-collection configurable `distance` + `index_type` and segment-level `index_version` — real index architecture, but exact enum values (metrics/index algos) ❓ unextracted |
| Optimistic concurrency on points | ✅ schema | `version` column on points table |
| Scale | measured | 4 admin API routes; 83–93 top-level classes per lane — a deliberately small, self-contained store with no declared dependencies |

## Entity model — 3 tables (extracted 2026-11-30)

**`ezyvector_collections`** — the namespace: `id` PK, `name` (web routes address collections by name), **`vector_size` + `distance` + `index_type`** — the physics of the collection are configurable per collection (distance metric and index type are stored config, so multiple algorithms are anticipated — exact enum values ❓ unextracted), `points_count` rollup, free-form `config` text, status, timestamps.

**`ezyvector_collection_segments`** — partitions within a collection: `collection_id` logical parent, `segment_no` + `segment_type`, **`points_count` + `min_point_id`/`max_point_id` range bookkeeping + `index_version`** — segments are id-range-partitioned storage units with independent index versioning (consistent with a reindexable/compactable segment architecture à la Lucene — supports incremental index maintenance rather than whole-collection rebuilds).

**`ezyvector_collection_points`** — the vectors: composite-ish key (`collection_id` + `point_id`), **`vector mediumblob`** (raw vector bytes — dimension implied by the parent collection's `vector_size`), **`payload mediumtext`** (associated document/metadata — payload-bearing points, Qdrant-style), **`version`** (optimistic-concurrency versioning on points — answers the upsert-conflict question partially: versioning exists), status, timestamps.

Relationships: collections 1—N segments 1—N points, all by logical id reference (platform standard). Points carry their own versioning.

## Integration surfaces

- **Admin APIs:** 4 routes under `/ezyvector/api/v1/` — collection admin + settings.
- **Web APIs:** the full point-level surface (`/ezyvector/collections/{collectionName}` family) — the operational API other server-side code and authenticated clients use. Access-control posture (anonymous vs authenticated, per-collection scoping) ❓ unverified — security-relevant since vectors can embed sensitive content.
- **Admin UI:** collection details screens expose points and segments browsing — operators can inspect stored vectors directly.
- **Consumed as a service:** ezyrag's `EZYVECTOR` vector-database service is the primary consumer — retrieval pipelines reach these tables through ezyrag rather than calling ezyvector directly.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Backing store for ezyrag** | ezyrag's connection-properties route addresses `EZYVECTOR` as a vector-database service — this plugin is the zero-external-dependency vector store for the RAG pipeline. Both plugins together remove any need for Pinecone/Qdrant/etc. at small-to-medium scale |
| **Simpler/older sibling of ezyrag's vector machinery** | overlapping vocabulary (vector collections in both). Division of labor: ezyvector = storage engine, ezyrag = pipeline orchestration. Sites needing only embedding storage without the RAG pipeline can install ezyvector standalone (no declared dependencies) |
| **Scale ceiling unknown** | no benchmarking done — suitability beyond small collections is a build-time verification item, not a given |

## Known gaps + open questions

- **No vector data was loaded or searched** — route inventory only; correctness of `points/search` responses unverified.
- Vector dimensions/format, distance metric, indexing approach — all unextracted. These determine whether ezyvector is viable for real retrieval workloads or only small-scale use.
- Segment semantics (manual partitioning? automatic sharding?) — unverified.
- Whether ezyrag's EZYVECTOR adapter talks to these tables directly or through the web API — unverified (matters for deployment topology).
- Concurrency behavior under parallel writes (upsert conflicts, per-point locking) — unverified; relevant for bulk-ingestion design.
- Backup implications: vectors in MySQL are backup-covered by the standard data-backup plugin machinery, unlike an external vector store — an operational advantage of the embedded design, though unverified in practice.

## Evidence log — 2026-11-30

1. Installed ezyvector 0.0.5 on the sandbox compose project, activated, restarted; admin+web 200, migrations applied.
2. Route inventory: **4 admin API routes** from live admin-server.log — vector-collections 2, settings + settings/collections.
3. Tables: **3 `ezyvector_*` tables** in information_schema, matching artifact DDL exactly.
4. **Web-lane runtime registration verified 2026-11-30:** all 5 point-operation routes (`PUT /ezyvector/collections/{name}`, `PUT .../points`, `POST .../points/search`, `POST .../points/delete`, `GET /ezyvector/collections/{name}`) confirmed in live web-server.log — the artifact-scan inference is now runtime-backed.
5. Earlier artifact scan (supplemented): search controller service, entity classes, collection/point/segment admin templates.

[Back to the plugin index](README.md)

## Deep storage/auth boundary verification — 2026-12-07

Live sandbox evidence shows both real storage and operational inconsistency:

- `operations_hub` contains 3 `LIVE` point rows with payloads for operations consulting, customer support setup and workflow automation. Thus point persistence is real, not merely schema support.
- However `ezyvector_collections.points_count` and the mutable segment `points_count` both remain `0` despite those rows. Collection/segment cardinality rollups are stale or not maintained on this write path.
- Initial auth probes were misleading: a freshly saved API key still returned `401` immediately, but the **same key later worked without another restart**. The correct operational explanation is settings/cache propagation delay, not a proven cross-lane encryption mismatch. Treat the earlier encrypted-cache hypothesis as superseded.
- Real vector behavior is now verified: upserting point `10` with vector `[1,0,0]` persisted it, similarity search `[1,0,0]` returned exact matches with score `1.0`, `[0,1,0]` ranked the beta/customer-support point first, and delete with `{"points":[10]}` removed it from search results.
- Two upstream defects are now precise: including the documented request field `withPayload` (true or false) makes search fail deserialization/validation as `400 {"fields":"invalid"}`, while omitting it still returns payloads; and a wrong-dimension upsert returned `400 {"request":"invalid"}` **but still persisted** the invalid point `11` as `LIVE` — another partial-write defect.
- Delete requires `{"points":[id]}`; the guessed `{"ids":[id]}` shape correctly fails as `400 {"fields":"invalid"}`.
- Collection/segment cardinality remains inconsistent: `points_count` stayed `0` despite live point rows.

Conclusion: embedded vector similarity search is real and usable only with careful request-shape workarounds, but the API has material upstream defects: `withPayload` deserialization, partial persistence of invalid vectors, and stale cardinality rollups.
