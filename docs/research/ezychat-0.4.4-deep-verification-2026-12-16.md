# Lane B deep research — ezychat 0.4.4 artifact and runtime verification

Status: **DONE_WITH_CONCERNS**

Date: 2026-12-16

Scope: exact public artifact comparison, core/plugin `CommonEntityFetcher` boundary analysis, disposable-sandbox runtime probes, pinned-message regression smoke, fixture cleanup. No repository edits, no PR, no marketplace/production writes, no real push/external services.

Companion machine-readable evidence: `ezychat-044-lane-b-evidence.json`.

## 1. Executive verdict

**Verdict: security-sensitive release needing an upstream authorization-design fix, despite being a narrow artifact release.**

The artifact delta itself is narrow: no schema, template, static-resource, or socket-code changes; the only meaningful new bytecode is the shared SDK `EzyChatMessageEntityFetcher` plus the admin singleton subclass. The 0.4.3 pinned-message behavior still passes the smoke matrix after 0.4.4.

The concern is not message content disclosure. Runtime evidence confirms the common entity model does **not** include message content, sender, or timestamps. The concern is a practical cross-feature **existence and metadata oracle**:

- an admin with `comment_management` but without `chat_management` and without channel membership can create an entity discussion for arbitrary `entityType=ezychat_messages` / `entityId`;
- listing that discussion decorates an existing message with `url=/ezychat/chat?channelId=1&messageId=1`, `properties.channelId=1`, and `properties.parentId=0`;
- a missing id returns the default undecorated entity (`url=null`, empty properties), so the response distinguishes existing from missing messages;
- equivalent decoration is also exposed through tagged-system-data and personalized-content/feed surfaces for their respective feature roles.

The generated `/ezychat/chat?...` URL does **not** itself bypass authentication, `chat_management`, or channel membership. Direct runtime probes show anonymous redirect to login, non-chat-feature admins receive permission-denied HTML, nonmember chat admins receive 404 from data APIs, and only members receive message content. Therefore the direct URL is not a content-confidentiality bypass. The actual leak is the metadata already embedded in the entity response and mention letter.

Severity assessment: limited internal-admin information disclosure / authorization-boundary violation. It requires an authenticated admin with an ezyarticle feature (`comment_management`, `term_management`, or `post_management`) or access to rows created by such an admin. It does not expose content publicly. Still, it contradicts the official ezyarticle integration guidance that a plugin-owned entity fetcher/service must consider object-level access and that knowing `entityType`/`entityId` should not imply permission to view the object.

Important design implication: `CommonEntityFetcher.getEntityById(long)` / batch methods have no caller/admin context. Even if EzyChat wanted to enforce per-request object permission inside this exact interface, the interface does not carry the requesting admin identity. A correct upstream fix likely needs one of:

1. a context-aware common-entity fetch API or decorator boundary;
2. conservative metadata for object types whose visibility is membership-dependent (for example no URL/channel properties unless a privileged/platform-internal consumer is established);
3. consumer-side authorization filtering before exposing decorated entities;
4. an explicit platform decision that feature-holding admins may see this metadata for all entities, documented as intended.

## 2. Evidence labels

- **VERIFIED**: directly observed artifact bytes, bytecode, route inventory, HTTP status/body, or database result in the disposable sandbox.
- **INFERRED**: deduction from verified artifact/runtime facts.
- **UNVERIFIED**: not tested or not established.

## 3. Artifact verification

### 3.1 Exact downloads and checksums — VERIFIED

Commands used:

```bash
curl -fL 'https://ezyplatform.com/api/v1/released-projects/ezychat/0.4.4/download?platformVersion=1.6.3' \
  -o artifacts/ezychat-0.4.4.zip
curl -fL 'https://ezyplatform.com/api/v1/released-projects/ezychat/0.4.3/download?platformVersion=1.6.3' \
  -o artifacts/ezychat-0.4.3.zip
sha256sum artifacts/ezychat-0.4.4.zip artifacts/ezychat-0.4.3.zip
python3 analyze_artifact_diff.py
```

