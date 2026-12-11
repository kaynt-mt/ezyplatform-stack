# Ezymarketing 0.3.8 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact and bounded isolated-runtime evidence integrated; workflow end-to-end JavaScript execution, unsubscribe enforcement, ad-serving behavior and minimal-install dependency resolution remain open  
Scope: free `ezymarketing` plugin 0.3.8, compared with 0.3.7, on EzyPlatform core 1.6.3. This is engineering evidence review, not legal, privacy-certification, accounting, marketing-consent or compliance advice.

## 1. Executive verdict

Ezymarketing is a full marketing-automation and performance-marketing suite: campaigns, static/dynamic participant segments, two workflow execution engines, follow-up triggers, mail-step handlers, advertisements, cost/charge accounting, conversion attribution, short URLs and a competitor/industry data center. It is much more powerful and much more dangerous than a newsletter plugin.

The highest-confidence integrated findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | Dynamic participant segments are an arbitrary server-side JPQL/SQL-like read channel. Direct bytecode proves `fetchParticipantsScript` is passed verbatim as query text to JPA `createQuery(...).getResultList()`; bundled templates declare `contentType=SQL`. Runtime created a benign dynamic segment selecting only lengths and `GET /ezymarketing/api/v1/participant-segments/1/participants-from-script` returned rows shaped as `[id,id,60,64]`, proving direct access to `User.password` and `User.activationKey` fields without exposing their values in evidence. Because the persistence unit can reach cross-plugin entities, an actor with the broad `campaigns_management` feature can potentially read credential material, tokens, orders, vouchers or other ORM-mapped data far beyond marketing scope. Mutating `UPDATE` statements were rejected because this path calls `getResultList()`, so the verified channel is read-only, not write-execute. | Artifact-confirmed + runtime-confirmed |
| Critical/high | Workflow step scripts are a separate server-side JavaScript boundary. Exact bytecode proves `AdminJavascriptWorkflowHandler.handle(Map)` invokes core `AdminJavascriptService.execute(String,Map)` and the handler name is verbatim `java_script_worflow_handler` (misspelled upstream). Existing core corpus evidence verifies unsandboxed Mozilla Rhino with Java host-object/bean access; accounting runtime independently confirmed benign Java-interop probes. In ezymarketing, runtime confirmed steps accept even syntactically invalid JavaScript without parse validation; end-to-end execution through enrollment was not finished; this report does not claim ezymarketing-specific execution was runtime-proven. | Artifact-confirmed boundary + partial runtime |
| High | Shorted URLs have no URL-scheme or status enforcement. Exact-key runtime probes stored `actualUrl='javascript:alert(1)'`; anonymous `GET /shorted/c4ig` returned `302` with `Location: javascript:alert(1)` verbatim. A row whose status is not a valid lifecycle enum value (`BOGUS`) also redirected; this does not prove a properly INACTIVATED row redirects. External `https://example.com/probe` redirects verbatim; that part is intrinsic to a URL shortener. The defect is zero scheme validation plus accepting an unrecognized status; whether a properly INACTIVATED row is blocked is untested because runtime proved only `BOGUS`, not a valid inactive lifecycle transition. Browser execution impact of a `javascript:` `Location` was not tested and is not claimed. | Runtime-confirmed + artifact-confirmed cause |
| High | Delayed/intermediary short-url mode is a conditional server-side request-forgery surface. In non-immediate mode the web controller calls ezyarticle `extractMeta(linkUrl)` for the stored actual URL before rendering the intermediary page. Absolute internal-service URLs are not blocked; relative paths are merely prefixed with the public web base URL. Direct ezyarticle bytecode confirms `Jsoup.connect(...)` with a browser user-agent, 3-second timeout and `followRedirects(true)`, and extracted title/description metadata is rendered into the intermediary page after exceptions are only logged. Only privileged short-url authors can store targets, but public anonymous traffic can then trigger repeated server-side fetches and potentially expose metadata from reachable internal services. Default redirection is `IMMEDIATELY`, so this is configuration-dependent and runtime-untested. | Artifact-confirmed conditional hazard |
| High | Admin list rendering remains a stored-XSS surface even after the 0.3.8 hardening. Campaign and workflow list JavaScript builds HTML strings containing raw `campaign.name`, `campaign.displayName`, `workflow.name` and creator names, then inserts them with `.html(...)`. Input converters pass names through without HTML sanitization. The 0.3.8 release fixed the delete-confirmation modal interpolation but did not fix list rendering. Runtime execution was not tested; classify as artifact-confirmed injection surface, not a proven browser exploit chain. | Artifact-confirmed |
| High | Advertising contract/cost accounting can silently lose money when currencies mismatch. Both click and website-impression cost appenders either add an ERP sell-contract charge or fall back to marketing daily cost. `addChargeIfSellContract` returns true when a cost-rate currency differs from the contract currency even though it adds no charge; the callers then skip the fallback daily cost. This is artifact-confirmed monetary undercount behavior, not runtime-tested. | Artifact-confirmed monetary undercount, runtime-untested |
| High | Conversion attribution can be manipulated by any authenticated user. The public web ingestion endpoint correctly derives `userId` from the authenticated session rather than trusting the request, validates activated `ON_SITE` conversion types, embeds the user id in the event key, and has a database `UNIQUE KEY key_event_key`. Those are real positives. However the appender trusts a client-supplied `trackingCode` first and only falls back to user/IP session attribution; nothing proves the submitter owned or generated that tracking code. Any authenticated user can therefore fire conversions against arbitrary tracking codes and distort campaign economics. The public request has no amount field; amount-bearing attribution is internal/schema-level, not user-controlled through this endpoint. | Artifact-confirmed + runtime positive controls |
| High | Campaign/workflow vocabulary and error-boundary validation are weak. Runtime persisted `type=BOGUS_TYPE`/`status=BOGUS_STATUS` in campaigns and `type=BOGUS_TYPE` in workflows despite exact enums existing. Negative campaign start/end times returned success but silently stored `NULL`; empty campaign/step bodies produced bare 500 `PersistenceException`; invalid workflow step enums also reached persistence as 500. Short-url bogus statuses persisted and still redirected. | Runtime-confirmed |
| High | The marketing workflow executor shares the custom-loop stop/restart hazard family. Bytecode shows the same `EzyFutureTask` stop-future design as omnichannel. Runtime observed `PUT /settings/marketing-workflow-executor/restart` produce no response within 8 seconds while start/stop succeeded; the follow-up executor restart returned 204. Integrate this only as intermittent/state-dependent endpoint no-response evidence, not proof of one universal deadlock mechanism. | Artifact-confirmed hazard + runtime-observed no-response |
| High | Batch workflow execution has duplicate-side-effect and partial-batch hazards. Steps with no delay are treated as runnable without consulting the participant’s last-run step guard; the executor invokes the handler first and only afterward checks whether the step is after the last-run step. Handler exceptions are not isolated per participant, so one failing participant/handler can abort the rest of that workflow-run batch while outer scan bookkeeping continues. Runtime did not execute workflows, so exact duplicate/loss frequency is unresolved but the artifact ordering is direct. | Artifact-confirmed ordering hazard, runtime-untested |
| High | Follow-up enrollment is lossy under partial failures. The executor scans up to 100 trigger events, catches per-event enrollment exceptions, then advances `lastScannedId` to the last fetched event regardless of whether individual enrollment succeeded. Events filtered out by `enrollFromTime` are intentionally skipped, but exception-caused enrollment failures are also not retried. | Artifact-confirmed by parent control-flow reading |
| Medium | Conversion/order statistics are dependent on fragile cross-plugin cursors. `AdminMarketingAdvertisementOrderAppender` reads ecommerce order histories only up to `ezyrating_journey_orders_appender_page_token`; if ezyrating's journey appender is off or behind, marketing attribution stalls even though ezymarketing's own appender is enabled. Conversion/order appenders default to token `0`, but their batch cursor extraction uses the last scanned row id, so rows that fail attribution or produce no statistic are not obviously retried once the cursor advances. Exact core `AdminDataAppender` commit timing is not re-verified here. | Artifact-confirmed dependency + cursor risk needing runtime confirmation |
| Medium | Automation is safely off by default but silently inert. No ezymarketing data appender overrides `defaultStarted`; both custom executors start only from persisted boolean settings. Fresh-install settings evidence showed no executor flags. Operators must explicitly enable indexers, click/session/conversion/cost appenders and the two executors; otherwise segmentation, statistics, attribution and workflows appear configured but do nothing. | Artifact-confirmed + runtime settings evidence |
| Medium | Migration surface is broad and destructive historically. There are 17 SQL scripts, 19 plugin-owned tables / 286 columns, 15 unique keys, zero foreign keys. `alter-tables-2.sql` destroys legacy raw per-IP ad tables and drops columns after partial count backfill; `alter-tables-100.sql` mutates ezyrating, ecommerce and core `ezy_data_meta` indexes. These scripts are not new in 0.3.8 and will not rerun on a 0.3.7→0.3.8 upgrade if already tracked, but they matter for older upgrades and for understanding schema ownership. | Artifact-confirmed |
| Medium | The plugin has a hard undeclared ezyrating dependency. `module.properties` declares only `ecommerce,ezyarticle,ezymail,ezysupport`, while compile metadata, bytecode and SQL use ezyrating repositories/entities/tables. Whether marketplace installation auto-resolves ezyrating through another path or fails on a minimal install is unresolved. | Artifact-confirmed dependency mismatch, install impact open |
| Positive | Conversion ingestion is stronger than expected in exact tested paths: anonymous submission does not create conversions (though it errors as bare 500 rather than clean 401), invalid conversion types are rejected, replay of the exact same type/key returns the same id without duplicate rows, event keys embed the server-side user id, and `key_event_key` is unique. | Runtime-confirmed + schema-confirmed |

