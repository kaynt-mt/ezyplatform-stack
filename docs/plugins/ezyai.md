# ezyai

AI service configuration, skills, and the marketplace skill library — the platform's AI integration layer.

- **Marketplace version on core 1.6.1:** `0.2.0` (admin+web+socket lanes) · **Verified:** 2026-11-30 on sandbox (deps graphql, ezychat — both active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no behavior-level probes beyond list endpoints. Earlier artifact scan (172/144/117 top-level classes per lane) folded in where marked.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Skill library** | ✅ routes | **20 admin API routes — the largest family in the plugin** (corrected from 19 by verbatim enumeration, see inventory). Full lifecycle: `GET /skill-library` `/categories` · `POST /skill-library/add` `/add-package` · `GET/PUT/DELETE /skill-library/{skillId}` · per-skill packaging `POST .../package` · downloads `GET .../download` `/revision/download` + `POST .../web-download-link` · **dual publish workflow**: `PUT .../publish` `/unpublish` `/internal-publish` (internal vs public publication — marketplace vs in-house distribution) · **review workflow** `PUT .../revision/approve` `/revision/reject` · per-language `GET/PUT/DELETE .../languages[/{languageCode}]` · **pricing** `GET .../prices` — **skills can be priced/sold through the library** (marketplace commerce!) · Web lane: public catalog pages `/ezyai/skill-library[/{slug}]` + download + per-account library. This is the server side of the ezyplatform.com skill marketplace the `ezyplatform-publish-skill` agent skill targets |
| AI chat services | ✅ routes | 10 admin API routes: service registry + `set-as-default` per service, per-service profiles CRUD + `set-as-default` per profile, **`PUT .../profiles/{profileId}/skill-post-ids` + `GET .../profiles/{profileId}/skills` — profiles bind skills to chat services** (which skills a given chat profile may use), **`GET .../profiles/{profileId}/skills` + skill access control via `ai-skills/{skillId}/allowed-tool-names`**, **streaming probe** `POST /{serviceName}/chat/stream` + `GET /{serviceName}/models` — the admin can test-drive services and enumerate available models from the admin UI |
| AI skills (site-local skills, distinct from the library catalog) | ✅ routes | 6 admin API routes — CRUD at `/ai-skills` + **`GET/PUT /ai-skills/{skillId}/allowed-tool-names` — per-skill tool whitelisting** (a skill declares/limits which tools it may invoke — the security boundary for agentic tool use) |
| Settings | ✅ routes | 1 admin API route — `PUT /settings` (no GET variant registered) |
| **Zero own tables** | ✅ measured | information_schema shows no `ezyai_*` tables — all state persists in platform stores (`ezy_settings` and/or core content storage; exact split ❓ unextracted — see entity model). Implication: backup follows core-store machinery, not per-plugin tables |
| Chat provider adapters | 🫙 artifact | six provider adapters ship: ChatGPT, Claude, DeepSeek, Gemini, Grok, and Qwen. `McpAIChatToolProvider` also ships with real MCP tool event/schema machinery. No provider was configured or called in verification |
| Knowledge-search tooling | 🫙 artifact | `SearchKnowledgeDataToolEventHandler` / `SearchKnowledgeDataListToolEventHandler` on all three lanes — tool-call handlers connecting chat to knowledge data (the ezyrag connection point), not executed |
| Admin chat test console | 🫙 artifact | `chat.html` template + the chat/stream route — the admin UI includes an interactive console for exercising configured services; never driven in verification |
| Scale | measured | 37 admin API routes; socket lane present but unexercised (no socket service in dev compose) |

## Complete endpoint inventory

**Counting convention:** runtime-extracted route registrations, deduplicated by exact method+path. **37 admin API routes** under `/ezyai/api/v1/` — matches the claimed count exactly. **Web lane:** 13 API routes at root-mounted `/api/v1/` (5 public catalog + 8 authenticated per-account) + 2 catalog pages.

### Admin lane — `/ezyai/api/v1/` (37)

**Skill library — the marketplace server side (20)**

| Method+Path | Purpose |
|---|---|
| `GET /skill-library` | list/search library skills |
| `GET /skill-library/categories` | skill categories |
| `POST /skill-library/add` | create a skill entry |
| `POST /skill-library/add-package` | upload a packaged skill (zip — parsed client-side by `skill-package-reader.js` before upload) |
| `GET /skill-library/{skillId}` · `PUT /skill-library/{skillId}` · `DELETE /skill-library/{skillId}` | per-skill read/update/delete (3) |
| `POST /skill-library/{skillId}/package` | build/rebuild the downloadable package |
| `GET /skill-library/{skillId}/download` · `GET .../revision/download` | download current / specific revision (2) |
| `POST /skill-library/{skillId}/web-download-link` | mint a web-side download link |
| `PUT /skill-library/{skillId}/publish` `/unpublish` `/internal-publish` | **dual publish workflow** — public marketplace vs in-house distribution (3) |
| `PUT /skill-library/{skillId}/revision/approve` `/revision/reject` | **review workflow** — revisions are moderated before release (2) |
| `GET /skill-library/{skillId}/languages` · `PUT/DELETE .../languages/{languageCode}` | per-language skill content (3) |
| `GET /skill-library/{skillId}/prices` | **pricing — skills can be sold through the library** |

**AI chat services + profiles (10)**

| Method+Path | Purpose |
|---|---|
| `PUT /ai-chat-services/{serviceName}/set-as-default` | pick the default provider |
| `GET /ai-chat-services/{serviceName}/models` | enumerate the provider's available models |
| `POST /ai-chat-services/{serviceName}/chat/stream` | **streaming test-drive console** — admin chats with the service live |
| `GET/POST /ai-chat-services/{serviceName}/profiles[/add]` | profiles CRUD — a profile binds a service to credentials/model config (2) |
| `PUT/DELETE .../profiles/{profileId}` | per-profile update/delete (2) |
| `PUT .../profiles/{profileId}/set-as-default` | default profile per service |
| `PUT .../profiles/{profileId}/skill-post-ids` · `GET .../profiles/{profileId}/skills` | **profiles bind skills** — which skills a chat profile may use (2) |

**AI skills — site-local, distinct from the library catalog (6)**

| Method+Path | Purpose |
|---|---|
| `GET /ai-skills` · `POST /ai-skills/add` | local skill list/create (2) |
| `PUT /ai-skills/{skillId}` · `DELETE /ai-skills/{skillId}` | update/delete (2) |
| `GET/PUT /ai-skills/{skillId}/allowed-tool-names` | **per-skill tool whitelisting** — the security boundary for agentic tool use (2) |

**Settings (1)**

| Method+Path | Purpose |
|---|---|
| `PUT /settings` | plugin settings |

**Reconciliation:** skill-library 20 + ai-chat-services 10 + ai-skills 6 + settings 1 = **37** ✓ — matches the runtime extraction exactly (the earlier feature-inventory line saying "19 skill-library routes" is corrected here: the family is 20 once `GET /skill-library/{skillId}` is counted alongside list/categories/adds). Every extracted route appears exactly once in the tables above.

### Web lane — root-mounted `/api/v1/` (13 API + 2 pages)

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/skill-library/skills` `/categories` | public catalog browsing (2) |
| `GET /api/v1/skill-library/skills/{skillId}/files` `/package` · `GET .../skills/{slug}/download` | public download surface (3) |
| `GET/POST /api/v1/account/ai-skill-library[/add]` · `POST .../add-package` | authenticated per-account skill publishing (3) |
| `GET/PUT/DELETE .../account/ai-skill-library/{skillId}` · `POST .../{skillId}/package` · `DELETE .../{skillId}/revision` | per-account skill management (5) |
| Pages: `GET /ezyai/skill-library` `/{slug}` · `/account/ai-skill-library` | theme-rendered catalog + my-skills screens |

## Entity model

No own tables — verified in information_schema (zero `ezyai_*` tables) and zero `ai`/`skill` keys in `ezy_settings` (87 rows probed). **Persistence is shared-store composition, verified 2026-11-30:** AI chat profiles persist in **`ezychat_chat_profiles`** — whose schema carries dedicated `system_message`, `ai_endpoint`, `ai_model`, `ai_max_tokens`, `ai_timeout_in_second`, `ai_datasource` columns — i.e. ezyai writes into ezychat's table, not its own. The `EzyAILinkRepository` reads the generic core **`ezy_links`** table (link_type/source_type/source_id polymorphic links). Skill-library content (skills, revisions, languages) most likely rides ezyarticle posts (the artifact scan's `SkillLibraryPostUriExtractor` / `SkillLibraryPreviews` naming points at post-backed storage) — exact binding ❓ still unextracted but the zero-own-tables fact is confirmed. **Backup/migration consequence: ezyai state moves with ezychat + ezy_links + ezyarticle dumps, not any ezyai table.**

## Integration surfaces

- **Admin APIs:** 37 routes under `/ezyai/api/v1/` — skill-library publishing workflow, ai-skills CRUD, chat-service and profile management, settings.
- **Web APIs:** public skill catalog + download (`/api/v1/skill-library/skills`, `/{slug}/download`) and authenticated per-account skill management — the consumer side of the marketplace library.
- **Web pages:** `/ezyai/skill-library[/\|{slug}]` — browsable catalog rendered in the theme; `/account/ai-skill-library` — the user's own published skills.
- **Admin UI:** chat-service screens include a live `chat.html` test console; skill-library management ships `skill-package-reader.js` on both admin and web lanes — **skill packages are parsed client-side before upload**.
- **Socket plugin:** `PluginEntryLoader` present with knowledge-search tool handlers (`SocketSearchKnowledgeDataTool*`) — realtime chat/agent lane, unverified in this compose setup. Ships `jsoup` — HTML content ingestion exists somewhere in the socket-lane tooling.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Depends on graphql + ezychat** | declared module dependencies on all three lanes — graphql provides the fetcher/handler machinery the AI tooling builds on; ezychat provides the conversation substrate |
| **Feeds ezyrag** | ezyrag's socket plugin declares a dependency on ezyai: the knowledge-search tool handlers (`SearchKnowledgeDataTool*`) are the bridge — a chat session can call into vector collections as tools. ezyai is the AI-provider half; ezyrag is the retrieval half of one RAG pipeline |
| **Marketplace skill library** | the publish/revision-approve/download routes are the server side of the marketplace skill-library flow — external agents publish skills through ezyplatform.com's instance of this surface (see the `ezyplatform-publish-skill` agent skill) |
| **Provider adapters** | ChatGPT/Claude/DeepSeek adapters ship in-artifact — multi-provider chat is a configuration exercise (service + profile + API keys), not a build |

## Known gaps + open questions

- **No behavior-level verification:** no AI provider was configured, no chat completion executed, no skill published or downloaded. All rows above are route-existence, not functional proof.
- Where skill-library entities persist exactly (no own tables — core content store? settings?) — not extracted; matters for backup/migration planning.
- The distinction between `ai-skills` (6 routes) and `skill-library` (20 routes) — local vs marketplace scope inferred from names and templates, not verified.
- Which fields a chat-service profile carries (API keys, model names, temperature) — unverified; needed before any provider onboarding estimate. Profile credential custody (encryption at rest) is the same open question class as ezymail provider credentials.
- Skill-package format (what `add-package` accepts — zip layout, manifest, versioning) — unverified despite being the publish/download currency of the marketplace library.
- Socket lane entirely unexercised.

## Evidence log — 2026-11-30

1. Installed ezyai 0.2.0 on the sandbox compose project, activated with graphql + ezychat dependencies, restarted; admin+web 200, migrations applied (no plugin tables expected or found).
2. Route inventory: **37 admin API routes** counted from live admin-server.log — initial family estimate (skill-library 19, ai-skills 5) corrected by the verbatim enumeration in item 5.
3. Tables: **0 `ezyai_*` tables** in information_schema — verified state-in-settings design.
4. Earlier artifact scan (carried forward): provider adapter classes, knowledge-search tool handlers, web catalog templates (`skill-library.html`, `my-skill-library.html`).
5. Full endpoint enumeration 2026-11-30: 37 admin API routes verbatim extraction — exact family split **skill-library 20 · ai-chat-services 10 · ai-skills 6 · settings 1** (corrects the feature-inventory's "19" for skill-library); web lane inventory — 5 public catalog API routes + 8 per-account API routes + 2 catalog pages — all in the inventory section above.

[Back to the plugin index](README.md)
