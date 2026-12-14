# Ezyrag 0.0.7 deep dive — 2026-12-11

Verdict: **DONE_WITH_CONCERNS — not safe as an unattended production RAG/memory layer without compensating controls**. Ezyrag is real and much deeper than the earlier route inventory: it has a working embedding → chunk → vector-upsert → search pipeline, pluggable retriever/builder/chunker architecture, OpenAI embeddings, Qdrant/EzyVector adapters, and a socket-side EzyAI bridge. It is **not** a tenant-safe, transaction-safe or status-enforced knowledge boundary. The decisive runtime-proven risks are privileged credential redirection, draft/private content egress to embedding providers, cross-collection stale-vector divergence, broken default collection logic, backend-label mismatch, nontransactional residue, and provider-key log leakage. Its positive controls are real: admin authentication/feature gates, minimal vector payloads, content-hash embedding reuse, ciphertext-like secret storage in the sandbox, vector point deletion for normal chunk deletion, and controlled fake-provider end-to-end operation.

Independent-lane status: **No independent lane evidence exists**. Both child lanes were blocked by `out_of_quota`; this report is parent artifact + parent runtime evidence. Decisive claims are explicitly marked runtime-confirmed vs artifact-only.

Primary evidence files:

- [ezyrag-parent-artifact-crosscheck-2026-12-11.md](ezyrag-parent-artifact-crosscheck-2026-12-11.md) + [JSON matrix](ezyrag-parent-artifact-matrix-2026-12-11.json)
- [ezyrag-0.0.7-runtime-crosscheck-2026-12-11.md](ezyrag-0.0.7-runtime-crosscheck-2026-12-11.md) + [JSON matrix](ezyrag-0.0.7-runtime-matrix-2026-12-11.json)
- Official upstream 0.0.7 docs were read first. This report verifies/corrects them rather than re-narrating documented behavior as new findings.

## 1. Exact artifact identity and release delta

| Item | Exact evidence-backed fact |
|---|---|
| Marketplace latest | `0.0.7`, project id 87, package `com.youngmonkeys.ezyrag` |
| Zip | sha256 `712eabc5343147b2b35d9fc2a23b5a365ea1a05efa9542aa01d91bf6750a953b`; 41,266,093 bytes; 62 extracted files |
| Admin jar | 76 `.class`; sha256 `b51a117d535fefb88b4fc8b2acda53624bd774f4b3992ac48c088c3a6c75226a` |
| SDK jar | 120 `.class`; sha256 `159d23d8d1c8bd841a65be1cc49549cb960e565d2ccd89d5fccbeb9a0d9ded10`; identical across lanes |
| Socket jar | 35 `.class`; sha256 `88d8b2aca7c42e1ded1c8313fd7aeee31bf5347e2e6b7e42c462cc2fe58efeab` |
| Web jar | 45 `.class`; sha256 `bc3cf431bb6c743b3c24bd8512806ee45791e8e642841c1279bf16dd60afe8c3` |
| Tables | exactly 2 plugin-owned tables: `ezyrag_data_chunks`, `ezyrag_vector_collections`; metadata lives in core `ezy_data_meta` |
| Route census | **admin 25 unique method+URI routes = 19 API + 6 view**; web zero annotated routes |
| Socket metadata | `dependencies=ezyai`; admin/web metadata declare no dependencies despite direct ezyai/ezyarticle/ecommerce references |

The `0.0.6..0.0.7` upstream delta is mostly documentation, template compatibility hardening, a vector-collection ID sort fix and compile dependency bumps. It does not harden ingestion validation, authorization, lifecycle reconciliation or credential handling. Marketplace wording implying direct MySQL vector support is not supported by the artifact: `EmbeddingServiceName` contains only `OPENAI`; vector adapters are only `EZYVECTOR` and `QDRANT`. MySQL stores chunk text and serialized embeddings, but is not a vector-search adapter.

## 2. What the official docs already settled

The upstream 0.0.7 docs are unusually candid. They already state that:

- there is no distributed transaction across application DB, embedding provider and vector DB;
- trailing surplus-vector cleanup is incomplete;
- embedding reuse does not compare model/service/dimensions;
- collection status is not checked in ingestion/search;
- empty queries and invalid limits are not validated;
- score/payload are dropped from final knowledge context;
- vector ranking may not survive database retrieval order;
- semantic search does not merge/deduplicate same-source chunks;
- EzyAI integration fails open to an empty list;
- document/chunk authorization is the caller's responsibility.

