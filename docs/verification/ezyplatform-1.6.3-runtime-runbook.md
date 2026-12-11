# EzyPlatform 1.6.3 deep runtime runbook

Evidence status: ✅ live-verified on the isolated sandbox runtime (`ezy163test`) running core 1.6.3 with the non-blocked manifest modules installed; 🫙 artifact/bytecode verified; ❓ still unverified. This document intentionally excludes private machine paths, credentials, tokens, session links, and other non-public operational details.

## 1. Sandbox baseline

✅ The sandbox was populated from `scripts/plugin-versions.tsv` and restarted successfully.

- Admin plugins active: 37/37 entries present in the installed admin-plugin inventory.
- Web plugins active: 33/33 entries present in the installed web-plugin inventory.
- Socket plugins active: 12/12; socket apps active: 2/2.
- Web route inventory after activation: 911 routes with only the `welcome` theme active.
- Admin route inventory after activation: 3,812 routes.
- Installed themes: `welcome`, `freestyle`, `consulting`, `ezyblog`, `lucky-wheel`.

The manifest intentionally excludes `semi-theme` because it remains blocked by Thymeleaf 3.1.x restricted `on*` attribute processing.

## 2. Core lifecycle semantics

✅ Live + bytecode verified.

| Operation | Verified behavior |
|---|---|
| `POST /api/v1/restart?target=web` | returns HTTP 204 immediately, then replaces the web JVM process inside the container |
| `POST /api/v1/restart?target=admin` | same asynchronous process replacement behavior for admin |
| `POST /api/v1/restart` without target | HTTP 400 with `{"target":"invalid"}`; no restart occurs |
| disable web | flips target metadata off and stops the web lane |
| enable web | flips target metadata on but does **not** start the lane |
| start web | required after enable to bring the lane back |

Important operational consequence: HTTP 204 means “command accepted”, not “restart complete”. `AdminBash` executes the command asynchronously on the `ezyplatform-bash` thread. Observability must poll lane health and/or process replacement, not treat 204 as completion.

## 3. GraphQL web execution: prior negative conclusion was wrong

✅ Live verified on a clean full-install 1.6.3 runtime.

- SDL endpoint `/management/api/v1/graphql/schema.graphql` exposes generated fetcher names.
- Fetcher names are the literal annotated snake_case names, not assumed camelCase transformations.
- Incorrect camelCase `userUnreadNotificationCount` returns HTTP 404 `{"dataFetcher":"notFound"}`.
- Correct unauthenticated `get_user_unread_notification_count` reaches the fetcher and then returns HTTP 401 `{"authentication":"required"}`.
- Correct authenticated query returns HTTP 200 and `{"data":{"get_user_unread_notification_count":{"count":0}}}`.
- A published `WEB_GRAPHQL_FETCHER_SCRIPT` post executed through `/graphql`; after the post was changed back to draft, the same query returned 404. Publication state therefore gates execution.

Conclusion: the earlier “web GraphQL execution is non-functional because the fetcher manager is empty” claim is false for this runtime. Update any doc repeating it.

## 4. Rhino/script execution security posture

✅ Live verified for GraphQL fetcher scripts and benign ezydefence region scripts; 🫙 artifact-confirmed for accounting/ezyseo script surfaces.

A sandbox-only published GraphQL fetcher successfully executed:

- `java.lang.System.currentTimeMillis()`
- `java.lang.Runtime.getRuntime().availableProcessors()`
- `getBean('webPostService').getClass().getName()`

The query returned live values, including the concrete bean class. This proves published fetcher JavaScript can use Java interop and access the bean container on the web lane. The probe post was immediately unpublished after verification.

Cross-plugin artifact evidence confirms additional server-side script surfaces:

- `ezyseo_link_uri_converter_script` is read by `AdminEzySeoLinkConverter`; the admin artifact references Mozilla Rhino types.
- `ezydefence_ip_region_fetcher_script` is backed by `JavascriptIpRegionFetcherProvider` classes.
- accounting formulas use Mozilla Rhino (`org.mozilla.javascript.Context`, `Scriptable`, `ScriptableObject`).
- the platform itself ships `rhino-1.7.15.1.jar`.

Operational rule: treat script/formula editing as privileged code execution, not as benign configuration. Do not expose it to low-trust admin roles. Residual ❓: exact sandboxing hardening may differ by surface and needs targeted probes before granting access in production.

## 5. Data appender control plane

✅ Live verified.

