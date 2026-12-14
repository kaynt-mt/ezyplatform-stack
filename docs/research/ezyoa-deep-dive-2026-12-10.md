# EzyOA deep dive — 2026-12-10

Status: DONE_WITH_CONCERNS. Evidence is parent artifact inspection plus disposable-sandbox runtime probes. Both independent lane sessions could not be created because the organization quota returned `out_of_quota`; therefore **no independent lane evidence exists** for this pass. Decisive claims below were parent spot-checked against bytecode, SQL templates, live responses, database rows, and server logs.

## Exact artifact and release delta

- Download: `https://ezyplatform.com/api/v1/released-projects/ezyoa/0.4.4/download`.
- Zip sha256 `e5ed1a37e263454e11c1954b0336f8e15177cc919848297d955eb806f5e2feaf`, 43 files, uncompressed total 1,066,835 bytes.
- Admin jar sha256 `43686b056f163924189843b678476eac69913aaf59a901d2763fa614ad2112b7` — 119 classes.
- SDK jar sha256 `625d397f5f0ffc8bef804c5cd5de44af59d50490f34188bd66f83ffbb2a58e7d` — 173 classes, byte-identical in admin and web copies.
- Web jar sha256 `e1d445f727bd50b6d0b5f148ebb3b08905dad1244e0b2c89cdadac86db2244db` — 64 classes.
- Live sandbox module metadata reports exactly `0.4.4` in admin and web lanes.
- 0.4.3→0.4.4 is extremely narrow: class names/counts are unchanged in all three lanes, all admin and web class bytes are unchanged, and only two SDK classes change: `EzyOAModelToModelConverter` and `OAUserMessageService`. No SQL, template, resource, or route diff exists.
- The 0.4.4 change threads media owner type/id into ezychat media/resource creation. For OA senders it falls back to `SocketUserType.USER` plus the linked platform `userId`; when no platform user is linked this can still become owner user id `0`, so the patch improves attribution but does not model an OA-only media owner.

## Exact inventory and migration state

- Runtime install: exactly five plugin-owned tables — `ezyoa_oa_notification_templates` (5 columns), `ezyoa_oa_service_settings` (18), `ezyoa_oa_user_message_channels` (3), `ezyoa_oa_user_messages` (4), `ezyoa_oa_users` (13). There are zero plugin foreign keys.
- Runtime migration history has exactly eight ezyoa scripts. `scripts.sql` already contains the final service-settings shape; later alter scripts add the same columns for legacy upgrades. `alter_tables_1.sql` drops/recreates primary keys on notification templates, and `alter_varchar_25_to_50.sql` adds indexes/columns while dropping `key_soa_user_id`. These are legacy-upgrade scripts, not idempotent fresh-install scripts; exact runner ordering remains an upgrade rehearsal question.
- Route inventory: exactly 26 admin API handlers plus 10 explicit admin view handlers. The web lane has exactly three anonymous routes (`GET/POST /api/v1/oa/{code}/webhook`, `GET /oa/{code}/auth-callback`). Admin APIs are `@Authenticated` and split mainly across `oa_management`, `user_management`, and `oa_settings`.
- Admin service-secret display is positively masked in the details response as `************`; plaintext provider secrets are not rendered in the stock edit page. PKCE `codeVerifier`/`codeChallenge` are visible, however.

## Runtime-confirmed decisive findings