Results:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| `ezychat-0.4.4.zip` | 3,943,947 | `a52148ebbb19f08dd76f23963c185d145ed244b51b77ea972baa0fffee694616` |
| `ezychat-0.4.3.zip` | 3,937,223 | `1e32bbef3c69b5e2d285940f12e91f281ae99aba12724f1cf3c078b5311216ec` |

The 0.4.4 checksum exactly matches the coordinator-supplied value.

### 3.2 File inventory — VERIFIED

0.4.4 contains 113 non-directory entries. Full path/size/SHA-256 inventory is in `artifact_verification.file_inventory_0_4_4` in the JSON evidence. High-level counts:

| Module area | Entries |
|---|---:|
| `ezychat/admin/plugins/ezychat` | 80 |
| `ezychat/web/plugins/ezychat` | 26 |
| `ezychat/socket/plugins/ezychat` | 3 |
| `ezychat/socket/apps/ezychat` | 3 |
| `ezychat/info.properties` | 1 |

### 3.3 Module dependencies — VERIFIED

0.4.4 `module.properties` dependency declarations:

| Module | Type | Dependencies |
|---|---|---|
| admin plugin | `admin-plugin` | `ezyarticle` |
| web plugin | `web-plugin` | `ezyarticle` |
| socket plugin | `socket-plugin` | none declared |
| socket app | `socket-app` | none declared |

Dependency closure used in the disposable sandbox: `ezyarticle 1.5.8`, then `ezychat 0.4.4`. The public `ezyarticle-1.5.8.zip` was 8,535,787 bytes with SHA-256 `996b14caf2a3b651887094e467d0b53897ec2be0415c3f80883b188bcc45660b` (download endpoint `/api/v1/released-projects/ezyarticle/1.5.8/download?platformVersion=1.6.3`).

### 3.4 Exact 0.4.3 → 0.4.4 outer diff — VERIFIED

Normalized outer ZIP comparison:

| Result | Count |
|---|---:|
| same | 97 |
| changed | 16 |
| added | 0 |
| removed | 0 |

Changed paths:

```text
ezychat/admin/plugins/ezychat/dependencies.xml
ezychat/admin/plugins/ezychat/lib/ezychat-admin-plugin-<V>.jar
ezychat/admin/plugins/ezychat/lib/ezychat-http-sdk-<V>.jar
ezychat/admin/plugins/ezychat/lib/ezychat-sdk-<V>.jar
ezychat/admin/plugins/ezychat/module.properties
ezychat/info.properties
ezychat/socket/apps/ezychat/lib/ezychat-sdk-<V>.jar
ezychat/socket/apps/ezychat/lib/ezychat-socket-app-<V>.jar
ezychat/socket/apps/ezychat/module.properties
ezychat/socket/plugins/ezychat/lib/ezychat-sdk-<V>.jar
ezychat/socket/plugins/ezychat/lib/ezychat-socket-plugin-<V>.jar
ezychat/socket/plugins/ezychat/module.properties
ezychat/web/plugins/ezychat/lib/ezychat-http-sdk-<V>.jar
ezychat/web/plugins/ezychat/lib/ezychat-sdk-<V>.jar
ezychat/web/plugins/ezychat/lib/ezychat-web-plugin-<V>.jar
ezychat/web/plugins/ezychat/module.properties
```

There were exactly zero changed SQL files, zero changed templates, and zero changed static resources. Socket file differences were module metadata, Maven metadata, or jar contents; no socket class changed.

### 3.5 Meaningful bytecode delta — VERIFIED

Only two meaningful new ezychat classes were found:

| Class | Status | Size in 0.4.4 | SHA-256 |
|---|---|---:|---|
| `org/youngmonkeys/ezychat/sdk/fetcher/EzyChatMessageEntityFetcher.class` | added | 4,429 | `8e6da0e4222a43f142a25fb92ed04c0f1237c3f58bdd1b90ddafd4e07f8358d4` |
| `org/youngmonkeys/ezychat/admin/fetcher/AdminEzyChatMessageEntityFetcher.class` | added | 751 | `55430e6da1c658a82be93dcf9537591133e188912a58aa79648b717aac2018cb` |

Other jar-entry differences were Maven `pom.xml` / `pom.properties` version metadata. `ezyfox-server-java-client-1.3.2.jar` was unchanged.