`/api/v1/settings/data-appenders` exposed 176 appenders on the full sandbox:

- 37 started at rest
- 139 stopped at rest
- all 176 were runnable before individual stop operations changed their runnable state

Selected prefix counts. These are operational name-prefix counts, not exact per-plugin ownership: a plugin can register appenders under another plugin's domain prefix, so use this table for default-state analysis rather than as a strict plugin census.

| Prefix | Total | Started at rest |
|---|---:|---:|
| ecommerce | 32 | 11 |
| accounting | 24 | 3 |
| ezyrating | 22 | 0 |
| ezymarketing | 18 | 0 |
| ezyarticle | 16 | 5 |
| ezycrm | 10 | 0 |
| ezydelivery | 6 | 0 |
| ezysupport | 5 | 3 |
| task | 5 | 5 |
| ezyplatform core | 5 | 5 |

Control-plane lifecycle for `accounting_accounts`:

- `PUT /start` -> HTTP 204, `started=true`, `runnable=true`
- `PUT /stop` -> HTTP 204, `started=false`, `runnable=false`
- `PUT /restart` -> HTTP 204, `started=true`, `runnable=true`

Conclusion: many optional business pipelines are present but off by default. “No rows were generated” is not evidence that automation is absent; check appender state first.

## 6. Web plugin route/artifact matrix

✅ Route counts are live from the full-install sandbox with only `welcome` active. Controller counts are artifact-level.

Zero routes is not automatically a defect: some modules are backend, socket, filter, or settings-only. The important finding is the mismatch between controller-shaped classes and registered routes.

| Plugin | Version | Live web routes | Controller-shaped classes | `@Api`-only classes |
|---|---:|---:|---:|---:|
| accounting | 0.3.8 | 0 | 0 | 0 |
| consulting | 0.1.7 | 3 | 3 | 0 |
| ecommerce | 1.6.0 | 89 | 26 | 3 |
| ezyaccount | 0.2.4 | 7 | 6 | 0 |
| ezyai | 0.2.0 | 16 | 4 | 0 |
| ezyarticle | 1.5.8 | 33 | 17 | 0 |
| ezyblockchain | 0.0.4 | 11 | 7 | 0 |
| ezychat | 0.4.1 | 29 | 10 | 0 |
| ezycrm | 0.6.3 | 3 | 4 | 2 |
| ezydefence | 0.1.6 | 0 | 0 | 0 |
| ezydelivery | 0.7.9 | 0 | 7 | 6 |
| ezygame | 0.1.1 | 7 | 4 | 0 |
| ezyiot | 0.0.4 | 0 | 0 | 0 |
| ezylogin | 0.4.9 | 65 | 22 | 0 |
| ezymail | 0.3.4 | 6 | 2 | 0 |
| ezymarketing | 0.3.8 | 9 | 4 | 0 |
| ezyoa | 0.4.4 | 3 | 2 | 0 |
| ezypayment | 0.2.5 | 17 | 12 | 0 |
| ezyrag | 0.0.7 | 0 | 0 | 0 |
| ezyrating | 0.4.6 | 10 | 4 | 0 |
| ezyseo | 0.1.2 | 3 | 2 | 0 |
| ezysupport | 0.6.4 | 23 | 9 | 0 |
| ezyvector | 0.0.5 | 5 | 1 | 0 |
| game-master-server | 0.0.8 | 4 | 3 | 0 |
| graphql | 0.3.3 | 19 | 15 | 0 |
| logs-monitor | 0.0.5 | 0 | 0 | 0 |
| lucky-wheel | 0.0.1 | 1 | 1 | 0 |
| markdown | 0.2.6 | 2 | 1 | 0 |
| meeting | 0.0.1 | 31 | 6 | 0 |
| omnichannel | 0.0.4 | 0 | 0 | 0 |
| sites | 0.0.4 | 0 | 0 | 0 |
| task | 0.0.1 | 0 | 0 | 0 |
| wordpress | 0.1.4 | 10 | 1 | 0 |

### ezydelivery web lane root cause

✅ Live + bytecode verified. ezydelivery 0.7.9 contributes zero web routes even though its web-plugin artifact contains seven controller-shaped classes. Six API classes have `@Api` but neither `@Controller` nor `IRequestController`:

- `WebApiEzyDeliveryCustomerController`
- `WebApiPublicUserDeliveryOrderCodeController`
- `WebApiAccountCustomerCommissionController`
- `WebApiUserShippingRequestController`
- `WebApiUserDeliveryOrderCodeController`
- `WebApiTrackShipmentController`

