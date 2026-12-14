# Ezyai 0.2.0 deep dive — 2026-12-11

Verdict: **DONE_WITH_CONCERNS — unsafe as a least-privilege AI/tool gateway or paid skill marketplace without compensating controls**. Ezyai 0.2.0 is real and much broader than the earlier thin route inventory: it is a multi-provider AI gateway, a skill-library/commerce layer, an ezychat bot integration and a cross-plugin MCP/tool aggregation boundary across admin, web and socket lanes. It is **not** a self-contained zero-trust AI runtime. Its strongest positive controls are encrypted-at-rest profile keys, normalized zip handling, ownership hiding, signed download tokens, published-product filtering and seller moderation workflow. Its decisive defects are runtime-proven: the stock admin chat console is broken, provider-emitted tools execute without a server-side allowlist recheck, detail knowledge lookup bypasses configured post types, masked-key endpoint redirection can move a preserved credential to an operator-controlled arbitrary endpoint, and rich HTML descriptions can become active public HTML after privileged approval/publish.

Independent-lane status: **No independent lane evidence exists**. Both child lanes were blocked by `out_of_quota`; this report is parent artifact + parent runtime evidence. This is less independent than the ERP/accounting deep-dives, so decisive claims below distinguish artifact-only from runtime-confirmed explicitly.

Primary evidence files:

- [ezyai-parent-artifact-crosscheck-2026-12-11.md](ezyai-parent-artifact-crosscheck-2026-12-11.md) + [JSON matrix](ezyai-parent-artifact-matrix-2026-12-11.json)
- [ezyai-0.2.0-runtime-crosscheck-2026-12-11.md](ezyai-0.2.0-runtime-crosscheck-2026-12-11.md) + [JSON matrix](ezyai-0.2.0-runtime-matrix-2026-12-11.json)
- Official baseline mirrored under `docs/plugins/official/ezyai/`; this report verifies/corrects rather than re-narrating it.

## 1. Exact artifact identity and packaging

| Item | Exact evidence-backed fact |
|---|---|
| Marketplace latest | `0.2.0`; adminPluginId 3353, webPluginId 3351, socketPluginId 3352, no socket app id, price 0 |
| Zip | sha256 `112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189`; 1,339,032 bytes |
| Admin jar | 107 `.class` entries; sha256 `fceca1e182891e9319144f3d2cc23273924997ad2ddb5dd8e0d3011faeadcbfd` |
| Web jar | 73 `.class` entries; sha256 `f0f7dfd44d71c732142faa59c2b0f4e60e5ecaeb76fd1a8151b339d4d7d2f7da` |
| Socket jar | 41 `.class` entries; sha256 `ca71b7cd99afb857c51ab466dffe847ccb95527f50e505af1f8fe82701144e42` |
| SDK jar | 96 `.class` entries; sha256 `ee732d1bcd23366f731c6aced173935fc650c711c85a171127fdb9821eb9c4e9` |
| Dependency metadata | module lanes declare `graphql,ezychat`; compile/system surface additionally references ecommerce, ezyaccount, ezyarticle, ezycrm, ezylogin, ezymail, ezysupport, socket-monitor and jsoup |
| Tables | **zero plugin-owned tables** and no plugin SQL migrations |
| Route census | admin 52 unique method+URI routes (15 view + 37 API); web 16 (3 view + 13 API) |

Correction to the earlier corpus inventory: web has **3** page/view routes, not 2. The admin JSON namespace is `/ezyai/api/v1` and web JSON namespace is `/api/v1`; probing the other lane's namespace often returns the HTML catch-all with HTTP 200, so a bare 200 is not route evidence.

A packaging anomaly exists in socket `module.properties`: it starts with literal `[#` before the license block. Runtime socket activation still worked, so this is a cosmetic/parsing anomaly rather than a proven blocker. Marketplace metadata spells the package `org.youngmonkesy.ezyai` while the module/Java package is `org.youngmonkeys.ezyai`; do not treat the marketplace typo as proof of a different artifact.

