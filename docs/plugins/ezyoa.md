# ezyoa

Official Account (OA) messaging — **verified first-class Zalo OA support including ZNS-style templated notifications**, plus Messenger and Telegram Bot.

- **Marketplace/deep-dive version on core 1.6.1:** `0.4.4` (admin-plugin + web-plugin; earlier operational evidence below was 0.4.3).
- **Verification date:** 2026-11-30 initial pass; **deep-dive correction:** 2026-12-10 · **Environment:** sandbox compose project, core 1.6.1, dependencies ezysupport + ezychat + ezyarticle.
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); bytecode analysis for provider internals.

> **Headline answer (OQ-004/OQ-005):** ezyoa is **not** an abstract or Facebook-shaped OA layer — it is a genuine Zalo OA integration. The `handlingService` options are exactly `MESSENGER`, `TELEGRAM_BOT`, `ZALO`, `ZALO_SANDBOX`. The Zalo implementation calls the real Zalo Open API v3.0/v4 endpoints and ships ZNS templated-notification senders. The "6-8 dev-weeks Zalo integration" estimates in the use-case docs are obsolete: the work is OA setup + credentials + template approval, i.e. configuration and provider onboarding, not greenfield development.


## 2026-12-10 deep-dive verdict

**ezyoa is not a reliable customer-communication or privacy-compliant notification layer as-is.** The provider integration is real and broad, but runtime evidence now shows a core inbound-conversation defect, configuration-dependent webhook authentication, server-side script execution, weak reference/enum validation, stored active markup in the cloned-service admin list, and phone-number egress without a built-in suppression/consent layer. Full evidence: [../research/ezyoa-deep-dive-2026-12-10.md](../research/ezyoa-deep-dive-2026-12-10.md).

Most important corrections to the initial 2026-11-30 pass:

- **Follow-up inbound OA text messages can fail before persistence.** The scenario metadata query reads raw ezychat sender type `ezyoa_oa_users` into enum `SocketUserType`; runtime logs show `No enum constant ...SocketUserType.ezyoa_oa_users`, the follow-up webhook returned `400 {"request":"invalid"}`, and no second row was saved.
- **Telegram webhook authentication is only as strong as the configured webhook secret.** Blank secret means default verification success; runtime forged webhook wrote channel/message/raw-payload rows even though the fake provider send failed. Wrong configured secret is correctly rejected.
- **The exact payment integration is now verified:** event `ecommerce_payment_confirmation_notification`, content template type `LETTER`, template name `payment_confirmation`, default OA service, linked-OA-user resolution, ezyarticle template translation (including server-side active types when configured), and exception-only logging.
- **Service-code lookup should be treated as case-sensitive for cloned services.** The old broad “case-insensitive” statement is not supported by exact clone storage/settings lookup and remains unresolved at runtime.
- **Phone-based ZNS is powerful but privacy-sensitive:** notification sending can use the platform user's phone number without linked OA id, and no built-in consent/suppression/quiet-hour/retry ledger exists.
- **Positive controls remain real:** authenticated admin APIs, validation for several malformed inputs, encrypted provider secrets with masked stock UI output, and transactional OA-channel creation.

Release delta: 0.4.3→0.4.4 changes only two SDK classes (`EzyOAModelToModelConverter`, `OAUserMessageService`) to thread media owner type/id into ezychat media/resource creation. No SQL/template/admin/web class diff exists. Runtime inventory is exactly five plugin tables, zero foreign keys, eight migration scripts, 26 admin API routes, 10 explicit admin view routes, and three anonymous web routes.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown

### Providers

| Feature | Status | Evidence |
|---|---|---|
| **Zalo OA** as a handling service | ✅ | `handlingService` select in `/ezyoa/oa-services/add` renders `ZALO`; filter select on `/ezyoa/oa-services` same. 12 Zalo-specific web classes + 11 sdk classes in the jar |
| **Zalo Sandbox** environment | ✅ | separate `ZALO_SANDBOX` option + `WebZaloSandboxOAService`/`ZaloSandboxOAService` classes — provider onboarding testable without production OA approval |
| Facebook Messenger | ✅ | `MESSENGER` option present |
| Telegram Bot | ✅ | `TELEGRAM_BOT` option present |

