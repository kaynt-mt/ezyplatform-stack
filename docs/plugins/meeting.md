# meeting

Online meetings — rooms, participants, invitations, guest registration, notes, transcripts, in-meeting chat — orchestrated over **self-hosted LiveKit or Jitsi**, with pluggable providers, physical/hybrid meeting-room management, and browser-side virtual backgrounds.

> **0.0.1 maturity/security caveat — read before depending on this plugin.** Routes, schema, installation, admission APIs and moderation probes are verified on the sandbox, but **no end-to-end live media session has been run**. More importantly, meeting moderation is split-brain across meeting rows, ezychat membership, and media-provider bearer tokens: a banned participant remained able to post directly to the meeting-created ezychat channel, kick is rejoinable, and no media-token revocation exists in the artifact. Treat meeting as a promising 0.0.1 orchestration layer, not a production-grade confidential-meeting boundary.

- **Marketplace version on core 1.6.3:** runtime/artifact deep dive `0.0.1`; latest runtime-verified release `0.0.2` (2026-12-16 — not a moderation fix; see the delta section before upgrading).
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

## Release delta 0.0.2 — joined-meetings admin API + runtime-verified moderation reality (2026-12-16)

`meeting-0.0.2.zip` SHA-256 `1b4771b274d148c57798bb7570b4ef93e703cf2728821dcf7697445b079a9fb5`. Full verification: [../research/meeting-0.0.2-deep-verification-2026-12-16.md](../research/meeting-0.0.2-deep-verification-2026-12-16.md); redacted machine-readable matrix: [../research/meeting-0.0.2-evidence-2026-12-16.json](../research/meeting-0.0.2-evidence-2026-12-16.json). **Runtime-verified on a disposable sandbox.**

Artifact delta: schema SQL byte-identical (no migration); new admin `GET /joined-meetings` endpoint with filter (`joinedAt` range, `meetingStatus`, `joined`), new `AdminJoinedMeetingResponse`, changed controller/service/filter/decorator/converter/validator, `create.html` + messages changes; web plugin classes byte-identical; **admin moderation bytecode is normalized-identical to 0.0.1** — kick/ban/unban/participant list logic unchanged.

Runtime-verified behavior of the new endpoint:

| Probe | Result |
|---|---|
| unauthenticated | 401 `{"token":"invalid"}` |
| no meeting feature | 403 `{"permission":"denied"}` |
| ordinary nonparticipant admin | 200 total 0 — correctly self-scoped (`participantType=ezy_admins`, current admin id) |
| `allowAccessAllMeetings=true` | total unchanged; only `manageable` flips — not a cross-admin data leak |
| invalid `status=BOGUS` | 400 `{"status":"invalid"}` |
| inverted joinedAt range | 400 `{"joinedAtTo":"invalid"}` |
| `limit` 5001/10000 | 400 `{"pageSize":"invalid"}` |
| malformed `nextPageToken=bogus` | **500 `{"error":"java.lang.IllegalArgumentException"}`** — validation gap/minor error-mapping issue |
| banned admin rejoin (admin lane) | 400 `{"participant":"banned"}` — correct |
| banned admin in joined-history | 200, row still present with `participantStatus=BANNED` — `joined` is **historical** (`joinedAt IS NOT NULL`), not "still inside" |

Moderation reality re-confirmed at runtime on 0.0.2 (unchanged from 0.0.1): kick → 204 but rejoinable (200, `JOINED`); banned participant can still post directly to the companion ezychat channel (200 + SSE event); no media-token revocation machinery. One new nuance: web-guest banned rejoin returns **500 empty body** while logs show the correct `BadRequestException` — an error-mapping regression/observability issue, not an access bypass. Post-revocation visibility of mutable meeting metadata through joined-meetings is INFERRED (the query joins the live meeting row) and was not separately runtime-tested.

### 0.0.2 adoption/upgrade rehearsal runbook