## 2. Release delta 0.3.7 → 0.3.8

Artifact hashes independently match in parent and lane evidence:

| Version | SHA256 | Size |
|---|---|---|
| 0.3.7 | `2a9bb7b7600529ad3453d187d80bea0c108af3be3aad01f3cbba45e23ce04221` | 1,567,558 |
| 0.3.8 | `512fd843695959b2c70d487b7f1d9fdee1c3c3f7c79467c199ba5ef786da3a64` | 1,567,964 |

Direct class-hash comparison found **zero added, removed or changed `.class` entries** in sdk/admin-plugin/web-plugin. SQL scripts are unchanged. The meaningful runtime change is four detail templates replacing inline JavaScript-string interpolation in delete confirmations with `data-*` attributes plus client-side `encodeURIComponent`. `dependencies.xml` also bumps compile-time dependency versions (ecommerce, ezyarticle, ezymail, ezyrating, ezysupport). Therefore 0.3.8 is best described as **template escaping hardening plus build dependency metadata alignment**, not a behavior or migration release.

The hardening is incomplete: list templates still interpolate names into HTML strings and insert them with `.html(...)`. Do not treat 0.3.8 as a complete stored-XSS fix.

## 3. Route and authorization surface

Parent exact inventory from annotations:

| Lane | Unique method+URI routes | Notes |
|---|---:|---|
| Admin API | **85** | all scanned controllers are `@Authenticated`; broad `@EzyFeature` boundaries below |
| Admin view | **35** | management pages for campaigns, ads, short URLs, workflows, costs, competitors, strategies and settings |
| Web | **9** | 7 primary routes plus `/s/{uri}` as an alias of `/shorted/{uri}` |

