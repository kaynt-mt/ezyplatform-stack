# Observability and operations runbook

How to actually monitor a running EzyPlatform instance — what exists, what does not, and how to
compensate. Every finding here was **execution-verified against a live instance (2026-12-01)**,
not read from documentation. Read this together with
[maintenance-playbook.md](maintenance-playbook.md) §8 (the silent-failure detection table) — that
section covers *what to watch*; this one covers *how the observability machinery itself works and
where its traps are*.

---

## 1. The most important fact: there is no health endpoint, and the 200-catch-all lies to you

**There is no machine-readable health/liveness/readiness endpoint anywhere** on the admin or web
lane. Every conventional health path returns the HTML SPA shell with HTTP 200:

```
GET /health /healthz /status /api/v1/health /metrics /actuator/health   → all 200 text/html (the SPA, ~131 KB on admin)
GET /xyzabc123 (a garbage path)                                       → 200 text/html, byte-length near-identical
```

**The admin lane is a 200-HTML catch-all for unmatched paths** — including non-existent `/api/v1/*`
paths. Verified byte-level: the response is the admin SPA template with the requested path injected;
byte-length drifts only with the path length. **A standard `curl -f`-style uptime probe therefore
returns success even when the application is serving nothing useful** — your monitor is blind
exactly when it matters.

**Nuance:** endpoints that ARE real registered API routes behave correctly (e.g.
`/api/v1/admins/me` → `401 {"token":"invalid"}` anonymous, proper JSON). The catch-all only swallows
paths that match no registered route. This is why you cannot simply probe a made-up health path.

**What to use instead (verified):**
- A **content-aware** probe, not a status-code probe. The most reliable machine-readable liveness
  signal is `GET /api/v1/platform/version` — it returns JSON
  `{"currentVersion":"1.6.1","latestVersion":"1.6.1","javaVersion":"11"}` **but requires a bearer
  token** (401 anonymous). Treat "returns JSON with `currentVersion`" as healthy; treat "returns
  HTML or 401" as a probe-config problem, and treat connection-refused/timeout as down.
- For an unauthenticated liveness hint, `GET /login` returns the login HTML page (200) — but that
  only proves the web tier renders, nothing about app health.
- Configure your load balancer/monitor to check **response content** (JSON shape), never just the
  status code.

---

## 2. No metrics surface — plan for pull-based + external monitoring

There is **no Prometheus `/metrics`, no actuator, no JVM/heap/thread/CPU endpoint**. Verified: all
probed metrics-ish paths (`/metrics`, `/api/v1/metrics`, `/api/v1/statistics`, `/api/v1/dashboard`,
`/api/v1/server-resources`, `/api/v1/runtime`, `/api/v1/jvm`) return the HTML catch-all.

What you CAN measure (all verified):

| Signal | How | Notes |
|---|---|---|
| **Appender fleet state** | `GET /api/v1/settings/data-appenders?size=300` (bearer) | 176 appenders; check `started` per appender. This is your main "is automation alive" surface |
| **Appender heartbeat** | `SELECT setting_value, updated_at FROM ezy_settings WHERE setting_name='<appender>_appender_page_token'` — sample twice ~75s apart; a live appender's embedded `updatedAt`/`updated_at` **advances roughly every 60-75s** | verified live; a **frozen** timestamp = stuck processor |
| **Logs** | remote via logs-monitor API — see §3 | the one real remote-observability win |
| **DB size/capacity** | SQL only: `SELECT SUM(data_length+index_length) FROM information_schema.tables WHERE table_schema='ezyplatform'` | ~34 MB on a fresh sandbox; no admin surface exposes disk/DB growth |
| **Record counts** | `ezy_data_record_counts` table (per-entity row counts, fed by the `data_record_counts` appender) | crude growth proxy |

**Operational consequence:** monitoring is **pull-based and manual**. Nothing pushes. There is no
built-in alerting. If you need proactive alerting, you must build the polling yourself against the
surfaces above (or ship logs somewhere that can alert). Container-level health (`docker ... Up
(healthy)`) exists but only proves the process is up, not that the app works.

---

## 3. Logs: the logs-monitor plugin is the real win — but it is undiscoverable

Log files live in the container at `/app/ezyplatform/logs/`
(`admin-server.log`, `admin-console.log`, `web-server.log`, `web-console.log`, `socket-server.log`,
`cli-history.txt`) with **daily rotation** (`*.log.YYYY-MM-DD`). They contain per-request lines
(uri/method/status), startup banners, and full exception stack traces.

