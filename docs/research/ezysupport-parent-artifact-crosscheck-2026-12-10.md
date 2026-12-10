# Ezysupport parent artifact cross-check — 2026-12-10

Status: **PARENT-ONLY / DONE_WITH_CONCERNS**. Independent artifact lanes failed `out_of_quota`; this is not independent verification.

## Scope

Compared official `ezysupport-0.6.3.zip` and `ezysupport-0.6.4.zip` byte-for-byte, including plugin jars, SDK jars, resources and SQL.

## Decisive checks

| Check | Verdict |
|---|---|
| Hashes/sizes | Confirmed exactly as recorded in the deep dive |
| Release breadth | Narrow security maintenance; only `DomainSettingMetaService` behavior, two admin classes and one template changed |
| Web behavioral diff | None beyond Maven metadata |
| Route count | 93 admin API + 42 admin view + 11 web API + 12 web view = 158 annotations |
| Certbot construction | Domain concatenated into `bash -lc` command without validation/escaping |
| Nginx paths | Raw `Paths.get(nginxDir, "sites-enabled", domain)` for read/write/delete |
| Domain deletion event | `ezysupport_domain_setting_deleted` calls nginx delete using stored domain name |
| Password metadata | PASSWORD mask/blank/nonblank branches; getters decrypt |
| Re-encryptor | Pages rows by 100 and re-encrypts nonblank PASSWORD ciphertext |
| Social validation | Required/duplicate only; no URL/enum validation |
| Contact validation | Length/script/iframe/balance checks only; no event-handler sanitizer |
| Captcha | Optional protected API mapping; blank/missing service fails open |
| Settings PUT | Ten independent reactive writes; replacement semantics |
| App secret fetch | Password revalidation then local stored-secret retrieval, not platform outbound fetch |
| SQL | Own-table-only; noisy duplicate/missing index operations, no destructive ezysupport table drop |

## Artifact-only cautions

Write/delete traversal reach, systemd unit effects, timezone host mutation, template active-content reach, social public rendering and contact outbound delivery were not all runtime-executed. Runtime rows in the main report override or narrow these artifact-only inferences where available.