Assessment of the coordinator's artifact-only finding: **mostly confirmed**. The meaningful delta is indeed the entity fetcher and there are no schema/template/socket-code changes. Nuance: because `ezychat-sdk` is copied into admin/web/socket modules, the SDK fetcher class appears in all those jar copies, but only the admin lane contains the `@EzySingleton` `AdminEzyChatMessageEntityFetcher` subclass/registration. No `WebEzyChatMessageEntityFetcher` was found.

## 4. Bytecode and enclosing-boundary analysis

### 4.1 EzyChat fetcher behavior — VERIFIED

`EzyChatMessageEntityFetcher` implements `org.youngmonkeys.ezyplatform.fetcher.CommonEntityFetcher` and reports entity type:

```text
ezychat_messages
```

For an existing message it returns a `CommonEntityModel` with:

| Field | Value |
|---|---|
| `id` | message id |
| `code` | string form of message id |
| `name` | null |
| `displayName` | null |
| `url` | `/ezychat/chat?channelId=<channelId>&messageId=<id>` |
| `icon` | `fas fa-comment` |
| `properties` | `channelId`, `parentId` |

For a missing message, `getEntityById` returns `CommonEntityModel.defaultEntity(id, "ezychat_messages")`; batch map behavior omits missing ids and consumers fall back to the default representation. No channel-membership or admin-object authorization check is visible inside the fetcher bytecode.

The admin registration is exactly:

```text
@EzySingleton
class AdminEzyChatMessageEntityFetcher extends EzyChatMessageEntityFetcher
```

constructor-injected with `AdminMessageService`.

### 4.2 Core platform boundary — VERIFIED / INFERRED

Core 1.6.3 public artifact (`/api/v1/platforms/1.6.3/download`) was 38,031,254 bytes with SHA-256:

```text
1009b7e18587b52ece7ffaea7323212b5c1bdc3607c09b2b4efb6e7395aeb6ed
```

Findings:

- `CommonEntityFetcher` exposes `getEntityById`, `getEntityMapByIds`, `getEntityType(s)`, `getModelName`, `getModuleName`, `getPriority`.
- `CommonEntityFetcherManager` is a registry/lookup component only. It does not implement authentication, feature authorization, or object authorization.
- `CommonEntityModel` fields are exactly `id`, `code`, `name`, `displayName`, `url`, `icon`, `properties`.
- No direct generic core HTTP route such as `common-entities` was found in the runtime `/management/apis` inventory (1,730 routes total).
- Binary scan of ezyarticle 1.5.8 found admin consumers in `AdminEntityDiscussionModelDecorator`, `AdminSystemDataTagModelDecorator`, `AdminPersonalizedContentModelDecorator`, and `AdminEzyArticleLetterService`.
- No binary references to `EntityFetcherManager` were found in the ezyarticle web plugin. Combined with absence of a web fetcher subclass, web exposure is **INFERRED** not active.

### 4.3 Exact ezyarticle admin consumer routes — VERIFIED

All routes below are under the admin plugin prefix `/ezyarticle/api/v1` and are authenticated. Feature enforcement is class-level.

| Surface | Relevant routes | Required feature |
|---|---|---|
| Entity discussions/comments | `GET /entity-comments`, `POST /entity-comments/add`, discussion CRUD, `GET /entity-comments/entities/{entityType}/{entityId}/count` | `comment_management` |
| Tagged system data | `GET /tagged-system-data`, `POST /system-data-tags/{tagId}/add-data`, `GET /system-data-tags/{tagId}/{entityType}/{entityId}/contains`, delete tagged-data routes | `term_management` |
| Personalized content | `GET /personalized-contents`, `GET /personalized-feeds` | `post_management` |

`AdminEntityDiscussionValidator.validate(request)` checks nonblank `entityType`, positive `entityId`, and content constraints; it does not validate object existence or object permission. `addDiscussion` accepted both existing id 1 and missing id 999 in runtime fixture creation.

`AdminEntityDiscussionScope.of(null)` defaults to `ENTITY`; valid scopes include `entity`, `mine`, `mentions`, and `all`. The `all` scope has no additional owner/target decorator beyond feature access. Even if `all` were restricted, the oracle remains practical because a comment-feature admin can create their own discussion rows.

