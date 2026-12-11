# Core architecture — what EzyPlatform's core actually is, and what it does natively

> **Track B — evidence / mechanism.** This is a bytecode-verified deep-dive into
> the EzyPlatform core (`ezyplatform-admin/web/common` 0.0.2) and the ezyfox
> framework beneath it (`com.tvd12.ezyfox*` 1.3.3, ezyhttp 1.6.7). Every mechanism
> claim was established by `javap`/constant-pool disassembly of the real jars and,
> where noted, live probes on the sandbox. It answers two questions: **(1) what
> design ideas in the core are genuinely clever, and (2) what does the platform do
> natively — with zero external dependency — versus what you must wire yourself.**
>
> For reuse-vs-own *decisions* per service, see
> [research/core-service-reuse-boundaries.md](research/core-service-reuse-boundaries.md) —
> this document is the mechanism layer beneath those verdicts, not a replacement.
> Where a claim could not be settled it is marked **[UNVERIFIED]** and registered
> in [open-questions.md](open-questions.md).

**One-paragraph mental model.** EzyPlatform is best understood as **a single-node
game-server framework wearing a web platform's clothes**. The socket lane is the
"real" ezyfox product — a SmartFoxServer-style multi-protocol server framework
(zones/apps/plugins/entry-loaders/session orchestration) on raw `java.nio`. The
HTTP lanes (admin/web) are a thinner scan-and-serve shell over embedded Jetty +
Thymeleaf. Both share one flat classpath, one bean context, one Hikari pool, one
MySQL — and **zero distributed primitives anywhere**. Everything below follows
from that.

---

## 1. The design ideas that are genuinely clever

These are the ideas worth learning from — several are ahead of what the
equivalent mainstream tool does out of the box.

### 1.1 Scan scope is data-driven by which modules are active

The bean/controller scan is not hardcoded. `ApplicationContextBuilder` finds every
`EzyPackagesToScanProvider` on the classpath, and the platform's implementations
(`AdminPackagesToScanProvider`/`WebPackagesToScanProvider`) **walk the live module
folders and contribute the root package of only `isActive()` modules**. Install
and activate a plugin, restart, and its packages join the scan — no wiring, no
registration call. This is how a flat-classpath system still gets modularity.
*Evidence: `WebPackagesToScanProvider.provide()` reads `.runtime` metadata, filters
`ModuleMetadata.isActive()`, returns active `Module.getPackageName()`.*

### 1.2 Event naming derives from the generic superclass — zero annotations

A plugin subscribes to an event by writing `class H extends
AbstractEventHandler<MyEvent, MyResult>` as a `@EzySingleton`. The framework
derives the routing key **reflectively from the generic type argument**
(`EzyGenerics.getGenericClassArguments`) — no annotation, no registration, no
stringly-typed key in user code. On top of that, the bus doubles as a **string-keyed
hook registry**: `handleEvent("validate_user_payment_required", map)` lets plugins
hook named extension points without sharing event classes, and a parallel
`EventSchemaFetcher` registry makes each event introspectable (which is exactly
what the graphql/MCP agent tooling consumes). *Evidence:
`AbstractEventHandler.getEventName()`; `WebMediaDownloadEventHandler` nested string
dispatch; `EventHandlerManager` priority-sorted `groupingBy(getEventName)`.*

### 1.3 The split-token: half crypto, half random, bound to the DB row

Access tokens are 128-char hex: the first 64 chars are the AES-encrypted userId
(fast garbage rejection without a DB hit), the last 64 a random digest (revocable
because the row must exist). Validation requires the decrypted id to **equal the
token row's user id** — so neither the AES key alone nor DB-*read* access alone can mint
a valid token. (This holds only assuming independent key/DB custody — which the default
deployment does NOT provide: the token-encryption keys are themselves encrypted with the
settings key, and DB-*write* access alone suffices to insert a matching token row. See §4.4
and security-hardening §7e Path A.) The AES key is a **hot-reloadable setting** rotated
without restart via the companion-key watcher primitive. *Evidence: `AccessTokens.generateAccessToken/
extractSourceId`; `DefaultAdminService.getAccessTokenEntityOrThrowByAccessToken`.*

### 1.4 The appender framework: durable-cursor, master-gated, live-toggle indexers

Background indexing is done by "appenders" — pull-based incremental indexers that
checkpoint a page-token watermark into settings after each batch (crash-resumable),
gate execution on **both** a shared-DB intent flag and a node-local file flag
(dual-plane state), run only on the master node, and can be toggled live from the
admin UI within one 1500 ms tick because `isRunnable()` re-reads the local file on
every loop. This is a thoughtful single-node-safe indexing design with zero Quartz.
*Evidence: `AdminDataAppender` ctor `defaultStarted()→FALSE`; `start()/stop()` write
both `setBooleanValue` (DB) and `saveLocalSetting` (file); `AdminDataOperationScheduler`
1500 ms self-correcting loop.*

