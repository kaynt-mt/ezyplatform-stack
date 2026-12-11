# Ezydefence parent artifact cross-check — 2026-12-11

Status: PARENT-ONLY, DONE_WITH_CONCERNS. Independent artifact/runtime child lanes could not be created because session creation remained `out_of_quota`; this report is therefore a parent spot-check against exact zip contents, bytecode, templates, migrations and sandbox runtime state. Artifact facts are not runtime proof unless the integrated deep-dive says so.

## Artifact identity and inventory

- Marketplace download: `https://ezyplatform.com/api/v1/released-projects/ezydefence/0.1.6/download?platformVersion=1.6.3`.
- Zip sha256 / size: 0.1.5 `e67a4ba59ca06cb12f761b1fdbb124a051eea110d7115d0e8b887b95919b0da7` / 344028 bytes; 0.1.6 `48009174e81b2b72aafff6a45151765fefcc9a9769afbae771edbe34e8619573` / 343791 bytes.
- `info.properties` targets Java 1.8. Admin/web `module.properties` both say type `admin-plugin`/`web-plugin`, version `0.1.6`, package `org.youngmonkeys.ezydefence`, description `Protects your website from DDoS attack by prevent flushing requests and block IPs in the black list`.
- 0.1.6 jar inventory: admin plugin sha256 `16757bfaa9298249290d92841833c0aa91f898eeb811fd1f76961f2fa0d899fd`, 94403 bytes, 88 classes; web plugin sha256 `e0c25c5fba23a9bc25181dd51b2e7b2ed412272970b30e5663ca63dadd70894d`, 29372 bytes, 24 classes; SDK sha256 `5615f05ac095b1d76ae7702ceeec82506ef140b5d18777959bbb5220c8e2f0fe`, 123441 bytes, 116 classes, byte-identical in admin and web lanes. Decompiled Java-file counts: admin 84, SDK 97, web 24.
- Runtime sandbox jar hashes matched those exact 0.1.6 values.
- Compile metadata pins ezyarticle `1.5.8` and jsoup `1.18.3`; the admin/web `module.properties` files declare no dependency. The artifact nevertheless hard-references ezyarticle post types/entities/managers for region scripts, so ezyarticle is an implicit runtime dependency of the region-script feature, not a cleanly declared optional integration.

## Exact 0.1.5→0.1.6 release delta

File-hash comparison shows only metadata/dependency versions plus `admin-ip/list.html`; no class files were added, removed or changed. The template change moves admin-ip values out of inline JavaScript string interpolation into `th:data-admin-ip-*` attributes. This is narrow DOM/XSS hardening for the server-rendered admin-ip screen only. It is not a broad security release: blacklist, whitelist, monitored-service and request-dashboard client-side templates still interpolate API values into HTML/template literals without encoding.

## Route and authorization inventory

27 admin API method+URI routes, all `@Authenticated` and directly `@EzyFeature`-annotated:

| family | feature | routes |
|---|---|---|
| settings/appender | `defence_settings` | GET/PUT `/settings`, PUT `/settings/admin`, PUT `/settings/monitored-service-status-appender/start|stop|restart` |
| blacklist | `black_list_management` | GET `/blacklist`, POST `/blacklist/add`, PUT/DELETE `/blacklist/{blockedIpId}` |
| whitelist | `white_list_management` | GET `/whitelist`, POST `/whitelist/add`, PUT `/whitelist/edit-item`, DELETE `/whitelist/delete-item` |
| admin IPs | `admin_ip_management` | POST `/admin-ips/add`, PUT/DELETE `/admin-ips/{ip}` |
| regions | `white_list_management` | GET `/ip-regions`, GET/PUT `/ip-regions/selected` |
| monitored services | `devops` | GET `/monitored-services`, POST `/monitored-services/add`, PUT/DELETE `/monitored-services/{id}` |
| observed traffic | `request_management` | GET `/requested-ips`, `/requested-uris`, `/requested-ip-uris` |

Web lane has no plugin management API; enforcement is interceptor-based. Authorization granularity is questionable: region selection is grouped under `white_list_management`, while monitored-service SSRF/probing is grouped under broad `devops` rather than a dedicated defence monitoring feature.

## Enforcement mechanism facts

