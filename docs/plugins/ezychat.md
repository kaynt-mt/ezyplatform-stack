# ezychat

Channels, messages, profiles — team/community/support chat with **MLS-shaped end-to-end encryption**, polls, reminders, reactions, threading, per-user channel controls, webhook ingress, presence analytics, and a socket lane.

- **Marketplace version on core 1.6.1:** `0.3.9` (admin+web+socket-plugin+socket-app) · **Verified:** 2026-11-30 on sandbox.
- **Method:** dev-first; complete endpoint extraction from runtime registrations; entity model from sandbox `information_schema`. Socket lane not started in dev compose — realtime delivery remains the one unverifiable area.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Channels full lifecycle | ✅ | create/list/delete, activate/archive, lock/unlock, mute/unmute, spam/unspam, password protection, display-name, per-channel chat-bot toggle — all route-verified |
| Channel types/format model | ✅ schema | `ezychat_channels`: `channel_type, visibility, conversation_type, channel_format`, hierarchy `parent_id`, `chat_profile_id` scoping, `description_post_id` (CMS-backed descriptions) |
| **Members with roles** | ✅ | `channel_members` carries `member_type/member_id` (polymorphic — users, admins, or external identities) + `role_id/role_type/role_name` + read-state (`read_message_count, last_read_time`). Member-user linking APIs: `create-user`, `link-user`, `unlink-user` — **guest members can materialize into platform users** |
| Rich messaging | ✅ | threading (`thread_id, parent_id, replied_message_id`), edit `PUT /messages/{messageId}`, delete, delete-for-me, **revoke** (unsend), pin/unpin/pinned-list, `/around` context loading, per-message read statuses, `POST /message/stream` streaming |
| Message reactions | ✅ | add/remove reactions with `reaction_type` + `quantity` (multi-react) |
| **Polls** | ✅ schema | full poll model: options, votes (`voter_type/voter_id`), `answer_type`, `voter_visibility`, `add_option_permission`, close scheduling |
| **Reminders** | ✅ schema | per-channel reminders with `repeat_type`, `remind_at/next_remind_at`, `fired_count`, permission controls |
| Channel notes | ✅ | notes CRUD per channel (`GET/POST /notes[/add]`, `PUT/DELETE /notes/{noteId}`) |
| **E2EE — MLS protocol shape** | ✅ schema | **8 dedicated tables implementing an MLS-style protocol**: `e2ee_identities` (identity keys), `e2ee_devices` (per-device signature keys + certificates), `e2ee_key_packages` (prekey-style key packages), `e2ee_channel_groups` (per-channel `cipher_suite` + `current_epoch` + group info), `e2ee_commits` (epoch commits with added/removed devices), `e2ee_welcomes` (member-join welcome messages), `e2ee_epoch_key_backups` + `e2ee_key_backups` (key recovery with `kdf` params + `encrypted_private_key`). This is a serious E2EE implementation (Messaging Layer Security primitives: epochs, commits, welcomes), not a toy |
| E2EE files | ✅ | encrypted file sharing: `POST /e2ee-files/add`, `GET /e2ee-files/{fileId}` |
| **Webhook ingress — full management surface** | ✅ | channel webhooks CRUD: `GET/POST /channels/{id}/webhooks`, `PUT/DELETE .../{webhookId}`, `POST .../token` (rotate), plus cross-channel management `/management/channel-webhooks`. Token-authenticated injection: `POST /webhooks/{id}/{token}/messages`. Storage is `token_hash` — **hashed at rest, correct practice** |
| Chat profiles (embeddable support widget) | ✅ | `chat_profiles` (29 cols): `embed_key`, launcher customization (button style/position/size/color, launcher image+effects), `web_url`, `allowed-origins` CRUD — **embeddable customer-support chat widget** with origin whitelisting |
| Support channels | ✅ | `POST /support/channels/add` `/add-new` — dedicated support-conversation creation; per-user `support-messages` retrieval; `PUT /channels/{id}/supporters/me` — supporter role self-service |
| Per-user channel settings | ✅ schema | `user_channel_settings` (20 cols): spam/muted/hidden/blocked flags, **personal channel locking** (`lock_password_hash` + `unlock_token`), `show_seen_status` privacy toggle, per-user custom settings key-value |
| **Presence analytics** | ✅ | `online-histories` event log + `online-daily-statistics` (`online_seconds`, `session_count` per user per day) + query endpoints — built-in presence reporting |
| Scale | measured | 79 API routes total, 27 tables, 25+ migrations — one of the most mature plugins |

### What ezychat does NOT do / gaps

| Gap | Status |
|---|---|
| Socket realtime delivery | ❓ socket lane never started in dev compose — message-push mechanics, presence broadcast, E2EE handshake transport all unverified end-to-end (structural evidence only) |
| E2EE key-ceremony client implementation | ❓ server-side tables verified; client-side protocol execution (who computes what) unverifiable without socket+client |
| Voice/video | ❌ absent — that's `meeting` |

---

## Complete endpoint inventory

79 routes total (admin+web share the `/ezychat/api/v1/` surface; the lanes differ by auth context). Grouped:

### Channels core (51)

