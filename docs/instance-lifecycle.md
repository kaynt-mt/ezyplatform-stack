# Instance lifecycle and data governance

> **Track B — evidence / mechanism / gap.** Verified truth: answers "what does the platform actually do, verifiably, and what can it honor?" For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

What happens to an EzyPlatform instance over time: plugin lifecycle, data growth, retention,
session/token lifecycle, and — critically — what data-governance/compliance obligations (like GDPR
erasure) the platform can and cannot actually honor. Every finding here was **execution-verified
against a live instance (2026-12-01)** through adversarial evaluation (independent measurement +
red-team disproof + byte-level arbitration).

---

## 1. Plugin lifecycle — deactivate/activate/delete endpoints exist, but there is no clean removal

**The lifecycle endpoints exist** (verified live, all return 204):

```
POST   /api/v1/projects/{projectName}/deactivate
POST   /api/v1/projects/{projectName}/activate
DELETE /api/v1/projects/{projectName}
```

> **Correction:** this contradicts the older corpus claim that there are "no uninstall/deactivate/delete
> endpoints (all 404)". That claim came from probing the wrong path (`/api/v1/modules`). The real
> routes are under `/api/v1/projects/{projectName}`, keyed by project name.

**But "exists" is not "clean removal":**
- **Deactivation does NOT take effect without a platform restart.** After deactivating a plugin
  (active flips off / it disappears from the modules list), its admin/web routes **stay live (200)**
  until the platform restarts. Same as activation — route unloading/loading is a restart-time event.
- **Nothing drops tables or removes files.** Deactivation/activation leaves the plugin's directory,
  `module.properties`, and all its database tables untouched. There is no observed path that drops
  plugin tables or reclaims schema/disk.
- The active-state flag lives in `.runtime/{web,admin,socket}/plugins.txt` as a JSON list with an
  `active` boolean per plugin. (There is no `state.json` — the state files are `plugins.txt` /
  `themes.txt` / `info.txt`.)

**Bottom line:** plugin install is effectively **permanent at the data layer**. You can deactivate
(needs a restart to actually unload) but you cannot cleanly remove a plugin's footprint. Plan
accordingly — test plugins on a sandbox, not production.

---

## 2. Data growth — several tables grow unboundedly with no retention schema

Measured on a 1-day-old sandbox; these tables accumulate and have **no `deleted_at`/expiry/retention
column at all**:

| Table | rows (fresh sandbox) | growth driver | retention? |
|---|---|---|---|
| `ezy_data_indices` | ~5,700 | indexing appenders | none |
| `ezyrating_realtime_snapshots` | ~750, **~50/hour** | traffic | **none — no cleaner at all** |
| `ezy_run_script_histories` | ~480 | migrations/scripts | none |
| `ezy_user_keywords` | ~450 | user activity | none |
| `ezy_admin_activity_histories` | ~265 | admin actions | none |
| `ezymail_mail_histories` / `mail_participants` | ~100 each | per-send | none |
| `ezydefence_requested_uris` / `requested_ip_uris` | ~72 | per-request logging | upsert (`last_requested_at`+count), not pure-append |

**There is no built-in retention/pruning warning.** The only cleanup-flavored appenders in the whole
fleet (176 total) are:

| appender | started by default? |
|---|---|
| `ezypayment_expired_payment_subscription` | **true** (the only one running) |
| `ecommerce_expired_order` | false |
| `ezyarticle_personalized_guest_feed_cleanup` | false |
| `ezyarticle_personalized_invisible_post_cleanup` | false |
| `ezylogin_revoke_expired_user_session` | false |

So exactly **1 of 5** cleanup appenders runs out of the box, and the highest-growth tables
(`ezyrating_realtime_snapshots`, `ezydefence_requested_*`, `ezy_run_script_histories`,
`ezymail_mail_histories`) have **no cleanup mechanism at all**. You must watch growth and prune
yourself (see [observability.md](observability.md) §5).

---

## 3. Session/token lifecycle — expired tokens are never swept

- The only token automation is `ezylogin_renew_admin_access_token` (running), which **renews/extends**
  admin tokens — it does not delete anything. Token count grows with zero deletions.
- `ezylogin_revoke_expired_user_session` exists but is **OFF by default**, and even when on it
  *revokes* (status-flip) rather than deletes — it does not reduce table size.
- **Result: `ezy_user_access_tokens` accumulates unboundedly.** Worse, orphaned tokens already exist
  in practice — tokens referencing nonexistent user ids were found live (because user deletion does
  not reliably cascade — see §5).
- `ezylogin_user_sessions` stores rich PII per session: IP address, user-agent, login
  latitude/longitude, login location, device fields. Token expiry settings exist
  (`admin_token_expired_in_day=7`, `user_token_expired_in_day=7`) but expiry only affects validity,
  not row cleanup.

> **Refinement (verification-pass 2026-12-01):** there are **no purge/delete endpoints at all** for
> expired tokens or sessions — probing `/ezylogin/api/v1/access-tokens/expired` (DELETE) and
> `/ezylogin/api/v1/user-sessions/expired` (DELETE) returns 404 (these are phantom routes, not real).
> So expired-token accumulation is not merely un-swept — there is no mechanism to sweep it even
> manually. **Caveat on "unbounded":** because token expiry is ~7 days, expired rows eventually become
> invalid even though they persist — so the risk is bounded accumulation of *dead* rows rather than
> unbounded accumulation of *live* credentials. Still a hygiene/compliance gap (rows never deleted),
> but the live-credential exposure window is TTL-bounded.
>
> **Token encryption note:** the access tokens are encrypted with an **HKDF-derived key** (derived
> from the platform key), not a plain reversible AES-with-stored-key. This is why the token values in
> the DB cannot be trivially reversed even with DB read access — the encryption is derived-key based.
> (This corrects any framing that token-at-rest encryption is simple reversible AES.)