Dependency correction: declaring only `graphql,ezychat` does not mean the implementation only uses those systems. Artifact bytecode directly uses ecommerce products/orders/prices, ezyarticle posts/terms/history, ezychat profiles/channels/messages, graphql proxies and socket-monitor code. Whether a missing ecommerce/ezyarticle causes a clean startup failure or a runtime feature failure is **artifact-inferred, not runtime-tested**; the sandbox had dependencies installed.

## 2. Deployment topology and auth boundaries

### Admin lane

The admin API is plugin-prefixed under `/ezyai/api/v1` and divided into:

- skill library (20 API routes): catalog/categories/create/upload/package/download/token/languages/prices/publish/internal-publish/unpublish/revision approve/reject/delete;
- chat services/profiles (10 API routes): model list, stream console, profiles, defaults, skill binding;
- local AI skills (6 API routes): CRUD plus per-skill allowed-tool names;
- settings (1 API route).

Feature checks are coarse. `ai_chat` grants provider profile custody, model probes, tool configuration and admin chat. `skill_library_management` grants the full lifecycle, including direct active-HTML publishing and purchase-bypass download links. There is no narrower read-only credential, package-signing, moderation or token role.

### Web lane

Public catalog/list/detail/package preview/download routes are root-mounted under `/api/v1/skill-library`. Account skill creation/edit/package/revision routes require authenticated users plus seller composite checks. Optional auth (`@Authenticatable`) is used where lock state depends on the current user. `/files` is deliberately public and unauthenticated.

### Socket lane

The socket plugin uses zone `chat`, scans `org.youngmonkeys.ezyai`, `org.youngmonkeys.ezyarticle` and `org.youngmonkeys.ecommerce`, registers ezyai chatbot services into ezychat service management and aggregates sibling `*_mcp_tool_*` handlers. Runtime proves valid admin/user tokens can login to the chat zone and invalid tokens fail. `mcpToolList` is **not** mounted in the ezyai chat plugin. A bundled socket-monitor controller is live in the admin zone and returns cross-plugin MCP tools to admin socket sessions; user tokens cannot enter that admin zone.

## 3. Persistence and migration model

Ezyai owns no tables. Durable state is distributed:

1. provider profile rows in `ezychat_chat_profiles`;
2. profile API keys/default profile in `ezy_settings` (`PASSWORD` per profile and `LONG` default);
3. skill binding and whitelisted profile metadata in `ezy_data_meta` against `ezychat_chat_profiles`;
4. `AI_SKILL`, `SKILL_LIBRARY` and `SKILL_LIBRARY_REVISION` rows in `ezyarticle_posts` plus post meta/history/terms;
5. ecommerce products, descriptions, prices and PAID orders for sale/unlock;
6. package zips under `upload/ezyai/skill-library/<skillId>.zip`;
7. ezychat channels/messages/members/webhooks where bots operate;
8. core data-index rows used by knowledge retrieval.

Migration consequence: no single database backup captures ezyai state. Filesystem zips, core settings/data meta, ezyarticle content and ecommerce orders must move together. Trash/delete flows do not reliably clean all stores. Database-only rollback can orphan zips; file-only rollback can leave purchasable products pointing at missing packages; deleting orders/products can silently change package lock state. Restore rehearsals must verify all of: profile list/model test, catalog detail/files/package/download, buyer unlock, revision state and bot channel operation.

## 4. Provider credential custody and outbound egress

The artifact supports six provider adapters: CHATGPT, CLAUDE, DEEPSEEK, GEMINI, GROK and QWEN. OpenAI-shaped providers post chat-completions-shaped JSON; Claude uses `/v1/messages` and `x-api-key`. Provider endpoint, model, max tokens and timeout are operator-controlled. There is no artifact-visible proxy, per-organization key split, usage-cost ledger, response-signing, certificate pinning or private-IP blocklist.

Credential custody positive controls:

- keys are stored through PASSWORD settings;
- profile list response has no apiKey field;
- masked all-`*` input means preserve existing key;
- deletion removes profile row, key setting and profile metadata.