### 1.5 Deferred multipart acceptance — anti-DoS by construction

Multipart bodies are structurally unparsable until the request is accepted:
`DeferredMultipartHttpServletRequest` throws "multipart content is not accessible
before the request is accepted" until interceptors pass. Unauthenticated requests
cannot even trigger body parsing. *Evidence: `BlockingServlet.handleRequest` opens
the multipart gate only after the interceptor chain.*

### 1.6 The session-ticket scheduler in the socket lane

Realtime sessions are processed by a round-robin fair scheduler: a session is
enqueued only when its queue goes empty→non-empty, a worker processes exactly one
request per turn then re-queues. This gives strict per-session ordering **and**
fairness across sessions without pinning threads — plus a system/extension lane
split so control-plane traffic can't be starved by plugin logic. This is genuinely
elegant connection orchestration. *Evidence: `EzySocketRequestHandling` threading
chain; `EzyServerControllersImpl$Builder.newInterceptors`.*

### 1.7 Two independent controller-registration paths (a double-edged idea)

The platform scan registers `@Controller` classes; the graphql plugin separately
scans `IRequestController` subtypes and registers those. The overlap means most
controllers "just work" — but see §4.1 for why this is also the platform's most
dangerous accident.

### 1.8 Settings double as the feature-flag and hot-reload system

Settings are a single typed K/V table with change detection by `updatedAt`
comparison, companion-key invalidation broadcast (`<name>_last_updated_time`),
AES-at-rest values with file-key rotation re-polled every 300 ms, and node-local
override files. Any number of nodes subscribe side-effect runnables (key rotation,
i18n reload) with zero message bus. This is a lot of capability for one table.
*Evidence: `DefaultSettingService` cachedValues + `watchLastUpdatedTime`;
`AdminLanguageMessagesMapConfig` watcher → `I18nMessageResolver.putI18nMessages`.*

---

## 2. What the platform does natively — zero external dependency

This is the answer to "with current technology, what does Ezy support natively."
Each row is bytecode-verified.

| Capability | Native implementation | Verdict |
|---|---|---|
| **Dependency injection** | ezyfox-bean: singletons+prototypes, constructor/field/setter injection, `@EzyProperty` `${}` resolution, circular-dep detection, profile properties, auto-configuration, two-pass resilient loading | Full spring-core-like DI, **no Spring**. One flat context, no isolation |
| **Event bus** | In-process pub/sub + interception, priority ordering, typed or string routing, sync request/reply, schema introspection | Complete in-process bus, **no broker**. Ephemeral — no durability/async/retry |
| **Background jobs** | General `Scheduler` (overlap-safe fixed-rate) + master-gated durable-cursor appender framework | Real indexing/scheduling, **no Quartz**. Single-node only, no leader election |
| **Schema migrations** | Versioned SQL files, `ezy_run_script_histories` per-module tracking, CREATE-before-ALTER phasing, raw JDBC, manual-DDL escape hatch | Complete migration runner, **no Flyway/Liquibase**. Naive `;` splitting, no rollback |
| **Authentication tokens** | Encrypted DB-backed revocable split-tokens, hot key rotation, token types with 2FA states, 7-day TTL | Real token system, **no JWT library**, no external IdP |
| **Password hashing** | jBCrypt cost-10, accepts `$2a/$2x/$2y/$2b` variants | Solid, no external dep. Cost not configurable |
| **Login lockout** | `login_failures` counter + `login_blocked_util` in meta K/V, structured error counters, both lanes | **Exists in core** — but silently disabled unless seed rows present (see §4.2) |
| **RBAC** | Interceptor-enforced role→feature→URI→method maps, `@EzyFeature`, special-role bypass, plugin escalation events | Real interceptor RBAC, no external authz framework |
| **Realtime/multi-protocol** | ezyfox-nio: TCP+UDP+WebSocket, dual codec (MsgPack/Jackson), hybrid RSA/AES crypto, compression, heartbeat, reconnect, guest login, rate-limiting, zones/apps/plugins | Full multi-protocol server, **no Netty**. The protocol-server abstraction is what lets the *mail-server plugin* host SMTP/IMAP on this lane (a plugin capability, not native core) |
| **ORM/data** | JPA 2.x on Hibernate, HikariCP, Javassist-runtime-generated repos, derived + `@EzyQuery` queries, offset **and** keyset pagination | Real ORM with codegen repos, no external data framework. Fresh EntityManager per call |
| **HTTP server** | Embedded Jetty 9.4.58, gzip, Range-capable static streaming, multipart management, management connector | Production-capable embedded server, no external container |
| **Templating** | Thymeleaf 3.1.7 + layout-dialect, dual engines (file + DB-stored content templates), plugin template-override, i18n, custom `ezy:` dialect | Full server-side rendering, no external template service |
| **Settings/config** | Typed K/V with converters/Jackson, polling caches, AES-at-rest, watcher subscriptions, local overrides | Feature-rich config system, no external config server |

