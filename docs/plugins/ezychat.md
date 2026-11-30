# ezychat

Channels, messages, profiles — team/community chat with E2EE support, polls, reminders, and a socket lane.

- **Marketplace version on core 1.6.1:** `0.3.9` (admin+web+socket-plugin+socket-app) · **Verified:** 2026-11-30 on sandbox.
- **Method:** dev-first. Note: the socket lane is not started by the compose service — realtime behavior unverified.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Channels full lifecycle | ✅ routes | web-lane verified: create/list, activate/archive, lock/unlock, password-protected channels (`find-by-password`, `PUT /password`), spam marking, display-name, per-channel chat-bot toggle |
| Rich messaging | ✅ routes | messages list + `/around` context loading, pin/unpin/pinned-list, per-message statuses (read receipts), **message streaming** (`POST /message/stream`) |
| **Outbound webhook ingress** | ✅ route registered | `POST /ezychat/api/v1/webhooks/{id}/{token}/messages` — external systems post into channels with per-webhook tokens; `channel-webhooks.sql` migration confirms the webhook registry table. **No code needed to pipe external events into chat** |
| **E2EE** | ✅ routes + migration | `e2ee-files add/get` routes + `e2ee.sql` migration — end-to-end-encrypted channel support exists (key management depth unverified) |
| Polls, reminders, reactions, message-resources | ✅ migrations | `chat-poll.sql`, `chat-reminder.sql`, `chat-message-reaction.sql`, `chat-message-resources.sql` |
| Online presence | ✅ migration | `online-history.sql` |
| Scale | measured | 26 `ezychat_*` tables, 70 admin API routes, 25+ migration scripts — mature plugin |
| Chat-bot seeding | ✅ indirect | the `chat-bot` user appears in ezycrm customers — chat provisions a bot identity other plugins can use |

## Integration surfaces

- **Admin APIs:** 70 routes under `/ezychat/api/v1/` — full administrative control.
- **Web APIs:** channel+message surface (above) for user-facing clients — SPA/mobile-ready (user-auth).
- **Webhook ingress:** token-per-webhook message injection — the simplest cross-system notification channel in the ecosystem.
- **Socket plugin+app:** realtime delivery (unverified — socket service not running in this compose setup).

## Known gaps

- Socket lane realtime behavior entirely unverified (infrastructure limitation of the dev compose).
- Webhook management APIs (create/revoke webhooks) — presumably in the admin surface, not individually confirmed.
- E2EE key-exchange model unverified.

## Evidence log — 2026-11-30

1. Web route registrations verified from live web-server.log (all routes above).
2. Webhook ingress route confirmed present: `POST /ezychat/api/v1/webhooks/{id}/{token}/messages`.
3. 26 tables + migration inventory from information_schema and ezy_run_script_histories.
4. `GET /ezychat/api/v1/channels` admin probe → 200 pagination envelope.

[Back to the plugin index](README.md)