Runtime confirmed several of these (inactive collection, empty/zero/negative limits, nontransactional residue). They are therefore **verified documented limitations**, not novel corpus discoveries. The corpus's added value is exact runtime proof plus additional defects and one documentation contradiction below.

## 3. Route/topology/auth boundary

Admin JSON routes live under `/ezyrag/api/v1` and split as: vector collections 7, vector database services 4, embedding services 3, data chunks/ingestion/search 4, settings 1. Admin views cover the module index, chunk list, embedding-service list/detail, vector-service list/detail and settings. Most are feature-gated by `rag`; settings by `settings_management`; module index by `ezyrag`. Runtime route logs matched this census.

Web has no annotated route. End-user access is intended through EzyAI/socket/chat integration, not a public REST retrieval API. This is a positive exposure reduction compared with a public vector-search endpoint, but it does not create per-user authorization inside retrieval.

`POST /chunk-data` and `POST /chunk-data/search` are privileged admin testing/management surfaces. Treat `rag` as a broad content-egress and vector-lifecycle capability, not a read-only operations role.

## 4. Collection lifecycle — decisive defects

Runtime confirms the artifact chain exactly:

1. Collection validation requires only nonblank service/name. Unknown services, zero vector size, bogus distance, bogus status and malformed URLs can persist.
2. `BOGUS/rtbogus` returned HTTP 200 and persisted without external creation.
3. `baseUrl:"bad-url"` returned HTTP 500 only **after** row persistence and default hijack.
4. `vectorSize:0`, `distance:"BOGUS_DISTANCE"` and `status:"BOGUS_STATUS"` persisted verbatim; Qdrant creation still hardcoded `Cosine`.
5. Arbitrary `BOGUS/no-such` was accepted as a default; direct search then failed 404 because no collection row existed.
6. Adding/updating collections overwrites the existing default because `setDefaultCollectionNameByVectorDbServiceNameIfAbsent` checks a double-prefixed nonexistent key. Runtime: adding a second collection replaced `rtmain` as QDRANT default.
7. The row's `vector_db_service` label is not authoritative. Runtime ingestion into a `BOGUS`-labeled collection used the globally configured QDRANT adapter and wrote points into fake Qdrant. Official docs warn that selected collection and active service must point to the same backend; the implementation does not enforce that invariant.
8. Qdrant URLs are raw string concatenation and collection `baseUrl` can override global connection configuration. Scheme/host/path validation is absent.
9. Collection deletion is internal-row-only. Runtime made no vector-backend delete call, left chunks in MySQL and left external points directly searchable. Orphaned chunk deletion then failed 404 because the missing collection row is required to resolve backend deletion.

Operational consequence: collection lifecycle is not a safe tenancy or retention boundary. Deleting a collection neither deletes embeddings nor guarantees chunks can later be removed through the API. Operators need reconciliation jobs comparing collection rows, chunk rows, core metadata and backend points.

## 5. Ingestion pipeline — working but nontransactional and privacy-unsafe

The pipeline works end-to-end with controlled fakes. TEXT ingestion created a published `KNOWLEDGE_DATA` post, normalized/chunked content, sent exact text to fake OpenAI, stored a serialized embedding, and upserted a vector point whose payload contained only `sourceType`, `sourceId`, `chunkIndex`. Minimal vector payload is a positive control: full text/metadata stayed in MySQL/core metadata rather than the vector store.

The transactional boundary is weak even beyond the documented no-distributed-transaction limitation:

- Direct TEXT creates the post **before** chunker/embedding/vector execution. Runtime invalid chunker `BOGUS_CHUNKER` returned HTTP 500 yet left a published `KNOWLEDGE_DATA` post with zero chunks.
- Draft post ingestion succeeded and sent draft-only text to the fake embedding provider.
- Private DELETED media ingestion succeeded and sent both metadata-derived text and file text to the fake provider.
- Thus ingestion is not merely “admin-only”; it is an operator-triggered provider-egress path for unpublished/private content. If embeddings are semantic derivatives, deletion afterward does not erase what the provider already received.

This is the most important privacy correction to a naive reading of the architecture. Do not ingest drafts, private media, personal data or regulated content into third-party embeddings unless the provider contract and retention/legal review permit it. Prefer redaction/allowlist ingestion and local/EzyVector embeddings when confidentiality matters.

## 6. Embedding reuse, stale vectors and a documentation contradiction

Official write-flow documentation says existing chunk records have collection refreshed during re-ingestion. Artifact and runtime refute that. `mergeToRagDataChunkEntity` copies content/hash/timestamp only, not `collection_id`.

Runtime sequence:

