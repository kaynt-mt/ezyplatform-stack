# ezyrag

RAG administration and integration with the AI layer.

- **Marketplace version on core 1.6.1:** `0.0.7`.
- **Verified modules:** `admin-plugin`, `web-plugin`, `socket-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ezyrag` | `org.youngmonkeys.ezyrag` | Not declared |
| `web-plugin` — `web/plugins/ezyrag` | `org.youngmonkeys.ezyrag` | Not declared |
| `socket-plugin` — `socket/plugins/ezyrag` | `org.youngmonkeys.ezyrag` | [ezyai](ezyai.md) |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 25 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /data-chunks` | `AdminDataChunkController` |
| `GET /embedding-services` | `AdminEmbeddingServiceController` |
| `GET /embedding-services/{serviceName}` | `AdminEmbeddingServiceController` |
| `GET /settings` | `AdminEzyRagSettingController` |
| `GET /vector-database-services` | `AdminVectorDatabaseServiceController` |
| `GET /vector-database-services/{serviceName}` | `AdminVectorDatabaseServiceController` |
| `GET /api/v1/data-chunks` | `AdminApiDataChunkController` |
| `POST /api/v1/chunk-data` | `AdminApiDataChunkController` |
| `POST /api/v1/chunk-data/search` | `AdminApiDataChunkController` |
| `POST /api/v1/vector-collections/add` | `AdminApiVectorCollectionController` |
| `PUT /api/v1/embedding-services/{serviceName}/set-as-default` | `AdminApiEmbeddingServiceController` |
| `PUT /api/v1/embedding-services/{serviceName}/settings` | `AdminApiEmbeddingServiceController` |
| `PUT /api/v1/settings` | `AdminApiEzyRagSettingController` |
| `PUT /api/v1/vector-collections/{id}` | `AdminApiVectorCollectionController` |
| `PUT /api/v1/vector-collections/{id}/activate` | `AdminApiVectorCollectionController` |
| `PUT /api/v1/vector-collections/{id}/deactivate` | `AdminApiVectorCollectionController` |
| `PUT /api/v1/vector-database-services/EZYVECTOR/connection-properties` | `AdminApiVectorDatabaseServiceController` |
| `DELETE /api/v1/data-chunks/{id}` | `AdminApiDataChunkController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `ezyrag: /`, `data_chunks: /data-chunks`, `embedding_services: /embedding-services`, `embedding_services_details: ~/embedding-services/{serviceName}`, `vector_database_services: /vector-database-services`, `vector_database_services_details: ~/vector-database-services/{serviceName}` (+1).

- **admin-plugin – Template:** `ezyrag/chunk/chunk-data.html`, `ezyrag/chunk/chunk-list.html`, `ezyrag/chunk/list.html`, `ezyrag/chunk/scripts.html`, `ezyrag/collection/add.html`, `ezyrag/collection/collection-list.html`, `ezyrag/collection/details.html` (+8).

## Data and migrations

- **Table in the DDL package (2):** `ezyrag_data_chunks`, `ezyrag_vector_collections`.
- **Class with JPA Entity/MappedSuperclass (2):** `RagDataChunk`, `RagVectorCollection`.
- **SQL admin-plugin (3 files):** `resources/scripts/scripts.sql`, `resources/scripts/collection.sql`, `resources/scripts/alter_data_chunk.sql`.

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `ezyrag-admin-plugin-0.0.7.jar`, `ezyrag-sdk-0.0.7.jar`; 170 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyrag.admin.builder`, `org.youngmonkeys.ezyrag.admin.chunker`, `org.youngmonkeys.ezyrag.admin.cleaner` (+38).
- **Other library JARs:** `SparseBitSet-1.3.jar`, `commons-codec-1.16.0.jar`, `commons-collections4-4.4.jar`, `commons-compress-1.25.0.jar` (+11).
- **Controllers, services, and repositories (sample):** `AdminApiDataChunkController`, `AdminApiEmbeddingServiceController`, `AdminApiEzyRagSettingController`, `AdminApiVectorCollectionController`, `AdminApiVectorDatabaseServiceController`, `AdminDataChunkController`, `AdminEmbeddingServiceController`, `AdminEzyRagSettingController`, `AdminEzyRagSettingService`.

### web-plugin

- **JARs inspected:** `ezyrag-sdk-0.0.7.jar`, `ezyrag-web-plugin-0.0.7.jar`; 142 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyrag.builder`, `org.youngmonkeys.ezyrag.chunker`, `org.youngmonkeys.ezyrag.cleaner` (+31).
- **Other library JARs:** `SparseBitSet-1.3.jar`, `commons-codec-1.16.0.jar`, `commons-collections4-4.4.jar`, `commons-compress-1.25.0.jar` (+11).
- **Controllers, services, and repositories (sample):** `EzyRagSettingService`, `PaginationRagDataChunkRepository`, `PaginationRagDataChunkService`, `PaginationRagVectorCollectionRepository`, `PaginationRagVectorCollectionService`, `RagDataChunkMetaService`, `RagDataChunkRepository`, `RagDataChunkService`, `RagEmbeddingService`.

### socket-plugin

- **JARs inspected:** `ezyrag-sdk-0.0.7.jar`, `ezyrag-socket-plugin-0.0.7.jar`; 129 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyrag.builder`, `org.youngmonkeys.ezyrag.chunker`, `org.youngmonkeys.ezyrag.cleaner` (+31).
- **Controllers, services, and repositories (sample):** `EzyRagSettingService`, `PaginationRagDataChunkRepository`, `PaginationRagDataChunkService`, `PaginationRagVectorCollectionRepository`, `PaginationRagVectorCollectionService`, `RagDataChunkMetaService`, `RagDataChunkRepository`, `RagDataChunkService`, `RagEmbeddingService`.
- **Potential extension points based on class names:** `PluginEntryLoader`.
- **Zone / entry loader:** `chat` / `org.youngmonkeys.ezyrag.socket.plugin.PluginEntryLoader`.
- **Controller, handler, event, and request classes (sample):** `UserLoginController`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

EzyRag 0.0.7 was statically inspected from its 1.6.1 Marketplace ZIP. The route observations below were recorded in the 1.5.9 sandbox run and carry forward: Admin `/ezyrag/settings` returned 200. The module depends on `ezyai`; no embedding or LLM provider was called.

See module-loading and TCP port evidence in the [Socket checks](test-report.md#installable-packages-and-http-tests). Socket communication was not verified with a client.

## Integration notes

Enforce access scope on retrieval results. Opening settings does not verify the embedding and query pipeline.

[Back to the plugin index](README.md)
