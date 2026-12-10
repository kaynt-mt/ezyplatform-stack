# Ezyrating 0.4.6 parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY artifact evidence. Independent artifact/runtime lanes could not be created because organization quota was exhausted; this file is not an independent review.
Scope: marketplace `ezyrating` 0.4.4/0.4.5/0.4.6 packages, with javap bytecode inspection of 0.4.6 and selective bytecode comparison.

## Artifact matrix summary

| Area | Verdict | Evidence |
|---|---|---|
| Release nature 0.4.5→0.4.6 | confirmed narrow | zero normalized class-hash differences across admin plugin, web plugin and SDK; meaningful content change is `stars.html` data-attribute fix plus metadata/dependency pins |
| 0.4.4→0.4.5 bytecode delta | confirmed narrow | one SDK interface class changed: `UserItemActionHistoryRepository` removed `findFirstIdByUserItemRatingId`; admin/web implementation bytecode unchanged |
| Route surface | corrected | exact bytecode inventory: 48 admin routes and 10 web routes, not 35 admin routes |
| Table surface | confirmed | 23 `ezyrating_*` tables / 258 columns in isolated runtime |
| Admin auth posture | positive artifact control | admin API controllers are `@Authenticated` and feature-annotated; web action ingestion and rating add/list are `@Authenticatable`, mutations are `@Authenticated` |
| Server-side Excel parser | refuted | no server-side workbook parser; import is client-side SheetJS followed by repeated admin `POST /user-item-ratings/add` calls |
| Excel import transactionality | refuted | browser recursion continues after failures; no rollback or server batch transaction exists |
| Admin rating validation | confirmed weak | required/nonnegative checks only; no item-type whitelist, rating-type vocabulary, upper point bound, feedback length cap, script/html rejection or item existence validation |
| Public rating validation | confirmed partial | rateable item type and nonnegative point enforced; no upper point bound, rating-type vocabulary, item existence or purchase verification |
| Feedback rendering chain | confirmed dangerous | rating feedback becomes published ezyarticle `RATING_FEEDBACK` HTML post and public template inserts feedback through jQuery `.html()` |
| Trusted system event ingestion | confirmed bypass | `ezyrating_add_user_item_action` inserts arbitrary map fields without controller validation/cooldown; it requires `fromUserId` non-null and is a trusted-server-only boundary |
| Appender framework | confirmed fragile ordering | core advances cursor only after `addDataRecords`; exceptions prevent cursor advance but writes are nontransactional, so partial side effects can replay |
| Ecommerce attribution currency | confirmed lossy mismatch behavior | journey paid amount is zero unless order/history currency equals default currency; malformed amount logs and returns zero |
| Journey watermark dependency | confirmed | order appender reads only histories at/before watermark advanced by journey-action appender; if actions are unstarted/behind, orders can wait or be skipped operationally |
| Active visitor retention | confirmed bounded cache only | cleanup deletes active visitors older than 7 days once daily, but only as part of appender processing; raw action/rating/session tables have no equivalent pruning |
| Migrations | confirmed noisy/non-idempotent | 20 scripts; repeated fresh boot logs duplicate/missing-index errors; cross-plugin `ALTER TABLE ecommerce_shopping_carts` exists; no DROP TABLE/COLUMN found |

## Exact artifact findings

### 1. Release deltas

0.4.5→0.4.6 has no normalized class-bytecode difference in any of the three jars. The visible template fix is:

```diff
- th:attr="onclick=|onStarClick('${inputType}', ${inputId}, ${i})|"
+ th:data-input-type="${inputType}" th:attr="onclick=|onStarClick(this.dataset.inputType, ${inputId}, ${i})|"
```

Dependency metadata moves to ecommerce 1.5.9, ezyarticle 1.5.8, ezymail 0.3.4. These are compile/package pins; module runtime dependencies remain names only. 0.4.6 is therefore not a security or behavior hardening release.

### 2. Exact route inventory

Bytecode inventory found **48 admin method+URI routes** and **10 web method+URI routes**. Admin highlights:

- 11 customer-journey API routes plus 10 statistics API routes;
- rating CRUD/list admin APIs, including `POST /user-item-ratings/add` used by the Excel modal;
- settings, shopping-season, item aggregate, action/history inspection routes;
- admin view routes for dashboard, settings, journeys, actions, ratings.

Web surface:

- `POST /ezyrating/api/v1/user-item-actions/add` — `@Authenticatable`;
- `POST /api/v1/user-item-ratings/add` and `GET /api/v1/user-item-ratings` — `@Authenticatable`;
- `POST /save`, `POST /toggle`, `DELETE`, `GET rated-point` — `@Authenticated` and keyed by injected authenticated user id;
- view routes `/ezyrating/user-ratings` and product rating pages.

### 3. Validation asymmetry

Public rating validation enforces item type membership, positive item id, required rating type, nonnegative point, max feedback length, rejects literal script/iframe tags, and applies balanced-HTML checking. It does **not** enforce an upper point bound, rating-type vocabulary, item existence, purchase/ownership entitlement, or feedback output sanitization.

Admin validation is much weaker: required/nonnegative checks and optional username existence only. It does not enforce rateable item types, feedback length, script/iframe rejection, balanced HTML, upper points or rating-type vocabulary. This is intentional-looking admin power but means imported/migrated external feedback must be treated as active content.

### 4. Excel import is browser-side fan-out

The import modal uses SheetJS in the admin browser. For each row it builds a JSON object and calls `/ezyrating/api/v1/user-item-ratings/add` one row at a time. On failure it still proceeds to the next row and then closes/refreshes. There is no server-side Excel parser, all-or-nothing transaction, idempotency key or rollback. Preview rows are concatenated into HTML and inserted with `.html()` without output encoding.

### 5. Appender and integration boundaries

Core `AdminDataAppender.doAppend` order is: load page token → query up to 100 → filter/convert → `addDataRecords` → extract/advance/persist cursor. Exceptions abort before cursor advancement but there is no transaction around database writes. Ezyrating sometimes writes per-row `DataMeta` processed flags after aggregate mutation; a failure between those phases can duplicate aggregate increments for unflagged rows even though flagged rows are filtered on retry.

The journey-order appender reads ecommerce order-history rows only up to a watermark maintained by the journey-action appender. If that upstream appender is stopped or backlogged, order attribution cannot be treated as current. Paid revenue uses default-currency matching: if order/history currency differs from the default currency, recorded paid amount is zero rather than converted.

### 6. Migration posture

20 SQL scripts exist. No `DROP TABLE` or `DROP COLUMN` was found; obsolete index drops exist. `alter_add_shopping_cart_index_100.sql` mutates foreign `ecommerce_shopping_carts` by adding `index_created_at_status`. Fresh-install runtime converged to the final 23-table schema but logs repeated duplicate/missing-index SQL errors. This is noisy convergence, not clean idempotence. Older-version upgrade correctness remains open.
