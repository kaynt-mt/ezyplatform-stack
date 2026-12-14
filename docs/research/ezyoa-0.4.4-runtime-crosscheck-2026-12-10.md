# EzyOA 0.4.4 runtime cross-check — 2026-12-10

Status: DONE_WITH_CONCERNS. Parent-only runtime evidence; **no independent lane evidence exists** because quota blocked child-session creation. All provider tokens and identifiers were fake sandbox fixtures. No real provider account received traffic.

## Runtime matrix

| Probe | Result | Evidence |
|---|---|---|
| Module metadata | PASS | admin and web both exactly `0.4.4` |
| Anonymous admin API | PASS-POSITIVE | `/ezyoa/api/v1/oa-services` without token -> 401 |
| Invalid handling service / missing name / duplicate code / malformed template JSON / bad settings | PASS-POSITIVE | each rejected with 400 in validation matrix |
| Bogus service status | FAIL | `BOGUS` persisted verbatim |
| Telegram forged webhook, blank webhook secret | FAIL | inbound channel/message/raw-payload rows created; outbound fake-provider response 404 did not erase stored evidence |
| Telegram wrong secret | PASS-POSITIVE | `400 {"X-Telegram-Bot-Api-Secret-Token":"invalid"}` and no additional row |
| Follow-up inbound webhook after first OA row | FAIL | `400 {"request":"invalid"}`; no second row; server log shows enum `SocketUserType.ezyoa_oa_users` deserialization failure in scenario metadata path |
| JavaScript notification condition | FAIL | expression reaching `java.lang.System.getProperty('java.version')` accepted/stored |
| Link nonexistent user id | FAIL | user id `999999` accepted and persisted |
| Link nonexistent OA user | FAIL | silent 204 |
| Notification template nonexistent internal id | FAIL | id `999999` accepted/row created |
| Stored active service name | FAIL | `x<img src=x onerror=alert(1)>` accepted and returned verbatim by API |
| Cleanup | PASS-WITH-CAVEAT | fixture OA service/users plus ezychat channels/members/messages/resources/statuses and metadata removed; global pre-probe settings backup absent, so absolute restoration cannot be proven |

Runtime evidence file: `ezyoa-0.4.4-runtime-matrix-2026-12-10.json`.
