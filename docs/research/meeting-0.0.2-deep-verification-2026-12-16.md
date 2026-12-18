# Lane C — `meeting 0.0.2` deep artifact and disposable-sandbox runtime verification

Date: 2026-12-16
Status: **DONE_WITH_CONCERNS**

## 1. Executive verdict

**`meeting 0.0.2` is not a safe pin candidate for confidential or strongly moderated meetings.** It does **not** fix the decisive 0.0.1 moderation split-brain:

- kick remains non-durable meeting access control;
- ban blocks meeting rejoin but does **not** remove companion ezychat membership or posting ability;
- artifact review still shows no ezychat membership-removal or media-token revocation machinery;
- the new joined-meetings history continues to include a participant after `BANNED`, because “joined” means `joinedAt IS NOT NULL`, not “still inside”.

At the same time, **0.0.2 is not an artifact-level moderation regression relative to 0.0.1**: the admin moderation bytecode is effectively identical and every web-plugin class is byte-identical. For a deployment that already accepts the 0.0.1 moderation boundary and only wants the admin joined-history feature, 0.0.2 is a feature-incremental update rather than a security downgrade. The one runtime delta observed is API error mapping: a banned web guest rejoin produced HTTP 500 with an empty body in 0.0.2, although the server log shows the correct `BadRequestException {participant=banned}`; the admin-lane banned rejoin returned exact HTTP 400 `{"participant":"banned"}`.

**Bottom line:** keep 0.0.2 blocked for confidential/moderated meeting use. Consider it only as a low-risk functional increment for non-confidential deployments where the known 0.0.1 moderation boundary is already acceptable.

## 2. Evidence labels

- **VERIFIED-ARTIFACT** — directly extracted/compared from the downloaded marketplace ZIPs, bytecode, resources, and SQL.
- **VERIFIED-RUNTIME** — observed through HTTP/API responses, database rows, or server logs in the disposable sandbox.
- **INFERRED** — interpretation from verified evidence, not separately runtime-proven.
- **UNVERIFIED** — not tested in this phase.

## 3. Artifact identity and inventory

### 3.1 Exact ZIPs

| version | size bytes | SHA-256 | non-directory entries | label |
|---|---:|---|---:|---|
| 0.0.1 | 13,751,824 | `bbdffaedbc0150b3344179dc0da39b4540bebfb2aeb1782270618a4d67063884` | 81 | VERIFIED-ARTIFACT |
| 0.0.2 | 13,759,542 | `1b4771b274d148c57798bb7570b4ef93e703cf2728821dcf7697445b079a9fb5` | 81 | VERIFIED-ARTIFACT |

The 0.0.2 hash exactly matches the coordinator-supplied value.

Top-level inventory shape is unchanged: `meeting/info.properties`, admin plugin metadata/resources/lib jars, and web plugin metadata/resources/lib jars. Both archives target Java 8.

### 3.2 Module dependencies

Direct module dependencies are unchanged:

- admin plugin: `ecommerce,ezychat`
- web plugin: `ezyaccount,ezychat,ezylogin`

Build dependency drift in `dependencies.xml`:

| dependency | 0.0.1 | 0.0.2 |
|---|---:|---:|
| ecommerce | 1.5.9 | 1.6.4 |
| ezyarticle | 1.5.8 | 1.5.9 |
| ezychat | 0.3.9 | 0.4.4 |
| ezycrm | 0.6.3 | 0.6.4 |
| ezylogin | 0.4.8 | 0.4.9 |
| meeting | 0.0.1 | 0.0.2 |

Other listed build dependencies remained unchanged (`ezyaccount 0.2.4`, `ezymail 0.3.4`, `ezyrating 0.4.6`, `jsoup 1.18.3`, `zxing 3.5.3`, `javax.mail 1.6.2`, `ezy.server.client 1.3.2`).

Runtime dependency closure used in the sandbox, dependency-first:

`ecommerce -> ezyarticle -> ezyaccount -> ezychat -> ezymail -> ezylogin -> meeting`

### 3.3 Schema SQL

The coordinator’s artifact-only finding is confirmed. `meeting/admin/plugins/meeting/resources/scripts/scripts.sql` is byte-identical in both versions:

- size: 10,703 bytes
- SHA-256: `a789b09760aea287e25f7df40dfe531bf09ce46f44a57b6ae589278366474c24`

**VERIFIED-ARTIFACT:** there is no schema migration delta in 0.0.2.