**The composite picture:** a single-node platform can deliver DI, events,
scheduling, migrations, auth, RBAC, realtime, ORM, HTTP, templating, and config
with **nothing but MySQL and the JVM**. That is a remarkable amount of native
capability — and it is the strongest argument for the platform's self-contained
design philosophy.

---

## 3. Modern-technology mapping — where Ezy leads, matches, or trails

| Concern | Mainstream answer today | EzyPlatform | Verdict |
|---|---|---|---|
| Identity/OIDC | Keycloak, Auth0 | **Full dual OIDC provider** (user+admin lanes) + PKCE CLI flow aimed at agents | **Matches/leads** — rare for a monolith; genuinely strong (see `docs/plugins/ezylogin.md`) |
| Event/messaging | RabbitMQ, Kafka, Redis Streams | In-process ephemeral bus only | **Trails badly** for anything needing durability/fan-out/cluster — but the schema-introspectable event registry is something brokers don't do natively |
| Scheduling | Quartz, distributed cron (k8s CronJob) | Master-gated appender + simple scheduler | **Matches** for single-node backfills/indexing; **trails** for distributed/recurring jobs |
| Migrations | Flyway, Liquibase | Native versioned-SQL runner | **Matches** functionally for simple cases; trails on rollback, validation, locking |
| Modularity | OSGi, JPMS, microservices | Flat classpath, scan-driven, restart-only | **Trails** — no isolation/hot-load by design; trade-off is simplicity |
| Realtime | Netty, Socket.IO, game servers (SmartFox) | ezyfox-nio multi-protocol framework | **Leads/matches** — this *is* a game-server framework; most web platforms bolt realtime on, Ezy was born with it |
| ORM | Spring Data JPA, Hibernate | Hibernate + runtime-generated repos + keyset pagination | **Matches** — keyset pagination built-in is ahead of naive Spring Data offset usage |
| Declarative transactions | Spring `@Transactional` | `@EzyTransactional` is a **dead annotation** | **Trails — critically**. No declarative/cross-method transactions exist at all |
| Caching | Redis, Caffeine | ConcurrentHashMap + polling invalidation | **Trails** for performance caching; the polling-coherence model is a correctness liability (§4.3) |
| Config/feature-flags | Consul, LaunchDarkly, Spring Cloud Config | Native settings-as-feature-flags with hot reload | **Matches/leads for single-node** — zero-infrastructure hot config is genuinely good |
| Secret encryption | Vault, KMS, sealed-secrets | AES-at-rest with file-key rotation | **Trails — dangerously** if the operator doesn't create the key file (§4.4) |
| Dependency injection | Spring, Guice, Dagger | ezyfox-bean | **Matches** feature-wise; flat no-isolation is a deliberate simplification |

**Net:** Ezy's native story is **strongest exactly where a single-node,
self-contained, content/realtime product lives** — identity, realtime, config,
DI, ORM — and **weakest exactly where distribution, durability, and declarative
correctness matter** — transactions, durable messaging, isolation, distributed
coordination. If your product is one node serving a community, Ezy covers an
unusual amount natively. If you need scale-out or strong correctness primitives,
those are entirely your own problem.

---

## 4. The hard limits and silent failures that matter most

These are the traps the clever ideas don't save you from. Ordered by severity.

### 4.1 The `@Controller`-vs-`@Api` registration accident — **OQ-62 SOLVED**

The platform scan queries **only `@Controller`**, never `@Api` — and `@Api` is not
meta-annotated `@Controller` (verified in ezyhttp bytecode). `@Api`-only controllers
(vendor ecommerce/ezyarticle actually use this pattern) only ever got routes
through the **graphql plugin's side-effect subtype scan**. A single properties
flag (`graphql.packages_to_scan_changed=true` in `web/settings/graphql-config.properties`,
with no `graphql.packages_to_scan` key) makes that scan return early **silently**,
zeroing ~92 routes with no log line. The "lossy restart scan" was never scan
nondeterminism — scanning is deterministic per input; it was this data-driven
kill-switch. **Restart is always a fresh JVM** — "in-process classloader pollution"
was never possible.
**Action for builders:** always annotate HTTP controllers with class-level
`@Controller` (optionally plus `@Api`). Never rely on `@Api` alone.
*Evidence: `WebGraphQLControllerConfig.config` kill-switch bytecode; ScanRepro
0-of-18 `@Controller` vs 18-of-18 subtype; per-boot census boots 1-16.*
**Remediation — RESOLVED 2026-12-03 (OQ-91, VERIFIED-DEV):** removing the kill-switch flag
file and restarting the web lane restored exactly +92 routes (877→969). The writer was
identified as the admin graphql settings-save flow (it appends `graphql.packages_to_scan_changed=true`).
See §6.

