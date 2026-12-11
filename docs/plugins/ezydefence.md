# ezydefence

Security layer: exact-IP policies, URI-scoped allowlists, fixed-window rate blocking, regional IP rules, admin-IP restriction, observed-traffic aggregates and active service monitoring.

- **Marketplace version on core 1.6.3:** `0.1.6` (admin+web lanes) · **Deep-verified:** 2026-12-11 on disposable sandbox with exact artifact hashes.
- **Method:** parent artifact bytecode/template/migration inspection plus runtime positive/negative probes; **no independent lane evidence exists** because child sessions were quota-blocked. Full evidence: [ezydefence deep dive](../research/ezydefence-deep-dive-2026-12-11.md).

## Operational verdict

Use ezydefence as a **coarse exact-IP emergency brake and admin-IP gate**, not as a comprehensive DDoS/WAF control plane. Proven useful controls: exact web blacklist entries, URI-scoped exact-IP ACLs, low-rate temporary bans, admin exact-IP restrictions and region-script enforcement after asynchronous load. Major qualifications: client-IP trust is proxy-fragile and the custom `trustedProxies` setting cannot protect XFF because Jetty pre-rewrites `remoteAddr`; policy entries are exact strings rather than CIDRs; rate limiting is fixed-window/local/non-atomic/default-1000rps; region enforcement is fail-open while data is absent and bypasses local/private addresses; traffic telemetry carries stored-XSS/privacy risk; monitored services are privileged SSRF/probing with dead `ok_condition` and a restart hang; migrations are noisy and pre-domain upgrades are unproven/potentially high risk.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Blacklist** | ✅ runtime | exact fake IP → bare web 406, neighboring IP 200, delete/expiry restore; invalid literals accepted; CIDR-shaped rows are literal strings only |
| **URI whitelist** | ✅ runtime | configured URI allows exact listed IP and 406es others; absent URI config means open; edit retaining an existing IP fails 500 and does not apply |
| **Rate limiting** | ✅ runtime+artifact | max=2/sec produced `200 200 406...`, expiry restored access; implementation is fixed one-second window/local non-atomic memory, default 1000/sec/IP and 60s block |
| **Admin-IP restriction + defence token** | ✅ runtime | once any admin-IP row exists, nonmatching admin requests 406 before auth; correct token query/cookie bypasses; token plaintext, one-year cookie, no Secure/SameSite observed |
| **Client-IP/proxy resolution** | ❌ high-risk | default deployment honors XFF/X-Real-IP; custom nonmatching `trustedProxies` did not stop spoofed XFF because Jetty rewrites `remoteAddr` before the plugin gate; X-Real-IP was correctly ignored in the same control |
| **IP regions + scripts** | ✅ runtime+artifact | unsupported regions accepted/fail-open; custom Rhino-backed script hot-discovered and enforced after async fetch; local/private/CGNAT/ULA bypass region ranges |
| **Monitored services** | ✅ runtime+artifact | loopback/private URLs accepted; dead endpoint DOWN; 404 endpoint UP despite `ok_condition`; condition is ignored; restart-after-stop can hang |
| **Observed-traffic storage** | ✅ runtime+artifact | aggregate exact IP/domain/URI/count rows, three transactions per accepted item, queue cap 10000, no traffic-row pruning/anonymization/delete API |
| **Admin rendering safety** | ❌ high-risk | unvalidated XFF HTML-like strings reach tables/API raw; request/blacklist/whitelist/monitoring templates concatenate values into HTML/template literals unescaped. 0.1.6 fixed only admin-ip list |
| Scale | measured | 27 admin API routes, 7 tables, admin 88 classes / SDK 116 / web 24 |

## Complete endpoint inventory

**27 admin API routes** under `/ezydefence/api/v1/`; **web lane: zero management routes** because enforcement is interceptor-based.

### Admin lane — `/ezydefence/api/v1/` (27)