## 4. Exact artifact diff

### 4.1 Outer ZIP diff

Changed:

- `meeting/admin/plugins/meeting/dependencies.xml`
- `meeting/admin/plugins/meeting/module.properties`
- `meeting/admin/plugins/meeting/resources/messages/messages.properties`
- `meeting/admin/plugins/meeting/resources/messages/messages_vi.properties`
- `meeting/admin/plugins/meeting/resources/templates/meeting/meeting/create.html`
- `meeting/info.properties`
- `meeting/web/plugins/meeting/module.properties`

Jar filenames changed only because embedded version names changed:

- `meeting-admin-plugin-0.0.1.jar` -> `meeting-admin-plugin-0.0.2.jar`
- admin-copy `meeting-sdk-0.0.1.jar` -> `meeting-sdk-0.0.2.jar`
- web-copy `meeting-sdk-0.0.1.jar` -> `meeting-sdk-0.0.2.jar`
- `meeting-web-plugin-0.0.1.jar` -> `meeting-web-plugin-0.0.2.jar`

### 4.2 Nested jar class/resource diff

| jar | old classes | new classes | class/resource delta |
|---|---:|---:|---|
| admin plugin | 147 | 149 | +2 classes, 6 changed classes, plus Maven metadata |
| admin-copy SDK | 186 | 186 | 3 changed classes, plus Maven metadata |
| web plugin | 96 | 96 | **0 changed classes**; only Maven `pom.xml`/`pom.properties` metadata changed |

Admin jar changes:

- added `org.youngmonkeys.meeting.admin.response.AdminJoinedMeetingResponse`
- added its builder class
- changed:
  - `AdminApiMeetingController`
  - `AdminMeetingModelDecorator`
  - `AdminMeetingControllerService`
  - `AdminMeetingsController`
  - `AdminMeetingModelToResponseConverter`
  - `AdminMeetingValidator`

SDK changes:

- `DefaultMeetingParticipantFilter`
- its builder
- `MeetingService`

This confirms the coordinator’s finding that the joined-meeting response/filter/controller/service/decorator/converter/validator path changed.

### 4.3 Exact endpoint and query logic

**VERIFIED-ARTIFACT:** `AdminApiMeetingController` has:

- controller base annotation `/api/v1`
- method annotation `DoGet("/joined-meetings")`
- feature annotation `meeting_management`

Thus the mounted admin API path is exactly:

`GET /meeting/api/v1/joined-meetings`

Parameters include:

- `status`
- `joinedAtFrom`
- `joinedAtTo`
- `sortOrder`
- `nextPageToken`
- `prevPageToken`
- `lastPage`
- `limit`, default `30`

**VERIFIED-ARTIFACT:** `DefaultMeetingParticipantFilter` constructs a self-scoped participant query:

- `INNER JOIN Meeting m ON m.id = e.meetingId`
- `e.participantType = :participantType`
- `e.participantId = :participantId`
- `e.joinedAt IS NOT NULL`
- optional `e.joinedAt >= :joinedAtFrom`
- optional `e.joinedAt <= :joinedAtTo`
- optional `m.status = :meetingStatus`

Important semantic: `joined=true` is implemented as **`joinedAt IS NOT NULL`**, not as current participant status `JOINED`.

`AdminJoinedMeetingResponse` fields are exactly:

- `participantId`
- `role`
- `participantStatus`
- `manageable`
- `joinedAt`
- `leftAt`
- nested `meeting`

Nested `AdminMeetingResponse` fields are:

`id, parentId, roomName, provider, meetingType, title, description, contentPostId, roomId, ownerType, ownerId, ownerUuid, ownerName, accessType, allowGuests, lobbyEnabled, transcriptionEnabled, locked, maxParticipants, status, startedAt, endedAt, createdAt, updatedAt`

### 4.4 Admin UI and messages

`create.html` adds a “joined meetings” panel under the creation/join UI with:

- status filter populated from `meetingStatuses`
- joined-at date-range picker
- limit selector 30/50/100/200
- table columns: id, title, roomName, owner, role, status, joinedAt, leftAt, actions
- first/prev/next/last pagination controls
- exact API URL constant `/meeting/api/v1/joined-meetings`

Dynamic title/room/owner/role/status/time values are passed through `ezyadmin.escapeHtml` in the stock template.

English messages add at least:

- `no_joined_meetings=You have not joined any meetings yet.`