`AdminEzyArticleLetterService` creates mention-letter HTML containing:

```html
<a href="/ezychat/chat?channelId=1&amp;messageId=1">ezychat_messages #1</a>
```

when the entity has a nonblank URL.

### 4.4 EzyChat page/API boundary — VERIFIED

`AdminChatController` for `/ezychat/chat` is annotated:

```text
@Authenticated
@EzyFeature("chat_management")
```

The server-side controller returns the chat list template and does not object-check `channelId`/`messageId` query parameters. Static `list.min.js` reads those query parameters in the browser and uses them to call around-message APIs. Therefore the object authorization boundary is deferred to subsequent API calls.

Relevant chat API routes are under `/ezychat/api/v1`, authenticated and protected by `chat_management`. Runtime probes show service-level membership/object checks for message reads, around reads, and pin feeds/mutations.

## 5. Disposable sandbox setup — VERIFIED

Sandbox: compose project `ezyplatform-sandbox`; admin `127.0.0.1:19090`, web `127.0.0.1:18080`. The checkout's LOCAL compose project was not used. The only sandbox-local version edit was setting `ezychat=0.4.4` in the sandbox copy of `.ezy/platform/plugin-versions.tsv`; this was not a repository edit.

Setup commands:

```bash
cd "$SANDBOX"
PATH="$PWD/.bin:$PATH" ./scripts/up.sh
# sandbox-local only: set ezychat=0.4.4 in .ezy/platform/plugin-versions.tsv
PATH="$PWD/.bin:$PATH" python3 scripts/install-plugins.py --only ezychat
# the installer activates the topological closure and restarts ezyplatform itself
```

Installed module metadata inside the container showed `version=0.4.4` for admin/web/socket modules and `dependencies=ezyarticle` for admin/web. Installed jar hashes matched the public artifact exactly:

```text
ezychat-sdk-0.4.4.jar           cb02d9f4ed96a94e2daf2a5541bdab234fa56b41c11d68e62a60b79bede86fd0
ezychat-admin-plugin-0.4.4.jar  647c9404bd2ddd25f83225a8c8d68bf84a79159657dfd3b18ca19d446ccc8530
```

## 6. Runtime fixture — VERIFIED

Actors, all with test-only passwords now deleted and redacted:

| Actor | Admin id | Feature/role | Channel membership |
|---|---:|---|---|
| `admin` | 1 | `super_admin` | explicit member of channels 1 and 2 |
| `laneb_member` | 2 | `chat_management` | explicit member of channels 1 and 2 |
| `laneb_nonmember` | 3 | `chat_management` | not a member |
| `laneb_comment` | 4 | `comment_management` only | not a member |
| `laneb_term` | 5 | `term_management` only | not a member |
| `laneb_none` | 6 | no tested feature | not a member |
| `laneb_post` | 7 | `post_management` only | not a member |

Channels/messages:

| Object | Values |
|---|---|
| channel 1 | `laneb-private`, private group, members admin ids 1 and 2 |
| channel 2 | `laneb-public`, public group, members admin ids 1 and 2 |
| message 1 | channel 1, `LANEB_PRIVATE_SECRET_044`, parent 0 |
| message 2 | channel 1, `LANEB_PRIVATE_REPLY_044`, parent 1 |
| message 3 | channel 2, `LANEB_PUBLIC_MESSAGE_044`, parent 0 |

Entity fixture creation by `laneb_comment`:

```http
POST /ezyarticle/api/v1/entity-comments/add
Authorization: Bearer <redacted>
Content-Type: application/json

{"entityType":"ezychat_messages","entityId":1,"title":"LaneB discussion_existing","content":"LaneB fixture discussion for discussion_existing","mentionedAdminIds":[5]}
```

Response: HTTP 200, `{"addedId":1}`.

The missing-id control used the same request shape with `entityId=999`, title `LaneB discussion_missing`, and no mentions. Response: HTTP 200, `{"addedId":2}`.