Decisive runtime-confirmed weakness: endpoint updates are arbitrary. A masked-key update preserving the fake key while changing endpoint caused the next provider request to hit the new fake endpoint with `Authorization: Bearer fake-runtime-key-not-real`. No real key was used. This is a credential-redirection primitive available to any operator with the coarse `ai_chat` feature, even if list responses hide the key. It is not proof of anonymous exfiltration; it is a privileged-operator boundary failure.

Operational controls required: restrict outbound egress, allowlist provider hosts/schemes, separate “endpoint mutate” from “profile read/use” permissions, audit endpoint/key updates, rotate keys after operator changes, and never rely on masking as a complete confidentiality boundary.

## 5. Chat execution, streaming and admin-console defect

Runtime proves a fake OpenAI-compatible CHATGPT profile can drive a plaintext non-E2EE ezychat user channel end-to-end. SSE carried user and bot messages; the final bot JSON had content `final-after-tool` and knowledge metadata. This validates the core OpenAI-shaped adapter path only. Real provider behavior, rate limits, model support and error handling remain untested.

The stock admin test console is broken in 0.2.0. Runtime log evidence and bytecode agree: input contains `profileName`, but the converter never resolves it into `ChatProfileModel`; provider request construction and error serialization dereference null. Thus a transport HTTP 200 can mask a completely dead admin stream. Do not use this endpoint as a health check unless fixed upstream.

Tool interactions are provider-driven. The tool loop uses `maxAllowedToolInteractions` (default 2). Runtime accidentally/incidentally proved `maxAllowedToolInteractions=-1` skips tool execution entirely and proceeds to final streaming. The setting is not range-validated, so malformed operator configuration can silently disable retrieval/tool behavior instead of failing safely.

## 6. Tool invocation and MCP trust boundary — decisive defect

Per-skill `allowed-tool-names` is **not** a server-side execution allowlist.

Artifact chain:

1. `getAllowedTools` filters advertised provider tools by skill metadata.
2. `callTools` invokes every provider-returned tool call by exact registered name.
3. There is no second membership check before event execution.

Runtime proof: the first fake-provider request declared only `search_knowledge_data_list`; the fake provider emitted `search_knowledge_data_by_type_and_id`; the server executed it and sent full retrieved content back to the provider in the next request. In short, a provider-emitted non-advertised `search_knowledge_data_by_type_and_id` call executed end-to-end.

Server-controlled context is a positive control: `dataSource`, parameters, profile/channel/user keys override model arguments because context is merged after model arguments. But this does not mitigate arbitrary registered-tool invocation.

The MCP surface is cross-plugin. Socket/ezyai aggregates `*_mcp_tool_event` and `*_mcp_tool_schema_event` handlers from other scanned plugins. Runtime socket-monitor list included ecommerce checkout/product-price tools and ezyai knowledge tools. Therefore treat the model/provider as untrusted input into a broad internal event bus. Production compensating controls require a strict execution allowlist, per-tool scopes, provider-content isolation, egress minimization and egress auditing.

## 7. Knowledge retrieval — capability and exposure boundary

The stock knowledge subsystem is keyword/chunk/index retrieval with reciprocal-rank fusion, deterministic chunking and keyword relevance sorting. It is **not** by itself a proven vector/embedding RAG implementation. Ezyrag/custom `KnowledgeDataSourceProvider` integration may add retrieval behavior, but that exact integration is unresolved here.

Runtime/artifact facts:

- list retrieval filters configured post types and `PUBLISHED`;
- product detail uses GraphQL's published-product proxy, so product detail is published-filtered artifactually;
- single post detail checks only `PUBLISHED`, not configured post types;
- runtime returned a published `PAGE` even though `PAGE` is outside default knowledge types;
- slug fallback works;
- numeric-string code fallback is broken because parsed `postId` is not used; runtime returned `Error: knowledge data not found` for numeric string `5`;
- complete post/product fields and structured metadata can be sent to a third-party provider.

