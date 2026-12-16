# ezyai

AI provider gateway, chatbot tool execution and marketplace skill library, backed by six provider adapters and McpAIChatToolProvider — the platform's AI/tool integration layer.

- **Marketplace version on core 1.6.3:** latest runtime-verified `0.2.1` (2026-12-16 trial deployment — see below); deep-dived `0.2.0` on core 1.6.1 · **Deep-dive:** [../research/ezyai-deep-dive-2026-12-11.md](../research/ezyai-deep-dive-2026-12-11.md) · **Status:** `DONE_WITH_CONCERNS` — parent-only evidence because independent lanes were quota-blocked.
- **Verdict:** unsafe as a least-privilege AI/tool gateway or paid skill marketplace without compensating controls. It is powerful and real, but the runtime-proven execution boundary is broader than the model-facing tool allowlist.

## 0.2.1 trial deployment — narrow diff, but the admin chat-stream is broken (2026-12-16)

Full report with both runbooks: [../research/ezyerp-0.1.0-ezyai-0.2.1-deep-verification-2026-12-16.md](../research/ezyerp-0.1.0-ezyai-0.2.1-deep-verification-2026-12-16.md); redacted machine-readable matrix: [../research/ezyerp-0.1.0-ezyai-0.2.1-evidence-2026-12-16.json](../research/ezyerp-0.1.0-ezyai-0.2.1-evidence-2026-12-16.json). Exact artifact: `ezyai-0.2.1.zip` 1,338,936 bytes, SHA-256 `4ff24bb978c3a477e1a8f8de74f6ad0e53dadd0b73e660a75ebd357e39fb8284`.

- **0.2.0 → 0.2.1 is a narrow maintenance diff:** only SDK `EzyAIConstants`/`EzyAIPostKnowledgeDataFetcher` normalized class changes plus a skill-description UI addition; no plugin controller class diff. The security findings above are not fixed — and not worsened — by this release.
- **Runtime-verified working:** install/activate on core 1.6.3 with `graphql`+`ezychat` dependency closure; profile CRUD; provider API key stored as PASSWORD-type setting and removed on profile delete; model discovery against an OpenAI-compatible endpoint.
- **VERIFIED DEFECT — blocking:** the admin chat-stream endpoint returns HTTP 200 `text/event-stream` with an **empty body** and never calls the provider. Bytecode root cause (high confidence): the controller passes a null `ChatProfileModel` and `AbstractAIChatService` dereferences `profile.getId()`; a secondary NPE masks the error event. This confirms and sharpens the 0.2.0 "stock admin chat stream is broken" finding — it is still broken in 0.2.1.
- **Dependency hazard verified:** with ezyai active and `ezychat` deactivated, startup hits `ClassNotFoundException` for ezychat SDK classes and cascading bean failure breaks admin. Never deactivate `graphql`/`ezychat` before ezyai.
- **Deactivation trap:** a deactivated ezyai API can fall through to HTML 200 — smoke checks must assert `Content-Type: application/json` and JSON-shaped bodies, never bare status codes.

### 0.2.1 deployment runbook (summary — full version in the research doc §8)

**Do not enable ezyai as a production chatbot solely on 0.2.1 evidence.** Profile/model management is deployable; actual chat/completion is unproven and the admin stream path is defective.

1. **Prereqs:** core 1.6.3; `graphql` and `ezychat` installed+active with their own closures; exact artifact checksum; provider credentials decision (the endpoint-redirection finding above still applies — restrict egress).
2. **Install order:** `ezyarticle → ecommerce → graphql`, `ezyarticle → ezychat`, then `graphql + ezychat → ezyai`; restart after activation.
3. **Profile config:** service profile with least-privilege provider key; verify key is stored as password setting; smoke-test model discovery returns JSON.
4. **Completion gate before production enablement:** send a real completion through the exact production-intended path and verify the provider actually receives the request and SSE contains delta events plus terminal payload — empty HTTP 200 is failure. Until upstream fixes the admin stream path or a corrected path is verified, treat chat/completion as unproven.
5. **Rollback:** delete test profiles (verified to remove key rows) → deactivate ezyai modules → restart → verify with content-type assertions. Never deactivate `graphql`/`ezychat` first.

Remaining UNVERIFIED for 0.2.1: real external LLM provider calls/billing, socket runtime and socket chatbot path, end-to-end skill-library purchase flows under the new diff.

## What it actually is

Ezyai is three coupled products:

1. **AI gateway/profile manager** — CHATGPT, CLAUDE, DEEPSEEK, GEMINI, GROK and QWEN adapters bound to ezychat chat profiles.
2. **Tool/MCP bridge** — provider tool calls are translated into internal `*_mcp_tool_event` handlers across ezyai/ecommerce/ezyarticle-shaped plugin contexts.
3. **Skill library/commerce layer** — AI_SKILL configuration posts plus SKILL_LIBRARY catalog/revision/package/product/download workflow backed by ezyarticle, ecommerce and filesystem zips.

It is **not** a standalone zero-trust AI runtime, not a proven vector-RAG implementation by itself, and not a single-schema plugin. It owns **zero `ezyai_*` tables**.

