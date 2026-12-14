# ezydefence

Security layer: IP policies, allowlists/blocklists, HTTP request filtering, regional IP rules, service monitoring — for every lane of the platform.

- **Marketplace version on core 1.6.1:** `0.1.6` (admin+web lanes) · **Verified:** 2026-11-30 on sandbox (no declared dependencies).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no blocking policy was exercised against live traffic. Earlier artifact scan (181/121 top-level classes per lane) folded in where marked.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Blacklist / whitelist** | ✅ routes | 4 admin API routes each (corrected from 3 by verbatim enumeration) — IP blocklists and allowlists are managed entities, backed by `ezydefence_blocking_ips` + `ezydefence_white_uri_ips` tables. Carried-forward probe: admin `/ezydefence/blacklist` and `/whitelist` → 200 |
| **Admin-IP restrictions** | ✅ routes | 3 admin API routes + `ezydefence_admin_ips` table — **the admin panel itself can be IP-restricted**, the single highest-value hardening feature for internet-facing deployments |
| **IP regions** | ✅ routes | 3 admin API routes (corrected from 2 — `GET /ip-regions` + GET/PUT `/selected`) — region-based IP rules (artifact scan shows `IpRegionScriptPostRepository` — region logic is script-extensible, likely the platform's Rhino mechanism ❓ unverified) |
| **Monitored services — active health-checking** | ✅ routes+schema | `GET/POST /monitored-services` `[/add]` + `PUT/DELETE .../{id}` + **controllable appender** `PUT /settings/monitored-service-status-appender/start|stop|restart`; schema carries `health_check_url`, `ping_period_in_seconds`, `ok_condition`, `next_checking_time` — **active probing of external services with configurable success conditions**, shop/user-linkable |
| Settings | ✅ routes | 6 admin API routes (incl. the 3 monitored-service-appender control routes) — filtering behavior is configuration-driven |
| **Request-observation storage** | ✅ measured | `ezydefence_requested_ips`, `ezydefence_requested_uris`, `ezydefence_requested_ip_uris` tables — **the plugin records which IPs hit which URIs**, i.e. traffic-observation data feeding blocklist decisions, not just static rules |
| Enforcement machinery | 🫙 artifact | `AdminEzyDefenceInterceptor` + `WebEzyDefenceInterceptor` + `WebEzyDefenceWatcherConfig` in artifact scan — **interceptors exist on both lanes**, so filtering is enforced in-process at the HTTP layer; actual block/allow behavior untested |
| Scale | measured | 27 admin API routes, 7 tables — a substantial security subsystem, not a toy |

## Complete endpoint inventory

**Counting convention:** runtime-extracted route registrations, deduplicated by exact method+path. **27 admin API routes** under `/ezydefence/api/v1/` — matches the claimed count exactly. **Web lane: zero management routes** — enforcement is interceptor-based, so the web lane needs no API surface; nothing plugin-prefixed registers there.

### Admin lane — `/ezydefence/api/v1/` (27)

**Settings + appender control (6)**

| Method+Path | Purpose |
|---|---|
| `GET /settings` · `PUT /settings` | read/update filtering configuration (2) |
| `PUT /settings/admin` | admin-lane-specific filtering settings |
| `PUT /settings/monitored-service-status-appender/start` `/stop` `/restart` | **controllable appender** — the health-check scheduler can be started/stopped/restarted live (3) |

**Blacklist (4)**

| Method+Path | Purpose |
|---|---|
| `GET /blacklist` | list blocked IPs |
| `POST /blacklist/add` | block an IP (supports time-bounded blocks per schema) |
| `PUT /blacklist/{blockedIpId}` · `DELETE /blacklist/{blockedIpId}` | edit/remove a block entry (2) |

**Whitelist (4)**

| Method+Path | Purpose |
|---|---|
| `GET /whitelist` | list allowlisted URI×IP pairs |
| `POST /whitelist/add` | add an allowlist entry |
| `PUT /whitelist/edit-item` · `DELETE /whitelist/delete-item` | edit/remove entries — note the non-RESTful item addressing (2) |

**Admin-IP restrictions (3)**

| Method+Path | Purpose |
|---|---|
| `POST /admin-ips/add` | allowlist an admin-panel IP |
| `PUT /admin-ips/{ip}` · `DELETE /admin-ips/{ip}` | edit/remove — **the admin panel itself can be IP-restricted** (2) |

**IP regions (3)**

| Method+Path | Purpose |
|---|---|
| `GET /ip-regions` | available region list |
| `GET /ip-regions/selected` · `PUT /ip-regions/selected` | read/update which regions are selected for rules (2) |

**Monitored services (4)**

| Method+Path | Purpose |
|---|---|
| `GET /monitored-services` · `POST /monitored-services/add` | list/register external services to health-check (2) |
| `PUT /monitored-services/{id}` · `DELETE /monitored-services/{id}` | edit/remove — probe config: `health_check_url`, `ping_period_in_seconds`, `ok_condition` (2) |

**Observed-traffic query (3)**

| Method+Path | Purpose |
|---|---|
| `GET /requested-ips` | which IPs have hit the site (aggregate counters) |
| `GET /requested-uris` | which URIs have been hit |
| `GET /requested-ip-uris` | IP×URI pair counters — the data behind blocklist decisions |

**Reconciliation:** 6 settings + 4 blacklist + 4 whitelist + 3 admin-ips + 3 ip-regions + 4 monitored-services + 3 requested-* = **27** ✓ — matches the runtime extraction exactly. Note the feature-inventory's earlier per-family guesses ("3 each" for blacklist/whitelist/admin-ips, "2" for ip-regions) are corrected by this verbatim extraction: blacklist is 4 (GET list was undercounted), whitelist 4, ip-regions 3, monitored-services 4 (the appender control routes belong to the settings family, not monitored-services).

## Entity model — 7 tables / 41 columns (extracted 2026-11-30)

**Policy tables:**
- **`ezydefence_admin_ips`** — `ip` + `note` — admin-panel allowlist.
- **`ezydefence_blocking_ips`** — `ip`, **`blocked_by_admin_id`** (attribution — who blocked), **`blocked_at` + `blocked_until`** — **time-bounded blocks supported** (temporary bans auto-expire).
- **`ezydefence_white_uri_ips`** — `uri` + `ip` — allowlisted IP-per-URI pairs.
- **`ezydefence_monitored_services`** (12 cols) — **`service_name` + `health_check_url` + `ping_period_in_seconds` + `ok_condition` + `next_checking_time`** — active health-checking with configurable probe conditions; `shop_id`/`user_id` linkage (services can belong to shops/users — multi-tenant monitoring).

**Observed-traffic fact tables** — `requested_ips` / `requested_uris` / `requested_ip_uris`: each carries `domain_name` (multi-domain aware — composes with ezysupport domain-settings), `request_count`, `last_requested_at` — **aggregate counters, not per-request logs** (mitigates the write-volume concern partially: upsert-increment rather than insert-per-request, though high-cardinality URI×IP pairs can still grow unbounded — pruning unverified).

## Integration surfaces

- **Admin APIs:** 27 routes under `/ezydefence/api/v1/` — full policy management: settings, whitelist, blacklist, admin-ips, ip-regions, monitored-services.
- **Admin UI:** blacklist/whitelist/admin-ips/requests/monitored-services screens — including a `requests` view over the observed-traffic tables.
- **Enforcement point:** in-process interceptors on admin and web lanes — protection applies to every plugin served by those lanes without per-plugin integration. Artifact scan also shows `AdminEzyDefenceExceptionHandler` — blocked-request error rendering is part of the design, not an afterthought.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Security layer for all plugins** | because enforcement is interceptor-based, every other plugin's HTTP surface (storefront, APIs, webhook ingress endpoints like ezypayment's `/payment/verify/{code}` or ezychat's webhook lane) sits behind the same filtering — one policy plane for the whole site |
| **Complements ezysupport host management** | ezysupport manages nginx/certbot at the host edge; ezydefence filters inside the application — defense in depth, non-overlapping layers |
| **No declared dependencies** | installable on any site regardless of plugin stack; the natural first install on internet-facing deployments alongside ezylogin |
| **Observed-traffic data** | the requested-IP/URI tables are a data source abuse-detection or analytics tooling could mine (no such consumer ships — build opportunity) |

## Known gaps + open questions

- **No enforcement test executed:** no IP was blocked and then probed — interceptor presence is artifact-verified, blocking behavior is not. The critical experiment: add blacklist entry → confirm 403/deny from a matching client.
- Default filtering posture on fresh install (fail-open vs fail-closed; whether admin-ips empty means "no restriction") — unverified, security-relevant. **Operational hazard if fail-closed: an empty or wrong admin-ips entry could lock operators out of the admin panel itself** — test ordering matters in any pilot.
- Interaction with reverse proxies: whether enforcement reads remote socket addresses or `X-Forwarded-For` — unverified; decisive for deployments behind the ezysupport-managed nginx edge, where all remote addresses would otherwise be the proxy's.
- Write volume and pruning of the requested-* tables under load — unverified; potential unbounded-growth table on busy sites.
- Region-rule semantics (which region database? script evaluation order?) — unverified.
- Monitored-services: what monitoring actually does (probe? alert? integrate with logs-monitor?) — unverified.
- IPv6 handling — unknown.

## Evidence log — 2026-11-30

1. Installed ezydefence 0.1.6 on the sandbox compose project, activated, restarted; admin+web 200, migrations applied.
2. Route inventory: **27 admin API routes** from live admin-server.log — initial family estimate superseded by the verbatim enumeration 2026-11-30: settings 6 (incl. appender control) · blacklist 4 · whitelist 4 · admin-ips 3 · ip-regions 3 · monitored-services 4 · requested-* 3 = 27 ✓; web lane: 0 plugin routes (interceptor-based enforcement needs no API surface) — full enumeration in the inventory section above.
3. Tables: **7 `ezydefence_*` tables** in information_schema, matching artifact DDL exactly.
4. Carried forward from artifact-scan run: admin `/ezydefence/blacklist` + `/whitelist` → 200; interceptor classes on both lanes.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`ezydefence 0.1.6` has high-risk migration and privacy surfaces: migrations rebuild/drop primary keys and indexes on high-volume traffic tables without rollback scripts, and region rules depend on an outbound download of APNIC delegation data (`ftp.apnic.net`) with no artifact-visible integrity/signature mechanism. Traffic logs accumulate IP×URI personal data with no visible retention worker. Most importantly, actual traffic denial/enforcement is still not runtime-proven; treat region/IP blocking as unverified until a positive/negative enforcement probe passes. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#7-ezydefence).


[Back to the plugin index](README.md)
