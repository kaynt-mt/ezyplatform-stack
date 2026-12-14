# Ezydefence deep dive — 2026-12-11

Status: DONE_WITH_CONCERNS. Evidence is exact artifact inspection plus disposable-sandbox runtime probes. **No independent lane evidence exists**: independent child sessions could not be created because quota remained exhausted; decisive claims were parent-checked against exact bytecode, marketplace/runtime jar hashes, HTTP responses, database rows, settings and cleanup state.

Cross-check artifacts: [parent artifact report](ezydefence-parent-artifact-crosscheck-2026-12-11.md) / [artifact matrix](ezydefence-parent-artifact-matrix-2026-12-11.json) and [runtime report](ezydefence-0.1.6-runtime-crosscheck-2026-12-11.md) / [runtime matrix](ezydefence-0.1.6-runtime-matrix-2026-12-11.json).

## Exact artifact and inventory

- Download: `https://ezyplatform.com/api/v1/released-projects/ezydefence/0.1.6/download?platformVersion=1.6.3`.
- 0.1.6 zip sha256 `48009174e81b2b72aafff6a45151765fefcc9a9769afbae771edbe34e8619573`, size 343791; 0.1.5 zip sha256 `e67a4ba59ca06cb12f761b1fdbb124a051eea110d7115d0e8b887b95919b0da7`, size 344028.
- Runtime/deployed jar hashes match artifact: admin plugin `16757bfaa9298249290d92841833c0aa91f898eeb811fd1f76961f2fa0d899fd` / 88 classes; web plugin `e0c25c5fba23a9bc25181dd51b2e7b2ed412272970b30e5663ca63dadd70894d` / 24; SDK `5615f05ac095b1d76ae7702ceeec82506ef140b5d18777959bbb5220c8e2f0fe` / 116, byte-identical across lanes.
- Exactly 27 admin API method+URI routes; zero web management routes. Runtime schema is exactly 7 plugin-owned tables.
- Release 0.1.5→0.1.6 is narrow: metadata/dependency versions plus admin-ip template hardening; no class bytes changed. It does **not** harden blacklist/whitelist/monitored-service/request-dashboard rendering or enforcement logic.
- Ezyarticle is an implicit hard dependency for region-script machinery even though module metadata declares no dependency.

## Operational verdict

Ezydefence 0.1.6 is useful as a **coarse, exact-IP emergency brake and admin-IP gate**, but it is not yet a trustworthy comprehensive DDoS/WAF layer. Its strongest proven controls are exact blacklist entries, URI-scoped exact-IP ACLs, low-rate temporary bans, and admin exact-IP restrictions with a bypass token. Its weakest points are client-IP trust, privacy/security telemetry XSS, fail-open regional enforcement, weak fixed-window/per-instance/non-atomic rate limiting, no CIDR policy semantics, request-write amplification, monitored-service SSRF/restart hazards, and risky migrations.

Do not rely on documented/proxy or region behavior without positive controls in the exact deployment. In particular, custom `trustedProxies` cannot protect the XFF path in this runtime because core Jetty rewrites `remoteAddr` from the leftmost XFF before ezydefence runs.

## Decisive findings — runtime-confirmed chains

