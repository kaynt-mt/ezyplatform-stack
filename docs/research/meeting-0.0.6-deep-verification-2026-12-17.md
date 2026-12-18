# Meeting 0.0.6 deep verification (0.0.4 -> 0.0.6)

Status: **DONE_WITH_CONCERNS**

Scope completed: exact artifact analysis, class-level 0.0.4→0.0.6 diff, SQL migration review, disposable-sandbox upgrade/runtime verification, focused recording security/authorization matrix, cleanup. No repo/PR/production/marketplace writes.

## Verdict

`meeting 0.0.6` is a functional recording release, not a security-fix release for the seven defects documented in 0.0.4.

- **VERIFIED:** both new browser-mode recording and existing server-Chrome recording can complete end-to-end in the disposable sandbox when LiveKit is manually available.
- **VERIFIED:** upgrade itself is low-schema-risk: no new SQL migration and no schema change.
- **VERIFIED:** none of the seven tracked defects is fixed.
- **New operational concern:** 0.0.6 automatically excludes recorder workspaces **and final meeting recording uploads** from platform data-backup file patterns.
- **New upgrade behavior:** if `meeting_default_recorder_code` was never explicitly set, the default recorder changes from `chrome` in 0.0.4 to `browser` in 0.0.6. This silently moves manual recording execution from server-side Chrome to the host user's browser.

Recommendation: **do not treat 0.0.6 as a security remediation release**. It can be pinned only with the runbook controls below. For deployments depending on server-side recording, explicitly preserve `meeting_default_recorder_code=chrome` and independently back up recording files.

## Artifact identity

| Item | Value |
|---|---|
| Download URL | `https://ezyplatform.com/api/v1/released-projects/meeting/0.0.6/download?platformVersion=1.6.3` |
| File | `meeting-0.0.6.zip` |
| Size | 14,023,297 bytes |
| SHA-256 | `99193cbd36f5cc366f0844836dd0f7d63e5e245527b102fb2db31a68dca8d8ad` |
| Zip entries | 97 |
| Module type/version | admin-plugin/web-plugin `0.0.6` |
| Declared dependencies | `ecommerce,ezychat,ezysupport` |
| Dependency pins | unchanged except `meeting.version` 0.0.4→0.0.6 |

## 0.0.4→0.0.6 artifact diff

Zip-level: 8 added, 4 removed, 21 changed, 68 unchanged. The four removed files are only the old 0.0.4 jar filenames. New non-jar files are LiveKit `drawing.html` and `fullscreen.html` in both admin and web resources.

Class-byte inventory:

| Jar lane | Added | Removed | Common classes | Byte-changed common |
|---|---:|---:|---:|---:|
| admin | 4 | 0 | 211 | 16 |
| sdk | 0 | 0 | 216 | 6 |
| web | 0 | 0 | 99 | 6 |

New admin classes:

- `AdminMeetingDataBackupConfig`
- `BrowserMeetingRecorder`
- `AdminStartMeetingRecordingResponse`
- `AdminStartMeetingRecordingResponseBuilder`

Semantic highlights:

- `BrowserMeetingRecorder` implements a non-server recorder (`isRunOnServer=false`) with code `browser`; `DEFAULT_RECORDER_CODE` changed from `chrome` to `browser`.
- Start-recording API response shape changed to `{recording, recorderUrl}`. `recorderUrl` is present for browser mode and null for server Chrome.
- AUTO recording does not use the browser recorder: `getAutoRecorder()` selects a server recorder when the default is non-server.
- Server concurrency limits now count only server recorder codes; browser recordings are explicitly not limited by server concurrency.
- Recorder JavaScript now chunks blobs at 512 KiB, retries more aggressively for embedded browser recording, tracks lost chunks, uses a worker-backed drawing loop where possible, and posts a failure if chunks were lost.
- LiveKit recorder drawing support was extended (`drawing.html`, `fullscreen.html`); this is feature work, not a security fix.
- `AdminMeetingDataBackupConfig` appends `/applications/meeting-recorder/` and `/upload/meeting-recordings/` to platform data-backup exclusion patterns once, then sets `meeting_data_backup_additional_exclusions_added=true`.
- `ChromeMeetingRecorder` and `AdminLiveKitServerManager` mostly changed core setting-service injection/lookup, not the security properties tracked here.
- `AdminChromeProcessManager` added browser hardening flags but still uses `--no-sandbox` when running as root.