**Verdict: not a safe pin candidate for confidential or strongly moderated meetings; not a moderation/security fix.** 0.0.2 is an optional functional increment (joined-history UI) for deployments that already accept the documented 0.0.1 boundary.

1. If your threat model needs kick/ban to actually exclude participants, neither 0.0.1 nor 0.0.2 qualifies — compensating control required at the ezychat layer regardless of version.
2. If upgrading for joined-history: rehearse on a sandbox copy — backup first, upgrade in dependency order, restart, verify `/joined-meetings` scoping with a nonparticipant admin (expect total 0) and a participating admin, then re-run the moderation matrix to confirm your compensating controls still hold.
3. No SQL migration in 0.0.2 — binary rollback is not blocked by migration state; rehearse anyway.
4. Treat malformed-pagination 500s as an observability noise source, not a security boundary.

## Evidence log — 2026-12-16 (0.0.2)

1. Exact 0.0.2 artifact SHA matches the public download; schema byte-identical; moderation bytecode normalized-identical.
2. Joined-meetings validation/scoping matrix above runtime-verified.
3. Kick/ban/rejoin/direct-ezychat-post matrix re-verified at runtime.
4. Fixture meetings/participants/channels/messages/users/admins/role mappings/activity histories cleaned up; mutated settings/provider state restored; disposable volumes retained unper-deletion-approval.

## Release delta 0.0.3/0.0.4 — LiveKit SSL setup + server-side recording (2026-12-17)

`meeting-0.0.3.zip` SHA-256 `cd1b4df0e2cf1909f61cc00b5c01c7d1e61c76259a6bd07b6308796d559e1a74`; `meeting-0.0.4.zip` SHA-256 `c9ace9420ad1e268b4a74a34560257dff250e762862b19c896e3e927f28e6ce0`. Full verification: [../research/meeting-0.0.3-0.0.4-deep-verification-2026-12-17.md](../research/meeting-0.0.3-0.0.4-deep-verification-2026-12-17.md); machine-readable matrix: [../research/meeting-0.0.3-0.0.4-deep-verification-2026-12-17.json](../research/meeting-0.0.3-0.0.4-deep-verification-2026-12-17.json). **Runtime-verified on a disposable sandbox with real Chrome + LiveKit.**

Artifact delta: 0.0.3 adds LiveKit SSL setup (nginx config writer/reloader, certbot invocation) + `alter_to_add_meeting_updated_at_index.sql`; 0.0.4 adds server-side recording — `create_meeting_recordings.sql`, `alter_to_add_meeting_recording_mode.sql`, recorder/recording templates, and `chrome/install.sh`. **New hard dependency: `ezysupport` must be installed AND activated before upgrade** — without it, meeting beans fail on missing `AdminSslCertificateModel`. Recording management/playback are admin APIs; no new public web controller.

Runtime-verified recording pipeline (MANUAL mode): hidden recorder joins LiveKit with `canPublish=false/hidden=true/recorder=true` grants, uploads chunks, finalizes a protected MP4 core media; playback byte-identical after restart. Authorization matrix:

| actor | read/playback | start/stop | delete |
|---|---|---|---|
| anonymous / no feature | 401/403 | 401/403 | 401/403 |
| ordinary joined member / nonparticipant | 404 (not found) | 404 | 404 |
| owner host | 200 | 200 | 204 |
| superadmin not joined as host | 200 | **403 `participant/notHost`** | — |
| `allowAccessAllMeetings=true` | 200 cross-admin | **403 `participant/notHost`** | **204 destructive cross-admin delete** |

Security concerns that make this NOT a routine upgrade:

- `chrome/install.sh` runs as root/passwordless sudo, installs floating `google-chrome-stable_current` system-wide with **no version/hash pin**; in the stock container the headless recorder Chrome runs as **root with `--no-sandbox`** — a major browser attack surface attached to meeting media infrastructure.
- Recorder tokens leak **plaintext into admin access logs** via the query string, and tokens are not one-shot (state endpoint still answers 200 after recording DELETED, though mutations close).
- `allowAccessAllMeetings` permits **destructive deletion of other owners' recordings**; delete is truly destructive (media row + file removed, no soft retention).
- Built-in LiveKit GitHub installer shows no checksum verification and hit unauthenticated GitHub API 403 rate-limit in sandbox; generated `livekit.yaml` is `0600` but holds plaintext API secret.
- LiveKit SSL setup (0.0.3) writes/reloads host nginx and can invoke certbot behind `settings_management` — artifact-only, not runtime-tested.
- Moderation split-brain: **INFERRED unchanged** (kick/ban/rejoin/direct-chat bytecode identical 0.0.2→0.0.4).
- Real publisher audio/video composition UNVERIFIED (no independent publisher in test room); AUTO recording mode UNVERIFIED; Jitsi recording unsupported (no Jitsi recorder template).

### 0.0.2 → 0.0.4 upgrade rehearsal runbook

**Verdict: adopt only if server-side recording is actually required; otherwise keep recording disabled and do not install Chrome.** Functional but supply-chain/host-mutation heavy.

1. Backup database + media/upload volume + Ezy home. Decide Chrome/LiveKit strategy BEFORE upgrading: prefer controlled version-pinned Chrome and separately deployed version-pinned LiveKit over built-in installers.
2. Install/activate `ezysupport` first; restart; verify healthy startup. Then upgrade meeting, run official update, restart.
3. Verify migration rows in order: `create_meeting_recordings.sql` → `alter_to_add_meeting_recording_mode.sql` → `alter_to_add_meeting_updated_at_index.sql`, then schema/startup logs before enabling recording.
4. Start with `recordingMaxConcurrent=1`; size disk for chunk staging separately from final MP4 storage (`applications/meeting-recorder/*` vs `upload/meeting-recordings/`).
5. If using the built-in Chrome installer, accept: root/passwordless sudo, system-wide mutation, floating artifact. Never use it blindly on production — prefer image/config management with a pinned, signature-verified browser running non-root (avoids `--no-sandbox`).
6. Treat admin/access logs as sensitive (plaintext recorder tokens); restrict/rotate; consider proxy-level redaction of `token=` query params.
7. Grant `allowAccessAllMeetings` only to trusted operators (cross-admin destructive delete). Operators who start/stop recordings must be joined as HOST — even superadmin gets `participant/notHost` otherwise.
8. Test LiveKit SSL setup on staging with real DNS/certbot; backup nginx config first; restrict `settings_management`.
9. Rollback: prefer restore-from-backup. Jar-only rollback is likely tolerated (additive columns/table, no down-migration) but not runtime-tested. Never drop the new columns/table casually — filename-keyed migration history will not rerun scripts on re-upgrade. Disable recording and stop active recordings before any downgrade.

## Evidence log — 2026-12-17 (0.0.3/0.0.4)

1. Exact artifact SHAs match public downloads; class-level diffs inventoried per lane.
2. End-to-end MANUAL recording verified with real Chrome 159 + LiveKit v1.14.1 in disposable sandbox: join → chunks → stop → COMPLETED MP4 59,078 bytes → byte-identical playback after restart.
3. Authorization matrix, settings validation matrix, restart persistence, failure modes (Chrome absent / LiveKit unreachable), destructive delete all runtime-verified.
4. Fixture cleanup completed in disposable sandbox; Chrome residue confined to the disposable container; no production/marketplace writes.

## Release delta 0.0.6 — browser recording + drawing overlay; NOT a security-fix release (2026-12-17)

`meeting-0.0.6.zip` SHA-256 `99193cbd36f5cc366f0844836dd0f7d63e5e245527b102fb2db31a68dca8d8ad` (14,023,297 bytes; 0.0.5 does not exist on the release endpoint). Full verification: [../research/meeting-0.0.6-deep-verification-2026-12-17.md](../research/meeting-0.0.6-deep-verification-2026-12-17.md); machine-readable matrix: [../research/meeting-0.0.6-deep-verification-2026-12-17.json](../research/meeting-0.0.6-deep-verification-2026-12-17.json). **Runtime-verified on a disposable sandbox, both recorder modes end-to-end.**

