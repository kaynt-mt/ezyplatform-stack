# Logs-monitor deep dive — 2026-12-11

Status: **DONE_WITH_CONCERNS — parent-only**. Independent artifact/runtime lanes could not be created because child-session creation failed `out_of_quota`; decisive claims below come from exact artifacts plus parent runtime controls in a disposable sandbox. Parent inputs: [artifact report](logs-monitor-parent-artifact-crosscheck-2026-12-11.md) / [artifact matrix](logs-monitor-parent-artifact-matrix-2026-12-11.json), [runtime report](logs-monitor-0.0.5-runtime-crosscheck-2026-12-11.md) / [runtime matrix](logs-monitor-0.0.5-runtime-matrix-2026-12-11.json).

## Executive correction

**logs-monitor 0.0.5 is not merely an observability convenience and it is not least-privilege.** Runtime proves a seller-only admin can read live log contents, see the Slack webhook URL, configure an arbitrary outbound webhook, trigger test/log egress, and configure destructive log-file retention. The socket lane is not a live console streaming API: it exists to install the Slack appender and exposes no request commands.

Exact 0.0.5 zip sha256: `08f31777b1fb07e3465022762d32c63ac9efefd0929d40a2443eae364653b296`; 37 entries / 65,091 bytes / 25 unique classes across admin/sdk/web/socket. The admin plugin sha256 is `0396ffeec192dd0e98c6200ca384f65265f05208fb7729dc4aed62c5ab936e6b`.

## 1. Main security findings

| Severity | Finding | Verification |
|---|---|---|
| High | **Authorization is merely authentication.** Only the module `IndexController` carries `@EzyFeature("logs-monitor")`; all 9 API routes and 3 direct views are `@Authenticated`. A seller-only fixture admin read real logs and wrote settings. | artifact + runtime |
| High | **Low-privilege arbitrary outbound egress / SSRF-shaped primitive.** Seller configured a loopback webhook, invoked test, and the server later posted Slack-shaped JSON twice. The webhook URL itself has no scheme/host validation. | artifact + runtime |
| High | **Low-privilege destructive retention control.** Seller wrote `logs_monitor_number_of_log_files_retained`; scheduler then deletes old log files per target every 1,440 minutes after a one-minute initial delay. Destructive deletion itself was not tested. | artifact + non-destructive runtime |
| High | **Sensitive log disclosure.** Logs include request URIs, IPs, exceptions and operational metadata; seller-only admin could read them. | runtime |
| Medium | **Webhook URL is unmasked.** Seller-readable settings HTML echoed the exact configured URL; treat it as a bearer-like integration secret. | runtime + template |
| Medium | **Delivery is delayed/cache-dependent.** First immediate test after write produced no mock POST; later repeat did. `204` is acceptance, not synchronous delivery proof. | runtime |
| Medium | **Error mapping leaks operational noise and hides validation.** Traversal/missing file are blocked but return 500 `IllegalArgumentException`; missing `targetType` gives 500 `NullPointerException`; omitted primitive `limit` silently clamps to one line. | runtime |
| Medium | **Admin/web/socket lanes all post logs.** The appender is registered in all three modules, so failures in public web or socket lanes can egress too. Cross-lane delivery beyond admin was not runtime-proven. | artifact |
| Positive control | **Traversal really is blocked.** Plain and encoded `../settings/platform.properties` produced no file content. | runtime |
| Positive control | **Anonymous access is denied.** Anonymous tail returned `401 {"token":"invalid"}`. | runtime |
| Positive control | **Console/folder output encoding exists.** Log lines/file names pass through `ezyadmin.escapeHtml`; no stored-XSS exploit is claimed. | artifact |

## 2. Release delta

- 0.0.1: Slack settings/test only; 31 entries; 16 unique classes.
- 0.0.2: every zip entry path starts with `/`, a packaging regression.
- 0.0.3: still leading-slash packaging; adds module index feature metadata but not fine-grained API authorization.
- 0.0.4: adds full file/log browsing and console/folder pages; 36 entries, all still leading slash.
- 0.0.5: relative zip paths restored; same 25-class inventory; sole bytecode delta found is 64 KiB block reading in backward log search. **0.0.5 is not an authorization or webhook-validation security fix.**