### Zalo integration depth (from bytecode of `ZaloOAService`)

| Capability | Status | Evidence |
|---|---|---|
| Real Zalo Open API endpoints | 🫙 | string constants: `https://openapi.zalo.me`, `/v3.0/oa/message/cs` (customer-service message), `/v3.0/oa/user/detail`, `/v3.0/oa/user/getlist`, `/v2.0/oa/upload/{file,gif,image}` |
| **ZNS templated notifications** | 🫙 | `https://business.openapi.zalo.me/message/template` — the ZNS endpoint — plus `template_id`, `template_data`, `template_type` parameters; dedicated senders `ZaloDefaultTemplatedNotificationSender`, `ZaloDefaultTemplatedMessageSender`, `ZaloTaskListMessageSender`, `ZaloOAExtensionMessageSender` |
| OAuth2 access-token flow with **PKCE** | 🫙 | `https://oauth.zaloapp.com/v4/oa/access_token`, `.../v4/oa/permission?app_id=`, `code_verifier`/`code_challenge` columns in the service-settings table, `refresh_token`, `expires_in` handling, `saveFetchedAccessToken` — full token lifecycle incl. persistence. Admin route `POST /ezyoa/api/v1/security/pkce/random-keys` generates PKCE pairs |
| Webhook signature verification | 🫙 | `X-ZEvent-Signature` header constant, `mac=` construction, SHA256 usage — implements Zalo's webhook MAC verification |
| Webhook event listeners | 🫙 | `ZaloOAUserFollowListener`, `Unfollow`, `SendMessage`, `AdminSendMessage`, `JoinGroup`, `LeaveGroup` — handles follow/unfollow/message/group events; `event_name`, `user_send_text` constants |
| Follower sync | 🫙 | `fetch oa user ids, offset: {}, limit: {}`, `fetched {} user ids` — paginated pull of the OA's follower list with per-user detail fetch; admin route `POST .../fetch-all-followers` |
| Media upload to Zalo | 🫙 | upload endpoints for file/gif/image with media-type mapping (`AUDIO/AVATAR/DOCUMENT/FILE/FONT/IMAGE/VIDEO`); platform media integration (`MediaService.getMediaById` — reuses platform media library as the asset source) |
| Phone-number-aware user records | 🫙 | `phone`, `user_is_follower` constants; `oa_users` table has `phone_number` column |

### Messaging machinery (runtime-verified routes)

| Feature | Status | Evidence |
|---|---|---|
| `POST /ezyoa/api/v1/oa-services/{code}/send-message` | ✅ route registered | free-form OA message send |
| `POST .../send-notification` | ✅ route registered | templated notification (ZNS-shaped) |
| `POST .../send-extension-message` | ✅ route registered | extension messages |
| `POST .../send-task-list-message` | ✅ route registered | task-list interactive messages |
| `GET .../message-response-scenarios/{scenarioName}/parameters-template` | ✅ probed → `200 {}` | scenario-driven auto-response system — parameterized message templates per scenario |
| Notification template CRUD | ✅ routes registered | `/ezyoa/templates` UI + `GET/PUT .../notification-templates/{id}`; table `ezyoa_oa_notification_templates` maps internal `template_id` → provider-side `oa_template_id` + `parameters` — **this is the ZNS template management layer** |
| `POST .../users/{oaUserId}/send-fake-webhook-text-message` + `send-fake-webhook-scenario-message` | ✅ routes registered | **built-in webhook simulation for dev/testing** — test the inbound pipeline without real Zalo events |
| Customer-service staff assignment | ✅ routes registered | `POST/DELETE .../customer-service-staffs` — route OA conversations to staff |
| OA-user ↔ platform-user linking | ✅ routes registered | `POST .../users/{oaUserId}/add-user`, `DELETE .../remove-user`; `oa_users.user_id` column |

### Webhook ingress (runtime-verified)

