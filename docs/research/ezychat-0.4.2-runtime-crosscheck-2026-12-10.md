# Ezychat 0.4.2 runtime cross-check — 2026-12-10

Status: DONE_WITH_CONCERNS. Sandbox runtime only; no production-like external webhook receiver, Firebase/APNs/email provider, real MLS client, or multi-instance deployment was used.

## Runtime matrix

| Probe | Result |
|---|---|
| Socket valid access token | `USER#12`, `socketUserType=USER` |
| Socket wrong/missing token | command `21`, `invalid token` |
| Stock compose/script socket startup | ezychat `ClassNotFoundException`; no app controllers loaded |
| Manual full socket classpath | ezychat socket plugin/app loaded; server started successfully |
| Plaintext socket message on MLS channel | `[400, encryptedMessage]`; no row |
| Malformed encrypted envelope on MLS channel | `[400, encryptedMessage]`; no row |
| Nonmember socket message on private channel | `[404, channelNotFound]`; no row |
| Arbitrary opaque encrypted envelope from member | accepted and persisted as ENCRYPTED |
| HTTP plaintext message on MLS channel | `403 {"channel":"encrypted"}`; no row |
| `e2eeRegisterIdentity` changed key without replace | `409 identityExists` |
| Same with `replace:true` | success; prior device became `REVOKED` |
| `e2eeGetDevices` by nonmember user C | returned member/device/identity metadata for user 12 |
| `e2eeGetChannelGroup` by same nonmember | `404 channelNotFound` |
| Webhook wrong token | 404 |
| Webhook activated correct token | message persisted |
| Webhook inactive token | rejected |
| Protected media/E2EE file anonymous/nonmember/member matrix | membership enforced; physical member removal revoked access |
| Same notification device token registered by another user | existing row rekeyed to the later user |
| Notification-service secret list/database exposure | secret omitted from list and encrypted-shaped at rest |
| Sparse `PUT /ezychat/api/v1/settings` `{}` | 204; 34 rows materialized, 12 false / 9 zero / 11 blank |
| Anonymous `/ezylogin/api/v1/users/contains` | exact true/false for username/email/phone existence |

## Positive controls worth preserving

- Socket bearer-token authentication is strict when ezychat is actually loaded.
- Channel membership checks are applied before socket message send, channel-group reads, HTTP message reads/posts, media access and E2EE file access.
- Plaintext fallback paths reject MLS channels.
- Webhook tokens are random and hashed; no plaintext token is stored.
- Identity replacement is explicit and revokes prior devices.
- Unread notifications suppress previews for encrypted channels/messages.
- Notification-service secrets are encrypted at rest.
- Stock browser rendering escapes raw message HTML before Markdown parsing.

## Operational evidence

The socket process was manually started inside the disposable container because the compose service does not manage it. The first stock-script start produced a running socket process without ezychat controllers. A manual classpath containing socket module jars/resources was required for the successful probe lane. This distinction is deployment evidence, not a cryptographic or product bypass.

## Cleanup status

Sparse settings rows created by the destructive-settings probe were removed immediately. Cleanup completed after evidence capture: fixture users/channels/messages/webhook/device/notification/E2EE rows, uploaded fixture media, socket-token enablement settings, and the manually started socket process were removed. Verification counts for fixture channels/messages/webhooks/devices/E2EE devices/users/media/settings were all zero.