### 4.2 Lockout exists but is silently disabled without seed rows — **OQ-39 SOLVED**

Login lockout machinery exists in both lanes (`login_failures`/`login_blocked_util`
in the meta table, structured error counters). **But** the thresholds are read with
no compile-time default (`admin_max_login_failures`, `*_login_failure_block_durations`),
so absent rows → `max <= 0` → the feature is silently off. **Verified live on the
sandbox: zero such rows exist, so lockout is currently disabled.** Brute-force
protection depends entirely on seed data creating these rows.

**Behavioral-verified 2026-12-04 — the machinery is fully functional once enabled, not dead code.**
Setting `user_max_login_failures=3` + `user_login_failure_block_durations=60` (seconds) and
brute-forcing showed the counter increment per failure (1→2→3), `loginBlockDuration` engage at the
threshold, subsequent attempts blocked *before* the password check, and — critically — **correct
credentials are also blocked** once locked. Two caveats: the error response **leaks** the exact
`loginFailures`/`maxLoginFailures`/`loginBlockDuration` values to the attacker, and because correct
credentials don't bypass, the mechanism is a per-account **lockout-DoS** vector. See
[security-hardening.md](security-hardening.md) §2 for the full behavioral log.
*Evidence: `AdminLoginService.increaseLoginFailures` + `AdminAuthenticationValidator.validate`
constant-pool strings; sandbox `ezy_settings` query returning 0 rows; live brute-force trace 2026-12-04.*

### 4.3 Settings write-then-read is silently stale

The settings cache is a plain `ConcurrentHashMap` with **no TTL and no write-path
invalidation** — coherence depends entirely on pollers comparing `updatedAt`.
Worse, watcher-driven state (token keys, i18n messages) only refreshes if the writer
also bumps `<name>_last_updated_time`; a writer that skips the companion key leaves
every runtime **stale indefinitely**. This is the mechanism behind the documented
i18n false-failure trap. Even in the best case, reads-after-write lag up to the 5 s
poll. *Evidence: `DefaultSettingService` cachedValues; `AdminLanguageMessagesMapConfig`
watcher contract.*

### 4.4 The hardcoded fallback encryption key — **worst security finding in the core**

If `<ezyHome>/settings/encryption-keys.txt` is missing or empty, settings encryption
falls back to a **literal key embedded in the public bytecode** —
`KSYzjcc8nqrBk8jXtW4QaMpr2suBU9vY` — visible to anyone with the open-source jar.
**Verified live on the sandbox: `encryption-keys.txt` does not exist under `/app`,
so this deployment is encrypting "secret" settings with a world-known key.** Any
deployment that never creates the file has no real at-rest secrecy. Compounding it,
`decryptValue` failure returns the input verbatim (ciphertext leaks into plaintext
paths). *Evidence: `DefaultSettingService` fallback literal; sandbox container
`find` confirming absence.*

### 4.5 `@EzyTransactional` is a dead annotation

The annotation has zero members and **zero references anywhere** beyond its own
definition across ezyfox/ezydata/ezyplatform — it is wired to nothing. No
declarative or cross-method transactions exist. Single write methods DO commit/
rollback correctly (the repo emits begin/commit/rollback), but multi-statement
atomicity requires hand-written concrete repositories doing manual
begin/commit/rollback/close. **Never trust `@EzyTransactional` on an ordinary
service method.** *Evidence: constant-pool scan across all framework+platform jars;
`AdminMetaTransactionalRepository` as the hand-written pattern.*

### 4.6 The bean-init migration race is structural

Plugin beans initialize **before** plugin migrations run: `loadConfigurationBeforeClasses`
(platform SQL) → `addScannedSingletonsToFactory` (plugin bean constructors +
`@EzyPostInit` fire) → `loadConfigurationAfterClasses` (`AdminScriptsPostConfig`
runs plugin SQL). So a plugin bean that seeds data at construction/`@EzyPostInit`
hits not-yet-created tables on first boot — exactly the documented ezygame defect.
**Never touch your own tables in a constructor or `@EzyPostInit`.** *Evidence: phase
placement in `EzySimpleBeanContext$Builder.build()` ordering.*

### 4.7 Everything is one JVM — and silent about it

There are zero distributed primitives (no cluster/Redis/RPC coordination) anywhere
in the core. Worse, the scale-out failure modes are silent: if two nodes both run
with the default `server.master=true`, **both run their appenders** (no leader
election — the safety relies entirely on operators setting `server.master=false`
on secondaries). In-memory event bus, settings cache, and scheduler all assume a
single node. *Evidence: `AdminDataOperationScheduler` master gate reads local
`server.master` defaulting TRUE; no distributed lock present.*