**The key fact the ops docs bury:** the **logs-monitor plugin** exposes remote log access over the
admin API — you do not need `docker exec`:

```
GET /logs-monitor/api/v1/log-files                                  → JSON list of log files + sizes/mtimes
GET /logs-monitor/api/v1/logs/tail?targetType=ADMIN&limit=3         → JSON {"lines":[...]} — live tail
GET /logs-monitor/api/v1/logs/search?targetType=ADMIN&keyword=ERROR → JSON array of matching lines
GET /logs-monitor/api/v1/log-files/content?fileName=web-server.log&offset=0&limit=2000 → paginated file content
```
(all require the admin bearer token; `targetType` ∈ ADMIN/WEB/SOCKET)

This works and returns real live log lines. **But it is not referenced in the operational runbooks**
— an operator reading only the maintenance/troubleshooting docs would use `docker compose logs` and
never know remote access exists. That is fixed here: use the logs-monitor API as your primary
remote-logs surface.

**Caveats:**
- It sits behind the same admin lane/auth — treat access like any other admin capability.
- Noise: expect periodic unauthenticated probes hitting `/` to appear as
  `AdminInvalidAccessTokenException` lines — filter this when building log-based alerts.
- Slack forwarding exists (`PUT /logs-monitor/api/v1/slack-logs` config + `/slack-logs/test`) but
  the test endpoint returns `204` even with **zero** slack config — it does NOT validate configuration,
  so do not trust a 204 as proof alerting works. Verify with a real webhook.

---

## 4. The silent-failure modes you must actively watch

These are the ways the instance degrades **without any error surfacing** — the real reason
observability matters here. (Details + detection commands in maintenance-playbook.md §8; this is
the operational summary.)

1. **Business-critical appenders are OFF by default** and nothing warns you. Subscription renewals,
   marketing executors, mail recipient updates, conversion events — if never started, the feature
   silently does nothing. Check `/api/v1/settings/data-appenders` after every install/upgrade and
   start what your features need. Note the two **workflow executors are NOT in this list** — they
   are a separate control plane (see ezymarketing.md).
2. **Mail can silently die.** Compounding traps: the default delivery service may be the `SANDBOX`
   blackhole (SENT ≠ delivered); the case-sensitivity defect (lowercase `sandbox` → service-not-found);
   the two mail appenders (`gmail_api_access_token_refresh`, `update_mail_recipient`) are off by
   default. Verify mail by checking `ezymail_mails.status` for real sends — never trust a workflow
   step log's "send mail successfully".
3. **A frozen appender heartbeat = stuck processor** (§2). A stuck renewal or mail appender is a
   silent revenue/communication failure.
4. **The test-mail endpoint is audit-invisible**: a successful test send (204) does **not** write a
   row to `ezymail_mails` and leaves no application-log trace beyond the access line — so you cannot
   confirm a test from the mail log. Test with a real templated send instead.
5. **Webhook silent failure** (payment providers): see maintenance-playbook §8 webhook row.

---

## 5. Capacity monitoring — SQL-only

No admin surface exposes disk or DB growth. Monitor with SQL against the runtime DB:
```sql
SELECT ROUND(SUM(data_length+index_length)/1024/1024,2) AS mb
FROM information_schema.tables WHERE table_schema='ezyplatform';
```
And per-table for the growers (see the lifecycle notes in your data-governance runbook — log/history/
token tables accumulate). There is no built-in retention/pruning warning — you must watch growth
yourself.

---

## Summary — is this production-observable?

| Area | Reality | Mitigation |
|---|---|---|
| Health/liveness | **none** + 200-catch-all poisons naive probes | content-aware probe on `/api/v1/platform/version` |
| Metrics | **none** | pull-based: appenders census + heartbeat SQL + external monitoring |
| Logs | real, remote via logs-monitor API | use it (now documented); beware noise + false-positive slack test |
| Alerting | **none built-in** | build polling or ship logs to an alerting system |
| Silent failures | several, all off-by-default/audit-invisible | maintenance-playbook §8 + this doc's §4 |
| Capacity | SQL-only | periodic SQL; no warnings built in |

**Bottom line:** out of the box, a production operator is blind exactly where it matters — nothing
tells you when the system silently stops working. The observability that DOES exist is real but
pull-based, manual, and partly undiscoverable. Budget for building your own polling/alerting layer
on the surfaces documented here, or ship logs/metrics to an external system.
