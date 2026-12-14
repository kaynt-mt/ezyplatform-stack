# Ezychat parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY / DONE_WITH_CONCERNS. This is not independent lane corroboration; it is the parent's raw-artifact verification used to prevent overclaiming.

## Verified directly from artifacts

- Exact 0.3.9/0.4.0/0.4.1/0.4.2 zip hashes and 0.4.2 jar hashes/class counts recorded in the deep dive.
- 0.4.2 exact surface: 88 admin API method+URI routes, 28 web API method+URI routes, 45 socket commands.
- Runtime schema census after activation: 31 tables, 361 columns, 115 distinct index names, 20 unique constraints, 0 foreign keys.
- Admin routes remain `/api/v1` inside the admin mount; web routes remain `/ezychat/api/v1`.
- Webhook tokens are random 48-character alnum values, stored as SHA-256 hashes, compared with `MessageDigest.isEqual`; ingress is rate-limited in-memory at 60 requests/minute/webhook.
- `validateNotEncryptedChannelId` blocks plaintext HTTP/webhook paths on MLS channels.
- E2EE server classes orchestrate identities/devices/key packages/groups/commits/welcomes/backups but do not implement client cryptographic proof.
- `SocketE2eeController.e2eeGetDevices` validates collection size only; no channel-membership scoping exists before identity/device data is returned.
- Identity replacement revokes devices; DIRECT channels treat members as owners, while GROUP ownership is creator-only.
- Regular key-package claim is conditional/atomic; LAST_RESORT fallback is intentionally reusable.
- Message insert/mentions/thread/counter/resource/status/push writes are separate nontransactional steps.
- Unread-notification `claimMember` happens before outbound send; sender exceptions are caught and can strand claimed unread state.
- Device registration looks up globally by `deviceToken` and merges the existing row, enabling token reassignment across users when web registration is enabled.
- Chat-profile allowed-origin behavior is permissive when no rows exist, exact-match afterward; Origin/Referer are not anti-bot proof.
- Stock `main.js`/React bundle escape message text before Markdown rendering. Markdown link-scheme click behavior remains unresolved.
- 33 SQL scripts include destructive/legacy migration shapes: anonymous-user drop, unread-count drop, index drops, and duplicate/noisy message-status rename logic.

## Corrections enforced by parent review

1. Do not call ezychat a proven MLS/E2EE implementation; call it MLS-shaped orchestration with unverified client cryptography.
2. Do not claim the socket lane cannot boot; distinguish stock compose/script misconfiguration from correct manual classpath startup.
3. Do not claim artificial `REMOVED` member statuses prove a production authorization bug; real removal deletes rows.
4. Do not treat allowed-origin enforcement as CAPTCHA/spam protection.
5. Do not claim media upload itself was tested end-to-end; sandbox core upload returned `fileUpload.disabled`, so manual rows were used for authorization probes.
