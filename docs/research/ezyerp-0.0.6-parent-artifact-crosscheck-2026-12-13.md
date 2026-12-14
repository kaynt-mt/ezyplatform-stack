# EzyERP 0.0.6 parent artifact cross-check — 2026-12-13

Status: **DONE_WITH_CONCERNS (parent-only)**.

Independent artifact lanes could not be created because child-session creation was quota-blocked. This document does **not** claim independent cross-check; it is the parent artifact companion to [ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md](ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md). The machine-readable matrix is [ezyerp-0.0.6-parent-artifact-matrix-2026-12-13.json](ezyerp-0.0.6-parent-artifact-matrix-2026-12-13.json).

Artifact-corroborated boundaries:

- ordinary stock-document completion visibly posts stock/accounting state but does not regenerate MATERIAL_ISSUE GL source documents;
- the production-cost collector expects exactly those missing MATERIAL_ISSUE/MATERIAL_RETURN WIP GL entries for material cost;
- close/costing regeneration covers only adjusted finished-document ids, and zero-delta adjustment returns no ids;
- FIFO/SPECIFIC issue logic falls back to `fallbackUnitCost` for uncovered quantity; SPECIFIC does not layer-track items with neither lot nor serial identity;
- no fixed/variable overhead split, normal-capacity input, or automatic abnormal-cost transfer to account 632 was found;
- scrap treatment is configuration-sensitive and can leave the TT99 TK 154 credit model;
- GENERIC_HTTP attendance has API-key-hash controls, while ZK_PUSH has no post-approval protocol shared secret;
- `alter-tables-4.sql` has a positive scratch-schema control but not a full production-data upgrade rehearsal.

No artifact claim in the main report is promoted to runtime-confirmed unless the runtime matrix explicitly says so.
