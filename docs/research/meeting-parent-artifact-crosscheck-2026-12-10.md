# Meeting 0.0.1 parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY / DONE_WITH_CONCERNS. Independent lane creation failed with organization quota `out_of_quota`; this is a parent artifact cross-check, not independent verification. Source of truth is exact zip/module/resource inventory plus CFR/javap-level inspection of the three jars.

## Artifact identity

- Download: `https://ezyplatform.com/api/v1/released-projects/meeting/0.1/download`.
- Zip sha256 `bbdffaedbc0150b3344179dc0da39b4540bebfb2aeb1782270618a4d67063884`; archive listing 121 entries / 42,263,470 compressed bytes.
- Admin jar sha256 `5108c7906b1b9b1e6b134230a83305b08540975af970a028e220458c0c9eafea` — 147 classes.
- SDK jar sha256 `b16a4f4119589ce8cf8699560a3af9e20041159335056aea867fd356a0ffd64d` — 186 classes, byte-identical in admin and web copies.
- Web jar sha256 `7ed7d4183522c0159d7ed16166aa36fd3b2ae483bb96492d80405239ee6a0562` — 96 classes.
- `scripts.sql` sha256 `a789b09760aea287e25f7df40dfe531bf09ce46f44a57b6ae589278366474c24`.
- `module.properties` reports version `0.0.1`; admin dependencies `ecommerce,ezychat`; web dependencies `ezyaccount,ezychat,ezylogin`; Java target `1.8`.
- Route inventory is exactly 56 admin API method handlers, 28 web API method handlers, and 3 web page handlers; the older aggregate counts are accurate once admin view routes are separated.
- Runtime schema converges to exactly 8 plugin-owned tables / 113 columns / 0 plugin foreign keys / 6 plugin unique constraints.

## Artifact verdicts

The compact machine-readable matrix is [meeting-parent-artifact-matrix-2026-12-10.json](meeting-parent-artifact-matrix-2026-12-10.json). Important boundaries:

1. Meeting moderation is split across three systems that are not consistently revoked: meeting participant rows, ezychat channel membership, and provider bearer tokens. Artifact proves kick/ban only update the meeting row and optionally call LiveKit participant removal; no ezychat member removal and no token revocation exists.
2. Kick is intentionally non-durable in application admission: `validateParticipantNotBanned` blocks only `BANNED`; a `KICKED` row is neither admitted nor blocked and can be overwritten back to `JOINED` by a later join.
3. The join pipeline saves/replaces the participant as `JOINED` before provider room creation and token generation. Provider failure therefore corrupts admission/capacity state.
4. LiveKit/Jitsi join credentials are bearer HS256 JWTs signed with configured provider secrets. LiveKit grants `roomJoin`, publish/subscribe/data rights, and host-only `roomAdmin`; Jitsi may issue a moderator claim or operate tokenless when no secret is configured. Nothing invalidates a token after kick/ban.
5. Physical meeting-room records carry provider/access/passcode/guest/lobby/transcription fields, but meeting creation copies only `roomId`; these room policies are inventory metadata in the observed product flow.
6. Deleting a room is unconditional after object authorization and leaves `meeting_meetings.room_id` orphaned because the schema has no foreign key.
7. `meeting-rooms/suggest` reads global search-index ids and returns rooms by id without applying the owner/all-meetings scoping used by detail/list/update endpoints. This is an artifact-only cross-admin metadata exposure chain until multi-admin runtime evidence exists.
8. Guest registration creates an activated anonymous platform user before any passcode check. Guests are normal anonymous `ezy_users` with access-token cookies, not a separate meeting-only identity.
9. Positive cryptographic controls are real: passcodes go through the platform password manager and are BCrypt-shaped; invitation tokens are 32 bytes from `SecureRandom`, base64url encoded, stored only as SHA-256 hashes, and max-use increments are conditional SQL updates.
10. Browser templates inspected for notes/chat/transcript/participants/invitations consistently pass user-controlled strings through `ezyweb.escapeHtml` before inserting HTML. This is a positive output-encoding control, not proof every future/custom UI is safe.
11. Transcription is manual REST ingestion: callers supply content, language, duration and confidence. No built-in speech-to-text engine or provider transcription capture exists in the jars.
12. LiveKit host provisioning is a privileged supply-chain boundary. The admin manager downloads a server binary and starts it; no checksum/signature verification was found. Jitsi Docker provisioning generates a manual sudo script containing generated application secrets rather than silently executing it.
13. Max-participant admission is count-then-insert without a database conditional capacity update/lock; concurrent joins can overshoot in theory. This remains artifact-only because no race rehearsal was run.
14. `BREAKOUT` is rejected by both create validators and no public creation path exists; `content_post_id` is never set by the scanned create/management paths. Both are currently dead schema/model surface rather than working features.
15. Virtual custom-background authorization is comparatively strong: guests are denied, media must belong to the same user and be `IMAGE`/`AVATAR`, and reads are owner/shared-scoped. The broader browser/ML privacy behavior remains untested.
16. Chat-channel creation/join errors are swallowed into `chatChannelId=0`; meeting join can succeed while chat is silently degraded.
17. `actorType=ADMIN` alone is not privilege escalation: admin actors are derived only after validating an activated admin access token. A normal user id takes precedence for ordinary user actors.
18. Any authenticated actor can read basic metadata for a random/known `roomName`; description is hidden unless owner/admitted. Random room-name entropy reduces but does not eliminate this metadata-visibility contract.

## Supply-chain / host-control details

- LiveKit download and execution: `AdminLiveKitServerManager` downloads a platform-specific archive/binary, writes config mode `rw-------`, and starts `nohup` through `sh -c` with separately passed arguments. Separate argument passing reduces direct shell injection, but it does not establish artifact provenance.
- LiveKit stop uses the stored pid with a graceful `kill`, a 10-second polling loop, then `kill -9`. This is process control inside the admin host/container.
- Jitsi setup validators constrain domain/folder/ip shapes, but the generated command is intentionally a root/sudo shell script and embeds `JWT_APP_SECRET` plus derived component passwords in `.env`. Treat copy/paste execution and script custody as secrets-bearing host administration.

## Not verified here

No real media server was installed or joined. Token revocation impact, media-level rejoin after ban, LiveKit room lifecycle correctness, Jitsi Docker command success, checksum absence exploitability, max-participant race, provider SSRF implications, virtual-background browser behavior, and cross-admin room-suggest leakage all require isolated runtime or upstream confirmation. See open questions 303-307.