Vietnamese messages add corresponding `joined_meetings` and `no_joined_meetings` labels.

### 4.5 Revocation machinery scan

**VERIFIED-ARTIFACT:** no obvious ezychat membership removal or media-token revocation machinery was added.

Specific evidence:

- normalized bytecode of admin `removeParticipant` is identical between 0.0.1 and 0.0.2;
- normalized bytecode of private `removeParticipantFromRoom` is identical between 0.0.1 and 0.0.2;
- all 96 web-plugin classes are byte-identical;
- term scan did not find `revokeToken`, `revokeAccess`, `invalidateToken`, `removeMember`, `removeChannelMember`, or `deleteMember` in relevant meeting classes;
- web ezychat integration contains add/check/push operations (`addMemberToChannelIfAbsent`, `pushChannelMembersAsync`) but no removal operation.

Provider-specific artifact interpretation:

- **Jitsi:** does not advertise `REMOVE_PARTICIPANT`; moderation cannot even invoke provider removal for Jitsi.
- **LiveKit:** advertises `REMOVE_PARTICIPANT` and calls LiveKit remove-participant for a connected participant. Join tokens are self-signed HS256 JWTs with issuer/subject/nbf/expiry/video grants. The artifact has no token id, revocation list, or token invalidation mechanism. **INFERRED:** already-minted but not yet redeemed LiveKit join tokens are not shown as revoked by meeting moderation.

## 5. Runtime environment and setup disclosures

Runtime verification happened only in the disposable sandbox, never in the original checkout's LOCAL compose project.

- core: `1.6.3`
- meeting: `0.0.2`
- ecommerce: `1.6.4`
- ezyarticle: `1.5.9`
- ezyaccount: `0.2.4`
- ezychat: `0.4.4`
- ezylogin: `0.4.9`
- ezymail: `0.3.4`

Setup disclosures that must not be mistaken for product behavior:

1. Fixture admins/users were created only for probing.
2. A `meeting_management` role had to be manually populated with feature URI mappings; merely assigning a role name was insufficient.
3. `ezylogin_activation_required` was temporarily set false and one fixture user row was activated in the disposable DB to permit web-user probing.
4. Jitsi was configured to dead loopback `127.0.0.1:9999` with blank API key. No real Jitsi or LiveKit media service was installed or controlled.
5. The three meeting creation/guest booleans were enabled for probes and restored to false during cleanup.
6. Socket connector pushes timed out because the socket server is not started by this compose service. This is environmental; HTTP/SSE ezychat was verified directly.

## 6. Exact joined-meetings runtime probe matrix

All admin API probes below used the exact mounted path `/meeting/api/v1/joined-meetings`. The path `/api/v1/joined-meetings` without the `/meeting` prefix is **not** the API; it returns the admin HTML shell rather than the endpoint.

| case | actor | result | interpretation |
|---|---|---:|---|
| unauthenticated | anonymous | **401** `{"token":"invalid"}` | auth required |
| no meeting feature | seller-only fixture admin | **403** `{"permission":"denied"}` | feature RBAC enforced |
| superadmin who joined meeting 1 | superadmin | **200**, total 1, `manageable=true` | self scope, not all meetings |
| owner fixture | owner admin | **200**, total 3, all `manageable=true` | owner can manage own rows |
| ordinary joined fixture | joined non-owner admin | **200**, total 3, all `manageable=false` | sees only self-history, cannot manage |
| ordinary nonparticipant fixture | admin with feature but no joins | **200**, total 0 | allow-list does not leak other meetings |
| joined fixture + `allowAccessAllMeetings=true` | joined non-owner admin | **200**, total still 3, `manageable=true` | allow-all changes only `manageable`, not query scope |
| valid `status=ACTIVE` | owner | **200**, 3 rows | filter works |
| valid `status=ENDED` | owner | **200**, 0 rows | filter works |
| invalid `status=BOGUS` | owner | **400** `{"status":"invalid"}` | validated |
| valid joined range | owner | **200**, 3 rows | filter works |
| future joined range | owner | **200**, 0 rows | filter works |
| inverted range `from=2000&to=1000` | owner | **400** `{"joinedAtTo":"invalid"}` | validated |
| `limit=0` | owner | **400** `{"pageSize":"invalid"}` | lower bound enforced |
| `limit=-1` | owner | **400** `{"pageSize":"invalid"}` | lower bound enforced |
| `limit=abc` | owner | **400** `{"limit":"invalid"}` | type validation before service validation |
| `limit=200`, `201`, `1000`, `5000` | owner | **200** | accepted |
| `limit=5001`, `10000` | owner | **400** `{"pageSize":"invalid"}` | maximum valid page size is 5000 |
| `sortOrder=ID_DESC` | owner | **200**, ids `[3,2,1]` | explicit sort works |
| `sortOrder=BOGUS` | owner | **200**, ids `[3,2,1]` | invalid sort silently falls back; no 400 |
| `sortOrder=id_desc` lowercase | owner | **200**, ids `[3,2,1]` | lowercase also falls back/default; no validation error |
| first page `limit=2` | owner | **200**, ids `[3,2]` | keyset pagination works |
| next page token | owner | **200**, ids `[1]` | keyset pagination works |
| previous page token | owner | **200**, ids `[3,2]` | reverse keyset pagination works |
| `lastPage=true` | owner | **200**, ids `[2,1]` | last-page mode works |
| malformed `nextPageToken=bogus` | owner | **500** `{"error":"java.lang.IllegalArgumentException"}` | malformed input is not mapped to 400 |
| ban joined admin participant | owner | **204** | moderation operation succeeded |
| banned admin rejoin | joined fixture admin | **400** `{"participant":"banned"}` | admin-lane access control blocks rejoin |
| joined-history after ban | banned joined fixture admin | **200**, row still present with `participantStatus=BANNED` | history is not “currently joined” |

