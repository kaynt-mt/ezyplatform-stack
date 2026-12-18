# Meeting 0.0.3/0.0.4 deep verification (Lane C)

**Status: DONE_WITH_CONCERNS**

**Verdict:** `meeting 0.0.4` recording is functional end-to-end in a disposable sandbox when Chrome and a reachable LiveKit server exist: headless Chrome joined LiveKit as a hidden recorder, uploaded chunks, finalized a protected MP4, and the owner could play it back byte-identically after restart. Do **not** treat this as a routine low-risk plugin upgrade: the recording design introduces a root/system-wide unpinned Chrome installer, root/no-sandbox headless Chrome in the stock container, plaintext recorder tokens in admin access logs, cross-admin destructive deletion when `allowAccessAllMeetings` is enabled, and host nginx/certbot mutation in the new LiveKit SSL feature. The pre-existing moderation split-brain is unchanged.

## 1. Artifacts and diffs

Exact artifacts downloaded from the public release API:

| artifact | bytes | SHA-256 |
|---|---:|---|
| `meeting-0.0.3.zip` | 13,810,129 | `cd1b4df0e2cf1909f61cc00b5c01c7d1e61c76259a6bd07b6308796d559e1a74` |
| `meeting-0.0.4.zip` | 13,985,953 | `c9ace9420ad1e268b4a74a34560257dff250e762862b19c896e3e927f28e6ce0` |

For comparison, the earlier `meeting-0.0.2.zip` hash was reverified as `1b4771b274d148c57798bb7570b4ef93e703cf2728821dcf7697445b079a9fb5`.

### 0.0.2 → 0.0.3

Zip-level diff: 8 added, 4 removed, 12 changed, 65 unchanged. Added surface includes:

- `meeting/livekit-ssl/nginx.conf` and `nginx-port.conf`
- `templates/meeting/meeting-provider/livekit/ssl-setup.html`
- `scripts/alter_to_add_meeting_updated_at_index.sql`
- new versioned jars

Class-file inventory:

| jar lane | added | removed | common | byte-changed common |
|---|---:|---:|---:|---:|
| admin | 28 | 6 | 143 | 8 |
| sdk | 0 | 0 | 186 | 4 |
| web | 0 | 0 | 96 | 0 |

Notably, besides LiveKit SSL, the admin jar gained attachment/task-event/search-related classes. I did not deep-dive those because they were outside the coordinator's recording/security focus.

### 0.0.3 → 0.0.4

Zip-level diff: 12 added, 4 removed, 18 changed, 63 unchanged. Added surface includes:

- `resources/meeting/chrome/install.sh`
- `scripts/create_meeting_recordings.sql`
- `scripts/alter_to_add_meeting_recording_mode.sql`
- recorder/recording/recordings templates
- `templates/meeting/meeting-provider/livekit/recorder.html`
- new versioned jars

Class-file inventory:

| jar lane | added | removed | common | byte-changed common |
|---|---:|---:|---:|---:|
| admin | 40 | 0 | 171 | 25 |
| sdk | 30 | 0 | 186 | 18 |
| web | 3 | 0 | 96 | 0 |

The web lane only adds recording pagination converter/repository/service classes; no new public web controller was found. Recording management and playback are admin APIs.

## 2. Dependency and upgrade facts

`module.properties` in 0.0.4 declares:

```properties
dependencies=ecommerce,ezychat,ezysupport
```

This is operationally important. The sandbox was already on meeting 0.0.2 and did **not** have ezysupport active. After the official `update-modules admin-plugin meeting -v` and `run-update`, most meeting beans were skipped because `org.youngmonkeys.ezysupport.admin.model.AdminSslCertificateModel` was missing. Installing ezysupport alone was not enough; activation plus restart was required. After:

```sh
bash cli.sh "install ezysupport"
bash cli.sh "activate admin-plugin ezysupport"
# restart
```