## 3. Exact API and lane boundaries

Exactly 9 admin API routes, mounted under `/logs-monitor/api/v1`:

```text
GET  /log-files
GET  /log-files/content
GET  /log-files/content/search
GET  /logs/search
GET  /logs/before
GET  /logs/tail
PUT  /settings/log-files
PUT  /settings/slack-logs
POST /slack-logs/test
```

Three direct admin views: `/logs-monitor/console`, `/logs-monitor/log-folder`, `/logs-monitor/settings`.

Correct query parameter is `limit`, not `maxLines`. Correct pagination parameter is `beforeLineNumber`. Runtime proved `beforeLineNumber + limit=5` returns five preceding lines; omitting `limit` degrades silently to one.

The web module has no HTTP controllers. The socket plugin's `PluginEntry.allowRequest=false`; runtime socket-monitor inventory showed `logs-monitor` with `commands:null`. There is no socket live-console request API in this artifact.

## 4. Filesystem controls and performance

`AdminLogFileManager` requires a nonblank name without slash/backslash, canonicalizes it under `logs/`, requires a target-prefix match and requires a real file. The positive controls work. But validation failures become 500s and reads are operator-sensitive: tail/before scan from the start of file; content-keyword inventory scans all candidate files. Content limit is clamped 1..262,144 bytes and line-query limit 1..2,000.

## 5. Slack egress details

The appender formats `nodeFullName + " - " + payload` and posts Slack-compatible JSON to the configured URL. It supports WARN/ERROR thresholds, truncates stack traces, and swallows all delivery exceptions. The admin test endpoint deliberately emits a WARN and a WARN with nested exception. This makes the integration useful, but it also means a low-privilege admin can both choose the destination and cause log-shaped outbound requests on demand.

The settings cache polls every five seconds. Runtime observed delayed activation rather than immediate delivery; do not use first empty mock response as a failure signal.

## 6. Schema/migration/backup

No plugin-owned tables or migration scripts. State consists of generic `ezy_settings` rows plus live files under `logs/`:

- `logs_monitor_slack_web_hook_url`
- `logs_monitor_slack_min_log_level`
- `logs_monitor_slack_max_stack_trace_length`
- `logs_monitor_number_of_log_files_retained`

Backup consequence: database backups capture monitor configuration but not the log files themselves. Deleting plugin state is easy, but deleting rows does not unload an already-running appender/classloader; runtime state changes require process restart or package removal/restart. Rollback of deleted log files is impossible from this plugin.

## 7. Integration boundaries

- With **sites/socket-monitor**, logs-monitor is not socket-exposed; Sites proxying into socket does not gain log browsing commands from it.
- With **admin core**, the decisive boundary is core `@Authenticated` semantics and coarse role assignment, not a plugin-specific capability model.
- With **external observability**, the HTTP APIs can be used as a read-only pull source, but this should be restricted to a dedicated high-trust operator account because authorization cannot be narrowed by feature.
- With **Slack**, the webhook is server-side egress and a secret-like endpoint. A mock loopback target proved the mechanism without external egress.

## 8. Deployment guidance

1. Treat logs-monitor as privileged operator tooling despite its free/DevOps positioning.
2. Grant admin access only to accounts trusted with log content, outbound webhook configuration and deletion-retention control.
3. Prefer reverse-proxy blocking of `/logs-monitor/api/v1/settings/*` and `/logs-monitor/api/v1/slack-logs/test` if only read-only browsing is intended; verify with negative controls.
4. Store webhook URLs as secrets externally; expect them to be visible in admin settings HTML.
5. Monitor retention values and treat reduction as an irreversible filesystem-deletion change.
6. Validate log-file growth because tail/before scan files from the beginning.
7. Do not infer socket streaming from the presence of the socket module.

## 9. What was not proven

- Actual deletion of files by the retention scheduler (intentionally not destructive-tested).
- Web/socket lane Slack delivery end-to-end (artifact establishes registration; runtime only admin delivery proved).
- Whether 0.0.2–0.0.4 leading-slash zips install or fail under the official package installer on all extraction implementations.
- Exact upstream intended authorization model; only behavior and annotations are evidenced.
