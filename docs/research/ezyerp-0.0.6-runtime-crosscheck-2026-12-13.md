# EzyERP 0.0.6 parent runtime cross-check — 2026-12-13

Status: **DONE_WITH_CONCERNS (parent-only)**.

Independent lanes could not be created because child-session creation was quota-blocked. This document does **not** claim independent cross-check; it is the parent runtime evidence companion to [ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md](ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md). The machine-readable redacted matrix is [ezyerp-0.0.6-runtime-matrix-2026-12-13.json](ezyerp-0.0.6-runtime-matrix-2026-12-13.json).

Decisive runtime results:

- production order/BOM/scrap/close loop and over-issue blocking are positive controls;
- month-end production-order costing omitted positive direct materials and produced `-10+100=90` / `-5+50=45` rows;
- no MATERIAL_ISSUE GL source documents existed;
- finished stock ledger values became `90+45=135` while aggregate stock balance value remained about `1085`;
- negative stock reached `-1` in the default configuration;
- simple costing cancellation restored the original finished-entry value;
- asset INCREASE sync was a misleading successful no-op, while allocation created card/draft GL evidence;
- ZK_PUSH accepted an unauthenticated synthetic post-approval punch that became VALID after the attendance-code fixture existed.

Transactional fixtures, GL initialization rows created solely for the probe, and the scratch migration database were cleaned from the disposable sandbox after evidence capture.