## Exact inventory correction

| Surface | Exact verified fact |
|---|---|
| Artifact | marketplace 0.2.0 zip sha256 `112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189` |
| Admin routes | 52 unique method+URI routes = 15 views + 37 APIs; deployed JSON namespace `/ezyai/api/v1` |
| Web routes | 16 unique method+URI routes = **3 views** + 13 APIs; deployed JSON namespace `/api/v1` |
| Socket | zone `chat`, no socket app, scans ezyai/ezyarticle/ecommerce and aggregates cross-plugin MCP handlers |
| Tables | no plugin-owned tables; state is spread across ezychat, core settings/data meta, ezyarticle, ecommerce and filesystem zips |

A bare HTTP 200 is not enough to prove a JSON route: wrong namespaces return HTML catch-all pages with 200.

## Critical security facts

1. **Tool allowlist is not enforced at execution.** Skill metadata filters only tools advertised to the provider. Runtime proved a provider-emitted non-advertised `search_knowledge_data_by_type_and_id` call executed and returned content. Server-side context keys do override model arguments, but there is no second tool-name membership check.
2. **Knowledge detail bypasses configured post types.** List search filters types, but detail fetch checks only `PUBLISHED`; runtime returned a published `PAGE` outside default knowledge types. Numeric-string code fallback is broken; slug fallback works. Product detail is safer because it uses the GraphQL published-product proxy.
3. **Credential endpoint redirection is real.** Keys are hidden from profile list responses and stored through PASSWORD settings, but endpoint has no scheme/host validation and a masked-key update preserves the key. Runtime proved a preserved fake key was sent to a changed fake endpoint. Restrict outbound egress and treat `ai_chat` operators as credential-moving principals.
4. **Stock admin chat stream is broken.** `profileName` is never resolved into `ChatProfileModel`; success/error paths null-dereference. HTTP 200 is not proof the console worked.
5. **Rich descriptions can become active public HTML.** Non-TEXT `descriptionHtml` uses `th:utext`; runtime showed raw event-handler HTML in the public page after privileged publish/approval. Markdown descriptions in the stock page remained escaped/unformatted, so this is a rich-content capability rather than a universal markdown flaw.
6. **Skill zips are validated but still supply-chain artifacts.** No filesystem extraction, strong path/duplicate/count/size caps and normalized rewrite are positive controls. However scripts are accepted, no-SKILL.md packages are accepted, and there is no malware scan/signature/provenance verification.
7. **Paid does not mean fully private.** `/files` remains public for a priced package and exposes limited text previews while download/package are correctly locked. The author is not exempt from purchase locking.
8. **Settings numeric footguns.** Only package sizes/download expiry are range-validated. Zero/negative tool limits can persist; runtime showed negative max interactions skips tools. Sparse PUTs can hit null-array NPE. Never sparse-PUT settings.
9. **Coarse feature grants.** `ai_chat` combines credential custody, endpoint mutation, provider use, tool configuration and model probes; `skill_library_management` combines publish, active-HTML approval, package management and purchase-bypass download tokens.

## Positive controls worth preserving

- profile keys use PASSWORD settings and list responses omit `apiKey`;
- seller identity is composite: default-shop `ADDED` seller plus user role `ai_skill_seller`;
- owned-resource misses return 404 rather than leaking existence;
- seller-created skills enter `REQUEST_APPROVAL`; package/content changes go through revision approval;
- package upload is in-memory/normalized/atomic with strong traversal and zip-bomb controls;
- download tokens are HMAC-signed, expiry-bearing and skill-bound, though intentionally purchase-bypassing and not single-use;
- product detail retrieval filters published products through GraphQL;
- socket auth positive/negative controls work, and `mcpToolList` is admin-zone/socket-monitor rather than public chat-plugin surface.

## Integration contract

- **Depends on graphql+ezychat** in module metadata, but implementation also depends operationally on ezyarticle/ecommerce/core settings/data meta. Exact missing-plugin startup failure is unresolved.
- **Feeds ezychat bots** using non-E2EE/plaintext-capable channel orchestration in runtime probes. Do not infer MLS/E2EE protection for provider content.
- **Ezyrag boundary is pluggable only**: `rag_collection_name` and `KnowledgeDataSourceProvider` exist; exact vector behavior belongs to the ezyrag deep dive.
- **Ecommerce purchase boundary** uses PAID order-product rows; refund/cancellation lifecycle is unresolved.
- **Socket boundary** aggregates cross-plugin tools; any plugin adding MCP handlers expands the AI execution catalog.

## Operational guidance

Before production-like use:

- enforce execution-time tool allowlists and per-tool scopes;
- allowlist provider endpoint hosts/schemes and audit key-preserving endpoint mutation;
- treat published post/product content as possible third-party egress;
- sanitize or sandbox rich skill descriptions;
- scan/sign skill packages outside the plugin;
- back up database and `upload/ezyai/skill-library` atomically;
- never sparse-PUT settings or profile updates;
- use fake provider endpoints for rehearsal; do not use stock admin chat stream as a health check in 0.2.0.

[Back to the plugin index](README.md)
