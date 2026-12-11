# logs-monitor

Privileged operational log access — **not** a low-risk monitoring convenience. Runtime-corrected verdict: any authenticated admin role can browse live logs, see/configure the Slack webhook, trigger outbound log posts, and configure destructive retention. The socket module is only a Slack-appender lane; it does **not** expose a live socket console API.

- **Marketplace version on core 1.6.3:** `0.0.5` · **Verified:** 2026-12-11 in a disposable sandbox, then fully removed/restored.
- **Method:** artifact diff 0.0.1–0.0.5 + controlled runtime positive/negative controls; parent-only because independent lanes could not be created (`out_of_quota`).
- **Deep evidence:** [logs-monitor deep-dive](../research/logs-monitor-deep-dive-2026-12-11.md) · [artifact matrix](../research/logs-monitor-parent-artifact-matrix-2026-12-11.json) · [runtime matrix](../research/logs-monitor-0.0.5-runtime-matrix-2026-12-11.json).

---

## Corrected feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Log file inventory | ✅ runtime | seller-only admin could list real admin/web/socket rotated/current files |
| Paged file-content read | ✅ runtime | byte-window response includes `offset`, `nextOffset`, `fileSize`, `hasMore` |
| Tail/search/history | ✅ runtime | correct parameter is `limit`; correct scrollback parameter is `beforeLineNumber` |
| Slack-compatible forwarding | ⚠️ runtime high-risk | arbitrary webhook accepted; test caused loopback server to receive two WARN posts |
| Retention configuration | ⚠️ runtime high-risk | seller-only admin wrote retention count; scheduler deletion itself intentionally not destructive-tested |
| Live socket console streaming | ❌ corrected | socket `allowRequest=false`; runtime inventory showed `commands:null` |
| Least-privilege logs role | ❌ corrected | API/view controllers are only `@Authenticated`; seller role was enough |
| Output encoding / XSS control | ✅ artifact positive | console/folder rendering escapes log/file strings through `ezyadmin.escapeHtml` |

## Exact endpoint inventory — 9 admin API routes

All under `/logs-monitor/api/v1/`:

| Method+Path | Corrected boundary |
|---|---|
| `GET /log-files` | list target-prefixed log files under EzyPlatform `logs/` |
| `GET /log-files/content` | read byte window; traversal blocked but invalid input returns 500 |
| `GET /log-files/content/search` | search within one file |
| `GET /logs/tail` | tail with `targetType` and exact `limit` |
| `GET /logs/before` | paginate backwards with exact `beforeLineNumber` and `limit` |
| `GET /logs/search` | search matching lines |
| `PUT /settings/log-files` | configure destructive retention count |
| `PUT /settings/slack-logs` | configure arbitrary webhook URL/log level/stack length |
| `POST /slack-logs/test` | trigger WARN test delivery; 204 is acceptance, not immediate synchronous delivery |

Direct views: `/logs-monitor/console`, `/logs-monitor/log-folder`, `/logs-monitor/settings`.

## Entity/state model

No plugin-owned tables and no migration scripts. State is shared `ezy_settings` plus live log files. Relevant settings keys are `logs_monitor_slack_web_hook_url`, `logs_monitor_slack_min_log_level`, `logs_monitor_slack_max_stack_trace_length`, `logs_monitor_number_of_log_files_retained`.

## Operational cautions

1. Treat every admin who can authenticate to this plugin as trusted with **log contents + outbound egress + retention deletion configuration**.
2. The Slack webhook URL is echoed unmasked in settings HTML; treat it as secret-like.
3. `slackWebhookUrl` has no scheme/host validation. Runtime proved arbitrary loopback webhook delivery; production egress must be controlled at network/proxy policy.
4. First delivery after changing settings can be delayed by the five-second settings cache; do not infer success/failure from one immediate empty mock read.
5. Plain and encoded traversal are blocked, but validation failures surface as 500 rather than clean 400/404.
6. Tail/before scan from file start and content-keyword inventory scans candidate files; large logs are operator-sensitive.
7. Retention is destructive and runs on a scheduler (after one minute, then every 1,440 minutes). Reducing retention is an irreversible filesystem change.
8. Correct API usage uses `limit`; passing only `maxLines` silently degrades scrollback to one line because missing primitive `limit` clamps from zero to one.

## Release delta correction

0.0.5 restores relative zip paths after 0.0.2–0.0.4 leading-slash packaging and optimizes backward search to 64 KiB blocks. It does **not** fix authorization, webhook validation, masking, or retention privilege separation.

## Integration surfaces

- External observability can pull logs over HTTP, but should use a tightly controlled operator integration account.
- The socket lane contributes log forwarding only; do not design around websocket streaming.
- Slack forwarding is generic HTTP POST shaped like Slack JSON, not restricted to Slack.
- Database backup preserves settings but not log files; removed/deleted logs require separate filesystem backup.

[Back to the plugin index](README.md)
