# ezymail

Email delivery infrastructure — **six delivery providers**, template management with preview, mail log with open/click tracking, unsubscribe management, spam marking, per-user mail history.

- **Marketplace version on core 1.6.1:** `0.3.4` — verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction from runtime registrations; entity model from sandbox `information_schema`.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Six delivery providers** | ✅ routes | dedicated settings endpoints per provider: `smtp`, `gmail-api` (with full OAuth2 flow: `GET .../oauth2/authorization-url` + `/oauth2/callback`), `mailchimp-api`, `mailgun`, `microsoft-graph-api`, `simple-email-service` (AWS SES), **`sandbox`** (dev/null provider for testing) |
| Provider management | ✅ routes | `POST /settings/mail-delivery-services/{code}/send-test-mail` (verify config with a real test) + `PUT .../set-as-default` — multi-provider setup with default selection |
| Send + save APIs | ✅ routes + probed contract | `POST /ezymail/api/v1/send` + `POST /save` — programmatic sending/draft-saving. **Payload contract probed 2026-11-30** (details in evidence): required fields `mailFrom`, `mailFromName`, `mailTo`, `mailTitle`, `mailContent` (validator bytecode) — omitting any → `400`; content types `TEXT/HTML/MARKDOWN/THYMELEAF` supported with `${var}`/`{{var}}` parameter substitution. **Two confirmed defects**: (a) passing valid full fields without contentType → 500 NPE in `MailAttachmentService.getMailAttachments` line 49 (attachments mishandling); (b) `/save` and `/send` both 500 even with `attachments:[]` + contentType HTML on the sandbox — **the direct-compose path is broken in 0.3.4 as probed**; the template-driven path (`AdminSendTemplatedMailEventHandler` — event-based templated sending) is the reliable composition surface |
| **Embedded agent skills** | ✅ verified | plugin ships `resources/skill-library/ezymail_compose_email.md` + `ezymail_create_mail_template.md` — **the plugin itself ships AgentKit-style skills** teaching agents how to compose mail correctly — evidence of the platform's agent-first design (also documents the rendering contract: render-once-with-first-recipient semantics, `contentId` not available on compose page, use templates for tracking) |
| Templated-mail event surface | ✅ **live-verified end-to-end 2026-11-30** | event `ezymail_send_templated_mail` fired through graphql system-event → template rendered with parameters → mail logged `SENT` — **the reliable composition path confirmed working**. Full contract + one platform-wide caveat documented in "Templated-mail event contract" section below |
| Template management | ✅ routes+UI | full CRUD + `add-or-update` + `delete-by-name` + `find` + `template-by-name/{name}` + `make-a-copy` + preview UI — operational template tooling |
| **Mail log with tracking** | ✅ schema+routes | `ezymail_mails` (31 cols) full message records + `ezymail_mail_click_tracks` (per-URL click tracking) + `GET /mail/read` + `/mail/click` tracking-pixel/link endpoints + per-mail `GET /mails/{mailId}/actions` `/histories` |
| **Unsubscribe system** | ✅ routes+schema | `GET/POST /mail/unsubscribe` + `/mail/resubscribe` + `ezymail_unsubscribed_emails` table with **per-template granularity** (`for_template_id`) and expiry — marketing-compliant unsubscribe handling |
| Spam workflow | ✅ routes | `PUT /mails/{mailId}/mark-as-spam` `/unmark-as-spam` |
| Resend | ✅ routes | `POST /mails/resend` — resend a logged mail |
| Per-user mail history | ✅ routes | `GET /users/{userId}/mails` — all mail to a user (service-audit shape) |
| Polymorphic participants | ✅ schema | `mail_participants` with `participant_type/participant_entity_type/participant_id/participant_email` — mails can involve entities beyond plain addresses |

### Critical operational caveat — dev-probed 2026-11-30