In words, the exact inventory is 85 unique admin API method+URI routes. The older corpus count of “89 API routes” is superseded. It conflated web/admin surfaces and aliases.

Important feature boundaries:

| Feature | Power attached |
|---|---|
| `campaigns_management` | campaign CRUD plus participant-segment CRUD and the arbitrary dynamic-query read endpoint |
| `workflows_management` | workflow/step/run control plus JavaScript handler authoring |
| `shorted_url_management` | creation of public redirect targets with no scheme validation |
| `settings_management` | executor start/stop/restart and advertising/redirect settings |
| `advertisements_management`, `marketing_cost_management`, `marketing_strategy_management`, `data_management` | ad/cost/strategy/data-center surfaces |

Web surface:

- `POST /ezymarketing/api/v1/conversion-events/add` — `@Authenticated`;
- `GET /advertisements/{id}/click` — `@Authenticatable`, records click attribution then redirects to the ad target;
- public advertisement listing/position/popup/settings/embed endpoints;
- public `GET /shorted/{uri}` and `/s/{uri}`.

Runtime confirmed unauthenticated admin campaign access returns 401. Conversion anonymous submission does not create conversions, but errors with bare 500 rather than a clean 401; the exact failure layer is unresolved.

There are also trusted internal system-event integration contracts. `create_shorted_url` creates an ACTIVATED short URL from supplied `actualUrl` without the admin controller's already-thin validation layer and returns the public `/s/{uri}` link; `ezymarketing_add_conversion_event` accepts trusted caller-supplied conversion metadata. These are useful plugin composition points only if the system-event bus is server-internal. If exposed through an external/graphql bridge or broad whitelist, they bypass endpoint-level trust assumptions and become severe redirect/conversion injection surfaces. External reachability is unresolved.

