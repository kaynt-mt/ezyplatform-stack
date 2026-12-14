# Meeting deep dive — 2026-12-10

Status: DONE_WITH_CONCERNS. Evidence is parent artifact inspection plus disposable-sandbox runtime probes. Both independent lane sessions could not be created because the organization quota returned `out_of_quota`; therefore **no independent lane evidence exists** for this pass. Decisive claims below were parent spot-checked against bytecode, SQL templates, live responses, database rows, and exact sandbox cleanup state.

Cross-check artifacts: [parent artifact report](meeting-parent-artifact-crosscheck-2026-12-10.md) / [artifact matrix](meeting-parent-artifact-matrix-2026-12-10.json) and [runtime report](meeting-0.0.1-runtime-crosscheck-2026-12-10.md) / [runtime matrix](meeting-0.0.1-runtime-matrix-2026-12-10.json).

## Exact artifact and inventory

- Download: `https://ezyplatform.com/api/v1/released-projects/meeting/0.1/download`.
- Zip sha256 `bbdffaedbc0150b3344179dc0da39b4540bebfb2aeb1782270618a4d67063884`; archive listing 121 entries / 42,263,470 compressed bytes.
- Admin jar sha256 `5108c7906b1b9b1e6b134230a83305b08540975af970a028e220458c0c9eafea` — 147 classes.
- SDK jar sha256 `b16a4f4119589ce8cf8699560a3af9e20041159335056aea867fd356a0ffd64d` — 186 classes, byte-identical in admin and web copies.
- Web jar sha256 `7ed7d4183522c0159d7ed16166aa36fd3b2ae483bb96492d80405239ee6a0562` — 96 classes.
- `scripts.sql` sha256 `a789b09760aea287e25f7df40dfe531bf09ce46f44a57b6ae589278366474c24`.
- Module metadata says version `0.0.1`; admin dependencies `ecommerce,ezychat`; web dependencies `ezyaccount,ezychat,ezylogin`; Java target `1.8`.
- Exact surface: 56 admin API method handlers, 28 web API method handlers, 3 web page handlers. Runtime schema: exactly 8 plugin-owned tables / 113 columns / 0 foreign keys / 6 unique constraints.

## Runtime-confirmed decisive findings

1. **Meeting moderation does not revoke the companion ezychat channel.** A banned participant remained an `ADDED` member of the meeting-created private ezychat channel and successfully posted through direct `POST /ezychat/api/v1/channels/{id}/message/stream`; the response was a server-sent `event: message` and a `banned-canary` message row persisted. Kick/ban therefore cannot be treated as a complete access-control boundary for meeting collaboration data.
2. **Kick is not durable even inside meeting admission.** Runtime sequence: kick returned 204, the same participant immediately rejoined with 200, and the participant row became JOINED again. Ban is the durable application-level state: ban returned 204 and rejoin then failed 400 `participant banned`.
3. **Provider failure can corrupt admission state.** With LiveKit deliberately pointed at dead loopback, join returned 500 `LiveKitRoomServiceException` but the participant row had already been persisted JOINED. Artifact ordering confirms why: `saveParticipant(...JOINED)` happens before external provider room creation/token generation. This affects capacity, admission and moderation state.
4. **Guests are real anonymous platform users created before passcode validation.** Registering a guest for a PASSCODE meeting returned 204, created an activated anonymous user and set access-token cookies without requiring the passcode. The passcode is enforced only when joining. Repeating registration with a real guest cookie was a 204 no-op; an admin Bearer token is not a user context and must not be used to interpret that probe.
5. **Passcode and invitation controls are otherwise strong.** Passcodes are stored as 60-character BCrypt-shaped hashes; wrong/blank passcodes are 400 while correct passcode joins. Invitation tokens are random 32-byte base64url values stored only as SHA-256 hashes; `maxUses=1` admitted the first guest, rejected the second as `invitationToken invalid`, rejected expiry, and the artifact update query increments use count conditionally/atomically.
6. **Sparse settings PUT is destructive.** `PUT {}` returned 204 and reset `meeting_allow_administrators_to_create_online_meetings`, `meeting_allow_users_to_create_online_meetings`, and `meeting_allow_guests_to_join_meetings` to false. The implementation uses primitive booleans, not patch semantics.
7. **Admin and web create capabilities are asymmetric.** Admin-created meetings can set `transcriptionEnabled:true` but cannot set `allowGuests`; web-created meetings can set `allowGuests:true` but cannot enable transcription. Runtime database rows confirmed the exact defaults.
8. **Transcription is manual participant-controlled ingestion, not machine transcription.** Disabled meetings reject transcript writes with 400 `transcription disabled`; enabled meetings accept arbitrary caller-supplied content/confidence/timing. No built-in STT/provider capture exists in the jars.
9. **Notes/transcripts/chat content are raw at rest but escaped in inspected stock browser templates.** Active HTML fixture strings roundtrip raw through APIs. Stock templates interpolate note/chat/transcript/user display strings through `ezyweb.escapeHtml` before insertion. Treat downstream/custom consumers as unsafe unless they preserve this encoding.
10. **Note object authorization is mostly strict.** Unjoined actors receive 404; joined non-authors can list; cross-author update/delete returns 403 `note notAuthor`; owner update succeeds. Leaving or ending a meeting removes non-owner access because only JOINED participants pass protected-content access.
11. **Any authenticated actor can read basic meeting metadata by roomName.** A non-participant received 200 for an invite-only fixture with room/title/provider/access/maxParticipants/status, while description was null. This is limited by room-name entropy but is not an unguessable-object authorization model.
12. **Physical-room policies are not inherited.** A room configured with PASSCODE/passcode/guest/lobby/transcription produced a meeting with `room_id` set but PUBLIC access, no passcode, guest DENIED, lobby DISABLED and transcription DISABLED. Room policy fields are currently inventory metadata in the observed flow.
13. **Deleting a physical room leaves an orphan reference.** Deleting the fixture room returned 204; the room row was gone while the meeting still had `room_id=1` because there are no foreign keys and no reference validation.
14. **Positive validation/authentication controls exist.** Anonymous create/join returns 401; malformed title/access/type/max-participant/passcode inputs return 400; direct BREAKOUT creation is rejected; provider secrets are PASSWORD settings, not plaintext echoes; detail responses expose only `apiSecretSaved`.
15. **Provider secret custody is positive but incomplete.** A dummy LiveKit secret was stored as a PASSWORD row of length 88 and did not equal plaintext. Artifact inference says blank `apiSecret` on update preserves the existing secret and there is no obvious non-delete API path to clear it; treat rotation/clearing as an operations gap until rehearsed.

