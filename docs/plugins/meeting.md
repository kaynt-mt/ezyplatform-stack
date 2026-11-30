# meeting

Online meetings: rooms, invitations, notes, transcripts — over self-hosted LiveKit or Jitsi.

- **Marketplace version on core 1.6.1:** `0.0.1` — youngest tier; verify before depending. · **Verified:** 2026-11-30 on sandbox (deps ecommerce+ezychat admin-side, ezyaccount+ezychat+ezylogin web-side — all active).
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Meetings management (22 admin routes) | ✅ | `GET /meeting/api/v1/meetings` → 200 pagination envelope |
| **Meeting providers pluggable (13 admin routes)** | ✅ routes | `meeting-providers` family — provider configuration API exists (LiveKit/Jitsi per original scan) |
| Meeting rooms + locations | ✅ routes | `meeting-rooms` (5) + `meeting-room-locations` (3) — physical/hybrid room concepts |
| Virtual backgrounds | ✅ routes | `virtual-backgrounds` — polished meeting UX feature |
| **Full meeting lifecycle on web lane** | ✅ routes | web routes verified registered: `POST /api/v1/meeting/meetings/add`, `/{roomName}/join`, `/leave`, `/end`, `PUT /lock`, invitations `add/list/revoke`, **guest registration** (`/guests/register` — external participants without accounts), notes `add/list`, chat messages, user pages `/account/meetings` |
| Scale | measured | 56 admin API routes, 8 `meeting_*` tables |

## Integration surfaces

- **Admin APIs:** 56 routes under `/meeting/api/v1/` — meetings, providers, rooms, settings.
- **Web APIs:** rich lifecycle surface under `/api/v1/meeting/meetings/` — join/leave/end/lock, invitations, guest registration, notes, in-meeting chat (backed by ezychat dependency).
- **No media server included:** the actual audio/video runs on self-hosted LiveKit or Jitsi — the plugin orchestrates meetings, it does not carry media. Infrastructure cost of the media server is separate.

## Known gaps

- **0.0.1 maturity caveat** — no end-to-end meeting was run (requires a LiveKit/Jitsi deployment). Provider setup endpoints exist but actual media-session establishment is unverified.
- Transcript support claimed in the original scan — not re-verified; transcription presumably depends on the media provider's capabilities.

## Evidence log — 2026-11-30

1. Route families from live logs: meetings 22, meeting-providers 13, meeting-rooms 5, meeting-room-locations 3, virtual-backgrounds 2+.
2. Web route registrations verified for the full lifecycle list above.
3. `GET /meeting/api/v1/meetings?size=2` → 200.
4. 8 tables in information_schema.

[Back to the plugin index](README.md)
