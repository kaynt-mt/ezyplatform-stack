# ezychat

Channels, messages, support profiles, realtime socket chat, polls, reminders, reactions, threading, webhook ingress, notification devices/services, presence analytics, protected media, and an **MLS-shaped end-to-end-encryption orchestration layer**.

> **0.4.2 maturity/security caveat — read before depending on this plugin.** Runtime evidence now proves the socket lane can enforce strict bearer tokens and exact channel membership, but **ezychat is not a proven end-to-end encrypted zero-trust system**. The server accepts opaque fixture keys/group-info/ciphertext and does not validate MLS cryptography. It also has decisive privacy/reliability boundaries: cross-channel E2EE device metadata enumeration, global device-token reassignment when web device registration is enabled, replayable token-only webhook ingress, destructive replacement-style settings writes, and claim-before-send unread-notification loss. Treat it as a powerful but sensitive integration substrate, not a confidential-chat guarantee.

- **Marketplace version on core 1.6.3:** runtime/artifact deep dive `0.4.2`; latest runtime-verified release `0.4.4` (2026-12-16, security-sensitive — see the delta section before upgrading).
- **Verified:** 2026-12-10 on the disposable sandbox; artifact/runtime deep dive in [../research/ezychat-deep-dive-2026-12-10.md](../research/ezychat-deep-dive-2026-12-10.md), with [artifact cross-check](../research/ezychat-parent-artifact-crosscheck-2026-12-10.md) and [runtime cross-check](../research/ezychat-0.4.2-runtime-crosscheck-2026-12-10.md).
- **Independent-lane caveat:** no independent lane evidence exists; decisive claims are parent artifact/runtime evidence.

---

## Feature inventory

Status: ✅ live-verified · 🫙 artifact/bytecode verified · ❌ absent/refuted · ❓ unresolved

| Feature | Status | Evidence / correction |
|---|---|---|
| Channels, members, support channels | ✅ | exact membership checks runtime-proven; polymorphic USER/ADMIN-like member typing; staff-only controls for archive/display/lock/spam |
| HTTP messaging | ✅ | member/nonmember/MLS controls verified; plaintext fallback on MLS returns 403 `channel encrypted` |
| Socket realtime messaging | ✅ partial | valid token login, strict wrong/missing-token rejection, member/nonmember controls, encrypted-message validation verified; full production delivery matrix not run |
| Socket startup | ✅ negative operational evidence | compose does not start it; stock script can run without ezychat classes unless full module classpath/resources are included |
| MLS/E2EE orchestration | ✅ runtime-corrected | identities/devices/groups/epochs/commits/welcomes/backups exist and execute structurally, but server accepts arbitrary opaque keys/group-info/ciphertext |
| E2EE device privacy | ✅ defect runtime-verified | nonmember can enumerate arbitrary sequential device ids and receive member id, identity key, device certificate/name/status |
| Identity/device lifecycle | ✅ positive | changed identity without replace 409; replace rotates identity and revokes prior device |
| E2EE files/media authorization | ✅ strong controls | membership required; physical membership removal revokes access; media is private/PROTECTED for E2EE |
| Webhook ingress | ✅ mixed | token is random 48 chars and SHA-256-hashed; wrong/inactive rejected; correct posts; replayable and in-memory rate-limited |
| Notification services/devices | ✅ mixed | service secrets encrypted at rest/omitted; web device registration default off but global device-token rekeying/hijack runtime-proven when enabled |
| Unread notifications | 🫙 artifact reliability risk | encrypted previews suppressed, but claim-before-send can permanently skip notification after transient failure |
| Mentions/threads/replies/reactions/pins | ✅ routes + artifact | 0.4.2 feature lane exists; mentions filtered to actual members; pin/unpin is any-member collaborative behavior |
| Polls/reminders | 🫙 artifact | socket-only lanes with membership validation, option/cardinality/creator controls; runtime scheduling/firing not exercised |
| Per-user channel lock | 🫙 artifact | HMAC-SHA256 + pepper, random 40-char unlock token, 1,440-minute validity; fast-hash offline-guessing caveat |
| Chat profiles/support widget | ✅ artifact + dependency runtime | origin policy is exact-match only after configured; absent allowlist means all origins; not anti-bot protection |
| Guest support users | ✅ | stock widget creates durable `guest.<random>` platform users through open registration |
| Account-existence precheck | ✅ privacy defect in dependency path | anonymous `/ezylogin/api/v1/users/contains` reveals username/email/phone existence exactly |
| Presence analytics | 🫙 artifact/routes | online histories/daily statistics tables and endpoints exist; socket lifecycle contributes events |
| Settings management | ✅ destructive behavior | sparse `PUT {}` returns 204 and writes false/zero/blank replacement values across 34 keys |
| Scale | measured | 88 admin API routes, 28 web API routes, 45 socket commands; 31 tables / 361 columns / 0 foreign keys |

