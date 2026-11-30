# ezycrm

Customer relationship management: customers, staff assignments, groups, tags, custom data, history.

- **Marketplace version on core 1.6.1:** `0.6.3` · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezyarticle, ezymail).
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Customers full CRUD | ✅ | 83 admin API routes total; `GET /ezycrm/api/v1/customers?size=2` → 200 with live data — a `chat-bot` customer row already exists (seeded by ezychat integration), proving customers are auto-provisioned from platform activity |
| Customer model richness | ✅ | list response fields include `username, displayName, nickName, identifierCode, customerType, customerStatus, leadStage, lifecycleStage, ownerAdmin...` — **sales-pipeline-shaped CRM out of the box**: lead stages, lifecycle stages, owner assignment |
| Scale | measured | 19 `ezycrm_*` tables, 83 admin API routes, 120 total admin routes |
| Tags/groups/custom-data/staff-assignment | 🫙 | present in original artifact scan (customers, user groups, tags, assigned staff, custom data key-value); family-level route presence consistent with 83-route surface; not individually re-probed |

## Entity model

19 tables verified present. The customers table evidently joins platform identity (`username`) with CRM-specific pipeline state (`leadStage`, `lifecycleStage`, `customerType`, `customerStatus`, `identifierCode`). Extraction of exact schemas: follow the verification-playbook procedure when composing.

## Integration surfaces

- **Admin APIs:** 83 routes under `/ezycrm/api/v1/` — customer management is API-complete for external-system sync (Pattern A of integration-surfaces).
- **Auto-provisioning behavior:** customers appear from other plugins' activity (the chat-bot row) — meaning CRM population is partially automatic; external sync must reconcile rather than assume exclusive ownership of customer rows.

## Known gaps

- Which events/activities auto-create customer rows — unverified.
- Dedup/merge behavior when the same person arrives via multiple channels — unverified.
- Custom-data key-value exact structure — unverified this pass.

## Evidence log — 2026-11-30

1. Route count 83 admin API routes from live log.
2. `GET /ezycrm/api/v1/customers?size=2` → 200; first row: system-generated `chat-bot` customer with pipeline fields.
3. 19 tables in information_schema.

[Back to the plugin index](README.md)
