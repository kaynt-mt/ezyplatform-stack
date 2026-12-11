# Logs-monitor parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent artifact lane exists because child-session creation failed with `out_of_quota`. Machine-readable matrix: [logs-monitor-parent-artifact-matrix-2026-12-11.json](logs-monitor-parent-artifact-matrix-2026-12-11.json).

## Exact artifact

`Logs Monitor 0.0.5` is a free DevOps package with admin/web/socket modules for Java 8/core 1.6.3. Zip sha256 `08f31777b1fb07e3465022762d32c63ac9efefd0929d40a2443eae364653b296`, 65,091 bytes, 37 entries. The unique class union across lanes is 25. Jar hashes:

- admin plugin `0396ffeec192dd0e98c6200ca384f65265f05208fb7729dc4aed62c5ab936e6b`
- sdk `1925eddbd61ef3345b60f1000fd0687cec3889b7f45031580a5866c04bec095a` (same bytes copied into all three lanes)
- web plugin `ee53bf13ce55b130ccc408f7098f44bef4499d7613440b0457ba1f14bd311362`
- socket plugin `6cf621ad0644ab048c7bb621cec3120d2c3fc2b87898fc7e979335234d240c91`

## Release archaeology

- 0.0.1 was settings/test-Slack only: 31 entries, 16 unique classes, no log-browser controllers/views.
- 0.0.2/0.0.3 regressed packaging: every zip entry begins with `/`; extraction tools strip or reject depending on implementation. 0.0.3 added the module `IndexController` but not fine-grained API authorization.
- 0.0.4 added the real log browser: file inventory/content/search, tail/before/search APIs, console/folder/settings pages, response/service/manager classes. It still used leading-slash zip entries.
- 0.0.5 restored relative zip paths and kept the same 25-class inventory. The only bytecode diff found is `AdminLogFileService.search` changing backward byte-at-a-time reads into 64 KiB block reads. **0.0.5 is not an authorization or webhook-validation security fix.**

## Route and lane census

Exactly 9 admin API routes:

- `GET /logs-monitor/api/v1/log-files`
- `GET /logs-monitor/api/v1/log-files/content`
- `GET /logs-monitor/api/v1/log-files/content/search`
- `GET /logs-monitor/api/v1/logs/search`
- `GET /logs-monitor/api/v1/logs/before`
- `GET /logs-monitor/api/v1/logs/tail`
- `PUT /logs-monitor/api/v1/settings/log-files`
- `PUT /logs-monitor/api/v1/settings/slack-logs`
- `POST /logs-monitor/api/v1/slack-logs/test`

Three direct admin views: `/logs-monitor/console`, `/logs-monitor/log-folder`, `/logs-monitor/settings`.

The web module has no controllers. It only registers the Slack logback appender. The socket module likewise has no controllers; `PluginEntry.allowRequest=false`, so it is **not** a live socket console streaming API. It only registers the same Slack appender in socket.

## Authorization correction

Only the module index controller carries `@EzyFeature("logs-monitor")`. Every API controller and the direct settings/console/folder controllers are merely `@Authenticated`. Runtime confirms this means a seller-only admin can use the full surface. There is no built-in least-privilege split between viewing logs, changing webhook egress, and configuring deletion retention.

## Filesystem boundary

Reads are rooted at `logs/` under EzyPlatform home. File names must be nonblank, contain no slash/backslash, canonicalize under `logs/`, begin with an allowed `TargetType` prefix such as `admin-`, `web-`, or `socket-`, and exist as files. Traversal is therefore deliberately blocked. Limits are clamped: content bytes 1..262,144; line operations 1..2,000. Performance remains operator-sensitive: tail/before scan from the start of file, and content-keyword inventory scans every candidate file. 0.0.5 only improves backward search IO.

## Slack/appender boundary

The same Slack appender is registered in admin, web and socket lanes. It polls settings every five seconds, accepts only WARN/ERROR thresholds, formats the log plus truncated throwable into Slack-shaped JSON `{text: ...}`, posts it to the configured URL, and swallows all send exceptions. Webhook URL validation is absent. The settings UI reads the raw webhook back into HTML, so the URL is a visible bearer-like integration secret rather than a masked secret.

## Retention/migration boundary

There are no plugin-owned tables or migration scripts. State is generic `ezy_settings` plus live files in `logs/`. A scheduler starts after one minute and then runs every 1,440 minutes, grouping matching log files by target prefix and deleting everything beyond the configured retained count per target. Retention changes are therefore destructive filesystem operations, not passive display preferences.