| Feature | Status | Evidence |
|---|---|---|
| `GET/POST /api/v1/oa/{code}/webhook` | ✅ | anonymous-accessible; unknown service code → `404 {"oaService":"notFound"}`. GET is the verification handshake shape (Zalo webhook registration), POST receives events. **No bearer auth** — security is by webhook-signature MAC verification per provider (Zalo: `X-ZEvent-Signature`), standard for provider webhooks |
| `GET /oa/{code}/auth-callback` | ✅ route registered | OAuth consent callback — the OA authorization flow completes here |

### What ezyoa does NOT do / gaps

| Gap | Evidence |
|---|---|
| ZNS template **approval** is external | template CRUD stores the mapping to provider-side `oa_template_id`; approval happens in Zalo's own OA admin — the plugin cannot approve templates, only reference approved ones |
| No SMS fallback logic in scanned classes | fallback orchestration (ZNS→SMS) is a composition task, likely via ezymail/ezymarketing or custom logic — not built-in |
| Rate-limit handling unverified | no rate-limit/retry constants found in scanned Zalo service; behavior under Zalo's 100/2000 rpm limits untested — needs live testing (folded into OQ-34's research backlog) |
| Messenger/Telegram depth unverified | providers exist as options; implementation depth not analyzed in this pass (Zalo prioritized) |

## Entity model

From `information_schema` on the sandbox (migrations confirmed in `ezy_run_script_histories`: `scripts.sql`, `users.sql`, `notification_templates.sql`, `alter_tables_1.sql`, + 4 alters including `add_handing_service` [sic], `add_notification_channel`, `add_admin_id`).

**`ezyoa_oa_service_settings`** — one row per configured OA connection:
`id` PK · `oa_service_code`/`oa_service_name` (UNIQUE) · `oa_service_app_uuid`/`oa_service_app_id` · `oa_service_version` · `oa_service_url`/`oa_service_api_url` · `logo_image_id`/`banner_image_id` · **`client_key`** · **`code_verifier`/`code_challenge` (PKCE)** · **`notification_channel`** · **`handling_service`** (ZALO/ZALO_SANDBOX/MESSENGER/TELEGRAM_BOT) · `status` · timestamps.

**`ezyoa_oa_users`** — follower/user records per OA:
`id` PK · `service_code` · `oa_user_id` (provider-side id) · **`user_id` (linked platform user)** · `admin_id` · `display_name` · **`phone_number`** · `email` · avatar fields · `status`.

**`ezyoa_oa_notification_templates`** — template registry:
`service_code` + `template_id` + **`oa_template_id` (provider-side)** + `parameters` — the mapping layer between internal notification logic and approved ZNS templates.

**`ezyoa_oa_user_messages`** / **`ezyoa_oa_user_message_channels`** — message log and per-user channel routing (`response_template` per message — scenario auto-response linkage).

## Integration surfaces

### Admin APIs — all under `/ezyoa/api/v1/` (plugin-prefixed, same mount correction as ezypayment)

OA-service lifecycle: `GET/POST /oa-services[/add]` · `PUT /{code}` · `PUT /{code}/activate|deactivate` · `PUT /{code}/set-as-default` · `POST /{code}/fetch-all-followers`.
Messaging: `POST /{code}/send-message` · `send-notification` · `send-extension-message` · `send-task-list-message`.
Users: `GET /{code}/users[/search]` · `POST/DELETE .../users/{oaUserId}/add-user|remove-user` · `GET /users/{userId}/oa-chat-messages`.
Staff: `POST/DELETE /{code}/customer-service-staffs`.
Templates/scenarios: `GET/PUT .../notification-templates/{id}` · `GET /message-response-scenarios/{scenarioName}/parameters-template` · `PUT /settings[/scenarios]`.
Security: `POST /security/pkce/random-keys`.
Dev tools: `POST .../send-fake-webhook-text-message` / `send-fake-webhook-scenario-message`.

### Web lane

`GET/POST /api/v1/oa/{code}/webhook` — provider webhook ingress (anonymous, signature-verified). `GET /oa/{code}/auth-callback` — OAuth consent completion.

### Events