1. unchanged post re-ingested into a second collection;
2. no new embedding call occurred because hash matched;
3. the same chunk id was upserted into the second collection;
4. `collection_id` remained the first collection;
5. after editing the source and re-ingesting only into the second collection, the first collection still returned the old `zebra` vector with a higher score while the database chunk contained replacement text.

Therefore embedding reuse is positional and global per source, not per collection. It does not key by collection, model, service or dimension. Cross-collection replication can silently diverge, and database content no longer explains what each vector collection returns. Re-indexing requires explicit backend/vector reconciliation or forced embedding invalidation; merely re-running ingestion is not sufficient in all states.

Embeddings are stored as Java-serialized float arrays in `mediumblob` (`ACED0005` prefix runtime-confirmed). This is opaque to SQL inspection and not portable as a clean interchange format, though it does support reuse within the same Java runtime.

## 7. Query/search behavior — confirmations, not new discoveries

The direct admin endpoint embeds the query and returns `chunkId`, `score` and vector payload. Runtime confirms:

- inactive collection still ingests and searches;
- zero/negative `limit` values pass to the vector backend;
- empty query is embedded/searched;
- missing default collection returns 404 on the direct admin endpoint.

These were already documented as pipeline limitations. The important nuance is scope: direct admin search exposes score/payload, while final knowledge conversion drops score/payload. Do not cite score dropping as a defect of the direct endpoint.

The exact knowledge pipeline additionally uses retriever/builder components and can fail open in EzyAI. The pipeline does not enforce document- or chunk-level authorization. In multi-tenant use, semantic search can return chunks a caller cannot view unless the calling application filters collections/sources itself.

## 8. EzyAI/socket integration — strong architecture, incomplete end-to-end proof

The socket jar contains bridge classes under `org.youngmonkeys.ezyai` even though they belong to ezyrag. Those classes look up the sibling `ezyrag` plugin context at invocation time. Ezyai scans `org.youngmonkeys.ezyai`, and correct CLI startup flattens active plugin jars into one socket classpath. Artifact therefore strongly indicates the bridge is discoverable.

Runtime proves only the lower layers:

- socket is not started by default compose;
- manual startup without CLI-built plugin classpath fails with `ClassNotFoundException` for every plugin;
- correct CLI startup loads ezyrag in zone `chat` without plugin startup errors;
- an admin socket session can enter chat zone;
- `PLUGIN_INFO` returns ezyrag/ezyai/ezychat ids.

Exact invocation of `SocketEzyAIRagKnowledgeDataSource` or `SocketEzyAIRagSearchStrategy` through an actual EzyAI chat/tool flow remains **unverified**. Do not claim production-proven vector RAG chat from this deep dive. `rag_collection_name` is artifact-backed as a parameter, and ezyai profile metadata supports it by default, but runtime collection isolation through chat remains open.

## 9. Credential custody, redirection and logs

Positive controls: OpenAI/Qdrant keys are stored through the platform password-setting path and appeared ciphertext-like in `ezy_settings`; list/config responses do not need plaintext keys; controlled fake endpoints received exact fake credentials only.

Runtime-proven weaknesses:

1. A masked-key Qdrant update can preserve the existing credential while changing `baseUrl`. The next request hit a second controlled endpoint with the preserved fake key. This is privileged credential redirection available to anyone with the coarse `rag` feature and settings access path; it is not anonymous exfiltration.
2. Qdrant/EzyVector endpoint values are not scheme/host/private-range validated. Per-collection `baseUrl` can further override service-level connection configuration.
3. When real OpenAI was accidentally reached during controlled-setup debugging, the provider 401 body echoing the incorrect **fake** key was written to admin logs. With a real wrong key, the same provider response would make admin logs credential-bearing. Exceptions should sanitize provider response bodies.
4. OpenAI embedding endpoint is fixed to `https://api.openai.com/v1/embeddings`; unlike vector services there is no artifact-supported custom OpenAI base URL in 0.0.7.

Operational controls: restrict `rag` feature membership, egress-allowlist provider hosts, audit endpoint/baseUrl changes, rotate keys after operator changes, treat admin logs as secret-bearing after provider failures, and prefer explicit key rotation over reliance on masking.

## 10. Admin UI active-content boundary

Artifact candidates remain despite 0.0.7 template hardening:

- collection `status` is inserted unescaped into the edit onclick argument in the collection list;
- chunk `collectionName` is interpolated raw into row HTML;
- status/message interpolation depends on `getI18nMessage` behavior and is not uniformly output-encoded;
- bogus status values are accepted server-side, giving an operator-controlled string that reaches these templates.

