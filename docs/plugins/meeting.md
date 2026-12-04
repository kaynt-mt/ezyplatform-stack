# meeting

Online meetings — rooms, participants, invitations, guest registration, notes, transcripts, in-meeting chat — orchestrated over **self-hosted LiveKit or Jitsi**, with pluggable providers, physical/hybrid meeting-room management, and browser-side virtual backgrounds.

> **0.0.1 maturity caveat — read before depending on this plugin.** This is the youngest release tier. Routes, schema, and admin pages are verified live on the sandbox, but **no end-to-end live media session has ever been run** — doing so requires a real LiveKit or Jitsi deployment, which the sandbox does not carry. Provider-configuration endpoints exist and return 200; actual audio/video session establishment is unverified. Treat every media-path feature as requiring a pilot before production reliance.

- **Marketplace version on core 1.6.1:** `0.0.1` — youngest tier. · **Verified:** 2026-11-30 on sandbox core 1.6.1 (deps ecommerce+ezychat admin-side, ezyaccount+ezychat+ezylogin web-side — all active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Meetings CRUD + lifecycle (join/leave/end/lock) | ✅ | `GET /meeting/api/v1/meetings` → 200 pagination envelope; full lifecycle routes on both lanes (inventory below) |
| **Pluggable meeting providers (LiveKit + Jitsi)** | ✅ routes | 14 `meeting-providers` routes: CRUD, `activate`/`deactivate`, `set-as-default`, provider-specific server checks; `meeting_provider_settings` table carries `server_url`/`api_key`/`token_ttl_seconds`/`handling_provider` |
| **Embedded LiveKit server management** | ✅ routes | `GET/POST /meeting/livekit-server[/install|/start|/stop|/restart]` — the admin lane can **install and drive a LiveKit server process** from the plugin UI |
| **Jitsi Docker setup automation** | ✅ routes | `GET/POST /meeting-providers/{code}/jitsi-docker-setup` + `jitsi-server-check` — guided self-hosting of Jitsi via Docker |
| LiveKit room introspection | ✅ routes | `livekit-rooms` list, per-room `participants`, `end`, `participants/{identity}/remove` — admin visibility into the media server itself |
| Participant moderation (admit/kick/ban/unban) | ✅ routes | `participants/{id}/admit` (web), `kick`, `ban`, `unban` — full moderation ladder; lobby model (`lobby_status` column, `admit` endpoint) |
| **Guest access without accounts** | ✅ routes | `POST .../guests/register` web lane + `guest_access` column (`DENIED` default) — external participants can join without platform accounts |
| Invitations with token links | ✅ | invitations CRUD + `revoke`; `meeting_meeting_invitations` carries `token_hash` (UNI), `max_uses`/`used_count`, `expired_at` — **shareable capped/expiring invite links** |
| Meeting notes | ✅ | notes add/list/edit/delete on both lanes; `note_type` default `MANUAL` implies other (auto?) note types |
| **Transcription segments** | ✅ schema+routes | `transcript-segments` CRUD + `/new` (poll-for-new); schema carries `start/end_offset_ms`, `confidence`, `language`, `speaker_*` — **timed, confidence-scored, speaker-attributed transcripts** |
| In-meeting chat | ✅ | `chat/messages` both lanes; `meeting_meetings.chat_channel_id` + `chat_channel_origin` → backed by ezychat channels |
| Physical/hybrid meeting rooms | ✅ | `meeting-rooms` CRUD + `suggest`; schema has geography (`country/province/district/ward_id` → ecommerce geography), `capacity`, `type` default `PHYSICAL` — **the plugin manages real rooms, not just virtual ones** |
| Geography-aware room location pickers | ✅ routes | `meeting-room-locations` countries→provinces→districts/wards cascading endpoints |
| **Virtual backgrounds (in-browser segmentation)** | ✅ | `virtual-backgrounds` CRUD both lanes + image serving; web ships MediaPipe `selfie_segmenter.tflite` + WASM runtime + `livekit-track-processors` JS — **client-side ML background replacement, no server GPU needed** |
| Recurring/series meetings | ✅ schema | `meeting_meetings.parent_id` (MUL) — meetings form hierarchies |
| Rich meeting content | ✅ schema | `content_post_id` on meetings → ezyarticle post-backed rich descriptions |
| Access control model | ✅ schema | `access_type` (`PUBLIC` default) + `passcode_hash` + per-owner `owner_type/owner_id` polymorphic ownership |
| Admin-wide access grant | ✅ routes | `PUT /admins/{username}/allow-access-all-meetings` — superuser-style delegation |
| Scale | measured | 56 admin API routes + 28 web API routes + 3 web page routes; 8 tables, 113 columns |

### What meeting does NOT do / unverified

| Gap | Status |
|---|---|
| Live media session establishment (actual A/V join) | ❓ — requires real LiveKit/Jitsi; never run end-to-end |
| Transcription capture source | ❓ — segments are stored/editable, but what produces them (LiveKit transcription? manual?) is unverified; `transcription_status` defaults `DISABLED` |
| Jitsi end-to-end (vs LiveKit) | ❓ — both providers coded; which is more mature unverified |
| Settings keys content | ❓ `PUT /settings` exists, exact keys unverified |
| Recording (media capture to file) | ❌ no recording endpoints or tables in inventory |

---

## Complete endpoint inventory

All 56 admin API routes (runtime-extracted, deduped) + 28 web API routes + 3 web page routes. Admin mount prefix `/meeting/api/v1/`; web API prefix `/api/v1/meeting/`; web pages at `/account/meetings` and `/meeting/m/`. Static assets (LiveKit client JS, MediaPipe WASM/tflite) also served but not listed as routes below.

### Admin lane — Meetings (23)

| Method+Path | Purpose |
|---|---|
| `GET /meetings` | list/search meetings (pagination envelope verified) |
| `POST /meetings/add` | create meeting |
| `GET /meetings/{meetingId}` | meeting detail |
| `GET /meetings/room-names/{roomName}/check` | room-name availability check |
| `POST /meetings/{meetingId}/join` | join (produces media token) |
| `POST /meetings/{meetingId}/leave` | leave |
| `POST /meetings/{meetingId}/end` | end meeting |
| `PUT /meetings/{meetingId}/lock` | lock/unlock room |
| `GET /meetings/{meetingId}/participants` | participant list |
| `POST .../participants/{participantId}/kick` | remove participant (rejoinable) |
| `POST .../participants/{participantId}/ban` | ban participant (blocked) |
| `POST .../participants/{participantId}/unban` | lift ban |
| `GET /meetings/{meetingId}/invitations` | list invitations |
| `POST .../invitations/{invitationId}/revoke` | revoke invitation |
| `GET /meetings/{meetingId}/chat/messages` | in-meeting chat history (ezychat-backed) |
| `GET /meetings/{meetingId}/notes` · `POST .../notes/add` · `PUT/DELETE .../notes/{noteId}` | meeting notes CRUD |
| `GET /meetings/{meetingId}/transcript-segments` · `POST .../transcript-segments/add` | transcript CRUD |
| `GET .../transcript-segments/new` | poll for new segments (live transcription feed) |
| `DELETE .../transcript-segments/{segmentId}` | delete segment |

### Admin lane — Meeting providers (14)

| Method+Path | Purpose |
|---|---|
| `GET /meeting-providers` · `GET /meeting-providers/{code}` | provider list/detail |
| `PUT /meeting-providers/{code}` · `DELETE /meeting-providers/{code}` | configure/remove provider |
| `PUT .../{code}/activate` · `/deactivate` · `/set-as-default` | provider lifecycle/defaulting |
| `GET .../{code}/jitsi-server-check` | probe Jitsi server reachability |
| `GET/POST .../{code}/jitsi-docker-setup` | guided Jitsi Docker install |
| `GET .../{code}/livekit-rooms` | list rooms on the LiveKit server |
| `POST .../livekit-rooms/{roomName}/end` | force-end a LiveKit room |
| `GET .../livekit-rooms/{roomName}/participants` | LiveKit-side participant list |
| `POST .../participants/{identity}/remove` | remove participant at media-server level |

### Admin lane — LiveKit server process (5) + rooms (6) + locations (3) + misc (5)

| Method+Path | Purpose |
|---|---|
| `GET /meeting/livekit-server` · `POST .../install` `/start` `/stop` `/restart` | embedded LiveKit server process management |
| `GET /meeting-rooms` `/suggest` · `POST /meeting-rooms/add` · `GET/PUT/DELETE /meeting-rooms/{roomId}` | physical/hybrid room CRUD |
| `GET /meeting-room-locations/countries/{countryId}/provinces` · `.../provinces/{provinceId}/districts` · `.../wards` | cascading geography pickers |
| `GET /virtual-backgrounds` · `POST .../add` · `DELETE .../{backgroundId}` | background library admin |
| `PUT /admins/{username}/allow-access-all-meetings` | grant admin access to all meetings |
| `PUT /settings` | plugin settings |

### Web lane — API (28)

Mirror of the lifecycle keyed by `roomName` instead of `meetingId`, plus guest/user-specific surface:

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/meeting/my-meetings` | the user's own meetings |
| `POST /api/v1/meeting/meetings/add` | end-user meeting creation |
| `GET .../meetings/{roomName}` | room detail by name |
| `POST .../{roomName}/join` `/leave` `/end` · `PUT .../{roomName}/lock` | lifecycle |
| `POST .../{roomName}/guests/register` | **guest registration without an account** |
| `GET/POST .../{roomName}/invitations[/add]` · `POST .../invitations/{invitationId}/revoke` | invite management |
| `GET .../{roomName}/participants` · `POST .../participants/{id}/admit` `/kick` `/ban` | moderation incl. **lobby admit** |
| `GET .../{roomName}/chat/messages` | in-meeting chat |
| `GET/POST/PUT/DELETE .../{roomName}/notes[/add|/{noteId}]` | notes |
| `GET/POST/DELETE .../{roomName}/transcript-segments[/add|/new|/{segmentId}]` | transcripts |
| `GET/POST/DELETE /api/v1/meeting/virtual-backgrounds[/add|/{backgroundId}]` · `GET .../{backgroundId}/image` | user background library + image serving |

### Web lane — pages (3)

| Path | Purpose |
|---|---|
| `GET /account/meetings` | user's meeting list page |
| `GET /account/meetings/{roomName}` | meeting detail/manage page |
| `GET /meeting/m/{roomName}` | **the meeting room page itself** (auth-gated; returned 401 unauthenticated in sandbox) |

---

## Entity model — 8 tables, 113 columns, with relationships

Extracted from sandbox `information_schema`:

**Meeting core:**
- **`meeting_meetings`** (26 cols) — PK `id`; `room_name` UNI is the web-facing key (all web lifecycle routes key on it). Polymorphic ownership `owner_type/owner_id`; `parent_id` (MUL) for series; `provider` selects which row of `meeting_provider_settings` serves media; `room_id` (MUL) links to a physical `meeting_rooms` row (optional, 0 = none); `chat_channel_id` + `chat_channel_origin` (`MEETING` default) wire the in-meeting chat into **ezychat channels**; `content_post_id` links an ezyarticle post for rich description. Access triad: `access_type`/`passcode_hash`/`guest_access`; feature toggles `lobby_status`/`transcription_status`/`lock_status`; lifecycle `status` + `started_at`/`ended_at`; `max_participants` (0 = unlimited).
- `meeting_meeting_participants` (11) — `meeting_id` (MUL) + polymorphic `participant_type/participant_id` (indexed); `role` + `status` (drives admit/kick/ban); `joined_at`/`left_at` presence tracking; `display_name` denormalized for guests.
- `meeting_meeting_invitations` (12) — `meeting_id` (MUL); `token_hash` UNI — invites are **opaque-token links**; `max_uses`/`used_count` capping; `expired_at`; polymorphic `inviter_type/inviter_id`.
- `meeting_meeting_notes` (10) — `meeting_id` (MUL) + polymorphic `author_type/author_id`; `note_type` default `MANUAL` (implies auto/system notes); `title`+`content` mediumtext.
- `meeting_meeting_transcript_segments` (12) — `meeting_id` (MUL); `speaker_type/speaker_id/speaker_name` attribution; **`start_offset_ms`/`end_offset_ms` timed segments**; `confidence` decimal(5,4) — machine-transcription-shaped; `language` per segment (multilingual meetings).

**Providers & rooms:**
- `meeting_provider_settings` (11) — `provider_code` UNI; `handling_provider` distinguishes the implementation (`livekit`/`jitsi`); `server_url`+`api_key`+`token_ttl_seconds` (default 21600 = 6h join tokens); `priority` ordering for default selection.
- **`meeting_rooms`** (22) — physical/hybrid room records: `type` default `PHYSICAL`; `slug` UNI; polymorphic owner; **full geography** `country_id` (MUL) / `province_id` / `district_id` / `ward_id` + `detailed_address` (→ ecommerce geography master data); `capacity`; own `provider` override and the same access triad as meetings (`access_type`/`passcode_hash`/`guest_access`/`lobby_status`/`transcription_status`) — rooms carry default policies inherited by meetings held in them.
- `meeting_virtual_backgrounds` (10) — polymorphic `owner_type/owner_id` (per-user or global libraries); `source` + `media_id` (MUL → platform media library); `priority` ordering.

**Relationship style:** platform standard — no FK constraints; logical references by id. The web-lane `roomName` keying means `meeting_meetings.room_name` is the de-facto public identifier while `id` is the admin key. Participants/notes/transcripts/invitations all hang off `meeting_id`. Guests are participants whose `participant_type` presumably references no platform user (exact type string unverified).

## Integration surfaces

- **Admin APIs:** the complete inventory above — automation-complete for meeting scheduling, provider ops, moderation, transcript export.
- **Web APIs + pages:** full end-user meeting lifecycle — this is a **user-facing product**, not just an admin tool (unlike task).
- **Embedded media-server management:** LiveKit install/start/stop/restart + Jitsi Docker setup — the plugin partially **self-provisions its media infrastructure**, unusual for a plugin.
- **Static ML assets:** MediaPipe selfie-segmentation + LiveKit track processors served from the plugin — in-browser virtual backgrounds without server-side GPU.
- **Settings keys:** `PUT /settings` (exact keys unverified — batched into OQ-55).

## Composable behaviors

- **Depends on** ecommerce (geography for rooms), ezychat (in-meeting chat channels — `chat_channel_id`), ezyaccount+ezylogin web-side (user identity, guest-vs-user distinction); rich descriptions via ezyarticle posts (`content_post_id`).
- **Provides** the live-session machinery that other plugins can point at: ezycrm events carry an `online_link` — a meeting room URL is the natural target. The `owner_type/owner_id` polymorphism means any plugin's entities can own meetings.
- **Media is external:** real A/V requires LiveKit or Jitsi infrastructure the plugin orchestrates but does not embed (the install endpoints automate setup on the host, but that host is outside the platform container).

## Known gaps + open questions

- **No end-to-end media session ever verified** — the central caveat. A pilot requires deploying LiveKit (the plugin can install it) or Jitsi and joining a real room.
- Transcription capture source unknown: segments are stored with machine-shaped confidence/timing, but no capture mechanism verified — ❓ OQ-45.
- Guest `participant_type` value and guest identity persistence unverified.
- Provider maturity is **differently deep**, not deep-vs-thin: LiveKit has the fuller SDK surface, while Jitsi includes a substantial Docker-provisioning subsystem across jars (`AdminJitsiDockerManager`, setup controller/validator chain). `RECORDING` exists as an SPI feature flag but is not evidence of an implemented end-to-end recording feature.
- Settings keys content unverified — batched into OQ-55.
- No recording support found (❌ absent — confirm before promising it).

## Evidence log — 2026-11-30

1. Complete route extraction: 56 admin API routes + 28 web API routes + 3 web page routes from live route registrations (deduplicated, listed in full above).
2. Schema extraction: 8 tables, 113 columns total, from sandbox `information_schema` — table/column details above.
3. `GET /meeting/api/v1/meetings?size=2` → 200 pagination envelope.
4. Admin pages `/meeting/meetings`, `/meeting/meeting-rooms`, `/meeting/create-meeting`, `/meeting/meeting-providers`, `/meeting/settings` → 200 authenticated; web `/meeting/m/testroom` → 401 unauthenticated (auth-gated, correct).
5. Dependency closure active: ecommerce+ezychat (admin), ezyaccount+ezychat+ezylogin (web).
6. No LiveKit/Jitsi server connected during verification; no ERROR/WARN in startup or request logs.

[Back to the plugin index](README.md)