## SQL migration review

**VERIFIED:** all SQL script files are byte-identical between 0.0.4 and 0.0.6; there is no new 0.0.6 migration filename.

| Script | 0.0.4 SHA-256 | 0.0.6 SHA-256 | Result |
|---|---|---|---|
| `create_meeting_recordings.sql` | `2a69da4d…5748` | same | unchanged |
| `alter_to_add_meeting_recording_mode.sql` | `996cd04c…3248` | same | unchanged |
| `alter_to_add_meeting_updated_at_index.sql` | `f6b06b13…3201` | same | unchanged |
| `scripts.sql` | `65715ee5…c6c6` | same | unchanged |

Runtime migration history before/after upgrade remained exactly the three 0.0.4 recording migrations plus the original `scripts.sql`; no new rows appeared. `meeting_meeting_recordings` still has 23 columns and `error_message` remains `varchar(500)`.

## Seven tracked defect targets

| # | Defect | 0.0.6 verdict | Evidence label |
|---|---|---|---|
| 1 | Chrome installer unpinned/root/floating | **NOT FIXED** | VERIFIED artifact |
| 2 | Recorder token plaintext in admin access logs | **NOT FIXED** | VERIFIED runtime |
| 3 | Token not one-shot after recording `DELETED` | **NOT FIXED** | VERIFIED runtime |
| 4 | `allowAccessAllMeetings` destructive cross-admin delete | **NOT FIXED** | VERIFIED runtime |
| 5 | LiveKit GitHub installer has no checksum validation | **NOT FIXED** | VERIFIED artifact |
| 6 | Moderation split-brain | **NOT FIXED / unchanged** | VERIFIED artifact, behavior INFERRED |
| 7 | `error_message` DB 500 vs validation 2000 | **NOT FIXED** | VERIFIED artifact+runtime schema |

### 1. `chrome/install.sh` — NOT FIXED (VERIFIED)

`resources/meeting/chrome/install.sh` is byte-identical to 0.0.4, SHA-256 `e145cc4f0cb2fbc4ef761f3e7ba36d549e9a9f6b712022276cc3d5c3132f2933`.

It still:

- requires root (`[ "$(id -u)" = "0" ] || fail "run this command as root"`),
- downloads `google-chrome-stable_current_$DEB_ARCH.deb` or the equivalent floating RPM,
- installs system-wide through `apt`/`yum`/`dnf`/`zypper`,
- has no version pin, SHA-256 verification, or signature verification beyond whatever the package manager happens to enforce for a local package.

Runtime nuance: 0.0.6 did harden the launched server-Chrome process with additional flags (`--autoplay-policy=no-user-gesture-required`, `--mute-audio`, `--disable-background-networking`, `--disable-component-update`, `--disable-default-apps`, `--disable-extensions`, `--disable-sync`, `--disable-features=...`). It still adds `--no-sandbox` when the Java process runs as root. This does not fix installer provenance or root execution risk.

### 2. Recorder token plaintext in admin access logs — NOT FIXED (VERIFIED)

Both recorder implementations still build URLs of the form:

```text
/meeting/recorder/{recordingId}?token={randomToken}
```

Runtime proof: `AdminLogInterceptor` logged the recorder page request with `parameters: token=<plaintext token>`. The attached raw excerpt is redacted, but the unredacted token was directly observed in the live disposable log before sanitization. There were 12 duplicated log lines for recorder-page token URLs across admin/web log output.

Additional exposure verified at runtime: server-side Chrome is launched with the full tokenized URL in its command line, so the token appears in process arguments as well as access logs.

