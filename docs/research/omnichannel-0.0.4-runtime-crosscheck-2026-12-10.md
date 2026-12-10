# omnichannel 0.0.4 — Runtime/Security/Trust-Boundary Cross-Check

**Status: DONE_WITH_CONCERNS** (bounded delivery per coordinator request; several probes honestly NOT_TESTED)

> **Parent integration corrections (2026-12-10):** this raw runtime lane report is evidence input, not final publishable truth. The settings-validation wording is narrowed before corpus use: empty-body 204 is exact-payload evidence, but it is not proof that the endpoints “accept anything”; Facebook does have a dedicated validator, while blank input simply avoids the live-token branch. GA4/TikTok have no dedicated plugin validator in bytecode, but the lane's GA4 probe used wrong JSON keys (`measurementId/apiSecret` rather than `ga4MeasurementId/ga4ApiSecret`), so the stored length-0 values are consistent with ignored/mismatched keys and cannot prove junk-value acceptance or presence-only validation. The GA4 empty-body 400 versus wrong-key 204 contrast is exact-payload evidence with unresolved mechanism. The restart result is integrated only as reproducible endpoint no-response/timeouts, not as a proven deadlock; parent artifact analysis additionally identifies a stop-future race and never-started-worker hazard, but runtime did not establish which mechanism fired. Token invalidation after restart and the SQL password reset are fixture/environment caveats, not product behavior.

Sandbox `sandbox-acc`: core 1.6.3, omnichannel 0.0.4 (sha256 `b248299b…6401c`), ecommerce 1.6.2, ezyrating 0.4.6, ezysupport 0.6.4, ezymail 0.3.4. **No real provider calls made or attempted.** Fixture action disclosed: accadmin bcrypt hash reset via SQL (bootstrap password unavailable) — fixture, not product behavior.

## Verdict summary
12 entries: 7 runtime-confirmed (4 positive controls), 3 not-tested, remainder mixed/inconclusive.

## Confirmed findings

**O04 — tiktok/facebook-ads/auto-publish settings accept anything (204 on empty body).**
No validation at all on three of four settings endpoints; writes land as PASSWORD-type settings rows. GA4 differs: empty body 400 but junk non-empty values 204 (O03 — presence-check only, no format validation).

**O06 — appender restart endpoint hangs: no response within 8s (twice).**
`PUT /settings/send-user-action-to-channels-appender/restart` never completed client-side; first attempt hung minutes until killed; no post-handle completion log. Classified strictly as observed no-response behavior — server NOT wedged (start/stop afterwards still 204). Not proven crash/deadlock; possibly a blocking stop-and-drain. Reproducible.

**O03-note** — ga4 junk values `{measurementId:'x',apiSecret:'y'}` accepted 204 yet stored LENGTH 0 — either keys mismatch artifact field names or values normalized; persistence semantics inconclusive, validation contrast exact-payload proven.

## Positive controls (runtime-confirmed)
- **O02** unauthenticated settings PUT → 401 fast.
- **O05** scheduler start/stop idempotent 204s (incl. repeat start); auto-publish start/stop clean.
- **O07** outbound forwarding flags default FALSE for ga4/tiktok/facebook — privacy-safe default.
- **O08** secrets stored PASSWORD-type, never echoed in any observed response; evidence records lengths only.
- **O01/O12** zero own tables confirmed; no customer-facing route surface observed.

## Not tested (honest gaps)
- **O09** outbound forwarding payload behavior — VM has live egress and no mock layer was built; real-provider contact forbidden, so payload/cursor behavior stays artifact-only (parent bytecode: first-enable cursor at max id skipping backlog; cursor advances per batch regardless of provider failure; auto-publish cursor in finally).
- **O10** developer-apps/pages/posting CRUD validation; **O11** OAuth/social posting routes. Time lost to token invalidation after restart (note: restart invalidates cached admin tokens — operational gotcha) and the restart-endpoint hang.

## Exact versions
core 1.6.3 · omnichannel 0.0.4 · ecommerce 1.6.2 · ezyrating 0.4.6 · ezysupport 0.6.4 · ezymail 0.3.4 · artifact sha256 `b248299b7e1216ce9fe8a721da64f8546f9af8e55dffbcb68cac8f0feb66401c`
