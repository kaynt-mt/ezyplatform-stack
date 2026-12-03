# Plugin integration playbook — how to reuse the platform

> **Track A — how-to / using / operating** *(mixed — primary A)*. Primarily a hands-on how-to-integrate playbook. Its genuine Track B contribution is the **runtime-verified caveat layer** (which patterns actually hold at runtime and which bite) — see the Track B docs in the [docs index](README.md#the-two-research-tracks).

This is the hands-on reference for **how to actually integrate** with EzyPlatform
core services and existing plugins when you build your own plugin. It answers
"which class do I extend, which service do I inject, which annotation do I use,
and what's the catch?" — with real code patterns, not just lists of endpoints.

> **Foundation first (noted 2026-12-02).** The structural patterns in this playbook (base controllers
> to extend, the entity/repository/model/service/converter/request/response/validator layering,
> interceptors, i18n, migrations, checkstyle) are **already documented in two authoritative places you
> should read first**: (1) the generated project's own `AGENTS.md`/`SKILL.md` — the coding rules the SDK
> scaffolds into every new project, which the maintainer's
> [`ezy-develop`](../skills/upstream/ezy-develop/SKILL.md) step 4 tells you to read before writing code;
> and (2) the official youngmonkeys.org guides. **This playbook is not a replacement for those** — much
> of its skeleton is a re-organized restatement of them. Its genuine contribution is the **runtime-verified
> caveat layer** the official sources do not give you: which of those patterns actually hold at runtime
> and which bite (e.g. `@EzyTransactional` not rolling back, the notification no-idempotency verdict, the
> `Reactive` shared-thread-pool starvation trap, cron Sunday-0/AND-semantics quirks). Read the generated
> project's rules and the official guides for the patterns; use this playbook for the verified catches.

Use it with:
- [plugin-selection-guide.md](plugin-selection-guide.md) — **what** to reuse (which plugin)
- [plugins/integration/identity.md](plugins/integration/identity.md) — deep-dive: EzyLogin + EzyAccount
- [plugins/integration/mail-marketing.md](plugins/integration/mail-marketing.md) — deep-dive: EzyMail + EzyMarketing
- [plugins/integration/commerce.md](plugins/integration/commerce.md) — deep-dive: Ecommerce (PaymentService/DeliveryService SPI)
- [plugins/integration/work-plugins.md](plugins/integration/work-plugins.md) — deep-dive: ezysupport + ezycrm + task + meeting
- `docs/plugins/coexistence.md` — how to be a good neighbor on a shared host
- `docs/research/core-service-reuse-boundaries.md` — when to reuse vs own
- `docs/plugins/pilot-verification.md` — how to prove it works

The patterns here are distilled from the official youngmonkeys.org guides and
the stack's runtime-verified evidence. **Verify signatures on your pinned 1.6.1
runtime** — this is point-in-time documented behavior.

---

## 1. Identity and access — the foundation of every feature

Almost every plugin needs "who is this user and may they do this?". **Reuse the
platform identity; never build your own user table.**

### Web (member-facing) authentication

Extend `WebAuthenticationInterceptor`:

```java
@Interceptor
public class AuthenticationInterceptor extends WebAuthenticationInterceptor {

    // Routes that are public BUT where you still want userId when present:
    @Override
    protected Set<String> getCanBeUseUserIdUris() {
        return Sets.newHashSet("/", "/products", "/products/{id}");
    }

    // Turn on per-feature permission checks (optional, deeper control):
    @Override
    protected boolean needToCheckPermission() {
        return true;
    }
}
```

Then mark controllers/methods:

```java
@Api
@Authenticated                      // requires login
@Controller("/api/v1")
public class ApiOrderController {

    @EzyFeature("seller")           // requires the "seller" feature/role
    @DoPost("/orders")
    public ResponseEntity createOrder(@UserId long userId, ...) { ... }
}
```

**The rules that bite people (runtime-verified):**
- **Web does not require login by default** — you must add the interceptor.
- **`@UserId` injects the Web user id.** Admin cookies do NOT authenticate Web
  routes — admin and member identities are distinct (verified in pilot).
- **`@EzyFeature` is permission, not membership.** It checks a feature/role flag;
  it does not prove the user owns the resource. You still authorize business data
  yourself (`does this order belong to this user?`).
- Hiding a button in the UI is not access control — enforce on the server.

### Admin authentication

Same idea, different lane: `@Authenticated`, `@AdminId`,
`@AdminRoles AdminRolesProxy`, `@EzyFeature`. Use Admin for operations/config,
not as the business UI.

### Passing user data to every view

Inject per-user variables into all views by extending `WebViewDecorator`:

```java
@EzySingleton
@AllArgsConstructor
public class MyWebViewDecorator extends WebViewDecorator {

    private final WebShoppingCartService shoppingCartService;

    @Override
    protected void decorateWithUserData(
        HttpServletRequest request, View view, UserModel user
    ) {
        Reactive.multiple()
            .register("cartCount",
                () -> shoppingCartService.getShoppingCartProductCountByOwnerId(user.getId()))
            .blockingConsume(map -> view.setVariables(map.valueMap()));
    }
}
```

**Avoid database queries when rendering the shared menu** — it runs on every page.

---

## 2. Internal events — lightweight in-process composition

Use `EventHandlerManager` to decouple producers from consumers **inside one
component** (admin or web). This is the default way to react to something without
direct coupling.

**Critical limit (verified):** this is **in-process dispatch, not a durable queue.**
Events are per-component (admin ≠ web ≠ socket) and cannot cross servers. Keep
your durable audit/outbox in your own tables.

### Emit an event

```java
@EzySingleton
@AllArgsConstructor
public class OrderService {
    private final WebEventHandlerManager eventHandlerManager;   // or AdminEventHandlerManager

    public void placeOrder(...) {
        // ... write order ...
        eventHandlerManager.handleEvent(
            "myapp_order_placed",
            EzyMapBuilder.mapBuilder()
                .put("orderId", orderId)
                .put("userId", userId)
                .toMap()
        );
    }
}
```

### Handle an event

```java
@EzySingleton
@AllArgsConstructor
public class MyOrderPlacedEventHandler
    extends AbstractEventHandler<Map<String, Object>, Void> {

    private final AdminPostMetaService postMetaService;

    @Override
    protected void processEventData(Map<String, Object> data) {
        long orderId = (long) data.get("orderId");
        // side effect — no return value
    }

    @Override
    public String getEventName() {
        return "myapp_order_placed";
    }
}
```

**Semantics:**
- Implement `VoidEvent` on your event class → **all** handlers run (broadcast, no result).
- Otherwise the chain **stops at the first handler returning non-null** (first-valid-result).
- `priority` orders handlers ascending.
- `AbstractEventHandler` standardizes exception handling (`processException`).

**Cross-plugin use:** events work across modules in the same component, so plugin
A can emit and plugin B can handle — but neither is durable. For guaranteed
cross-plugin/cross-restart delivery, persist an outbox row and process it yourself.

---

## 3. Notifications and letters — user-facing notices

Core provides `WebNotificationService` / `WebLetterService` plus the platform
inbox. **The catch (verified in pilot): `addNotification` is synchronous with no
idempotency key, dedup, retry, after-commit, or outbox.** Repeated identical keys
produce duplicate rows.

### How to wire it (from the official guide)

1. Create templates — `notification-templates/<name>.properties` and
   `letter-templates/<name>.properties` in the classpath (`title=`/`content=`).
2. Register them at startup via a config class:

```java
@Setter
@EzyConfigurationAfter
public class AdminMyNotificationConfig implements EzyBeanConfig {
    @EzyAutoBind
    private AdminContentTemplateService contentTemplateService;

    @Override
    public void config() {
        addTemplate(NOTIFICATION_TEMPLATE_X);
    }

    private void addTemplate(String templateName) {
        contentTemplateService.addTemplateIfAbsentFromPropertiesFile(
            ContentTemplateType.NOTIFICATION.toString(),
            templateName,
            "notification-templates/" + templateName + ".properties"
        );
    }
}
```

3. Build title/content and save notification + receivers in your service. Order
   matters: create the **letter first** (a notification may deep-link to it).
4. Expose web APIs by extending `WebApiNotificationController` / `WebApiLetterController`.

### The reuse verdict

- **Fire-and-forget notices in the platform inbox** → reuse core.
- **Need dedup/ACL-filter/snooze/digest/retry** → own your pipeline; optionally
  **mirror** selected events into core notifications behind your own idempotency
  layer. Never claim exactly-once from the core service.
- **Send only to authorized recipients** and deduplicate retries.

---

## 4. Mail — outbound email

**Core has no general web mail sender** — only `AdminMailSender` on the admin
lane. Internal `ezy_letters` are not email. Real templated mail + tracking comes
from the **ezymail** plugin (a separate, sometimes transitive, presence).

**Integration rules:**
- **Reuse the transport, own the queue.** Route outbound mail through the platform/
  ezymail pipeline; don't configure your own SMTP. Own digests, suppression,
  unsubscribe tokens, retry/backoff in your layer.
- **Don't hard-depend on ezymail internals.** It's often a transitive dependency,
  not a declared contract — bind to the platform mail sender behind an opt-in
  switch; make ezymail-specific features an optional adapter.
- **Test with simulated SMTP** (gotcha 16: default delivery service is SMTP with
  an empty host → everything lands `SEND_ERROR` silently).
- Maintainer is **actively improving the mail server** — integrate against stable
  contracts, and re-check the marketplace version before building mail features.

---

## 5. Media — files and downloads

Reuse core storage and download; own upload validation when needed.
(Full API reference in [§7](#7-media-deep-dive--the-full-lifecycle-service).)

- `MediaControllerService` accepts a **caller-supplied access predicate** — it
  intentionally does not hard-code your business authorization.
- For private attachments, the predicate must check permission on the **parent
  resource** (not just uploader ownership), re-evaluated per request so revocation
  works (verified in pilot: owner 200 / other 404 / anon 401 / grant→200 / revoke→404).
- Multipart upload/download endpoints need `@Async`; upload needs
  `accept = "multipart/form-data"`.
- Docker web config may set `resources.upload.enable=false` — enable it in the dev
  runtime for media probes.
- Own the **upload path** when you need content sniffing, size caps, per-resource
  ACL before persisting — but still store into core media tables/folders so files
  stay visible to core media management.

---

## 6. Batch jobs — background backfills and projections

Use `AdminDataAppender` for incremental, checkpoint-recoverable background work
(indexing, syncing, projections). **It is a batch/checkpoint facility, not a
distributed cron** — verify idempotency and single-worker execution.

Extend `AdminDataAppender<V, D, P>` (source entity / data record / page-token type):

```java
@EzySingleton
public class AdminUserIndexAppender extends
    AdminDataAppender<User, AddUserKeywordModel, LastUpdatedAtPageToken> {

    @Override
    protected boolean defaultStarted() { return true; }   // auto-start at boot

    @Override
    protected List<User> getValueList(LastUpdatedAtPageToken pageToken) {
        return userRepository.findUsersByUpdatedAtAndIdPaginationAsc(
            pageToken.getUpdatedAt(), pageToken.getIdNumber(),
            Next.limit(pageToken.getLimit()));            // incremental — never full scan
    }

    @Override
    protected void addDataRecords(List<AddUserKeywordModel> dataRecords) {
        userKeywordService.addUserKeywords(dataRecords);
    }

    @Override
    protected String getAppenderNamePrefix() { return "myplugin_myjob"; }
}
```

**Key facts:**
- The checkpoint token persists in settings as `<prefix>_appender_page_token` /
  `<prefix>_appender_started` — jobs resume where they stopped after a restart.
- Control at runtime via `start()`/`stop()`/`reload()` or the Admin UI
  (`/settings/regular` → Data Appenders).
- **All appenders share one background thread** — no parallelism; keep each cycle cheap.
- Pipeline: `getValueList → filterValueList → toDataRecords → addDataRecords → extractNewLastPageToken`.

---

## 7. Media deep dive — the full lifecycle service

`MediaControllerService` orchestrates upload, replace, download, metadata,
file-size reduction, pagination, and deletion. **It holds no authorization logic
itself — callers pass access predicates.** If a predicate returns false the result
is "not found" (deliberately avoids disclosure).

```java
// upload (owner = this user)
mediaControllerService.addMedia(request, response, "USER", 0L, userId, file, notPublic);

// download private media — predicate re-checked per request
mediaControllerService.getMediaByName(args, userId, name, false,
    media -> userId != null && media.getOwnerUserId() == userId);

// replace only if owner
mediaControllerService.replaceMedia(request, response, mediaId,
    media -> media.getOwnerUserId() == userId);
```

**Custom storage (S3/CDN):** implement `MediaUpDownloader` as `@EzySingleton`
(`upload`/`download`/`reduceMediaFileSize`), then point the media uploader/
downloader setting at your adapter's name. Files are validated with Apache Tika
(real MIME), plus name/extension/size limits. Deletion is two-level (logical then
permanent). Events `MediaUploadedEvent`/`MediaReplacedEvent`/… are extension hooks.

---

## 8. Pagination — list APIs the platform way

Cursor and offset pagination are first-class. For each entity you implement 5
small classes: a `Filter` (nullable fields = ignored, build WHERE with
`EzyQueryConditionBuilder`), a `PaginationParameter` (`paginationCondition` /
`orderBy` per direction), a `PaginationParameterConverter` extending
`ComplexPaginationParameterConverter`, a `PaginationRepository` (only
`getEntityType()`, annotate `@EzyRepository`), and a `PaginationService` extending
`CommonPaginationService` (implement `convertEntity` + `defaultPaginationParameter`).

**Rules:** use **cursors** for frequently-changing lists with a stable tiebreaker;
validate scope/filters/sort/page-size on the server (base64 token is not auth);
`Reactive.multiple()` can batch independent lookups but is **not** a transaction.

---

## 9. Persistence and transactions

- Annotate every custom repository with `@EzyRepository` — without it the bean can
  be **silently absent** and dependent controllers won't register.
- **`@EzyTransactional` on an ordinary service method is NOT proof of rollback**
  (verified — it did not roll back). For rollback-critical writes use a concrete
  `EzyJpaRepository`, one `EntityManager` from `databaseContext`, and explicit
  `EntityTransaction` commit/rollback in try/catch/finally. **Test both paths.**
- Migrations: plugin-prefixed SQL in the Admin module's `src/main/resources/scripts/`.
  **Scripts run once per filename — never edit a released file; add a new one.**
  Verify via `ezy_run_script_histories`.

---

## 10. Settings — configuration vs business data

**Reuse core settings for configuration; never store tenant business data as settings.**

`SettingService` (read) + `AdminSettingService` (write) give typed, cached,
encrypted key-value settings changeable at runtime without a restart.

```java
// initialize a setting once at startup
@EzyConfigurationAfter
@AllArgsConstructor
public class AdminMyPluginConfig implements EzyBeanConfig {
    private final AdminSettingService settingService;

    @Override
    public void config() {
        long saved = settingService.getLongValue(SETTING_NAME_MY_ROLE_ID);
        if (saved <= 0) {
            settingService.setLongValue(SETTING_NAME_MY_ROLE_ID, roleId);
        }
    }
}

// secrets: write encrypted, read decrypted
settingService.setPasswordValue(key, secret);
String secret = settingService.getPasswordValue(key);
```

**Key facts:**
- Typed values: ARRAY, BOOLEAN, INTEGER, LONG, JSON, PASSWORD (encrypted),
  FILE_SIZE (`1B`/`2KB`), MEDIA/IMAGE (ids), URL, DATE…
- Naming: lowercase_with_underscores, prefixed by your plugin (`myplugin_max_items`).
- **Caching:** register `scheduleCacheValue(name)` (single-record) or
  `watchLastUpdatedTimeAndCache(name)` (multi-field; you must then also call
  `setLastUpdateTime(name)` after each write), then read with `getCachedValue`.
- Register list converters with `addValueConverter` for typed deserialization.
- **Never** store tenant/business entity state as a setting, and never put secrets
  in `static/` or plaintext settings.

---

## 11. Cross-plugin composition — the default contract

When your plugin needs to integrate with a sibling plugin (CRM ↔ work items,
support ↔ tasks), prefer in this order (from coexistence §8):

1. **Versioned REST API + scoped tokens** — zero compile-time coupling,
   independently deployable, easiest to keep stable. **This is the default.**
2. **Signed webhook / outbox events** — for reactive composition, with your own
   durable outbox (core events are not durable).
3. **In-process Java SPI** — only sparingly; binds both plugins to the same classes.
4. **Typed cross-entity links** — only sparingly; couples schemas.

**Never create circular `dependencies=`.** Compose through APIs/events, not
compile-time cycles.

---

## 12. Reactive — parallel reads without SQL joins

EzyPlatform design avoids JOINs, so you fetch related data in parallel and merge
in memory using `Reactive`:

```java
return Reactive.multiple()
    .register("mediaMap", () -> mediaIds.isEmpty()
        ? Collections.emptyMap()
        : mediaService.getMediaNameMapByIds(mediaIds))
    .register("priceMap", () -> priceService.getProductPriceMap(productIds, currencyId))
    .mapBegin(map -> {
        Map<Long, MediaNameModel> mediaMap = map.get("mediaMap");
        // merge results...
    })
    .blockingGet();
```

**Critical trap (verified in the guide):** `Reactive` uses a **single shared
thread pool**. Never register a function that itself blocks on another `Reactive`
call — nested blocking starves the pool and the outer call **hangs forever**.
`Reactive` batches independent lookups but is **not** a transaction.

---

## 13. Permissions — feature-based authorization

`@EzyFeature("feature_name")` on a controller ties all its APIs to a permission
feature. Operators grant access per role in **Admins → Roles** by checking feature
checkboxes, then **Save Features**.

```java
@Authenticated
@Controller
public class AdminMyPluginController {

    @EzyFeature("my_feature")
    @DoGet("/items")
    public View itemsGet(@AdminRoles AdminRolesProxy roles) {
        return viewFactory.newViewBuilder()
            .addVariable("canAdd", roles.isAccessible("/items/add"))
            .build();
    }
}
```

**Facts:** Super Administrator and DevOps are the built-in top roles; a fresh role
sees almost nothing until granted. `AdminRolesProxy.isAccessible("/path")` is for
**UI adaptation** (hide buttons) — it is not server-side enforcement. `@EzyFeature`
checks a feature flag, not ownership of the specific resource.

---

## 14. Admin global search — plugin-extensible

Implement `AdminSearchService` (all methods have defaults — override what fits) and
it's auto-discovered and aggregated into `/api/v1/search`. No controller wiring needed.

```java
@Service
@AllArgsConstructor
public class AdminMyPluginSearchService implements AdminSearchService {
    @Override
    public List<SearchResultModel> search(String keyword) {
        return myService.search(keyword).stream()
            .map(it -> SearchResultModel.builder()
                .title(it.getName()).content(it.getDescription())
                .resultType("myitem").url("/myitems/" + it.getId())
                .build())
            .toList();
    }
}
```

**Rules:** limit results (20–30); prefer prefix/indexed search; return empty for
blank keywords. **Caution:** the default `search(adminId, rolesProxy, keyword)`
falls back to less-contextual overloads — do not rely on it to restrict private
results. Scope authorization in your own query.

---

## 15. ViewDecorator — shared template variables

One `@EzySingleton` class with a `decorate(HttpServletRequest, View)` method runs
before every template render. Use `view.setVariableIfAbsent` — the decorator supplies
**defaults**, never overwrite controller-set values. Keep it cheap (runs on many
requests); page-specific data belongs in the controller.

---

## 16. Cron — scheduling expressions

For scheduled jobs, EzyPlatform uses its own cron dialect: 5 fields
(`minute hour day-of-month month day-of-week`) or 6 with a leading `second`.

**Gotchas that differ from standard cron:**
- **day-of-week 0 = Sunday; `7` is NOT accepted.**
- day-of-month AND day-of-week are **both** checked (AND semantics — `0 8 1 * 1`
  fires only when a date is both the 1st and a Monday), unlike standard cron's OR.
- No Quartz specials (`?`, `L`, `W`, `#`), no names, no year field.
- Account for time zones and DST.

---

## 17. Quick reference — reuse or own?

| Need | Reuse | Own when | Verify |
|---|---|---|---|
| Member sign-in/SSO | **ezylogin** | never (auth is core) | theme forms, OAuth, 2FA in sandbox |
| Who-is-user + permission | **core interceptor** | — | admin-cookie≠web-user |
| In-process reactions | **core events** | need durability → outbox | cross-component isolation |
| Inbox notices | **core notifications** | need dedup/ACL/digest | no idempotency in core |
| Outbound email | **ezymail transport** | queue/digest/retry | empty-SMTP SEND_ERROR trap |
| Files/downloads | **core media** | upload validation | predicate on parent resource |
| Config | **core settings** | business data | never tenant data as settings |
| Rollback writes | **explicit EntityTransaction** | — | @EzyTransactional insufficient |
| Marketing automation | **ezymarketing** | niche logic | heavy dependency closure |
| Video meetings | **meeting + LiveKit/Jitsi** | different provider | 200 ≠ media connectivity |

---

## Scope and confidence

Patterns distilled from official youngmonkeys.org guides (some updated 2023,
internal-events updated 2026-03) and the stack's runtime-verified evidence.
Class/method names are as documented — **confirm signatures against the pinned
1.6.1 Javadoc and artifact before relying on them.** Recommendations are guidance,
not mandates.
