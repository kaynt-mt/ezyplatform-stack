# ezyaccount

Organization-account membership layer: accounts group members **and** arbitrary entities through a double-polymorphic model, with a full audit trail of member activity. Small API surface (7 routes) hiding a general-purpose **account → member → entity → role** structure that other plugins build on.

- **Marketplace version on core 1.6.1:** `0.2.4` · **Verified:** 2026-11-30 on sandbox (deps: ecommerce — active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Account self-service | ✅ | `GET /ezyaccount/api/v1/account` probe → 200; `PUT .../account/update`, `PUT /settings` |
| **Members management** | ✅ | `POST /account/members/add`, `GET /members`, `DELETE /members/{id}` — **one account has multiple members**: the organization/team-account pattern (company accounts, agency accounts, family accounts) |
| **Double-polymorphic member↔entity model** | ✅ schema | `ezyaccount_account_member_entities`: `account_type/account_id` + `member_type/member_id` + `entity_type/entity_id` — **accounts are polymorphic, members are polymorphic (users, admins, or anything else), and entities linked to members are polymorphic too**. One table binds any actor to any resource under any account umbrella |
| Role assignment on member-entities | ✅ schema | `ezyaccount_account_member_entity_roles` (7 cols): `role_type/role_id` per member-entity binding — **roles attach to the membership-in-context**, not globally to the user |
| **Full activity audit trail** | ✅ schema | `..._activity_histories` (10 cols): `feature` + `method` + `uri` + `uri_type` + `parameters` (mediumtext) per member-entity — **HTTP-level audit logging**: every action a member performs on an entity is reconstructible including request parameters |
| Member activity query | ✅ route | `GET /account/member-activity-histories` — the read surface of the audit trail |
| Web account-area pages | ✅ routes | web-lane `/account/*` pages host account-scoped features: `/account/meetings` + `/account/meetings/{roomName}` (meeting rooms), `/account/orders` + `/{id}` (+ payment-error), `/account/activate`, `/account/reset-password` — **ezyaccount provides the account-area shell other plugins render into** |
| Scale | measured | 7 API routes, 3 tables — the smallest full-featured plugin in the ecosystem; deliberately a framework layer, not an end-user feature set |

### What ezyaccount does NOT do

| Gap | Status |
|---|---|
| Authentication itself | ❌ — that's ezylogin/core; ezyaccount assumes authenticated identity |
| Account creation/registration API | ❓ — no `add-account` endpoint in the inventory; how an account comes into existence (auto-provisioned per user? created by commerce purchase?) is unverified — OQ-37 |
| Role definition management | ❓ — roles table stores `role_type/role_id` references, but no role CRUD endpoints exist in ezyaccount; role definitions must live in the consuming plugin or core — OQ-38 |
| Admin-lane management surface | ❌ — admin presence is essentially nil (the routes are web-lane, user-authenticated); cross-account administration is not this plugin's job |

---

## Complete endpoint inventory

All **7 API routes** (runtime-extracted) — mount prefix `/ezyaccount/api/v1/`, user-authenticated web lane:

| Method+Path | Purpose |
|---|---|
| `GET /account` | the caller's account — probe verified 200 |
| `PUT /account/update` | update account profile |
| `GET /account/members` | list members of the account |
| `POST /account/members/add` | add a member (invite/bind user or admin into the account) |
| `DELETE /account/members/{id}` | remove member |
| `GET /account/member-activity-histories` | audit trail of member actions on entities |
| `PUT /settings` | account-scoped settings |

### Web-lane account pages (HTML, account-area shell)

| Path | Purpose |
|---|---|
| `GET /account/meetings` · `/account/meetings/{roomName}` | meeting room management (meeting plugin renders into the account area) |
| `GET /account/orders` · `/account/orders/{id}` · `.../payment-error` | order history (ecommerce renders in) |
| `GET /account/activate` · `/account/reset-password` | account lifecycle pages |
| core `/api/v1/account/*` (update, avatar, cover-image, password, letters, notifications, ai-skill-library) | **core** account APIs — note these are core-lane, not ezyaccount; ezyaccount's own API is the `/ezyaccount/api/v1/` family above |

Static assets: `/ezyaccount/css/style.css` — the account-area styling.

---

## Entity model — 3 tables, with relationships

Extracted from sandbox `information_schema`. The entire plugin is one linked triad — entity binding, its audit trail, its roles:

- **`ezyaccount_account_member_entities`** (9 cols) — the core binding table, **double-polymorphic both directions**:
  - `account_type` (indexed) + `account_id` — which account; type-discriminated so accounts can be organizations, companies, families, or plugin-defined shapes
  - `member_type` (indexed) + `member_id` — which member; members can be users, admins, or external identities (same polymorphic-membership pattern as ezychat channel members and ezycrm group members — **the platform-wide federation-friendly identity pattern**)
  - `entity_type` + `entity_id` — which resource the member is bound to **in this account context**: arbitrary objects (meeting rooms, orders, CRM records, documents...)
  - `status` · `created_at` · `updated_at` (indexed — change-feed friendly)
  - Read it as a triple: *(account, member, entity)* — "member M of account A has a relationship to entity E". The same member can bind many entities; the same entity can bind many members; the account scopes it all.
- **`ezyaccount_account_member_entity_activity_histories`** (10 cols) — the audit trail: `account_member_entity_id` (indexed → parent binding) + denormalized `entity_type`/`entity_id` (indexed — entity-centric audit queries without joining) + `feature` (indexed — which plugin/feature acted) + **`method` + `uri` + `uri_type` + `parameters` (mediumtext)** — HTTP-request-shaped logging: every action records exactly what API call performed it, parameters included. `created_at` indexed. This is a general-purpose **activity log as a platform service** — any plugin can write audit rows through the binding.
- **`ezyaccount_account_member_entity_roles`** (7 cols) — role assignment: `account_member_entity_id` (indexed → parent binding) + `role_type` + `role_id` + `status` + timestamps. Roles are type-discriminated references — the role definitions themselves live in the consuming plugin (or core), ezyaccount only tracks which role each member-entity binding carries.

**Relationship style:** platform standard — no FK constraints, logical references. The triad hangs together on `account_member_entity_id`; outward references (`member_id`, `entity_id`, `account_id`, `role_id`) are all type-discriminated logical pointers.

**Why this design matters:** a company account can group its staff (members) with their access to company resources (entities) with per-resource roles — without any of those resources needing to know ezyaccount exists. The consumer plugin writes bindings + audit rows; ezyaccount provides the membership query, the audit query, and the account-area web shell.

## Integration surfaces

- **Web APIs:** the 7-route inventory above — user-authenticated self-service for account owners managing their members.
- **Account-area shell:** `/account/*` web pages are the mount point other plugins render account-scoped features into (meeting rooms, orders verified in route registrations).
- **Settings keys:** `PUT /settings` exists (exact keys unverified — batched into OQ-55).
- **Audit-write surface:** the activity-histories table shape (feature/method/uri/parameters) implies a service-level write API consumed by other plugins — HTTP-externalized evidence absent; consumption is presumably in-process (same-JVM service injection, the platform standard).

## Composable behaviors

- **Depends on** ecommerce (declared) — consistent with the orders-in-account-area pattern: commerce accounts are the reference use case for multi-member organization accounts.
- **meeting depends on ezyaccount** — `/account/meetings` pages host meeting-room management inside the account area; meeting rooms are exactly the kind of entity the member-entity binding models (members of the account ↔ rooms they can manage).
- **ezycrm customers can belong to accounts** — the CRM's B2B company records (Vietnamese tax data shape) are the natural account entities; a company's members manage shared customer relationships through the account umbrella.
- **The polymorphic member model federates**: because `member_type/member_id` need not be local users, cross-instance or external identities can hold account membership structurally — same pattern as ezychat/ezycrm.
- **The audit trail is a platform-wide service hiding in a small plugin**: any plugin writing through the member-entity binding gets HTTP-level activity history for free — feature adoption unverified beyond ezyaccount's own lane (folded into OQ-37's evidence notes: which plugins actually write rows).