The GraphQL secondary scan only picks up `IRequestController` implementations, and normal web controller registration requires `@Controller`; therefore these classes do not satisfy either direct registration contract in their own class artifacts. The zero-route outcome is live-verified ✅, while the deeper mechanism chain (including any superclass/interface behavior) remains 🫙 until traced through ezyhttp scanning code. Treat this as a plugin packaging/annotation defect or an intentionally unfinished API surface, not as proof of a core scan failure.

### ecommerce callback caveat

🫙/✅ Three ecommerce view classes initially appeared `@Api`-only in static byte scanning, but the corresponding callback routes are live:

- `GET /payment/callback/{paymentServiceCode}`
- `GET /delivery/callback/{deliveryServiceCode}`
- `POST /delivery/callback/{deliveryServiceCode}`

Treat simple `@Api`-only byte scans as a lead, not proof; inherited interfaces/superclasses can still make a class register.

Boundary experiment ❓ inconclusive: `WebEzyDeliveryDeliveryCallbackController` carries `@Controller` and extends ecommerce's callback controller, and scan logs show it is instantiated as a singleton. Adding `org.youngmonkeys.ezydelivery.web.controller` to `graphql.packages_to_scan` and restarting the web lane produced no additional ezydelivery routes. However, this does **not** prove a universal no-inheritance rule: the subclass inherits callback paths already registered by ecommerce, so route counting cannot distinguish shallow scanning from duplicate-path deduplication. Cross-review also found counter-evidence in theme coupling: ezyblog controllers can register inherited route methods even when the subclass declares no method-level route annotations. The defensible conclusion is narrower — the `packages_to_scan` experiment did not surface ezydelivery-specific behavior, and propagation differs by scan/registration path. Treat the subclass as dormant unless a behavior-specific probe or a non-duplicate parent route proves otherwise.

## 7. Theme activation and rendering matrix

✅ Live verified. Important CLI correction: `deactivate theme` without a module name prints `Module:  not found` and does not deactivate all themes. Deactivate each theme explicitly before activating the next; otherwise multiple themes remain active and route inventories accumulate.

| Theme | Root result | Bytes | Live routes | Unresolved `${...}` markers | Notes |
|---|---:|---:|---:|---:|---|
| welcome | 200 | 6,400 | 911 | 0 | title `Home - Welcome` |
| freestyle | 200 | 19,860 | 934 | 9 | markers include `${content}`, `${title}`, `${ezyweb.messages.just_now}` |
| consulting | 200 | 55,946 | 950 | 1 | marker `${emailOrPhone}` |
| ezyblog | 200 | 15,619 | 930 | 11 | markers include `${post.slug}`, `${post.title}`, `${content}` |
| lucky-wheel | 302 -> `/index.html` | 0 at root | 921 | 0 | root takeover redirects rather than rendering a normal content home |

Interpretation: all installable themes activate and serve/redirect successfully on core 1.6.3. However, freestyle/ezyblog show multiple unresolved `${...}` markers in the delivered root HTML, so they are **not clean render passes**. These may be intentional JavaScript template placeholders or true unrendered variables; do not label either way until inspected line-by-line. Consulting has one unresolved email/phone marker. This is a concrete verification target for theme work.

## 8. Theme/plugin coupling mechanism

🫙 Artifact verified and independently cross-reviewed.

Theme coupling is implemented substantially through controller inheritance:

- ezyblog controllers extend ezyarticle web/API controllers; ezyblog is mostly a skin over ezyarticle's controller layer.
- freestyle controllers extend multiple ezyarticle base controllers, with some freestyle-specific controllers.
- consulting is a two-layer chain: consulting plugin base controllers, consulting theme subclasses, then ezyarticle bases.

Consequence: routes can exist only when a theme subclasses controllers into scanned beans. This explains why installing a content plugin alone does not expose the full end-user site surface without a compatible theme.

## 9. Cross-reviewed plugin corrections

The following claims were artifact-verified and independently cross-reviewed by a second deep-dive pass. Items marked 🫙 still require live credentials, external services, or focused runtime probes before being treated as production behavior.

### ezydelivery 0.7.9

🫙 A real ViettelPost integration ships in the artifact:

- `ViettelPostDeliveryService` and small-delivery variant
- credential validation/save request classes
- embedded API paths `/user/LoginVTP`, `/user/login`, `/order/createOrder`, `/order/getPriceAllNlp`
- carrier status mapping and token-expiry metadata key
- `AdminViettelPostDeliveryOrderDataSyncAppender`