The in-page `history.replaceState` cleanup happens only after the request has already been logged; it does not prevent server-side log capture.

### 3. Token not one-shot after `DELETED` — NOT FIXED (VERIFIED)

After recording 8 was destructively deleted, the original recorder token still succeeded against the state endpoint:

```text
GET /meeting/api/v1/recorder/recordings/8/state
X-Meeting-Recorder-Token: <original token>

200 {"status":"DELETED","layout":"GRID","stopRequested":true}
```

Mutation endpoints were state-gated after deletion:

- chunk upload: 400 `{"meetingRecording":"notRunning"}`
- fail callback: 400 `{"meetingRecording":"notRunning"}`
- malformed complete probe: 400 `{"fields":"invalid"}`

Therefore the practical post-delete mutation impact remains limited, but the token is still a valid bearer capability for state and is not one-shot/rotated/cleared.

### 4. `allowAccessAllMeetings` destructive cross-admin delete — NOT FIXED (VERIFIED)

A non-owner admin participant with `allowAccessAllMeetings=true` was able to delete the owner’s completed recording:

```text
DELETE /meeting/api/v1/meeting-recordings/8
actor: mtg006_nonowner (not owner, allowAccessAllMeetings=true)

204 No Content
```

Afterward both owner and cross-admin detail/video returned 404. The media row count for recording media ids 8/9 became zero after cleanup/delete. This confirms the destructive cross-admin delete boundary remains.

Start/stop authorization remains stricter: ordinary joined member/nonowner received 404, seller without feature 403, anonymous 401.

### 5. LiveKit GitHub installer checksum — NOT FIXED (VERIFIED artifact)

`AdminLiveKitServerManager` changed only in setting-service injection/web URL lookup. Bytecode inspection found no checksum/digest validation added around the GitHub release asset flow (`browser_download_url`, `livekit.tar.gz`). The installer remains a floating remote-binary install path.

The built-in installer was intentionally not executed in this wave. A manually copied LiveKit 1.14.1 binary was used only inside the disposable container to make runtime recording verification possible, then removed.

### 6. Moderation split-brain — NOT FIXED / unchanged (VERIFIED artifact, behavior INFERRED)

The moderation boundary classes are byte-identical 0.0.4→0.0.6:

- `WebMeetingJoinValidator`
- `WebMeetingParticipantControllerService`
- `WebMeetingChatControllerService`
- `WebMeetingParticipantService`

`WebMeetingJoinControllerService` did change, but the semantic change is a re-fetch of the meeting row after `startMeetingIfNotStarted()` so the response/decorator sees current meeting state. It does not add moderation revocation or ezychat membership removal.

No ezychat membership/media-token revocation machinery was added. The kick-rejoinable / ban-does-not-revoke-ezychat-posting split-brain is therefore **INFERRED unchanged**. The full moderation runtime matrix was not rerun because bytecode equivalence makes the behavioral delta absent.

### 7. `error_message` length mismatch — NOT FIXED (VERIFIED)

- SQL remains byte-identical; `error_message` is still `varchar(500)`.
- Runtime schema after upgrade confirms `varchar(500)`.
- `AdminMeetingRecorderValidator` still permits up to 2000 characters before rejecting as `overLength`.

No fix.

## Runtime verification details

### Upgrade and startup

The existing disposable sandbox was upgraded through the official update flow from 0.0.4 to 0.0.6.

**VERIFIED:**

- admin plugin `module.properties`: `version=0.0.6`
- web plugin `module.properties`: `version=0.0.6`
- recorder routes mounted, including `/meeting/api/v1/recorder/recordings/{recordingId}/{state,join-info,started,chunks,complete,fail}`
- `/meeting/api/v1/meetings/{meetingId}/recordings/start` mounted
- `/meeting/api/v1/joined-meetings` mounted
- no new migration rows
- no startup `NoClassDefFoundError`/dependency failure
- admin health remained HTTP 302 after cleanup

