# Lane C content/AI/vertical free-plugin deep dive

**Corpus integration note (2026-12-10):** this report is preserved as artifact-level lane evidence. It is **not** runtime verification. Before inclusion, the coordinating session spot-checked the highest-impact ezyarticle claim against a freshly downloaded marketplace artifact: the artifact hash matches the lane report, `ExtractUrlControllerService` validates only the original external URL, uses Jsoup with `followRedirects(true)`, and has no explicit artifact-level response-size cap in the inspected code. Redirect-target revalidation/SSRF impact remains runtime-unverified. Treat all other lane-only claims as artifact evidence requiring runtime confirmation where marked.

Scope: 14 free EzyPlatform plugin/theme entries assigned to lane C. Exact core-1.6.3 artifact ZIPs were downloaded for every entry, extracted, SQL-inventoried, and plugin-owned jars were decompiled with CFR. Evidence is artifact-only unless a sentence explicitly cites the existing corpus runtime verification. EzyERP is outside this lane; no EzyERP artifact was inspected.
Evidence discipline: artifact paths below are ZIP-relative; class names are decompiled artifact classes. Marketplace `latestVersion` is catalog metadata, while artifact facts come from the exact downloaded ZIP hash. No production or destructive verification was run.
## Cross-plugin risk summary
1. **Unauthenticated outbound URL fetching / possible SSRF:** ezyarticle `GET /ezyarticle/api/v1/editorjs/extract-url` fetches user URLs server-side, follows redirects, lacks visible response-size caps, and is unauthenticated in the web lane.
2. **Stored-XSS supply chain:** ezyarticle only script-tag-escapes comments while freestyle/ezyblog interpolate comment content and author names directly into generated HTML.
3. **Sensitive-data egress and declassification:** ezyai sends conversations/knowledge/tool output to third-party AI providers; ezyrag can ingest posts/products/media without visible publication/privacy filtering and sends chunks to embedding providers.
4. **Credential/configuration custody gaps:** WordPress stores JDBC credentials in a plain object setting; ezyvector uses one global API key and its unset-key behavior needs verification; webhook tokens and AI provider keys require strict operational custody even when hashed/encrypted at rest.
5. **Migration/data-integrity hazards:** game-master-server/ezygame/ezychat migrations drop real old columns or tables; WordPress advances migration state despite per-row failures; ezyrag can leave stale vectors and has duplicate migration DDL; ezyseo accepts path-like link types and reaches unnormalized sitemap path construction; parent runtime later proved the primitive is self-contained for privileged writes and also exposes conditional unauthenticated encoded `.xml` reads through the public per-type sitemap route once the lexical intermediate directory exists.
## Machine-readable companion
The JSON companion `C-content-ai-vertical-summary.json` contains the canonical per-plugin fields, exact hashes, module types, tables, endpoints, risks, evidence status, and open questions. This Markdown expands the evidence narrative.