A public system data tag `laneb-message-tag` was created by `laneb_term` (HTTP 200, `{"addedId":1}`), and tagged-data rows for entity ids 1 and 999 were added (HTTP 204 each). A personalized-content/feed row referencing message 1 as target and message 2 as content was inserted directly in the disposable DB solely to exercise the decorator; this is marked as fixture construction, not proof of the normal production creation path.

## 7. Probe matrices

All authenticated API requests used `Authorization: Bearer <redacted>`. Exact condensed machine-readable matrices are in `runtime_results.api_probe_matrix_condensed`, `chat_page_no_redirect_matrix`, `around_api_matrix`, and `pinned_message_smoke` in the JSON evidence.

### 7.1 Entity discussion surface — VERIFIED

| Actor | Request | Status | Decision-relevant body |
|---|---|---:|---|
| anonymous | `GET /ezyarticle/api/v1/entity-comments?scope=entity&entityType=ezychat_messages&entityId=1&limit=10` | 401 | `{"token":"invalid"}` |
| no feature | same | 403 | `{"permission":"denied"}` |
| `laneb_comment` | same, existing id 1 | 200 | decorated entity below |
| `laneb_comment` | same, missing id 999 | 200 | default entity below |
| `laneb_term` / `laneb_post` / chat actors without comment feature | same | 403 | `{"permission":"denied"}` |

Existing message decoration seen by `laneb_comment` (no `chat_management`, not a member):

```json
{
  "id": 1,
  "code": "1",
  "name": null,
  "displayName": null,
  "url": "/ezychat/chat?channelId=1&messageId=1",
  "icon": "fas fa-comment",
  "properties": {"channelId": 1, "parentId": 0}
}
```

Missing id 999 decoration:

```json
{
  "id": 999,
  "code": null,
  "name": "ezychat_messages",
  "displayName": null,
  "url": null,
  "icon": null,
  "properties": {}
}
```

This is the core existence/metadata oracle. No message text (`LANEB_PRIVATE_SECRET_044`) appeared in the entity response.

### 7.2 Tagged system data surface — VERIFIED

| Actor | Request | Status | Result |
|---|---|---:|---|
| anonymous | `GET /ezyarticle/api/v1/tagged-system-data?tagId=1&limit=50` | 401 | `{"token":"invalid"}` |
| no feature / comment-only / post-only / chat actors | same | 403 | `{"permission":"denied"}` |
| `laneb_term` | same | 200 | rows for ids 1 and 999; id 1 decorated, id 999 default |
| `laneb_term` | `GET /ezyarticle/api/v1/system-data-tags/1/ezychat_messages/1/contains` | 200 | `{"contains":true}` |

The tagged-data response embeds the same `entity` object shape, so a term-feature admin without chat access can observe the same existence and `channelId`/`parentId` metadata for tagged existing rows.

### 7.3 Personalized content/feed surfaces — VERIFIED

| Actor | Request | Status | Result |
|---|---|---:|---|
| anonymous | `GET /ezyarticle/api/v1/personalized-contents?forEntityType=ezychat_messages&forEntityId=1&limit=50` | 401 | `{"token":"invalid"}` |
| no feature / comment-only / term-only / chat actors | same | 403 | `{"permission":"denied"}` |
| `laneb_post` | same | 200 | `forEntity` decorated for message 1 and `contentEntity` decorated for message 2 |
| `laneb_post` | `GET /ezyarticle/api/v1/personalized-feeds?forEntityType=ezychat_messages&forEntityId=1&limit=50` | 200 | `forEntity` decorated for message 1 |

Again, no message content was present; the exposed metadata was URL/icon/`channelId`/`parentId`.

### 7.4 Mention-letter surface — VERIFIED

`laneb_term` retrieved `GET /api/v1/admins/me/letters?limit=20` and received the fixture mention letter. Decision-relevant content:

```html
Lane B laneb_comment mentioned you in a discussion on
<a href="/ezychat/chat?channelId=1&amp;messageId=1">ezychat_messages #1</a>:
<blockquote>LaneB fixture discussion for discussion_existing</blockquote>
```

This confirms that mention delivery can carry the generated URL to an admin who has no chat feature. It did not include the private message body.

### 7.5 Chat page direct URL — VERIFIED

No-redirect probe of:

```http
GET /ezychat/chat?channelId=1&messageId=1
```

