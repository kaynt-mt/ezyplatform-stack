# Deep integration — ezysupport + ezycrm + task + meeting

How to reuse and extend the operational, CRM, project-management, and video-meeting
plugins. Covers both directions. Distilled from marketplace docs. **Important
caveat:** none of these plugins' public docs publish Java class/bean names —
integration happens through documented REST endpoints, link formats, admin
configuration hooks, or the plugin-dependency mechanism. Do not assume class names
without reading the plugin source.

---

## Part 1 — ezysupport: site operations + contact pipeline

The best-documented of the four (23 published docs). Version **0.6.3**.

### What it gives you

Contact inbox, FAQs, recruitment, content templates, web settings (branding,
head/footer injection), cookie consent, **generic captcha protection for any API**,
QR codes, domain/Nginx/SSL management, maintenance page, multilanguage editor,
indexed-data inspection.

### Reuse it in your plugin (inward)

**Recipe 1: Contact form in your theme/plugin page**
```
POST /api/v1/contact-us
Body: {
  "contactUsYourName": "...",      // required, ≤120 chars
  "contactUsYourEmail": "...",     // required, valid email
  "contactUsYourPhoneNumber": "...",// optional
  "contactUsSubject": "...",       // required, ≤300 chars
  "contactUsMessage": "..."        // required, ≤6000 chars
}
```
Returns `204` success; `400` per-field errors; `404` if contact feature disabled.
**Extra metadata fields** can be allow-listed in settings (comma-separated,
case-sensitive) — they land in the message record and notification email template.

**Recipe 2: Protect your plugin's APIs from bots (no coding)**
Admin → EzySupport → Captcha settings — tick your endpoints. Embed on pages that
call them:
```html
<script src="/ezysupport/js/captcha.js"></script>
```
Auto-attaches `X-Captcha-Token` to every fetch/XHR to protected APIs. Two providers:
proof-of-work (self-hosted) or reCAPTCHA v3.

**Recipe 3: FAQs** — manage in admin (question, display order, per-language,
HTML/text, draft/publish). Published FAQs render at `/faqs` if theme supports.

**Recipe 4: Content templates** — the template system (`ezy_content_templates` table)
backs emails, notifications, maintenance pages. Register custom template types via
settings.

### Extend/customize it (outward)

1. **Custom contact types** — settings accept custom types beyond built-in
   contact/recruitment/consultation. Your plugin's messages surface in the shared
   inbox.
2. **Head/footer injection** — inject custom CSS/JS/HTML into every website page
   (or admin page) without editing the theme.
3. **Additional domain metadata** — JSON-declared extra fields in domain settings.
4. **Override built-in pages** — replace `/contact-us`, `/faqs`, `/recruitments`
   in your theme; keep calling the same APIs.

### Gotchas

- Enabling captcha on an API **breaks all non-browser clients** (mobile,
  server-to-server) unless they supply `X-Captcha-Token`.
- Accepted metadata keys are case-sensitive; undeclared fields silently dropped.
- Disabling contact feature returns `404` (not `403`).
- Contact-user generator (background task bridging anonymous contacts → user
  accounts) must be manually started; runs only on the primary server.
- v0.6.3 fixed Thymeleaf 3.1.7 breakage — admin-UI-dependent plugins are sensitive
  to core template-engine upgrades.

---

## Part 2 — ezycrm: customer management

Version **0.6.3**, actively maintained. 12 published docs.

### What it gives you

Customer profiles (source, campaign, lead/lifecycle stage, revenue stats, portrait,
VIP, tags), user groups (communities/teams with roles/scores), events (registration,
sessions, check-in, participants), subscriber system with scheduled new-post
notification emails, extended data + metadata per customer.

### Reuse it in your plugin (inward)

**Recipe 1: Newsletter/subscribe capture (fully documented)**
```
POST /api/v1/ezycrm/subscribe
Body: {"email": "user@example.com"}
```
Returns `204` success; `403` if disabled; `400` for invalid input. Idempotent.
Creates a minimal archived user with `subscriber` role if email is new. **No
confirmation email, no spam protection** — add your own captcha/rate limiting.

**Recipe 2: Store per-customer integration data**
Use customer *extended data* (named key + value/number/decimal — user-visible) and
*metadata* (key + value + numeric value — technical/hidden) for sync IDs, campaign
codes, external references. Metadata keys that must be writable from web must be
allow-listed in CRM settings.