### 4.8 Systemic silent-drop philosophy

Across every subsystem, failures are WARN/DEBUG and never fatal: `skip bean {} due
to missing class dependency` (13 real occurrences in the sandbox log), `could not
get type for name` (28 in one boot), `auto config failed`, appender thread dying
silently on interrupt, 128-deep socket queues dropping overflow with zero
accounting (`droppedPackets` null by default), CORS off-by-default reflecting `*`
+TRACE when enabled, no CSRF tokens, no security headers, no cache validators on
static resources. The operational consequence: **absence of an error is not evidence
of health** — verify behavior, never assume.

### 4.9 Zero classloader isolation

One flat AppClassLoader, module dirs concatenated in unsorted readdir order.
First-one-wins shadowing; cross-plugin linkage is load-order-dependent; a plugin
outside its declared `package=` or in a nested jar is silently unscanned. The only
isolation mechanism that exists (`EzyAppClassLoader`) is app-only and disabled.
*Evidence: `CliClasspathBuilder.build`; `CliFolderProxy.listFiles` no-sort;
sandbox `ps` showing flat `-cp`.*

### 4.10 Forwarded headers rewrite `remoteAddr` before application plugins

*Evidence: `ezyhttp-server-jetty` `JettyApplicationBootstrap.createConnectors` unconditionally adds Jetty `ForwardedRequestCustomizer` to the normal connector; Jetty 9.4.58 parses `X-Forwarded-For`/RFC `Forwarded`, takes the leftmost XFF value, and calls `request.setRemoteAddr(...)`; runtime split-control in the ezydefence deep-dive.*

This is a platform-wide trust-boundary trap. Any servlet code calling `getRemoteAddr()` is **not necessarily reading the immediate TCP peer** when forwarding headers are present: a client-supplied XFF can already have rewritten that value before plugin interceptors or controllers run. Consequently, application-layer trusted-proxy logic that starts from `getRemoteAddr()` cannot independently decide whether the proxy was trusted. Even a direct/no-proxy mode that intentionally ignores forwarding headers is defeated for XFF-bearing requests because it reads the already-rewritten value. Ezydefence 0.1.6 is the concrete victim: its `trustedProxies` gate works for X-Real-IP when XFF is absent, but cannot protect the XFF path because Jetty rewrote the peer first.

Operational rule: the edge proxy must overwrite/sanitize `Forwarded`, `X-Forwarded-*`, and `X-Real-IP` consistently; do not treat application settings alone as proof of correct client-IP attribution.

---

## 5. Build-perspective synthesis — what this means for a developer

1. **Reuse the native strengths confidently** — DI, the hook/event bus for in-process
   extension, the appender framework for backfills, migrations by dropping versioned
   SQL, the OIDC/token system, realtime, ORM with keyset pagination, settings-as-feature-flags.
   These are real, bytecode-verified capabilities, several ahead of naive mainstream use.
2. **Respect the single-node boundary** — never build anything needing durability,
   distribution, or declarative transactions on the assumption the platform provides
   them. It does not. Own those layers deliberately.
3. **Annotate `@Controller` at class level always**; never rely on `@Api` alone.
4. **Never seed in constructors/`@EzyPostInit`**; never trust `@EzyTransactional`.
5. **Verify, don't assume** — the platform's silent-drop philosophy means health
   must be proven by behavior (correct routes, correct content), never by the
   absence of errors. Never trust a bare HTTP 200 on GET (see the catch-all
   mechanism, §4 in [frontend-guidance.md](frontend-guidance.md)).
6. **Harden before exposing** — create `encryption-keys.txt`, confirm lockout seed
   rows exist, fix headers/CORS at the proxy, and treat `server.master` as a
   deliberate single-node flag. See [security-hardening.md](security-hardening.md).
7. **Size the HTTP/DB pools for your workload** — the defaults are small (Jetty
   `maxThreads` 16 / `minThreads` 4, HikariCP pool 10 per lane, shared across all
   plugins). Both are configurable: `server.max_threads` in `config.properties`
   (a `@EzyProperty`) and the `datasource.*` pool keys. Tune them together — and
   never run blocking work on a request thread: there is no *automatic* async offload,
   so a handler runs synchronously on its Jetty worker unless you explicitly use the
   framework's async execution or your own executor (nothing moves blocking work off
   the thread for you). Measured ceilings in §5b.

---

## 5b. Measured performance ceilings — verified on the sandbox (2026-12-03)

The bytecode tells you the *mechanism*; these are the *numbers*, load-tested on the
sandbox (single container, 12 CPU/16 GB, web lane `127.0.0.1:18080`). Method: real
concurrency ramped until the ceiling showed, worst-case (max) latencies reported, not
just averages. Probe scripts + raw JSON: `<sandbox>/core-dive/perf-probe.py`,
`perf-deep.py`, `perf-results.json`, `perf-deep-results.json`.