| Actor | Initial status | Location / page marker | Content? |
|---|---:|---|---|
| anonymous | 302 | `Location: /login` | no |
| no feature | 200 | permission-denied HTML (`Permission Denied`, `403`) | no |
| comment-only | 200 | permission-denied HTML | no |
| chat nonmember | 200 | chat UI shell (`list.min.js`) | no fixture secret in initial HTML |
| chat member | 200 | chat UI shell | no fixture secret in initial HTML |
| super_admin | 200 | chat UI shell | no fixture secret in initial HTML |

Interpretation:

- the server-side page render is feature-gated but not object-gated;
- unauthorized feature roles get a 200 permission-denied HTML page, not a JSON/API 403;
- chat-feature actors receive the UI shell even for invalid/nonmember object parameters because object resolution happens in browser-called APIs;
- no fixture message content appeared in the initial HTML.

### 7.6 Chat around API — VERIFIED

`GET /ezychat/api/v1/channels/{channelId}/messages/{messageId}/around`

| Request | anonymous | no feature | comment-only | chat nonmember | chat member | super_admin |
|---|---:|---:|---:|---:|---:|---:|
| `channels/1/messages/1/around` | 401 `{"token":"invalid"}` | 403 `{"permission":"denied"}` | 403 `{"permission":"denied"}` | 404 `{"channel":"notFound"}` | 200 with private message content | 200 with private message content |
| `channels/1/messages/999/around` | 401 | 403 | 403 | 404 `{"channel":"notFound"}` | 404 `{"message":"notFound"}` | 404 `{"message":"notFound"}` |
| `channels/999/messages/1/around` | 401 | 403 | 403 | 404 `{"channel":"notFound"}` | 404 `{"channel":"notFound"}` | 404 `{"channel":"notFound"}` |

This is the decisive direct-URL boundary: the generated URL does not leak content by itself. Content appears only for a chat-feature actor who is also a channel member in this fixture.

### 7.7 Ordinary message reads — VERIFIED

| Actor | Private channel 1 `GET /channels/1/messages` | Public channel 2 `GET /channels/2/messages` |
|---|---|---|
| anonymous | 401 `{"token":"invalid"}` | 401 |
| no feature | 403 `{"permission":"denied"}` | 403 |
| comment-only | 403 `{"permission":"denied"}` | 403 |
| term-only / post-only | 403 | 403 |
| chat nonmember | 404 `{"channel":"notFound"}` | 404 `{"channel":"notFound"}` |
| chat member | 200 with fixture message contents | 200 with fixture message contents |
| super_admin (also member) | 200 | 200 |

For the tested matrix, public visibility did not make messages readable to a chat-feature nonmember. Both private and public channels returned uniform `404 {"channel":"notFound"}` for the nonmember.

## 8. Pinned-message regression smoke — VERIFIED

This was a focused 0.4.4 regression smoke, not a rerun of the full 0.4.2 matrix.

| Step | Actor | Request | Status/result |
|---|---|---|---|
| negative pin, private | chat nonmember | `PUT /ezychat/api/v1/channels/1/messages/1/pin` | 404 `{"channel":"notFound"}` |
| negative pin, no feature | no feature | same | 403 `{"permission":"denied"}` |
| negative pin, anonymous | anonymous | same | 401 `{"token":"invalid"}` |
| positive pin, private | chat member | same | 204 |
| positive pinned feed | chat member | `GET /ezychat/api/v1/channels/1/messages/pinned` | 200, list includes `LANEB_PRIVATE_SECRET_044` |
| positive pinned feed | super_admin | same | 200, list includes fixture message |
| negative pinned feed | chat nonmember | same | 404 `{"channel":"notFound"}` |
| negative pinned feed | no feature | same | 403 `{"permission":"denied"}` |
| negative pin, public | chat nonmember | `PUT /channels/2/messages/3/pin` | 404 `{"channel":"notFound"}` |
| negative pinned feed, public | chat nonmember | `GET /channels/2/messages/pinned` | 404 `{"channel":"notFound"}` |

Conclusion: the tested pinned-message positive and negative/permission behavior is unchanged enough for a smoke pass on 0.4.4.

## 9. Security assessment

