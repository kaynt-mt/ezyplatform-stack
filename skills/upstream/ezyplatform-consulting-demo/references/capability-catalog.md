# Capability catalog: business need → way → level

The market changes. Before promising a plugin, run `market <words>` (cached a day; `--refresh` to reload). Then check its features: `GET https://ezyplatform.com/api/v1/released-projects/<name>` (`description`), or its docs at `https://ezyplatform.com/market/items/<name>/docs`. Paid items need the consultant's OK.

Ways:
- **config**: an installed plugin, configured and seeded, shown in its own admin/web screens.
- **page**: a page app (`page-app.md`).
- **plugin**: new code at level 3.
- **answer**: an explanation, no build.

## Needs and plugins

| Business need | Plugins (market name) | Way and level |
|---|---|---|
| Company website, news, landing pages, SEO | `ezyarticle`, `freestyle` (theme), `ezyseo`, `ezysupport` | config L1. A landing page is a page app (or the `ezyplatform-landing-page` skill) L1 |
| Contact form, leads, FAQ, careers, domain + SSL | `ezysupport`, `ezymail` | config L1. The lead form is a page that posts to `POST /api/v1/contact-us` L1 |
| Login, registration, SSO, OTP, social login, 2FA | `ezylogin`, `ezyaccount` | config L1 |
| Online shop, products, cart, checkout, vouchers, branches, agents, sellers | `ecommerce`, `ezypayment`, `ezydelivery`, `graphql`, themes `retail`, `fashion`, `dropship` | config L1-2 (shop data seeding takes time: do it before the meeting). Custom storefront page through GraphQL L2 |
| Payments (bank transfer QR, gateways) | `ezypayment` | config L1 (sandbox or manual). Real gateway keys are typed by the client later |
| Shipping, carriers | `ezydelivery`, `official-shipping`, `viettel-post-sandbox`, theme `logistics` | config L2 |
| Multichannel selling, Facebook Pixel, GA4 events | `omnichannel` | config L1 |
| CRM: customers, lead stage, owner, events, check-in, segments | `ezycrm` | config L1 |
| Marketing campaigns, email marketing, workflows, ads, short links | `ezymarketing`, `ezymail` | config L1-2 |
| Zalo Official Account messages, notifications | `ezyoa`, `zalo-sandbox` | config L2 (needs an OA, use the sandbox for the demo) |
| Live chat with visitors, team chat, AI chatbot | `ezychat`, `ezyai`, `ezyrag` | config L1. The AI bot needs an AI key typed by the consultant |
| ERP: partners, contracts with e-signing, accounting, warehouse, HR, timekeeping, payroll, insurance, personal income tax, approvals | `ezyerp` | config L1-2 (rich admin screens, seed first). Very specific legal/tax rules: `needs-info` |
| Simple accounting: receipts, payments, debts, reports | `accounting` | config L1 |
| Projects, Scrum/Kanban, sprints, KPIs, campaigns | `task` | config L1 |
| Documents and files, shared folders, quotas | `file-manager` | config L1 |
| Online meetings | `meeting` | config L1 (built-in provider; Jitsi/LiveKit on the server for real use) |
| E-learning: courses, classes, teachers, students, tests, attendance | `elearning` (paid) | config L1-2 after the consultant's OK |
| Community, association, members | `community` (paid), `publishing`, `stackask` | config L2 |
| Rating and reviews | `ezyrating` | config L1 |
| Knowledge base / internal Q&A with AI | `ezyrag`, `ezyvector`, `ezyai`, `ezyarticle` | config L2 |
| OCR of documents, barcodes, parcels | `ezyocr` | config L2 (desktop app + camera) |
| IoT devices, sensors, MQTT | `ezyiot` | config L2 |
| Games, lucky wheel, mini games for marketing | `lucky-wheel`, `ezygame` | config L1 |
| Backups, logs, defence, monitoring | `data-backup`, `logs-monitor`, `ezydefence`, `socket-monitor` | answer + config L1 |
| PostgreSQL instead of MySQL, several nodes | `postgresql`, `sites` | answer L1 |
| WordPress site migration | `wordpress` + the `ezyplatform-wordpress-migration` skill | answer L1, migration L3 |
| Admin look (brand colors, layout, desktop-like admin) | `ezyplatform-admin-customize` skill | page/config L1 |
| Business flow no plugin covers (leave requests, purchase requests, quality checks, bookings, service tickets, field visits, tenders...) | none | page L1-2 (demo), plugin L3 (real) |
| Dashboard across several plugins | GraphQL/plugin web APIs | page L2 (read real data), plugin L3 if it needs new aggregates |
| Integration with the client's existing software (ERP, POS, bank, e-invoice, HR) | none, or the closest plugin | answer L1 (approach). A page with mocked responses L2. Plugin L3 against their sandbox, only once they give API docs and test credentials |
| Mobile app | the web site is responsive; real apps call the same web APIs | answer L1; page app on a phone L1 |

## Industry presets (install in one batch at setup)

Use these as a starting point and adjust after the first questions. The base set is always installed: `ezyarticle ezylogin ezymail ezysupport freestyle`.

| Industry | Add |
|---|---|
| Retail / distribution | `ecommerce ezypayment ezydelivery graphql ezycrm accounting omnichannel ezyrating` |
| Manufacturing / trading company (back office) | `ezyerp task file-manager accounting ezycrm` |
| Services / agency / consulting | `ezycrm task ezychat meeting file-manager ezymarketing` |
| Education / training | `elearning` (paid, ask) or `ezyarticle` + page apps, `meeting ezychat ezycrm` |
| Logistics | `ecommerce ezydelivery official-shipping ezyocr task` |
| Association / community | `community` (paid, ask) or `publishing`, `ezycrm ezymarketing ezyrating` |
| Real estate / booking / clinics | `ezycrm ezychat ezysupport`; bookings as a page app (L1-2), plugin at L3 |
| Tech / IoT | `ezyiot ezyai ezyrag task` |

Never install everything "just in case": every plugin adds menus the client will ask about, and restarts take longer.

## What a page app can and cannot honestly show

**Can:** screens, forms with validation, lists with search and filters, statuses and approvals with role switching, dashboards with sample figures, printing layouts, mobile views. It can also show real data read from installed plugins' public web APIs, and real lead capture through EzySupport.

**Cannot (say so):** shared data between people when it uses browser storage, real permissions, emails/notifications from the server, scheduled jobs, integrations, performance at scale. These become level 3 items.