## Artifact-confirmed boundaries not fully runtime-proven

- **Bearer-token revocation gap:** LiveKit/Jitsi tokens are HS256 bearer JWTs with expiry, default TTL 21,600 seconds (6 hours). LiveKit host status grants `roomAdmin`; non-viewer roles can publish audio/video/data. Kick/ban updates meeting state and optionally removes a currently connected LiveKit participant, but nothing revokes or rotates already-issued tokens. Whether a banned participant can directly rejoin the real media server with an unexpired token requires a real media-server fixture.
- **LiveKit host provisioning is supply-chain-sensitive.** The admin manager downloads and runs a server binary without an observed checksum/signature verification step. Arguments are passed separately into `sh -c`, reducing direct shell-injection risk, but provenance and host execution remain privileged boundaries.
- **Jitsi Docker setup is a secrets-bearing manual sudo script.** The plugin generates strict-shaped install instructions and does not auto-execute them, but the generated script embeds `JWT_APP_SECRET` and derived passwords in `.env`. Treat script custody/copy-paste as privileged host administration.
- **Capacity enforcement is not atomic.** Max-participant checks are count-then-insert without a conditional SQL capacity mutation or lock; concurrent joins can theoretically overshoot. No race rehearsal was run.
- **Room suggest bypasses ownership scoping in bytecode.** Unlike list/detail/update routes, `/meeting-rooms/suggest` reads global data-index matches and returns rooms by id without owner filtering. This is an artifact-only cross-admin metadata exposure chain because the sandbox has only one admin fixture.
- **Chat integration fails open operationally.** Exceptions while creating/joining the meeting ezychat channel are swallowed into `chatChannelId=0`, so media admission can succeed while chat is silently absent/degraded.
- **Jitsi tokenless mode is configuration-dependent.** With blank secret, joinInfo has `token:null` and the join URL itself is the only room capability. With secret configured, Jitsi JWT carries user name/email/avatar and a host-only moderator claim.
- **PII leaves the platform by design when joining providers.** Jitsi token context can carry display name/email/avatar; LiveKit token carries identity/display name/avatar-shaped metadata. This is necessary for the provider UX but means external media infrastructure receives participant identity metadata.
- **Breakout and rich-content linkage are dead surface in 0.0.1.** `BREAKOUT` is rejected in both create validators and no public creation path exists; `content_post_id` is present in schema/response but never set by scanned create/management flows.
- **Virtual custom backgrounds have strong object checks.** Guests are denied; custom media must belong to the same non-guest USER actor and be IMAGE/AVATAR; reads are owner/shared scoped. Browser/ML privacy behavior remains untested.
- **Admin actor typing is not trivially forgeable.** `actorType=ADMIN` does not itself confer admin identity; the service still resolves an activated admin access token. Normal authenticated users are preferred when a user id exists.

## Corrected older assumptions

- Guests are **not** a separate meeting-only participant type. They are anonymous platform `ezy_users` whose ids appear as `participant_type=ezy_users`; the distinction is account creation path/profile, not a separate authorization principal.
- `meeting_rooms` policy fields must not be described as inherited defaults. Runtime refutes inheritance for provider/access/passcode/guest/lobby/transcription in the observed creation flow.
- Kick and ban are not interchangeable. Kick is a momentary removal/rejoinable state; ban is the only durable meeting-admission block. Neither removes ezychat membership, and neither is proven to revoke already-issued media tokens.
- Transcription is not a working provider-side capture pipeline. It is a validated storage/polling API for externally supplied transcript segments.
- The schema columns `parent_id`/`content_post_id` are not evidence of working series/breakout or CMS-backed meeting content in 0.0.1.

## Operational verdict

Meeting 0.0.1 is a broad and unusually ambitious orchestration plugin, but it is **not safe to treat as a production-grade confidential-meeting boundary yet**. The strongest positive controls are passcode hashing, invitation token hashing/atomic use limits, strict note author checks, virtual-background ownership checks, provider-secret masking, and output encoding in stock templates. The decisive risks are split-brain moderation across meeting/ezychat/provider layers, JOINED-state corruption on provider failure, anonymous-user creation before passcode admission, destructive sparse settings updates, non-inherited physical-room policy expectations, and privileged LiveKit/Jitsi host provisioning.

## Cleanup and limits

All fixture meetings, participants, invitations, notes, transcript segments, anonymous users/tokens/roles, meeting-created ezychat channels/members/messages, dummy provider settings/secrets and meeting boolean settings created for probes were removed. No real LiveKit/Jitsi server was installed or joined; no provider media path, token revocation, real host provisioning, max-participant race, cross-admin room-suggest leak, browser virtual-background behavior, or upgrade-from-older-version path was proven.