1. **Exact blacklist enforcement works on the web lane.** A fake TEST-NET IP row produced bare HTTP 406 for the matching XFF client, a neighboring IP stayed 200, deletion restored access after sync, and expired automatic rate blocks became usable again. Admin lane was not blacklist-enforced.
2. **Blacklist/whitelist/admin-IP policies are exact strings, not networks; CIDR-shaped rows do not act as networks.** `203.0.113.0/24` was accepted but did not block member `203.0.113.55`; only the literal string `203.0.113.0/24` was blocked. `not-an-ip` was accepted as a blacklist row. Admin-IP and whitelist entries are likewise exact strings.
3. **Rate enforcement works but is weakly shaped.** With max=2/sec and duration=3000ms, five fast requests returned `200 200 406 406 406`; after expiry/sync the IP returned 200. Artifact proves the underlying primitive is a fixed one-second window, local to one process, defaulting to 1000 requests/second/IP — not a sliding-window or distributed limiter. Its counter increment is a non-atomic volatile read-modify-write, so concurrent Jetty workers can lose increments; the runtime probe was sequential and did not test that race.
4. **URI whitelist enforcement works, but editing is broken in a common path.** A configured URI allowed only the exact fake IP and 406ed others; deletion restored access. Creating an entry with IP A then editing it to A+B returned 500 `javax.persistence.PersistenceException` and did not apply B.
5. **Admin-IP lockout is real and exact.** Once one row existed, normal admin requests without the allowed resolved IP became bare 406 even before authentication; using the allowed XFF returned 200. Artifact adds that backend service errors are fail-open, so this is not a high-assurance gate during database failure.
6. **Defence-token bypass works but custody is weak.** Correct token in query or cookie bypassed the admin-IP block. Correct query issuance produced a one-year `HttpOnly` cookie at `/` without Secure/SameSite attributes in the observed response. Artifact adds plaintext settings storage, no validation, token rendered in admin UI, and browser-history/query-string leakage after save.
7. **Forwarding headers are honored in the default sandbox proxy shape.** XFF and X-Real-IP controlled the resolved client IP. Artifact resolver logic is right-to-left in isolation, but the runtime chain probes are confounded by Jetty leftmost rewrite and cannot prove that plugin chain logic end-to-end. This makes proxy header sanitization operationally decisive.
8. **Custom `trustedProxies` cannot protect the XFF path.** Saving only `192.0.2.55/32`/`192.0.2.56/32` did not stop spoofed TEST-NET XFF, even after full service restart and with exact deployed jars. The root cause is now exact: core Jetty bootstrap unconditionally registers `ForwardedRequestCustomizer`, and Jetty rewrites `request.remoteAddr` from the leftmost XFF before ezydefence runs. The plugin therefore evaluates trust against an already-spoofed remote address; even direct/no-proxy mode reads the rewritten value for XFF-bearing requests. A focused control proved the asymmetry: with the same nonmatching custom CIDR, X-Real-IP was ignored correctly and tracked as `172.18.0.1`, while XFF was tracked as the spoofed public IP.
9. **Security telemetry is an unvalidated stored-XSS carrier.** An XFF value `<img src=x onerror=alert(1)>` was stored byte-for-byte and returned raw by the admin API. Artifact proves request dashboards insert IP/URI values into HTML/template literals unescaped. Browser execution was not separately rehearsed, but the input-to-sink chain is direct. Release 0.1.6 fixed only the separate admin-ip server-rendered template.
10. **Client-controlled administrative values have broader DOM-XSS sinks.** Blacklist IP, whitelist URI, monitored-service name/URL/notes and request telemetry are concatenated into client-side HTML/template literals without encoding in the 0.1.6 templates. Inputs are often length-checked but not type/HTML constrained.
11. **Region enforcement is fail-open and script-backed.** Unsupported `zz` was accepted and traffic stayed open. A published fixture region script was hot-discovered without restart; after selecting its region, the first outside-range request passed while ranges loaded, later outside-range traffic 406ed, in-range traffic passed, and private `10.77.0.9` passed even though outside the fixture CIDR.
12. **Custom region scripts are trusted server-side JavaScript.** Artifact proves published ezyarticle post content executes through core `JavascriptService`/Rhino at region-fetch time. Runtime proves the mechanism end-to-end with a benign object-returning fixture. Treat region-script authoring as code execution capability; dangerous reachability was intentionally not tested.
13. **Monitored services are privileged SSRF/probing configuration.** Loopback and private fixture URLs were accepted. A dead endpoint became DOWN; a local 404 endpoint became UP despite `condition: status == 200`, confirming `ok_condition` is ignored and HTTP 200–499 is UP.
14. **Monitored-service restart is a real operational hang.** First stop returned 204, but immediate restart emitted only pre-handle logs and no HTTP response within about 12 seconds; the persisted flag remained false. Artifact explains the unbounded future/race. Do not use restart as a routine control; prefer controlled stop/start with positive verification. Artifact-only scale/validation concerns: caller-controlled `status` is persisted without enum validation until the next check, and batches over 100 rows reuse a mutated future `nextCheckingTime` as the cursor upper bound, so exact multi-page duplicate/skip behavior is untested.
15. **Settings validation is unusually good but representation is misleading.** Sparse `{}` and invalid proxy CIDRs were rejected with 400. However a fresh settings GET displays `maxRequestPerSecondPerIp:0` and `blockingDuration:0` while effective web defaults are 1000/60000; selected region displays null while effective default is `*`.
16. **Request telemetry is high-cost privacy data.** Accepted non-management requests enqueue one item; one worker performs three separate read-modify-write transactions per item. Queue cap is 10000, overflow drops observations, and no traffic-row retention/pruning/anonymization exists. Rows are aggregates, not per-request logs, but exact IP/domain/URI pairs remain sensitive and high-cardinality.
17. **Fresh migrations converge noisily, and pre-domain upgrades are unproven/potentially high risk.** Runtime logs show missing-table scheduler errors during activation and fragment-level migration failures around a `requested_ips.uri` column absent from all inspectable 0.1.1–0.1.6 create DDL; the runner continued and fresh schema converged while recording scripts as run. Artifact shows nontransactional drops/rebuilds of primary keys and wide indexes on high-volume tables with no rollback. Because 0.1.0 is unavailable, whether a real legacy schema justified those statements is unknown.

