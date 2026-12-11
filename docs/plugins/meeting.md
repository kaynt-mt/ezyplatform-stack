# meeting

Online meetings — rooms, participants, invitations, guest registration, notes, transcripts, in-meeting chat — orchestrated over **self-hosted LiveKit or Jitsi**, with pluggable providers, physical/hybrid meeting-room management, and browser-side virtual backgrounds.

> **0.0.1 maturity/security caveat — read before depending on this plugin.** Routes, schema, installation, admission APIs and moderation probes are verified on the sandbox, but **no end-to-end live media session has been run**. More importantly, meeting moderation is split-brain across meeting rows, ezychat membership, and media-provider bearer tokens: a banned participant remained able to post directly to the meeting-created ezychat channel, kick is rejoinable, and no media-token revocation exists in the artifact. Treat meeting as a promising 0.0.1 orchestration layer, not a production-grade confidential-meeting boundary.

- **Marketplace version on core 1.6.3:** `0.0.1` — youngest tier.
- **Verified:** 2026-12-10 on the disposable sandbox; artifact/runtime deep dive in [../research/meeting-deep-dive-2026-12-10.md](../research/meeting-deep-dive-2026-12-10.md), with [artifact cross-check](../research/meeting-parent-artifact-crosscheck-2026-12-10.md) and [runtime cross-check](../research/meeting-0.0.1-runtime-crosscheck-2026-12-10.md).
- **Independent-lane caveat:** both cross-check sessions could not be created because the organization quota returned `out_of_quota`; decisive claims are parent artifact/runtime evidence, not independent lane corroboration.

---

## Feature inventory

Status: ✅ live-verified · 🫙 artifact/bytecode verified · ❌ absent/refuted · ❓ unresolved

| Feature | Status | Evidence / correction |
|---|---|---|
| Meetings create/list/detail/join/leave/end/lock | ✅ | Runtime-created meetings across admin/web lanes; unauthenticated create/join positive control 401; lifecycle responses exact |
| Pluggable providers (LiveKit + Jitsi) | ✅ routes + partial runtime | Provider CRUD/default/activation works; dead-provider probes prove orchestration but no real A/V media session |
| Jitsi token/tokenless join | ✅ orchestration | Credential-less fixture returned `token:null` plus direct join URL to configured loopback; artifact confirms HS256 JWT mode when secret exists |
| LiveKit room operations | ✅ routes + failure rehearsal | Dead-server join returned 500 after participant was already persisted JOINED; real room lifecycle unverified |
| Embedded LiveKit server management | 🫙 host-control boundary | Download/start/stop/restart machinery exists; binary download lacks observed checksum/signature verification |
| Jitsi Docker setup automation | 🫙 secrets-bearing manual host script | Generated sudo script embeds `JWT_APP_SECRET`/derived passwords; plugin returns the script rather than auto-running it. Provider maturity is differently deep, not deep-vs-thin: LiveKit has the richer room SDK while `AdminJitsiDockerManager` is a substantial provisioning subsystem |
| Guest access without preexisting accounts | ✅ | `POST .../guests/register` creates activated anonymous platform users and access-token cookies |
| **Guest registration before passcode validation** | ✅ defect | PASSCODE meeting registration 204 + user row without passcode; passcode only enforced at join |
| Invitations | ✅ strong core controls | Random 32-byte base64url token, SHA-256 hash at rest, atomic conditional use-count update, max-use and expiry runtime-verified |
| Passcodes | ✅ strong storage/control | BCrypt-shaped 60-character hash; wrong/blank 400, correct 200 |
| Participant moderation | ✅ split verdict | Kick 204 then immediate rejoin 200; ban blocks meeting rejoin 400; **neither removes ezychat membership** |
| In-meeting chat | ✅ privacy boundary failure | Meeting creates private ezychat channel, but banned participant remained channel member and posted directly through ezychat |
| Notes | ✅ strict author/object controls + raw storage | Unjoined 404, cross-author write 403, owner write 200; active HTML is raw at rest and stock templates escape it |
| Transcription segments | ✅ manual ingestion, not capture | Caller supplies content/confidence/timing; no built-in STT/provider capture; disabled meetings reject writes |
| Browser output encoding | ✅ positive control in inspected stock templates | Notes/chat/transcripts/participant names/meeting titles interpolate through `ezyweb.escapeHtml` before insertion |
| Physical/hybrid meeting rooms | ✅ CRUD with corrected policy semantics | Geography/capacity/location pickers exist; room policy fields are **not inherited** by meetings created with `roomId` |
| Virtual backgrounds | ✅ object authorization positive | Custom backgrounds require non-guest USER actor, owned IMAGE/AVATAR media, owner/shared read authorization |
| Recurring/breakout meetings | ❌ dead surface in 0.0.1 | `parent_id`/`BREAKOUT` exist in schema/model, but both create validators reject BREAKOUT and no creation path exists |
| Rich content link | ❌ dead surface in 0.0.1 | `content_post_id` exists in schema/response but is never set by scanned create/management paths |
| Scale | measured | 56 admin API handlers + 28 web API handlers + 3 web page handlers; 8 tables / 113 columns / 0 foreign keys |