### 6.1 Scope/RBAC verdict

**VERIFIED-RUNTIME:** the endpoint is self-scoped. An ordinary admin with the feature sees only rows for their own admin participant id. A nonparticipant sees an empty page. A seller-only admin without the `meeting_management` feature gets 403. `allowAccessAllMeetings` affects only whether rows are marked `manageable`; it does not turn the endpoint into a global meeting list.

### 6.2 Intended history semantics vs bug

The UI explicitly displays participant status and left-at, so “joined meetings” can plausibly mean **meeting participation history**, not “meetings I am currently inside”. On that reading, including `BANNED`/`KICKED` history is intended UI semantics.

However, the implementation joins the **live meeting row** and returns current mutable meeting metadata. Because a `BANNED` participant remains in the result set, a revoked admin can likely continue to monitor current title/description/status/room metadata after revocation. **INFERRED:** this is a post-revocation information-exposure bug even if historical inclusion itself is intended. This exact mutation-after-ban visibility was not separately runtime-tested.

### 6.3 Sensitive field exposure

**VERIFIED-RUNTIME:** the response did **not** include:

- meeting passcode;
- provider API key/secret;
- media join token;
- participant list.

It did include:

- `roomName`
- `description`
- `provider`
- owner type/id/uuid/name
- access type, guest/lobby/transcription/locked flags
- max participants, meeting status and timestamps

Because query scope is self-only, this is not a cross-meeting leak to arbitrary admins. The concern is narrower: a joined but non-owner/non-global admin — including one later banned — receives live meeting metadata and internal owner identifiers. The room name is not newly leaked while the person is a legitimate participant, but retaining ongoing access to it after revocation weakens the moderation boundary. `ownerUuid` is an internal stable identifier and appears unnecessary for this UI.

## 7. Moderation split-brain regression matrix

Fixture flow: owner creates meeting, guest joins, owner kicks/bans participant, guest attempts rejoin and direct companion-channel post.

| step | actor | result | evidence meaning |
|---|---|---:|---|
| kick participant 10 | owner | **204** | operation accepted |
| rejoin after kick | guest | **200**, `participantStatus=JOINED` | kick is not durable access control |
| direct post after kick | guest | **200**, SSE `event: message`, persisted message id 2 | ezychat access remains after kick |
| ban participant 10 | owner | **204** | operation accepted |
| rejoin after ban | guest | **500**, empty body | access still blocked, but error mapping wrong |
| direct post after ban | guest | **200**, SSE `event: message`, persisted message id 3 | ezychat access remains after ban |

Relevant server log for the web banned rejoin:

```text
BadRequestException: {participant=banned}
    at WebMeetingJoinValidator.validateParticipantNotBanned
...
post handle request uri: /api/v1/meeting/meetings/ksj-txcw-dee/join, method: POST, code: 500
```

Database evidence before cleanup confirmed the persisted post-ban channel message content `post ban direct channel canary` and member state in the companion ezychat channel.