The older statement “no carrier API integrations” is wrong for the pinned artifact. GHN/GHTK remain absent. Live flow ❓ requires real carrier credentials.

🫙 Delivery orders can feed accounting ledger entries through expense-ledger appenders; this is stronger integration than formula seeding alone.

### accounting 0.3.8

🫙 Mozilla Rhino is the formula engine. Voucher types include `PAYMENT`, `DEBT`, `CONSOLIDATED_DEBIT`, `GENERAL_PAYMENT`, `RECEIPT`, `SUMMARY_RECEIPT`, `MAP_BY_NAME`.

🫙/✅ The auto-bookkeeping machinery exists but is mostly off by default. Settings keys include the misspelled public prefix `accounting_aleadger_entry_*`; do not “correct” it to `aledger` when configuring a real system. Both spellings coexist in different key families, which is worse than a uniform typo.

✅ On the full sandbox, 3 of 24 accounting-prefixed appenders were started at rest; control-plane start/stop/restart worked live.

### task 0.0.1

🫙 Enum vocabulary is now artifact-mapped. `IssueOutputType` includes `POST`, `URL`, `YOUTUBE_VIDEO`, and `TIKTOK_VIDEO`, supporting the interpretation that the module can track content-production work. The task web module declares zero dependencies and exposes zero live web routes in the full-install matrix; because it has no ezyarticle/theme coupling, that zero-route result is intrinsic to the current artifact rather than evidence of a registration defect.

### meeting 0.0.1

🫙 Corrected cross-review framing: LiveKit and Jitsi are differently deep, not simply deep-vs-thin. LiveKit has the fuller SDK surface, but Jitsi includes a substantial Docker-provisioning subsystem across jars, including admin setup/validation machinery. `RECORDING` exists as an SPI feature flag but is not evidence of an implemented end-to-end recording feature.

### ezyiot 0.0.4

✅ The embedded MQTT broker is live-verified, not just artifact-present. After correct socket startup, the broker logged `mqtt server started at: 0.0.0.0:1883, ssl: false, zone: iot, plugin: ezyiot`; TCP connect succeeded; anonymous connects were rejected; wrong client/password returned distinct MQTT CONNACK failures; two throwaway activated devices authenticated successfully; and a QoS0 publish/subscribe round trip delivered the exact payload between two clients. The artifact also ships websocket/TLS, subscription, will, and payload-codec machinery, but those deeper behaviors remain 🫙/❓.

### ezyai 0.2.0

🫙 Six provider adapters are present, not three: documented providers plus Gemini, Grok, and Qwen. `McpAIChatToolProvider` is real machinery with tool event/schema models, not a stub. Live provider behavior ❓ requires credentials.

### wordpress 0.1.4

🫙/✅ The “admin-only, no web lane” statement is wrong. The web-plugin ships `WebWpMediaController`, and the full sandbox exposes 10 wordpress routes. Artifact cross-review found seven time-grained `/public/media/...` variants plus a `/wp-content/uploads` mirror family so migrated WordPress links can work without rewriting every URL. Path traversal behavior ❓ still needs explicit probes.

### ezysupport/ezylogin/mail-server encryption migration

🫙 ezysupport 0.6.4 versus 0.6.3 adds re-encryption support for domain-setting metadata. ezylogin 0.4.9 versus 0.4.8 adds re-encryption support for TOTP/admin/user metadata. mail-server also carries a re-encryptor. Core 1.6.3 contains the re-encryption SPI classes.

Do **not** claim the exact failure mode of old plugins during key rotation as fact yet. “Secrets may be skipped/fail/corrupt” is an operational risk hypothesis until a key-rotation round-trip test distinguishes skip vs fail-loud vs corrupt.

### omnichannel/data-backup secret rotation gap

🫙 omnichannel and data-backup contain plaintext-named secret material but no artifact evidence of matching re-encryptors. Treat key rotation around those plugins as unverified and operationally risky.

### ezyseo/ezydefence script keys

🫙/✅ Script settings exist and Rhino execution is real. Ezydefence benign region-script discovery/enforcement is runtime-confirmed; dangerous reachability remains untested. See section 4 and [../research/ezydefence-deep-dive-2026-12-11.md](../research/ezydefence-deep-dive-2026-12-11.md). These keys require privileged-role treatment and focused sandbox probes before production use.