## Decisive security/integrity findings

1. **Moderation is split-brain and incomplete.** Meeting rows, ezychat membership, and media-provider bearer tokens are three separate access planes. Runtime proves a banned participant could still post to the private meeting chat through direct ezychat APIs. Artifact proves no ezychat membership removal and no bearer-token revocation/rotation exists.
2. **Kick is not durable access control.** KICKED is neither blocked nor admitted in the join validator; a fresh join overwrites it. Ban is the durable meeting-admission block, but even ban does not revoke chat access and is not proven to revoke media tokens.
3. **Provider failure corrupts admission state.** The participant row is saved JOINED before provider room creation/token generation. Dead-LiveKit runtime returned 500 yet left the participant JOINED.
4. **Anonymous-user creation precedes passcode admission.** Guest registration is intentionally account-light but creates persistent anonymous platform users before passcode validation; rate limiting/anti-abuse is outside the plugin evidence.
5. **Bearer tokens are powerful and long-lived.** Default provider token TTL is 21,600 seconds (6 hours). LiveKit tokens carry roomJoin/publish/subscribe/data grants and host-only roomAdmin; Jitsi can carry moderator claims. Nothing invalidates them after moderation.
6. **Sparse settings PUT resets security/feature booleans.** `{}` returns 204 while setting admin/user creation and guest access flags false. Never use sparse automation.
7. **Create capability asymmetry.** Admin API can enable transcription but not guest access; web API can enable guest access but not transcription.
8. **Room records look policy-bearing but are not enforced/inherited.** PASSCODE/guest/lobby/transcription/provider fields on physical rooms do not propagate into meetings created with `roomId`; deleting a room leaves orphan `room_id` references.
9. **Meeting metadata visibility is broader than protected content.** Any authenticated actor who knows a random roomName can fetch basic metadata; description is hidden unless owner/admitted.
10. **Provider/host setup is privileged infrastructure control.** LiveKit binary provenance is not established; Jitsi setup creates a secrets-bearing sudo script. Treat these routes as host-control-plane features.

## Positive controls worth reusing

- Passcodes use the platform password manager and BCrypt-shaped storage.
- Invitation raw tokens are never stored; hash lookup uses SHA-256 and max-use increment is conditional SQL.
- Invitation expiry and max-use behavior are runtime-correct for the tested matrix.
- Notes check exact author actor type/id for mutation; cross-author update/delete returns 403.
- Admin meeting list/detail applies owner-vs-allow-all scoping; ordinary meeting managers do not automatically get global access through those routes.
- Provider secrets use PASSWORD settings and responses expose only `apiSecretSaved`, not the secret.
- Virtual custom backgrounds require ownership of IMAGE/AVATAR media and owner/shared read authorization.
- Stock templates consistently escape inspected user-controlled meeting/chat/note/transcript strings.

## Complete endpoint inventory

Counts are exact from artifact handler annotations. Admin mount prefix `/meeting/api/v1/`; web API prefix `/api/v1/meeting/`; web pages `/account/meetings`, `/account/meetings/{roomName}`, `/meeting/m/{roomName}`.

### Admin lane — Meetings (23 API handlers)

`GET /meetings`; `POST /meetings/add`; `GET /meetings/{meetingId}`; `GET /meetings/room-names/{roomName}/check`; join/leave/end/lock; participants list/kick/ban/unban; invitations list/revoke; chat messages; notes list/add/update/delete; transcript list/new/add/delete.

### Admin lane — Providers, host control, rooms, settings (33 API handlers)

