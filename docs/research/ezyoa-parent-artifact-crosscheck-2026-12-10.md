# EzyOA parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY. Independent artifact/runtime lanes could not be created because session creation returned `out_of_quota`; **no independent lane evidence exists**. Parent checked decisive claims directly in CFR output, SQL resources, bytecode-shaped repositories, live database state, API responses, and server logs.

## Artifact matrix

| Claim | Verdict | Exact evidence |
|---|---|---|
| 0.4.4 zip identity | CONFIRM | sha256 `e5ed1a37e263454e11c1954b0336f8e15177cc919848297d955eb806f5e2feaf`; 43 files |
| 0.4.3→0.4.4 delta | CONFIRM | class names/counts identical; admin/web bytes unchanged; only SDK `EzyOAModelToModelConverter` and `OAUserMessageService` differ |
| Five runtime tables / zero FKs | CONFIRM | live `information_schema`: 5 tables, 43 total columns, 0 foreign keys |
| Migration count | CONFIRM | 8 ezyoa script-history rows; scripts are legacy-upgrade oriented and not idempotent |
| Admin/web routes | CONFIRM | 26 admin API + 10 explicit admin view handlers; 3 anonymous web routes |
| Follow-up enum crash mechanism | CONFIRM | query returns raw ezychat senderType into `SocketUserType`; inbound uses `ezyoa_oa_users` |
| Telegram blank-secret trust boundary | CONFIRM | verification compares header only when secret is nonblank; default SUCCESS otherwise |
| Zalo signature mechanism | CONFIRM | HMAC-shaped SHA256 string over app id + raw message + timestamp + secret; blank secret returns TEST |
| Payment event contract | CONFIRM | exact event `ecommerce_payment_confirmation_notification`, LETTER template `payment_confirmation` |
| Phone-based ZNS recipient | CONFIRM | default notification sender extracts `user.phone`; no consent/suppression layer |
| Stored DOM-XSS sink | CONFIRM | cloned-service rows concatenated unescaped and inserted with `.html()` |
| Secret UI masking | CONFIRM-POSITIVE | details converter emits `************` rather than decrypted provider secrets |
| Transactionality | CONFIRM-HAZARD | channel creation is transactional; message save composes several stores without a method-level transaction boundary |
| Case-insensitive lookup old claim | REFUTED-AS-UNSAFE | exact clone storage and exact settings lookup contradict the broad claim; runtime mixed-case behavior unresolved |
