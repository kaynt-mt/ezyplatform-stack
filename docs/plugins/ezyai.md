# ezyai

AI service configuration, skills, and the marketplace skill library — the platform's AI integration layer.

- **Marketplace version on core 1.6.1:** `0.2.0` (admin+web+socket lanes) · **Verified:** 2026-11-30 on sandbox (deps graphql, ezychat — both active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no behavior-level probes beyond list endpoints. Earlier artifact scan (172/144/117 top-level classes per lane) folded in where marked.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Skill library** | ✅ routes | **19 admin API routes — the largest family in the plugin.** Full lifecycle: `GET /skill-library` `/categories` · `POST /skill-library/add` `/add-package` · `GET/PUT/DELETE /skill-library/{skillId}` · per-skill packaging `POST .../package` · downloads `GET .../download` `/revision/download` + `POST .../web-download-link` · **dual publish workflow**: `PUT .../publish` `/unpublish` `/internal-publish` (internal vs public publication — marketplace vs in-house distribution) · **review workflow** `PUT .../revision/approve` `/revision/reject` · per-language `GET/PUT/DELETE .../languages[/{languageCode}]` · **pricing** `GET .../prices` — **skills can be priced/sold through the library** (marketplace commerce!) · Web lane: public catalog pages `/ezyai/skill-library[/{slug}]` + download + per-account library. This is the server side of the ezyplatform.com skill marketplace the `ezyplatform-publish-skill` agent skill targets |
| AI chat services | ✅ routes | 10 admin API routes: service registry + `set-as-default` per service, per-service profiles CRUD + `set-as-default` per profile, **`PUT .../profiles/{profileId}/skill-post-ids` + `GET .../profiles/{profileId}/skills` — profiles bind skills to chat services** (which skills a given chat profile may use), **`GET .../profiles/{profileId}/skills` + skill access control via `ai-skills/{skillId}/allowed-tool-names`**, **streaming probe** `POST /{serviceName}/chat/stream` + `GET /{serviceName}/models` — the admin can test-drive services and enumerate available models from the admin UI |
| AI skills (site-local skills, distinct from the library catalog) | ✅ routes | CRUD at `/ai-skills` + **`GET/PUT /ai-skills/{skillId}/allowed-tool-names` — per-skill tool whitelisting** (a skill declares/limits which tools it may invoke — the security boundary for agentic tool use) |
| Settings | ✅ routes | `GET /settings` + `PUT /api/v1/settings` |
| **Zero own tables** | ✅ measured | information_schema shows no `ezyai_*` tables — all state persists in platform stores (`ezy_settings` and/or core content storage; exact split ❓ unextracted — see entity model). Implication: backup follows core-store machinery, not per-plugin tables |
| Chat provider adapters | 🫙 artifact | `ChatGptChatService`, `ClaudeChatService`, `DeepSeekChatService` classes exist (artifact scan) — multiple provider adapters ship, but no provider was configured or called in verification |
| Knowledge-search tooling | 🫙 artifact | `SearchKnowledgeDataToolEventHandler` / `SearchKnowledgeDataListToolEventHandler` on all three lanes — tool-call handlers connecting chat to knowledge data (the ezyrag connection point), not executed |
| Admin chat test console | 🫙 artifact | `chat.html` template + the chat/stream route — the admin UI includes an interactive console for exercising configured services; never driven in verification |
| Scale | measured | 37 admin API routes; socket lane present but unexercised (no socket service in dev compose) |

## Entity model

No own tables — verified in information_schema. Skill-library entities (skills, revisions, languages) and chat profiles persist through core/platform storage — most likely `ezy_settings` key-value and core content stores (exact layout ❓ not extracted, see known gaps). The web-lane artifact scan mentions `EzyAIChatProfileRepository`/`EzyAILinkRepository`, which suggests repository interfaces over core-managed storage rather than plugin-prefixed tables.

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
- The distinction between `ai-skills` (5 routes) and `skill-library` (19 routes) — local vs marketplace scope inferred from names and templates, not verified.
- Which fields a chat-service profile carries (API keys, model names, temperature) — unverified; needed before any provider onboarding estimate. Profile credential custody (encryption at rest) is the same open question class as ezymail provider credentials.
- Skill-package format (what `add-package` accepts — zip layout, manifest, versioning) — unverified despite being the publish/download currency of the marketplace library.
- Socket lane entirely unexercised.

## Evidence log — 2026-11-30

1. Installed ezyai 0.2.0 on the sandbox compose project, activated with graphql + ezychat dependencies, restarted; admin+web 200, migrations applied (no plugin tables expected or found).
2. Route inventory: **37 admin API routes** counted from live admin-server.log — families: skill-library 19, ai-chat-services 10, ai-skills 5, settings + misc.
3. Tables: **0 `ezyai_*` tables** in information_schema — verified state-in-settings design.
4. Earlier artifact scan (carried forward): provider adapter classes, knowledge-search tool handlers, web catalog templates (`skill-library.html`, `my-skill-library.html`).

[Back to the plugin index](README.md)
