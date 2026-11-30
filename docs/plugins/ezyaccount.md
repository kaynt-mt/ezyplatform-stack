# ezyaccount

Member account self-service: profile, members, activity history — **with a multi-member organization-account concept**.

- **Marketplace version on core 1.6.1:** `0.2.4` · **Verified:** 2026-11-30 on sandbox.
- **Method:** dev-first.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Account self-service | ✅ routes | `GET /ezyaccount/api/v1/account`, `PUT /update`, `PUT /settings` |
| **Members management** | ✅ routes | `POST /account/members/add`, `GET /members`, `DELETE /members/{id}` — **one account can have multiple members**: the organization/team-account pattern (agency accounts, family accounts, business sub-users) |
| Member activity audit | ✅ route | `GET /account/member-activity-histories` |
| Scale | measured | 3 tables; admin-lane presence minimal (1 API route) — this is a web-lane user-facing plugin |

## Integration surfaces

Web APIs under `/ezyaccount/api/v1/` — user-authenticated self-service. The members concept is the platform's answer to B2B account structures: a customer company can manage its own member users under one account umbrella.

## Evidence log — 2026-11-30

Route registrations from live web-server.log as cited above; 3 `ezyaccount_*` tables in information_schema.

[Back to the plugin index](README.md)