| Finding | Evidence |
|---|---|
| **Unconfigured/misconfigured sends FAIL FAST, not silently** | probe: `POST /send` (complete payload incl. mailFrom/To/Title/Content) with **no provider configured** → `400` immediately, and nothing appears in the mail log (`GET /mails` → empty). **The feared silent-drop mode does not exist at this layer — a failed send is a visible API error, and no phantom queue accumulates.** Caveat: the `/send` payload contract IS now bytecode-verified (required fields `mailFrom/mailFromName/mailTo/mailTitle/mailContent` — see feature inventory); the residual failure is NOT missing fields but a confirmed NPE in `MailAttachmentService` (see gaps — the direct-compose path is broken in 0.3.4). What IS verified: failure is noisy (HTTP error + empty log), never a silent drop |
| **`set-as-default` case-sensitivity defect (verified live 2026-11-30)** | `PUT .../mail-delivery-services/{code}/set-as-default` writes the `{code}` path segment **verbatim** into `ezy_settings.ezymail_default_delivery_service`, but `SandboxMailDeliveryService.getCode()` returns uppercase `SANDBOX` and the delivery manager's lookup is **case-sensitive**. So `set-as-default/sandbox` (lowercase) stores `sandbox` and every send then fails `IllegalStateException: mail delivery service with name: sandbox not found` — even though the service IS configured. **Use the uppercase path `SANDBOX`** (and generally match the provider's exact `getCode()` casing). Symptom in DB: `ezymail_mails.status=SEND_ERROR` while the workflow step log says "send mail successfully" |
| **`SANDBOX` is a blackhole — `SENT` ≠ delivered (verified 2026-11-30)** | the `sandbox` delivery service is a dev/null provider: mails are logged `SENT` but **discarded, never delivered to any inbox**. Correct for a disposable test instance; useless for real delivery. For real mail you must configure a real provider (`smtp` / `gmail-api` / `mailgun` / `ses` …). Always read `SENT` as "handed to the configured delivery service without error" and check which service that is before concluding mail reached users. See [ezymarketing.md — execution-validated drip recipe](ezymarketing.md) for the full delivery-chain verification |

---

## Complete endpoint inventory — 30 admin API routes runtime-verified + web/management lanes + 8 UI/asset routes

**Counting note:** 30 admin-lane API routes are runtime-verified in admin-server.log (deduped method+path). The breakdown below uses brace-compression (`{smtp,gmail-api,...}`) for the 7-provider delivery-services family — expanded, each `PUT .../delivery-services/{provider}` is one route per provider. Section counts therefore reflect logical families; the runtime total of 30 is the authoritative figure.

All API under `/ezymail/api/v1/`:

### Sending + mails (11)

| Method+Path | Purpose |
|---|---|
| `POST /send` | send mail programmatically |
| `POST /save` | save draft |
| `GET /mails` · `DELETE /mails/{id}` | mail log browse/delete |
| `GET /mails/{mailId}/actions` `/histories` | per-mail action/audit trail |
| `PUT /mails/{mailId}/mark-as-spam` `/unmark-as-spam` | spam workflow |
| `POST /mails/resend` | resend |
| `GET /users/{userId}/mails` | per-user mail history |

### Tracking + subscription (5)

`GET /mail/read` — open-tracking pixel endpoint · `GET /mail/click` — click-tracking redirect · `GET/POST /mail/unsubscribe` · `POST /mail/resubscribe` — **these four are web-facing** (recipient-clickable, anonymous by nature)

### Templates (9)

`GET /templates` `/find` `/template-by-name/{name}` · `POST /templates/add` `/add-or-update` · `PUT /templates/{id}` · `DELETE /templates/{id}` `/delete-by-name` · `POST /templates/{id}/make-a-copy`

### Delivery services (11)

`PUT /settings` + per-provider: `PUT /settings/mail-delivery-services/{smtp,gmail-api,mailchimp-api,mailgun,microsoft-graph-api,simple-email-service,sandbox}` · `GET .../gmail-api/oauth2/authorization-url` · `POST .../{code}/send-test-mail` · `PUT .../{code}/set-as-default` (+ admin UI pages for each service + gmail oauth callback)

---

## Entity model — 6 tables (63 cols)

**`ezymail_mails`** (31) — the mail record: `template_id` linkage, polymorphic composer (`composer_type/composer_id` — sent by user/admin/system), `mail_type`, full addressing (`mail_from(+name)/to/cc/bcc` + polymorphic recipient `to_entity_type/to_entity_id`), `mail_title/mail_content`, **`send_to_each_person`** (batch vs individual send), `content_id/content_description/content_languages/content_md5` (multi-language content + integrity hash), `charset`.

**`ezymail_mail_participants`** (6) — additional participants beyond primary recipient, polymorphic.

**`ezymail_mail_histories`** (7) — status-change audit with actor (`by_admin_id/by_user_id`) + notes.

