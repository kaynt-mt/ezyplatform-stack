# ezymail 0.3.4 runtime cross-check — erratum/correction delta

**Date:** 2026-12-10  
**Scope:** wording/classification correction only. No broad runtime probes were rerun; the only new check was static artifact inspection of already-available jars/classes.

## Parent QA points

1. **Confirmed — template status vocabulary.** `ContentTemplateStatus` in the deployed core artifact contains only `DRAFT` and `COMPLETED`. Therefore the runtime evidence proves that **non-vocabulary** persisted statuses (`INACTIVATED`, `BOGUS_STATUS`) still send. It does **not** prove that a valid inactivated lifecycle is ignored. Valid `DRAFT` lifecycle enforcement remains **not-tested**.
2. **Confirmed — flexible `mailTo` input.** `AdminSendMailRequest.mailTo` carries `@JsonDeserialize(using=ListStringDeserializer)`. Plain/comma-string `mailTo` acceptance is intentional flexible input handling, not automatically a defect. The validation matrix now classifies it as a positive flexible-input control. The narrower remaining defect is bogus `contentType` acceptance. Empty `mailTo` with `sendToAllUsers=true` is not counted as a defect because recipients are resolved dynamically in all-users mode.
3. **Confirmed — sandbox provider empty object.** Sandbox provider `PUT {}` → 204 is now **inconclusive**, not a validation defect, because no sandbox-provider required-field contract was established.
4. **Confirmed — entity-id interpretation.** Numeric participant entity ids are metadata-only in this path and do not resolve recipients. Because they are carried inside a raw collection, the numeric valid-user probe is **not** evidence of direct numeric-to-`Long` coercion success/failure and must not be presented as a coercion workaround.

## Matrix/report delta

- `template-inactive-bogus-send` was renamed/reworded as `template-nonvocabulary-status-send`.
- Added `template-draft-lifecycle` as **not-tested**.
- Split `validation-type-leniency`: added positive `validation-mailto-flexible-input`; narrowed the defect entry to bogus `contentType` acceptance.
- Added inconclusive `sandbox-provider-empty-object`.
- Updated entity-id notes to disclaim coercion evidence.
- Matrix counts changed from **42 positive / 27 defect / 6 inconclusive / 7 not-tested across 82 entries** to **43 positive / 27 defect / 7 inconclusive / 8 not-tested across 85 entries**. The defect count is unchanged because the existing validation defect entry was narrowed rather than removed; flexible input and sandbox-empty-object classifications are represented by separate entries.

Evidence note: `evidence/artifact/mailto-template-status-artifact-check.txt` contains the static enum/deserializer inspection excerpt.