## Known gaps + open questions

- Account creation path: no endpoint — auto-provisioned or commerce-created? OQ-37 (blocks integration design: external systems cannot create accounts via API if the endpoint genuinely doesn't exist).
- Role definition ownership: where do `role_type/role_id` values come from — per-plugin registries? core roles? OQ-38.
- Which plugins write activity-history rows in practice — folded into OQ-37's evidence notes; the table empty-or-populated check is a cheap sandbox verification.
- Settings keys content unverified — batched into OQ-55.
- Whether members can belong to multiple accounts simultaneously (multi-org users) — schema permits it (no unique constraint on member_type/member_id alone); behavioral verification open.

## Evidence log — 2026-11-30

1. Complete route extraction: 7 API routes + account-area web pages from live route registrations (listed in full above; web-routes.txt UTF-16 extraction).
2. Schema extraction: 3 tables (`account_member_entities`, `_activity_histories`, `_entity_roles`), 26 columns total, from sandbox `information_schema` — all column details above. (Verified 2026-11-30: exactly 3 `ezyaccount_*` tables exist — the earlier "3+1" was an unresolved phantom.)
3. `GET /ezyaccount/api/v1/account` probe → 200 (authenticated web-lane).
4. Key verification: double-polymorphic binding confirmed in column set — `account_type/account_id` + `member_type/member_id` + `entity_type/entity_id` all present on the same row; audit table confirmed to carry `method/uri/uri_type/parameters`.
5. Web-lane evidence: `/account/meetings` + `/account/meetings/{roomName}` and `/account/orders` families present in route registrations — the account-area shell hosting meeting and ecommerce features.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

The 0.2.4 artifact confirms the generic polymorphic membership/role model and highlights a privacy boundary already implied by the schema: activity history stores request `uri` plus full `parameters` as `mediumtext`. Query strings and form-like parameters often contain PII or tokens, and no cleanup/retention worker is visible in the artifact. Operators needing Vietnamese personal-data or GDPR compliance must implement their own retention/redaction policy. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#9-ezyaccount).


[Back to the plugin index](README.md)
