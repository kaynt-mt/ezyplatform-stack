# Ezyai 0.2.0 parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. The independent artifact/runtime child sessions could not be created because the organization quota returned `out_of_quota`; therefore every decisive artifact claim below was checked by the parent against the exact zip, module metadata, decompiled bytecode, templates and dependency descriptors. Matrix: [ezyai-parent-artifact-matrix-2026-12-11.json](ezyai-parent-artifact-matrix-2026-12-11.json).

## Exact artifact identity and inventory

- Marketplace latest is `0.2.0`, project id 85, adminPluginId 3353, webPluginId 3351, socketPluginId 3352, no socket app id, price 0. The marketplace package name is spelled `org.youngmonkesy.ezyai` while module metadata uses `org.youngmonkeys.ezyai`; treat the marketplace spelling as metadata, not the Java package.
- Zip sha256 `112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189`, size 1,339,032 bytes.
- Jar class-entry counts / hashes: admin 107 / `fceca1e182891e9319144f3d2cc23273924997ad2ddb5dd8e0d3011faeadcbfd`; web 73 / `f0f7dfd44d71c732142faa59c2b0f4e60e5ecaeb76fd1a8151b339d4d7d2f7da`; socket 41 / `ca71b7cd99afb857c51ab466dffe847ccb95527f50e505af1f8fe82701144e42`; SDK 96 / `ee732d1bcd23366f731c6aced173935fc650c711c85a171127fdb9821eb9c4e9`.
- Admin/web module metadata declares `dependencies=graphql,ezychat`; socket also uses zone `chat`, entry loader `org.youngmonkeys.ezyai.socket.plugin.PluginEntryLoader` and scans `org.youngmonkeys.ezyai`, `org.youngmonkeys.ezyarticle`, `org.youngmonkeys.ecommerce`.
- `dependencies.xml` compile/system surface additionally references ecommerce 1.5.9, ezyaccount 0.2.4, ezyarticle 1.5.8, ezychat 0.3.9, ezycrm 0.6.3, ezylogin 0.4.8, ezymail 0.3.4, ezysupport 0.6.3, graphql 0.3.1, socket-monitor 0.0.3 and jsoup 1.18.3. This is much broader than the declared runtime dependency line; dependency-absence failure is artifact-inferred, not runtime-rehearsed.
- Socket `module.properties` starts with a literal `[#` before the license comment. Runtime activation still worked, so this is a packaging anomaly rather than a proven activation blocker.
- There are **no SQL migrations and no `ezyai_*` tables**. Durable state is composed across ezychat/core settings/data-meta, ezyarticle, ecommerce, filesystem package zips and ezychat conversation rows.

## Route and feature inventory

Exact bytecode route census, deduplicated by method+URI before deployment prefixes:

- Admin: **52 total** = 15 view routes + **37 API routes**. In deployment the JSON namespace is `/ezyai/api/v1`; bare `/api/v1` is the admin HTML catch-all.
- Web: **16 total** = 3 view routes + **13 API routes**. In deployment web JSON is root-mounted `/api/v1`; `/ezyai/api/v1` is the web HTML catch-all.
- Admin feature gates are coarse: `ai_chat` covers provider profiles, local AI skills, service models and the admin chat console; `skill_library_management` covers the entire skill-library lifecycle; `settings_management` covers settings. There is no separate credential-only or download-token permission.
- Admin skill-library API is the largest family: 20 routes for catalog/categories/create/package/upload/download/token/prices/languages/publish/internal-publish/unpublish/revision review/delete.
- Public web catalog uses optional authentication (`@Authenticatable` where user state affects locking); `/files` has no authentication or purchase check by design; account skill management is `@Authenticated`.

## Provider and credential boundary

Six provider adapters exist: CHATGPT, CLAUDE, DEEPSEEK, GEMINI, GROK and QWEN. CHATGPT posts to `<endpoint>/v1/chat/completions` with `Authorization: Bearer <key>`; Claude posts to `<endpoint>/v1/messages` with `x-api-key` and `anthropic-version: 2023-06-01`; Gemini/DeepSeek/Grok/Qwen reuse OpenAI-shaped bodies with adapter-specific endpoint/token-field adjustments.

Custody facts:

1. API keys are stored through a PASSWORD setting named `ezyai_<service>_profile_<id>_api_key`.
2. Profile list response omits the API key entirely.
3. Update validation requires endpoint/model/profileName but does **not** validate URL scheme, host, IP range or reachability.
4. An all-`*` API-key input is treated as “unchanged” and preserves the existing key.
5. Therefore an operator with only the coarse `ai_chat` feature can change the endpoint while preserving a key they cannot view. The next outbound provider/model request carries the preserved credential to the new arbitrary endpoint. Runtime proof is in the runtime report; the artifact chain itself is exact.

## Chat, tools and knowledge boundary

The model-facing allowlist is not an execution allowlist. `getAllowedTools` filters advertised tools by `ai_skill_allowed_tool` meta, but `callTools` invokes every provider-returned tool call by name without re-checking membership. Unknown names fail, but any registered MCP tool name can be executed if the provider emits it.

The server tool context is merged **after** model arguments. `dataSource`, `parameters`, `profileName`, `profileWebUrl`, `channelId`, `askerId`, `askerType` and `userId` are server-controlled and override model-supplied copies. Profile metadata exposed to tools is limited by default to `rag_collection_name` plus configurable `ezyai_additional_ai_profile_meta_keys`.