### VERIFIED facts

1. The entity fetcher exposes only metadata, not message content.
2. It exposes whether a referenced message id exists when a referencing row exists.
3. It exposes `channelId` and `parentId` for existing messages.
4. A comment-feature admin can create entity discussions for arbitrary ids without target existence/object validation.
5. A comment-feature admin does not need `chat_management` or channel membership to see decorated metadata.
6. Term/post-feature admins see equivalent decoration through their own surfaces when rows exist.
7. Mention letters can carry the generated clickable URL to admins without chat feature.
8. Direct chat URLs and chat APIs still enforce authentication, feature permission, channel membership, and object existence.
9. No public/unauthenticated exposure was observed: anonymous entity APIs return 401 and the page redirects to login.

### INFERRED assessment

This is a violation of the intended object-permission guidance even if the immediate impact is limited. It is best classified as a **security-sensitive upstream design flaw introduced/enabled by 0.4.4**, not as a critical content-disclosure exploit. The most important exposed facts are message existence, message-to-channel mapping, parent/thread relation, and a precise admin URL. Depending on deployment, these metadata facts can be sensitive operational information even without message bodies.

Because the common-entity interface has no caller context, the upstream fix is architectural rather than a one-line membership check inside the current fetcher signature.

### What the generated URL leaks beyond 404/nonmember results

The URL itself leaks nothing additional when opened: authentication/feature/member checks still block access. The leak occurs before opening it because the URL string and properties already reveal `channelId`, and the entity decoration/non-decoration distinction reveals existence. For a nonmember chat admin, opening the URL ultimately reaches the same `404 {"channel":"notFound"}` data boundary; for comment/term/post-only admins it reaches feature denial.

## 10. Cleanup and residue — VERIFIED

API cleanup first:

| Action | Status |
|---|---:|
| unpin message 1 | 204 |
| delete discussion 1 | 204 |
| delete discussion 2 | 204 |
| remove tagged data for message 1 | 204 |
| remove tagged data for message 999 | 204 |
| delete system tag through API | 400 `{"term":"notArchived"}` |

Because the system-tag delete API required archival semantics, the remaining fixture rows were removed by direct SQL inside the disposable sandbox only. Final post-cleanup counts were zero for:

- fixture messages 1–3;
- channels 1–2 and members;
- message actions;
- discussion posts/meta;
- system tag and tagged-data rows;
- personalized fixture rows;
- mention letters/receivers and notifications/receivers;
- test admins, roles, role-feature rows, access tokens, and activity histories.

Residue scan for `laneb` fixture names/rows returned empty in queried fixture tables. No database volumes were deleted. After evidence collection, both sandbox containers were stopped with `docker compose stop` (`ezyplatform` exited 143, `mysql` exited 0); volumes remain intact. No production or external service state was touched.

Exact cleanup evidence is in `cleanup` in the JSON evidence.

## 11. Remaining UNVERIFIED items

1. Socket lane runtime behavior, realtime send/receive, and socket authorization paths were not started or tested. Artifact analysis found no socket class changes.
2. Browser end-to-end rendering after JavaScript navigation was inferred from static `list.min.js` plus direct page/API probes; no browser automation was run.
3. A privileged nonmember case was not isolated: the superadmin fixture account was also an explicit channel member.
4. The full set of chat endpoints was not exhaustively probed for channel-existence side channels beyond message/pinned/around routes.
5. Private system-data-tag access semantics beyond the tested public tag were not matrixed.
6. The normal production creation path for personalized contents was not established; the personalized row was a direct DB fixture solely to exercise decoration.
7. Long-running data appenders, real push, and external services were not tested.

## 12. Reproduction artifact map

The machine-readable JSON contains:

- complete 0.4.4 ZIP inventory with per-file SHA-256;
- normalized 0.4.3/0.4.4 outer and jar diffs;
- artifact checksums and module metadata;
- exact route inventory hits;
- condensed API probe matrix;
- exact page and around matrices;
- exact pinned-message smoke steps;
- cleanup API statuses, post-cleanup counts, and residue scan results.

Sensitive runtime state (passwords/access tokens) is not included. `{"token":"invalid"}` appears only as an error response, not as a credential.