| family/feature | routes |
|---|---|
| settings/appender (`defence_settings`) | `GET /settings` · `PUT /settings` · `PUT /settings/admin` · `PUT /settings/monitored-service-status-appender/start` `/stop` `/restart` |
| blacklist (`black_list_management`) | `GET /blacklist` · `POST /blacklist/add` · `PUT /blacklist/{blockedIpId}` · `DELETE /blacklist/{blockedIpId}` |
| whitelist (`white_list_management`) | `GET /whitelist` · `POST /whitelist/add` · `PUT /whitelist/edit-item` · `DELETE /whitelist/delete-item` |
| admin IPs (`admin_ip_management`) | `POST /admin-ips/add` · `PUT /admin-ips/{ip}` · `DELETE /admin-ips/{ip}` |
| IP regions (`white_list_management`) | `GET /ip-regions` · `GET /ip-regions/selected` · `PUT /ip-regions/selected` |
| monitored services (`devops`) | `GET /monitored-services` · `POST /monitored-services/add` · `PUT /monitored-services/{id}` · `DELETE /monitored-services/{id}` |
| observed traffic (`request_management`) | `GET /requested-ips` · `GET /requested-uris` · `GET /requested-ip-uris` |

Authorization granularity caution: region selection is under `white_list_management`; SSRF-capable monitored-service control is under broad `devops`, not a dedicated defence-monitoring feature.

## Entity model — 7 tables

- `ezydefence_admin_ips` — exact admin IP plus note.
- `ezydefence_blocking_ips` — exact IP string, blocking admin id, blocked-at/until; expired rows remain.
- `ezydefence_white_uri_ips` — exact URI×IP rows.
- `ezydefence_monitored_services` — service name, URL, ping period, dead `ok_condition`, status/next-checking-time.
- `ezydefence_requested_ips`, `ezydefence_requested_uris`, `ezydefence_requested_ip_uris` — aggregate exact traffic telemetry with domain/count/last-requested-at.

## Integration surfaces

- **Admin APIs/UI:** full policy management and traffic dashboards.
- **Web interceptor:** exact blacklist, URI whitelist, region and rate enforcement before ordinary handlers.
- **Admin interceptor:** exact admin-IP restriction plus defence-token bypass only; web blacklist/rate/region do not protect admin.
- **Ezyarticle dependency:** region scripts are published posts of type `ezydefence_ip_region_fetcher_script` and execute through core Rhino. This makes ezyarticle an implicit dependency of the region-script feature despite absent module dependency metadata.
- **APNIC:** built-in region data supports VN via outbound HTTPS download without independent checksum/signature verification.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Coarse emergency brake for all web plugins** | exact client-IP blocks and URI ACLs run in-process before other web handlers |
| **Complements ezysupport/nginx** | ezysupport manages host edge; ezydefence is application-lane filtering. Neither replaces correct proxy header sanitization/network ACLs |
| **Composable with ezyarticle scripts** | region scripts are hot-published trusted code artifacts; backup/reinstall must account for them |
| **Not a standalone DDoS solution** | default 1000/sec/IP, fixed-window local counters, per-request telemetry writes and fail-open region semantics mean high-volume attacks can stress the application/database before protection helps |

## Known gaps + operational guidance

- Verify reverse-proxy behavior in the exact deployment before relying on any IP policy. Application `trustedProxies` cannot protect the XFF path in the stock runtime; enforce XFF sanitization at the edge.
- Prefer VPN/network ACL/zero-trust access for admin; admin-IP rows are exact, fail-open on service errors, and wrong rows can lock operators out.
- Treat defence tokens as credentials: rotate, avoid sharing query URLs, understand plaintext settings + long-lived cookie + browser-history leakage.
- Do not use region blocking as a compliance boundary; unsupported/absent data is fail-open and private/local traffic bypasses ranges.
- Monitor traffic-table cardinality/queue lag; define external retention/privacy controls.
- Avoid routine monitored-service `restart`; use verified stop/start and never point it at sensitive internal services unless SSRF risk is accepted.
- Rehearse upgrades from older schemas on backups; fresh install converges noisily but pre-domain migrations are unproven and index/PK rebuilds are potentially risky.

## Evidence log — 2026-12-11

- Exact zip/jar hashes, module inventory, class counts, release diff, route/feature map, schema, migrations and bytecode: [parent artifact cross-check](../research/ezydefence-parent-artifact-crosscheck-2026-12-11.md).
- Positive/negative enforcement, proxy/header, whitelist edit, admin token, region script, monitoring, migration, telemetry-XSS and cleanup evidence: [runtime cross-check](../research/ezydefence-0.1.6-runtime-crosscheck-2026-12-11.md).

[Back to the plugin index](README.md)