## ezyarticle
### Metadata
- Marketplace latest/version analyzed: `1.5.9` / `1.5.9`; updated `2026-12-08` UTC; category `Blog`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `8536450` bytes, SHA256 `cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a`.
- Marketplace module types `['web-plugin', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
The artifact is the central content substrate for this lane: posts, pages, terms, menus, comments, fragments, personalized feeds, post histories, media links, and user/admin authorship. The heuristic route inventory found 211 routes (164 admin, 46 web, 1 SDK-inherited), and bytecode shows many event handlers/SPI functions (`fetch_post_by_id`, `check_post_exists_by_id`, page-fragment registration, term/post lookup functions) plus appenders for indexes, links, scheduling, personalized feeds, and comment/post maintenance.

The narrow 1.5.8→1.5.9 release diff already documented in the corpus is confirmed as small: artifact comparison found only the SDK result/schema change that adds `summary` to `fetch_post_by_id`; the full 1.5.9 artifact nevertheless contains the much larger accumulated content subsystem. No new migration file is attributable to the 1.5.9 diff.

The most important new artifact finding is the EditorJS URL extractor. `ExtractUrlControllerService.editorjsExtractUrl` validates blank/URL/external-url shape, then calls `Jsoup.connect(url)` with a browser-like user agent, `timeout(3000)`, and `followRedirects(true)`, parses title/description/og:image, and returns metadata. The web controller is not annotated `@Authenticated`; the admin controller is. Even if the platform validator correctly rejects direct internal IPs, the artifact does not revalidate redirect targets, so an attacker-controlled public URL may redirect inside the network. It also has no visible content-length cap. This should be treated as a high-priority sandbox probe before exposing the web lane.

The second major boundary is rendering. `EzyArticleRequestToModelConverter` stores comments after `Htmls.escapeScriptTag`; inspection of `Htmls` shows targeted script-tag escaping, not a general HTML sanitizer. Freestyle/ezyblog templates interpolate `comment.content` into JavaScript template literals and use raw HTML rendering patterns. This is not merely a theme cosmetic issue: it is a stored-XSS chain for comment-capable deployments unless another layer enforces plain text or moderation.

Positive controls also exist: post passwords are hashed through the platform `PasswordManager`; the admin setting config generates `ezyarticle_post_password_token_secret`; and admin APIs are generally feature/authentication annotated. These do not mitigate comment HTML or the URL-fetch boundary.

Key classes/files: `ezyarticle/admin/plugins/ezyarticle/resources/scripts/*.sql`, `org.youngmonkeys.ezyarticle.sdk.controller.service.ExtractUrlControllerService`, `org.youngmonkeys.ezyarticle.sdk.util.Htmls`, `org.youngmonkeys.ezyarticle.sdk.converter.EzyArticleRequestToModelConverter`, `org.youngmonkeys.ezyarticle.admin.appender.AdminPersonalizedSharedFeedRefillAppender`, `org.youngmonkeys.ezyarticle.admin.appender.AdminPostTitleIndexAppender`, `org.youngmonkeys.ezyarticle.web.event.WebGetPostByIdEventHandler`.

Representative routes/endpoints: `GET /ezyarticle/api/v1/editorjs/extract-url`, `POST /api/v1/posts/add`, `PUT /api/v1/posts/{id}`, `POST /api/v1/convert-content`, `GET /api/v1/editorjs/extract-url`, `GET/POST/PUT/DELETE /api/v1/posts*`, `GET/POST/PUT/DELETE /api/v1/comments*`, `GET/POST/PUT/DELETE /api/v1/terms*`, `GET /api/v1/pages/fragments*`

Jobs/appenders/socket entry points: `AdminPersonalizedSharedFeedRefillAppender`, `AdminPersonalizedFeedRefillAppender`, `AdminPostTitleIndexAppender`, `AdminPostLinkAppender`, `AdminTermIndexAppender`, `AdminTaggedSystemDataIndexAppender`, `AdminSchedulePostStatusAppender`, `AdminPublishedPostChildrenCountAppender`.

### Data model and migrations
- SQL files `43`; created tables `14`; altered-table families `13`.
- Key tables: `ezyarticle_posts`, `ezyarticle_terms`, `ezyarticle_comments`, `ezyarticle_post_medias`, `ezyarticle_term_medias`, `ezyarticle_personalized_contents`, `ezyarticle_personalized_feeds`, `ezyarticle_post_schedules`.
- Most DROP statements are index/primary-key restructuring, not table drops; no DROP TABLE observed in 1.5.9 inventory.
- 43 SQL files and many ALTERs make interrupted upgrades hard to reason about; verify migration history before upgrading production.
- Password-protected post cookies depend on generated ezyarticle_post_password_token_secret; rotating it invalidates access cookies but is not data loss.

### Integration/trust boundaries
Integrations: `themes freestyle/ezyblog render posts/pages/comments`, `wordpress migrator writes posts/terms/comments`, `ezyocr stores OCR scripts as OCR_BUSINESS_SCRIPT posts`, `ezyai stores AI_SKILL/KNOWLEDGE_DATA posts`, `ezyrag ingests ezyarticle_posts`, `ezyseo uses core links and content URLs`, `external URLs fetched by EditorJS extract-url`.

- Unauthenticated web GET /ezyarticle/api/v1/editorjs/extract-url server-side fetches a user-supplied URL with Jsoup, follows redirects, uses a 3 second timeout, and has no artifact-visible response-size cap. Initial isValidExternalUrl validation is not re-applied to redirects in the plugin code, so public-to-private redirect SSRF must be treated as possible until runtime-tested.
- Comments/questions/answers pass through Htmls.escapeScriptTag only; other HTML/event-handler markup is not removed. Themes then insert comment.content and author names into HTML/JS template literals, so stored XSS risk is high unless moderation/content-type assumptions prevent it.
- Post passwords are hashed with the platform PasswordManager before storage and a generated token secret encrypts password cookies; this is a positive custody control.
- Posts, pages, comments, author names/emails/URLs and personalized-feed data are personal/content data; private/post-password semantics must be preserved by downstream consumers such as ezyrag.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Confirms the narrow 1.5.9 summary diff and adds concrete security evidence for unauthenticated redirect-following URL extraction plus script-only comment filtering. Existing runtime content CRUD/render knowledge is not duplicated as a new finding.

### Open questions
- Does DefaultValidator.isValidExternalUrl block all loopback/link-local/cloud-metadata IP forms, and does any layer revalidate redirect targets?
- Which comment content types are intended to be rendered as HTML versus text, and do all themes honor that distinction?
- Does fetch_post_by_id summary delivery work through the socket lane in 1.5.9 (existing 1.6.3 rehearsal did not invoke it)?
- How exactly do private/password-protected posts behave in personalized feeds, search indexes, and ezyrag ingestion?

## ezyvector
### Metadata
- Marketplace latest/version analyzed: `0.0.5` / `0.0.5`; updated `2026-09-10` UTC; category `AI`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `253303` bytes, SHA256 `94283686a4b8df4ea2874f62f31a044fd054f5dad8b623434cae7345bb32842b`.
- Marketplace module types `['web-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezyvector is not only a schema. Bytecode shows a real embedded vector store with three MySQL metadata/data tables plus a local file-backed segment format. `EzyVectorFileStorage` writes normalized vectors to `vectors.dat`, point IDs to `point_ids.dat`, backfill state to `backfill.progress`, and HNSW state to `hnsw.dat` under `collections/<id>/segments/000001`. Exact fallback search performs cosine scoring over normalized vectors. `HnswIndex` uses maxM 16 and efConstruction 200, concurrent maps, read/write locking, file magic/version headers, and atomic save behavior; invalid vectors encountered during index build are skipped with warnings.

The write path is important: `EzyVectorService.upsert` saves MySQL rows under a write lock, then writes file storage, then updates the HNSW index. There is no distributed transaction spanning those three systems. A dimension/IO failure after the database save can therefore produce partial state. This matches the existing sandbox note that live storage exists but operational consistency was questionable.

Access control is API-key based rather than platform user/session based. The validator supports exact IP, CIDR, and range allowlists and multiple key header/query spellings. The positive part is encrypted password-setting custody; the negative part is a single global key for all collections. Because validation uses `Objects.equals(apiKey, apiKeyInDb)` without an explicit nonblank database-key check, an unset/null configuration may compare equal to a missing key. That is not proven without runtime inspection of `getPasswordValue`, so it is an open question, but it is high impact.

Resource controls are weak: request validators do not cap batch size, payload size, vector count, or search limit beyond requiring positive values. Even an authenticated client can impose large memory/CPU/IO cost. This matters because the API is intentionally server-to-server and may be exposed beyond the admin lane.

Key classes/files: `ezyvector/admin/plugins/ezyvector/resources/scripts/scripts.sql`, `org.youngmonkeys.ezyvector.web.validator.WebEzyVectorCollectionValidator`, `org.youngmonkeys.ezyvector.service.EzyVectorService`, `org.youngmonkeys.ezyvector.storage.EzyVectorFileStorage`, `org.youngmonkeys.ezyvector.hnsw.HnswIndex`, `org.youngmonkeys.ezyvector.service.EzyVectorSettingService`.

Representative routes/endpoints: `PUT /ezyvector/collections/{collectionName}`, `GET /ezyvector/collections/{collectionName}`, `PUT /ezyvector/collections/{collectionName}/points`, `POST /ezyvector/collections/{collectionName}/points/delete`, `POST /ezyvector/collections/{collectionName}/points/search`, `GET /api/v1/vector-collections`, `GET /api/v1/vector-collections/{collectionId}/points`, `GET /api/v1/vector-collections/{collectionId}/segments`

### Data model and migrations
- SQL files `1`; created tables `3`; altered-table families `0`.
- Key tables: `ezyvector_collections`, `ezyvector_collection_points`, `ezyvector_collection_segments`.
- No destructive SQL observed.
- Vectors are duplicated across MySQL mediumblob rows and local segment files; a failed write can leave database rows, segment files, and HNSW state inconsistent.
- Local data directory is controlled by ezyrag_vector_data_dir even in the ezyvector plugin; renaming or collision with ezyrag configuration can move or mix vector data.

### Integration/trust boundaries
Integrations: `ezyrag EZYVECTOR vector-database adapter`, `embedded MySQL + local file storage; optional REST consumers authenticated by API key`.

- API authentication accepts api-key/api_key/apikey request values, bearer token, or x-api-key and exact-compares it to password setting ezyvector_vector_collections_api_key. There is one global key for all collections, no per-collection authorization.
- If both supplied key and stored password setting are null, the exact Objects.equals check can succeed; whether an unset install actually returns null must be sandbox-tested before relying on default-deny behavior.
- Optional IP allowlist supports exact IPv4, CIDR, and ranges and uses first forwarded/client IP according to platform proxy mode.
- Point validators require non-empty vectors/point IDs but impose no batch-count, payload-size, or upper search-limit cap.
- Vector payloads can embed sensitive source metadata; vector rows are not inherently access-controlled by the source document ACL.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Corrects/deepens the access-control question: API-key custody, IP allowlist, one-global-key scope, missing resource caps, file/HNSW layout, and DB/file/index partial-write consistency are now artifact-evidenced.

### Open questions
- What does getPasswordValue return when the API key has never been set: null, empty string, or generated value?
- Does concurrent upsert/search remain correct under multiple web-lane instances or multiple JVMs sharing one MySQL database but separate local disks?
- What is the intended backup/restore procedure for vectors.dat, point_ids.dat, hnsw.dat, and backfill.progress relative to MySQL backup?
- Does HNSW search exactly match fallback cosine search for edge cases such as zero vectors, duplicate points, and partial backfills?

## game-master-server
### Metadata
- Marketplace latest/version analyzed: `0.0.8` / `0.0.8`; updated `2026-11-26` UTC; category `Game`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `401875` bytes, SHA256 `b9d1a5b7d65cd940f637949f119bb87f1b8624c57ca46bb47562a4fd01533a48`.
- Marketplace module types `['web-plugin', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
game-master-server is the coordination layer between the platform and game server instances. The registry is intentionally small: `game_master_server_instances` and `game_master_server_server_info`, while richer game/world state belongs to ezygame. Admin routes cover game servers, instances, metadata, player counts, target bot counts, status, heartbeat, and broker connection settings. Web routes expose read-only server/instance discovery plus token validation.

The socket lane has a dedicated `game-master-server` zone. `SocketGameMasterServerUserLoginController` rejects missing or invalid user tokens and requires the `game_master_server_subscriber` role for admin socket login. `SocketGameMasterBrokerController` handles `instance.subscribe` and `bot.status`; other messages are broadcast as broker messages to all users in the zone. This is a powerful trust boundary: a mistake in login or zone partitioning can turn broker traffic into cross-game broadcast.

A notable operational control is automatic provisioning of a subscriber admin identity. `AdminGameMasterServerSubscriberAdminService` creates role `game_master_server_subscriber`, creates admin user `game_master_server_subscriber` if absent with a random UUID password and random web email, or adds the role to an existing account. The password is high entropy, but the account is real and persistent. The artifact does not document rotation, disablement, or resistance to admin password-reset flows.

The 0.0.8 migration is not risk-free: `alter_tables_1.sql` drops `host`, `server_key`, `room_id`, and `room_name`. If operators need those historical values, they must back them up before upgrade. Existing corpus already runtime-verified registry behavior on sandbox; socket broker semantics remain artifact-only.

Key classes/files: `game-master-server/admin/plugins/game-master-server/resources/scripts/alter_tables_1.sql`, `org.youngmonkeys.game.master.server.socket.plugin.controller.SocketGameMasterServerUserLoginController`, `org.youngmonkeys.game.master.server.socket.plugin.controller.SocketGameMasterBrokerController`, `org.youngmonkeys.game.master.server.admin.service.AdminGameMasterServerSubscriberAdminService`, `org.youngmonkeys.game.master.server.web.controller.api.WebGameServerController`.

Representative routes/endpoints: `GET /api/v1/game-master-server/validate-token`, `GET /api/v1/game-master-server/game-servers`, `GET /api/v1/game-master-server/game-server-instances`, `GET /api/v1/game-master-server/game-servers/{id}/instances`, `GET/POST/PUT/DELETE /api/v1/game-servers*`, `GET/POST/PUT/DELETE /api/v1/game-server-instances*`, `PUT /api/v1/game-server-instances/{id}/heartbeat`

Jobs/appenders/socket entry points: `socket PluginEntryLoader`, `WebEzyGameFetchInstanceInfoMapEventHandler`.

### Data model and migrations
- SQL files `6`; created tables `2`; altered-table families `2`.
- Key tables: `game_master_server_instances`, `game_master_server_server_info`.
- alter_tables_1.sql drops host, server_key, room_id, and room_name after restructuring instance identity; these are real old-column data-loss operations, not merely index maintenance.
- No rollback script restores those columns or their values.

### Integration/trust boundaries
Integrations: `ezygame rooms use instance_id as a logical reference`, `sites plugin supplies server registry primitives for admin lane`, `game server nodes register/report heartbeat over admin APIs`, `socket zone game-master-server handles login and broker messages`.

- Socket user login rejects missing/invalid token; admin socket login requires role game_master_server_subscriber.
- Plugin initialization creates or reuses a real admin account named game_master_server_subscriber with a random UUID password and assigns a high-priority role; lifecycle/disable/reset behavior is not documented.
- Web APIs are @Authenticated but not role-scoped in the inspected controllers; any authenticated web user can enumerate game server/instance metadata including host, TCP/UDP ports, websocket URL, status, player counts, and instance UUID. This may be intentional matchmaking disclosure but is infrastructure information exposure if not.
- SocketGameMasterBrokerController broadcasts brokerMessage to all users in a zone for unrecognized commands; broker authentication/isolation depends on socket login context and needs runtime verification.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Adds exact subscriber-admin provisioning, user-visible infrastructure response fields, broker broadcast behavior, and real dropped migration columns.

### Open questions
- Is game_master_server_subscriber ever disabled, rotated, or restricted to socket-only use, and can normal admin-password-reset flows attack it?
- Which broker messages are trusted and how are zone/room boundaries enforced under concurrent game instances?
- Can authenticated users infer or access internal infrastructure they should not see through the instance list?
- How are stale/dead instances reaped?

## ezygame
### Metadata
- Marketplace latest/version analyzed: `0.1.1` / `0.1.1`; updated `2026-11-30` UTC; category `Game`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `2372321` bytes, SHA256 `dfdac365099c231be772a2f08808bbdd5c872501074df51b28555d0306d01cfa`.
- Marketplace module types `['web-plugin', 'socket-app', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.
- Packaging discrepancy: marketplace advertises `socket-app`, but the artifact contains no socket-app module.

### Artifact/mechanism inventory
ezygame is a large game-management and MMORPG schema artifact, not a complete gameplay server. The artifact contains 48 SQL files and 52 created tables covering games, metrics, achievements, rooms, releases/bundles, characters, guilds, quests, inventories, pets/companions, mail, academies, fortresses, cash items/logs, shared storage, and market listings. Existing corpus runtime evidence confirms 51 physical tables on sandbox and 58 admin plus 7 web routes; the exact 0.1.1 artifact inventory here counts 52 CREATE statements because it includes all packaged scripts, not only tables observed in one migrated database.

The HTTP surface is management/catalog oriented: games, metrics, event metrics, achievements, bots, rooms, releases, bundles, leaderboard lookup, manifests, and downloads. The socket lane is a plugin in zone `game`; `SocketBrokerMessageController` listens for `BROKER_MESSAGE` and collects all `BrokerMessageDataHandler` beans across plugin/app contexts. There is no socket-app artifact despite marketplace metadata advertising one.

Monetary/game-asset trust boundaries must not be overstated. `ezygame_game_account_cash_items`, `cash_logs`, item containers, and market listings model cash-shop inventory and player-market economics, but scanned classes expose repositories/pagination rather than transactional payment/order/inventory workflows. No payment provider integration, purchase endpoint, inventory transaction service, or anti-double-spend workflow was found in the HTTP lanes. Treat the schema as a foundation for trusted game-server code, not a ready economy backend.

Release distribution is comparatively mature. `AdminEzyGameReleaseValidator` validates names/platform/architecture/version/store URL/checksum/duplicates/extension/size and `validateReleaseFile` computes SHA-256 when an expected checksum is supplied. `EzyGameReleaseFileManager` permits common executable/installer/mobile extensions and stores under upload folder `ezygame/games/<gameName>/release`. Checksum equality proves integrity against a supplied value, not publisher authenticity; no signature validation was found.

The migration risk is already runtime-verified in the corpus: first-boot bean initialization seeds metrics before migrations and is skipped after `ezygame_metrics` is missing; later `alter_tables_1.sql` fails harmlessly because CREATE scripts already use post-ALTER names. The artifact adds precision that this ALTER also backfills `game_id` from `game_name` and then drops `game_name` in four metric/achievement tables. Backups and migration-history inspection are mandatory before upgrades with existing data.

Key classes/files: `ezygame/admin/plugins/ezygame/resources/scripts/alter_tables_1.sql`, `org.youngmonkeys.ezygame.admin.config.AdminEzyGameMetricConfig`, `org.youngmonkeys.ezygame.admin.validator.AdminEzyGameReleaseValidator`, `org.youngmonkeys.ezygame.manager.EzyGameReleaseFileManager`, `org.youngmonkeys.ezygame.socket.plugin.controller.SocketBrokerMessageController`, `org.youngmonkeys.ezygame.socket.plugin.PluginEntryLoader`.

Representative routes/endpoints: `GET/POST/PUT/DELETE /api/v1/games*`, `GET/POST/PUT/DELETE /api/v1/metrics*`, `GET/POST/PUT/DELETE /api/v1/achievements*`, `GET/POST/PUT/DELETE /api/v1/event-metrics*`, `GET/POST/PUT/DELETE /api/v1/game-releases*`, `GET/POST/PUT/DELETE /api/v1/game-bundles*`, `GET /api/v1/metrics/{id}/leaderboard`, `GET /api/v1/ezygame/rooms`, `GET /api/v1/game-bundles/manifest`, `GET /api/v1/game-releases/latest`

Jobs/appenders/socket entry points: `AdminEzyGamePlayerAchievementIndexAppender`, `AdminEzyGameGameIndexAppender`, `AdminEzyGameRoomIndexAppender`, `GameEventUpdateMetricEventHandler`.

### Data model and migrations
- SQL files `48`; created tables `52`; altered-table families `8`.
- Key tables: `ezygame_games`, `ezygame_metrics`, `ezygame_event_metrics`, `ezygame_player_metrics`, `ezygame_achievements`, `ezygame_player_achievements`, `ezygame_rooms`, `ezygame_game_bundles`, `ezygame_game_releases`, `ezygame_characters`, `ezygame_game_accounts`, `ezygame_game_account_cash_items`, `ezygame_game_account_cash_logs`, `ezygame_items`, `ezygame_market_listings`.
- alter_tables_1.sql converts game_name to game_id in metric/achievement tables, then drops the old game_name columns in four tables. Backfill logic exists, but failure/interruption can leave unmapped or zero game_id rows.
- Existing live evidence shows AdminEzyGameMetricConfig seeds metrics before migrations on first boot, so property-seeded metrics are skipped until restart; the ALTER also fails harmlessly because CREATE scripts are already post-ALTER.
- Marketplace includeModuleTypes advertises socket-app but artifact 0.1.1 contains no socket-app module.

### Integration/trust boundaries
Integrations: `game-master-server instance_id logical integration`, `socket zone game receives broker messages and collects BrokerMessageDataHandler beans from plugin/app contexts`, `release/bundle files stored in platform upload tree`, `MMORPG SDK schema intended for game-server-side direct repository use`.

- Release validation checks game name safety, platform, architecture, version, duplicate versions, extension, size, store URL, checksum shape, and can compare computed SHA-256 to a supplied checksum. Allowed extensions include executables/installers/mobile packages.
- No payment processing or transactional inventory/economy write API is wired into HTTP; cash items/logs and market listings are schema/repository machinery, not a complete economy service.
- Metric expressions are admin-authored SQL/Javascript-shaped configuration. Their execution scheduler/interpreter remains unverified; treat them as privileged code/config and do not expose authoring to low-trust admins.
- Game/world data is highly sensitive player state (characters, currency, inventory, guilds, mail) but is intentionally consumed by trusted game servers through SDK repositories rather than public HTTP.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Confirms existing schema-only/MMORPG and migration-defect findings; adds exact release validation/checksum/extension controls and clarifies that cash/market tables are not a wired payment/economy service.

### Open questions
- Who/what executes metric select/update/change expressions, under what SQL/JS sandbox, and on what schedule?
- Is the game-master instance_id relationship validated or merely numeric?
- Are release downloads virus/scam safe beyond checksum equality (signature, publisher identity, immutable release policy)?
- Why does marketplace metadata still advertise socket-app when the artifact omits it?
- How should operators recover or re-run skipped metric seeds after first boot?

## ezyblockchain
### Metadata
- Marketplace latest/version analyzed: `0.0.4` / `0.0.4`; updated `2026-11-27` UTC; category `Utilities`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `23279197` bytes, SHA256 `d931f5d1c9895b36fa8f4bb89380d2621e345858d0b03598357fadddbd53fdf8`.
- Marketplace module types `['web-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezyblockchain is an EVM chain indexer/scanner plus wallet-linking plugin. It is not a wallet, payment processor, signing service, or custody system: scans found no `Credentials`, private-key handling, `sendTransaction`, or transaction-signing path. Chain configuration is stored in `ezyblockchain_chains`, including `rpc_http_urls`; default current chain setting is `0x38` (BNB Smart Chain) when unset.

The scanner `Pipeline` runs per-chain threads, tracks processing-height state, processes blocks/transactions/addresses/NFTs, sleeps a configured delay, and backs off retries up to about 3000 ms. `Web3jManager` round-robins `Web3j` clients over configured RPC URLs and rebuilds clients when the URL set changes; no health-check or eviction logic was observed. `TransactionProcessor` fetches receipts in parallel and, when `storeAllData` is false, keeps only transactions whose from/to touches a registered NFT contract address. This selective indexing has a clear consequence: ordinary wallet/token history may be absent even though explorer endpoints exist.

One suspicious extractor line maps `transfer.getToAddress()` to `BAddressTxType.FROM`. However, static scans did not find an invocation path for that extractor/service in the artifact classes scanned. It should be registered as a latent correctness concern, not asserted as active corruption without runtime evidence.

Wallet linking is the highest-risk active feature. `LinkWalletAddressValidator` calls `Web3js.verifySignature(walletAddress, walletAddress, sign)`, and `Web3js` implements the Ethereum personal-message prefix/ecrecover check. Because the signed message is only the address, a captured signature has no nonce, expiry, domain separation, chain/platform binding, or intended action. This is replayable proof. The artifact also does not enforce one-wallet-to-one-account globally. These are design limitations even though cryptographic ecrecover itself is correctly shaped.

The schema has no reorg/orphan/canonical fields. If the scanner stores a block/transaction later reorged out, artifact-visible logic has no representation for invalidating it. Scanner behavior remains the key sandbox verification target.

Key classes/files: `ezyblockchain/admin/plugins/ezyblockchain/resources/scripts/scripts.sql`, `org.youngmonkeys.ezyblockchain.admin.pipeline.Pipeline`, `org.youngmonkeys.ezyblockchain.manager.Web3jManager`, `org.youngmonkeys.ezyblockchain.admin.processor.TransactionProcessor`, `org.youngmonkeys.ezyblockchain.admin.extractor.AddressAndTxTypesExtractor`, `org.youngmonkeys.ezyblockchain.validator.LinkWalletAddressValidator`, `org.youngmonkeys.ezyblockchain.util.Web3js`.

Representative routes/endpoints: `POST /ezyblockchain/api/v1/users/me/link-wallet-address`, `GET /ezyblockchain/api/v1/users/me/wallet-addresses`, `POST /ezyblockchain/api/v1/admins/me/link-wallet-address`, `GET /ezyblockchain/api/v1/chains/{chainId}/blocks`, `GET /ezyblockchain/api/v1/chains/{chainId}/transactions`, `GET /ezyblockchain/api/v1/chains/{chainId}/addresses/{address}/transactions`, `GET /ezyblockchain/api/v1/chains/current`, `POST /api/v1/chains/add`, `POST /api/v1/{chainId}/processors/start`, `POST /api/v1/{chainId}/processors/stop`, `GET /api/v1/{chainId}/processing-block-height`

Jobs/appenders/socket entry points: `per-chain scanner Pipeline threads`.

### Data model and migrations
- SQL files `2`; created tables `9`; altered-table families `9`.
- Key tables: `ezyblockchain_processing_block_height`, `ezyblockchain_processed_block_height`, `ezyblockchain_chains`, `ezyblockchain_blocks`, `ezyblockchain_transactions`, `ezyblockchain_transfers`, `ezyblockchain_addresses`, `ezyblockchain_address_transactions`, `ezyblockchain_nfts`.
- alter_tables_1.sql is primarily primary-key/index restructuring; no DROP COLUMN/DELETE/TRUNCATE observed.
- Scanner has no canonical/orphaned/reorg marker columns, so chain reorganizations can leave incorrect history unless external compensation exists.
- NFT metadata is varchar(500), far smaller than many real metadata JSON documents; indexing can truncate/fail depending database mode.

### Integration/trust boundaries
Integrations: `EVM JSON-RPC HTTP endpoints configured per chain`, `read-only web3j scanning/indexing`, `wallet addresses linked to platform users/admins through personal_sign verification`, `no ezyerp integration observed`.

- No private-key custody, signing, or transaction submission classes were found; artifact is read-only indexing plus signature-verified wallet linking.
- Wallet linking verifies Ethereum personal_sign over the wallet address itself. There is no nonce/challenge/domain/expiry in the message, so signatures are replayable across time and potentially across installations that use the same message.
- saveUserWalletAddress lowercases and saves per-user metadata if absent; no global uniqueness enforcement was observed, so one wallet can potentially be linked to multiple accounts.
- Public chain-data endpoints are unauthenticated, which is normal for explorer-like data but exposes indexed address/transaction relationships and NFT data to anyone.
- Linking a wallet creates a pseudonymous financial-behavior association with a platform account; treat as sensitive personal data.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Deepens OQ-56: exact scanner loop, round-robin RPC behavior, selective NFT filtering, wallet signature replay limitations, lack of global wallet uniqueness, and latent address-type extractor concern.

### Open questions
- Does any production runtime actually invoke AddressAndTxTypesExtractor/address transaction indexing? Static scans found no invocation, so the FROM/TO inversion-looking line may be latent rather than active.
- How are chain reorganizations handled, if at all?
- Does round-robin RPC selection ever evict unhealthy endpoints, or can one bad endpoint repeatedly fail scanning?
- Are public explorer endpoints intended to be anonymous in production?
- What exact chain ID/network validation prevents operators from indexing unintended networks?

## ezyiot
### Metadata
- Marketplace latest/version analyzed: `0.0.4` / `0.0.4`; updated `2026-11-26` UTC; category `IoT`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `426714` bytes, SHA256 `f999d51a72b9c3d9c24373fbb67ce100a6337d6c5969d125190d93cdf2b778b4`.
- Marketplace module types `['web-plugin', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezyiot combines a minimal device registry with an embedded MQTT broker. The registry has exactly one own table, `ezyiot_devices`, containing owner type/id, product id, client id, username, password hash, activation status, and connection status. Admin CRUD is small and feature-gated; no public web device API was found.

The socket lane is the important part. `UserLoginController` accepts device credentials directly (not a platform user token), checks activated status and optional client-id binding, validates the password hash, rewrites the socket username, and sets socket user type `DEVICE`. Existing runtime verification already proved anonymous/wrong-credential connections are rejected and an activated device can complete a QoS0 round trip when the socket lane is started correctly.

The broker implementation is not a full multi-tenant MQTT broker. It keeps retained messages, sessions, clients, subscriptions, and wills in memory; supports wildcards and some MQTT5 properties; caps effective QoS at 1; rejects shared subscriptions; and prevents wildcard filters beginning `+` or `#` from matching `$` topics. The artifact does not show per-device or per-owner topic ACLs. Consequently, one compromised device credential can potentially subscribe to or publish into unrelated normal topics. This is the central production risk.

The embedded server does have TLS plumbing (`SSLContext` and secure transport classes), but artifact inspection alone does not establish safe default deployment. Existing live sandbox evidence showed plaintext `ssl:false`; production use requires explicit TLS configuration, network restriction, and topic isolation review.

Key classes/files: `ezyiot/admin/plugins/ezyiot/resources/scripts/scripts.sql`, `org.youngmonkeys.ezyiot.socket.plugin.controller.UserLoginController`, `org.youngmonkeys.ezyiot.service.EzyIoTDeviceService`, `org.youngmonkeys.ezyiot.socket.plugin.broker.SocketEzyIoTMqttBroker`, `org.youngmonkeys.ezyiot.mqtt.EzyIoTMqttTopics`, `org.youngmonkeys.ezyiot.socket.plugin.mqtt.MqttServer`.

Representative routes/endpoints: `GET /api/v1/devices`, `POST /api/v1/devices/add`, `PUT /api/v1/devices/{id}`, `PUT /api/v1/devices/status`, `DELETE /api/v1/devices`

Jobs/appenders/socket entry points: `socket PluginEntryLoader`, `embedded MQTT server/broker`.

### Data model and migrations
- SQL files `1`; created tables `1`; altered-table families `0`.
- Key tables: `ezyiot_devices`.
- Single-table schema; no destructive migration observed.
- Broker retained messages, sessions, subscriptions, and client state are memory-resident; restart loses retained/persistent-session state even if device registry persists.

### Integration/trust boundaries
Integrations: `ecommerce product linkage for device owner/product model`, `MQTT 3.1.1/MQTT5-shaped embedded broker over TCP/WebSocket`, `device identity mapped into socket user type DEVICE`.

- Device passwords are hashed with the platform PasswordManager and verified with isMatchingPassword; admin responses do not include password hashes.
- Socket login accepts device username/password without a user access token, requires ACTIVATED device status, enforces optional stored clientId equality, rewrites the socket username to the device username, and marks the principal DEVICE.
- No topic ACL/ownership check was observed. Any authenticated device can potentially publish/subscribe to ordinary topics, including wildcard filters, subject only to the rule that wildcard filters starting +/# do not match $ topics.
- Broker caps effective QoS at 1, rejects shared subscriptions, implements retained messages and wills in memory, and only partially supports MQTT5 properties.
- TLS support exists through SSLContext wiring, but the verified sandbox instance logged ssl:false; operators must explicitly configure TLS before exposing port 1883.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Adds exact broker multi-tenancy/QoS/retention behavior and confirms password hashing/client-id binding beyond the prior MQTT connectivity verification.

### Open questions
- What exact topic namespace convention is intended, and should devices be restricted to owner/product-specific prefixes?
- Are retained messages and persistent sessions intentionally volatile?
- What packet-size/rate limits exist to prevent device-authenticated broker abuse?
- Does WebSocket MQTT use the same authentication and TLS controls as TCP MQTT?
- How are device credentials rotated or revoked at scale?

## ezyocr
### Metadata
- Marketplace latest/version analyzed: `0.0.3` / `0.0.3`; updated `2026-11-20` UTC; category `AI`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `166379` bytes, SHA256 `1b42a0e6e22688f15120e9c6489c0907ba9204ceffbb200e0132a47b20e5012b`.
- Marketplace module types `['admin-plugin']`; artifact module types `['admin-plugin']`.

### Artifact/mechanism inventory
ezyocr 0.0.3 is an administrative distribution point for OCR business scripts, not a server-side OCR pipeline. The artifact contains only an admin-plugin module and no SQL. `AdminOcrBusinessScriptService` reuses ezyarticle: scripts are posts whose type is `OCR_BUSINESS_SCRIPT`; categories are terms of type `OCR_BUSINESS_SCRIPT_CATEGORY`. Validators require title/content, cap title/description/category/content lengths (content max 300000), enforce unique title slug, valid featured image, and DRAFT/PUBLISHED status. Publish/unpublish/delete delegate to ezyarticle post state transitions, with delete meaning trash.

The bundled `waybill_cn_extended.txt` is a Python script using `ezyocr.business.BusinessScript` and extraction helpers. It extracts Chinese waybill fields: carrier, tracking/master tracking, recipient-derived customer code, product name, quantity, and weight. It declares `media_link_path` `/ezydelivery/api/v1/delivery-order-codes/{code}/medias/{media_id}`, strongly suggesting a downstream ezydelivery integration, but this artifact contains no endpoint that writes scan results into ezydelivery or any other business table.

The GitHub app-release machinery is real. `AdminGithubReleaseFetcher.fetchLatestRelease` GETs the configured API URL/repository latest-release endpoint with `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28`, user agent `ezyocr-admin-plugin`, and 15000 ms timeouts. Settings default to `https://api.github.com`, a 720 minute fetch interval, and cache key `ezyocr_app_release_cache`. No checksum/signature verification was visible in the plugin artifact.

This resolves part of the existing uncertainty: the server does not execute OCR or store scan output in 0.0.3. It does not resolve where results go or how the external client executes scripts safely.

Key classes/files: `ezyocr/admin/plugins/ezyocr/resources/ocr-business-scripts/waybill_cn_extended.txt`, `org.youngmonkeys.ezyocr.admin.service.AdminOcrBusinessScriptService`, `org.youngmonkeys.ezyocr.admin.validator.AdminOcrBusinessScriptValidator`, `org.youngmonkeys.ezyocr.admin.fetcher.AdminGithubReleaseFetcher`, `org.youngmonkeys.ezyocr.admin.service.AdminEzyocrSettingService`.

Representative routes/endpoints: `GET/POST/PUT/DELETE /api/v1/ocr-business-scripts*`, `GET /api/v1/ocr-business-scripts/categories`, `GET /api/v1/ocr-operators`, `POST /api/v1/ocr-operators/add`, `PUT /api/v1/ocr-operators/{adminId}/settings`, `GET /api/v1/ocr-operators/me/settings`, `GET /api/v1/app-releases/latest`, `GET /api/v1/app-releases/latest/{os}`, `PUT /api/v1/settings`

Jobs/appenders/socket entry points: `GitHub latest-release cache/fetch machinery`.

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- No own SQL tables or destructive migrations.
- Deleting a script moves the backing ezyarticle post to trash rather than hard-deleting it.
- Because scripts are executable business logic consumed by an external OCR client, version/rollback semantics depend on post status/content history rather than plugin migrations.

### Integration/trust boundaries
Integrations: `stores scripts as ezyarticle posts of type OCR_BUSINESS_SCRIPT and categories as OCR_BUSINESS_SCRIPT_CATEGORY terms`, `GitHub latest-release API for the OCR desktop/client app`, `script sample references /ezydelivery/api/v1/delivery-order-codes/{code}/medias/{media_id} as downstream media linkage; ezydelivery itself is outside this lane`.

- Artifact 0.0.3 contains only an admin plugin; no server-side OCR runtime, image upload endpoint, scan-result entity, or OCR output table exists.
- Python business-script text is stored as ezyarticle post content with a 300000 character cap. Admin APIs are @Authenticated and feature-gated, so server-side script execution was not found.
- The built-in waybill_cn_extended script extracts carrier, tracking numbers, customer codes, product names, quantities, and weights — operationally sensitive logistics/personal-shipment data. Output destination remains unverified.
- AdminGithubReleaseFetcher calls the configured GitHub API latest-release endpoint with GitHub accept/version/user-agent headers and 15 second connect/read timeouts; release metadata is cached in ezyocr_app_release_cache.
- Operators are admin IDs with per-operator settings such as requireBarcode; no separate device identity or scan-station audit table exists in the plugin.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Resolves the server-side execution question for artifact 0.0.3: no OCR runtime/output storage exists server-side; scripts are ezyarticle posts distributed to an external client. Output destination remains open.

### Open questions
- Where do OCR extraction results land: ezydelivery shipment creation, another API, or only the desktop client?
- Which client executes the Python scripts, how are its dependencies/version pinned, and how are malicious/buggy scripts sandboxed?
- Does the GitHub release flow verify signatures/checksums or only metadata?
- What audit trail exists for scan station operations and operator overrides?

## freestyle
### Metadata
- Marketplace latest/version analyzed: `0.3.0` / `0.3.0`; updated `2026-11-27` UTC; category `Blog`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `1208613` bytes, SHA256 `e8f5f621c979f1abac12f2cf1c800da02b67543fd4d2ead1daaa3557a6031986`.
- Marketplace module types `['theme', 'admin-plugin']`; artifact module types `['admin-plugin', 'theme']`.

### Artifact/mechanism inventory
freestyle is both a theme and an admin-plugin in artifact 0.3.0. It depends on ezyarticle. The theme is active code, not passive HTML: it ships controllers for home/posts/pages/search/errors, post/term/comment API extensions, custom repositories, page-fragment registration, and function event handlers such as children-by-slug, most-view-posts-by-author, and random same-term posts. The admin lane exposes theme settings plus additional post/page settings and page-fragment config.

The principal new artifact evidence is client-side comment rendering. In `freestyle/web/themes/freestyle/resources/templates/fragments/comments.html`, `buildCommentListHtml` concatenates a template literal and directly interpolates `comment.authorName` and `comment.content` into HTML. Because ezyarticle stores comment content after script-tag-only escaping, non-script HTML/event attributes survive. Thus a commenter who can submit or edit accepted content may be able to inject persistent HTML/JS into pages rendered through this theme, subject to moderation/content-type flow. This is stronger evidence than a generic “raw rendering” warning.

Existing corpus notes that freestyle was runtime-activated on sandbox and most web probes rendered through it, but the 1.6.3 root HTML still contained unresolved `${...}` markers. Artifact evidence cannot decide whether those are intentional client-side template placeholders or broken server rendering; keep that open.

Key classes/files: `freestyle/web/themes/freestyle/resources/templates/fragments/comments.html`, `org.youngmonkeys.freestyle.theme.controller.api.FreestyleApiPostController`, `org.youngmonkeys.freestyle.theme.controller.view.FreestyleHomeController`, `org.youngmonkeys.freestyle.admin.config.AdminPageFragmentConfig`, `org.youngmonkeys.freestyle.theme.event.WebRandomSameTermsPostsByPostIdEzyFunctionEventHandler`.

Representative routes/endpoints: `GET /`, `GET /freestyle/api/v1/posts/{slug}/children`, `GET /freestyle/api/v1/shorted-posts`, `GET /freestyle/api/v1/shorted-posts-by-ids`, `GET /freestyle/api/v1/users/{uuid}/shorted-posts`, `PUT /api/v1/posts/{postId}/settings`, `PUT /api/v1/pages/{pageId}/settings`, `PUT /api/v1/settings`

Jobs/appenders/socket entry points: `theme function event handlers for post children, most-view posts, random same-term posts`.

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- No SQL or migration risk of its own.
- Theme activation can replace the public visual/rendering behavior sitewide; rollback means switching theme and verifying pages/comments, not database rollback.

### Integration/trust boundaries
Integrations: `depends on ezyarticle`, `inherits/reuses ezyarticle controllers and page fragments`, `admin plugin exposes post/page/theme settings`.

- comments.html builds HTML strings with `${comment.content}` and `${comment.authorName}` without JavaScript/HTML escaping. Combined with ezyarticle script-only filtering this is a stored-XSS chain.
- Templates use raw Thymeleaf rendering (`th:utext`) for post/page/fragment content; this is expected for trusted admin-authored HTML but unsafe for untrusted content.
- Theme controllers expose public post data; private/password status filtering ultimately depends on ezyarticle services and must not be bypassed by custom repositories.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Adds exact comment-template stored-XSS chain and clarifies that the artifact includes both theme and admin-plugin lanes.

### Open questions
- Are unresolved `${...}` markers observed in core-1.6.3 root HTML intentional client-side templates or rendering defects?
- Does every freestyle repository query enforce published/private/password status equivalently to ezyarticle controllers?
- What content types are safe to render through each fragment?

## wordpress
### Metadata
- Marketplace latest/version analyzed: `0.1.4` / `0.1.4`; updated `2026-11-13` UTC; category `Utilities`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `145455` bytes, SHA256 `2cd8b1abefb2877e02129f7a75530a46fc1feff53d9c7ad39cceabf874417c8f`.
- Marketplace module types `['web-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
wordpress is a migration control plane plus media compatibility server. It has no own tables. `ApiMigrationController` connects to a WordPress database using supplied JDBC properties, stores those properties in setting `wordpress_datasource_properties`, starts/stops/restarts migration, and creates a single-threaded executor. Migration state is object setting `wordpress_migration_state`; the manager processes migrators in priority order and persists progress after each batch.

Artifact inspection confirms the already documented term-mapping defect: `WpPostTermMigrator` reads `wp_term_relationships.term_taxonomy_id` and uses it as `wp_terms.term_id`; when those IDs diverge, post-term links are wrong or missing. It then resolves the ezyarticle term by slug only, without constraining type, so same-slug categories/tags can cross-link.

New important evidence concerns failure semantics. `WpAbstractMigrator.migrate` processes up to 100 rows, catches every per-entity exception inside `migrate(E)`, logs it, and continues; after the batch it advances `lastMigratedId` to the last entity regardless of individual failures. There is no error counter, dead-letter table, or retry state. A migration can therefore report completion while silently omitting posts, users, comments, or terms that hit transient or deterministic errors.

Credential migration is also riskier than the existing docs emphasized. Users/admins are inserted with `user_pass` copied directly into platform password fields and duplicated as `wpUserPassword` metadata. These are password hashes, not plaintext, but they are password-verification-equivalent secrets and often incompatible with platform bcrypt. The migrator does not force password reset or mark incompatibility.

Media serving validates each path segment for `..` before resolving under the configured upload folder, a positive control. The migration itself, however, does not sanitize general WordPress HTML; only a hardcoded `globalsway` script suffix is truncated. Combined with raw ezyarticle rendering, imported malicious or unwanted active content can persist.

Key classes/files: `org.youngmonkeys.wordpress.admin.controller.api.ApiMigrationController`, `org.youngmonkeys.wordpress.admin.migrator.WpMigratorManager`, `org.youngmonkeys.wordpress.admin.migrator.WpAbstractMigrator`, `org.youngmonkeys.wordpress.admin.migrator.WpPostTermMigrator`, `org.youngmonkeys.wordpress.admin.migrator.WpUserMigrator`, `org.youngmonkeys.wordpress.admin.migrator.WpAdminMigrator`, `org.youngmonkeys.wordpress.admin.migrator.WpCleanDirtyPostContentMigrator`, `org.youngmonkeys.jwordpress.controller.WpMediaController`.

Representative routes/endpoints: `POST /api/v1/connect-database`, `PUT /api/v1/disconnect-database`, `DELETE /api/v1/clear-database-information`, `POST /api/v1/start-data-migration`, `PUT /api/v1/stop-data-migration`, `PUT /api/v1/restart-data-migration`, `GET /public/media/{year}/{month}/{fileName}`, `GET /wp-content/uploads/{year}/{month}/{fileName}`

Jobs/appenders/socket entry points: `single-threaded wp-data-migration executor`, `WpMigrationFinishedEventHandler`, `WpMigrationRestartEventHandler`, `WpGetMediaFilePathEventHandler`.

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- Migration does not hard-delete source data, but it writes production platform users/admins/content and can duplicate or corrupt them if rerun incorrectly.
- Per-entity exceptions are caught and only logged while batch state advances to the last row; skipped rows are not retried or dead-lettered, producing silent partial migration.
- Restart removes wordpress_migration_state and starts over; idempotency depends on per-migrator containsEntity checks, which are inconsistent in granularity (slug-only for terms, meta markers for posts/users/comments).

### Integration/trust boundaries
Integrations: `reads an external WordPress database through JDBC`, `writes posts/terms/comments/users/admins into ezyarticle/platform tables`, `serves migrated media through public/wp-content-compatible paths`.

- WordPress JDBC driver, URL, username, and password are stored together as object setting wordpress_datasource_properties, not through the platform password-setting mechanism. Treat DB credentials as plaintext-at-rest in settings until platform object storage encryption is proven otherwise.
- Connection endpoint is admin/devops feature-gated, but an attacker with that admin capability can use the plugin as a JDBC client to internal network services; URL scheme/driver validation is minimal.
- WpUserMigrator and WpAdminMigrator copy WordPress password hashes directly into platform password fields and duplicate them in meta key wpUserPassword. WordPress phpass/hash formats are not necessarily compatible with platform login, so migrated credentials may be both sensitive and nonfunctional.
- Imported WordPress HTML is not generally sanitized. WpCleanDirtyPostContentMigrator only truncates content at one hardcoded `<script id='globalsway'>` marker; other scripts/iframes/event handlers persist into raw-rendered ezyarticle content.
- Media download paths reject path segments containing `..`; this is a positive traversal control, though encoded-slash/canonicalization behavior still deserves runtime probes.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Confirms the known term mapping defect and adds stronger migration evidence: plaintext-object credential storage, swallowed per-row failures with progress advancement, direct password-hash copying, and minimal content sanitization.

### Open questions
- Are object settings encrypted at rest by the platform, or is wordpress_datasource_properties readable plaintext in ezy_settings?
- Does platform authentication accept any copied WordPress hash formats, or must all migrated users/admins reset passwords?
- How many rows are silently skipped in a realistic migration because exceptions are swallowed?
- Can post-term mapping be fixed by resolving wp_term_taxonomy_id → term_id and constraining ezyarticle term type?
- Does media migration copy files at all, or only preserve/serve paths?

## ezyseo
### Metadata
- Marketplace latest/version analyzed: `0.1.2` / `0.1.2`; updated `2026-10-20` UTC; category `Utilities`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `117612` bytes, SHA256 `ddcb8a2975efd366e42d08b5bdac13ebc39fa9568fb1c66c2e983f389be325a9`.
- Marketplace module types `['web-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'web-plugin']`.

### Artifact/mechanism inventory

**Corpus correction (2026-12-10 parent evidence):** this lane's “no consumer” conclusion for `ezyseo_link_uri_converter_script` is refuted for 0.1.2. `AdminEzySeoLinkConverter` directly calls core `AdminJavascriptService.execute(script, {"link": linkModel})` once per link, and parent isolated-runtime evidence proves script output reaches public sitemap `<loc>` values. The traversal wording below is also corrected further: the initial direct `x/../../seo-escape` write failed because the intermediate directory was absent, but `x/y` generation itself creates that directory, after which traversal writes outside `upload/sitemaps`; public encoded traversal also reads app-tree `.xml` files anonymously while that directory exists; removing it makes probes 404. See [ezyseo-deep-dive-2026-12-10.md](ezyseo-deep-dive-2026-12-10.md).

ezyseo generates robots.txt and XML sitemaps from platform link rows. There are no plugin tables. Admin links are validated for URI presence/length, type presence/length, image existence, and description length; duplicates by standardized URI are rejected. A scheduled task starts 3 seconds after configuration and writes sitemap files every 3600 seconds; manual `PUT /api/v1/sitemaps` also writes them.

The filesystem mechanism is exact: `EzySeoFileSystemManager` resolves `upload/sitemaps/<fileName>`, `SitemapFileWriter` writes `sitemap-index.xml` and `sitemap-<linkType>.xml` in parallel using `Files.write` after creating parent files. There is no normalization or filename whitelist. Because link type is only length-checked, a privileged SEO user can use path separators/dot-dot inside a type and reach filesystem path construction. Parent runtime evidence later showed the first tested traversal write failed `No such file or directory` and did not create an outside file, but the follow-up `x/y` directory-seed plus traversal sequence did write outside `upload/sitemaps`; this is a confirmed write primitive with content/path-length bounds, not merely a silent-failure boundary.

XML generation is also manual string concatenation with no escaping of resolved link URIs, image URLs, or sitemap types. This can produce broken sitemaps and potentially XML injection into crawler-visible output. It is not the same as server-side code execution, but it is a correctness/security boundary.

`ezyseo_link_uri_converter_script` is not dead configuration. Parent javap evidence finds `AdminEzySeoLinkConverter` invoking core `AdminJavascriptService.execute` per link, and isolated runtime evidence proves its result is serialized into public sitemap XML. The earlier scan missed the consumer because the execution engine is core, not a plugin-local ScriptEngine/Nashorn/Graal implementation.

Key classes/files: `org.youngmonkeys.ezyseo.admin.io.SitemapFileWriter`, `org.youngmonkeys.ezyseo.admin.config.AdminScheduledSitemapConfig`, `org.youngmonkeys.ezyseo.common.manager.EzySeoFileSystemManager`, `org.youngmonkeys.ezyseo.admin.serializer.UrlXmlSerializer`, `org.youngmonkeys.ezyseo.admin.validator.AdminEzySeoLinkValidator`, `org.youngmonkeys.ezyseo.admin.service.AdminEzySeoSettingService`.

Representative routes/endpoints: `GET /robots.txt`, `GET /api/v1/sitemaps`, `GET /api/v1/sitemaps/{linkType}`, `PUT /api/v1/sitemaps`, `GET /api/v1/sitemaps/{linkType}/links`, `GET/POST/PUT/DELETE /api/v1/links*`, `PUT /api/v1/settings`

Jobs/appenders/socket entry points: `scheduled sitemap writer every 3600 seconds after 3 second initial delay`, `AdminEzySeoAuthorLinkAppender`, `AdminEzySeoUserLinkAppender`.

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- No SQL.
- Sitemap generation overwrites files in upload/sitemaps hourly and on manual write; malformed or malicious link types can affect filesystem paths.
- No atomic temp-file-then-rename in SitemapFileWriter; interruption can leave truncated XML.

### Integration/trust boundaries
Integrations: `depends on ezyarticle`, `uses platform core link table/service and upload folder`, `serves generated XML through web lane`.

- AdminEzySeoLinkValidator validates link type only for nonblank and length <=25, not characters. SitemapFileWriter embeds it directly into `sitemap-${linkType}.xml`; slashes and `..` reach path construction. Parent runtime confirms a self-contained directory-seed (`x/y`) plus traversal write sequence in a disposable sandbox, bounded by generated XML content, the 25-character write-side type limit and process permissions. This requires SEO-management/admin capability; the separate public read path is unauthenticated once the directory precondition exists, but is not a fresh-install zero-auth exploit by itself.
- UrlXmlSerializer and SitemapXmlSerializer concatenate URLs/types into XML without XML escaping. A linkUri containing &, <, quotes, or control characters can produce malformed XML or inject XML nodes.
- The setting ezyseo_link_uri_converter_script is a confirmed server-side JavaScript execution surface through core `AdminJavascriptService`; parent runtime proof shows generated output in public sitemap XML.
- robots.txt content is administrator-controlled plaintext served publicly.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Adds linkType path construction, non-atomic writes, missing XML escaping and settings/file lifecycle hazards. Its original script-consumer correction is itself corrected by parent javap/runtime evidence: the converter is live through core JavaScript execution.

### Open questions
- Encoded slash in public `{linkType}` is answered by parent runtime: it reaches traversal/read paths and discloses app-tree `.xml` files when the lexical intermediate directory exists. Remaining question: what exact upstream patch/proxy rule closes it without breaking legitimate types?
- Which beans/settings/files/network/process capabilities can core JavaScript execution reach from ezyseo scripts?
- Are generated sitemap files atomic enough for crawlers under concurrent writes?
- Should link types be restricted to a strict enum/regex?

## ezychat
### Metadata
- Marketplace latest/version analyzed: `0.4.1` / `0.4.1`; updated `2026-12-03` UTC; category `Chat`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `3500036` bytes, SHA256 `c0a0a6c842dc2025f889971b6fe0fdc8cbf404a86907951c1914bde83b7ead67`.
- Marketplace module types `['web-plugin', 'socket-app', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-app', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezychat 0.4.1 is a substantial chat subsystem with web, admin, socket-plugin, and socket-app modules. Artifact SQL creates 26 tables covering channels/members/messages/statuses/resources/polls/reminders/profiles/webhooks/online statistics/E2EE. The corpus previously documented 27 runtime tables for 0.3.9; the exact 0.4.1 migration explains part of that delta because `ezychat_anonymous_users` is explicitly dropped.

Message sending is server-mediated. `SocketMessageController.addAndPushMessage` writes message, resources, and statuses; updates channel counters/read state; pushes to members; and invokes bots only when content type is not ENCRYPTED, POLL, or REMINDER. This is an important privacy/consistency boundary: encryption prevents bot processing by design, but plaintext messages remain server-visible.

Webhook security is better than simple token-in-db designs. `ChannelWebhookService` generates a random token, stores only its SHA-256 hash, compares hashes with `MessageDigest.isEqual`, and returns plaintext only at creation/regeneration. `WebChannelWebhookControllerService.receiveMessage` checks activation, token equality, per-webhook rate limit, nonblank/maximum text, channel deletion, and encryption before writing/pushing asynchronously. The residual weaknesses are token-in-URL custody and in-memory per-node rate limiting.

E2EE storage is elaborate and appears intentionally private: identity public key, signature public key, certificates, key packages, KDF parameters, encrypted private key backup, welcomes/commits, epoch-key ciphertext, and encrypted file metadata. No plaintext private key field was found. Yet cryptographic correctness cannot be inferred from schema; sandbox/protocol review remains necessary.

A new artifact concern is link redirection. Links extracted from messages are stored as platform link rows keyed by SHA-256 of the original URL. Public `/ezychat/link-in-message/{hash}` redirects to the stored original link or `/not-found`. No scheme/domain validation is visible, and the JSON description is concatenated manually. This can convert user-supplied chat links into trusted-domain redirect URLs, useful for phishing or tracking.

Key classes/files: `ezychat/admin/plugins/ezychat/resources/scripts/*.sql`, `org.youngmonkeys.ezychat.socket.app.controller.SocketMessageController`, `org.youngmonkeys.ezychat.web.controller.service.WebChannelWebhookControllerService`, `org.youngmonkeys.ezychat.sdk.service.ChannelWebhookService`, `org.youngmonkeys.ezychat.web.manager.WebChannelWebhookRateLimiter`, `org.youngmonkeys.ezychat.web.controller.api.WebApiE2eeFileController`, `org.youngmonkeys.ezychat.web.controller.view.WebChatLinkController`, `org.youngmonkeys.ezychat.sdk.service.ChatMessageResourceService`.

Representative routes/endpoints: `POST /ezychat/api/v1/webhooks/{id}/{token}/messages`, `POST /ezychat/api/v1/channels/{id}/message/stream`, `POST /ezychat/api/v1/channels/{id}/e2ee-files/add`, `GET /ezychat/api/v1/channels/{id}/e2ee-files/{fileId}`, `GET /ezychat/link-in-message/{originalLinkHash}`, `GET/POST/PUT/DELETE /api/v1/channels*`, `GET/POST/PUT/DELETE /api/v1/chat-profiles*`

Jobs/appenders/socket entry points: `AdminChatProfileIndexAppender`, `AdminChannelIndexAppender`, `AdminChatReminderAppender`, `AdminChatOnlineHistoryAppender`, `socket PluginEntryLoader and AppEntryLoader`.

### Data model and migrations
- SQL files `26`; created tables `26`; altered-table families `10`.
- Key tables: `ezychat_channels`, `ezychat_channel_members`, `ezychat_messages`, `ezychat_message_statuses`, `ezychat_chat_message_resources`, `ezychat_channel_webhooks`, `ezychat_e2ee_identities`, `ezychat_e2ee_devices`, `ezychat_e2ee_key_packages`, `ezychat_e2ee_channel_groups`, `ezychat_e2ee_commits`, `ezychat_e2ee_welcomes`, `ezychat_e2ee_key_backups`, `ezychat_e2ee_epoch_key_backups`, `ezychat_e2ee_files`, `ezychat_user_channel_settings`.
- 0.4.1 SQL has 26 created tables; older runtime corpus counted 27 on 0.3.9. alter-to-drop-anonymous-users.sql explicitly DROP TABLE IF EXISTS ezychat_anonymous_users, and alter-ezychat-tables-5.sql drops unread_count. These are real data-loss migrations.
- Most other DROPs are index/PK restructuring.
- E2EE epoch/key data loss can make historical encrypted messages undecryptable even if ciphertext rows remain; backup key tables with message tables.

### Integration/trust boundaries
Integrations: `ezyarticle dependency for content/services`, `ezyai bots can consume non-encrypted/non-poll/non-reminder messages`, `webhook ingress for external systems`, `E2EE file storage in platform media/filesystem`.

- Webhook plaintext token is returned only on creation/regeneration; database stores SHA-256 token hash and verification uses MessageDigest.isEqual. Positive custody control.
- Webhook ingress requires activated webhook ID/token, nonblank text <=40000 chars, non-deleted and non-encrypted channel, and a per-webhook in-memory limit of 60 requests per 60000 ms (max 10000 tracked webhooks). Tokens are in the URL path and can leak through logs/proxies; rate limiting is per-node memory only.
- E2EE schema stores identity/signature public keys, certificates, key packages, KDF params, backup public keys, encrypted private keys, and epoch ciphertext; no plaintext private-key field observed. This is positive but does not prove protocol correctness.
- E2EE file upload/download endpoints are authenticated and validate membership, non-deleted encrypted channel, and unlocked channel in the user lane.
- WebChatLinkController redirects to original links stored from message content. Links are not scheme/domain validated in the artifact, so stored chat links can become platform-hosted open redirects/phishing URLs. The Link description is built by string concatenation and can become malformed JSON if the URL contains quotes/backslashes.
- Non-E2EE messages are server-readable plaintext personal communications; encrypted messages bypass bot invocation.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Updates the corpus from 0.3.9 to exact 0.4.1 artifact facts: 26 create tables, anonymous-user drop, webhook token hashing/rate limits, E2EE custody shape, and link open-redirect risk.

### Open questions
- Is the MLS-like E2EE protocol implemented correctly end-to-end (device verification, epoch rotation, commit/welcome validation, backup security)?
- Do socket push paths enforce exactly the same membership/unlocked-channel checks as HTTP APIs?
- Are webhook tokens logged by access logs or reverse proxies because they are path parameters?
- Are rate limits sufficient in multi-node deployments?
- Can malicious links use javascript/data schemes or only external HTTP(S), and what does Redirect.to permit?

## ezyai
### Metadata
- Marketplace latest/version analyzed: `0.2.0` / `0.2.0`; updated `2026-11-27` UTC; category `AI`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `1339032` bytes, SHA256 `112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189`.
- Marketplace module types `['web-plugin', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezyai is a multi-provider AI gateway and AI-skill library, not merely a settings wrapper. `EzyAIConstants` defaults include OpenAI `gpt-4o`, Anthropic Claude, DeepSeek, Gemini OpenAI-compatible endpoint, Grok, Qwen, 4096 max tokens, 60 second timeout, 3 transient attempts, 500 ms retry delay, knowledge limits, and max 2 tool interactions. Provider profiles carry endpoint/model/API-key settings; keys use the platform password mechanism.

`AbstractAIChatService` composes skill system prompts and an optional topic guard into the system message, builds messages, optionally performs non-streaming tool-call rounds, then opens a streaming SSE connection with `stream:true`. Tool calling is structured: allowed tools are those named in skill metadata; tool results and metadata are fed back into subsequent model calls; after tool rounds the final streamed call sets tool-choice none. Transient network errors (unknown host/connect/no route/socket timeout) are retried up to three attempts.

Skill packages are a distribution format, not server-side executable code. `SkillLibraryPackageService` copies uploads with compressed-size limits, reads ZIP entries in memory, validates file count/path characters/segments, enforces extracted-size limits, extracts or generates SKILL.md content capped at 30000 chars, re-zips normalized entries, and atomically moves the package into `upload/ezyai/skill-library`. This design avoids classic ZIP-slip extraction because entries are never extracted to the filesystem, though memory use is still bounded only by configured package limits.

The most important risk is data egress/prompt-control rather than local execution. Conversation content, knowledge data, and tool results leave the platform for third-party providers. Skill text is prompt supply chain: it can instruct the model to use allowed tools maliciously. Topic guard is advisory prompt text. These are design realities operators must account for.

Key classes/files: `org.youngmonkeys.ezyai.constant.EzyAIConstants`, `org.youngmonkeys.ezyai.service.AbstractAIChatService`, `org.youngmonkeys.ezyai.service.SkillLibraryPackageService`, `org.youngmonkeys.ezyai.mcp.McpAIChatToolProvider`, `org.youngmonkeys.ezyai.service.EzyAIChatProfileService`, `org.youngmonkeys.ezyai.event.SearchKnowledgeDataToolEventHandler`.

Representative routes/endpoints: `POST /api/v1/ai-chat-services/{serviceName}/chat/stream`, `GET /api/v1/ai-chat-services/{serviceName}/models`, `GET/POST/PUT/DELETE /api/v1/ai-chat-services/{serviceName}/profiles*`, `GET/POST/PUT/DELETE /api/v1/ai-skills*`, `GET/POST/PUT/DELETE /api/v1/skill-library*`, `GET /api/v1/skill-library/skills/{slug}/download`, `GET /ezyai/skill-library/{slug}`

Jobs/appenders/socket entry points: `AdminSkillLibraryLinkAppender`, `ChatBotStreamEventHandler`, `MCP/search-knowledge tool schema and invocation event handlers on admin/web/socket lanes`.

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- No own SQL migrations.
- Skill packages are stored under upload/ezyai/skill-library and referenced by post metadata; deleting/trashing skills can remove package files/metadata but not provider-side conversation data.
- External provider model/endpoint defaults can change behavior without local migrations.

### Integration/trust boundaries
Integrations: `depends graphql,ezychat`, `stores AI skills/knowledge as ezyarticle posts and skill-library products/metadata in ecommerce/ezyarticle structures`, `OpenAI, Anthropic, DeepSeek, Gemini-compatible, xAI Grok, Qwen-compatible HTTP APIs`, `ezyrag supplies indexed knowledge through rag_collection_name metadata`, `MCP tools exposed through event-name suffixes _mcp_tool_schema_event/_mcp_tool_event`.

- Provider API keys are read through platform password settings (`getPasswordValue`) using per-service/profile key names; positive custody control compared with plaintext settings.
- User conversation text, system prompts, knowledge snippets, and tool results are sent to third-party AI providers. This is the central privacy boundary.
- Topic guard is only a natural-language system-prompt instruction, not a deterministic enforcement layer; prompt injection or conflicting instructions may bypass it.
- Skills are prepended as system-prompt text before the request system message. They are not executable locally, but malicious skill text can steer the model and tool use.
- Tool allowlisting is real: allowed tool names come from skill metadata and tools are filtered before being offered; MCP context is merged so server-side context overrides model-supplied arguments. Max tool interactions default 2.
- Skill ZIP upload validation is strong in artifact: no disk extraction, max compressed/extracted size, max 100 files, path validation forbids absolute paths, dot/dot-dot, backslashes, colons and control characters; entries are read into memory and re-zipped before atomic move.
- Package script files are counted/distributed but not executed server-side in this artifact.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Resolves several unknowns: provider defaults/endpoints, password-setting custody, tool allowlisting and interaction cap, streaming/tool flow, and robust in-memory ZIP package validation.

### Open questions
- Are provider keys ever logged or included in error traces during streaming/retry failures?
- Does every web/socket chat path enforce the same authentication, profile ownership, and tenant scoping?
- How are marketplace/user-submitted skills moderated before they can influence tools?
- What exact tools can mutate state, and are tool arguments validated per tool?
- Are token usage/cost limits enforced per user/profile?

## ezyrag
### Metadata
- Marketplace latest/version analyzed: `0.0.7` / `0.0.7`; updated `2026-11-27` UTC; category `AI`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `41266093` bytes, SHA256 `712eabc5343147b2b35d9fc2a23b5a365ea1a05efa9542aa01d91bf6750a953b`.
- Marketplace module types `['web-plugin', 'socket-plugin', 'admin-plugin']`; artifact module types `['admin-plugin', 'socket-plugin', 'web-plugin']`.

### Artifact/mechanism inventory
ezyrag implements the actual RAG pipeline missing from earlier high-level descriptions. `EzyRagClient.chunkData` selects a loader by source type, embedding service, vector database service, chunker, and text cleaner; iterates input data; chunks text; stores relational chunks/metadata; computes SHA-256 content hashes; reuses embeddings only when source type is non-text and the hash is unchanged; embeds changed/new chunks; and upserts each vector point. `searchDataList` processes the query, embeds it, and searches the vector store. `getKnowledgeDataList` retrieves relational chunks by vector result IDs and builds ezyai `KnowledgeData` objects.

The confirmed vector stores are EZYVECTOR and Qdrant. `RagEzyVectorVectorDatabaseService` reads password setting `ezyrag_ezy_vector_connection_api_key` and sends `api-key` when nonblank. `RagQdrantVectorDatabaseService` reads `ezyrag_qdrant_connection_api_key`, uses `/collections/{name}/points`, `?wait=true` for upsert/delete, and treats collection-create conflict as already existing. `RagOpenAIEmbeddingService` posts model/input/dimensions to OpenAI embeddings; only text input is accepted.

Data-source privacy is the major finding. The post loader concatenates title+content and metadata slug/excerpt by raw post ID. It does not visibly filter published status, private flag, or password protection. The product loader includes product names/codes/descriptions, translations, slug, price, and currency without visible status filtering. Once embedded and indexed, this content can be surfaced by AI tools to users who would not otherwise have access. Until sandbox evidence proves downstream ACL filtering, treat ingestion as an admin-only explicit declassification step.

Integrity is also imperfect. Chunk deletion deletes vector points then relational rows, with no transaction. Re-ingestion deletes relational chunks whose index exceeds the new count but does not issue matching vector deletes in `EzyRagClient`; those stale vector IDs then retrieve no relational row, degrading top-k quality. Failure between embedding/relational/vector writes can leave partial state.

Migration packaging has a concrete defect: `scripts.sql` creates `ezyrag_data_chunks` already containing `collection_id` and `embedding_service`, while `alter_data_chunk.sql` adds the same columns and indexes. Existing live install succeeded, but operators should inspect migration history rather than assuming every ALTER applied cleanly.

Key classes/files: `org.youngmonkeys.ezyrag.client.EzyRagClient`, `org.youngmonkeys.ezyrag.loader.RagPostDataLoader`, `org.youngmonkeys.ezyrag.loader.RagProductDataLoader`, `org.youngmonkeys.ezyrag.loader.RagMediaDataLoader`, `org.youngmonkeys.ezyrag.embbeding.RagOpenAIEmbeddingService`, `org.youngmonkeys.ezyrag.vd.RagEzyVectorVectorDatabaseService`, `org.youngmonkeys.ezyrag.vd.RagQdrantVectorDatabaseService`, `ezyrag/admin/plugins/ezyrag/resources/scripts/alter_data_chunk.sql`.

Representative routes/endpoints: `POST /api/v1/chunk-data`, `POST /api/v1/chunk-data/search`, `GET/DELETE /api/v1/data-chunks*`, `GET/POST/PUT/DELETE /api/v1/vector-collections*`, `PUT /api/v1/vector-database-services/{serviceName}/connection-properties`, `PUT /api/v1/embedding-services/{serviceName}/settings`, `GET /api/v1/embedding-services/{serviceName}/model-names`

Jobs/appenders/socket entry points: `socket PluginEntryLoader in zone chat`.

### Data model and migrations
- SQL files `3`; created tables `2`; altered-table families `1`.
- Key tables: `ezyrag_vector_collections`, `ezyrag_data_chunks`.
- alter_data_chunk.sql repeats collection_id/embedding_service columns that scripts.sql already creates. Depending migration ordering/history one statement is redundant/fails; fresh install success in corpus implies tolerance or ordering behavior, but the duplication is an artifact defect.
- No DROP/TRUNCATE observed.
- Chunk deletion is not atomic across relational DB and vector DB. Re-chunking deletes stale relational chunks by index but does not delete corresponding vector points in EzyRagClient, so stale vectors can occupy search results.

### Integration/trust boundaries
Integrations: `depends on ezyai for socket lane`, `EZYVECTOR embedded store and Qdrant HTTP store`, `OpenAI embeddings API`, `loads ezyarticle posts, ecommerce products, and platform media files`, `retrieval plugs into ezyai knowledge/tool flow`.

- RagPostDataLoader reads a post by ID without visible published/private/password status filtering; RagProductDataLoader reads product descriptions/meta/price without visible active/status filtering. Admin-triggered ingestion can therefore embed private/draft/commercially sensitive content into AI-visible knowledge.
- OpenAI embeddings send chunk text to https://api.openai.com/v1/embeddings with bearer key, model, input, dimensions. This is external data egress.
- OpenAI/Qdrant/EzyVector API keys use platform password settings. Qdrant uses api-key header and /collections/{name}/points with wait=true for mutation; EZYVECTOR uses api-key header when nonblank.
- Cross-plugin setting coupling exists: EzyRagSettingService reads two chunking settings with ezyai_ prefixes, while ezyvector reads its data dir from ezyrag_vector_data_dir. Changes intended for one plugin can affect another.
- Media loaders parse local files using PDF/Word/Excel/PowerPoint/text readers; malformed files may have parser/resource risks, though no network fetch is performed by the loader.

### Upgrade/rollback risk
Backup the database and upload/data directories before upgrade. SQL uses `CREATE IF NOT EXISTS` heavily but generally lacks foreign keys and rollback scripts; migration execution is filename/history based, so edited or partially applied migration files can leave schema drift.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Resolves vector-store pluggability for 0.0.7: EZYVECTOR and Qdrant adapters are implemented. Adds exact ingestion/reuse/stale-vector consistency behavior and source privacy gaps.

### Open questions
- Does ingestion intentionally include draft/private/password-protected content, or should loaders filter status/ACL?
- How are stale vector points removed after source deletion or shorter re-chunking?
- Are embedding dimensions enforced per collection before upsert?
- Why do migration scripts duplicate ADD COLUMN statements, and is every upgrade path safe?
- What parser versions/limits protect against malicious PDF/Office files?

## ezyblog
### Metadata
- Marketplace latest/version analyzed: `0.1.1` / `0.1.1`; updated `2026-11-27` UTC; category `Blog`; price `0.0` (free: `true`).
- Exact artifact: HTTP `200`, ZIP `1095078` bytes, SHA256 `013628fd9a8514e7f4527e7975b16a2f9e9a1cfd97fb783a0eb9f28a6eca7ff4`.
- Marketplace module types `['theme']`; artifact module types `['theme']`.

### Artifact/mechanism inventory
ezyblog 0.1.1 is a theme-only artifact depending on ezyarticle. It ships no SQL and no independent controllers detected by the heuristic scan; the existing corpus correctly notes that it inherits the ezyarticle web/API controller surface. Runtime evidence already shows a published smoke post rendering under the theme on core 1.6.1, while core 1.6.3 smoke HTML still had unresolved `${...}` markers requiring classification.

The key artifact evidence is again comment rendering. `ezyblog/web/themes/ezyblog/resources/templates/fragments/comments.html` interpolates `comment.authorUser?.displayName` and `comment.content` directly into a JavaScript-generated HTML string. Combined with ezyarticle script-only filtering this creates the same stored-XSS concern as freestyle. The theme has no independent trust boundary that mitigates it.

Key classes/files: `ezyblog/web/themes/ezyblog/resources/templates/fragments/comments.html`, `ezyblog/web/themes/ezyblog/module.properties`.

Representative routes/endpoints: `inherits ezyarticle web/API controller surface; no independent Java routes detected in theme jar scan`

### Data model and migrations
- SQL files `0`; created tables `0`; altered-table families `0`.
- No plugin-owned SQL tables in the analyzed artifact.
- No SQL or migration risk.
- Theme rollback is activation/config rollback; content remains in ezyarticle.

### Integration/trust boundaries
Integrations: `depends on ezyarticle`, `renders inherited posts/home/comment flows`.

- comments.html directly interpolates comment.content and author displayName into generated HTML, same stored-XSS chain as freestyle.
- Raw post/page/fragment rendering is expected for trusted HTML but unsafe if untrusted users can author content.

### Upgrade/rollback risk
No schema rollback is needed for the plugin itself, but configuration/files/theme activation and downstream data written into shared plugin tables still need backup/rollback planning.

### Runtime verification matrix
| Evidence layer | Status for this lane |
|---|---|
| Exact core-1.6.3 artifact ZIP/download/hash | Verified in this lane |
| SQL/module/class/bytecode mechanism inventory | Verified artifact-only in this lane |
| Existing corpus runtime evidence | Used as baseline where cited; mostly core 1.6.1/earlier or limited 1.6.3 smoke |
| New sandbox behavior verification | Not run in this lane; all uncertain behavior remains in open questions |

### Corpus delta
Confirms theme-only/inherited-route shape and adds the same exact comment-template stored-XSS evidence as freestyle.

### Open questions
- Are unresolved `${post.slug}`/`${post.title}` markers in the 1.6.3 smoke HTML intentional client-side templates or broken rendering?
- Does the inherited controller surface enforce all ezyarticle visibility rules in this theme?