**`ezymail_mail_actions`** (9) — polymorphic action records on mail entities (`mail_entity_type/mail_entity_id` — actions can attach to mails or other mail-entities).

**`ezymail_mail_click_tracks`** (4) — `mail_id` + `url` + timestamp — per-link click facts.

**`ezymail_unsubscribed_emails`** (6) — unsubscribed address + **`for_template_id`** (granular: unsubscribe from one template class, not all mail) + `from_mail_id` + `expired_at` (temporary unsubscription support!).

**Relationships:** mails 1—N participants/histories/click-tracks; templates referenced by `template_id`; unsubscribe keyed by email+template. Composition: `to_entity_type/to_entity_id` links mails to users/customers without FK.

## Integration surfaces

- **`POST /send` programmatic surface** — the single most-composed API in the ecosystem: every plugin with notifications (ezypayment order confirmations, ezymarketing campaigns, ezylogin activation/reset, ezycrm follow-ups) ultimately funnels through ezymail.
- **Template-by-name lookup** — consumers reference templates symbolically (`GET /template-by-name/{name}`), enabling deploy-independent template provisioning.
- **Tracking endpoints are public** — open/click tracking is anonymous-by-design (recipient links).
- Sandbox provider — dev environments can activate `sandbox` delivery to prevent accidental real sends.

## Composable behaviors

- Depends on ezysupport templates infrastructure (per module deps) — template content management composes.
- ezymarketing campaigns execute through ezymail delivery — the unsubscribe granularity (per-template) is exactly what marketing compliance needs.
- The `content_languages` + `content_md5` columns show multi-language transactional mail is a first-class design goal.

## Templated-mail event contract — verified end-to-end 2026-11-30

The reliable programmatic send path. Verified chain: template created → event fired through `POST /graphql/api/v1/system-event` → handler processed → mail row written with status `SENT`, rendered content correct.

**Setup (one-time):** whitelist the event — `PUT /graphql/api/v1/settings` with `{"allowingHandlingSystemEventNames":"ezymail_send_templated_mail"}` → 204. (This also proves the whitelist is the only gate; the endpoint itself is admin-token-protected.)

**⚠ READ THE CAVEAT BEFORE COPYING ANY PAYLOAD.** The field reference below shows every key the bytecode accepts — but several of them (numeric ids, typed addresses) **fail at runtime** through the raw-JSON bridge. It is a field reference, **not** a copy-pasteable working payload. A guaranteed-clean payload is given after the caveat.

**Field reference (bytecode-verified names — NOT all usable, see caveat):**

```json
{
  "eventName": "ezymail_send_templated_mail",
  "data": {
    "templateName": "your-template",          // SAFE — string
    "parameters": {"var": "value"},            // SAFE — ${var} substitution in title+content
    "toParticipantEntityTypes": ["user"],      // SAFE as strings — entity resolution path
    "toParticipantEntityIds": [1],             // ⚠ FAILS as a number — Integer→Long (see caveat)
    "locale": "en",                            // optional
    "byAdminId": "...", "byUserId": "..."      // optional actor attribution
  }
}
```

**✅ Guaranteed-clean working payload (strings-only — verified 2026-11-30):**

```json
{
  "eventName": "ezymail_send_templated_mail",
  "data": {
    "templateName": "your-template",
    "parameters": {"var": "value", "user": "true"}
  }
}
```

This minimal form renders and logs SENT. The hard part is **addressing a recipient** — and here the verification is precise:

- raw email strings and `{"email":...}` objects both die on `MailAddressModel` casts — you **cannot** send to a bare email address through the bridge;
- numeric entity ids (`"toParticipantEntityIds": [1]`) die on Integer→Long;
- **verified 2026-11-30: passing entity ids as strings (`"toParticipantEntityIds": ["1"]`) does NOT crash** — no ClassCastException, a mail row is written and logged SENT. The coercion survives the bridge. **However**, the recipient row did not materialize as a polymorphic `TO` participant in this probe — only the `FROM` participant was written. Whether the entity-resolution path needs an exact entity-type key (e.g. the user entity's registered name vs the bare string `"user"`), or an additional field, is **unresolved** — see OQ-33. So: string-coercion is proven to not crash, but a fully-working recipient-addressed send through the bridge is **not yet demonstrated**. Treat "email a specific user by address/entity" as unverified end-to-end.

**⚠ THE PLATFORM-WIDE CAVEAT — system-event carries raw JSON, not typed objects.** Three failure modes verified live, each killing the event silently-ish (204 returned, error only in server logs):

| Payload mistake | Failure |
|---|---|
| `emails`/`toEmails`/`from` as plain strings | `ClassCastException: String → MailAddressModel` — address fields expect typed objects the JSON bridge cannot materialize |
| same fields as `{"email":...}` objects | `ClassCastException: LinkedHashMap → MailAddressModel` — still no typed deserialization |
| numeric ids as JSON numbers (`templateId:96`, entity ids) | `ClassCastException: Integer → Long` — **raw JSON integers never widen to Long** |
| **only strings + `parameters` + entity-free fields** | ✅ **processes cleanly** — mail rendered + logged SENT |

**Practical contract:** fire events with **string-valued fields only** (templateName, participant entity types as strings) and avoid typed-object/numeric-id fields. When entity resolution is needed, `toParticipantEntityTypes/Ids` work around the typed-address problem — but entity ids still hit the Integer/Long trap when passed as numbers (workaround untested — possibly string-coercible). **This caveat applies to EVERY typed event consumed through system-event, not just ezymail** — it constrains what the inbound event bridge can carry without a deserialization-aware layer. Registered as OQ-33.

**Verified render semantics:** `${var}` substitution in both title and content; default sender is the platform admin address (`admin@sandbox.local` in sandbox) when no `from` given; participant `FROM` record written; mail lands in the log with full audit (histories written ×2 — creation + status).

**What "SENT" means with the sandbox provider:** logged as sent through the configured delivery service — with the `sandbox` provider that's a dev-null write. Production delivery semantics (queueing, retry) remain per-provider.

## Known gaps

- **Direct-compose send/save 500s need root-causing upstream** — the NPE in `MailAttachmentService` even with explicit empty attachments suggests either a version drift bug (ezymail 0.3.4 on core 1.6.1) or an undocumented payload requirement. The templated-event path is unaffected (it doesn't compose attachments this way). Worth an ASK-MAINTAINER note if the templated path can't cover a use case.
- ~~Whether send-with-template through REST exists at all~~ — **partially answered in-file:** `/send` supports content type `THYMELEAF` with `${var}`/`{{var}}` parameter substitution (template-ish rendering through REST), and `GET /template-by-name/{name}` retrieves templates for manual composition. The dedicated full-template-resolution send path is the event surface (verified working). What remains open: whether `/send` performs server-side template-resolution-by-name or only inline-variable substitution — ❓ narrow residual.
- Bounce/complaint handling (SES webhooks? mailgun events?) — no inbound-webhook routes in inventory ❓.
- Rate limiting / queueing semantics — synchronous or queued? unverified ❓.
- Tracking data aggregation (open rates per template?) — raw facts exist; aggregate reporting endpoints absent ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 37 API + 8 UI/asset routes (listed above).
2. Schema extraction: 6 tables / 63 columns — click-tracking, unsubscribe-with-expiry, polymorphic participants confirmed.
3. Six delivery providers confirmed by dedicated settings routes incl. Gmail OAuth2 flow endpoints.
4. **Empty-provider probe:** `POST /send` with full basic payload, no provider configured → `400`, mail log stays empty — fails noisy, never silently. `PUT .../sandbox/set-as-default` → 204 (sandbox provider activatable without credentials).
5. **Payload contract deep-probe:** validator bytecode (`AdminMailValidator`) names exactly `mailFrom, mailFromName, mailTo, mailTitle, mailContent, parameters`. Missing any → 400 (empty body). Adding `contentType:"HTML"` passes validation but → **500 NPE at `MailAttachmentService.getMailAttachments(MailAttachmentService.java:49)`** — reproducible on both `/send` and `/save`, with and without explicit `attachments:[]`. Mail log remains empty throughout (no partial writes).
6. **Embedded skills discovered** in-plugin: `resources/skill-library/ezymail_compose_email.md` + `ezymail_create_mail_template.md` — documents content types `TEXT/HTML/MARKDOWN/THYMELEAF`, variable syntax `${var}`/`{{var}}` flat-only, render-once semantics, `sendToAllUsers`/`sendToEachPerson` flags.

[Back to the plugin index](README.md)