This means the post-type setting is a relevance/discovery filter, not a confidentiality boundary for any published ezyarticle content. Treat all published posts/products in enabled data types as potential provider egress. Do not put secrets, internal-only pricing, personal data or embargoed text in published content merely because its type is absent from `knowledgePostTypes`.

## 8. Skill-library lifecycle, authorization and commerce

### Seller and ownership

Seller identity is composite and strict: default-shop seller status `ADDED` plus user role `ai_skill_seller`. Missing either returns 403 `user.notSkillSeller`. Owned-resource misses are hidden as 404, which reduces object-existence leakage. Runtime confirmed both authorization composition and 404 hiding.

### Workflow

Seller-created records enter `REQUEST_APPROVAL`. Package/content replacement of a published seller skill creates `SKILL_LIBRARY_REVISION`; approval moves package/content and deletes the revision. Runtime verified the package/content move and revision deletion. Admin direct creation can publish immediately. Non-content fields (title/summary/price/category) are updated immediately even while package/content is pending; moderation is not an object-wide freeze.

### Package security

Positive controls are unusually strong compared with other plugins:

- zip read in memory, no filesystem extraction;
- path validation rejects traversal, dot-dot segments, absolute paths, backslashes, colons, control bytes, empty/dot segments and long paths;
- case-insensitive duplicates rejected;
- empty zips, >100 files and cumulative extracted size overflow rejected;
- output package normalized/rewritten, fixed timestamps, atomic move.

Runtime confirmed traversal/case-duplicate/empty/oversize rejection and normalized fixed timestamps. However, zips without `SKILL.md` are accepted and generated content is used. Script files are accepted; they only affect warnings/preview suppression. There is no malware scan, signature, provenance verification, hash pinning or sandboxed analysis. Treat downloadable skill packages as executable/supply-chain content, not passive markdown.

### Preview and paid locking

`/files` is public and returns metadata plus limited first text lines even when `/package` and `/download` are locked for a priced package. This appears deliberate catalog-preview behavior, but it means “paid” is not confidentiality for all content. Script and binary preview lines are suppressed.

Purchase locking is based on positive default-currency price plus PAID order membership. Runtime proved anonymous and even the author receive 403 `skill.notPurchased` for a priced package without purchase, while a controlled PAID order unlocks the buyer. There is no author exemption. Zero/free or absent product is unlocked. Exact behavior for refunds/cancellations/payment-status transitions is unresolved beyond the PAID query.

Artifact defect: web seller requests validate `currencyId` but the save path passes `0` rather than the requested id, so seller-selected currency is ignored artifactually. Runtime did not reproduce multi-currency impact; treat as artifact-only until rehearsed.

### Download tokens

Admin-created download links intentionally bypass purchase. Tokens are `skillId.expiredAt.signature`; signature is HmacSHA256 keyed by the user access-token encryption key. Runtime positive/negative controls passed: valid token downloads despite lock; tampered/wrong-skill/invalid tokens fail. Tokens are not single-use, revocable, audience-bound or audit-ledgered artifactually.

## 9. Active HTML / stored XSS boundary

Description rendering is nuanced, not a simple “markdown XSS” story:

- plain TEXT uses `th:text` escaping;
- package/source content is rendered in escaped `<pre th:text>`;
- stock markdown description in runtime remained visible as escaped markdown text rather than being converted to formatted HTML;
- rich non-TEXT `descriptionHtml` is rendered with `th:utext` as active HTML;
- runtime direct-admin published `<img ... onerror=...>` appeared raw in the public detail page.

Seller unsafe rich descriptions enter pending review, but direct admin publish or later approval can publish active HTML publicly. `skill_library_management` therefore includes a stored-XSS publishing capability. The correct framing is not “any seller can bypass moderation” (not proven); it is “moderated active HTML is an intentional dangerous capability with non-blocking warnings and no sanitization proof.”

## 10. Settings and sparse-write behavior

Defaults are documented/artifact-backed: knowledge post types `WIKI,LIBRARY,FAQ,POST,BLOG,NEWS`; data types `ezyarticle_posts,ecommerce_products`; limits 10/15; chunks 600/160; tool interactions 2; package compressed/extracted 2/5 MB per lane; download expiry 1440 minutes.

