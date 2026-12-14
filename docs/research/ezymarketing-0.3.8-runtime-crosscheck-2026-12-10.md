# ezymarketing 0.3.8 — Runtime/Security/Trust-Boundary Cross-Check


> **Parent integration corrections (2026-12-10):** this raw runtime lane report is evidence input, not final publishable truth. The M07 claim that no script-execution machinery exists is **retracted by the lane's own correction round**: `java_script_worflow_handler` exists and delegates to core JavaScript execution, while participant scripts are a separate JPQL/SQL-query boundary. M01 “no cross-plugin DDL” is narrowed: runtime confirmed exactly 19 ezymarketing-owned tables, but artifact SQL still contains cross-plugin `ALTER TABLE` statements against ezyrating/ecommerce/core metadata; the lane did not disprove those migrations. M03 conversion ingestion is positive evidence for exact tested payloads, but does not eliminate tracking-code attribution fraud or concurrent replay risk. M05 “validation strict” was based partly on wrong JSON keys; the correction round shows exact keys and proves bogus statuses plus `javascript:` URLs are accepted. The restart result is integrated only as observed no-response within 8 seconds, not as a proven universal deadlock.
**Status: DONE_WITH_CONCERNS**

Sandbox `sandbox-acc`: core 1.6.3, ezymarketing 0.3.8 (sha256 `512fd843…3a64` — matches coordinator value exactly), ecommerce 1.6.2, ezymail 0.3.4. No external mail/provider calls.

## Verdict summary
11 entries: 6 runtime-confirmed (3 positive-control sets), 1 artifact-negative correction, 3 not-tested/partial.

## High severity

**M04 — Campaign create accepts arbitrary vocabularies and silently discards invalid numerics.**
`POST /campaigns/add` with `type=BOGUS_TYPE`/`status=BOGUS_STATUS` → 200, values persisted verbatim into `ezymarketing_campaigns` (SQL-verified). Negative start/end times → 200 but stored NULL — silently discarded, not rejected. Empty body → 500 PersistenceException instead of 400 validation error.

**M06 — Workflow executor restart hangs (intermittent, cross-plugin hazard class).**
`PUT /settings/marketing-workflow-executor/restart` → no response within 8s while start/stop complete cleanly (204). Same control-plane hazard class as omnichannel's restart. However the follow-up-workflow-executor restart completed 204 — the hang is state/timing-dependent, not universal. Settings rows confirm restart re-enables the executor (follow-up flag true after sequence).

## Positive controls (runtime-confirmed)
- **M03** conversion ingestion is genuinely solid: vocabulary-validated types (PURCHASE rejected — actual types are SIGN_UP/LEAD/...), replay returns the same createdId with no duplicate rows, eventKeys embed userId giving correct cross-user isolation, @Authenticated enforced.
- **M05** short-url create validates required fields; unknown short URIs 404 cleanly; redirect creation requires admin auth.
- **M02** admin anonymous → 401.
- **M01** exact 19-table schema, no cross-plugin DDL.

## Correction of corpus expectation
**M07 — no script-execution machinery exists in 0.3.8.** Zero ScriptEngine/nashorn/rhino/groovy references in any jar; no java_script workflow handler or fetch_participants_script implementation observable. The script-boundary hazard appears absent in this version.

## Medium/low
- Conversion ingestion anonymous → bare 500 rather than 401 (error mapping, enforcement still effective).

## Not tested
M08 workflow state machine edges; M09 unsubscribe/suppression enforcement; M10 ad serving/click tracking; short-url redirect-follow with stored external URL. Budget consumed by validation/executor matrices.

## Exact versions
core 1.6.3 · ezymarketing 0.3.8 · ecommerce 1.6.2 · ezymail 0.3.4 · ezysupport 0.6.4 · ezyarticle 1.5.9 · artifact sha256 `512fd843695959b2c70d487b7f1d9fdee1c3c3f7c79467c199ba5ef786da3a64`