- `WebEzyDefenceInterceptor` priority is integer-minimum, resolves client IP, then calls `EzyDefenceWatcher.acceptRequest` before all normal handler logic. It tracks accepted non-management requests asynchronously.
- `AdminEzyDefenceInterceptor` priority is also integer-minimum. It only applies the admin-IP allowlist and defence-token bypass; blacklist/rate/region/URI-whitelist enforcement is web-lane logic, not admin-lane logic.
- Web blocking order: exact in-memory/DB-synced blacklist, URI-scoped whitelist, region check, fixed-window per-IP rate check.
- Manual and automatic block rows are exact strings in `ezydefence_blocking_ips`; there is no CIDR/range matching layer for blacklist rows.
- Blacklist rows synchronize from DB to memory every 5 seconds. Runtime enforcement in a multi-instance deployment is therefore eventually consistent across instances; rate frames are local memory.
- Rate limiting uses `EzyActionFrameSecond.addActions`, whose implementation is a fixed one-second window (`actions += n > maxActions`), not a sliding window. Bursts around a window boundary can exceed the nominal per-second rate. The counter increment is also a non-atomic read-modify-write on a volatile field; concurrent Jetty workers can lose increments, so the artifact design can undercount exactly when traffic is concurrent. Runtime did not load-test this race. Default max is 1000 requests/second/IP and default block duration is 60000 ms.
- Whitelist semantics are URI-scoped exact-string IP ACLs. If neither the raw URI nor template is configured, traffic is allowed; once either is configured, only exact listed IP strings pass. It is not a global “trusted IP” allowlist and does not parse CIDRs.
- Admin-IP entries are exact strings. `hasAdminIp` activates the restriction; `containsAdminIp` is a database exact-match lookup. Service/database errors are caught and leave `allowedIp=true`, so admin-IP enforcement is fail-open during backend failures.
- The defence token is stored as a plain settings text value. Correct presentation when blocked sets a one-year `HttpOnly` cookie at path `/`; artifact shows no explicit `Secure` or SameSite attribute. Admin settings UI renders the token and writes it into browser history/query string after save.

## Client-IP/proxy mechanism facts

`EzyDefenceClientIpResolver` uses the socket peer unless `environmentManager.isWithoutProxy()` is true. Otherwise it honors `X-Forwarded-For`/`X-Real-IP` only when the immediate peer is inside configured trusted-proxy CIDRs. The XFF algorithm walks right-to-left and returns the first non-trusted hop; if every listed hop is trusted, it returns the leftmost/last trusted header hop. Thus the deployment proxy must overwrite/sanitize client-supplied forwarding headers. Default trusted proxies include loopback/private/CGNAT/ULA ranges.

Artifact/runtime root cause now identified: artifact says changing `trustedProxies` should constrain this behavior, but core `JettyApplicationBootstrap` unconditionally adds Jetty `ForwardedRequestCustomizer` to the normal connector. Jetty 9.4.58 takes the **leftmost** `X-Forwarded-For` value and calls `request.setRemoteAddr(...)` before plugin interceptors run. Consequently, on any request carrying XFF the plugin resolver no longer sees the real immediate peer; a spoofed public client IP has already become `remoteAddress`, so the trusted-proxy CIDR check returns that same spoofed value instead of rejecting the header. This explains why custom `192.0.2.x/32` settings did not stop XFF spoofing even after restart. It also means `server.without_proxy`/direct mode cannot reliably ignore XFF in the stock runtime: direct mode still reads the already-rewritten `remoteAddr`. `X-Real-IP` is not rewritten by that Jetty customizer, so the plugin CIDR gate can still apply to X-Real-IP when XFF is absent.

## Region/script mechanism facts

- Built-in APNIC fetcher supports only Vietnam (`VN`) and downloads `https://ftp.apnic.net/stats/apnic/delegated-apnic-latest` with 10s connect/30s read timeouts. It uses HTTPS but no independent checksum/signature verification.
- `WebIpRegionManager` fetches asynchronously on first use. Until ranges exist, `ranges == null || ranges.contains(ip)` is fail-open. Successful ranges cache 24h; failures retry after 5 minutes.
- `IpRangeSet.contains` always allows any-local/loopback/link-local/site-local, IPv4 CGNAT `100.64.0.0/10`, and IPv6 ULA even when those addresses are outside configured region ranges. `containsInRanges` does not include that local-address exception.
- Region scripts are published ezyarticle posts of type `ezydefence_ip_region_fetcher_script`; summary carries JSON region metadata and content is evaluated through core `JavascriptService` (Rhino). Up to 100 published scripts are discovered. Scripts are re-read at fetch time and therefore form a hot trusted-code-execution boundary.
- Admin validation of selected region checks only nonblank. Unsupported/typo region codes are accepted and then fail open because no ranges exist.

## Request tracking/privacy/write amplification