0.0.6 adds browser-based recording (host's own browser records, no server Chrome needed for MANUAL), drawing-overlay compositing on screen-shares, and fullscreen templates. **No new SQL migration** — schema unchanged from 0.0.4. Both browser recording (95,300-byte MP4) and server-Chrome recording (70,191-byte MP4, byte-identical after restart) verified end-to-end.

**All seven defects documented in 0.0.4 remain unfixed** (artifact or runtime-verified per item): unpinned root/system-wide `chrome/install.sh` (byte-identical), plaintext recorder tokens in admin access logs, non-one-shot tokens surviving recording deletion, `allowAccessAllMeetings` destructive cross-admin delete, LiveKit GitHub installer without checksum, moderation split-brain (bytecode identical), `error_message` varchar(500) vs 2000-char validator mismatch.

**Two NEW operational traps:**

1. **Behavioral default flip:** if `meeting_default_recorder_code` was never explicitly set, the fallback default changes `chrome` (0.0.4) → `browser` (0.0.6). Production keeping server-side recording MUST set the setting explicitly before/at upgrade.
2. **Backup exclusion:** 0.0.6 auto-adds `/applications/meeting-recorder/` and `/upload/meeting-recordings/` to platform data-backup exclusions — **final meeting recordings are no longer in platform data backups**; they need an independent backup path or a consciously documented exclusion.

Smaller notes: server Chrome gains hardening flags in 0.0.6 but still runs `--no-sandbox` when root; browser recordings don't count against server max-concurrent; AUTO mode still uses the server recorder; LiveKit-unreachable failures surface as misleading `no recorded data` rather than the connection cause.

### 0.0.4 → 0.0.6 upgrade rehearsal runbook

**Verdict: feature release, not a security fix — the 0.0.4 supply-chain/authorization posture is inherited unchanged. Upgrade only with deliberate recorder-mode and backup decisions.**

1. Backup database + independent file copy of `upload/meeting-recordings/` (platform backup no longer covers it). Drain active recordings first (no rows in PENDING/STARTING/RECORDING/STOPPING/PROCESSING).
2. Decide recorder mode explicitly: set `meeting_default_recorder_code=chrome` to keep 0.0.4 behavior, or accept browser mode constraints (host desktop browser must stay open; AUTO still needs server Chrome).
3. Upgrade via official signed module-update flow; restart; verify admin+web both `0.0.6` and **no new migration rows** (any appearing = stop and compare against artifact SQL inventory).
4. Chrome/LiveKit supply-chain guidance unchanged from 0.0.4: controlled pinned versions, non-root, no stock install.sh on production.
5. Adjust backup policy: either independent backup of recordings or documented exclusion; note `meeting_data_backup_additional_exclusions_added=true` persists.
6. RBAC/token guidance unchanged: no `allowAccessAllMeetings` for ordinary operators, treat logs as sensitive, prefer endpoint-level read-vs-delete separation.
7. Rollback is schema-simple (no 0.0.6 migration) but: drain/delete browser recordings first (0.0.4 has no browser recorder implementation), snapshot backup-exclusion settings, and note log tokens already written are not remediated by rollback.

## Evidence log — 2026-12-17 (0.0.6)

1. Exact artifact SHA verified; upgrade 0.0.4→0.0.6 official flow verified; no new migrations.
2. Browser + server-Chrome recordings both COMPLETED end-to-end with byte-verified playback; restart persistence verified.
3. All 7 tracked defects re-verified unfixed (artifact or runtime per item); recorder-mode default flip and backup exclusion runtime-verified.
4. Fixtures cleaned in disposable sandbox; evidence bundle redacted of tokens.

[Back to the plugin index](README.md)