## Corrected corpus claims

- Corrected: enforcement is no longer merely artifact-inferred. Exact blacklist, rate, URI-whitelist, admin-IP, region-script and expiry positive/negative controls are runtime-proven.
- Corrected: ezydefence is not dependency-free in practice. Region scripts hard-reference ezyarticle posts/managers/entities even though module metadata declares no dependency.
- Corrected: whitelist is not a global allowlist. It is a URI-scoped exact-IP ACL: unconfigured URIs remain open; configured URIs become restricted.
- Corrected: blacklist does not support CIDR/range semantics even though CIDR-shaped strings pass validation.
- Corrected: the earlier “reverse-proxy-aware anti-spoofing design” verdict is false for XFF in the actual HTTP runtime. The plugin resolver design is sound in isolation, but unconditional Jetty forwarded-header rewriting defeats it before invocation.
- Corrected: monitored-service `ok_condition` is dead configuration in 0.1.6; HTTP 404 counts as UP.
- Corrected: 0.1.6 is not a broad XSS/security hardening release; it fixes only the admin-ip list template while multiple client-side sinks remain.
- Refined: default posture is mixed. Empty admin-IP table means no restriction; unsupported/absent region data fail open; admin-IP service errors fail open; missing tables can make some web whitelist paths error rather than safely allow.

## Migration, backup and upgrade boundaries

- Fresh runtime converges to 7 tables. Backup must include all policy tables plus traffic aggregates and the relevant `ezy_settings` rows.
- Region scripts live outside plugin-owned tables in ezyarticle posts. Backup/restore and deletion must include those posts or they can silently reactivate when the plugin is reinstalled.
- No down migrations exist. `alter_to_add_domain_name.sql` assumes legacy `ezydefence_requested_ips.uri` shape not present in inspectable 0.1.1–0.1.6 create DDL, drops/rebuilds indexes/primary keys, and performs broad ALTERs on potentially large traffic tables. Rehearse any older-schema upgrade on a backup before production.
- Expired blacklist rows remain as historical rows; there is no artifact-visible DB pruning. Traffic tables likewise have no traffic-row retention job; the only cleanup scheduler is in-memory stale-frame/automatic-block cleanup.
- During activation, web schedulers can query missing tables before migrations finish, producing noisy errors. This is operationally ugly and temporarily uncertain, though fresh install converged.

## Deployment guidance

1. Put a correctly configured edge proxy in front and verify with positive/negative XFF controls. Do not assume the plugin's `trustedProxies` setting protects XFF; the stock Jetty connector rewrites the remote address first.
2. Treat admin-IP restriction as a useful exact-IP emergency control, not sole protection. Prefer network ACL/VPN/zero-trust access for admin.
3. If using defence tokens, rotate them like credentials, use long random values, avoid sharing query URLs, and understand they are plaintext settings plus long-lived cookies.
4. Do not rely on region blocking as a compliance boundary. It is asynchronous, fail-open while data is absent, private/local bypassing, script-extensible and APNIC-only for built-in VN data.
5. Monitor database growth and asynchronous queue lag before enabling on busy sites. Consider external rate limiting/WAF for real DDoS protection.
6. Do not use monitored-service restart as a health control. Validate service URLs separately and treat the feature as privileged SSRF/probing until upstream adds scheme/host validation and honors conditions.

## Residual open questions

Registered in [../open-questions.md](../open-questions.md): real older-schema upgrade behavior, queue/write amplification under load, browser execution of stored dashboard XSS, APNIC/failure integrity semantics, multi-instance enforcement coherence, and Rhino reachability ceiling.

## Cleanup verification

Fixture policy rows, settings, monitored services, region script/post, fake/XSS IP telemetry and `/def-*` aggregates were removed. The local fixture HTTP server was stopped. Post-cleanup counts for fixture-owned rows/settings/posts were zero. Service restarts during analysis cleared the hung monitored-service restart request thread context. No real secret or external target was used.
