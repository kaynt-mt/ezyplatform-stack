# ezycrm

Customer relationship management — **in reality a full CRM suite**: B2B-shaped customer records with Vietnamese company/tax data, RFM customer-portrait analytics, staff assignment with commissions, user groups with roles, **and a complete events-management subsystem** (sessions, locations, participants, check-in).

- **Marketplace version on core 1.6.1:** `0.6.3` · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezyarticle, ezymail — all active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Customer CRUD + rich pipeline model | ✅ | list probe `GET /ezycrm/api/v1/customers` → 200 live data; 73-column customers table (below) |
| **Customer portraits — RFM analytics** | ✅ | `ezycrm_customer_portraits` table carries `recency_score, frequency_score, monetary_score, engagement_score, churn_risk[_score], segment, age_group, access_slot` — **built-in RFM segmentation + churn scoring**. API: `POST /customer-portraits/aggregate` (recompute), `GET .../overview`, `.../highlights`, per-customer `GET /customers/{userId}/portrait` + `POST .../portrait/aggregate` |
| **B2B company records with Vietnamese tax data** | ✅ | customers table carries `company_name, company_tax_code, tax_code, tax_authority_code/name/address, legal_representative, industry, company_type, company_status, operating_date, invoice_recipient_email` — **e-invoice-ready company master data**, Vietnam-specific |
| Revenue/order rollups on customer | ✅ | `total_revenue, total_orders, last_order_at, average_order_value, potential_value, loyalty_tier, customer_since` — commerce-derived aggregates maintained on the customer row |
| Sales-pipeline states | ✅ | `lead_stage, lifecycle_stage, customer_type, customer_status, owner_admin_id/owner_user_id, assigned_user_staff_id/assigned_admin_staff_id`, follow-up scheduling `last_contacted_at, next_follow_up_at, preferred_contact_channel` |
| Marketing-consent model | ✅ | `email_opt_in, sms_opt_in, gdpr_consent_at` — consent tracking built in |
| Customer custom data + meta (key-value extensibility) | ✅ | `/customers/{userId}/data/add`, `/data/{id}` PUT, `/meta/add`, `/meta/{metaId}` PUT + pagination endpoints `customer-data-pagination`, `customer-meta-pagination` |
| Customer tags | ✅ | `GET/POST /customers/{userId}/tags[/add]`, `DELETE .../tags/{tag}`, `GET /customer-tags/suggestions` |
| Customer media attachments | ✅ | `GET/PUT/POST/DELETE /customers/{customerId}/medias[/{mediaId}]` |
| Customer relationships (customer↔customer linking) | ✅ | `GET /customers/{id}/relationships`, `POST .../relationships/add` — household/company-contact graphs |
| **Staff assignment with commission** | ✅ | `GET/POST /customers/{userId}/assigned-staff[/add]`, `PUT .../{adminId}/link|unlink`, **`GET .../{adminId}/commission`** — per-staff-per-customer commission tracking; `all-assigned-staff` overview |
| Customer history audit | ✅ | 90-column `ezycrm_customer_histories` table (do_action indexed); `GET /customers/{customerId}/histories` |
| **Events management subsystem** | ✅ | 21 event routes + 6 event-location + 3 event-participant + 2 event-session + 2 event-user-group routes: events with `register_start/end`, `start/finish`, `max_participants`, `online_link(+password)` — **built-in event management rivaling standalone event plugins** |
| Event check-in workflow | ✅ | `GET /events/{id}/check-in-status-counts`, `PUT /event-participants/{id}/check-in/approve`, `POST /events/{id}/participants/create-fake` (dev utilities) |
| Event locations + sessions | ✅ | locations CRUD + `POST .../sessions/add`, session copy — multi-session events (conference-shaped) |
| User groups with roles | ✅ | groups CRUD + members management + `POST /user-groups/{id}/roles/add` — role-based group membership; hierarchical groups (`parent_id`) linked to shops/branches |
| Customer keywords/search | ✅ | `GET /customers/{userId}/keywords` — search-index integration |
| Web-user subscription intake | ✅ | web lane `POST /api/v1/ezycrm/subscribe` — end-user self-subscription; meta increment `POST .../customer/meta/{metaKey}/increase` |
| Auto-provisioning from platform activity | ✅ | `chat-bot` customer row exists in a fresh install — customers materialize from other plugins' activity |

### What ezycrm does NOT do

| Gap | Status |
|---|---|
| Dedup/merge of duplicate customers | ❌ **VERIFIED ABSENT 2026-11-30** — zero merge/duplicate/dedup/combine classes in admin-plugin jar (62 controllers) + sdk jar (OQ-17) |
| Which activities auto-create customer rows (exact event wiring) | ❓ |
| Email/campaign execution itself | ❌ — that's ezymarketing; ezycrm is the data+pipeline layer |

---

## Complete endpoint inventory