## 4. Script boundaries — decisive correction

The old corpus answer to open question 19 was wrong because it merged two different mechanisms.

### 4.1 Participant segment scripts are query text, not JavaScript

Direct bytecode chain:

```text
AdminEzyMarketingParticipantService
  -> AdminEzyMarketingParticipantRepository.findParticipantByScriptAndLastId(script,lastId,limit)
  -> createQuery(entityManager, script, parameters)
  -> setFirstResult(0)
  -> setMaxResults(limit)
  -> getResultList()
```

Bundled templates all declare `contentType=SQL`; example:

```sql
SELECT DISTINCT e.id, e.id, e.email, e.phone
FROM User e
WHERE e.id > ?0
ORDER BY e.id ASC
```

Runtime proof used a benign length-only query. The response rows contained password length `60` and activation-key length `64` for fixture users, not raw secrets. This is enough to prove direct field access. Invalid entity/query text produces 500; blank script returns an empty list; mutation-style `UPDATE` is rejected because the execution path is read-oriented.

Security interpretation:

- the query author is not merely choosing marketing participants; they can shape arbitrary JPQL SELECT output inside the ORM scope;
- the endpoint returns arrays to the caller, so this is a data-exfiltration channel, not just an internal optimizer;
- no query whitelist, parser, entity restriction or field restriction is visible;
- the participants-from-script endpoint also passes caller-controlled `limit` straight toward `setMaxResults` without the common page-size validation used elsewhere, so large-result extraction/database pressure is not capped at this layer;
- the control that remains is role/feature assignment, not the query engine;
- the workflow executor independently executes the same stored `fetchParticipantsScript` while processing runs, and any non-STATIC type with nonblank script follows the dynamic path; deleting operator access does not neutralize already-stored query automation.

### 4.2 Workflow step scripts are JavaScript through core Rhino

Exact bytecode:

```text
AdminJavascriptWorkflowHandler.handle(input)
  -> core AdminJavascriptService.execute(handlerScript, input)
getName() -> "java_script_worflow_handler"
```

The plugin jars do not bundle Rhino because the engine belongs to core. Existing core evidence in this corpus verifies `initStandardObjects()`, no `ClassShutter`, no timeout/memory cap, and a `getBean` bridge. Runtime in this plugin confirmed save-time acceptance of arbitrary/invalid script text but did not complete a full enrollment-to-execution chain. Therefore treat script authoring as code-execution-equivalent based on artifact plus core evidence, while keeping the ezymarketing end-to-end runtime row open.

## 5. Conversion ingestion and attribution

### 5.1 Positive ingestion controls

`WebApiMarketingConversionEventController.conversionEventsAddPost`:

- requires an authenticated user and takes `userId` from the session, not the request body;
- requires an activated conversion type whose origin is `ON_SITE`;
- trims conversion type/event key, checks tracking-code trimmed length without normalizing the stored tracking code, and enforces event-key length;
- builds `eventKey` as `conversionType:userId[:clientEventKey]`;
- exposes no quantity/amount/user-id fields in the public request, so web submissions use the model default quantity 1 and zero amount/currency metadata;
- uses application-level lookup-before-insert and the schema has `UNIQUE KEY key_event_key`.

Runtime confirmed invalid `PURCHASE`/bogus types rejected, exact replay returns the same id with no duplicate rows, a second user with the same client key creates a distinct row because the key embeds the user id, and no-key replay is idempotent for the same user.

### 5.2 Attribution trust defect

`AdminMarketingConversionEventAppender` first resolves `trackingCode` directly to an advertisement; only if that fails does it search visitor sessions by authenticated user id and then normalized IP within the conversion type's attribution window. Therefore a user can claim another ad's tracking code if they know or guess it. The code is unique but not a secret capability proof.

Runtime did not enable the attribution appender or measure resulting statistics, so the exact economic impact path remains artifact-confirmed rather than runtime-reproduced.

