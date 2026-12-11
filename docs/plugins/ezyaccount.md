# ezyaccount

Self-service account/profile composition layer with a narrow user-member binding API and a broader but integrator-only polymorphic membership/audit SPI.

- **Marketplace version on core 1.6.3:** `0.2.4` (admin+web lanes) · **Deep-verified:** 2026-12-11 on disposable sandbox with exact artifact hashes.
- **Method:** parent artifact bytecode/template/migration inspection plus runtime positive/negative probes; **no independent lane evidence exists** because child sessions were quota-blocked. Full evidence: [ezyaccount deep dive](../research/ezyaccount-deep-dive-2026-12-11.md).

## Operational verdict

Treat ezyaccount as an **identity/PII integration bridge**, not a working organization-account product. It usefully activates self-service JSON account, media, inbox and notification APIs, and several ownership/password positive controls are real. But the stock HTML account shell is not mounted, member-add is nonfunctional unless custom code registers roles, membership does not automatically authorize anything, sparse writes can erase profile/settings state, and the ezycrm integration can expose arbitrary self user-meta keys (including reset-token-shaped security meta) while creating CRM customer and credential-bearing history rows.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Self account JSON | ✅ runtime | `GET /ezyaccount/api/v1/account` authenticated; composes core user, media, user meta and optional customer-details handler |
| Combined profile update | ⚠️ partial | works but sparse `{}` resets numeric meta to zero/blanks description; invalid business email/phone accepted; nonboolean flags can 500 |
| Core account update/password/avatar/cover | ✅ runtime | required fields, duplicate phone, `javascript:` website rejection, password token invalidation and media ownership controls verified |
| Self media management | ⚠️ partial | owner-scoped list/details/delete/public controls verified; multipart upload/replace untested because sandbox file upload is disabled |
| Inbox/letters | ✅ runtime | authenticated recipient boundaries verified; single cross-user read 404, bulk cross-user ids silently no-op |
| Notifications | ✅ runtime | authenticated recipient boundaries verified; read/count/list controls work; deep-link rendering is a latent active-content boundary |
| Stock account HTML pages | ❌ absent in stock | `/account` family not mounted because `AccountController` lacks `@Controller`; template paths also mismatch shipped resources |
| Member list/activity read | ✅ runtime | owner-scoped when rows exist |
| Member add | ❌ stock-nonfunctional | in-memory role registry empty; even real role names invalid. If integrators activate it, artifact shows global-role grant/no-revocation traps |
| Member-based authorization | ❌ not automatic | permission evaluator is an SPI with no internal controller use |
| Polymorphic membership schema | ✅ schema+SPI | broad `(account,member,entity)` model exists, but stock API hard-codes user account + blank entity |
| Activity audit | ⚠️ integrator-only/high-risk | helper can store full plaintext request parameters; no automatic internal writer, redaction or retention cleanup |
| Phone verification gate | ❌ ineffective | self-asserted cookie, dormant HTML path, no OTP/proof, no Secure/SameSite in constructor, no API protection |
| Two-factor UI | 🫙 orphaned | template targets real ezylogin endpoints but no stock include/fragment registration |
| Scale | measured | 34 user-authenticated web API routes, 1 admin settings API, 3 tables |

## Complete endpoint inventory

### Ezyaccount-owned `/ezyaccount/api/v1` — 6 authenticated routes

`GET /account` · `PUT /account/update` · `GET /account/members` · `POST /account/members/add` · `DELETE /account/members/{id}` · `GET /account/member-activity-histories`

### Unprefixed `/api/v1` activated by ezyaccount subclasses — 28 routes

- account: `PUT /account/update-avatar`, `PUT /account/update-cover-image`, `PUT /account/update-password`, `PUT /account/update`
- media: `POST /media/add`, replace/replace-by-name, reduce-file-size/reduce-file-size-by-name, `PUT/DELETE /media/{name}`, restore/public/unpublic/details/replace-history/list plus `GET /media/settings`
- letters: count/list/single-read/bulk-read/delete — 5
- notifications: count/list/single-read/read-all — 4

Exact expansion: [artifact route inventory](../research/ezyaccount-parent-artifact-crosscheck-2026-12-11.md#route-inventory--activation-by-subclassing-not-just-six-plugin-routes).

### Admin API — 1 route

`PUT /ezyaccount/api/v1/settings` under `setting_management`. It is replacement-style in practice; sparse `{}` returns 204 but writes false booleans/empty arrays.

## Entity model — 3 tables

- `ezyaccount_account_member_entities` — unique polymorphic `(account_type, account_id, member_type, member_id, entity_type, entity_id)` binding.
- `ezyaccount_account_member_entity_roles` — role assignment per binding, unique `(account_member_entity_id, role_type, role_id)`.
- `ezyaccount_account_member_entity_activity_histories` — feature/method/URI/uri-type plus plaintext `parameters mediumtext`.

No foreign keys. Deleting a binding removes role rows but not activity histories; the API hides those orphans while SQL/backups retain them.

## Integration surfaces

| Surface | Boundary |
|---|---|
| Core identity/ezylogin | inherits bearer/session weaknesses; password change correctly invalidates current token; two-factor template is orphaned but endpoint-compatible |
| Core media/letters/notifications | ezyaccount activates these self-service APIs through controller subclasses |
| Ecommerce geography | optional event-driven address composition; absent handlers fall back to raw address number |
| Ezycrm | highest-impact bridge: customer details take precedence over meta; update events create/update customer rows/history; arbitrary requested meta keys become self-readable once a CRM customer exists |
| Custom plugins/integrators | must register member roles, enforce permission SPI, write activity rows and activate/fix HTML shell if they want membership/UI |

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Useful authenticated self-service substrate** | safe reuse candidates are the proven owner-scoped media/account/password/inbox APIs, not the dormant HTML shell |
| **CRM bridge** | every profile update can become CRM state/history; backup, privacy and incident response must treat them together |
| **Not an ACL foundation out-of-the-box** | do not design tenant/resource authorization around member rows without custom enforcement and positive tests |
| **Active-content boundary** | profile description, letters, notification deep links and entity URLs require consumer-side encoding/scheme validation |

## Known gaps + operational guidance

- Never sparse-PUT admin settings or profile update. Send complete objects and verify rows afterward.
- Do not expose arbitrary `metadataKeys`/`metadataTextKeys` to untrusted client code. Treat them as internal-sensitive self-meta reads.
- Assume forgot-password reset meta can be retrieved by a bearer-token holder when ezycrm integration is active; prefer upstream allowlisting and reset-token hashing/expiry.
- Treat phone verification as cosmetic until a real OTP/proof-of-possession flow exists.
- Define retention/redaction for activity parameters and CRM history; member deletion does not erase audit rows.
- If activating the HTML shell, fix controller/template mounting and rehearse raw letter HTML, notification deep links, entity URLs and cookie flags before exposing it.

## Evidence log — 2026-12-11

- Exact zip/jar hashes, release diff, endpoint expansion, schema/migrations, controller/template mismatch, SPI/dependency analysis: [parent artifact cross-check](../research/ezyaccount-parent-artifact-crosscheck-2026-12-11.md).
- Positive/negative auth, profile/settings sparse-write, CRM/meta exposure, member/activity, media/password/inbox/notification and cleanup evidence: [runtime cross-check](../research/ezyaccount-0.2.4-runtime-crosscheck-2026-12-11.md).

[Back to the plugin index](README.md)