> **Measurement-honesty caveats (read before quoting any number here):** these are
> single-run or few-run measurements with real noise. Run-to-run variance is ±10%+
> (e.g. c=64 measured 2126 rps in pass 1 vs 1998 rps in the deep pass). JVM warmup
> contaminates low-concurrency runs (deep-pass c=8 re-test: 1217 warm vs 1495 cold, a
> 23% spread). At high concurrency the *client* (Python `ThreadPoolExecutor`+urllib on
> the same 12-CPU box) approaches its own ceiling, so the throughput plateau is jointly
> consistent with the server worker ceiling *and* client saturation — the two cannot be
> fully separated with this harness. The directionally-robust conclusions (small pools,
> latency degrades under overload, no clean scaling past the pool sizes) survive these
> caveats; the exact numeric knees do not, and are presented as observed-not-proven.

### Jetty HTTP worker pool — **`maxThreads` default 16, `minThreads` 4** (hard ceiling)

*Bytecode ground-truth:* `JettyApplicationBootstrap.<init>` does `bipush 16 → maxThreads`,
`iconst_4 → minThreads`, `idleTimeout 150000`. So the HTTP lane has **at most 16 request-handling
threads** by default — confirmed at runtime: idle lanes show ~4-5 `qtp…` threads (minThreads +
spares), rising to only **15 under a c120 load**. Configurable via **`server.max_threads`** /
`server.min_threads` in `config.properties` — the single highest-value tuning knob for any
real workload.

*Measured behavior* (lightweight `/management/health-check`, isolates the worker pool from the DB):

| concurrency | throughput | p50 | p99 | max |
|---|---|---|---|---|
| 1 | 284 rps | 1.9 ms | 25.7 ms | 37 ms |
| 8 | 1635 rps | 4.1 ms | 11.4 ms | 24 ms |
| 16 | 1746 rps | 7.6 ms | 25.5 ms | 59 ms |
| 64 | 1998 rps | 29.8 ms | 58.8 ms | **1070 ms** |
| 128 | 2068 rps | 56.8 ms | 119 ms | 192 ms |
| 192 | 1883 rps | 70.6 ms | **1090 ms** | 1177 ms |
| 256 | 2059 rps | 97.3 ms | 245 ms | 1215 ms |

Throughput saturates around **~2000 rps** and does not scale past it no matter the concurrency —
because 16 workers each spend a few ms per request. Latency degrades roughly linearly in
concurrency/pool-size beyond 16, and the worst-case tail (max >1 s) appears once the queue
deepens. **No connection errors or timeouts** — Jetty queues rather than refuses, so overload
surfaces as *latency*, not as clean rejections. Consequence: size `server.max_threads` for your
p99 budget, and never assume a healthy-looking 200 means the lane is not saturated.

### HikariCP connection pool — **no pool-size key shipped; ~10 conns/lane observed (consistent with the HikariCP default of 10, not ceiling-proven)**

*Config ground-truth:* the only datasource config (`settings/setup.properties`) sets
`datasource.jdbc_url/driver/username/password` and **nothing else** — no pool-size key.
`EzyJpaDataSourceLoader.newConfig` maps properties onto a `HikariConfig` via `PropertiesMapper`,
so an unset `maximumPoolSize` falls through to the HikariCP default (10). Observed live: MySQL
`information_schema.PROCESSLIST` shows **20 connections** from the ezyplatform user across the
deployment. This is *consistent with* 10 per lane × 2 lanes — but HikariCP opens connections lazily
on demand, so 20 observed connections only proves the pool *grew* to 10/lane under load, **not** that
10 is the hard ceiling (it was never stress-tested past it). Treat "~10/lane by default" as the
best-supported reading, not a proven invariant; one shared pool per lane is likewise the *observed
sandbox state*, since `sharedDatabaseContextsFactory` can create additional contexts and plugins may
wire their own datasources.

*Measured behavior* (DB-backed `GET /api/v1/countries`, each request holds a connection). **Read these
numbers as noisy, not causal** — run-to-run variance is ±10%+, warmup contaminates low-concurrency runs,
and crucially the endpoint's concurrency never exceeds ~20 while the Jetty worker pool is 16, so the
ramp mostly measures *worker-pool* queueing, not a cleanly isolated Hikari ceiling:

| concurrency | throughput | p50 | p99 |
|---|---|---|---|
| 6 | 1331 rps | 4.1 ms | 10.5 ms |
| 8 | 1495 rps | 4.9 ms | 13.0 ms |
| 10-12 | 1472-1643 rps | 6.0-6.8 ms | 16-19 ms |
| 16 | 1378 rps | 10.6 ms | 26.0 ms |
| 20 | 1446 rps | 12.6 ms | 32.3 ms |
| 32 (separate pass) | 1744 rps | — | — |