### New browser recording mode

**VERIFIED:** with no explicit `meeting_default_recorder_code`, start returned:

- `recording.recorder = "browser"`
- `recorderUrl = "/meeting/recorder/{id}?token=<redacted>"`

The host-browser flow is implemented as a hidden iframe in the meeting room. The iframe uses the tokenized recorder URL and posts `MEETING_RECORDER_FINISHED` back to the parent window.

A real end-to-end browser-mode recording was completed using headless Chrome as a stand-in for the host browser, with autoplay explicitly allowed:

| Recording | Result |
|---|---|
| id 8 | `COMPLETED`, media id 8, 95,300 bytes, duration 28,017 ms |
| playback before delete | HTTP 200 `video/mp4`, SHA-256 `fd0eef7c1220196abc3e78a0900a4d251fddbe61a72a5ca6f9a2ccd165b60b3b` |

Failure observations:

- Without LiveKit actually listening, the recorder emitted a quick complete callback and the server marked the recording `FAILED` with `no recorded data`, hiding the underlying connection cause. **VERIFIED runtime behavior; exact client-side race mechanism is INFERRED.**
- Headless Chrome without `--autoplay-policy=no-user-gesture-required` failed accurately with `recorder failed: audio is blocked by the browser`. Real interactive browser use after a user click is expected to avoid this, but the actual in-room interactive UX remains **UNVERIFIED**.

### Existing server-Chrome recording mode

After explicitly setting `meeting_default_recorder_code=chrome`, start returned `recorder=chrome` and `recorderUrl=null`.

**VERIFIED:** server-side Chrome process launched as root with the hardened flags plus `--no-sandbox`, and with the tokenized recorder URL in process arguments.

| Recording | Result |
|---|---|
| id 9 | `COMPLETED`, media id 9, 70,191 bytes, duration 20,051 ms |
| playback before restart | HTTP 200 `video/mp4`, SHA-256 `ac569e4dcc703206938e722584f3b16900385fefa11370c5d04612b87bd01510` |
| playback after core restart | same bytes and same SHA-256 |

Post-stop cleanup **VERIFIED**: Chrome process not running, profile directory absent, per-recording log absent.

### Authorization matrix

Start recording, meeting 6:

| Actor | Result |
|---|---|
| anonymous | 401 `{"token":"invalid"}` |
| seller without meeting feature | 403 `{"permission":"denied"}` |
| nonparticipant operator admin | 404 `{"meeting":"notFound"}` |
| joined ordinary member/nonowner | 404 `{"meeting":"notFound"}` |
| owner host | 200 |

Stop recording:

| Actor | Result |
|---|---|
| anonymous | 401 |
| seller without feature | 403 |
| nonparticipant operator admin | 404 |
| joined ordinary member/nonowner | 404 |
| owner host | 200 |

Detail/video before delete:

| Actor | Detail | Video |
|---|---|---|
| anonymous | 401 | 401 |
| seller without feature | 403 | 403 |
| nonparticipant operator admin | 404 | 404 |
| owner host | 200 | 200 video/mp4 |
| allow-all nonowner | 200 | 200 video/mp4 |

Joined-meetings regression remained consistent: featureless seller 403, nonparticipant empty 200, joined member/owner 200.

### Restart persistence

**VERIFIED:** after `docker compose restart ezyplatform`:

- recording detail stayed `COMPLETED` and playable,
- recording video byte count/hash were unchanged,
- recording/default-recorder settings persisted,
- backup exclusion settings persisted.

### Data-backup behavior change

**VERIFIED runtime/artifact:** first 0.0.6 startup wrote:

```text
data_backup_additional_excluded_platform_file_patterns =
  /applications/meeting-recorder/,/upload/meeting-recordings/
meeting_data_backup_additional_exclusions_added = true
```

This means standard platform data backups using that exclusion setting will skip both temporary recorder workspaces and the final uploaded meeting recordings. That may be intentional for backup size/privacy, but it is dangerous if operators assume platform backup includes all business-critical media.