## Decisive security/integrity findings

1. **Do not market this as proven E2EE.** MLS-shaped server orchestration is real, but the cryptographic protocol is client-side and unverified. Runtime proves the server accepts arbitrary fixture identity keys, certificates, group info and ciphertext.
2. **E2EE device metadata is cross-channel enumerable.** `e2eeGetDevices` has no shared-channel authorization check. Device ids are sequential and expose identity/device metadata to any authenticated socket user.
3. **Device-token registration is not per-user isolated.** The global `deviceToken` lookup moves an existing row to the later registrant. Keep `ezychat_allow_web_users_to_add_devices` off unless token custody is controlled.
4. **Webhook URLs are bearer capabilities.** Token hashing at rest is good, but ingress is public, replayable, non-idempotent, and rate-limited only per process.
5. **Unread notification delivery is at-most-once after claim.** `notifiedMessageCount` is advanced before send; failed sends are swallowed and not retried for the same messages.
6. **Support embedding is not abuse-proof.** Embed keys are public-by-design; origin checks are exact-match configuration, permissive by default, and client-controllable outside browsers. There is no CAPTCHA in this path.
7. **The login dependency exposes account enumeration.** Exact username/email/phone existence is anonymously queryable and used by the stock widget.
8. **Replacement-style settings writes are dangerous.** Never sparse-PUT settings; always read/render the full form state and send complete intentional values.
9. **Socket deployment is fragile.** A process can appear healthy while ezychat controllers are absent. Verify logs for ezychat plugin/app startup before trusting realtime behavior.
10. **There are no foreign keys.** Cross-table/cross-plugin cleanup, membership removal, media references, E2EE state and meeting/ezyoa links require reconciliation.

## Positive controls worth reusing

- Socket access-token authentication is strict when ezychat is actually loaded.
- Exact channel membership gates socket messages, HTTP message reads/posts, protected media, E2EE file download and channel-group reads.
- Plaintext HTTP/socket fallback is rejected on MLS channels.
- Webhook tokens are random, long, and stored only as SHA-256 hashes with constant-time comparison.
- Notification-service secrets are encrypted at rest and omitted from list responses.
- Identity replacement is explicit and revokes old devices.
- Encrypted channels/messages are excluded from notification previews.
- Stock browser rendering escapes message text before Markdown parsing; raw active content is not directly injected in inspected stock paths.

## Integration surfaces

- **Admin API:** 88 method+URI routes under the mounted admin `/ezychat/api/v1` surface (controller annotation `/api/v1`).
- **Web API:** 28 method+URI routes under `/ezychat/api/v1`, user-token authenticated except public webhook ingress.
- **Socket:** zone `chat`, app `ezychat`, 45 commands including messaging, presence, polls/reminders, connector and E2EE lanes.
- **Webhook ingress:** `POST /ezychat/api/v1/webhooks/{id}/{token}/messages` — external-to-channel bearer injection.
- **Shared dependencies:** `ezyarticle` declared in admin/web modules; media access uses core media authorization events; ezylogin supplies user registration/login/socket access tokens; meeting/ezyoa compose on top of ezychat channels.
- **Notification egress:** Firebase/APNs-shaped push and email notification service implementations; unread appender is master-server gated but operationally fragile.

## What ezychat does not do

| Gap | Status |
|---|---|
| Server-side proof of MLS cryptographic correctness | ❌ not implemented/verified — clients own cryptography |
| Distributed webhook rate limiting/idempotency | ❌ absent |
| Durable notification outbox/retry | ❌ absent |
| Automatic socket startup in stock compose | ❌ absent in sandbox evidence |
| CAPTCHA/bot protection for embed support creation | ❌ absent in artifact |
| Foreign-key enforced cleanup | ❌ absent |

## Evidence log — 2026-12-10

1. Exact artifact hashes/module inventory above; runtime schema exactly 31 tables / 361 columns / 0 foreign keys.
2. Socket valid/wrong/missing-token matrix runtime-verified after manual correct startup.
3. MLS plaintext/malformed/nonmember negative controls and opaque encrypted positive control runtime-verified.
4. E2EE device-enumeration defect and identity-replacement revocation runtime-verified.
5. Webhook token positive/negative controls runtime-verified.
6. Protected media/E2EE-file membership and removal controls runtime-verified with manual fixture rows because sandbox upload returned `fileUpload.disabled`.
7. Device-token global hijack and notification-secret custody runtime-verified.
8. Sparse settings destructive behavior runtime-verified; probe-created settings removed.
9. Fixture users/channels/messages/webhook/device/notification/E2EE rows, fixture media, socket enablement setting, and manual socket process were cleaned up; verification counts were zero.