| Cluster | Routes |
|---|---|
| Lifecycle | `POST /channels` · `GET /channels` · `DELETE /channels/{id}` · `PUT .../activate` `/archive` `/lock` `/unlock` (POST) `/mute` `/unmute` `/spam` `/unspam` `/display-name` `/password` `/chat-bot` |
| Discovery | `POST /channels/find-by-password` · `GET /channels/last-message` · `PUT /channels/{id}/read` |
| Members | `GET/POST /channels/{id}/members` · `DELETE .../members/{memberId}` · `GET .../members/{memberType}/{memberId}` · `POST .../create-user` `/link-user` · `DELETE .../unlink-user` |
| Messages | `GET /channels/{id}/messages` `/pinned` · `POST .../message/stream` · `PUT/DELETE .../messages/{messageId}` · `GET .../around` `/statuses` · `DELETE .../for-me` · `PUT .../pin` `/unpin` `/revoke` |
| Reactions | `POST .../reactions/add` · `DELETE .../reactions` `/{reactionType}` |
| Notes | `GET/POST /channels/{id}/notes` `[/add]` · `PUT/DELETE .../notes/{noteId}` |
| Webhooks | `GET/POST /channels/{id}/webhooks` · `PUT/DELETE .../webhooks/{webhookId}` · `POST .../webhooks/{webhookId}/token` |
| E2EE files | `POST /channels/{id}/e2ee-files/add` · `GET .../e2ee-files/{fileId}` |
| Support | `GET /channels/{channelId}/users/{userId}/support-messages` · `PUT /channels/{id}/supporters/me` |
| Resources | `GET /channels/{id}/resources` |

### Profiles, management, presence (28)

| Cluster | Routes |
|---|---|
| Chat profiles | `POST /chat-profiles/add` · `GET /chat-profiles` `/joined` `/suggest` · `PUT/DELETE .../{id}` · `GET/POST/DELETE .../{id}/allowed-origins` `[/add]` — embeddable widget management |
| Profile members | `POST /chat-profile-members/add` · `GET/PUT/DELETE ...` — staffing |
| Cross-channel management | `GET /management/channels` · `PUT .../channels/{id}/display-name` · `GET/DELETE /management/channel-webhooks` |
| Support channels | `POST /support/channels/add` `/add-new` |
| Identity | `GET /chat/me` `/admins` |
| Presence | `GET /online-histories` `/online-daily-statistics` |
| Settings | `PUT /settings` `/settings/channel` |
| Injection | `POST /webhooks/{id}/{token}/messages` — token-authenticated external message ingress |

---

## Entity model — 27 tables, with relationships

**Channel core:**
- `ezychat_channels` (22) — the channel: `chat_profile_id` scopes it to an embeddable profile, `parent_id` threads channels, `description_post_id` → ezyarticle.
- `ezychat_channel_members` (11) — polymorphic membership (`member_type/member_id` — the same user-polymorphism pattern as ezycrm groups) + roles + read-cursor.
- `ezychat_channel_webhooks` (10) — per-channel integration endpoints, `token_hash` (never plaintext), `creator_type/id`.
- `ezychat_user_channel_settings` (20) — per-user-per-channel personalization layer.

**Messaging:**
- `ezychat_messages` (23) — `channel_id` parent, threading triple `thread_id/parent_id/replied_message_id`, `template_id` (message templates), `media_id` attachments, `message_type/message_action/content_type` typing.
- `ezychat_message_statuses` — per-receiver read receipts (`receiver_type/receiver_id`, `received_at`).
- `ezychat_message_reactions` — per-reactor rows, typed + quantified.
- `ezychat_message_actions` — action audit (pin/revoke/edits).
- `ezychat_chat_message_resources` — resources attached to messages (resource_type/category/id polymorphic).

**Engagement features:** `ezychat_chat_polls` + `_options` + `_votes` (polls hang off `channel_id`+`message_id` — a poll IS a message); `ezychat_chat_reminders` (channel-scoped, message-linked, repeating).

**Profiles:** `ezychat_chat_profiles` (29) — the embeddable widget configuration; `ezychat_chat_profile_members` — staffing with roles + optional `webhook_id` binding.

**E2EE (MLS-shaped, 8 tables):** identities → devices (per-member key material) → key_packages (prekey distribution) → channel_groups (per-channel epoch state) → commits/welcomes (group evolution) → key backups (recovery). Relationships: `e2ee_devices.member_type/member_id` ↔ channel members polymorphic identity; `e2ee_channel_groups.channel_id` → channels.

**Presence:** `ezychat_online_histories` (event log) + `ezychat_online_daily_statistics` (aggregates) — user-scoped, polymorphic `user_type/user_id`.

## Integration surfaces

- **Admin+web APIs:** full inventory above; lanes share paths, differ in auth context (admin bearer vs user session/token).
- **Webhook ingress:** per-channel token-injected messages — the simplest external-notification channel in the ecosystem; management APIs verified present.
- **Socket:** socket-plugin + socket-app lanes (chat realtime + lucky-wheel-style apps) — unverified in this compose.
- **Settings keys:** `PUT /settings`, `/settings/channel` endpoints exist.

## Composable behaviors

- **ezycrm** customer auto-provisioning consumes chat activity (the chat-bot row — chat is a CRM data source).
- **ezyoa** depends on ezychat — OA conversations surface as chat channels (OA = external identity in the polymorphic member model).
- **meeting** depends on ezychat for in-meeting chat.
- **The polymorphic `member_type/member_id` model is the federation-relevant design**: channels can include members that are not local users — the structural foundation for cross-instance chat.
- **ezychat is the notification-delivery substrate**: webhook ingress + support channels + bot identity make it the natural target for system notifications alongside ezyoa/ezymail.

## Evidence log — 2026-11-30

1. Complete route extraction: 79 routes from live admin+web registrations (full inventory above).
2. Schema extraction: 27 tables, 302 columns from sandbox information_schema — all table details above.
3. E2EE table inventory verified: 8 tables with MLS primitive names (epochs, commits, welcomes, key packages, cipher suites).
4. Webhook management routes verified including token rotation; `token_hash` storage column confirmed.
5. `GET /ezychat/api/v1/channels` admin probe → 200 pagination envelope.

[Back to the plugin index](README.md)