Browser execution was not rehearsed, so this is **artifact-only stored-XSS candidate evidence**, not a runtime XSS claim. Treat collection names/statuses as untrusted active content until fixed or browser-verified.

## 11. Settings, chunker/extensibility and sparse writes

Defaults are `HIERARCHICAL`, `DATABASE`, `OPENAI`, `EZYVECTOR`, chunk size 600 and builder `DEFAULT`. Ezyrag reads some chunk separator constants from ezyai settings, a cross-plugin coupling not obvious from module metadata.

Runtime sparse settings `{}` returned 204 but wrote blank strings and integer zero. Always read/merge/send the complete object; never sparse-PUT.

Artifact-only hazards:

- invalid retriever/builder/chunker names fail only when used;
- invalid regex boundaries can crash ingestion;
- zero max chunk length can create a non-advancing split path and negative values can throw; the unsafe infinite-loop case was not executed;
- TEXT input is the only embedding input type accepted by the stock OpenAI adapter.

## 12. Migration, backup and rollback

Schema state is exactly two plugin-owned tables, both without foreign keys. `ezyrag_vector_collections` has unique `(vector_db_service,name)`; `ezyrag_data_chunks` has content, hash, positional index, collection id, embedding service and serialized embedding. Core `ezy_data_meta` is part of the real state even though not plugin-owned.

Fresh install produced a duplicate-column warning because `scripts.sql` already contains columns later added by `alter_data_chunk.sql`; final schema converged. There are no rollback/drop scripts. Upgrade rehearsal must therefore distinguish noisy-but-converged fresh installs from real older-schema upgrades.

Minimum safe backup set:

1. MySQL rows for both ezyrag tables;
2. core `ezy_data_meta` rows with `data_type='ezyrag_data_chunks'`;
3. relevant ezyarticle posts/products/media rows and uploaded files that were ingested;
4. external vector collections/points in Qdrant/EzyVector;
5. complete ezyrag settings metadata without printing plaintext secrets.

Rollback must restore those stores atomically. Restoring MySQL alone can resurrect chunks whose vectors were deleted externally or lose the association needed to delete orphaned vectors. Because embeddings and vectors may contain semantic derivatives of private content, retention/deletion policy must include provider-side data too, not only local tables.

## 13. Corrections to the pre-existing thin inventory

1. Old profile said no provider was called; this deep dive used controlled fake providers and runtime-verified the pipeline without real secrets.
2. Old profile said embeddings in MySQL make re-indexing migration-friendly; runtime corrects this: reuse is positional/global and can create cross-collection stale divergence.
3. Old profile treated Qdrant as a second backend correctly, but missed that execution ignores the collection row's service label and uses global service selection.
4. Old profile described collection lifecycle as route-level CRUD; runtime shows delete/create are nontransactional and not backend-consistent.
5. Old profile left socket integration unknown; runtime now proves plugin startup/visibility but still not end-to-end EzyAI retrieval invocation.
6. Old profile missed privacy egress for drafts/private media, credential redirection, key-bearing provider error logs, bogus enum/status persistence, sparse settings corruption and admin template active-content candidates.

## 14. What remains open

Registered in [../open-questions.md](../open-questions.md) as 347–353: exact EzyAI/socket invocation and collection isolation, missing-dependency startup behavior, malformed chunker regex/zero-length safety matrix, browser XSS matrix, real older-schema migration/reconciliation, product/localization ingestion privacy matrix, and upstream remediation contract for credential redirection/log sanitization/backend consistency.

## 14a. Post-publication EZYVECTOR transport correction — 2026-12-11

The follow-on ezyvector deep dive settled the adapter transport: ezyrag's `EZYVECTOR` service is an HTTP client to ezyvector `{baseUrl}/collections/...` and sends the configured key in an `api-key` header. Correct configuration created both sides in runtime. After ezyvector key rotation without an ezyrag settings update, ezyrag returned 401 but still persisted its local ACTIVATED collection row while no backing ezyvector collection existed. This strengthens — rather than changes — the nontransactional credential/lifecycle verdict above.

## 15. Bottom line

Ezyrag is a promising but young retrieval plugin whose official documentation is honest about many limitations. The runtime evidence shows the core pipeline works, but production use needs compensating controls before indexing sensitive content: strict `rag` role membership, provider egress allowlists, explicit content allowlisting/redaction, collection/backend consistency checks, reconciliation of MySQL/core metadata/vector stores, audit/rotation of credentials, sanitized logs, fixed execution-time EzyAI integration tests, and backup/rollback rehearsals covering all stores. Do not treat collection deletion, inactive status or post/media publication state as confidentiality controls in 0.0.7.