Validation is narrow: package sizes and download expiry only. Numeric knowledge limits, chunk sizes and max tool interactions accept zero/negative values. Empty `{}` fails package-size validation cleanly. A valid package-size request omitting nullable arrays/strings can reach `setArrayValue(null)` and return HTTP 500 NPE. In the observed probe failure happened at the first setter with no writes, but the update method is not a transaction contract and operators should never sparse-PUT. Always backup/read/merge/send the complete object.

## 11. Socket and cross-plugin integration

Socket startup is not part of the default compose startup. Runtime required manually creating `.runtime/socket/info.txt` and using the CLI. Once started:

- invalid user token login was rejected;
- valid admin/user tokens entered chat zone;
- ezyai plugin info was visible;
- `mcpToolList` did not respond in ezyai chat plugin;
- in admin zone, socket-monitor `mcpToolList` returned cross-plugin tools to an admin session.

This confirms a design split: ezyai registers/uses tools for AI execution in the chat lane; socket-monitor exposes a diagnostic/listing controller in the admin zone. It also confirms the aggregation catalog is broader than ezyai. Cross-plugin tool trust must be reviewed whenever ecommerce/graphql/ezyarticle plugins add MCP handlers.

## 12. Migration/upgrade/rollback playbook additions

Before upgrade or restore:

1. snapshot database **and** `upload/ezyai/skill-library` together;
2. record package hashes, post/product ids, prices/orders and revision status;
3. export/record complete settings object and profile metadata keys (never print actual keys; record only ciphertext/checksum metadata);
4. disable bots or use fake provider endpoints during rehearsal;
5. restore into sandbox, activate exact dependency set, then verify:
   - profile list/model/proxy fake-provider request;
   - tool allowlist negative control;
   - slug and numeric-code knowledge controls;
   - catalog `/files`/`/package`/download-token behavior;
   - seller create/revision/approval;
   - socket admin/chat zone separation.

Rollback caveat: because no plugin-owned migration exists, “rollback” is mostly cross-store content/file/settings restoration. There is no single clean `ezyai` schema boundary. Packages/files can survive post trashing; deleting rows manually can desynchronize lock/preview/download behavior.

## 13. Corrections to the pre-existing thin inventory

1. The old inventory said “web lane 2 catalog pages”; exact artifact count is **3 view/page routes**.
2. The old inventory said ezyrag connection point; exact artifact proves only a pluggable `KnowledgeDataSourceProvider`/`rag_collection_name` boundary, not a verified ezyrag vector pipeline.
3. The old inventory said per-skill tool whitelisting is the security boundary; runtime refutes that as an execution boundary. It is only provider-facing advertisement filtering.
4. The old inventory said skill packages parsed client-side before upload; server also independently normalizes/validates/rewrites the zip, and runtime controls are stronger than client parsing.
5. The old inventory said no own tables means backup follows settings/core content; exact model is broader and includes filesystem zips plus ecommerce/order state.
6. The old inventory treated admin chat console as an available feature; runtime shows the stock stream path is null-profile broken.

## 14. What remains open

Registered in [../open-questions.md](../open-questions.md) as 340–346: missing-dependency startup behavior, ezyrag/provider contract, package script/supply-chain verification, lifecycle/refund/package retention matrix, real provider/tool security contract, and rich-description browser/sanitization remediation.

## 15. Bottom line

Ezyai is usable as a powerful prototype AI gateway/skill marketplace in a tightly trusted single-operator sandbox. It is **unsafe for production-like least-privilege AI/tool execution or paid package distribution** without compensating controls. The highest-priority upstream fixes are: enforce skill tool allowlists at execution time; resolve `profileName` in admin chat; validate provider endpoint scheme/host/private ranges and audit key-preserving endpoint mutation; apply configured post types to detail fetches; fix numeric-code fallback; validate numeric settings; sanitize or explicitly isolate rich descriptions; treat skill zips as signed/scanned supply-chain artifacts; and make package/product/file lifecycle transactional or explicitly reconciled.
