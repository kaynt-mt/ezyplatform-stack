# logs-monitor

Operational log visibility — admin-side log file browsing, tailing, searching, plus **Slack log forwarding**. Has a socket lane (live console streaming).

- **Marketplace version on core 1.6.1:** `0.0.5` · **Verified:** 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction from runtime route registrations.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Log file inventory | ✅ routes | `GET /log-files` — enumerate log files; `PUT /settings/log-files` — configure which files are tracked |
| Log content access | ✅ routes | `GET /log-files/content` + `GET /log-files/content/search` — read and search within files |
| Log streaming queries | ✅ routes | `GET /logs/tail` (live tail semantics) + `GET /logs/before` (scroll-back pagination) + `GET /logs/search` — a complete log-browser query model: tail/search/history |
| **Slack forwarding** | ✅ routes | `PUT /settings/slack-logs` + `POST /slack-logs/test` — logs can forward to Slack webhooks, with a test-send endpoint to verify configuration |
| Live console (socket lane) | 🫙 | socket-plugin lane exists (`AdminConsoleController` + `/console` page in artifact scan); live streaming unverified — socket lane not started in dev compose |
| Admin UI | ✅ artifact | `/console`, `/settings`, `/log-folder` admin pages |

## Complete endpoint inventory — 9 admin API routes

All under `/logs-monitor/api/v1/`:

| Method+Path | Purpose |
|---|---|
| `GET /log-files` | list tracked log files |
| `GET /log-files/content` | read file content |
| `GET /log-files/content/search` | search within file content |
| `GET /logs/tail` | most-recent entries (tail semantics) |
| `GET /logs/before` | paginate backwards through history |
| `GET /logs/search` | cross-log search |
| `PUT /settings/log-files` | configure tracked files |
| `PUT /settings/slack-logs` | configure Slack forwarding |
| `POST /slack-logs/test` | verify Slack webhook with a test message |

## Entity model

**No own tables** — operational plugin reading filesystem logs; configuration in `ezy_settings`.

## Integration surfaces + composable behaviors

- **Admin APIs:** the inventory above — an external observability stack could pull logs through these authenticated APIs instead of shipping agents, or the Slack forwarding pushes alerts out.
- Complements [data-backup](data-backup.md) (data protection) and [ezysupport](ezysupport.md) (host control) in the ops triangle.
- Slack-logs test endpoint makes webhook misconfiguration detectable in setup, not at 3AM.

## Known gaps

- Socket-lane live console unverified (no socket in dev compose).
- Slack forwarding granularity (which log levels/categories forward) — settings content unextracted ❓.
- Log rotation awareness — whether the file tracking survives rotation unverified ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 9 admin API routes (listed in full above).
2. Zero own tables in schema census.
3. Artifact scan: admin UI pages `/console`, `/settings`, `/log-folder`; controllers `AdminApiLogFilesController`, `AdminApiLogsController`.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

The 0.0.5 artifact confirms the existing runtime findings and clarifies lane coverage: the Slack-compatible Logback appender is installed not only in admin but also through the web/socket modules, so socket-lane WARN/ERROR content can egress to the configured webhook. A scheduled log-file deletion worker exists, making retention misconfiguration irreversible. Exact retention defaults, flood/rate limiting, and deletion behavior remain unverified. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#3-logs-monitor).


[Back to the plugin index](README.md)

## Runtime query verification — 2026-12-07

The log browser is not merely an inventory endpoint:

- `GET /log-files` listed 9 real admin/web/socket log files with live sizes and modification timestamps.
- `GET /logs/tail?targetType=ADMIN&maxLines=5` and `targetType=WEB` returned JSON line envelopes with line numbers; `targetType` is mandatory. Missing it causes `500 NullPointerException` instead of validation, while an invalid value correctly returns `400 {"targetType":"invalid"}`.
- `GET /logs/search?targetType=ADMIN&keyword=ERROR` returned JSON lines, but live self-logging means the query request itself may appear in results.
- `GET /log-files/content?targetType=ADMIN&fileName=admin-server.log` returned real interceptor/exception log content.

Scroll-back pagination and Slack forwarding were verified in a dedicated pass:

- `GET /logs/before` requires exact parameter name `beforeLineNumber`; guessed `lineNumber` or `lastLineNumber` return empty results without an error. With the correct parameter it walks backward one physical line at a time (even when `maxLines=5`) and returns monotonically decreasing line numbers. Pagination works but is inefficient for deep history and `maxLines` semantics are misleading in practice.
- Slack forwarding is configurable rather than hard-coded to Slack. The test hook was pointed at a local mock webhook; `POST /slack-logs/test` returned `204` and the mock received two Slack-shaped JSON posts. Warn-only and warn+stack forwarding both work. The emitted text still uses the unconfigured `http://localhost:8080` origin, so alert usefulness depends on site/base-url configuration; production Slack remains credential-dependent.