There is also a trusted internal system-event path named `ezymarketing_add_conversion_event`. Unlike the public web controller, `AddConversionEventEventHandler` accepts caller-supplied `userId`, `fromIp`, `quantity`, `amount`, `currencyId`, `occurredAt` and exact `eventKey`, requiring only nonblank conversion type/event key before calling the shared service. The shared service does reject nonpositive quantity, unknown/inactivated conversion types and `PLATFORM`-origin types, but it silently returns id 0 for those cases; it does not impose the web controller's stricter `ON_SITE` requirement. This is appropriate only as a trusted server/plugin integration contract; it bypasses the web endpoint's session-derived identity, stricter ON_SITE conversion-type validation and key derivation. Whether it can be reached externally depends on the core/graphql system-event bridge whitelist and remains unresolved; do not treat the public endpoint's positive controls as covering this internal path.

### 5.3 Order attribution and money semantics

`AdminMarketingAdvertisementOrderAppender`:

- scans ecommerce order histories, but only up to ezyrating's journey-order cursor;
- emits `ORDER` when the order is placed now and `PAID_ORDER` when paid amount increases;
- uses the order/session linkage recorded by ezyrating journey steps;
- looks back 30 days and up to 50 sessions for multi-touch attribution;
- divides linear attribution amount by touch count with scale 4 and `RoundingMode.HALF_UP`;
- treats non-default-currency paid amounts as zero rather than converting them.

The dependency on ezyrating is architectural, not incidental: ezymarketing both mutates ezyrating indexes in migrations and consumes ezyrating journey/session data. If ezyrating is absent, disabled or behind, marketing attribution is incomplete.

## 6. Workflow engines and follow-up automation

There are two custom executors, independent of normal data appenders:

- `marketing-workflow-executor` scans workflow runs and participant segments;
- `marketing-follow-up-workflow-executor` scans trigger events, enrolls participants, executes due steps and maintains statistics.

Both are master-server gated and controlled through dedicated settings routes. Both use custom threads and stop futures rather than the normal core data-appender implementation.

### 6.1 Stop/restart hazard

`AdminEzyMarketingWorkflowExecutor.stop()` unconditionally assigns a new future and blocks on `get()`; the worker is the only completion path. `AdminEzyMarketingFollowUpWorkflowExecutor.stop()` checks active first and orders assignment slightly differently, but parent control-flow analysis still shows a race if the worker exits around the stop transition. Runtime observed:

```text
workflow start -> 204
workflow stop -> 204
workflow restart -> no response within 8 seconds
follow-up start/stop/restart -> 204
```

This proves an intermittent/state-dependent no-response operational hazard, not a universal deadlock and not which exact race fired.

### 6.2 Batch workflow execution ordering hazards

Campaign workflow execution has two artifact-visible side-effect hazards even before considering JavaScript power:

1. **Immediate steps can duplicate side effects.** `isRunnableStep` returns true immediately when a step has no delay metadata, without checking `isStepAfterLastRunStep`. The executor then invokes the handler and only afterward performs the last-run-step bookkeeping check. Delayed steps do go through the ordering guard before execution. Exact runtime duplication frequency depends on run type/pagination/retry behavior and was not tested.
2. **One participant can abort a batch.** Handler exceptions are not caught around each participant inside `runWorkflowSteps`; they propagate to the per-workflow-run catch. Remaining participants/steps in that run are not processed in that scan. Whether a later scan retries them depends on run/cursor state and remains untested.

### 6.3 Follow-up enrollment cursor loss

The trigger providers scan core user registrations, ezyrating item actions, ecommerce order histories or shopping-cart products. `enrollParticipants` catches exceptions around each enrollment but still updates `lastScannedId` to the last event in the fetched batch. Consequently a transient database/entity error can permanently skip that event. There is no per-event retry/dead-letter state.

Trigger semantics are exact and sometimes surprising:

- `USER_REGISTER` scans core user registrations;
- `ITEM_ACTION` supports post `VIEW/CLICK/SCROLL` and product `VIEW/CLICK/ADD_TO_CART` schemas;
- `ABANDONED_CART` requires exit-on-purchase in its schema;
- `PURCHASED` scans order-history rows whose status is either `UNPAID` or `PAID`, so the trigger name does not mean only paid orders.

Positive enrollment design facts retained from the prior live recipe:

- follow-up enrollment is trigger-driven only; there is no direct enrollment endpoint;
- `enrollFromTime` is epoch milliseconds and defaults in a way that excludes pre-existing users;
- once the executor is genuinely running, new registrations can enroll within seconds;
- `ONCE_PER_ITEM` relies on the unique participant/anchor fallback rather than its own policy class returning true.

