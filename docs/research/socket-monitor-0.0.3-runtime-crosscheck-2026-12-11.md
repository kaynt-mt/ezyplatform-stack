# Socket-monitor 0.0.3 runtime cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent runtime lane exists because child-session creation failed with `out_of_quota`. Machine-readable matrix: [socket-monitor-0.0.3-runtime-matrix-2026-12-11.json](socket-monitor-0.0.3-runtime-matrix-2026-12-11.json).

## Positive controls

- Real `adminAccessToken` plus intentionally wrong username/password still logged into zone `admin` as the token owner (`socketUserType ADMIN`); empty password behaved the same.
- Bad token, missing token, default `admin/admin` without token, and admin token in the user-token field all failed with `invalid token`.
- `PLUGIN_INFO socket-monitor` returned plugin id `8`; `PLUGIN_REQUEST` id `8` then executed commands.
- `socket_management` fixture admin executed `liveTime`, `zoneList`, `concurrentSessions`, `concurrentUsers`, `settings`, and `activeThreads` successfully.
- Super-admin positive control executed the full 12-command census; all commands returned data except broken `networkTraffic`.

## Negative and boundary controls

- Seller-role-only fixture admin could login and discover `socket-monitor`, but every monitored command returned `err [403, forbidden]`. Thus the authorization interceptor works, while plugin metadata visibility is not itself hidden.
- `socket_management` fixture had no feature rows in `ezy_role_features`, yet commands labelled both `management` (`concurrentSessions`, `concurrentUsers`) and `devops` (`settings`, `zoneList`, `activeThreads`) succeeded. Effective authorization is therefore the coarse accepted-role gate, not fine-grained feature labels.
- The same valid admin token also authenticated in zone `chat` as an ADMIN identity. Admin-token authentication is not zone-local even though socket-monitor handlers are only loaded in zone `admin`.
- Unknown command `noSuch` produced no response frame before timeout rather than a structured unknown-command error.
- `networkTraffic` returned `{}`, confirming artifact inference that missing getters break output.
- `trafficDetails` exposed typo key `wesocket` and aggregate packet/session/user counters.

## Sensitive-output inventory

- `zoneList`/`serverCommands` exposed cross-zone app/plugin command inventory, including chat/E2EE/chatBot/MCP-shaped commands and lucky-wheel `spin` in this sandbox.
- `settings` exposed raw TCP `3005`, websocket `2208`, UDP `2611`, all five sandbox zones, threadpool sizes, session limits/rate limits and administrator username `admin`; `password` and `accessToken` fields were masked as `*******`.
- `activeThreads` exposed thread names/ids/CPU-time totals useful for fingerprinting/reconnaissance.

## Persistence and cleanup

First socket startup created core role-name row `socket_management`/`Socket Management` priority `127`. After probes, fixture admins, fixture access tokens and fixture role assignments were deleted; socket was stopped/disabled; runtime socket info marker was removed; admin returned `302` login redirect and web returned `200`. The plugin-created `socket_management` role-name row intentionally remains because it is persistent platform state created by the artifact, not fixture data.