---

## 4. The schema has zero foreign-key constraints — integrity is application-level and incomplete

`SELECT COUNT(*) FROM information_schema.table_constraints WHERE constraint_schema='ezyplatform' AND
constraint_type='FOREIGN KEY'` → **0**. There is not a single foreign-key constraint in the entire
schema. All referential integrity is application-level, and it is demonstrably incomplete (§5). This
means nothing at the DB layer prevents orphaned rows.

---

## 5. User deletion — exists (keyed by username) but does NOT cascade to business data

The deletion surface is keyed by **username**, not numeric id (decompiled `AdminApiUsersController`):

```
DELETE /api/v1/users/{username}         → hard delete (row fully removed), 204
DELETE /api/v1/users/{username}/erase   → anonymize in place (GDPR-style), 204
PUT    /api/v1/users/{username}/archive → soft archive
```
(`DELETE /users/{numericId}` does NOT exist — probing a numeric path returns 404 even for real users.)

**Cascade is incomplete** (verified with a controlled create+delete experiment):

| object | after hard delete |
|---|---|
| `ezy_users` row | removed |
| `ezy_user_access_tokens` | removed (cascade present) |
| `ezy_user_keywords` | removed |
| `ezy_user_meta` | **orphaned** |
| `ecommerce_orders` (`creator_user_id`) | **orphaned** — the row keeps pointing at the deleted user |

By extension (same application-level mechanism, zero FK enforcement): payment subscriptions, mail
participants, workflow participants, and other business data are not reliably cleaned either.

---

## 6. GDPR right-to-erasure — the mechanism is fundamentally broken (CRITICAL)

`DELETE /api/v1/users/{username}/erase` exists but is broken in **two independent ways**:

1. **It anonymizes rather than deletes.** The row persists: username → `UnknownUser{id}`, email →
   `UnknownUser{id}@unknown.user`, display name/phone/url blanked, `status` → `DELETED`. A
   bcrypt-shaped password-hash artifact survives erasure (a 60-char `$2a$10$...` string remains).
   Related-table PII (tokens, sessions, CRM rows, orders, mail recipient data, denormalized email
   copies in `ezymail_mails.mail_to` mediumtext) is **not** touched.
2. **Catastrophic defect — only ONE user can ever be erased per instance.** Erase writes empty-string
   `''` (not NULL) into `activation_key`, which has a UNIQUE index (`key_activation_key`). The second
   erase collides on the duplicate `''` → **HTTP 500 `RollbackException` /
   `SQLIntegrityConstraintViolationException: Duplicate entry '' for key 'key_activation_key'`**
   (bytecode root-caused at `AdminUserService.eraseUser`). The transaction fully rolls back.

**Consequence:** a platform literally **cannot honor more than one right-to-erasure request in its
lifetime**, and even the one it honors is incomplete (anonymize-not-delete, hash artifact survives,
denormalized PII copies persist). This is a **hard GDPR/compliance blocker** for any deployment
subject to erasure obligations. This is a platform-level defect requiring an upstream fix (write NULL
or a unique placeholder into `activation_key` instead of `''`, and cascade/scrub denormalized PII).

**No data-export / portability mechanism** exists anywhere in the API surface either (a GDPR Art. 20
gap).

---

## 7. User PII distribution — broad and partly unstructured

PII for a single user is spread across many tables with no erasure cascade tying them together. In a
fresh sandbox, one user appeared in **9 distinct tables** (`ezy_users`, `ezy_user_meta`,
`ezy_user_keywords`, `ezy_user_access_tokens`, `ecommerce_orders`, `ecommerce_user_order_statuses`,
`ezymail_mail_participants`, `ezymarketing_workflow_participants`, `ezypayment_payment_subscriptions`,
`ezyrating_visitor_sessions`), and schema-wide **59 distinct tables** carry at least one
user-reference column. Raw email strings are embedded in `ezymail_mails.mail_to`/`mail_cc`
(mediumtext, not indexed by user id), so they survive any id-keyed cleanup.

---

## Summary — data-governance posture

| Area | Reality | Severity |
|---|---|---|
| Plugin uninstall | endpoints exist but no clean removal (restart-to-unload, no table-drop, files persist) | MEDIUM |
| Data growth/retention | unbounded growth, no retention schema, only 1/5 cleaners runs | HIGH |
| Token/session lifecycle | expired tokens never swept, orphans exist, sessions carry rich PII | HIGH |
| Referential integrity | zero FK constraints, incomplete application-level cascade | HIGH |
| GDPR erasure | broken 2 ways; only one erase ever possible; anonymize-not-delete | **CRITICAL** |
| Data export/portability | absent | HIGH |
| Backup / DR | strong — see backup-restore.md | LOW (the one well-covered area) |
| Upgrade/rollback | documented — see maintenance-playbook.md | LOW |

**Bottom line:** for any deployment subject to GDPR-style regulation, the platform is
**non-compliant-by-design** as shipped — the erasure mechanism is broken, there is no export, PII is
broadly distributed without cascading cleanup, and nothing enforces retention. Backup/DR and
upgrade/rollback are well-covered, but data governance is the weakest lifecycle area and is not
documented anywhere else in the corpus. Operators needing compliance must build erasure/export/
retention themselves or wait for upstream fixes.
