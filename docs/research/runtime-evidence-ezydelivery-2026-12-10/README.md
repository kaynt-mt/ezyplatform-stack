# EzyDelivery 0.7.9 runtime/artifact evidence bundle — 2026-12-10

This directory preserves lane evidence as input to the controlling report. It is not independently publishable truth.

- `lane-a/` — artifact/migration evidence extracted from the independent artifact cross-check.
- `lane-c/` — isolated-runtime captures from the independent runtime cross-check.

Parent corrections before integration:

1. zero/unset max-days bypasses prefix-age cutoff rather than disabling prefix lookup;
2. prefix fallback does not depend on keyword indexing;
3. paid-debt dedupe lookup does not skip duplicate processing;
4. DELIVERED entity protection is runtime-confirmed, but callback history effects remain inconclusive because the lane SQL history probe failed;
5. vehicle junk-validation positive evidence is insufficient because exact payloads are absent.

Use `../../ezydelivery-deep-dive-2026-12-10.md` for corrected integrated conclusions.
