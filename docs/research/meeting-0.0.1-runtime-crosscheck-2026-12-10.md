# Meeting 0.0.1 runtime cross-check — 2026-12-10

Status: PARENT-ONLY / DONE_WITH_CONCERNS. Independent lane creation failed with organization quota `out_of_quota`; therefore this is not an independent lane report. Runtime evidence came only from the disposable sandbox cockpit, with no real LiveKit/Jitsi media server, no real secrets, and no destructive host commands. Fixture meetings, anonymous users, provider dummy values, chat channels/messages, notes, transcripts, invitations and room rows created for probes were cleaned up afterward.

The compact matrix is [meeting-0.0.1-runtime-matrix-2026-12-10.json](meeting-0.0.1-runtime-matrix-2026-12-10.json).

## Runtime-confirmed positive controls

- Unauthenticated meeting create/join returns `401 {"actor":"unauthorized"}`.
- Admin/web meeting validation rejects empty title, bogus access type, direct `BREAKOUT`, negative or over-1000 `maxParticipants`, short passcode and a 301-character title with 400 responses.
- Passcode creation stores a 60-character BCrypt-shaped hash, not plaintext. Blank passcode is `required`, wrong passcode is `invalid`, correct passcode joins with 200.
- Invitation tokens are returned only once, stored as 64-character hashes, admit the first guest for a `maxUses=1` invite, reject the second use as `{"invitationToken":"invalid"}`, and reject expired invitations.
- Note object authorization is strict in the web meeting API: unjoined actors get 404; joined non-authors can list; cross-author update/delete returns 403 `note notAuthor`; owner update succeeds.
- Provider API secrets are stored as PASSWORD settings and are not echoed back. The database row for a dummy fixture was type `PASSWORD`, length 88, and not equal to the plaintext fixture; the provider detail response exposed `apiSecretSaved:true` and no `apiSecret` value.
- Admin meeting list/detail routes enforce owner-vs-all-access scoping for ordinary meeting managers in bytecode; web room access requires owner or current JOINED participant for protected content.
- The runtime schema exactly matches artifact inventory: 8 plugin-owned tables, 113 columns, no foreign keys, and the six expected unique constraints.

## Runtime-confirmed defects and corrections

1. **Guests are created before passcode admission.** Registering a guest for a PASSCODE meeting returned 204, created an activated anonymous platform user, and set access-token cookies without requiring the passcode. The passcode is enforced only at join. This is an account-creation/abuse surface even though it is not passcode bypass.
2. **Authenticated-user guest registration is a no-op only for real user cookies.** Repeating registration with an actual guest cookie returned 204 and did not create another user. An admin Bearer token is not a user authentication context, so the same endpoint can still create an anonymous user when called with it; do not misread that probe as normal-user behavior.
3. **Kick is not durable meeting access control.** Kick returned 204, but the same participant immediately rejoined with 200 and the row became JOINED again. Ban returned 204 and then rejoin failed 400 `participant banned`.
4. **Ban does not remove ezychat access.** After the meeting participant was banned, the same actor remained an `ADDED` member of the meeting-created private ezychat channel and successfully posted through direct `POST /ezychat/api/v1/channels/{id}/message/stream`; the response was a server-sent `event: message` and the content row persisted. Thus meeting moderation does not revoke the companion chat surface.
5. **Sparse settings PUT is destructive despite 204.** `PUT {}` returned 204 and reset all three creation/guest booleans to false. Values were restored during probes and finally removed/cleaned up.
6. **Create capabilities are asymmetric.** Admin-created meetings can enable transcription but default guest access to DENIED because the admin request has no `allowGuests`; web-created meetings can allow guests but cannot enable transcription because the web request has no `transcriptionEnabled`.
7. **Transcript writes are participant-authored claims.** With transcription disabled, add returned 400 `transcription disabled`. With it enabled, arbitrary fixture text containing active markup was accepted and stored. This is ingestion/storage, not machine-attested transcription.
8. **Notes/transcripts are stored raw.** Active HTML fixture strings roundtrip raw through the API. Inspected stock web templates render those fields through `ezyweb.escapeHtml`, so the stock browser path is output-encoded; custom consumers must not treat stored content as safe markup.
9. **Leaving/ending changes protected-content access.** After leave returned 204, notes access became 404 for a non-owner because only JOINED participants qualify. After owner end, rejoin returned 400 `meeting ended` and notes remained inaccessible.
10. **Physical-room policies are not inherited.** A room configured with PASSCODE/passcode/guest/lobby/transcription policy produced a meeting with `room_id` set but PUBLIC access, no passcode, guest DENIED, lobby DISABLED and transcription DISABLED.
11. **Deleting a physical room leaves an orphan.** Deleting the fixture room returned 204; the room row disappeared while the meeting retained `room_id=1`.
12. **Provider failure corrupts admission state.** With LiveKit deliberately pointed at dead loopback, joining returned 500 `LiveKitRoomServiceException`, yet the participant row was already JOINED. This runtime-confirms the artifact ordering defect.
13. **Credential-less Jitsi orchestration returns joinInfo but does not prove media.** JoinInfo had `token:null` and a direct join URL to the configured dead loopback server. API orchestration is verified; audio/video session establishment is not.
14. **Any authenticated actor can fetch basic meeting metadata by roomName.** An unjoined actor received 200 for an invite-only fixture with title/provider/access/maxParticipants/status, while `description` was null. This is a metadata-visibility contract, not proof of protected-content access.
15. **Room deletion/chat/provider cleanup.** The sandbox cleanup removed all fixture meetings, participants, invitations, notes, transcript segments, anonymous users/tokens/roles, meeting-created ezychat channels/members/messages, dummy provider settings/secrets and meeting boolean settings. No broad pre-existing data was deleted.

## Runtime matrix highlights

- PASSCODE matrix: blank `required`, wrong `invalid`, correct 200.
- Invite matrix: first use 200, second use 400, expired 400.
- Note matrix: unjoined 404, joined read 200, cross-author write 403, owner write 200.
- Moderation matrix: kick-then-rejoin 200; ban-then-rejoin 400; banned direct ezychat post 200.
- Provider matrix: Jitsi tokenless joinInfo success-shaped response; LiveKit dead-server join 500 with JOINED residue.

## Not runtime-proven

No real LiveKit/Jitsi media session was established. Token reuse after kick/ban at the media server, LiveKit host installer behavior, Jitsi Docker setup, checksum/provenance impact, max-participant race overshoot, cross-admin room-suggest leakage, virtual-background browser behavior and SSRF reachability remain unresolved or artifact-only. Do not upgrade them to runtime facts.
