# Ezyrag 0.0.7 runtime cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS PARENT-ONLY**. No independent lane evidence exists because child lanes were blocked by `out_of_quota`. Machine-readable matrix: [ezyrag-0.0.7-runtime-matrix-2026-12-11.json](ezyrag-0.0.7-runtime-matrix-2026-12-11.json). Runtime used only controlled fake provider credentials/endpoints in the disposable sandbox; no real provider secret or real personal data was used.

## Positive controls

- Install/activation completed for admin/web/socket lanes with the dependency closure ezyai/ezychat/graphql/ezyarticle/ecommerce. Runtime route logs matched the artifact census.
- A controlled fake OpenAI-compatible endpoint returned `text-embedding-3-small` and `text-embedding-3-large`; the embedding request carried the exact fake bearer credential.
- Valid collection creation returned HTTP 200, persisted the row and issued authenticated fake-Qdrant `PUT /collections/{name}` with the requested vector size. Qdrant creation used `Cosine` even where the row later contained another distance.
- Direct admin search returned `chunkId`, similarity `score` and payload. This endpoint is richer than final EzyAI knowledge context; the documented score/payload dropping happens after retrieval/building, not in this admin test endpoint.
- Normal chunk deletion returned 204, called fake-Qdrant `points/delete` with the chunk id and removed the chunk row.
- Java serialized embeddings were observable in `mediumblob` with prefix `ACED0005`; runtime exact prefix matched artifact inference.

## Runtime-confirmed defects and boundary failures

### Collection validation/defaulting/backend selection

1. Adding a second valid collection changed the QDRANT default from the first collection to the second. This confirms the broken double-prefixed if-absent check.
2. `BOGUS/rtbogus` returned HTTP 200 and persisted even though no such vector service exists; no external create happened at add time.
3. `baseUrl:"bad-url"` returned HTTP 500 `MalformedURLException` **after** row persistence and after the default had been hijacked to the bad collection.
4. `vectorSize:0`, `distance:"BOGUS_DISTANCE"` and `status:"BOGUS_STATUS"` persisted verbatim; fake Qdrant still received a create body with size 0 and hardcoded `Cosine`.
5. Arbitrary `BOGUS/no-such` was accepted as a service default with HTTP 204. Direct search then returned 404 `defaultVectorCollection` because the collection row did not exist.
6. Ingestion into the `BOGUS`-labeled collection used the globally configured QDRANT adapter anyway and wrote vector points into fake Qdrant `rtbogus`. The row's `vector_db_service` label is therefore not the execution backend.

### Ingestion, privacy and lifecycle

7. TEXT ingestion returned 204, created a published `KNOWLEDGE_DATA` post, sent the exact chunk text to fake OpenAI and upserted a vector point whose payload contained only `sourceType`, `sourceId`, `chunkIndex`.
8. Invalid chunker `BOGUS_CHUNKER` ingestion returned HTTP 500 `IllegalStateException` but still left a published `KNOWLEDGE_DATA` post with zero chunks.
9. A DRAFT post was ingestible; its draft-only sentence was sent to the fake embedding provider.
10. A private DELETED media row was ingestible; both metadata-derived text and file text were sent to the fake embedding provider. This is provider egress before publication/confidentiality enforcement.
11. Re-ingesting unchanged content into a second collection made no new embedding call and upserted the same chunk id there, but `collection_id` stayed on the first collection.
12. After editing the source and re-ingesting only into the second collection, the first collection still scored the old `zebra` vector higher while the database chunk contained replacement text. This is concrete cross-collection stale-vector divergence and attribution inconsistency.
13. Collection deletion returned 204 but made no vector-backend call and did not delete chunks. Orphaned vectors remained directly visible in the fake backend.
14. Orphaned chunk deletion returned 404 `vectorCollection:notFound` because the collection row was missing; the row remained. Normal chunk deletion did not remove `ezy_data_meta` rows.

### Search/query validation and status enforcement

15. An `INACTIVATED` collection accepted ingestion and returned search results. This runtime-confirms the official documented non-enforcement.
16. `limit=0` and `limit=-1` were forwarded to the vector backend without validation; the fake backend returned implementation-defined slices. Empty query was embedded/searched rather than rejected. These confirm documented limitations; they are not new upstream discoveries.

### Credential custody and egress

17. A masked-key Qdrant settings update changed only `baseUrl` while preserving the stored fake key. The next collection creation hit a second controlled fake endpoint with the exact preserved fake credential. This is runtime proof of privileged credential redirection for vector service settings.
18. Before the controlled interception was correct, a real OpenAI 401 response was logged including the incorrect **fake** key text. The mechanism would expose real incorrect keys in admin logs whenever the provider echoes them. Treat admin logs as credential-bearing after provider failures.
19. Secret settings in `ezy_settings` were ciphertext-like values in the sandbox, but masking/encryption does not mitigate endpoint redirection or provider-response log leakage.

### Socket/EzyAI integration

20. Socket startup is not part of compose startup. Correct startup requires `.runtime/socket/info.txt` and CLI-generated plugin classpath; manual startup without that classpath produced `ClassNotFoundException` for every plugin.
21. With correct CLI startup, ezyrag loaded in zone `chat` without plugin startup errors. An admin socket session could enter the chat zone and `PLUGIN_INFO` returned ezyrag/ezyai/ezychat plugin ids.
22. Exact invocation of the ezyrag `KnowledgeDataSource`/search strategy through an EzyAI chat or tool flow remains **unverified**. Do not claim end-to-end vector RAG in chat from this evidence.

## Cleanup verification

After probes, fixture collections/chunks/posts/media/meta/settings counts were all zero. The fake OpenAI/Qdrant servers and port-forward process were stopped, the controlled `api.openai.com` hosts override and fake CA trust entry were removed, socket was stopped, `.runtime/socket/info.txt` removed, and socket activation-cache files restored byte-for-byte. Runtime cleanup does not remove the installed plugin itself.