## Release delta 0.4.3 — pinned-message feed (artifact-only, 2026-12-15)

`ezychat-0.4.3.zip` is 3,937,223 bytes, 162 entries, SHA-256 `1e32bbef3c69b5e2d285940f12e91f281ae99aba12724f1cf3c078b5311216ec`. The release delta is narrow: only `AdminApiChatMessageFeedController` changed in the admin plugin, SDK `MessageFilter` and its builder changed, and a new `/messages/pinned` route string exists. No schema, template, socket-app or socket-plugin changes were found.

Adoption still requires preserving the 0.4.2 realtime/media evidence above and then verifying pinned/unpinned feed responses, filters and permission behavior live. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).

## Release delta 0.4.4 — common entity fetcher + runtime-verified metadata oracle (2026-12-16)

`ezychat-0.4.4.zip` is 3,943,947 bytes, SHA-256 `a52148ebbb19f08dd76f23963c185d145ed244b51b77ea972baa0fffee694616`. Full verification: [../research/ezychat-0.4.4-deep-verification-2026-12-16.md](../research/ezychat-0.4.4-deep-verification-2026-12-16.md); redacted machine-readable matrix: [../research/ezychat-0.4.4-evidence-2026-12-16.json](../research/ezychat-0.4.4-evidence-2026-12-16.json). **This release was runtime-verified on a disposable sandbox, not just artifact-scanned.**

Artifact delta is narrow: the only meaningful new bytecode is SDK `EzyChatMessageEntityFetcher` plus the admin singleton subclass — no schema, template, static-resource, or socket-code changes. The 0.4.3 pinned-message behavior passes its smoke matrix unchanged on 0.4.4 (positive pin/pinned-feed for members, 404 nonmember, 403 no-feature, 401 anonymous).

**The security-relevant runtime finding — cross-feature existence/metadata oracle, VERIFIED:** an admin with `comment_management` but **without** `chat_management` and without channel membership can use entity-discussion surfaces (and equivalently tag/personalization surfaces) as an oracle over `entityType=ezychat_messages`:

| Probe actor/surface | Runtime result |
|---|---|
| comment-only admin, existing message id | HTTP 200, entity decorated with `url=/ezychat/chat?channelId=1&messageId=1`, `properties.channelId`, `properties.parentId` |
| comment-only admin, missing message id | HTTP 200, default sparse entity (`url=null`, empty properties) — response **distinguishes existing from missing ids** |
| same actor, direct `/ezychat/api/v1/...` reads | 403 `{"permission":"denied"}` — no content leak through direct APIs |
| anonymous entity-comments | 401 `{"token":"invalid"}` |

**No message content, sender, or timestamps are exposed** through the entity model, and the generated `/ezychat/chat?...` URL does not bypass authentication/feature/membership checks (verified: anonymous 302 to login, no-feature permission-denied HTML, nonmember 404 `{"channel":"notFound"}` on data APIs). The leak is the metadata itself plus object existence. Severity: limited internal-admin information disclosure — it requires an authenticated admin holding an ezyarticle feature, but it contradicts the platform's own integration guidance that object-level access must be considered.

Architectural note: `CommonEntityFetcher.getEntityById(long)` carries **no caller/admin context**, so a correct fix is upstream authorization design (context-aware fetch API, conservative metadata for membership-dependent types, or consumer-side filtering), not a plugin-local patch.

### 0.4.4 upgrade rehearsal runbook

Do **not** treat 0.4.4 as a routine patch bump. Decision first:

1. If the deployment has admins with `comment_management`/`term_management`/`post_management` who must not learn chat message existence/channel structure, either keep the current pin until upstream ships an authorization-design fix, or accept the internal metadata exposure explicitly in writing.
2. If upgrading anyway (the oracle is acceptable for the team): rehearse on a sandbox copy — backup DB + settings first, upgrade in topological order, restart, then re-run the pinned-message smoke matrix (pin member → 204; pinned feed member/superadmin → 200 includes fixture; nonmember → 404; no-feature → 403; anonymous → 401) and the entity-comment decoration matrix above before touching production.
3. After upgrade, re-check `GET /api/v1/settings/data-appenders` for ezychat appenders (`chat_reminder`, `online_history`, indexes) — new appenders arrive default-OFF.
4. Rollback note: no schema migration exists in 0.4.4 (SQL byte-identical), so binary rollback to 0.4.3/0.4.2 is not blocked by migration state; still rehearse because rollback never un-runs applied SQL in general.

Remaining UNVERIFIED for 0.4.4: socket runtime matrix, browser E2E, privileged-nonmember isolation, exhaustive endpoint side channels, private tag semantics, personalized-content creation path, appenders/push.

[Back to the plugin index](README.md)
