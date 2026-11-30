# Deep integration — EzyMail + EzyMarketing (outbound communication)

How to send templated email through EzyMail and run automated marketing campaigns
through EzyMarketing — both reusing them *in* your plugin and extending them.
Distilled from marketplace docs (ezymail 0.3.4, ezymarketing 0.3.8).

---

## Part 1 — EzyMail: the templated-mail pipeline

### What it gives you

Deliverability-aware, templated, observable email: multi-provider delivery (SMTP,
Gmail API, MS Graph, Mailgun, SES, Mandrill, Sandbox), template management
(Thymeleaf, parameterized), send history with per-message status, open/click
tracking, unsubscribe management, mailboxes (shared or per-user), test sends,
bulk resend. VI + EN admin UI.

### Depend on it

```
dependencies=ezymail
```

### Reuse it — the canonical "send an email" recipe

The central integration pattern. EzyMail is **event-driven, not request-driven**.

**Step 1: register your template** (lowercase_underscore name, `contentType=THYMELEAF`,
parameters JSON listing your variables; add `"user": true` if you want the recipient
auto-injected).

**Step 2: fire the templated-mail event** from your plugin with: template name,
recipient address(es), parameter values, optional attachments/replyTo.

**Step 3: EzyMail handles everything** — template resolution (web vs admin lane),
parameter validation, Thymeleaf rendering, subject resolution, provider selection
(fallback/default), deliverability checks, delivery, status recording.

```java
// In your plugin — fire the event. The event NAME is now known
// (ezymail_send_templated_mail — see the verified facts below); only the exact
// in-process event CLASS name still needs verification against ezymail-sdk-0.3.4.jar.
// The event is consumed by SendTemplatedMailEventHandler (or its lane subclass)
```

> **Verified event facts (2026-11-30, see [../ezymail.md](../ezymail.md))** — the
> event name is **not** unpublished. There are two trigger paths:
>
> - **In-process (Java):** your plugin fires the typed event object, consumed by
>   `SendTemplatedMailEventHandler` (lane subclass). The exact event *class* name
>   still needs verification against `ezymail-sdk-0.3.4.jar`.
> - **External (system-event bridge):** fire event name **`ezymail_send_templated_mail`**
>   at `POST /graphql/api/v1/system-event` (admin lane) after whitelisting it via
>   `PUT /graphql/api/v1/settings` (`allowingHandlingSystemEventNames`). Verified
>   end-to-end 2026-11-30 — renders `${var}`, logs SENT. **Critical caveat (OQ-33):**
>   the bridge carries raw JSON, not typed objects — use strings+parameters-only
>   payloads; typed fields (email objects, numeric ids) die on ClassCastException.
>   The direct-compose `POST /send` REST path is **broken in 0.3.4** (500 NPE) —
>   do not rely on it.

**The `"user": true` trick** — if your template parameters JSON includes
`{"user": true}`, EzyMail auto-resolves the recipient's user record into the template
context. You don't need to pass user fields individually.

**Template variable availability:**
- `${contentId}` and `${toEmail}` — always auto-available
- Declared parameters — validated on send, mapped into context
- Auto-injected `user` object — when `"user": true` in parameters

**Read mailboxes and history** — bulk resend API (v0.3.1+), history/action APIs,
pagination services.

### Extend/customize it (outward)

1. **Custom mail provider** — model on `GmailApiMailDeliveryService`, register as a
   singleton. The `MailDeliveryServiceManager` resolves `MailDeliveryService`
   implementations by name. Providers are discovered automatically.
2. **Template types** — register custom types beyond the built-ins.
3. **New mailbox types** — extend mailbox resolution.
4. **Admin configuration** — provider settings, templates, tracking toggles are
   all admin-configurable without code.

### Mechanisms you should understand

**Template resolution:** the lane (web vs admin) is determined by the event handler
subclass (`AdminSendTemplatedMailEventHandler` vs `WebSendTemplatedMailEventHandler`).
The template name is the lookup key. Rendering is Thymeleaf with the full parameter
context.

**Tracking:** open tracking injects a pixel `<img src="/ezymail/api/v1/mail/read?contentId=X">`.
Click tracking rewrites links through `/mail/click?contentId=X&url=...`. **Open
tracking is approximate** — many clients block remote images, and Apple Mail Privacy
Protection pre-loads images causing false opens. Do not use open rates as definitive.

**Unsubscribe:** per email+template pair, stored in `ezymail_unsubscribed_emails`.
**Unsubscribe is unreliable for multi-recipient sends** — a single unsubscribe link
applies to the template globally, not per recipient. Use per-recipient sending when
unsubscribe compliance matters.

**Personalization constraint:** if you use per-user personalization (discount codes,
user-specific links), you **must** send per recipient (not multi-recipient) — otherwise
all recipients see the first user's data.

### Gotchas