meeting 0.0.4 routes mounted and recording APIs appeared. **VERIFIED.**

## 3. SQL migrations and rollback consequences

Observed post-upgrade migration history rows, in insertion order:

1. `create_meeting_recordings.sql`
2. `alter_to_add_meeting_recording_mode.sql`
3. `alter_to_add_meeting_updated_at_index.sql`

All three were recorded in `ezy_run_script_histories` and the resulting columns/indexes were present. **VERIFIED clean execution** in the disposable sandbox.

Migration contents:

- `create_meeting_recordings.sql` creates `meeting_meeting_recordings` with recording ownership/provider/recorder/token-hash/layout/file/media/duration/start/error/status/timestamp columns and composite indexes. No foreign keys.
- `alter_to_add_meeting_recording_mode.sql` adds `recording_mode varchar(50) NOT NULL DEFAULT 'MANUAL'` to both `meeting_meetings` and `meeting_rooms`.
- `alter_to_add_meeting_updated_at_index.sql` adds `index_updated_at_id (updated_at,id)` to `meeting_meetings`.

Rollback assessment: **INFERRED, not downgrade-runtime-tested.**

- The additions are mostly backward-compatible for 0.0.2-style code: unknown columns/table can remain, and `recording_mode` has a non-null default.
- Rolling back jars without dropping the new columns/table is therefore likely to start, but this was not executed.
- There is no automatic down-migration. Recordings already finalized remain rows in `meeting_meeting_recordings` plus core media references/files unless explicitly deleted.
- If an operator manually drops the new columns/table and later re-upgrades, the filename-keyed migration history means the scripts will not rerun unless the history rows are handled deliberately. Do not casually delete those rows; use a controlled restore/repair procedure.
- `error_message` is `varchar(500)` while recorder failure validation accepts up to 2000 characters. Long upstream/browser errors may truncate or fail depending on SQL mode. **INFERRED defect.**

## 4. Chrome installer and recording pipeline security analysis

### `chrome/install.sh`

Exact behavior: **VERIFIED artifact + sandbox execution.**

- Requires root (`id -u = 0`).
- Uses `apt-get`, `dnf`, or `yum` and installs Google Chrome system-wide.
- Debian path downloads `https://dl.google.com/linux/direct/google-chrome-stable_current_<arch>.deb` using curl/wget, then `apt-get install` the local package plus Noto fonts.
- RPM path directly installs `https://dl.google.com/linux/direct/google-chrome-stable_current_<arch>.rpm`.
- No fixed Chrome version and no SHA-256/pinned digest. Transport is HTTPS, but this is still a floating third-party supply-chain dependency.
- The admin install API is authenticated behind `settings_management`; when the Java process is root it executes `bash -c <script>`, otherwise it tries `/usr/bin/sudo -n bash -c <script>`.

Sandbox runtime result: Chrome `159.0.8154.107` was installed inside the disposable EzyPlatform container. This was intentionally confined to that container. **VERIFIED.**

### Headless Chrome process

Artifact-verified launch flags include:

```text
--headless=new
--no-first-run
--no-default-browser-check
--autoplay-policy=no-user-gesture-required
--mute-audio
--disable-features=WebRtcHideLocalIpsWithMdns
--disable-dev-shm-usage
--window-size=1280,720
--user-data-dir=<ezy-home>/applications/meeting-recorder/profiles/<recordingId>
```

If `user.name` is `root`, it adds `--no-sandbox`. In the stock disposable container the observed process was exactly root + `--no-sandbox`. **VERIFIED.** This is a major browser attack-surface concern because the browser connects to meeting media infrastructure and renders application JavaScript.

### Recorder token model

Artifact + runtime findings:

- Recorder page URL is `<adminUrl>/meeting/recorder/<recordingId>?token=<random>`.
- The page removes the token from browser history with `history.replaceState`.
- However, the initial query string is logged by the admin request logger. Runtime logs showed `parameters: token=<actual-token>`. **VERIFIED leakage into admin logs.**
- Callback endpoints use header `X-Meeting-Recorder-Token`; they are not admin-authenticated browser APIs.
- Token comparison is constant-time against a stored hash. **VERIFIED artifact.**
- Missing/wrong callback token returns `403 {"recorderToken":"invalid"}`. **VERIFIED runtime.**
- Token is not one-shot. After the recording reached `DELETED`, the old token still received `200` from the state endpoint (`{"status":"DELETED", ...}`), although join-info/mutations were rejected as `notRunning`. **VERIFIED runtime.**
- The token therefore should be treated as a sensitive capability that can survive process completion in logs even though its useful mutation window closes.

Recorder callback surface:

```text
GET  /meeting/api/v1/recorder/recordings/{id}/join-info
GET  /meeting/api/v1/recorder/recordings/{id}/state
POST /meeting/api/v1/recorder/recordings/{id}/started
POST /meeting/api/v1/recorder/recordings/{id}/chunks?sequence=N
POST /meeting/api/v1/recorder/recordings/{id}/complete
POST /meeting/api/v1/recorder/recordings/{id}/fail
```

Chunk validation artifact limits: sequence `0..1,000,000`, chunk size `1..67,108,864` bytes.

### LiveKit recorder grant

For LiveKit the recorder joins as a hidden recorder with these grants: **VERIFIED artifact.**

```text
roomJoin=true
canPublish=false
canSubscribe=true
canPublishData=false
hidden=true
recorder=true
```

Jitsi does not have a recorder template in this release; default recorder join-info is unsupported unless a provider overrides it. **INFERRED artifact.**

## 5. LiveKit local server and SSL setup

### Local LiveKit server installer

Artifact findings:

- Built-in GitHub installer queries the LiveKit GitHub releases API, selects a release asset matching `_<os>_<arch>.tar.gz`, downloads and extracts it under `applications/livekit`, then writes `bin/livekit-server`.
- No checksum verification was observed in bytecode. **INFERRED supply-chain weakness.**
- Generated `config/livekit.yaml` is mode `rw-------` but contains the provider API secret in plaintext. This is appropriate for a service config only if host filesystem access is tightly controlled.
- Sandbox built-in GitHub install failed with unauthenticated GitHub API `403` rate-limit. **VERIFIED runtime failure mode.**
- To complete recording verification I manually installed LiveKit `v1.14.1` inside the disposable app folder. Download tarball SHA-256: `29343c0fec9fd0ef87e68fd339eb7aae4b8c9c22217db7b5695bb0290f91eb54`. The plugin-managed start endpoint then generated config and started the binary successfully. **VERIFIED.**

### LiveKit SSL setup (0.0.3)

Artifact-only; not runtime-tested because it mutates host nginx/certbot/DNS state outside the disposable container.

- Authenticated `settings_management` API:
  - `GET/POST /meeting/api/v1/meeting-providers/{code}/livekit-ssl-setup`
  - `GET /meeting/api/v1/meeting-providers/{code}/livekit-ssl-certificates/find`
  - `GET /meeting/api/v1/meeting-providers/{code}/livekit-server-check`
- Default mode appears to be `PORT`, default HTTPS port `7443`.
- Writes nginx config marked `# meeting-livekit-ssl`, reloads nginx, and can remove prior marked config when switching.
- nginx templates proxy WebSocket traffic to `http://127.0.0.1:<livekit-port>` with upgrade headers, long timeouts, and buffering off.
- Port mode uses supplied `fullchain.pem`/`privkey.pem` paths; subdomain/certbot mode may call certbot.
- Validators check domain syntax/DNS, whether domain/port is already used, nginx/certbot presence, certbot contact email, certificate folder validity, and port conflicts.

## 6. Runtime recording verification

### Successful end-to-end recording

After starting a real local LiveKit server and launching a manual recording as the fixture owner/host:

- Chrome process started with the expected headless flags and tokenized recorder URL.
- Browser requested join-info, joined LiveKit, posted `started`, uploaded chunk sequence `0`, polled state every ~2 seconds.
- Owner called stop; browser saw `stopRequested`, uploaded final data, posted complete.
- Final row: recording `3`, status `COMPLETED`, media id `7`, `video/mp4`, 59,078 bytes, duration 20,059 ms.
- Playback returned `200`, content type `video/mp4`, exact byte length 59,078 and SHA-256 `7dca60144c120b226d49699d283e7c323c5d7d91d9c99b2d1010562c9ede8e89`.
- First bytes were a valid MP4 `ftypisom` header.

**VERIFIED end-to-end control/storage/playback pipeline.**

Important limitation: there was no independent publishing participant in the LiveKit room. The recorder implementation composes/captures a canvas, so a valid blank/near-blank MP4 can be produced without verifying real participant audio/video fidelity. Real publisher media composition remains **UNVERIFIED**.

Failure modes observed:

| condition | result |
|---|---|
| Chrome absent | recording `FAILED`, error `incomplete, recorder process exited` |
| Chrome present, LiveKit absent/unreachable | recorder page loaded and called complete with no chunks; recording `FAILED`, error `no recorded data` |

### Recording storage and cleanup

Observed/artifact-verified locations:

- Chrome profiles: `applications/meeting-recorder/profiles/<recordingId>`
- Chrome logs: `applications/meeting-recorder/logs/<recordingId>.log`
- Chunk staging: `applications/meeting-recorder/recordings/<recordingId>`
- Final media: core upload folder `upload/meeting-recordings/<hash-like-name>.mp4`
- Final media is added as non-public/protected core media. The successful file was mode `0644 root:root` inside the container.

After completion/failure cleanup, profile/chunk content was removed; empty `meeting-recorder` directories remained. API deletion removed the final MP4 file. **VERIFIED.**

## 7. Authorization/runtime matrix

`meeting_management` feature gates the recording admin APIs. Exact runtime matrix:

| actor | list/detail/video | start/stop | delete |
|---|---|---|---|
| anonymous | 401 `{"token":"invalid"}` | 401 | 401 |
| admin without `meeting_management` (`seller`) | 403 `{"permission":"denied"}` | 403 | 403 |
| joined member/admin, no `allowAccessAllMeetings` | detail/video/per-meeting list 404; global list 200 but empty | 404 meeting notFound | 404 |
| nonparticipant admin with feature | detail/video/per-meeting list 404; global list 200 but empty | 404 meeting notFound | 404 |
| owner host | 200 detail/list/video | 200 start, 200 stop | 204 |
| superadmin not joined as host | 200 detail/list/video | **403 `{"participant":"notHost"}`** | not specifically probed |
| member/admin with `allowAccessAllMeetings=true` | 200 detail/list/video | **403 `{"participant":"notHost"}`** | **204 destructive delete** |

Key consequences:

1. Ordinary joined members do **not** automatically access recordings merely because they are participants. Unless they own the recording or have `allowAccessAllMeetings`, recording detail/video is 404. **VERIFIED.**
2. `allowAccessAllMeetings` is powerful: it grants cross-admin recording read/playback **and delete**, but not start/stop. **VERIFIED.**
3. Even superadmin cannot start/stop unless joined as a meeting host. **VERIFIED.** This is safe but operationally surprising.
4. Delete is destructive: it marks the recording `DELETED`, permanently removes the core media row/file, and subsequent detail/video return 404. There is no soft object retention like s3-storage. **VERIFIED.**

## 8. Recording settings validation

Runtime settings matrix: **VERIFIED.**

- Valid defaults accepted with 204.
- Invalid values rejected with 400:
  - `recordingMaxConcurrent` outside `1..20`
  - `recordingVideoBitrate` outside `300..10000`
  - `recordingMaxDurationMinutes` above `1440`
  - invalid `recordingLayout`
  - unknown `defaultRecorderCode`
  - relative/non-executable `recorderChromePath`