**What the data actually supports:** throughput is roughly flat ~1300-1750 rps across c=6-32 with noise
exceeding any pool-size effect — note the c=32 pass hit *1744 rps*, the highest DB-backed number,
well past the supposed knee at 10-12, so there is **no clean saturation knee** in the data. What *is*
robust: (a) no throughput scaling past concurrency ≈ 10 was observed, and (b) p50 latency climbs
steadily with concurrency — both consistent with pool-and-thread queueing, but the exact knee could
not be isolated from the 16-thread HTTP ceiling on this endpoint. The earlier framing of a clean
"knee exactly at pool size" was curve-fitting to noisy data and is corrected here.

Because **one pool is shared by every plugin/repository in the lane** (`sharedDataSource`
→ single `EntityManagerFactory`), a slow query anywhere starves the whole lane. There is no per-plugin
isolation. Consequence: (1) the lane's database concurrency is limited by the pool (≈10 unless you set a
`datasource.*` pool property), so raise it if your workload needs more, but (2) the real defense is
keeping queries fast, because blocking JDBC on the caller thread means pool exhaustion and thread
exhaustion amplify each other.

### Socket lane ceilings (bytecode-verified mechanism; behavioral load-test not run this pass)

From `w-sock` bytecode analysis — verified mechanism, not re-measured under load here: **system-req 8 +
extension-req 8 worker lanes** (extension runs all plugin business logic synchronously — 8 simultaneous
slow/blocking calls stall *all* business traffic while the control plane stays responsive, the deliberate
lane-split); per-session packet+request queues are **128-deep**, overflow **dropped with zero accounting**
unless a `droppedPackets` handler is installed (null by default); single TCP reader thread with a
`sleep(3)` poll loop (a connection-scale + latency ceiling). Frame/request-size limits: the *bytecode
defaults* are `maxRequestSize`/`maxFrameSize` in the low-KB range, but the *deployed sandbox config*
sets `max-request-size`/`max-frame-size` = **32768** for socket/udp/ws (see §6) — treat the small numbers
as defaults the config overrides, not the operative limit. (The 4096 figure in some evidence is a decode
*buffer* size, a different quantity from the frame/request limit — do not conflate them.)
The browser ws lane (`JettyWebSocketHandler`) runs on the Jetty pool above — so websocket HTTP-upgrade
throughput is bounded by the same 16-thread ceiling.

### What this means for capacity planning

1. **The HTTP lane is the bottleneck by default, not the database** — 16 Jetty threads vs 10 DB
   connections are closely matched, but both are small. For a content/realtime product on one node,
   budget: default ceiling ≈ a few thousand lightweight rps *or* a few hundred concurrent DB-backed
   requests before latency degrades. Tune **both** `server.max_threads` and the datasource pool
   together — raising one without the other just moves the bottleneck.
2. **Never run a slow/blocking operation on an HTTP or extension-lane thread expecting the framework
   to offload it** — there is no *automatic* offload bridge. The socket extension lane verifiably runs
   business logic synchronously; on the HTTP lane ezyhttp does expose *some* async execution path
   (async request execution with timeouts, async static-resource streaming), but nothing moves blocking
   work off the thread *for you* — you must invoke it explicitly. The safe default is to push heavy work
   to the appender framework or a dedicated executor you own.
3. **Overload fails soft, not loud** — Jetty queues (latency, not errors), the socket lane drops
   packets silently. Monitor latency percentiles and queue depth yourself; absence of errors is not
   headroom.

---

## 6. What remains unverified

Registered in [open-questions.md](open-questions.md):

- ~~OQ-62 remediation~~ — **RESOLVED 2026-12-03 (OQ-91):** removing the kill-switch
  file and restarting the web lane restored exactly +92 routes (877→969), with
  ecommerce `/api/v1/*` routes behaviorally responding 200. Scanning confirmed
  deterministic per input state.
- ~~Who writes `graphql.packages_to_scan_changed=true`~~ — **RESOLVED 2026-12-03
  (OQ-92):** the admin graphql settings save flow appends the flag. Confirmed
  production hazard; mitigation documented in the OQ entry.
- ~~Lockout seed data~~ — **RESOLVED 2026-12-03:** lockout is **never on by default
  anywhere**. `getAdminMaxLoginFailures`/`getUserMaxLoginFailures` use the
  zero-default `getIntValue(String)` overload (`iconst_0` hardwired), so the `ifgt`
  guard fails and the counter is never written when rows are absent — a deliberate
  compile-time choice (neighboring settings pass real defaults). Zero `INSERT`
  statements exist in compiled core; zero `.sql` in core jars; all 456 migration
  files grep-clean of the keys. Lockout is **always operator-opt-in** — verify
  positive `*_max_login_failures` in `ezy_settings` as a deploy-time checkbox.