**Recipe 3: Events with ecommerce integration**
Create events in admin. Online events carry join-link + password. Paid registration
flows through Ecommerce products. Check-in desks generate short links.

**Recipe 4: New-post notifications**
Enable in settings + edit the template in EzyMail → Mail templates. Scheduler
batch-sends to all `subscriber`-role users. Nothing to build.

### Extend/customize it (outward)

- Hide unused customer fields per installation.
- Tags, VIP flags, customer-portrait statistics for segmentation.
- Custom roles/permissions per customer.

### Gotchas

- Subscribe API has no spam protection — add captcha via ezysupport.
- Event participant count `0` = unlimited.
- Metadata written from web requires explicit per-key admin allow-listing.

---

## Part 3 — task: project/task management

**Version 0.0.1** (first release, 2026-11-29). **No published docs.** Hard
dependency on ecommerce + ezymarketing.

### What it gives you

Jira-style admin-only project management: projects with keys, boards (Scrum/Kanban),
backlog/sprints/epics, issues (sub-issues, labels, links, comments, history,
watchers, outputs), releases, KPI metrics/plans (auto-incremented when linked
issues complete), EzyMarketing campaign linkage, keyword-indexed quick search.

### Integration surface (limited — no docs)

- **EzyMarketing campaign linkage** — issues attach to campaigns/phases/ads;
  bulk-create issues from campaign templates.
- **KPI plan item linkage** — completing an issue feeds KPI progress.
- **Keyword indexer** — task data appears in admin quick search.
- No documented REST API, no service beans, no extension points documented.

### Assessment for integration

**Do not depend on task programmatically** — it has no documented API surface.
Realistic integration is data-level (linking issues to your domain objects in admin)
or reading its database tables directly (undocumented, at your own risk). Watch for
0.0.2+ before investing in programmatic integration.

---

## Part 4 — meeting: video meetings

**Version 0.0.1** (first release, 2026-11-28). **No published docs.** Hard
dependencies: ecommerce + ezychat + ezyaccount + ezylogin + LiveKit/Jitsi server.

### What it gives you

Self-hosted video meetings: LiveKit and Jitsi providers, meeting creation (instant
or scheduled), lobby/kick/ban/lock, one-time invitations, in-room chat (via EzyChat),
shared notes, live transcript, virtual backgrounds, meeting rooms (physical/virtual),
guest access.

### Integration surface (limited — no docs)

- **Meeting join links**: `/meeting/m/<code>` — shareable, browser-joinable URLs.
  Your plugin can generate/share these links (embed in CRM events, booking
  confirmations).
- **Custom meeting providers** — the feature list explicitly says you can "add your
  own provider from another plugin." Mechanism unspecified — presumably a bean/
  interface discovered in the plugin context. Contract undocumented.
- **EzyChat dependency** — in-room chat rides on EzyChat's realtime channel.

### Assessment for integration

The `/meeting/m/<code>` link format is the most reliable integration point. For
programmatic meeting creation or custom providers, you must read the plugin source.
Like task, watch for 0.0.2+ before investing in deep integration.

---

## Cross-plugin integration picture

```
your plugin/theme
   ├── POST /api/v1/ezycrm/subscribe          → ezycrm subscriber role
   ├── POST /api/v1/contact-us (+ metadata)   → ezysupport inbox → emails
   │        └── contact-user generator → role-less user → ezycrm customer
   ├── embed /ezysupport/js/captcha.js        → X-Captcha-Token on protected APIs
   ├── share /meeting/m/<code> links          → meeting join (e.g. in CRM events)
   └── admin-only: task issues ← linked to → ezymarketing campaigns, KPI items
```

**Key gaps a developer must close by reading plugin source:** Java service/bean
names for programmatic task creation, meeting creation/provider SPI, exact REST
paths for ezycrm event/participant listing and FAQ reading, the meeting-provider
SPI contract. None appear in any public documentation as of the fetched versions.

**Freshness signals:** all four shipped updates within 2026-11-07 → 2026-11-29.
`task` and `meeting` are brand-new 0.0.1 with zero documentation — treat their APIs
as unstable. `ezysupport` and `ezycrm` are mature (0.6.x) and actively maintained.