Recording modes are `DISABLED`, `MANUAL`, `AUTO`; meeting/room creation/edit templates expose them. Manual mode was verified end-to-end. Auto mode creation-on-meeting-start/join was **UNVERIFIED**.

## 9. Restart persistence

After `docker compose restart ezyplatform`:

- recording row remained `COMPLETED`
- recording settings remained stored
- final MP4 file remained present with identical SHA-256
- playback returned the same bytes
- local LiveKit server did not auto-start because fixture `autoStart=false`

**VERIFIED** for recording row/settings/media persistence. Auto-start true behavior remains **UNVERIFIED**.

## 10. Joined-meetings regression

0.0.4 spot regression: **VERIFIED unchanged in basic behavior.**

- anonymous 401
- seller/no feature 403
- owner sees own joined row
- joined member sees own joined row only
- nonparticipant sees empty list
- `recordingMode` now appears in nested meeting response
- no passcode, provider secret, or participant list was observed in the response
- with `allowAccessAllMeetings` inserted, `manageable` became true for the nonowner while query scope still showed only that admin's own participant row

This is consistent with the coordinator's artifact hint: scope is current-admin participant membership; allow-all affects manageability, not query scope.

## 11. Moderation split-brain regression

No full moderation matrix rerun was performed in 0.0.4. However, bytecode for these moderation/join/chat classes is exactly identical between 0.0.2 and 0.0.4:

- `WebMeetingParticipantService`
- `WebMeetingParticipantControllerService`
- `WebMeetingJoinControllerService`
- `WebMeetingChatControllerService`
- `WebMeetingApiController`
- `WebMeetingGuestApiController`
- `MeetingParticipantService`

`MeetingService` and `MeetingRoomService` changed for recording-mode related reasons, but no ezychat revocation machinery or moderation-boundary change was found.

Therefore: **INFERRED unchanged** — the 0.0.2 moderation split-brain remains present in 0.0.4. Because exact class bytecode is unchanged, this is high-confidence despite no fresh runtime matrix.

## 12. RUNBOOK DRAFT — production-grade upgrade 0.0.2 → 0.0.4

### Preconditions

1. Backup database and media/upload volume.
2. Snapshot or backup Ezy home, especially `applications/`, `upload/`, plugin folders, and settings.
3. Confirm dependency closure is installed **and active** before upgrade/restart:
   - ecommerce
   - ezychat
   - ezysupport
4. Confirm core version compatibility (`1.6.3` used in this verification).
5. Decide whether server-side recording is actually required. If not required, keep global recording disabled and do not install Chrome.
6. Decide who is allowed `settings_management`; it can install system packages and mutate nginx/certbot configuration.

### Recommended upgrade order

1. Put site in maintenance/low-traffic window.
2. Install/activate `ezysupport` first; restart core and verify healthy startup.
3. Upgrade meeting using official CLI/update mechanism.
4. Run official `run-update`/restart.
5. Verify migration rows in this order:
   - `create_meeting_recordings.sql`
   - `alter_to_add_meeting_recording_mode.sql`
   - `alter_to_add_meeting_updated_at_index.sql`
6. Verify schema columns/indexes and startup logs before enabling recording.
7. Only then configure recording settings.

### Recording settings planning

- Start with `recordingMaxConcurrent=1`.
- Size disk for chunk staging plus final MP4 storage. Worst-case staging can be much larger than final because chunks arrive before finalization.
- Monitor `upload/meeting-recordings` and `applications/meeting-recorder/*` separately.
- Set max duration deliberately; maximum accepted is 1440 minutes.
- Keep `recorderChromePath` blank unless using a controlled browser build. If set, it must be an absolute executable path passing Chrome validation.

### Chrome installation recommendation

Do **not** use the built-in installer blindly on production. Prefer a controlled image/configuration management path:

- pin a known Chrome/Chromium version outside the plugin;
- verify vendor package signatures or internal artifact hashes;
- run EzyPlatform/Chrome as a non-root dedicated user where possible;
- avoid `--no-sandbox` by not running as root;
- isolate the recorder host/container and restrict egress to required LiveKit/admin endpoints.

If using the built-in installer, understand that it runs as root or passwordless sudo, mutates system packages, and downloads a floating `google-chrome-stable_current` artifact without a plugin-side hash pin.

### LiveKit server planning

- Prefer a separately deployed, version-pinned LiveKit server.
- If using the plugin local server installer, pin/verify the binary independently; no artifact checksum verification was observed.
- Protect `applications/livekit/config/livekit.yaml`; it is `0600` but contains plaintext API secret.
- Do not rely on unauthenticated GitHub API availability in production; sandbox install hit rate-limit 403.
- Set `autoStart` deliberately. Verify process supervision and restart behavior before depending on it.

### LiveKit SSL planning

- Test on staging with real DNS and certbot first.
- Backup nginx config before use.
- Validate that the marked `# meeting-livekit-ssl` config can be removed/replaced cleanly.
- Restrict `settings_management` because this feature can write nginx config, invoke certbot, and reload nginx.

### Secret/token handling

- Treat admin/access logs as sensitive: recorder tokens appear in query-string logs.
- Restrict and rotate logs; consider redacting `token=` at reverse-proxy/log pipeline level.
- Do not expose admin URLs or recorder URLs in browser screenshots/tickets.
- Rotate LiveKit API secret if config/log leakage is suspected.

### Authorization operations

- Grant `allowAccessAllMeetings` only to trusted operators. It permits reading/playing and destructively deleting other owners' recordings.
- Ensure operators who must start/stop recordings are actually joined as HOST. Even superadmin receives `participant/notHost` otherwise.
- Use feature RBAC to exclude ordinary admins from `meeting_management` if they should not access recordings at all.

### Rollback plan

1. Prefer restore-from-backup rollback for a true downgrade.
2. Jar-only rollback to 0.0.2 is likely tolerated because new columns/table are additive, but it was not runtime-tested here.
3. Do not manually drop new columns/table unless you also have a controlled plan for migration history and future re-upgrade.
4. Before rollback, disable recording and stop active recordings.
5. Delete or preserve recordings deliberately. Plugin deletion is destructive of final media; DB row deletion alone does not clean all artifacts.
6. Remove/stop local LiveKit and recorder Chrome processes before downgrade.
7. Keep the backup until recording media and migration state are reconciled.

## 13. Cleanup and residue

Fixture cleanup completed:

- fixture admins/roles/admin-meta/meeting/participants/recordings deleted; post-check counts zero
- test final recording deleted through API; MP4 absent
- manually installed LiveKit folder removed
- LiveKit provider restored to blank/inactivated and recording settings fixture rows removed
- local fixture token/password files removed from `/tmp`

Residual state in the disposable sandbox:

- sandbox still exists and runs meeting 0.0.4 with ezysupport activated
- `google-chrome-stable 159.0.8154.107-1` remains installed system-wide inside the disposable EzyPlatform container
- empty `applications/meeting-recorder/logs` and `recordings` directories remain
- container logs still contain plaintext fixture recorder token strings, although corresponding fixture rows/tokens are deleted and useless
- no production/marketplace/repo writes were made

## 14. Evidence bundle

Machine-readable summary: `meeting-003-004-evidence.json`.

Raw evidence files include exact migration/schema snapshots, update logs, settings probes, authorization matrices, recording process/file evidence, restart persistence evidence, cleanup checks, artifact inventories, class diff summaries, and moderation bytecode hash comparisons. Raw files are in the accompanying `meeting-003-004-raw-evidence.tar.gz`; sensitive fixture tokens/passwords were removed before packaging.