## RUNBOOK DRAFT — production-grade upgrade 0.0.4→0.0.6

### 1. Preconditions

1. Core/platform already compatible with the existing meeting dependency closure (`ecommerce`, `ezychat`, `ezysupport`) and `ezysupport` active.
2. Take a real backup before upgrade:
   - database dump,
   - explicit file copy of `upload/meeting-recordings/`,
   - explicit file copy of any required LiveKit/Chrome installation state.
   Do **not** rely only on platform data backup after 0.0.6 because meeting recordings are auto-excluded.
3. Drain active recordings. Do not upgrade while rows are in `PENDING`, `STARTING`, `RECORDING`, `STOPPING`, or `PROCESSING`.
4. Snapshot current settings, especially:
   - `meeting_default_recorder_code`
   - recording enabled/layout/bitrate/max duration/max concurrency
   - provider URLs/API key/secret metadata
   - existing data-backup exclusion patterns
5. Decide intentionally which manual recorder mode production should use.

### 2. Recorder-mode decision — required

0.0.6 changes the fallback default:

| Version | Default when setting absent |
|---|---|
| 0.0.4 | `chrome` |
| 0.0.6 | `browser` |

Therefore:

- To preserve 0.0.4 behavior, explicitly set `meeting_default_recorder_code=chrome` before or immediately after upgrade.
- To adopt browser mode, understand its operating constraints:
  - host must use a supported desktop browser,
  - host tab must stay open until upload/save completes,
  - browser recordings are not counted in server concurrency limits,
  - closing the host page marks recording failure through pagehide behavior when embedded,
  - AUTO recording still uses a server recorder, so AUTO deployments still need controlled server Chrome.

### 3. Controlled upgrade steps

1. Verify the exact artifact if downloading out-of-band:
   - bytes `14,023,297`
   - SHA-256 `99193cbd36f5cc366f0844836dd0f7d63e5e245527b102fb2db31a68dca8d8ad`
2. Prefer the official signed module-update flow. In the disposable sandbox, `update-modules admin-plugin meeting -v` downloaded the signed 0.0.6 package and updated the packaged admin+web plugin files; then `run-update` restarted admin/web/socket.
3. After restart, verify both module versions are `0.0.6`.
4. Verify no new migration rows appear; if any appear unexpectedly, stop and compare against the artifact SQL inventory.
5. Verify routes and basic admin health.
6. Explicitly verify effective recorder mode before allowing users to record.

### 4. Chrome installation control

Do **not** run stock `chrome/install.sh` unchanged on production as a trusted supply-chain path. It is root/system-wide and floating/unpinned.

Production-grade alternatives:

1. Install Chrome/Chromium through the organization’s controlled package mirror or configuration management.
2. Pin an exact version and verify a hash/signature obtained through a trusted channel.
3. Prefer a non-root runtime user with browser sandboxing. If the platform runs as root, expect `--no-sandbox` and treat the recorder browser as high-risk.
4. Isolate recorder hosts/containers and restrict outbound network access to required providers only.
5. Restrict access to process lists and application logs because recorder tokens appear in both.

### 5. LiveKit installation control

Do **not** use the built-in GitHub installer as an uncontrolled production supply-chain path. Artifact bytecode still lacks checksum validation.

Recommended procedure:

1. Select a specific LiveKit version.
2. Download the release artifact and its publisher checksum/signature through a controlled channel.
3. Verify hash/signature offline or in configuration management.
4. Deploy the exact binary/config to the server/container image.
5. Record version, hash, install method, and rollback artifact in the deployment inventory.

### 6. Backup policy adjustment — required

Before relying on backups, decide whether meeting recordings are business-critical.

- If yes, do not rely on the default post-0.0.6 platform file backup. Back up `upload/meeting-recordings/` independently or adjust backup policy consciously.
- If exclusions are intentional for privacy/size, document that meeting recordings are not recoverable from platform data backups.
- Remember that `meeting_data_backup_additional_exclusions_added=true` persists and prevents automatic re-addition logic from running again; manual backup-pattern edits must be deliberate.