### ezyoa 0.4.4

🫙 Pin/provider-depth correction confirmed: Zalo has the deepest SDK surface, Telegram next, Messenger smallest. The exact implementation behavior remains artifact-only until provider credentials are configured.

### file-manager/mail-server/ezyerp manifest gap

🫙 These modules are absent from `scripts/plugin-versions.tsv` even though artifacts were analyzed. Do not claim full-marketplace coverage from the current install matrix. Either add supported pins after separate installation testing or document them as intentionally out of scope.

## 10. Socket lane and MQTT live verification

✅ Live verified on the isolated sandbox.

Correct startup requirements:

- invoke `socket/start-service.sh` with `bash`, not `sh` — the script uses `BASH_SOURCE` and fails with `Bad substitution` under `sh`;
- run from `/app/ezyplatform`, because the classpath entries are cwd-relative;
- pass an expanded classpath containing each `socket/plugins/<name>/lib/*` and `socket/apps/<name>/lib/*` entry. Java does not expand a nested wildcard such as `socket/plugins/*/lib/*` as operators often expect.

The first boot produced repeated `ClassNotFoundException` warnings for `com.tvd12.ezyfoxserver.client.handler.*` during reflection scanning, but those warnings were nonfatal noise in this run because startup later logged zone/plugin/app startup and the process stayed up. Do not use listener binding alone as the success test: server-level websocket/TCP listeners can bind even if zero plugins load. Check `start zones`, `zone: ... added plugin`, and `start apps` log lines instead.

Verified listeners and behavior:

- websocket HTTP connector bound `0.0.0.0:2208`; `/ws` and `/management` contexts started;
- embedded MQTT broker bound `0.0.0.0:1883` with `ssl:false`, zone `iot`, plugin `ezyiot`;
- MQTT anonymous connect returned CONNACK return code 4; valid throwaway activated device credentials returned 0; wrong client returned 5 and wrong password returned 4. These numeric results are live observations, not artifact-confirmed constants; artifact review additionally shows connector validation is admin-aware, distinct from device credential validation;
- two independently activated devices completed a QoS0 subscribe/publish round trip with exact payload delivery.

Device administration evidence: device status vocabulary is `ACTIVATED`, `INACTIVATED`, `BLOCKED`; connection status vocabulary is `CONNECTED`, `DISCONNECTED`.

## 11. Websocket TLS probe

✅ Live verified with sandbox-generated self-signed material. The stock settings expose websocket SSL structure (`ssl-port` 2812 plus `ssl-config`), but `websocket.ssl.enable=false` by default and no key material ships in the image. After generating a throwaway JKS, placing it under the socket settings SSL directory, enabling `websocket.ssl.enable=true`, and restarting the socket lane:

- TCP connect to 2812 succeeded;
- `openssl s_client` completed a TLS 1.3 handshake using the self-signed `CN=localhost` certificate;
- a counter-test with a PKCS12 keystore also completed TLS 1.3 after startup finished, so keystore loading is format-flexible in practice (both JKS and PKCS12 were accepted); the SSL connector explicitly logged `Started ServerConnector ... {SSL, ...}{0.0.0.0:2812}`;
- plaintext websocket 2208 and MQTT 1883 remained available.

Conclusion: the platform can serve TLS websocket transport when operator-provided JKS key material exists, but it is not secure-by-default. Reconnect/resume semantics remain ❓ separate and unverified.

## 12. OQ round-2 security/reliability corrections

### OQ-93 encryption fallback

🫙 Artifact cross-review closes the file-creation subquestion: nothing in the scanned platform/plugin artifacts auto-creates `encryption-keys.txt`; the only write path is admin key rotation. Fresh installs therefore use the public fallback key unless an operator creates the file or rotates keys. Rotation keeps values it cannot decrypt (`can not decrypt value by old encryption key, keep it`), so do not claim silent skipping. Confirmed encrypted blast radius includes access-token encryption keys, TOTP/JWT-related secrets, skill-download tokens, and provider/settings secrets through the settings layer.

### OQ-94 ezylogin browser OAuth asymmetry

🫙 Browser-flow PKCE is absent: `code_verifier` appears in zero ezylogin classes. Browser auth-code storage has no expiry column and browser token issuance validates client secret + redirect URI as well as client ID/code. Refresh tokens are reused rather than rotated, though revocation cascade machinery exists. Whether a used browser code is invalidated by status transition remains ❓ live-testable.

### OQ-95 ecommerce transactionality — important correction

