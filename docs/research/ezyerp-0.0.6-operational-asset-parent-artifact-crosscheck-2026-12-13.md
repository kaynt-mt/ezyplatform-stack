# EzyERP operational-asset parent artifact cross-check

**Status:** DONE_WITH_CONCERNS (parent-only)  
**Date:** 2026-12-13

Independent artifact lanes were not available; prior child-session creation attempts in this workflow were quota-blocked. This is a parent-only spot-check, not independent cross-check.

| decisive claim | parent verification | verdict |
|---|---|---|
| asset subsystem introduced in 0.0.5, unchanged in 0.0.6 | exact `asset.sql` presence/hashes and asset-named class-set comparison checked across 0.0.4/0.0.5/0.0.6 | confirmed |
| payroll/PIT/insurance/e-invoice/attendance carry forward | exact class-hash equality groups and unchanged SQL filenames rechecked; byte-identity means no code change, not compliance | confirmed with caveat |
| count form lacks statutory value substance | TT99 Form 05 text compared directly with `print/count.html` and Excel field constants; no original-cost/remaining-value book/actual/difference columns | confirmed capability gap |
| rejection lifecycle incomplete | `respondAllocation` path inspected for reversal/history behavior; shipped web jar route census checked | confirmed |
| resolution occurs at draft creation | controller/service call chain inspected; runtime independently demonstrated the resulting state | confirmed |
| conversion from accounting is silent-partial/nontransactional | service loop/skip conditions/API 204 shape inspected | confirmed risk |
| branch bootstrap is fail-open | `fetchAccessibleBranchIds` null semantics and 30-second cache inspected | confirmed deployment-sensitive risk |

No independent cross-check is claimed. No secret material is included.
