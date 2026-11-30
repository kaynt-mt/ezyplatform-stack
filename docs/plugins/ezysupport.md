# ezysupport

Support infrastructure: contact forms, FAQs, recruitment — **plus a surprising infrastructure-management layer** (nginx, certbot/SSL, crontab, domain settings).

- **Marketplace version on core 1.6.1:** `0.6.3` · **Verified:** 2026-11-30 on sandbox.
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Contact-us system | ✅ routes | `contact-us` (8 routes) + `contact-methods` CRUD (10) — the classic contact-form pipeline |
| FAQs | ✅ routes | 12 routes |
| Recruitment module | ✅ routes | 10 routes — job postings/applications |
| **Settings/i18n messages management** | ✅ routes | `settings` (32 — largest family) + `admin/messages` GET/PUT + `search-keys` — **runtime-editable UI messages** (the mechanism ezy-i18n syncs against) |
| **⚠️ Infrastructure management surface** | ✅ routes | `nginx` (16 routes!), `certbot` (6: install, per-domain SSL issue/check), `crontab` (6), `domain-settings` (14) — **this plugin can manage the host's reverse proxy, SSL certificates, and cron**. This is far beyond "support content" — it is a host-administration surface with major security implications (see below) |
| Social networks config | ✅ routes | 14 routes |
| Templates | ✅ routes | 14 routes |
| Scale | measured | **93 admin API routes — the second-largest admin API surface in the ecosystem**, 3 tables (most state lives in settings/messages rather than custom tables) |

## Security note — read before installing anywhere

The nginx/certbot/crontab/domain routes mean ezysupport is effectively a **host-control-plane plugin**. Any admin token with ezysupport feature permissions can potentially reconfigure the reverse proxy, issue certificates, and schedule cron jobs. For multi-admin instances: verify role granularity for these features before granting ezysupport access (links to OQ-007). Whether these routes actually execute host commands inside the Docker container (or are inert there) is unverified — but the API surface exists and must be treated as live.

## Integration surfaces

93 admin API routes under `/ezysupport/api/v1/`. The contact-us pipeline is the customer-facing piece; the i18n messages API is what the ezy-i18n skill syncs; the infra routes are for single-owner self-hosted instances.

## Evidence log — 2026-11-30

1. Route families counted from live admin-server.log: settings 32, nginx 16, templates 14, social-networks 14, domain-settings 14, faqs 12, recruitment 10, contact-methods 10, contact-us 8, web 8, crontab 6, certbot 6, admin 6, help 4 = 93 API routes.
2. `GET /ezysupport/api/v1/contacts` → HTML error page (path correction: correct family is `contact-us`/`contact-methods`).

[Back to the plugin index](README.md)