### 6.4 Unsubscribe boundary

`AdminUnsubscribedFollowUpExitCondition` checks the user's current email against ezymail unsubscribed rows when the trigger has `exitOnUnsubscribe=true`. The executor evaluates exit conditions before running the next due step and marks the participant `EXITED` instead of sending. This is a real conditional control. It does not prove global suppression: workflows can set the flag false, and ezymail-level enforcement/out-of-band sends are outside this plugin boundary. Runtime verification remains open.

## 7. Advertising, click tracking and cost economics

Ad click redirect is `@Authenticatable`, not strictly authenticated. It records an ezyrating `CLICK` user-item-action row with truncated ad name/url, user id or 0, raw normalized client IP, user-agent, requested domain and referrer, then redirects to the ad target. Exceptions are caught/logged, so tracking failure should not block redirection.

`AdminMarketingAdvertisementClickAppender` consumes those ezyrating rows, aggregates clicks by ad/date, writes daily statistics, calculates click cost using current cost rates and either attaches charges to a sell contract or writes daily cost rows. `AdminMarketingWebsiteAdvertisementCostAppender` charges impressions by comparing cumulative `request_count` with `counted_request_count`; when first enabled after serving has already occurred, the whole backlog is attributed to the processing date rather than the original impression dates. Runtime did not verify end-to-end serving/counting.

Cost storage uses string/decimal-style money columns (`char(85)` in conversion events and decimal-oriented cost models), consistent with the platform. Internal calculations use `BigDecimal`; foreign-currency handling is incomplete where statistics are normalized only in the default currency.

## 8. Migration and schema boundary

### 8.1 Schema inventory

19 plugin-owned tables / 286 columns, zero foreign keys, 15 raw `UNIQUE KEY` declarations. Major groups:

- campaign/segments: campaigns, campaign-participant-segments, participant-segments, participant-segment-participants;
- workflow state: workflows, steps, runs, triggers, participants, step logs, statistics, run-participant linkage;
- ads/economics: advertisements, cost rates, daily costs, daily statistics, conversion types/events;
- utility: shorted URLs.

Runtime fresh schema inventory matched exactly these 19 table names.

### 8.2 Destructive/cross-plugin scripts

`alter-tables-2.sql`:

- drops legacy raw per-IP tables `ezymarketing_ip_ads_clicks`, `ezymarketing_ip_ads_position_requests` and `ezymarketing_ip_ads_requests`;
- copies current aggregate counters into new counted columns, but later drops `counted_click_count` again while `counted_request_count` remains in the final schema; aggregate `click_count` itself survives because it already existed;
- drops legacy `referer_id` after reshaping the model.

Raw per-IP legacy rows are irrecoverable once dropped. This is not a 0.3.7→0.3.8 new risk because SQL is unchanged between those versions, but it is decisive for older upgrades.

`alter-tables-100.sql` adds indexes to:

- `ezyrating_user_item_ratings`;
- `ezyrating_user_item_actions`;
- core `ezy_data_meta`;
- `ecommerce_order_products`;
- `ecommerce_orders`.

This is the broadest cross-plugin mutation surface in the current chain: ezymarketing depends on and mutates the schema of two sibling plugins plus core metadata.

### 8.3 Migration-runner implications

Existing core migration evidence establishes filename-keyed once-only execution, base scripts before alphabetical alter scripts, and statement-level error tolerance. Applying that mechanism here:

- SQL files unchanged 0.3.7→0.3.8 will not rerun on that upgrade;
- fresh installs already create current indexes/columns, so several old alter statements fail as tolerated no-ops;
- `alter-workflow-run-index.sql` drops `key_campaign_participant_segment_id_workflow_id` while the current base create script already uses `index_campaign_participant_segment_id_workflow_id`; exact historical upgraded-schema outcomes need a real old-version rehearsal;
- no rollback/down scripts exist. External database backup is mandatory before upgrades that run destructive alters.

## 9. ERP advertising-contract boundary

Ezymarketing has a real, event-driven ERP integration even though it does not depend on ERP classes directly:

- it answers `ezyerp_fetch_contract_types` with contract type `ADVERTISING` and marketing cost-type message keys;
- it answers `ezyerp_validate_contract_charge_source` only when the advertisement exists and its `contractId` matches;
- it answers `ezyerp_fetch_contract_charge_source_map` with ad names and admin detail URLs;
- it submits click/impression charges through `ezyerp_add_contract_charges` with deterministic charge keys such as `ezymarketing_advertisements:{ad}:{costType}:{date}:{fromId}-{toId}`;
- it listens to `ezyerp_contract_status_changed`: activation resumes `SUSPENDED` ads, ending inactivates active/suspended ads, and every other status transition suspends active ads;
- it listens to `ezyerp_contract_charge_added` for `sourceType=ezymarketing_advertisements` and `direction=BUY`, then mirrors amount/quantity into marketing daily costs.

Direct ERP bytecode inspection confirms batch charge insertion dedupes existing charge keys before insert. That is a positive idempotency control at the ERP boundary. Two operational caveats remain: the ezymarketing charge-added mirror aggregates by `(source,type,date)` without using a charge id/key as its own dedupe key, and runtime did not verify whether every batch/manual ERP charge path emits the mirror event exactly once. Therefore ERP and marketing cost reports must be reconciled rather than assumed identical.

This boundary is not Vietnamese statutory accounting evidence. It is contract/cost operational evidence only; invoice, tax, voucher and ledger correctness remain in the accounting/ezyerp deep-dives.

## 10. Privacy and personal-data boundary

Ezymarketing is a high-density behavioral/personal-data plugin:

- conversion events store authenticated user id, raw normalized client IP, tracking code, quantity/amount/currency and occurrence time;
- ad clicks write raw IP, user-agent, domain, referrer, ad target and user id into ezyrating action history;
- attribution joins behavior by user id and IP across sessions;
- abandoned-cart, purchase, product-view and post-view triggers consume behavioral ecommerce/ezyrating data;
- workflow participants carry user ids and anchor items; step logs record outcomes/messages;
- email counters infer send/read/open/click/unsubscribe behavior through ezymail metadata.

No plugin-level consent check, purpose limitation, retention worker, anonymization job or user suppression list was found beyond conditional follow-up exit-on-unsubscribe. This report does not decide Vietnamese personal-data, consumer, marketing or international privacy legality; operators need a separate legal/compliance review before production use.

## 11. Runtime evidence actually established

Bounded runtime evidence, all in an isolated sandbox:

1. exactly 19 plugin-owned tables existed after install;
2. anonymous admin API access returned fast 401;
3. conversion ingestion exact-payload behavior as described above;
4. campaign bogus vocabulary persistence, negative-time nulling and empty-body 500;
5. marketing workflow restart no response within 8 seconds once; follow-up restart 204;
6. arbitrary JPQL length-only read through dynamic segments; mutation rejected;
7. workflow step script text accepted without parse validation;
8. exact-key short-url creation and redirects, including verbatim `javascript:` and bogus-status redirect.

Runtime did **not** establish: workflow JavaScript end-to-end execution, unsubscribe suppression, ad serving/click aggregation, delayed-mode SSRF behavior, browser execution of `javascript:` redirect targets, minimal-install dependency resolution, or real external mail/provider behavior.

## 12. Operational guidance

- Treat `campaigns_management` as database-read-equivalent until dynamic queries are constrained; do not grant it to ordinary marketing operators.
- Treat `workflows_management` as server-code-execution-equivalent because workflow scripts reach core Rhino.
- Treat `shorted_url_management` as a public-redirect/security boundary; audit existing rows and disable intermediary mode until URL validation exists.
- Back up the database before any upgrade from pre-0.3.x versions; destructive legacy ad-table drops and cross-plugin index mutations have no rollback scripts.
- Start executors/appenders deliberately and monitor settings/page tokens. Do not casually probe workflow restart in production; use client timeouts and thread dumps only in a sandbox.
- Verify ezyrating installation/journey appenders before trusting marketing attribution.
- Do not read “executor started” or “mail step succeeded” as proof of delivery or attribution correctness; inspect downstream ezymail/ezyrating/ecommerce state.

## 13. Independent lane artifacts and corrections

- [Artifact/migration lane report](ezymarketing-03x-artifact-crosscheck-2026-12-10.md) with parent correction banner.
- [Artifact supplemental delta](ezymarketing-03x-supplemental-delta-2026-12-10.md).
- [Runtime lane report](ezymarketing-0.3.8-runtime-crosscheck-2026-12-10.md) with parent correction banner.
- [Redacted runtime evidence index](runtime-evidence-ezymarketing-2026-12-10/README.md).

The central report above controls where lane wording conflicts with parent bytecode or later correction rounds.
