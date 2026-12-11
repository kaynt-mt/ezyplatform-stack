# Ezydefence 0.1.6 runtime cross-check — 2026-12-11

Status: DONE_WITH_CONCERNS, PARENT-ONLY. No independent runtime lane exists because child-session creation remained `out_of_quota`. All probes ran only in the disposable sandbox compose project. Client IPs were TEST-NET/private fixture values; monitored targets were loopback or a local fixture server; no real external service was attacked. No secrets are reproduced.

## Positive controls and enforcement matrix

| probe | exact runtime result | verdict |
|---|---|---|
| installed module metadata | admin/web both report version `0.1.6`; deployed jar hashes match marketplace artifact exactly | positive |
| table inventory | exactly 7 `ezydefence_*` tables after install | positive |
| anonymous settings read | `GET /ezydefence/api/v1/settings` → 401 `{"token":"invalid"}` | positive auth control |
| sparse settings PUT `{}` | 400 with required errors for `trustedProxies`, `blockingDuration`, `maxRequestPerSecondPerIp`; no write | positive validation control |
| invalid trusted proxy CIDR | 400 `{"trustedProxies":"invalid"}` | positive validation control |
| default effective settings vs API read | fresh GET returned `maxRequestPerSecondPerIp:0`, `blockingDuration:0`, default proxy list; web enforcement artifact uses effective defaults 1000/60000 when rows absent | misleading API representation |
| XFF spoof under default proxy config | `X-Forwarded-For: 203.0.113.77` was stored/used as client IP | confirmed |
| X-Real-IP spoof under default proxy config | `198.51.100.88` was stored/used as client IP | confirmed |
| XFF chain | `198.51.100.99, 10.0.0.8` resolved to `198.51.100.99` | consistent with plugin right-to-left logic but also confounded by Jetty leftmost rewrite |
| all-trusted-looking XFF | `X-Forwarded-For: 10.0.0.8` resolved to `10.0.0.8` | proxy-sanitization dependency; not a discriminator for plugin chain logic |
| custom trusted-proxy exclusion with XFF | after saving only `192.0.2.55/32` then `192.0.2.56/32`, spoofed TEST-NET XFF was still used after hot-cache waits **and after full service restart** | defect confirmed for XFF |
| blacklist exact IP | fake `203.0.113.77` row → matching XFF request bare 406, neighboring IP 200; deleting row and waiting sync restored 200 | enforcement confirmed |
| blacklist on admin lane | same fake-blacklisted XFF to admin settings returned ordinary 401 unauthenticated, not blacklist 406 | blacklist is web-lane only |
| invalid blacklist literal | `not-an-ip` accepted with 204 | validation defect |
| duplicate blacklist row | second add returned 400 `{"ip":"duplicated"}` | positive duplicate control |
| CIDR blacklist row | `203.0.113.0/24` accepted; member `203.0.113.55` remained 200 while literal string `203.0.113.0/24` in XFF was 406 | exact-string only, no CIDR semantics |
| low rate setting | after max=2/sec and duration=3000ms, five fast requests from one fake IP returned `200 200 406 406 406`; row was persisted; after expiry/sync same IP returned 200 | rate enforcement/expiry confirmed |
| URI whitelist | configured `/def-whitelist-probe` with fake IP `203.0.113.90`; no-XFF and other fake IP returned 406, allowed fake IP 200; deleting restored 200 | enforcement confirmed |
| whitelist edit retaining existing IP | create with IP A then edit to A+B returned 500 `javax.persistence.PersistenceException`; only A remained | operational defect confirmed |
| admin-IP restriction | after adding fake `203.0.113.200`, normal authenticated and anonymous admin requests without that XFF returned bare 406; same authenticated request with XFF `203.0.113.200` returned 200 | admin lockout/enforcement confirmed |
| defence token | correct query token while blocked returned 200 and `Set-Cookie` with `Max-Age=31536000`, `Path=/`, `HttpOnly`; no Secure/SameSite attribute observed. Wrong token returned bare 406. Cookie-only request returned 200 | bypass confirmed; custody weak |
| fresh region state | regions list only `VN`; selected value null while effective default is `*` | misleading API representation |
| invalid region | `zz` accepted and persisted as `ZZ`; public traffic remained 200 | fail-open/validation defect confirmed |
| custom region script | published fixture ezyarticle post of type `ezydefence_ip_region_fetcher_script` with fixture CIDR; regions list immediately included `XX` without restart | hot script discovery confirmed |
| custom region enforcement | after selecting `XX`, first outside-range request was 200 while async ranges loaded; seconds later outside-range request was 406, in-range request 200, private `10.77.0.9` request 200 | fail-open-first-fetch, exact enforcement and local bypass confirmed |
| monitored dead loopback | loopback URL accepted; after appender start status became DOWN | SSRF acceptance + basic checker confirmed |
| monitored 404 with condition `status == 200` | local fixture 404 endpoint became UP | condition ignored / 200–499 UP confirmed |
| monitored stop then restart | first stop returned 204 in about 1.4s; immediate restart emitted pre-handle log but no post-handle/HTTP response within about 12s and DB flag remained false | restart-after-stop hang reproduced |
| monitored update/delete | update/delete by numeric id returned 204 | no path-variable failure in this runtime |
| unvalidated XFF active-looking string | `<img src=x onerror=alert(1)>` sent as XFF was stored byte-for-byte in requested IP tables and returned raw by admin API | stored input chain confirmed; browser execution not separately rehearsed |

