# consulting

Consulting-business site package — services showcase, document library, **consultation registration flow**, branches/employees/team-members presentation, plus a dedicated theme. A vertical starter kit for consulting firms, not a generic framework.

- **Marketplace version on core 1.6.1:** `0.1.7` · **Verified:** 2026-11-30 on sandbox runtime route extraction + artifact scan; sandbox probes carried forward from the 1.5.9 run where marked.
- **Method:** dev-first; runtime route inventory + artifact analysis. Heaviest dependency chain of any plugin (web lane: ezyarticle+ezysupport+ezylogin+ezyoa+**ecommerce+ezycrm**).

> **Shape:** consulting is a **composition showcase** — it owns almost no data itself (no plugin tables, zero API routes at runtime on the admin lane) and instead assembles the consulting-firm experience from platform primitives: services are ecommerce products, customers/team are ezycrm/platform users, documents are CMS content, consultation registration flows through the web plugin into the CRM/customer machinery.

> **Core 1.6.3 live/artifact note:** coupling is two-layer controller inheritance: consulting plugin base controllers, consulting theme subclasses, then ezyarticle bases. With only the consulting theme active, `/` returned HTTP 200 and the full sandbox exposed 950 web routes; one unresolved `${emailOrPhone}` marker remained in the delivered root HTML.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Services catalog (public) | ✅ artifact | `GET /services` `/services/{slug}` — service detail pages; backed by ecommerce products (`AdminDocumentProductConfig` in artifact scan suggests product integration) |
| **Consultation registration** | ✅ artifact | `POST /api/v1/services/{id}/consultation/register` + `GET /api/v1/consultations/history` + `/history` page — **end-user consultation booking with personal history** — the core business transaction of the plugin |
| Document library | ✅ probe-carried | `GET /documents` `/{code}` pages + `GET /api/v1/documents` → 200 (1.5.9 sandbox probe) — a publications/document center |
| FAQs public pages | ✅ artifact | `/faqs/{slug}` — ezysupport-backed FAQ rendering |
| Admin presentation screens | ✅ runtime | **zero API routes; 7 admin page routes**: `/consulting/` (dashboard), `/branches`, `/customers`, `/employees`, `/team-members`, `/help`, `/pages/fragments` — admin manages the consulting business through CRUD-screens (mostly delegating into ezycrm/platform user data — the customers screen showed a user list in the 1.5.9 probe) |
| Dedicated theme | ✅ artifact | 27+ templates (home, about-us, contact-us, services, documents, faqs, consultations/history) + banner/logo/hoverdir assets — complete site skin |
| Page fragments | ✅ artifact | `/consulting/pages/fragments` admin + `PageFragmentConfig` classes — theme-independent content fragments |
| Own data tables | ❌ none | no `consulting_*` tables, no CREATE TABLE in package — **zero data ownership** |

## Complete endpoint inventory

**Runtime-registered (admin lane):** 7 page routes — `/consulting/`, `/branches`, `/customers`, `/employees`, `/team-members`, `/help`, `/pages/fragments`. **No admin API routes** — administration is page-driven into shared platform data.

**Artifact-scan web lane (11 routes):**

| Method+Path | Purpose |
|---|---|
| `GET /` | consulting homepage (theme) |
| `GET /services` `/services/{slug}` | service catalog + detail |
| `GET /history` | the customer's consultation history |
| `POST /api/v1/services/{id}/consultation/register` | **book a consultation** |
| `GET /api/v1/consultations/history` | personal booking history API |
| `GET /documents` `/documents/{code}` | document library |
| `GET /api/v1/documents` | documents API |
| `GET /faqs/{slug}` | FAQ rendering |

## Entity model

**Zero own tables** — pure composition plugin. Data lives in: ezycrm (customers/team as users/customers), ecommerce (services as products), ezyarticle/ezysupport (documents/FAQs/page content), ezyoa (consultation communication channel presumably). Consultation registrations themselves — the one novel data item — storage location ❓ unverified (ezycrm customer-data? ecommerce orders? — needs a live registration test; registered as OQ-36).

## Integration surfaces + composable behaviors

- **The deepest dependency chain in the catalog** — web lane requires ezyarticle+ezysupport+ezylogin+ezyoa+ecommerce+ezycrm all active. Installing consulting effectively installs the whole business stack.
- **Composition patterns worth copying:** page fragments for theme-independent content; consultation registration as a thin flow over shared primitives rather than a bespoke booking system.
- ezyoa dependency implies consultation confirmation/notification flows through OA messaging (Zalo-first for VN consulting firms).

## Known gaps

- Consultation registration data model — where bookings persist ❓ OQ-36 (still the single most important composition question). **2026-12-01 structural finding:** the consultation feature is **incomplete as shipped**. The register endpoint exists (web-lane `POST /api/v1/services/{id}/consultation/register`) but the services catalog is **structurally unpopulated** — there is no consulting-services catalog table anywhere in the schema, and **no service-creation endpoint** in either lane's inventory. `GET /api/v1/services` therefore has nothing to read and every service id is `notFound`. So there is nothing to register against, and no live registration can be executed until the (currently unknown) service-creation mechanism is found. Storage inference (best guess `ezycrm_customers`+`ezycrm_customer_data`) is unverifiable for the same reason. **Consulting takeaway: the consultation vertical is a skeleton — endpoint exists, catalog absent, storage unproven. Treat it as a build-out, not a working feature.** (An earlier edit here wrongly asserted VERIFIED storage in `ezysettings_forms` — incorrect, removed.)
- Consultation scheduling semantics (time slots? staff assignment? confirmation workflow?) — unextracted ❓.
- Whether `services/{id}` ids are ecommerce product ids — probable but unverified ❓.
- Admin screens depth — the 7 pages may be thin delegations into platform CRUD; per-screen capability unverified ❓.

## Evidence log — 2026-11-30

1. Runtime extraction: 7 admin page routes, **0 API routes** (verified in live route registrations).
2. Artifact scan: 12/24/35 top-level classes per lane; controllers as listed above; no CREATE TABLE anywhere in package.
3. Carried forward from 1.5.9 sandbox: `/consulting/customers` renders a user list; `GET /api/v1/documents` → 200; theme renders `/services` `/documents`.

[Back to the plugin index](README.md)