- Provider CRUD/default/activate/deactivate/check: `GET /meeting-providers`, `GET/PUT/DELETE /meeting-providers/{code}`, activate/deactivate/set-as-default, Jitsi server check/setup, LiveKit room list/end/participants/remove.
- Embedded LiveKit server process: `GET /meeting/livekit-server`, `POST .../install|start|stop|restart`.
- Physical rooms: `GET /meeting-rooms`, `GET /meeting-rooms/suggest`, `POST /meeting-rooms/add`, `GET/PUT/DELETE /meeting-rooms/{roomId}`.
- Location pickers: countries→provinces→districts/wards.
- Virtual backgrounds admin library; admin-wide access grant; settings PUT.

### Web lane — API (28 handlers)

`GET /my-meetings`; `POST /meetings/add`; room detail/join/leave/end/lock keyed by `{roomName}`; guest registration; invitations list/add/revoke; participants list/admit/kick/ban; chat messages; notes CRUD; transcript list/new/add/delete; virtual backgrounds list/add/delete/image.

## Entity model — 8 tables / 113 columns

- `meeting_meetings` — roomName unique public key; provider/type/title/description; polymorphic owner; access type/passcode/guest/lobby/transcription/lock; optional `room_id`, `chat_channel_id`, `content_post_id`; lifecycle timestamps and max participants.
- `meeting_meeting_participants` — unique `(meeting_id, participant_type, participant_id)`; role/status/joined/left/display name. Guests are anonymous `ezy_users`, not a separate principal type.
- `meeting_meeting_invitations` — unique `token_hash`; role; max/used counts; expiration/status.
- `meeting_rooms` — physical/hybrid room inventory with slug, polymorphic owner, ecommerce geography ids, capacity, address, plus currently non-inherited media/access policy columns.
- `meeting_meeting_transcript_segments` — caller-supplied speaker/content/language/timing/confidence/status.
- `meeting_meeting_notes` — polymorphic author, note type, raw mediumtext content.
- `meeting_provider_settings` — unique provider code, server URL/api key/token TTL/priority/status; secrets live separately in PASSWORD settings.
- `meeting_virtual_backgrounds` — unique `(owner_type,owner_id,media_id)`; source/name/priority/status.

No foreign keys exist; logical references can orphan, as runtime-proved for deleted physical rooms.

## Integration surfaces

- **Ezychat:** meeting join lazily creates PRIVATE channels and adds participants. This is not just internal plumbing: direct ezychat APIs remain usable by retained members after meeting kick/ban. Any integration must treat the channel as an independent access plane.
- **Ezyaccount/ezylogin:** guests are created as anonymous platform users with access-token cookies. Identity, rate limiting, retention and deletion therefore become platform-user concerns, not meeting-local concerns.
- **Ecommerce:** geography services power physical-room location pickers. There is no proven commerce/booking linkage.
- **External media providers:** LiveKit/Jitsi receive room names and participant identity metadata; Jitsi JWT can include email/avatar/moderator claims. Media infrastructure is a trust/PII boundary.
- **CMS/rich content:** `content_post_id` is dead surface in 0.0.1 despite schema/response shape.

## Known gaps + open questions

- Real media session and token revocation: open question 303.
- Provider installer provenance/upgrade/CVE posture: open question 304.
- Capacity race and admission invariants: open question 305.
- Room-suggest cross-admin leakage and room-policy/product intent: open question 306.
- Virtual-background browser/ML privacy and static asset hardening: open question 307.
- Transcription capture source is answered negatively for built-in capture: manual REST ingestion only; external transcription must push segments.
- No recording endpoints or recording persistence were found.

## Evidence log — 2026-12-10

1. Exact artifact hashes/class counts/module dependencies above; runtime schema exactly 8 tables/113 columns/0 foreign keys.
2. Anonymous create/join positive controls 401; validation negatives all 400.
3. Guest/passcode/invitation matrices runtime-verified.
4. Kick/ban and direct ezychat banned-post evidence runtime-verified.
5. Sparse settings, create asymmetry, transcript ingestion, note authorization, room non-inheritance/orphan deletion, dead-provider JOINED residue runtime-verified.
6. All fixture meetings/users/tokens/chat artifacts/provider secrets/settings created for probes were cleaned up in the disposable sandbox.
7. No real LiveKit/Jitsi media server was installed or joined; no host installer command was executed.

[Back to the plugin index](README.md)