## Installation/migration runtime evidence

- During plugin activation restart, web schedulers began querying `ezydefence_white_uri_ips` and `ezydefence_blocking_ips` before those tables existed; SQL errors appeared in logs. After migrations completed, the schedulers became functional.
- The migration runner logged fragment failures such as `Unknown column 'uri' in 'where clause'` / `Can't DROP 'index_request_count_ip'` inside `alter_to_add_domain_name.sql`, then continued to later fragments. `ezy_run_script_histories` still recorded all seven scripts as run. Final schema matched the fresh DDL and converged to 7 tables.
- This proves noisy/continuing behavior on fresh install only. It does not prove a real older-schema upgrade converges safely.

## Request tracking observations

- Requests increment aggregate rows rather than creating one row per request. Example: three `/` requests became one IP/domain/URI row with `request_count=3`.
- Domain values include the host **with port** in this sandbox (`127.0.0.1:18080`).
- Request tracking records exact resolved client IP, URI and domain. It excludes query strings by servlet API shape.
- Runtime confirmed that invalid/non-IP XFF strings are stored if the forwarding-header path is trusted. No traffic-row retention/pruning behavior was observed.

## X-Forwarded-For versus X-Real-IP root cause

A focused post-restart control made the split exact: with `trustedProxies` containing only nonmatching `192.0.2.56/32`, `X-Real-IP: 203.0.113.175` was ignored and the request tracked as docker peer `172.18.0.1`, while `X-Forwarded-For: 203.0.113.176` was tracked as the spoofed public value. Artifact inspection explains the asymmetry: core Jetty bootstrap unconditionally adds `ForwardedRequestCustomizer`; Jetty takes the leftmost XFF and mutates `request.remoteAddr` before ezydefence runs. Thus ezydefence cannot apply its trusted-proxy gate to the real peer for XFF-bearing requests. X-Real-IP is not Jetty-rewritten, so the plugin gate still works in that narrower case.

## Runtime limits and non-proven items

1. **No remaining trusted-proxy mystery:** the XFF bypass is artifact-explained and runtime-confirmed. Operators must sanitize/overwrite XFF at the edge; application `trustedProxies` cannot protect the XFF path in this runtime.
2. Browser execution of the dashboard XSS sink was not separately performed; the end-to-end chain is input acceptance/storage/raw API output plus exact unescaped template sink, not a browser screenshot.
3. Queue saturation/write amplification and multi-instance behavior were not load-tested.
4. Real APNIC download and production proxy header sanitization were not tested.
5. Rhino reachability beyond benign object-returning region fixture was not tested.
6. Real upgrades from pre-domain schemas were not rehearsed.

## Cleanup verification

All fixtures were removed before documentation: fake blacklist/whitelist/admin-IP rows, defence token/settings rows, monitored-service rows, local fixture server, region setting and region-script post. Post-cleanup counts for fixture-owned policy tables/settings/post were all zero. Fixture `/def-*` request aggregates and fake/XSS IP aggregate rows were deleted, including the focused trusted-proxy reproduction rows. The Python fixture server was stopped. The service was restarted during trusted-proxy analysis; those restarts also cleared the hung restart request thread context. Aggregate counters for pre-existing non-fixture traffic may have ordinary increments and were not reset.