### 7. RBAC and token handling

1. Do not grant `allowAccessAllMeetings` to ordinary operators. It permits cross-admin recording detail/playback and destructive delete.
2. Prefer separating read permissions from delete permissions at the exact endpoint level. Grant recording `GET` routes without recording `DELETE` routes where possible.
3. Treat admin application logs as sensitive because recorder tokens are logged in query parameters.
4. Restrict and rotate logs; never paste unredacted admin logs into tickets/chat.
5. Treat recorder tokens as bearer capabilities even after recording deletion; they are not one-shot.
6. Consider upstream remediation requirements: move bootstrapping token out of query string, redact it in logs, clear/rotate token hash on terminal states, and make callback tokens one-shot or short-lived.

### 8. Rollback plan 0.0.6→0.0.4

Schema rollback is simple because 0.0.6 adds no migration: the 0.0.4 schema is compatible.

Before rollback:

1. Drain or delete active browser/server recordings.
2. Preserve needed completed recording media/files independently.
3. Snapshot 0.0.6 settings and backup exclusion patterns.
4. Downgrade using the exact signed 0.0.4 artifact through the official update mechanism, then restart.

Rollback caveats:

- Rows with `recorder='browser'` are schema-compatible but 0.0.4 has no browser recorder implementation. Do not leave active browser recordings during rollback.
- `meeting_default_recorder_code` persists if explicitly set. If absent, rollback behavior returns to default `chrome`.
- 0.0.6 backup-exclusion settings persist after downgrade unless manually reverted.
- No SQL rollback is required because there were no 0.0.6 migrations.
- Rollback does not remediate access-log tokens already written; rotate/restrict logs independently.

### 9. Acceptance checks after upgrade

Minimum production verification:

1. `module.properties` admin and web both `0.0.6`.
2. Migration history unchanged from pre-upgrade.
3. Meeting pages and joined-meetings API return normally.
4. A disposable test meeting completes recording in the intended mode.
5. Detail/playback authorization matrix matches expectations.
6. Delete behavior understood and media cleanup verified.
7. Core restart does not lose recording detail/playback.
8. Backup either includes recordings through independent backup or explicitly documents exclusion.
9. Logs are restricted because they contain recorder tokens.

## Cleanup and residue

Fixture cleanup completed:

- all `mtg006` admins/roles/features/meta removed,
- fixture meeting/participant/recording rows removed,
- fixture recording settings and LiveKit provider fixture settings removed,
- fixture passwords/tokens deleted from `/tmp`,
- manual LiveKit binary/config removed from the disposable container,
- host browser profiles removed,
- media rows/files for fixture recordings absent after deletion/cleanup.

Residual state:

- disposable sandbox remains intentionally upgraded to meeting `0.0.6`,
- platform backup exclusion settings remain because 0.0.6 creates them automatically,
- container application logs still contain the plaintext-token evidence until normal log rotation; the attached bundle is redacted,
- manual LiveKit runtime was removed, so recording is not currently runnable in the sandbox without reinstalling it,
- sandbox containers/volumes were not destroyed because they pre-existed this wave and are part of the reusable disposable sandbox.

## Remaining UNVERIFIED

- Real interactive host-browser UX inside the actual meeting-room iframe; headless Chrome was a stand-in.
- Real HTTPS/WSS production LiveKit/nginx path.
- Full moderation runtime matrix; artifact equivalence was used instead.
- Built-in LiveKit GitHub installer execution; intentionally artifact-only because it is an uncontrolled remote-binary path.

## Evidence bundle

Machine-readable evidence: `meeting-006-evidence.json`.

Raw evidence bundle: `meeting-006-raw-evidence.tar.gz` with token values redacted. Important files include artifact hashes/diffs, javap diff inventories, migration before/after, runtime matrices, process excerpts, playback hashes, restart persistence and cleanup residue.
