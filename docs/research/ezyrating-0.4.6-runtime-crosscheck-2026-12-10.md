# Ezyrating 0.4.6 runtime cross-check — 2026-12-10

Status: PARENT-ONLY isolated-runtime evidence. Independent lanes were unavailable because of quota. Runtime used the disposable sandbox composition; generated credentials stayed outside git. No production system, real personal data, destructive payload or external provider was used.

## Runtime matrix summary

| Probe | Exact result | Verdict |
|---|---|---|
| anonymous action ingestion valid body | `200 {"addedId":1}` | anonymous-capable under `@Authenticatable` |
| immediate repeat same action tuple | `403 {"request":"tooMany"}` | cooldown exists |
| same tuple after configured view cooldown | `200 {"addedId":2}` | cooldown window elapsed behavior correct |
| immediate tuple variants differing only `itemName` | `200 {"addedId":25}`, `200 {"addedId":26}` | cooldown is trivially bypassed by varying a tuple field |
| malformed `itemUri` | stored verbatim (`not a uri ../../x`) | no URI validation |
| accepted UTM/click IDs/cookies | `_ttp`, `discountCode`, `fbclid`, `gclid`, `utm_source` stored; unaccepted probe values absent | documented capture filter works, privacy-relevant |
| anonymous rating disabled | `403 {"rateItems":"notAllowed"}` | fail-closed toggle works |
| anonymous rating enabled, nonexistent item id 99999999 | `200 {"addedId":6}` and public list returned the row | no item-existence validation |
| bogus rating type | `200 {"addedId":1}` | no ratingType vocabulary enforcement |
| point 999 | `200 {"addedId":2}` and aggregate `STAR total_point=999.00` | no upper bound, aggregate pollution |
| negative point | `400 {"point":"invalid"}` | nonnegative control works |
| literal `<script>` feedback | `400 {"feedback":"invalid"}` | documented literal script rejection works |
| event-handler HTML feedback | accepted; feedback post id 14 created as published HTML `RATING_FEEDBACK` | validator bypass through non-script HTML |
| public rendering of that feedback | browser marker `document.body.dataset.ezyratingXss=1`; raw img node present | stored DOM XSS runtime-confirmed |
| victim email claim while anonymous enabled | `200 {"addedId":3}`, DB `from_user_id=1` | unauthenticated identity claim attaches rating to existing user |
| victim phone claim while anonymous enabled | `200 {"addedId":4}`, DB `from_user_id=1` | same for phone |
| victim email while anonymous disabled | `403 {"rateItems":"notAllowed"}` | toggle blocks before attribution |
| unknown nonblank uuid | `500 {"error":"java.lang.NullPointerException"}` | null-unboxing defect |
| authenticated-only endpoints without user auth infrastructure | bare 500 NPE for save/toggle/delete/rated-point | exact layer unresolved; not clean 401 evidence |
| appender initial state | all 22 ezyrating appenders `started=false` | default-off confirmed |
| selected manual start | seven appenders started and page tokens advanced | pipeline positive control |
| bogus aggregate propagation | bogus `rating_type=BOGUS` and `STAR total_point=999.00` appeared | validation gaps reach aggregates |
| sparse admin settings PUT | returned 500 but partial mutations persisted (`allow_automatic...` true→false, interval/feedback length→0) | destructive nontransactional settings semantics |
| sparse PUT failure root cause | `RxException: NullPointerException` in `EzyStrings.join` from null array-valued settings | exact runtime log evidence |
| full settings restore PUT | `204`, values restored | positive recovery control |
| cross-origin browser-style POST with reflected Origin | `200 {"addedId":23}`, response included reflected `Access-Control-Allow-Origin` and `Allow-Credentials:true` in this sandbox CORS configuration | cross-origin ingestion works where core CORS is enabled; credentialed impact unresolved |
| cleanup after analysis | seven manually started appenders stopped with 204 and settings false | sandbox state restored |

## Notes

1. The victim email/phone behavior is officially documented as identity-resolution behavior; the corpus addition is the security impact proof, not a claim of hidden functionality.
2. Anonymous ratings are disabled by default if no setting row exists. The stored-XSS chain is therefore conditional on deliberately enabling user/anonymous ratings or on admin/imported ratings. Once enabled, ordinary user feedback is sufficient; anonymous access is not required.
3. The public unauthenticated action endpoint is structurally anonymous-capable regardless of the rating toggle. It accepts arbitrary item types/item names and has no item existence check.
4. The runtime CORS observation is deployment/core-configuration dependent. Core corpus already documents dangerous CORS behavior when enabled; the ezyrating-specific addition is that the embed/action ingestion design relies on and works through that boundary.
