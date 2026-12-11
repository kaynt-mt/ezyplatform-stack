# Ezyrag 0.0.7 parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent lane evidence exists because child-session creation was blocked by `out_of_quota`. Machine-readable matrix: [ezyrag-parent-artifact-matrix-2026-12-11.json](ezyrag-parent-artifact-matrix-2026-12-11.json).

## Artifact identity

- Zip sha256 `712eabc5343147b2b35d9fc2a23b5a365ea1a05efa9542aa01d91bf6750a953b`, size 41,266,093 bytes, 62 extracted files.
- Jar hashes/class counts: admin plugin `b51a117d535fefb88b4fc8b2acda53624bd774f4b3992ac48c088c3a6c75226a` / 76 `.class`; SDK `159d23d8d1c8bd841a65be1cc49549cb960e565d2ccd89d5fccbeb9a0d9ded10` / 120 `.class`; socket plugin `88d8b2aca7c42e1ded1c8313fd7aeee31bf5347e2e6b7e42c462cc2fe58efeab` / 35 `.class`; web plugin `bc3cf431bb6c743b3c24bd8512806ee45791e8e642841c1279bf16dd60afe8c3` / 45 `.class`. The SDK jar is identical across lanes.
- Marketplace project id 87, package `com.youngmonkeys.ezyrag`, Java package `org.youngmonkeys.ezyrag`, latest visible `0.0.7`.
- Socket `module.properties` declares `dependencies=ezyai`; admin/web declare none even though bytecode references ezyai/ezyarticle/ecommerce SDK classes. Missing-dependency failure mode remains open.

## Release delta

Upstream `0.0.6..0.0.7` is narrow: new component/write/query documentation, template compatibility hardening, vector-collection ID sort correction, and compile dependency bumps. It does **not** harden ingestion validation, authorization, lifecycle reconciliation or credential egress. Marketplace text implying direct MySQL vector search is not supported by the artifact: embedding services only include `OPENAI`; vector adapters only include `EZYVECTOR` and `QDRANT`.

## Route/module census

Exact census: **25 unique admin method+URI routes = 19 API + 6 view**. Web lane has **zero annotated routes**. Most API/view controllers are behind `rag`; settings behind `settings_management`; module index behind `ezyrag`. Runtime route logs matched the same admin API set.

The API split is: vector collections 7, vector database services 4, embedding services 3, chunks/ingestion/search 4, settings 1. Admin views cover module index, chunk list, embedding-service list/detail, vector-service list/detail, and settings.

## Decisive artifact findings

1. `AdminRagVectorCollectionValidator` validates only nonblank `vectorDbService` and `name`; service existence, vector size, distance, status, URL shape, uniqueness side effects and backend reachability are not validated.
2. `setDefaultCollectionNameByVectorDbServiceNameIfAbsent` builds a full setting key and then passes that key into a method expecting a service name. The existence lookup reads a double-prefixed nonexistent key, so every add/update overwrites the default.
3. `EzyRagClient` resolves vector and embedding services from global runtime settings, not `collection.vector_db_service`; a collection row's service label is not authoritative in ingestion/search.
4. `mergeToRagDataChunkEntity` updates content/hash/timestamp only, not `collection_id`. This contradicts official documentation saying collection is refreshed during re-ingestion.
5. Embedding reuse depends on positional source key + same hash + any stored embedding. It does not compare collection, embedding service, model or dimension.
6. Qdrant creation hardcodes `Cosine` even when the row contains another distance; URL formation is raw `baseUrl + "/collections/" + name` concatenation. Per-collection `baseUrl` overrides global connection properties.
7. Masked vector-service API keys are preserved while baseUrl can be changed. This is the same credential-redirection class as ezyai, limited here to vector database connection settings.
8. TEXT ingestion creates a published `KNOWLEDGE_DATA` post before invoking the pipeline. Failure afterward leaves the published post.
9. Post/media loaders do not enforce publication/public/deleted state before content enters the embedding pipeline.
10. Collection deletion removes only the collection row. Chunk deletion needs the collection row to resolve vector deletion and does not clean `ezy_data_meta` rows.
11. Direct slug/product-code lookup reads chunk rows/metadata by identifier without collection scoping or document/chunk authorization. Runtime invocation through EzyAI/socket remains unproven.
12. Socket bridge classes are physically inside the ezyrag socket jar under `org.youngmonkeys.ezyai`; ezyai scans `org.youngmonkeys.ezyai` and the CLI starts socket plugins on a flattened classpath. This makes registration architecturally plausible/strongly indicated, but exact knowledge invocation is not runtime-proven.
13. Admin templates still have active-content candidates: collection status is inserted unescaped into an edit onclick argument, chunk `collectionName` is raw HTML in row construction, and status/message interpolation is not uniformly escaped. Browser execution was not rehearsed.
14. Fresh `scripts.sql` already contains columns that `alter_data_chunk.sql` later adds, producing noisy duplicate-column migration errors before convergence. No rollback/drop scripts exist.

## Boundary with official documentation

The 0.0.7 official docs already document many limitations: no distributed transaction, obsolete vector points not deleted in trailing cleanup, embedding reuse not keyed by model/dimensions, inactive collection status not enforced, empty query/invalid limit not validated, no score threshold/filter/rerank, ranking order uncertain, no document/chunk authorization, and EzyAI fail-open empty results. This cross-check does not count those as new discoveries. The corpus adds runtime verification and the additional/corrected defects above — especially default overwrite, global-service mismatch, stale cross-collection reuse, collection-delete/orphan behavior, provider-content privacy, credential redirection/log leakage, and the documentation contradiction on `collection_id` refresh.