| Trap | Consequence |
|------|-------------|
| Empty SMTP host | Silent SEND_ERROR — no exception, just a failed status in history |
| Multi-recipient + unsubscribe | Single unsubscribe affects template globally |
| Multi-recipient + personalization | All recipients see the same (first) user's data |
| Queue full | Status QUEUE_FULL — mail not sent, no auto-retry |
| Open tracking | Approximate — false positives/negatives |
| No idempotency | Firing the same event twice sends the email twice |

### Version notes

**0.3.4** (2026-11-26): Thymeleaf 3.1.7 "Set As" fix + EzyArticle 1.5.8. 0.3.1
added bulk resend, history/action APIs, pagination. **Actively maintained.**

---

## Part 2 — EzyMarketing: automated campaigns

### What it gives you

A workflow-driven marketing automation engine: campaigns → participant segments
(static or dynamic via SQL/JPQL) → workflows → steps → runs → per-user execution.
Also conversion-event intake (public API + in-process event bus), short URL tracking,
personalized feeds. **Does NOT send mail itself** — it fires events that EzyMail
consumes.

### Depend on it

```
dependencies=ezymarketing
```
**Heavy closure** — pulls in ecommerce + ezyarticle + ezymail + ezysupport. Verify
on your project before depending.

### Reuse it — campaign automation recipes

**The workflow engine hierarchy:**
```
Campaign
  └─ Participant Segment (static list OR dynamic via fetch script)
       └─ Workflow
            └─ Steps (ordered, each has a handler)
                 └─ Run (ONE_TIME / LOOP / CONTINUATION)
                      └─ Per-user execution (batched, max 100/cycle)
```

**Dynamic participant segments** — SQL/JPQL fetch script with `?0` page-token param:
```sql
SELECT id, user_id, email FROM ezy_users WHERE status = 'ACTIVE' AND id > ?0 ORDER BY id
```
Row shape: `[lastId, userId, email]` — `lastId` drives pagination.

**Send an email to one user** — use handler `AdminSendEmailToOneUserWorkflowHandler`
(technical name `send_email_to_one_user`). Step params JSON needs `mailTemplateName`.
EzyMail handles the actual delivery.

**Send product-rating email** — `AdminSendProductRatingEmailToOneUserWorkflowHandler`
needs `productCode` in params. Injects `ratingLink` = `{webUrl}/ezyrating/user-ratings/products/{productCode}?fromUserUuid=`. **Do not pass locale as a JSON string**
in the params — it's handled internally.

**Custom logic** — `AdminJavascriptWorkflowHandler` executes arbitrary JavaScript
per step. For real custom handlers, register your own implementation (the designed
extension point — handlers are name-keyed).

**Conversion events:**
- Public API: `POST /ezymarketing/api/v1/conversion-events/add` (unauthenticated —
  use for tracking pixels/forms)
- In-process: fire conversion events through `AddConversionEventEventHandler`
  (both web and admin lanes exist). Payload schema undocumented — inspect SDK.

**Short URL tracking:** `CreateShortedUrlEventHandler` creates trackable short URLs.
Use in campaigns for click attribution.

### Extend/customize it (outward)

1. **Custom workflow handlers** — THE designed extension point. Implement and register
   a handler with a unique name; it appears in the step type dropdown. Handler
   receives step params JSON + user context.
2. **Domain event feeding** — the ERP-contract event handlers demonstrate the
   pattern: your plugin fires domain events, EzyMarketing handlers convert them
   into workflow actions.
3. **Campaign templates** — create reusable workflow templates (task plugin
   integrates here for campaign-linked issue creation).

### Gotchas — the operational reality

**The #1 trap: nothing happens silently.** Everything must be ACTIVATED in four
places simultaneously:
1. Campaign status
2. Workflow status
3. Step status
4. Run status

Plus **~11 background processors** in EzyMarketing → Settings must all be running.
If any one is stopped, that piece of the pipeline silently does nothing. There is
no error, no log warning — just absence of action.

**100-participant batch cap per cycle** — each processor cycle processes at most
100 participants. Large segments take multiple cycles. This is a throughput
consideration, not a bug.

**LOOP vs CONTINUATION runs:**
- `LOOP` — re-sends to everyone in the segment every cycle (dangerous for email)
- `CONTINUATION` — sends only to new participants since last run (use this for
  once-per-user campaigns)
- `ONE_TIME` — sends once to all current participants

### Version notes

**0.3.8** (2026-11-26): Thymeleaf 3.1.7 compat. 0.3.4 was a **feature release** —
personalized feeds, workflow triggers, enrollment rules, exit conditions.
**Actively maintained with recent feature additions.**

---

## The shared boundary

```
EzyMail       = transport + templates + tracking (the "how" of sending)
EzyMarketing  = automation + segmentation + timing (the "when/who" of sending)
```

Standard pairing: `dependencies=ezymail` (always) + `dependencies=ezymarketing`
(only if you need campaign automation — heavy closure).

**The integration chain:**
```
Your plugin fires templated-mail event
  → EzyMail renders + delivers + tracks
    → OR: EzyMarketing workflow fires send_email_to_one_user step
      → EzyMail renders + delivers + tracks
        → Conversion event fired back to EzyMarketing
          → Workflow enrollment/exit decisions
```