All 83 admin API routes (runtime-extracted, deduped) + 3 web-lane routes. Mount prefix: `/ezycrm/api/v1/` — admin lane; web lane at `/api/v1/ezycrm/`.

### Customers (25)

| Method+Path | Purpose |
|---|---|
| `GET /customers` | list/search customers (pagination envelope verified) |
| `PUT /customers/{username}` | update customer |
| `GET /customers/{customerId}/histories` | full audit trail |
| `GET/PUT /customers/{customerId}/medias` · `PUT/DELETE .../medias/{mediaId}` | media attachments |
| `GET /customers/{id}/relationships` · `POST .../relationships/add` | customer-to-customer links |
| `GET /customers/{userId}/all-assigned-staff` | staff overview |
| `GET/POST /customers/{userId}/assigned-staff[/add]` · `PUT .../{adminId}` | staff assignment CRUD |
| `GET .../assigned-staff/{adminId}/commission` | per-staff commission |
| `PUT .../assigned-staff/{adminId}/link` `/unlink` | attach/detach staff |
| `POST /customers/{userId}/data/add` · `PUT .../data/{id}` | custom key-value data |
| `GET /customers/{userId}/keywords` | search keywords |
| `POST /customers/{userId}/meta/add` · `PUT .../meta/{metaId}` | metadata |
| `GET /customers/{userId}/portrait` · `POST .../portrait/aggregate` | RFM portrait + recompute |
| `GET/POST /customers/{userId}/tags[/add]` · `DELETE .../tags/{tag}` | tagging |

### Events (21)

| Method+Path | Purpose |
|---|---|
| `POST /events/add` · `GET /events` `/search` `/suggest` · `PUT/DELETE /events/{id}` | event CRUD |
| `POST /events/{id}/description` | rich description (post-backed) |
| `POST /events/{id}/make-a-copy` · `POST .../locations/{locationId}/make-a-copy` | duplication |
| `GET/POST /events/{id}/locations` `[/search` `/suggest]` | venue management |
| `GET/POST /events/{id}/participants` `[/add]` · `PUT .../participants/{participantId}` | participation |
| `POST /events/{id}/participants/create-fake` | dev/test seeding |
| `GET /events/{id}/check-in-status-counts` | check-in reporting |
| `GET/POST /events/{id}/user-groups` `[/add]` · `PUT .../user-groups/{eventUserGroupId}` | group-based participation |
| `GET /events/{id}/user-group-status-counts` | group attendance stats |

### Event locations/sessions/participants/user-groups (~14 — see counting note)

`GET/PUT/DELETE /event-locations/{id}` · `POST .../sessions/add` · `PUT/POST .../sessions/{sessionId}[/make-a-copy]` · `GET/DELETE /event-participants/{id}` · `PUT .../check-in/approve` · `GET/DELETE /event-sessions/{id}` + list · `GET/DELETE /event-user-groups/{id}`

*(Counting note: "13" counts logical route-groups where a `GET/PUT/DELETE` triple on one path is one group; expanded to individual method+path registrations the family is ~14+. As elsewhere in this corpus, family counts are logical groups — the runtime-verified totals are the authoritative figures.)*

### User groups (10)

`POST /user-groups/add` · `GET /user-groups` `/search` `/suggest` · `PUT/DELETE /user-groups/{id}` · `GET/DELETE/PUT .../members[/{memberId|userId}]` · `POST /user-groups/{id}/roles/add`

### Portraits, misc (14)

`POST /customer-portraits/aggregate` · `GET /customer-portraits` `/overview` `/highlights` · `GET /customer-data-pagination` · `DELETE /customer-data/{id}` · `GET /customer-meta-pagination` · `DELETE /customer-meta/{metaId}` · `GET /customer-tags/suggestions` · `PUT /settings`

### Web lane (3)

`POST /api/v1/ezycrm/subscribe` — end-user self-subscribe · `GET /api/v1/ezycrm/customers/{customerUserId}/meta/{metaKey}` · `POST .../meta/{metaKey}/increase` — user-facing meta counters (e.g. engagement tracking)

---

## Entity model — 20 tables, with relationships

Extracted from sandbox `information_schema` (key columns; `_histories` tables audit parent entities):