1. **A follow-up inbound OA text message can crash before persistence.** `OAUserMessageRepository.findLastMessageMetadataByOAUserId` selects the ezychat message `senderType`, but inbound OA messages are saved with sender type `ezyoa_oa_users`; the result class declares `SocketUserType`, which has no such enum constant. The live server logged `No enum constant org.youngmonkeys.ezyplatform.constant.SocketUserType.ezyoa_oa_users` inside `TaskListMessageResponseScenario`. In the sandbox, after one valid Telegram-shaped inbound row existed, the next webhook returned `400 {"request":"invalid"}` and no second row was persisted. The first row still existed, so this is not a provider-send failure alone. The hazard is in the automatic-response path and occurs before `saveOAMessage` on the follow-up path.
2. **Telegram webhook authentication is configuration-dependent.** With no webhook secret configured, a forged Telegram-shaped webhook was accepted far enough to create the OA channel/message and raw-payload metadata even though the fake provider token made the outbound provider response `404`. With a configured secret, a wrong `X-Telegram-Bot-Api-Secret-Token` was rejected `400 {"X-Telegram-Bot-Api-Secret-Token":"invalid"}`. Correct-secret end-to-end provider delivery remains unproven because all tokens are fake.
3. **Server-side JavaScript is real in settings validation and runtime notification filtering.** A notification condition containing `java.lang.System.getProperty('java.version')` passed validation and was stored. This proves Java-class reachability in the server-side script boundary; it is not evidence of unrestricted file/network execution.
4. **Enum/status validation is weak.** A service with `status=BOGUS` was accepted and persisted verbatim. Invalid handling services and missing names correctly return 400, so validation exists but is incomplete.
5. **Reference validation is weak.** Linking an OA user to nonexistent platform `userId 999999` returned success and persisted the value. Linking a nonexistent OA user silently returned 204. Saving a notification mapping to nonexistent internal content-template id `999999` was accepted.
6. **Stored DOM-XSS sink exists in cloned-service listing.** The admin template builds rows with `.html(...)` and interpolates service-controlled `serviceUrl`, `code`, `name`, `appId`, `appUuid`, `handlingService`, and inline `onclick` values without escaping. Runtime confirmed `x<img src=x onerror=alert(1)>` was accepted as a service name and returned verbatim by the JSON API. This is a same-feature stored-XSS/operator-safety defect even if the writer normally needs `oa_management`.
7. **Positive controls pass.** Anonymous admin API access returns 401; invalid handling service/missing name/duplicate code/bad template JSON/bad settings bodies return 400; provider secrets are encrypted in settings and masked in stock UI responses; OA channel creation is transactional in `OAUserMessageChannelTransactionalRepository`.

## Artifact-confirmed integration boundaries

- `AdminPaymentConfirmationNotificationEventHandler` consumes event `ecommerce_payment_confirmation_notification`, reads content template type `LETTER` name `payment_confirmation`, uses the default OA service, resolves `userId` to a linked OA user, routes the template through ezyarticle template translation, so configured JAVASCRIPT/THYMELEAF content types execute server-side, and catches/logs send exceptions. This verifies the exact payment-confirmation wiring that the earlier profile left open.
- Templated ZNS notification sending uses the platform user's phone number as recipient when no OA user id is needed. This is intentional provider behavior, but it means phone-number PII can leave the platform through Zalo templates. No suppression, consent, quiet-hour, retry, or provider-throttling ledger exists in the scanned implementation.
- `OAAbstractTemplatedMessageSender` and payment templates route through ezyarticle template translation; JAVASCRIPT/THYMELEAF content types execute server-side when used. Template content therefore shares the ezyarticle server-side JAVASCRIPT/THYMELEAF trust boundary.
- `OAUserMessageService.saveOAMessage` performs media registration, ezychat message insert, mapping insert, resource rows, external-message/raw-payload metadata, channel counters, read markers, and statuses as separate writes with no method-level transaction annotation. Partial failure can leave cross-store inconsistency.
- `findLastMessageMetadataByOAUserId` and `findLastOAUserMessageTime` filter by `oaUserId` but not `service_code`. Multi-service collisions can therefore contaminate scenario state when two OA services see the same provider user id.
- No scanned path checks `external_message_id` before saving. Replay/no-dedupe remains unresolved because the enum crash currently interrupts follow-up auto-response processing; do not claim proven dedupe.
- OA message appenders do not override `defaultStarted`, so they follow the platform default-off family. Their first token is the latest message id, so first activation skips historical backlog rather than backfilling it.
- The old profile statement that service-code lookup is case-insensitive is not safe to preserve for cloned services: managers store clones by exact code and settings lookup uses exact `code` equality. Runtime did not decisively settle mixed-case behavior, so the corrected contract is **treat lookup as case-sensitive until upstream evidence says otherwise**.

## Operational verdict

EzyOA is a real multi-provider OA integration with valuable Zalo/ZNS machinery, but it is **unsafe to treat as a reliable customer-communication or privacy-compliant notification layer as-is**. The most urgent upstream defect is the follow-up-message enum crash because it can silently break the core inbound conversation workflow after the first message. Webhook secrets must be mandatory in operations; phone-based ZNS sending needs an external consent/suppression/audit layer; template authors and `oa_settings` operators must be treated as server-side-code-capable; and cloned-service records must be treated as active markup in admin UIs.

## Limits

No real Zalo/Facebook/Telegram provider account or token was used. No proof exists that correct provider credentials deliver messages, that provider signatures beyond Telegram wrong-secret rejection work end to end, that PKCE/Messenger OAuth is correct, or that replay dedupe exists. Media authorization/rate-limit and batch-send atomicity remain artifact-only concerns. Sandbox fixture service/user/message/channel rows and ezyoa test settings were cleaned up after probes, but no pre-probe backup existed for global ezyoa settings.