Knowledge retrieval is not a complete semantic vector-RAG proof by itself. The stock default source combines data-index reciprocal-rank lookup, deterministic chunking and keyword relevance; ezyrag/custom providers can plug in through `KnowledgeDataSourceProvider`, but that integration was not part of this artifact proof.

Important knowledge asymmetries:

- list retrieval filters configured post types and `PUBLISHED`;
- single post detail checks only `PUBLISHED`, not the configured post-type allowlist;
- product detail uses the GraphQL published-product proxy, so product detail is status-filtered artifactually;
- numeric-string post code fallback computes `postId` but mistakenly reuses the original `id` variable, making numeric-code lookup fail;
- full post/product content and structured metadata can be sent to the third-party provider. This is an intentional data-egress boundary, not a local-only search cache.

The stock admin test console is broken artifactually: controller input carries `profileName`, but the converter never resolves it into `ChatProfileModel`; provider request creation and error serialization dereference `request.getProfile()` null.

## Skill-library boundary

Seller identity is composite and strict: the user must be default-shop seller with status `ADDED` **and** have user role `ai_skill_seller`. Owned-resource misses are deliberately hidden as 404. Creation from a seller enters `REQUEST_APPROVAL`; admin direct creation can publish directly. Package/content replacement of a published seller skill creates a `SKILL_LIBRARY_REVISION`; approval moves package/content and deletes revision.

Package controls are mostly strong:

- uploaded zip is read in memory, never extracted to the filesystem;
- paths reject blank/overlong/absolute/backslash/colon/control/empty/dot/dot-dot segments;
- case-insensitive duplicate paths are rejected;
- empty packages, more than 100 files and cumulative extracted-size overflow are rejected;
- output zip is normalized/rewritten with fixed timestamps and atomically moved into `upload/ezyai/skill-library/<skillId>.zip`.

Important accepted-risk boundaries:

- packages without `SKILL.md` are accepted and get generated file-list content;
- executable/script files are accepted; script status only suppresses preview and increments warnings/counts. There is no malware scanning, signing, provenance or sandboxed execution analysis;
- public `/files` exposes package metadata plus limited text previews without purchase enforcement;
- web seller validation accepts `currencyId`, but the save path passes `0` to product creation/update artifactually, so the seller-selected currency is ignored and default currency semantics apply;
- trashing a skill updates post/product status but does not delete the live package file or package meta;
- non-content fields such as title/summary/price can change immediately even when package/content is pending review.

Purchase locking is price/order based: a positive default-currency price plus no PAID order locks everyone, including the author. A zero/free or absent product is unlocked. Unlock checks query PAID ecommerce orders by creator user and product id. Admin download links intentionally bypass purchase: tokens are `skillId.expiredAt.signature` using HmacSHA256 keyed by the user access-token encryption key, with expiry, signature and skill binding checked but no single-use/revocation/audit ledger.

Description rendering has a split boundary:

- package content and plain text are escaped;
- rich `descriptionHtml` is rendered with `th:utext` for non-TEXT content types;
- MARKDOWN input in the probed stock page remained escaped markdown text rather than being converted to formatted HTML;
- unsafe rich seller updates become pending review, but direct admin publishing or later approval can publish active HTML publicly.

## Socket/MCP boundary

The socket plugin aggregates sibling `*_mcp_tool_event` and `*_mcp_tool_schema_event` handlers across scanned plugin contexts. It registers ezyai chatbot services into ezychat's service manager. A `McpToolsRequestController` class is physically bundled inside the ezyai socket jar but belongs to package `com.ezyplatform.socket.monitor.plugin` and requires an admin socket user. Runtime confirms the operational consequence: the list endpoint is not mounted in ezyai's chat plugin; it is live through `socket-monitor` in the admin zone.

## Migration, backup and rollback implications

There is no plugin-owned schema migration. Backup/rollback must treat these as one inconsistent-if-split unit:

1. `ezychat_chat_profiles`, profile metadata in `ezy_data_meta`, and password/default-profile rows in `ezy_settings`;
2. `AI_SKILL`, `SKILL_LIBRARY` and `SKILL_LIBRARY_REVISION` rows in `ezyarticle_posts` plus post meta/history/terms;
3. ecommerce products/prices/descriptions/orders used for sale/unlock;
4. filesystem `upload/ezyai/skill-library/<skillId>.zip`;
5. ezychat channels/messages/members/webhooks in which bots operate;
6. core data-index rows used by knowledge search.

Deleting/trashing one side does not reliably clean the others. A naive database-only rollback can orphan package zips; a file-only rollback can leave purchasable products pointing at missing packages; deleting ecommerce rows can silently change lock state.

## Artifact-only items intentionally not overclaimed

- exact failure mode when ecommerce/ezyarticle/system jars are absent despite being outside `module.properties` dependencies;
- refund/cancellation lifecycle beyond the exact PAID-order query;
- real provider compatibility/rate-limit behavior;
- ezyrag vector retrieval behavior;
- multi-instance/threading behavior of chat streaming and tool invocation;
- package script execution risk beyond acceptance/preview behavior;
- browser execution of active HTML was runtime-rendered but not browser-clicked as a security exploit demonstration.
