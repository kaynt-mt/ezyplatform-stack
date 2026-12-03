# Observability and operations runbook

> **Track B — evidence / mechanism / gap** *(mixed — primary B)*. Primarily verified mechanism/trap truth: how the observability machinery itself actually works (the real `/management/*` surface, the catch-all trap). It doubles as the Track A operations runbook for monitoring — the "what to watch" operational table lives in [maintenance-playbook §8](maintenance-playbook.md). See the [docs index](README.md#the-two-research-tracks).

How to actually monitor a running EzyPlatform instance — what exists, what does not, and how to
compensate. Every finding here was **execution-verified against a live instance (2026-12-01)**,
not read from documentation. Read this together with
[maintenance-playbook.md](maintenance-playbook.md) §8 (the silent-failure detection table) — that
section covers *what to watch*; this one covers *how the observability machinery itself works and
where its traps are*.

---

## 1. Health check: `/management/health-check` — the unauthenticated liveness endpoint

**A real health endpoint exists.** The platform ships a management module
(`ezyhttp-server-management-1.6.7.jar`) that registers a `/management/*` route tree on **both** the
admin and web lanes. The liveness probe:

```
GET /management/health-check      → 204 No Content, application/json, NO authentication required
```
verified live on both lanes (admin :19090, web :18080). It is a genuine registered route, not the
catch-all — a non-existent sibling path (`/management/health-check-nonexistent`) returns the HTML
SPA 200 instead. **Use this for load-balancer / uptime liveness checks.**

**The trap that hides it:** the *conventional* paths do not exist. `/health`, `/healthz`, `/status`,
`/api/v1/health`, `/metrics`, `/actuator/health` all return the HTML SPA shell with HTTP 200. If you
probe a guessed/conventional path, you get a false-positive 200. The real endpoint is exactly
`/management/health-check` — not `/management/health`, not `/api/v1/management/health`.

**The 200-catch-all still bites naive probes.** The admin lane is a 200-HTML catch-all for unmatched
paths (including non-existent `/api/v1/*`): a garbage path `/xyzabc123` returns 200 with the SPA
(~131 KB), byte-length drifting only with path length. **A standard `curl -f` probe on a made-up
path returns success even when nothing useful is served.** Always probe the exact registered routes.

**Nuance:** endpoints that ARE real registered routes behave correctly (e.g. `/api/v1/admins/me` →
`401 {"token":"invalid"}` anonymous, proper JSON). The catch-all only swallows unmatched paths.

**Recommended probes (verified):**
- **Liveness (unauthenticated):** `GET /management/health-check` → expect `204`. Down =
  connection-refused/timeout/non-204.
- **Deep health (authenticated):** `GET /api/v1/platform/version` → JSON
  `{"currentVersion":"1.6.1","javaVersion":"11"}` with a bearer token.
- Configure monitors to check the **exact path and expected status**, never a guessed health path.

---

## 2. Metrics: the `/management/*` surface exists — token-gated JSON, plus pull-based app data

**A metrics surface exists** — the same `/management/*` tree. These return real live JSON (verified,
token-gated: `401 {"token":"invalid"}` anonymous, `200` JSON with an admin bearer token):

```
GET /management/start-time          → 1796037772882                          (epoch millis)
GET /management/live-time           → 49188                                  (ms uptime)
GET /management/cpu-usage           → {"systemCpuLoad":0.019,"processCpuLoad":0.002,"processGcActivity":...}
GET /management/memory-usage        → {"maxMemory":4162846720,"freeMemory":...,"usedMemory":...}
GET /management/disk-space          → {"freeSpace":...,"totalSpace":1081101176832,"usableSpace":...}
GET /management/thread-count        → {"threadCount":78,"daemonThreadCount":9}
GET /management/active-threads      → {"totalThreadsCpuTime":...,"threads":[...]}
GET /management/total-request       → 4491
GET /management/request-per-second  → 14
GET /management/apis                → [full route inventory JSON — every registered uri/method/auth flag]
GET /management/features            → {feature → routes map}
```

There is **no Prometheus-format `/metrics` and no actuator** — but `/metrics`/`/api/v1/metrics`/
`/api/v1/statistics`/`/api/v1/dashboard` returning the HTML catch-all does NOT mean metrics are
absent; they are just at `/management/*` instead of the conventional paths. If you scrape
Prometheus, write a small exporter that polls the `/management/*` JSON endpoints.

What you CAN measure, combining management metrics + app-level signals (all verified):

| Signal | How | Notes |
|---|---|---|
| **JVM/system metrics** | `/management/cpu-usage`, `/memory-usage`, `/disk-space`, `/thread-count`, `/request-per-second` (bearer) | real-time JSON, both lanes |
| **Route inventory** | `/management/apis`, `/management/features` (bearer) | the definitive list of what is registered |
| **Appender fleet state** | `GET /api/v1/settings/data-appenders?size=300` (bearer) | 176 appenders; check `started` per appender — your main "is automation alive" surface |
| **Appender heartbeat** | `SELECT setting_value, updated_at FROM ezy_settings WHERE setting_name='<appender>_appender_page_token'` — sample twice ~75s apart; a live appender's embedded `updatedAt`/`updated_at` advances **when it has work to do** | verified live; a **frozen** timestamp on a busy appender = stuck. **Caveat:** an idle appender with no pending input does NOT advance — on a quiet instance a frozen token is normal, not stuck. Alarm only when a started business appender stays frozen across multiple intervals *while input data exists for it to process* |
| **Logs** | remote via logs-monitor API — see §3 | the real remote-observability win |
| **DB size** | SQL: `SELECT SUM(data_length+index_length) FROM information_schema.tables WHERE table_schema='ezyplatform'` — and disk capacity via `/management/disk-space` | disk IS exposed via management API |
| **Record counts** | `ezy_data_record_counts` table (per-entity row counts) | crude growth proxy |

**Operational consequence:** the platform is **pull-based, not push** — metrics are queryable but
nothing pushes them anywhere, and there is no built-in alerting. But you are NOT blind: a working
metrics + health + log surface exists. Build polling/alerting on these surfaces (or export to an
external system). Container-level health (`docker ... Up (healthy)`) only proves the process is up.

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

**Caveats (verification-pass refinements 2026-12-01):**
- Auth detail: the logs-monitor endpoints sit behind admin-lane auth but are reachable with any valid
  admin bearer token — including a token for a low-privilege admin. Treat log access as sensitive:
  logs can contain request details, so scope which admin roles should hold a token that reaches them.
- It sits behind the same admin lane/auth — treat access like any other admin capability.
- Verified live response shapes: `/management/start-time` returns epoch-millis as a bare number,
  `/management/live-time` returns uptime-ms as a bare number, `/management/request-per-second` a bare
  number, and `/management/apis` returns the full route inventory as a large JSON array (~1.2 MB).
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

## 5. Capacity monitoring — disk via management API, DB-size via SQL

Disk capacity IS exposed: `GET /management/disk-space` (bearer) returns
`{"freeSpace":...,"totalSpace":1081101176832,"usableSpace":...}` live. DB-specific size is SQL-only:
```sql
SELECT ROUND(SUM(data_length+index_length)/1024/1024,2) AS mb
FROM information_schema.tables WHERE table_schema='ezyplatform';
```
And per-table for the growers (log/history/token tables accumulate — see your data-governance
runbook). There is no built-in retention/pruning warning — you must watch growth yourself.

---

## Summary — is this production-observable?

| Area | Reality | Mitigation |
|---|---|---|
| Health/liveness | **real** — `/management/health-check` (204, unauthenticated) | probe that exact path; the 200-catch-all lies on guessed paths |
| Metrics | **real** — `/management/*` JSON (cpu/mem/disk/threads/rps/apis) token-gated | poll it; no Prometheus format, write an exporter if needed |
| Logs | real, remote via logs-monitor API | use it (now documented); beware noise + false-positive slack test |
| Alerting | **none built-in** | build polling or ship logs to an alerting system |
| Silent failures | several, all off-by-default/audit-invisible | maintenance-playbook §8 + this doc's §4 |
| Capacity | disk via `/management/disk-space`; DB-size SQL-only | periodic polling; no warnings built in |

**Bottom line:** a production operator is **inadequately documented but not blind**. The platform
ships a real observability surface — an unauthenticated liveness endpoint (`/management/health-check`),
live JVM/system metrics (`/management/cpu-usage`, `/memory-usage`, `/disk-space`, `/thread-count`,
`/request-per-second`), a full route inventory (`/management/apis`), and remote log access (logs-monitor)
— it is just **undiscoverable** because none of it sits at the conventional paths an operator guesses,
and none of it is in the ops runbooks. The genuine gaps are: it is pull-based with **no push/alerting**,
several silent-failure modes are off-by-default or audit-invisible, and the 200-catch-all punishes
anyone who probes a guessed path. Budget for building your own polling/alerting on the surfaces
documented here.

> **Provenance note:** an earlier revision of this doc claimed "no health endpoint / no metrics
> surface." That was wrong — those paths were guessed (`/management/health`, `/metrics`) rather than
> the real `/management/health-check` + `/management/*` metrics names. Corrected after adversarial
> red-team verification against live bytecode + probes. Lesson: never conclude "absent" from
> guessed-path probes; enumerate the real route inventory first (`/management/apis`).