- ~~Bean collision winner~~ — **RESOLVED 2026-12-03:** **first-registration wins,
  silently** — `EzySimpleSingletonFactory.addSingleton` returns the existing bean on
  a duplicate key (no error/warning/overwrite). The winner is **non-deterministic**:
  scan order is a plain `HashSet` iteration and the flat classpath is concatenated
  in unsorted readdir order. Never use collision as an override mechanism — namespace
  bean names instead. Framework beans registered pre-scan deterministically win.
- ~~Migration DB locking~~ — **RESOLVED 2026-12-03:** **no cross-node lock exists;
  multi-node first boot is racy.** Check-then-act (`SELECT count` → run DDL) is a
  TOCTOU race; two nodes can execute the same DDL simultaneously. The unique key on
  `ezy_run_script_histories` only prevents duplicate *history rows*, not duplicate
  execution. Zero `GET_LOCK`/`FOR UPDATE`/advisory-lock strings anywhere in core or
  the data layer. **Single-node-first-boot is mandatory** — migrate on one node,
  verify history, then scale.
- ~~`runScript` per-statement failure handling~~ — **RESOLVED 2026-12-03:** naive
  `split(";")` + per-fragment `execute()`, no transaction. On the multi-project boot
  path a failing script is **swallowed** (`runProjectsScripts` passes rethrow=FALSE),
  so a partially-failed script may not record a history row and is retried next boot
  while some statements already ran. Single-project path rethrows. Watch the
  `can not run script file` log lines — boot will not fail loudly.
- **Web-lane 200-catch-all implementing class** — outside core jars; plugin/theme
  dependent.
- ~~Keyset-vs-offset pagination measured delta~~ — **RESOLVED 2026-12-03 (measured):**
  seeded `perf_pagination_test` with 131072 rows and timed both forms in-session
  (50-rep batches). Offset degrades linearly with depth (4.6 ms/q @100 → 22.1 ms/q
  @130k) while keyset stays flat (~5.3 ms/q at every depth) — **keyset is 3.2× faster
  at depth 100k and 4.1× at 130k, diverging further with depth**. Confirms the §3
  verdict quantitatively: the built-in keyset pagination is a real advantage; use it
  (`pageToken.next`) rather than offset for anything beyond shallow pages. Raw data
  `core-dive/perf-pagination-results.json`.
- **Socket-lane behavioral load-test** — **PARTIALLY RESOLVED 2026-12-03 (mechanism
  verified live; throughput/drop load-test still open).** The lane was started
  correctly on the sandbox (framework jars `/app/ezyplatform/lib/*` + socket libs +
  `socket/plugins/*/lib/*`, run from `/app/ezyplatform` so `ezyfox.home=socket`
  resolves — the naive start fails because `lib/*` is socket-relative and misses the
  framework jars, and because cwd-dependent `ezyfox.home` doubles the path). Live-verified:
  (1) **the threading model matches bytecode 1:1** — runtime thread census showed
  `system-req×8, extension×8, socket-writer×8, web-socket×8, protocol×8, user-mgmt×5,
  ws-handler×4 (Jetty min4), user-removal×3, disconnection×2, socket-reader×1,
  socket-acceptor×1, udp-reader×1` — every pool size confirmed behaviorally; (2) **the
  socket lane verifiably hosts real multi-protocol servers** — websocket listener bound
  `0.0.0.0:2208`, **SMTP on `0.0.0.0:25` + `:587` (submission) and IMAP on `:143`**, all
  answering with RFC-correct protocol banners (`421 4.3.0 Service not available` / IMAP
  `* BYE Service not available` — the mail server comes up but refuses service until
  configured, a safe default); (3) config-confirmed **wss ssl-port 2812 exists** (ssl
  disabled by default), `session-max-request-per-second=120` action `DISCONNECT_SESSION`
  (the rate-limit mechanism), max-frame 32768. `start apps: []` — apps (ezychat/lucky-wheel)
  don't load without further config, and `skip configuration class SocketSendStartupStatisticsConfig`
  shows the silent-drop philosophy live. Still open: throughput/128-queue-drop/reconnect
  under real client load (needs apps loaded + an ezyfox client harness). Lane was stopped
  after capture; sandbox returned to the clean 2-JVM state. See OQ-101.

---

*Method note: this document synthesizes four parallel bytecode-analysis passes
(DI/events/scheduler/migrations; lifecycle/classloader/scan; security/settings/routing;
socket/data/concurrency) over `ezyplatform-*-0.0.2` and `ezyfox*-1.3.3`/`ezyhttp-1.6.7`
jars, plus live sandbox probes. Analysis artifacts are under
`<sandbox>/core-dive/` (`w-sec`, `w-sock`, `w-lifecycle` reports).*
