# ezymail

Transactional email: templates, delivery tracking, multi-provider delivery services.

- **Marketplace version on core 1.6.1:** `0.3.4` · **Verified:** 2026-11-30 on sandbox (dep ezyarticle).
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Send API | ✅ route | `POST /ezymail/api/v1/send` — the transactional send endpoint; `POST /save` (draft), `POST /mails/resend` |
| **Six delivery-service providers** | ✅ routes | dedicated settings endpoints for **SMTP, Gmail API (with full OAuth2 flow: authorization-url generation + callback), Mailgun, Mailchimp API, Microsoft Graph API, AWS Simple Email Service** — plus a **sandbox** delivery service for testing. `PUT .../settings/mail-delivery-services/{code}/set-as-default`, `POST .../send-test-mail` |
| Delivery tracking | ✅ routes | `GET /mails`, `/{mailId}/histories`, `/{mailId}/actions` — per-mail action/event history |
| Spam marking workflow | ✅ routes | `PUT /mails/{mailId}/mark-as-spam`/`unmark-as-spam` — ops tooling for reputation management |
| Templates | 🫙 | template CRUD per original scan; the correct API path this pass: templates managed through `/ezymail` UI lanes (the `/api/v1/mail-templates` probe returned the HTML error page — exact API path unverified, routes show `/save` and template support through other lanes) |
| Scale | measured | 30 admin API routes, 45 total, 6 tables |

## Integration surfaces

30 admin API routes under `/ezymail/api/v1/`. Any external system can trigger templated sends with a system-account token (integration Pattern A). Gmail API OAuth2 means zero-password Gmail delivery; SES/Mailgun/Mailchimp cover the standard production spectrum; the **sandbox delivery service** is the correct target for dev/testing.

## Known gaps

- **Empty-SMTP silent failure risk** flagged in infrastructure-vietnam.md §8.6 stands: no evidence of a startup health-check that warns when mail is unconfigured. Verification of what happens on send-with-no-provider: unverified (queued? error? silent drop?) — operationally important, cheap to test.
- Exact mail-templates API path unverified.

## Evidence log — 2026-11-30

1. Route inventory from live admin-server.log — all routes cited above.
2. `GET /ezymail/api/v1/mail-templates` → HTML error page (path correction noted).

[Back to the plugin index](README.md)