✅ artifact-verified 2026-12-10: listener classes exist for Zalo webhook events (follow/unfollow/message/group). `AdminPaymentConfirmationNotificationEventHandler` consumes exactly `ecommerce_payment_confirmation_notification`, reads content template type `LETTER` name `payment_confirmation`, uses the configured default OA service, resolves the internal `userId` to a linked OA user, routes through ezyarticle template translation, so active content types execute if configured, and catches/logs provider-send exceptions. This means business events can trigger OA notifications, but delivery failure is not a durable retry queue.

### Composable behaviors

- **Depends on** ezysupport + ezychat + ezyarticle (declared) — OA conversations surface through ezychat channels; ezysupport likely provides the customer-service workflow; ezyarticle the template content infrastructure.
- **The payment-confirmation connection**: with ezypayment firing `OrderActionEvent(APPROVED)` and ezyoa shipping payment-confirmation notification handlers, the `order paid → ZNS to customer` flow is configuration + template approval, not development. This is the composition that replaces most of the notification-build estimates in infrastructure-vietnam.md.
- **notification_channel column** on the service settings suggests per-service routing of notifications through different channels — verify exact semantics when composing.

---

## Programmatic surface — calling ezyoa from another plugin (official docs 12/13, mirrored)

This is the developer-consumption contract, from the mirrored official docs (`official/ezyoa/12-...md`, `13-...md`) — artifact-official, not yet dev-verified end-to-end (needs a configured OA service).

**Entry points:** `AdminOAServiceManager` (admin plugin runtime) / `WebOAServiceManager` (web runtime), both extending `OAServiceManager` with `getOAServiceByCode(String serviceCode)` → `org.youngmonkeys.ezyoa.service.OAService`. Service-code lookup must currently be treated as **case-sensitive for cloned services** (2026-12-10 correction: exact clone storage/settings lookup contradict the broader official wording; mixed-case runtime behavior remains unresolved); services can be **cloned configurations** on top of another handling service (multiple Zalo OAs on one implementation). Returns `null` when no implementation/config exists — callers must null-check. Consumer plugins depend on `ezyoa-sdk` + `ezyoa-{admin,web}-plugin` jars via system-scope references into `${ezyplatform.home}/{admin,web}/plugins/ezyoa/lib/`.

**The two-ID-spaces trap (documented officially):**

| Method | Recipient identifier | Meaning |
|---|---|---|
| `sendMessage(recipientId, msg)` | `String recipientId` | **OA-platform id** (the Zalo/Messenger user id), NOT the internal Ezy user id |
| `sendTemplatedMessage(userId, type, name, params)` | `long userId` | **Internal EzyPlatform user id** — ezyoa resolves the linked OA account itself |
| `sendTemplatedNotification` (internal template) | `long userId` | internal user id |
| `sendTemplatedNotification` (OA template mode) | `String recipientId` | OA id **or phone number** — this is the ZNS send-to-phone capability |

Passing `String.valueOf(userId)` as a `recipientId` is an explicit documented anti-pattern.

**Method surface on `OAService`:**

- `sendMessage(recipientId, message)` — simplest form; defaults: API transport, no actor tracking, returns the raw provider response object.
- `sendMessage(byAdminId, byUserId, transportType, recipientId, message)` — full form with actor attribution (for audit) and transport selection.
- `sendMessage(..., medias)` — media attachments as `List<Map<String,Object>>` (e.g. `{type: image, fileName, filePath}`); media semantics are provider-dependent.
- `sendTemplatedMessage(userId, templateType, templateName, parameters)` — resolution chain: user → linked OA account → sender for (`serviceCode`, `templateType`, `templateName`) → merge params + user info → render template → send. Returns `void`; **throws exceptions directly to the caller** (unlike event-handler sending which aggregates into result maps).
- `sendMessageToUsers(..., recipientIds, ..., options, failedRecipientIds)` — multi-recipient; result model exposes `getSuccessCount()`/`getFailureCount()`; `failedRecipientIds` is an output collection (pass `null` to skip).
- `sendMessageToAllUsers(message, options)` — broadcast; result exposes `getTotalSend()`/`getSuccessCount()`/`getFailureCount()`. Official guidance: **do not call inside a long-running HTTP request** when recipient counts are large; respect OA-platform rate limits.