**Core customer:**
- **`ezycrm_customers`** (73 cols) — PK `user_id` (1:1 with `ezy_users` — a customer IS a platform user). Three data shapes in one row: (a) pipeline — `lead_stage/lifecycle_stage/customer_type/customer_status/owner_admin_id/assigned_admin_staff_id`; (b) B2B company — `company_tax_code/tax_authority_*/legal_representative/industry`; (c) person — `gender/date_of_birth/vocative/address + country/province/district/ward_id` (→ ecommerce geography). Commerce rollups `total_revenue/total_orders` maintained on-row. Psychographic scoring: `knowledge_point, technology_literacy_point, concentration_point, personality_rating_point` — unusual depth, suggests sales-qualification use.
- `ezycrm_customer_data` (9) — key-value custom data: `user_id`+`data_name` composite access.
- `ezycrm_customer_histories` (90!) — denormalized audit snapshots: `do_action` indexed, `user_id` indexed.
- `ezycrm_customer_portraits` (22) — 1:1 on `user_id`: RFM scores, `segment`, `churn_risk`, `portrait_data` (JSON blob), refresh scheduling `next_refresh_at/aggregated_at` — portraits are **computed artifacts** refreshed by aggregation.
- `ezycrm_customer_portrait_counters` / `_interests` / `_statistics` — aggregation inputs: named counters, interest tags per user.

**Events:**
- `ezycrm_events` (27) — `event_type`, optional commerce links `shop_id/product_id`, hierarchy `parent_id` (recurring/series), `description_post_id` (→ ezyarticle posts — rich descriptions reuse the CMS), registration windows, `online_link(+password)` for virtual events.
- `ezycrm_event_locations` (19) — `event_id` FK-logical, `location_type` (physical/online shaped).
- `ezycrm_event_location_sessions` (12) — `event_location_id` logical parent — multi-session agendas.
- `ezycrm_event_participants` (20) — `event_id` + optional `event_location_id`/`event_location_session_id` scoping, `participant_type`; check-in state. `ezycrm_event_participant_histories` audits it.
- `ezycrm_event_user_groups` (8) — `event_id`+`user_group_id` — group enrollment into events.

**User groups:**
- `ezycrm_user_groups` (23) — `shop_id`/`shop_branch_id` scoped (→ ecommerce), hierarchical `parent_id`, `group_type`, `status`.
- `ezycrm_user_group_members` (11) — `user_group_id` + `user_type`/`member_type` polymorphic membership.
- `ezycrm_user_group_roles` (8) + `ezycrm_user_group_member_roles` — roles defined per group, assigned per member; both history-audited.

**Relationship style:** platform standard — no FK constraints; logical references by id, validated at service layer. Customer↔user is the strict 1:1 (`user_id` as PK); everything else hangs off customer/event/group ids.

## Integration surfaces

- **Admin APIs:** the complete inventory above — automation-complete for external CRM sync, event management, portrait recomputation, staff ops.
- **Web APIs:** subscribe + meta counters — user-facing slivers.
- **Settings keys:** `PUT /settings` exists (exact keys unverified — batched into OQ-55).
- **Events consumed:** auto-provisioning evidence (chat-bot row) — exact wiring ❓ OQ-52.

## Composable behaviors

- **Depends on** ecommerce (geography, shops, products, commerce rollups), ezyarticle (event description posts), ezymail (presumably customer comms).
- **Provides** the customer master record for everything: ezymarketing segments target these customers; ezyoa OA-user linking adds channel identities onto the same `user_id`; ecommerce orders feed the revenue rollups. **The `user_id`-as-PK design means CRM data composes with every other plugin's user-linked data without mapping.**
- The events subsystem overlaps conceptually with `meeting` (online events) — meeting is the live-session machinery; ezycrm events is registration/venue/attendance management. They compose: an ezycrm event's `online_link` can point at a meeting room.

## Known gaps + open questions

- ~~Customer dedup/merge~~ — **resolved 2026-11-30, VERIFIED ABSENT (OQ-17):** zero merge capability at any surface; duplicates require manual SQL or an external process. Architectural gap — feature-request-worthy, blocks naive external-sync design.
- ~~Auto-provisioning wiring: which events create customers~~ — **resolved 2026-12-01, VERIFIED NONE (OQ-52):** no platform event auto-provisions a customer — not registration, not activation, not a completed/paid order. `ezycrm_customers` count is unchanged across the full register→activate→order→pay cycle. The seeded `chat-bot` row is install-time seed data, not runtime wiring. **CRM population is entirely manual or a greenfield integration build** — there is no automatic customer pipeline. Do not assume the CRM fills itself; plan a custom event-consumer or scheduled sync.
- Portrait aggregation trigger (scheduled appender vs manual) — the `aggregate` endpoints exist; whether a background processor refreshes portraits automatically is unverified (check data-appenders list — cheap).
- Settings keys content unverified — batched into OQ-55.

## Evidence log — 2026-11-30

1. Complete route extraction: 83 admin API routes + 3 web routes from live route registrations (deduplicated, listed in full above).
2. Schema extraction: 20 tables, 373 columns total, from sandbox `information_schema` — table/column details above.
3. `GET /ezycrm/api/v1/customers?size=2` → 200 live data incl. system-seeded `chat-bot` customer with pipeline fields.
4. Key verification: `user_id` is PRIMARY KEY on `ezycrm_customers` (1:1 user identity); event/group/commerce logical references confirmed in column sets.

[Back to the plugin index](README.md)
