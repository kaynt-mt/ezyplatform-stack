# Logs-monitor 0.0.5 runtime cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent runtime lane exists because child-session creation failed with `out_of_quota`. Machine-readable matrix: [logs-monitor-0.0.5-runtime-matrix-2026-12-11.json](logs-monitor-0.0.5-runtime-matrix-2026-12-11.json).

## Positive controls

- Super-admin inventory returned real current/rotated admin/web/socket log files with live sizes and timestamps.
- Tail with exact `limit` returned JSON lines and line numbers; the query request itself appears in results because admin request logging is live.
- File content returned an exact byte window plus `offset`, `nextOffset`, `fileSize`, `hasMore`.
- Scrollback with correct `beforeLineNumber` and `limit=5` returned five preceding physical lines.
- A seller-only fixture admin could list files, tail logs, read file content, open settings/console pages, write settings and invoke the Slack test endpoint. This is the decisive authorization failure.
- The same seller fixture configured a loopback mock webhook, invoked test, and the mock later received two Slack-shaped JSON POSTs: one plain WARN and one WARN with a nested `RuntimeException` stack trace.
- The seller fixture could write `numberOfLogFilesRetained=30`, proving destructive retention configuration is also not least-privilege.
- Socket startup loaded `logs-monitor` in the admin zone, but socket-monitor inventory showed `commands:null` for it.

## Negative and boundary controls

- Anonymous API access returned `401 {"token":"invalid"}`.
- `../settings/platform.properties` and encoded `..%2Fsettings%2Fplatform.properties` returned 500 `IllegalArgumentException` with no file content: traversal is blocked, but error mapping is poor.
- Missing file names likewise produce 500 `IllegalArgumentException` rather than clean 400/404.
- `targetType=BOGUS` returns 400 `{"targetType":"invalid"}`; omitting `targetType` crashes as 500 `NullPointerException`.
- Correct scrollback parameter is `limit`. If a caller passes the old guessed `maxLines` and omits `limit`, primitive `limit` becomes zero and clamps to one line; it does not error.
- `slackMinLogLevel=INFO` is rejected; zero/omitted `slackMaxStackTraceLength` is rejected. `slackWebhookUrl` itself has no scheme/host validation.
- Seller-readable settings HTML contained the exact webhook URL; it is not masked.
- The first immediate test after writing the webhook produced no mock POST; a later repeat did. Delivery depends on cached settings refresh and is asynchronous/delayed even though the test endpoint returns 204.

## XSS/output-encoding control

The console/folder JavaScript escapes log/file content through `ezyadmin.escapeHtml` before HTML insertion, then reinserts only `<mark>` wrappers for highlighting. No stored-XSS exploit is claimed from this pass.

## Cleanup

The fixture admin, tokens and role assignments were deleted. All `logs_monitor%` settings rows were deleted. The manually installed plugin directories were removed, original activation files restored, the container restarted to drop classloaders/appenders, socket stopped/disabled and its runtime info marker removed. Final state: zero fixture admins, zero logs-monitor settings rows, zero plugin directories, zero activation entries, zero socket processes; admin `200`, web `200`.