🫙 The flat “no transaction boundary” claim is stale for ecommerce 1.6.0. `VoucherUsageTransactionalRepository` and `AffiliateTokenUsageTransactionalRepository` use real manual JPA transactions with begin/commit/rollback and cancellation compensation, wired into web checkout. Remaining exposure:

- order graph writes (order/items/recipient/history) still appear individually saved outside one transaction, so half-orders remain possible;
- no pessimistic-lock evidence (`FOR UPDATE`, `LockMode`, `PESSIMISTIC`) exists, so voucher oversell behavior under concurrent checkout remains ❓ live-test required;
- `@EzyTransactional` remains a dead annotation in scanned artifacts.

### OQ-96 ezymail durability

🫙 No retry/backoff/bounce machinery exists. `QUEUE_FULL` is a recorded failure mode, not silent dropping. Manual admin re-send machinery exists, but no automatic startup recovery scan; stranded `SENDING` rows therefore persist absent operator intervention.

### OQ-99 MCP exposure

🫙/✅ MCP is graphql-plugin-hosted at `/graphql/mcp` using JSON-RPC 2.0. Earlier 0.3.2 probes enumerated 80 admin tools and 7 web tools; graphql 0.3.3 runtime evidence supersedes the count/authz posture: exactly 78 admin tools, 5 web tools, admin anonymous/invalid 401, default web MCP 404, explicit web enablement intentionally anonymous-accessible. Central dispatch has no authz, but individual tools inconsistently check roles; an `ai_tools`-only principal can still publish a public Rhino fetcher through MCP. Treat admin MCP as potentially root-shell-equivalent network surface and network-restrict it. See [../research/graphql-deep-dive-2026-12-11.md](../research/graphql-deep-dive-2026-12-11.md).

## 13. GraphQL scan/config and template callable surface

🫙/✅ OQ-91 remediation is already live-verified: removing the flag-only graphql config restored exactly 92 routes. OQ-92 is corroborated in graphql 0.3.3: the admin settings-save path writes `graphql.packages_to_scan_changed=true`; if `graphql.packages_to_scan` is missing, this becomes the kill-switch state. Operators editing graphql settings must preserve the full scan list, including its properties-file continuation format.

🫙 Template callable surface: ezyarticle 1.5.8 ships 27 exact `ezyfunctions` handlers; freestyle adds 5 handler names plus schema-fetcher usage. Evidence strongly indicates `ezyfunctions` is a server-render-time Thymeleaf utility, not a browser JavaScript bridge.


## 14. High-value verification backlog

Ranked for the next deep-dive round:

1. ✅/❓ Inspect freestyle/ezyblog/consulting unresolved `${...}` markers line-by-line and classify intentional JS template syntax vs true rendering defects.
2. ❓ Wordpress media traversal probes across both `/public/media/...` and `/wp-content/uploads/...` families.
3. ❓ Accounting formula Rhino probe separate from GraphQL: establish whether formula evaluation has the same Java-interop exposure.
4. ❓ Start selected accounting/ecommerce appenders and run a controlled order-to-paid flow to verify automatic ledger/quantity rows end-to-end.
5. ❓ Encryption-key rotation round trip with ezysupport/ezylogin/mail-server present; then characterize old-plugin behavior without claiming it in advance.
6. ❓ ezyseo `link_uri_converter_script` admin edit path and exploit-containment probe.
7. ❓ ezyblog/freestyle/consulting route-level rendering matrix beyond `/` (posts, pages, search, comments, consultation flows).
8. ❓ ezydelivery ViettelPost credential flow with sandbox/test credentials if available.
9. ❓ Socket application behavior after login/reconnect for ezychat, ezygame, lucky-wheel, and game-master-server.
10. ❓ MCP admin endpoint disablement/privilege probes, browser OAuth-code reuse, and concurrent voucher checkout races.

## 15. Agent operating rules derived from this round

- Never infer absence of automation from empty tables; inspect data appenders and their started/runnable state first.
- Never treat HTTP 204 lifecycle responses as completion; poll process/health.
- Never assume plugin web controllers register merely because controller-shaped classes exist; verify annotations/interfaces and live route inventory.
- Never activate multiple themes unintentionally; deactivate each named theme explicitly and inspect `.runtime/web/themes.txt` before judging rendering.
- Never treat script/formula settings as ordinary text configuration; they can be server-side code execution surfaces.
- Always distinguish artifact evidence from live evidence in this corpus.