**Transport types:** `OAMessageTransportType.API` (direct OA-platform API) vs `OAMessageTransportType.EXTENSION` (routed through the **EzyConnector Chrome extension** — the browser acts as the sending channel, per docs 10/11). EXTENSION is the workaround for merchants **without Zalo Open API approval** — but requires the extension installed + environment configured; the short `sendMessage(recipientId, msg)` form always uses API.

**Options:** `SendOAMessageToAllUsersOptionsModel.builder().sendToAccountsConnectedToUser(true)` — broadcast can target OA accounts that are linked to platform users only.

**Inbound automation (doc 13):** implement `org.youngmonkeys.ezyoa.scenario.OATextMessageResponseScenario` and register as a singleton in the correct runtime. ezyoa handles verification, service identification, OA-user lookup/creation, conversation-channel storage, and reply sending — **the plugin scenario only builds the `OAResponseMessageModel`**. Scenarios fire only when: the webhook event is a user text message, auto-response is enabled, the OA service allows it, and the configured scenario name matches `getName()`.

**Error-handling contract:** direct `OAService` calls throw exceptions to the caller (no aggregation, unlike the event-handler path). Callers own logging/retry/business-error translation. Official guidance: never leak raw OA responses or exceptions through public APIs (they may contain technical or sensitive data).

**Dev-verification status of this surface:** ❓ partially exercised only with fake provider fixtures in 2026-12-10. The server-side resolution and validation defects above are runtime-verified, but real provider delivery, EXTENSION transport, rate limits, correct-signature happy paths, and mixed-case cloned-service lookup remain unverified.

## Known gaps + open questions

- End-to-end Zalo verification requires a real Zalo OA + approved app (external dependency — OQ-34 research backlog covers pricing/limits). What is verified here: the integration is genuinely Zalo-shaped, complete, and configuration-driven.
- **Programmatic surface (OAService manager) end-to-end resolution chain** — templated-message user→OA-account resolution and EXTENSION transport fallback unverified on sandbox (see the programmatic-surface section; cheapest path: configure a ZALO_SANDBOX service and call `sendTemplatedMessage` for the seeded test user). Registered here as a named gap; fold into the next sandbox verification pass.
- Follow-up inbound-message enum crash needs upstream repair before relying on auto-response/conversation storage.
- Webhook replay/dedupe unresolved; no scanned path checks `external_message_id`, but runtime replay is interrupted by the enum defect.
- Real-provider delivery, rate limiting, retry, PKCE/Messenger OAuth, correct-signature happy paths, and provider webhook freshness protection are unverified.
- Migration runner ordering/fresh-install behavior for legacy alter scripts remains unresolved.
- Zalo/Messenger/Telegram provider-depth evidence is artifact-only; no real provider account was used.

## Evidence log — 2026-11-30

1. Installed ezyoa 0.4.3 via container CLI + dependencies ezysupport 0.6.3, ezychat 0.3.9; activated admin+web lanes; restart; admin 200.
2. Migrations verified: 5 ezyoa tables present; 8 migration scripts in history.
3. `/ezyoa/oa-services/add` form: `handlingService` select = exactly MESSENGER/TELEGRAM_BOT/ZALO/ZALO_SANDBOX (HTML evidence saved).
4. Route inventory extracted from admin-server.log / web-server.log (all tables above).
5. `GET /ezyoa/api/v1/oa-services` with admin bearer → `200 {"items":[]...}`.
6. `POST /api/v1/oa/test/webhook` anonymous → `404 {"oaService":"notFound"}` (no 401 — signature-verified public ingress).
7. Bytecode constant-pool analysis of `ZaloOAService` (sdk 0.4.3): Zalo Open API v3 endpoints, ZNS template endpoint `business.openapi.zalo.me/message/template`, OAuth v4 + PKCE, `X-ZEvent-Signature` MAC verification, follower pagination, media upload — all findings labeled 🫙 above.
8. Jar class inventory: 12 Zalo web classes + 11 sdk classes, 6 webhook-event listeners, 4 message sender types.

[Back to the plugin index](README.md)