### 7.1 0.0.1 vs 0.0.2 moderation comparison

| behavior | 0.0.1 baseline | 0.0.2 result | verdict |
|---|---|---|---|
| kick then rejoin | rejoin 200 / JOINED | rejoin 200 / JOINED | unchanged |
| ban then rejoin | documented 400 `participant banned` | admin lane 400 exact JSON; web guest 500 empty body with correct exception in logs | access decision unchanged; web error mapping degraded/ inconsistent |
| ban then direct ezychat post | direct post succeeds | direct post succeeds | unchanged split-brain |
| ezychat membership removal | absent | absent | unchanged |
| provider token revocation | absent | absent | unchanged |
| Jitsi participant removal | unsupported feature | unsupported feature | unchanged |
| LiveKit connected-participant removal | provider call exists | provider call exists | unchanged; no evidence of already-minted token revocation |

**VERIFIED-ARTIFACT:** the moderation logic itself is unchanged. The admin moderation bytecode is normalized-identical and web classes are byte-identical.

**INFERRED:** the 500-vs-400 web discrepancy is most likely caused by dependency/runtime exception-mapping drift rather than meeting source logic, because the meeting web classes are byte-identical. It is not an access bypass, but it is an API correctness/observability regression relative to the documented baseline.

## 8. Security assessment

### Fixed in 0.0.2

No decisive moderation/security issue from 0.0.1 is shown as fixed.

The release does add a useful self-service admin joined-history API/UI with mostly sound scoping and field validation.

### Weakened in 0.0.2

No artifact evidence shows weakened moderation logic.

Runtime API correctness is weaker/inconsistent for banned web guest rejoin: HTTP 500 empty body rather than a stable client-visible 400 error. This does not grant access.

### Unchanged and still blocking

1. Kick is not durable access control.
2. Ban does not remove companion ezychat membership or posting ability.
3. No artifact evidence of revocation for already-minted provider tokens.
4. Joined-meeting history remains available to BANNED participants and exposes live mutable meeting metadata.
5. Malformed pagination tokens produce HTTP 500 rather than validation 400.
6. Invalid sort order silently falls back instead of returning validation feedback.

## 9. Cleanup and residue

Fixture cleanup was completed before stopping the disposable sandbox:

- fixture meetings: 0 remaining
- fixture meeting participants: 0 remaining
- fixture ezychat channels/messages/member rows: 0 remaining for fixture channels
- fixture admins/users: 0 remaining
- manually created role id 6 and feature mappings: 0 remaining
- admin activity histories generated during this fresh disposable probe: 0 remaining
- temporary `ezylogin_activation_required` override: removed
- meeting creation/guest booleans: restored to false
- Jitsi provider settings: restored to blank/deactivated initial state
- sandbox containers/processes: stopped

Residual state by design:

- the disposable sandbox checkout, Docker volumes, and installed plugin closure still exist but are stopped;
- no database volumes were deleted because destructive volume deletion requires separate approval;
- virtual background import metadata and other non-fixture plugin installation state remain in the stopped disposable sandbox.

## 10. Remaining UNVERIFIED items

1. Real LiveKit/Jitsi media behavior, token redemption, token expiry, and provider-side enforcement — intentionally not tested because no real media host service was installed or controlled.
2. Whether editing a meeting after banning an admin is immediately visible through joined-meetings — strongly implied by the live join query, but not separately runtime-tested.
3. Browser-driven end-to-end rendering/interaction of the new admin joined-meetings UI; only template/artifact analysis and direct API probes were performed.
4. Socket connector push behavior; the compose service does not start the socket server. HTTP/SSE ezychat posting was verified.
5. Production marketplace writes/install behavior — prohibited and not tested.

## 11. Recommendation

Do not treat 0.0.2 as a moderation/security fix. Pin/upgrade guidance should say:

- **For confidential or moderated meetings:** blocked, same boundary as 0.0.1.
- **For non-confidential collaboration already accepting the 0.0.1 boundary:** acceptable incremental feature update, with the caveat that banned web users may see a 500 instead of a clean 400 on rejoin.
- **Documentation/open questions:** record that “joined meetings” means historical `joinedAt IS NOT NULL`, not current membership; decide whether BANNED/KICKED rows should expose live mutable meeting metadata; clarify whether malformed pagination tokens and invalid sort orders should produce 400.