Every accepted non-management web request enqueues one item. A single worker performs three separate read-modify-write transactions per item: IP aggregate, URI aggregate and IP×URI aggregate. URI is truncated to 300 chars. Queue capacity is 10000; when full the observation is dropped with only an info log. There is no batching, traffic-row retention/pruning worker, anonymization or deletion API. Rows are aggregate counters, not per-request logs, but exact IP/domain/URI pairs are personal/security telemetry and can grow with cardinality. Query strings are not stored because `getRequestURI()` excludes them.

Because client IP strings are not validated as IP literals before storage, a proxy-passed forwarding header can place arbitrary short HTML-ish strings into the security telemetry tables. Request-dashboard templates insert those values into HTML/template literals unescaped.

## Monitored services

- Validation requires only nonblank service name/URL and positive nonzero ping period. It does not validate URL syntax, scheme, host, publicness or SSRF targets.
- The worker uses `java.net.URL`/`HttpURLConnection`, HEAD first then GET if HEAD fails, 5s connect/read timeouts, and marks any HTTP status 200–499 as UP. Only 5xx/network errors are DOWN. Redirects and 404s are therefore UP.
- The stored `ok_condition` field is never evaluated in the worker; it is operationally dead in 0.1.6.
- `stop()` waits unboundedly on a future and can hang indefinitely when a race/inactive timing leaves no worker passing the narrow completion-signal path. `restart()` always calls `stop()` first.
- The worker auto-starts only when the persisted started flag is true and the instance is master.
- For installations with more than 100 due monitored rows, batching is artifact-fragile: entities are mutated to future `nextCheckingTime` before the cursor is advanced, then that mutated future time is reused as the next upper bound. Exact duplicate/skip behavior depends on ordering/data and was not runtime-tested.

## Validation and persistence defects

- Settings PUT validates all three scalar fields; sparse `{}` is rejected rather than destructively written. Invalid trusted-proxy CIDRs are rejected.
- Admin defence token has no validation and is not encrypted at rest.
- Blacklist/admin-IP/whitelist IP validators check blank/length only; they do not require IP literals. Blacklist duplicate detection exists. Duration must be positive but has no upper bound.
- Blacklist duration is multiplied by 1,000,000 and passed to `LocalDateTime.plusNanos`; large positive values can overflow long nanoseconds, making expiry incorrect or persistence fail. No upper-bound validation exists.
- Whitelist edit saves all desired rows before deleting rows not in the desired set. Because rows have no id and share unique `(uri,ip)`, retaining an existing IP during edit attempts a duplicate insert. Runtime confirmed this path returns 500 and does not apply the edit.
- Monitored-service fields lack length validation even though schema caps service name/URL; overlong values can become 500 persistence errors rather than 400 validation. The save request also accepts caller-controlled `status` without enum validation and persists it until the checker next overwrites the row.

## Migration inventory and risk

Fresh install converges to exactly 7 tables: `ezydefence_admin_ips`, `ezydefence_blocking_ips`, `ezydefence_monitored_services`, `ezydefence_requested_ip_uris`, `ezydefence_requested_ips`, `ezydefence_requested_uris`, `ezydefence_white_uri_ips`.

Migration files include create scripts plus `alter_truncate_uri.sql`, `alter_to_add_domain_name.sql`, and `alter_varchar_25_to_50.sql`. Every downloadable 0.1.1–0.1.6 bundle already carries the same final-shape create DDL; 0.1.0 was unavailable. `alter_to_add_domain_name.sql` repeatedly truncates/modifies a `uri` column on `ezydefence_requested_ips`, a column absent from all inspectable create DDL. Whether an unavailable pre-0.1.1 schema legitimately had that column is unknown; do not call the reference proven copy-paste for every upgrade. What is exact: the script then drops primary keys/indexes and rebuilds wide indexes on high-volume tables, there are no down migrations, and fragment execution is nontransactional/continuing. Runtime fresh install logs show fragment-level failures are logged and the runner continues, converging because the create DDL is already final while recording the script as run. Real upgrades from any pre-domain schema remain unrehearsed and potentially high risk: statements can partially apply, indexes may be dropped before failed later fragments, and large tables may be rebuilt without a maintenance window.

## Remaining artifact-only concerns

- Exact browser execution of the unescaped dashboard DOM sinks was not separately browser-rehearsed; runtime did prove hostile input reaches the API/table and templates contain direct unescaped sinks.
- Exact external APNIC availability/contents was not downloaded in this pass.
- Whether classloader startup hard-fails without ezyarticle is untested; the hard references are exact artifact facts.
- No dangerous Rhino/file/process/network payload was tested.
