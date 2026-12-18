# ezyerp

A **broad Vietnamese ERP suite** whose current Marketplace version is `0.0.9` (artifact-reviewed only; live deep-dive evidence is through `0.0.6`): contract lifecycle + PDF digital signing, organization/employee records, leave/attendance/overtime, payroll/insurance/PIT, approval workflow, inventory/stock, production/BOM costing, fixed assets, general ledger, e-invoice/e-filing/tax-certificate/bank-payment integration SPI, deadline reminders, and partner payments. Version `0.0.1` was only a contract-lifecycle + PAdES signing layer; `0.0.3` was a major product-scope expansion; `0.0.4` added GL/inventory accounting; `0.0.5` introduced the broad operational asset layer; `0.0.6` adds the first deep production-order/BOM layer and carries that asset layer forward byte-identically.

- **Marketplace version on core 1.6.3:** latest runtime-verified `0.1.0` (2026-12-16 trial deployment — see below); previously artifact-reviewed `0.0.9`; full live deep-dive baselines `0.0.3` plus targeted GL `0.0.4` and production/statutory `0.0.6` evidence · free ($0) · category `erp` · modules `web-plugin` + `admin-plugin` (NO socket module, NO theme) · package `org.youngmonkeys.ezyerp` · author Young Monkeys. **Not adopted into the pinned installer manifest** (`scripts/plugin-versions.tsv`) because the 0.0.6 production-costing gate failed.
- **Verified:** first deep-dive `2026-12-03` on `0.0.1`/core 1.6.1; re-researched `2026-12-07` on `0.0.3`/core 1.6.3; GL/statutory follow-up `2026-12-10`; targeted `0.0.6` production/statutory deep-dive `2026-12-13` in the isolated sandbox. **Do not treat marketplace existence or successful installation as compliance.**
- **0.0.6 method:** exact artifact hashes/diff, decompilation, route inventory, scratch migration probe, disposable runtime production/costing/asset/attendance fixtures, and exact TT99 text comparison. Independent lanes were quota-blocked, so there is no independent cross-check claim.
## 0.1.0 trial deployment — install/migration/GL-init runtime evidence (2026-12-16)

Full report with both runbooks: [../research/ezyerp-0.1.0-ezyai-0.2.1-deep-verification-2026-12-16.md](../research/ezyerp-0.1.0-ezyai-0.2.1-deep-verification-2026-12-16.md); redacted machine-readable matrix: [../research/ezyerp-0.1.0-ezyai-0.2.1-evidence-2026-12-16.json](../research/ezyerp-0.1.0-ezyai-0.2.1-evidence-2026-12-16.json). Exact artifact: `ezyerp-0.1.0.zip` 41,184,554 bytes, SHA-256 `f116f0843ad12e33e24e3e332f1be15532d54f5363ac9bcf3a8449916c282694`.

Runtime-verified on a disposable sandbox (core 1.6.3, full dependency closure):

- Installs and activates cleanly; migrations create exactly **171 `ezyerp_%` tables** — use that count as the post-install database gate.
- RBAC boundary verified: anonymous 401, empty-role admin 403 `{"permission":"denied"}`.
- Master data, organization, attendance/payroll setup, inventory setup, integration sandbox, and GL initialization are usable.
- GL initialization (`POST /ezyerp/api/v1/gl-initialization`) is a seed-like, effectively one-way bootstrap: it added 123 accounts, 22 detail rules, 145 default accounts, 13 transfer accounts, 10 tax rates, 7 roles (TT133 regime). A repeated call returns zeros rather than duplicating, but it must still be treated as backup-gated one-time production bootstrap — never test it casually on production.
- ezyerp exposes **82 admin feature groups** — do not hand broad feature grants to ordinary operators.

### 0.1.0 deployment runbook (summary — full version in the research doc §7)

1. **Prereqs:** core 1.6.3 healthy; verified DB+volume backups; exact artifact checksum; dependency artifacts at tested versions (beware marketplace `/latest` drift — ecommerce had already drifted to 1.6.4 during the trial); ecommerce baseline data plan (currency, shop, warehouse); RBAC plan.
2. **Install order (topological):** `ezyarticle → ecommerce → ezymail → accounting → ezylogin → ezycrm → ezyerp` (add `ezychat → graphql → ezyai` only if also deploying ezyai).
3. **Post-install gates before business config:** exactly 171 `ezyerp_%` tables; ezyerp active in both `plugins.txt` files; authenticated API smoke returns **JSON** 200 (not merely HTTP 200 — deactivated/fallback APIs can return HTML 200); anonymous 401; empty-role 403.
4. **Business config order:** currency → shop/warehouse → partner/department/employee master data → attendance/leave/payroll components → inventory units/items → integration services in TEST/SANDBOX mode first → GL initialization last, after backup + business approval.
5. **Rollback reality:** there is no clean in-place schema rollback for 171 tables. Functional rollback = deactivate modules + restart (data intact); full rollback = restore the pre-deployment backup. Never deactivate dependencies while ezyerp is active; never drop `ezyerp_%` tables manually as a first-line rollback.
6. **Cross-plugin hazard verified at runtime:** missing dependencies are fail-dangerous — with a dependent plugin active and its dependency deactivated, startup throws `ClassNotFoundException` and cascading bean failure breaks admin. Dependency activation state is a hard production prerequisite.

Remaining UNVERIFIED for 0.1.0: end-to-end approval workflow execution, GL voucher posting/period close, e-invoice issuance beyond sandbox connection test, attendance-device protocol security, guest signing security, external production provider plugins, upgrade/downgrade compatibility beyond fresh install. The earlier 0.0.6 production-costing gate findings above still stand — 0.1.0 was trial-deployed for operability, **not** re-verified for the costing/statutory defects; do not treat this deployment evidence as clearing the 0.0.6 gate.

- **Declared dependencies in 0.0.6:** admin = `ecommerce,accounting,ezyarticle,ezycrm`; web = `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm`.
- **Runtime census in 0.0.3:** **701 ezyerp routes on the admin lane** (551 API + 144 views/non-resource + 6 static resources) and **29 on the web lane** (25 API + 4 views/static). **104 `ezyerp_*` tables.** The 0.0.6 artifact route declaration census is much larger: 1,439 admin + 34 web route declarations, 246 admin + 6 web controllers.


---

## 0.0.6 update — production/BOM/costing gate (targeted artifact + runtime + TT99 evidence, 2026-12-13)

Full targeted report: [../research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md](../research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md). Redacted runtime matrix: [../research/ezyerp-0.0.6-runtime-matrix-2026-12-13.json](../research/ezyerp-0.0.6-runtime-matrix-2026-12-13.json); parent-only cross-checks: [artifact](../research/ezyerp-0.0.6-parent-artifact-crosscheck-2026-12-13.md), [runtime](../research/ezyerp-0.0.6-runtime-crosscheck-2026-12-13.md).

**Adoption verdict:** unsafe for production-like Vietnamese inventory/product-costing or payroll-affecting attendance use without upstream correction and accountant review. The release has real positive machinery — BOM explosion, production-order over-issue control, scrap-recovery close costing, simple costing cancellation, TT99 initialization, fixed-asset allocation card/GL draft creation, and stronger GENERIC_HTTP device authentication — but the decisive integrated path failed.

Runtime-critical findings:

- month-end production-order costing omitted positive direct-material cost: material issues of `700`/`400` were absent, while calculated rows were `-10+100=90` and `-5+50=45`; no MATERIAL_ISSUE GL source documents existed;
- finished stock ledger entries were rewritten down to `90/45` while the aggregate finished-product balance still carried about `1085`, leaving stock ledger and balance values inconsistent;
- default negative stock is enabled and runtime-confirmed: an issue of 4 against 3 remaining drove raw quantity/on-hand to `-1`; FIFO/SPECIFIC layer logic still falls back to non-layered average cost for uncovered quantity;
- fixed/variable overhead split, normal-capacity allocation, and automatic abnormal-consumption transfer to account 632 remain definite capability gaps under exact TT99 clauses;
- SCRAP_RECEIPT accepted an item not declared as BOM scrap, and the configurable no-cost-reduction mode can post scrap outside the TT99 TK 154 credit model;
- asset INCREASE sync misleadingly reported SYNCED with no card/GL document; asset item status `ACTIVE` persisted but completion required `ACTIVATED`;
- ZK_PUSH attendance has no post-approval shared secret: after approval, an unauthenticated synthetic punch with the serial number became VALID once a matching attendance code existed.

Do not adopt the `0.0.6` pin. Rehearse upgrades only after the production-costing integration defect, stock-balance reconciliation defect, overhead/abnormal-cost gaps, FIFO/SPECIFIC fallback behavior, scrap validation, and attendance-device authentication boundary are resolved or explicitly compensated.

---

## 0.0.5/0.0.6 operational asset expansion — migration/count/custody/TT99 boundary (2026-12-13)

Full expansion report: [../research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md](../research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md). Redacted runtime matrix: [../research/ezyerp-0.0.6-operational-asset-runtime-matrix-2026-12-13.json](../research/ezyerp-0.0.6-operational-asset-runtime-matrix-2026-12-13.json); parent-only cross-checks: [artifact](../research/ezyerp-0.0.6-operational-asset-parent-artifact-crosscheck-2026-12-13.md), [runtime](../research/ezyerp-0.0.6-operational-asset-runtime-crosscheck-2026-12-13.md).

Exact release-delta correction: the broad operational asset layer was introduced in `0.0.5`; every asset-named class compared in `0.0.5 → 0.0.6` is byte-identical and `asset.sql` has the same hash, so `0.0.6` does not harden it. Payroll/PIT/insurance/e-invoice/attendance bytecode groups and their SQL scripts are also byte-identical from `0.0.4` through `0.0.6`; previous statutory findings carry forward as unchanged-code evidence.

New decisive evidence:

- fresh-install migration packaging conflict: `inventory.sql` already creates `sellable`/BOM columns and indexes, then `alter-tables-4.sql` unconditionally adds them again; scratch MySQL failed with `ERROR 1060 (42S21) at line 17: Duplicate column name 'sellable'`;
- asset-count resolution is audit-unsafe: scanning a branch-B asset into a branch-A count created `SURPLUS`, generated draft transfer `DC26000001`, failed completion with `assetBranchMismatch`, yet the count item stayed `resolution=DOCUMENT_CREATED`; even ordinary drafts are marked resolved before posting;
- allocation confirmation is off by default; when enabled, rejection does not reverse custody — the item became `REJECTED` while the asset stayed `PENDING_CONFIRMATION` assigned to the employee; no receiver self-service operational asset controller ships on the web lane;
- the count print/export is operational custody evidence, not a sufficient TT99 Form 05-TSCĐ minute by itself, because it lacks book/actual/difference original-cost and remaining-value columns even though TT99 requires quantity, nguyên giá and giá trị còn lại;
- conversion from accounting is real but silent-partial/nontransactional; card creation uses allocation document date for increase/depreciation start and hardcodes straight-line/residual-zero, requiring accountant review.

Adoption verdict remains **do not adopt `ezyerp 0.0.6`**. In addition to production costing, require fixed-version evidence for migration packaging, count-resolution completion semantics, cross-branch scan handling, allocation rejection reversal/recovery, statutory fixed-asset count value output, and conversion reconciliation.

---

## 0.0.4 update — general ledger + inventory costing (mixed artifact/runtime evidence, 2026-12-10)

Marketplace latest is now `0.0.4`; the verified live deep-dive below remains the `0.0.3` baseline. `0.0.4` is a major accounting release, not a patch:

- adds a Vietnamese double-entry general-ledger subsystem initialized for Circular 133/2016 or Circular 99/2025, with account catalogs, cash/bank/purchase/sales/stock/asset/payroll/tax/costing documents, posting/unposting, period locking, branch accounting, opening balances, multi-currency, receivable/payable aging, financial/management reports, and Excel export;
- adds about 45 tables, roughly 330 admin route strings, 142 accounting templates, and 11 default-off appenders; no new web-lane controllers were found;
- makes accounting a hard dependency in practice: symbolic-reference analysis found **478 unresolved references against accounting 0.3.8** and zero against 0.3.9; ecommerce 1.6.1+ is also required for `AdjustProductQuantityModel`;
- implements ecommerce's new external-inventory SPI only after opening stock is imported, so stock authority can switch from ecommerce-native counters to EzyERP at cutover;
- posts GL cash/bank documents into accounting vouchers through a synchronous after-commit event hook. Runtime legal-fixture rehearsal confirmed the normal path: posting a GL bank receipt creates an APPROVED `RECEIPT` voucher and unpost moves it to `REVOKE_APPROVAL`; however `accounting_ledger_entries` remains empty for that receipt because `RECEIPT` is outside the ledger appender default types. After-event failures are warning-only and no idempotency/outbox key is visible; manual-voucher→GL reverse posting is now runtime-refuted/artifact-corroborated absent even when its setting is enabled; the setting is write-only plumbing with no consumer.

Runtime cockpit evidence on 2026-12-10: a TT133 GL initialization succeeded in the sandbox, and a paid ecommerce order became a POSTED GL bank receipt with two GL entries plus an approved accounting voucher **when a GL bank account existed before order processing**. Operational hazards are significant: the first combined upgrade exited 137 before a targeted retry succeeded; documents created before the GL bank account exists stay DRAFT with no repair path found; inventory SPI/stock cutover, approval definitions, contract billing, e-invoice, statutory correctness, remain unverified; manual-voucher→GL reverse posting is separately runtime-refuted/artifact-corroborated absent in the legal-fixture rehearsal.

Upgrade guidance: do not install `0.0.4` piecemeal. Rehearse `ecommerce ≥1.6.1 + accounting 0.3.9 + ezyerp 0.0.4` together in the isolated sandbox, after backing up accounting invoice tables, configure GL bank accounts before starting order GL appenders, and consider staged `--only` installs on low-memory/swapless hosts. See [../research/upstream-release-inventory-2026-12-10.md](../research/upstream-release-inventory-2026-12-10.md) and [../research/runtime-cockpit-release-verification-2026-12-10.md](../research/runtime-cockpit-release-verification-2026-12-10.md).

**Vietnamese accounting/statutory deep-dive (artifact + original legal-text comparison + partial runtime fixture rehearsal + statutory-framework cross-check, 2026-12-10):** [../research/ezyerp-vn-accounting-deep-dive-2026-12-10.md](../research/ezyerp-vn-accounting-deep-dive-2026-12-10.md); controlling document inventory: [../research/vn-statutory-effectiveness-inventory-2026-12-10.md](../research/vn-statutory-effectiveness-inventory-2026-12-10.md). The GL core has real controls (transactional posting, leaf/locked-period validation, detail-object period balances, deterministic source keys), but the statutory surface is **not production-safe by default**. Exact comparison now confirms: artifact TT99 B01/B02/B03 templates are definite legacy/legacy-worded mismatches rather than TT99 statements, while TT99/TT133 B09 is only a quantitative fragment rather than the full mandatory narrative note; CIT finalization uses current-period rather than prior-period revenue, now runtime-confirmed by a decisive 2025/2026 fixture; the separate Luật09/NĐ141 ≤1b CIT exemption and NQ43/NĐ398 30% reduction workflows are absent; post-2026-07-01 vãng lai PIT withholding uses a stale 2m seed and monthly aggregation rather than the 5m/payment-instance rule, while Jan–Jun 2026 remains transition-sensitive under NĐ253 Article 70(2); payroll insurance lacks the statutory salary floor and contract-duration/participation-aware eligibility; insurance filing/payment deadline monitoring is manual and narrower than the statutory workflow. Corrected evidence: 2026 regional minimum-wage amounts/date already match Nghị định 293 (`2026-01-01`), so the earlier date concern is withdrawn. Only manual/sandbox e-invoice/e-filing providers ship in the free artifact; generated tax and social-insurance XML is generic internal serialization rather than verified authority/portal-schema XML; post-2026-07-01 tax exports label the repealed TT80 framework and TT89 row-level comparison shows absent `[32b]`/`[34a]` evidence pending direct official appendix extraction; PIT deadline/period rules are not seeded; quarterly provisional CIT/provincial allocation and the Nghị định 174 reduced-VAT Mẫu 01 appendix are not automated; B01 cash-equivalent classification, TT133 B02 mã23/TT99 mã24 loan-interest, and B03 direct fixed-asset-disposal formulas are definite underinclusive/misclassification deviations; inventory FIFO/specific costing silently falls back to moving average in edge cases, while normal-capacity overhead allocation, doubtful-debt provisioning/original-due-date evidence, and complete foreign-currency monetary coverage are missing. Retail-price/standard-cost inventory methods are not a TT99 deviation because TT99 has a closed three-method list. Runtime legal-fixture rehearsal confirmed post→unpost→delete erases posted vouchers with only shallow orphan history, GL→voucher forward posting works but does not populate the accounting plugin ledger for receipts, and reverse manual-voucher→GL integration is absent even when its setting is enabled. It also confirmed that wrong TT99 opening mappings import silently, seeded conversion loses object/invoice detail unless operators know the runtime-proven manual detail-rule workaround, e-invoice cancellation/duplicate issuance/duplicate numbers/bogus uploads are accepted while adjustment endpoints are absent; issuance overwrites operator-entered GL tax-row invoice references and cancellation then blanks them, contrary in direction to the current TT91/NĐ254 correction/retention frame, and payment allocation works arithmetically but allocation deletion is hard and unaudited. Treat all declaration/report output as draft pending Vietnamese accountant/legal review.

---

## 0.0.2 update — HR, attendance, payroll, tax, workflow, integrations (2026-12-06)

**Status: DEEP-DIVED_WITH_LIVE_PROBES.** The marketplace page now describes a much larger product than the original `0.0.1` contract/signing plugin. This section is the verified delta over the `0.0.1` deep-dive below.

### Marketplace/artifact delta

- Marketplace metadata: `0.0.2`, updated `2026-12-06`; short description changed to **“Contracts, HR, payroll and e-signing”**; dependencies now include **EzyCRM** in addition to Ecommerce, Accounting, EzyArticle, EzyLogin and EzyMail.
- `module.properties` machine-read: web = `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm`; admin = `ecommerce,accounting,ezyarticle,ezycrm`.
- Artifact growth is large, not a minor patch: SDK `392 → 2311` classes, admin plugin `223 → 1364`, web plugin `129 → 512`; SDK jar `554 KB → 2.82 MB`. Apache POI/OOXML is now bundled for Excel import/export, beside the existing PDFBox signing dependencies.
- Live installer verification used the normal sandbox installer after pinning `ezyerp 0.0.2`; the dependency closure verified as `ezyerp 0.0.2`, accounting `0.3.8`, ecommerce `1.6.0`, ezyarticle `1.5.8`, ezycrm `0.6.3`, ezylogin `0.4.9`, ezymail `0.3.4`.

### Live runtime census after the 0.0.2 upgrade

- **Admin lane:** `571` ezyerp routes (`484` API-ish + `87` views/static), lane total `4306`.
- **Web lane:** `29` ezyerp routes (`25` API + `4` views), lane total `988`.
- **Database:** `86` live `ezyerp_*` tables migrated in the sandbox. The 0.0.1 baseline was 14 tables, so the HR/payroll/attendance/tax/workflow expansion accounts for roughly 72 additional tables.
- Full extracted route/table evidence is stored outside the repo at the external 0.0.2 sandbox evidence bundle (`routes-full.txt`, `tables.txt`, `payroll-live-evidence.json`, `live-probes-basic.json`).

### New feature inventory verified in 0.0.2

| Area | Status | Evidence / boundary |
|---|---|---|
| Organization/departments | ✅ live-probed | `POST /ezyerp/api/v1/departments/add` created department id `1` as a **platform user group** (`groupType=DEPARTMENT`), not an ezyerp-owned department table. This is an important reuse boundary. Tree/suggest/path/delete routes exist. |
| Employee records | ✅ live-probed | `POST /employees/add` linked both `ezy_users` buyer id `3` and `ezy_admins` admin id `1` as employees. Employee status enum is `ACTIVE/RESIGNED` (not `ACTIVATED`); `userType` values are `ezy_users`/`ezy_admins`. Employee profile update then accepted VN HR fields: gender, tax residency, tax code, social-insurance number, work region, insurance salary, labor type `OFFICIAL`. |
| Leave master data | ✅ live-probed seeded data | `/leave-types` returns seeded Vietnamese leave types (`ANNUAL`, `MARRIAGE`, `CHILD_MARRIAGE`, `BEREAVEMENT`, etc.) with paid-by, balance, half-day, attachment and notice fields. Leave policies/balances APIs and `/ezyerp/my-leave` view exist; end-to-end leave request approval was not exercised. |
| Work shifts/work locations | ✅ live-probed | Created work shift id `2` and work location id `1`. Location supports geo radius, IP ranges, Wi-Fi BSSIDs, QR secret and target assignment. |
| Attendance web punch | ✅ dev-verified end-to-end | After assigning location target `DEPARTMENT:1` with methods `WEB,QR`, `GET /my-attendance/context` returned the linked admin employee plus available `WEB`/`QR` methods. Multipart `POST /my-attendance/punch` (`method=WEB`, lat/long) returned `200` with attendance-log id `1`, method `WEB`, location id `1`, IP address and timestamp; `GET /my-attendance-logs` returned the same row. Important integration detail: the endpoint accepts **multipart/form-data**, not JSON — a JSON probe correctly returns `415`. |
| Attendance devices/import | ✅ live-probed GENERIC_HTTP end-to-end | `ErpAttendanceMethod` includes `WEB`, `QR`, `DEVICE_ZK_PUSH`, `DEVICE_HIKVISION`, `DEVICE_GENERIC_HTTP`, `MOBILE`, `IMPORT`, `MANUAL`. Generic HTTP ingestion is now verified on web lane `/api/v1/ezyerp/attendance-devices/GENERIC_HTTP/{action}`: admin-created device id 1 (`GENERIC_HTTP`, location 1) returns an API key once/regenerate; wrong key gets `401 {"error":"unauthorized"}`. `GET /ping` returns `{"status":"OK","deviceId":1}`; `GET /users` returns employee device mappings (`ATT532832`, `ADA532850`). `POST /punches` with `{punches:[{eventId,code,punchedAt,verifyType}]}` saved a punch for `ATT532832` and persisted DB row id 4 as employee 1, method `DEVICE_GENERIC_HTTP`, verify `FINGERPRINT`, location 1, status `VALID`; exact replay returned `duplicated:1`/`DUPLICATED`. Negative semantics: unknown user is persisted as `UNMATCHED`; malformed `punchedAt` is rejected per-item as `INVALID`; **unknown verify type is not rejected** — `NOT_A_TYPE` was saved as `HTTP_NOT_A_TYPE` with status `VALID`, a data-quality sharp edge. `POST /users` accepted a user sync payload with `saved:1`. ZKTeco PUSH and physical-device command flows remain unverified; created device reports `commandSupported=false`. |
| Payroll legal master data | ✅ live-probed seeded data | `/insurance-rates`, `/wage-references`, `/pit-brackets`, `/pit-settings` return seeded VN payroll legal data: social/health/occupational-accident rates, reference-level and regional minimum wage rows, progressive PIT brackets, personal/dependent deductions and flat-rate settings. Treat as seeded operational data requiring legal review, not as a guarantee of current law. |
| Payroll calculation | ✅ dev-verified end-to-end | Assigned `BASE_SALARY` `10,000,000₫` to admin employee id `2`, assigned the employee to runtime-bootstrapped payroll template `OFFICE`, created payroll `202612`, then `POST /payrolls/1/calculate` returned `204`. Payroll totals became gross `10,000,000₫`, net `8,950,000₫`, employer cost `2,150,000₫`; employee insurance `1,050,000₫`, PIT `0`. Payroll sheet export is also live-verified: `POST /payrolls/2/sheet/export` returns JSON `{fileName:"payroll-202612.xlsx",content:<base64>}`; decoded bytes are a real XLSX zip containing Vietnamese payroll labels and the attendance-linked `TIME_SALARY` value `434783`. |
| Attendance → payroll linkage | ✅ dev-verified after explicit source configuration | The default `WORK_DAYS` salary component is `PERIOD_INPUT` with fallback formula `STANDARD_WORK_DAYS`, so the first payroll showed `WORK_DAYS=23` even with no summarized attendance — this fallback is real and can make demos look correct while attendance is disconnected. The component is `valueTypeSwitchable`; changing it to `valueType=SOURCE`, `sourceCode=ATTENDANCE` made payroll consume locked attendance-period summaries. Positive evidence: manual punches for 2026-12-01 produced attendance summary employee 1 `workDays=1`; after locking the period and recalculating payroll id `2`, values became `STANDARD_WORK_DAYS=23`, `WORK_DAYS=1`, `TIME_SALARY=434783` (`10,000,000/23`, rounded). Operational caveats live-verified: assignment of one employee to multiple payroll templates is rejected (`targetId duplicated`); attendance period must be unlocked before re-summarizing and locked before relying on payroll input. |
| Payslip self-service | ✅ dev-verified | `POST /payrolls/1/approve` returned `204`; `/payrolls/1/items/1/payslip` returned a rendered Vietnamese **“Phiếu lương tháng 12/2026”** HTML document; `/my-payslips` exposed the approved payslip to the employee/admin self-service inbox. |
| Payroll payment batch | ✅ dev-verified | Created a `CASH` payment batch for `100%` of payroll item id `1`; `POST /payroll-payment-batches/1/confirm` returned `204`. Payroll transitioned `APPROVED → PAID`, total paid `8,950,000₫`, unpaid `0`. |
| Payroll → accounting voucher composition | ✅ dev-verified | Payment confirmation automatically created `ezyerp_payroll_vouchers` row `SALARY` amount `8,950,000₫` with `voucher_id=1`; DB row `accounting_vouchers id=1` is a real `PAYMENT` voucher, reference `ezyerp_payrolls:1`, amount `8,950,000₫`, for entity `ezyerp_payrolls`, status `ADDED`. This is real cross-plugin composition, not just a stored URL. |
| Approval workflow engine | ✅ live-probed human operations + branches + contract binding | Runtime bootstrap creates groups `Attendance`, `Finance`, `Administration`, plus disabled template definitions. Required API mechanics: draft creation `POST /approval-definitions/{id}/versions/draft` with `fromVersionId`; publish `POST /approval-definitions/{id}/publish`; submit `POST /approval-instances/submit` with `definitionId` and map-valued `formData` (unsupported `title` returns `400 {"fields":"invalid"}`). Sequential flow is represented by node array order, not the initially guessed `nextNodeIds` field. Human operations verified: approve completed instance 4; reject completed instance 5; transfer on instance 6 created a new pending task for `ezy_users:3` plus `TRANSFERRED`; first-node return is invalid, while two-level `a2 → a1` return moved the instance back with `RETURNED` + new `TASK_CREATED`. Widgets/branches verified: a required `NUMBER` widget plus `CONDITION_BRANCH` `{field:"amount",operator:"GREATER_THAN",value:100}` routed amount 150 to `highApprove` and 50 to default `normalApprove`; `PARALLEL_BRANCH` created simultaneous `financeApprove`/`opsApprove` tasks, stayed pending after only finance approval, and finished `APPROVED` after both. Business binding verified with the built-in disabled `CONTRACT` definition: after activating it in the sandbox DB (because no activation endpoint exists and `PUT /approval-definitions/10` returned 204 without changing disabled built-ins), submission created instance 13; approval produced business link `/ezyerp/contracts/2`, injected `$bindingTargetId:2` into form data, and created contract id 2 `Approval Binding Contract Probe` as `DRAFT`. Operational gaps: there is no create-definition POST route in the admin API; custom `bindingType` updates return 204 but do not persist; invalid serial patterns can generate literal duplicate serials and fail later submits with 500. |
| Social insurance workflows | ✅ live-probed sandbox I-VAN e-filing end-to-end | Change detection, submissions, benefit claims, reconciliation and monthly deadline reminders exist (`ezyerp_insurance_*`); reason codes/rates are seeded. End-to-end insurance filing is now sandbox-verified: confirmed change id 3 → draft submission id 3 (`202610`, `1040/QD-BHXH`, `D02-LT,TK1-TS,TK3-TS`) → Excel/XML export media 14/15 → PKCS12-signed zip media 16 → sandbox I-VAN transaction `SANDBOX-I_VAN-3-1796557758023` → receipt media 17 → `check-result` acceptance media 18 / result `00` → submission status `ACCEPTED`. The signed zip contains real `D02-LT`, `TK1-TS`, `TK3-TS` XML files with XMLDSig content and unit/tax codes. Operational traps: e-file from `DRAFT` (manual `/submit` first makes it `notSubmittable`); `NONE` signer does not satisfy sandbox XMLDSig validation; missing insurance unit code fails with `E005`. |
| Personal-income-tax workflows | ✅ live-probed sandbox T-VAN declaration e-filing end-to-end | Seeded tax legal data plus declaration/finalization/certificate routes exist. A monthly PIT period setting was required before declaration creation. Declaration id 1 (`05/KK-TNCN`, artifact metadata `80/2021/TT-BTC`, period `202612`) was created with payroll-derived indicators, confirmed, exported, PKCS12-signed, submitted through sandbox T-VAN as transaction `SANDBOX-T_VAN-1-1796557802287`, then `check-result` produced sandbox acceptance `00` and media 23. Downloaded signed XML contains `period=202612`, the configured tax code, and XMLDSig content. Annual finalization/withholding-certificate flows remain unverified. Note: `80/2021/TT-BTC` is now a repealed-framework label for post-2026-07-01 periods under TT89; sandbox acceptance is not current statutory schema acceptance. |
| Deadline command center | ✅ routes live | `/upcoming-deadlines` returns `200` empty list before data exists. Deadline types artifact-verified: tax declaration, tax finalization, insurance increase, labor contract. |
| E-invoice lifecycle | ✅ dev-verified with sandbox provider; external vendor absent | Full sandbox round-trip is now live-verified. Required setup was non-obvious but platform-supported: create/link a partner to an `ezy_users` account, create/activate a postpaid SELL contract, add a billable manual charge, and set core setting `ezyerp_billing_product_id` to a real ecommerce product. `POST /contracts/1/billing` then returned `204` and generated contract-order id `1` backed by ecommerce order id `5` (`WAITING_FOR_PAYMENT`, `1,000,000₫`). Setting `E_INVOICE/SANDBOX` as the default target made `POST /e-invoices` issue through the sandbox provider: invoice id `2` became `ISSUED` immediately with invoice no `00000002`, lookup code, provider reference and downloadable `application/xml` file. Cancel moved it to `CANCELLED` and unlinked the contract-order invoice; reissue after cancel returned `400 {"status":"invalid"}`. That sandbox behavior is lifecycle evidence only and must not be treated as a lawful correction workflow under the current TT91/NĐ254 frame (or the historical post-NĐ70 frame). With `resultDelaySeconds=2`, invoice id `3` initially stayed `PROCESSING`; immediate `check-result` stayed `PROCESSING`, then `check-result` after 3 seconds moved it to `ISSUED` with invoice no `00000003` and media id `8`. Thus the sandbox lifecycle is real end-to-end, but production vendor issuance remains absent. |
| E-filing/integration framework | ✅ live-probed configuration catalog + persistence + secret encryption | `/integration-services?type=...` exposes service types `E_FILING_PROVIDER`, `E_FILING_SIGNER`, `TAX_CERTIFICATE`, `CONTRACT_SIGNER`, `MESSAGE_CHANNEL`, `BANK_PAYMENT`, `E_INVOICE`. Important boundary: before save, these are mostly **virtual extension-catalog entries**; `ezyerp_integration_services` starts empty. `POST /integration-services/E_INVOICE/SANDBOX/test-connection` returned `SUCCESS`/`SANDBOX: connected`, activation returned `200`, and saving with environment `TEST` persisted a real row. Non-secret values are stored as `ezy_data_meta` rows keyed by `ezyerp_integration_services`. A generated PKCS12 fixture plus password saved successfully; DB evidence showed ciphertext-like `meta_text_value` lengths `44` and `4568`, plaintext password absent, and the API echoed no secret values — only `setSecretFields:["certificate","password"]`. This is now live-verified encryption-at-rest behavior, not merely artifact inference. Environment vocabulary is `TEST`/`PRODUCTION`; `SANDBOX` is a provider code, not a valid environment value. |
| Excel import/export | ✅ live-probed content correctness for payroll input + attendance CSV | Apache POI/OOXML bundled. Payroll generic XLSX import is real but selective: only `PERIOD_INPUT` components are importable. Columns for `WORK_DAYS`/`COMMISSION` are unmatched because those are `SOURCE` inputs; `ADVANCE` matched and persisted `123456` as `manualInput:true` for `EMP532832`, then payroll recalculation reduced net salary from `434783` to `311327`. Payroll XLSX sheet export is verified separately. Attendance generic CSV import accepts `attendanceCode,dateTime`; two rows persisted as `IMPORT/VALID`, unknown code persisted as `UNMATCHED`, and exact replay returned `importedCount:0, duplicatedCount:3`. Semantic caveat: first-import `importedCount` counts persisted rows including unmatched rows. |

### Integration boundary — the most important consulting correction

The marketplace copy says external services can be configured for T-VAN/I-VAN, signing, tax certificates, contract signing, messaging, salary payment and e-invoice. That is **architecturally true**, but `0.0.2` does **not** ship concrete production vendor adapters for those services. Live integration catalog evidence:

- `E_FILING_PROVIDER`: initially `MANUAL` active/default + `SANDBOX` inactive; sandbox verification then configured/activated `SANDBOX` in `TEST` and made it default for `T_VAN`/`I_VAN`.
- `E_FILING_SIGNER`: initially `NONE` active/default + `PKCS12` inactive; sandbox verification activated configured PKCS12 and selected it through `ezyerp_e_filing_signer`.
- `TAX_CERTIFICATE`: `MANUAL` active/default + `SANDBOX` inactive.
- `CONTRACT_SIGNER`: only `INTERNAL` active/default.
- `MESSAGE_CHANNEL`: `EMAIL` and `NOTIFICATION` active.
- `BANK_PAYMENT`: `MANUAL` active/default + `SANDBOX` inactive.
- `E_INVOICE`: `MANUAL` active/default + `SANDBOX` inactive.

Artifact class inventory supports the same boundary: no T-VAN/I-VAN/MISA/Viettel/BKAV provider classes were found. The only `Misa`-named classes are payroll Excel importer/exporter classes, not an e-invoice provider. The concrete implementations are internal/manual/sandbox/PKCS12/email/notification.

So the correct statement is: **the plugin has extension points and operational manual/sandbox flows, but real T-VAN/I-VAN/e-invoice/bank-provider integrations are build/config onboarding work, not turnkey verified capability.** Do not claim statutory e-invoice or authority filing works end-to-end from the marketplace text alone. The sandbox connectors are real test doubles inside the plugin — useful for flow verification, not evidence of a production vendor integration.

### Employee/self-service lane boundary

The new HR self-service surfaces (`my-leave`, `my-attendance`, `my-attendance-requests`, `my-payslips`, approval center) are registered on the **admin lane** under `/ezyerp/`, not as a general public web portal. The web lane remains mostly signing/guest-signing plus attendance-device ingestion. This means employee access depends on how the organization uses admin accounts/admin UI permissions; do not assume a customer-facing HR portal exists on the web lane.

### 0.0.2 regression check on the PDF ingestion defect

The v0.0.1 PDF-ingestion tension is **still present in v0.0.2**: multipart `POST /ezyerp/api/v1/contract-files/upload` with a real `application/pdf` file still returns `400 {"fileType":"invalid"}` for part names `file`, `media`, and `upload`. Until the actual UI path or a fixed media gate is identified, the entire contract-signing round-trip remains blocked at PDF ingestion (OQ-76/OQ-77).

### Remaining 0.0.2 unknowns

- Human approval workflow round-trip: minimal auto-finishing `SUBMIT → END` is live-verified, but assignee rules, human approve/reject/transfer/return, branches, form widgets and contract binding are not.
- Attendance-day calculation and payroll attendance linkage: punch ingestion verified, but shift assignment → daily attendance calculation → payroll `WORK_DAYS` input not yet exercised. The payroll probe had `WORK_DAYS=23` equal to standard days despite only one punch, so payroll attendance ingestion remains unproven.
- ZKTeco/Hikvision physical-device protocol round-trip, QR punch, photo evidence. Generic HTTP device ingestion and generic CSV attendance import are now verified.
- MISA-format payroll import and bank-transfer export content correctness. Generic payroll input import, payroll sheet export, attendance CSV import, and statutory form export are now verified.
- Real production authority submission/vendor adapters. Sandbox-generated forms, PKCS12 XMLDSig signing, filing submission, result polling, and acceptance notices are now verified for monthly PIT declaration and insurance submission; annual tax finalization/withholding-certificate flows remain unverified.
- Real external T-VAN/I-VAN/e-invoice/bank adapters — currently extension/manual/sandbox only as described above.
- Production readiness/currentness of seeded VN legal payroll data.

---

## 0.0.3 re-scoping update — verified 2026-12-07

Status markers: ✅ live/dev verified · 🫙 artifact-only · ❌ absent · ❓ unknown.

### Delta at a glance

| Area | 0.0.1 baseline | 0.0.3 current | Evidence |
|---|---:|---:|---|
| Artifact size | 9.95 MB | 33.58 MB | marketplace artifact download |
| ezyerp tables | 14 | **104** | live `information_schema` + shipped DDL |
| Admin API routes | 72 | **551** | live `/management/apis` |
| Admin view/non-resource routes | 17 | **144** (+6 static resources) | live `/management/apis` |
| Web API routes | 23 | **25** | live `/management/apis` |
| Web lane scope | signing/customer-facing | still mostly signing; only major new ingress is attendance-device push | route inventory |
| Dependencies | admin `ecommerce,accounting,ezyarticle`; web adds `ezylogin,ezymail` | **adds `ezycrm` on both lanes** | `module.properties` |
| Product scope | contracts + signing | contracts/signing + HR + attendance + leave + payroll + insurance + tax + workflow + inventory + integration SPI | artifact + live verification |

### New functional subsystems in 0.0.3

| Subsystem | Status | What the artifact actually contains |
|---|---|---|
| **Organization + employees** | ✅ live create/read | `ezyerp_employees` is polymorphic (`user_type`/`user_id`), with employee code, attendance code, departments, managers, dependents, decisions, bank accounts. Live probe created employee id 1 linked to an admin identity and read it back. |
| **Approval workflow engine** | ✅ live end-to-end | Generic engine with versioned definitions, form schema, process schema, scopes, drafts, instances, tasks, events, comments/files, serial sequences, export. Node types: `SUBMIT/APPROVER/HANDLER/CC/CONDITION_BRANCH/PARALLEL_BRANCH/END`; widgets include text, number, amount, selects, date/date-range, attachments/images, department/contacts/partner. Assignee rules include manager, supervisors, role, user group, specified, requester/form contacts/departments. |
| Seeded approval templates | ✅ live verified | Startup seeds templates for Leave, Overtime, Business Trip, Out-of-office, Reimbursement, Payment Request, Purchase, Seal Request, General Approval, Contract — but all initially `DISABLED`. Only Contract has a binding type (`CONTRACT`); the others are standalone generic forms until further binding/configuration. |
| Approval execution evidence | ✅ live end-to-end | After enabling the seeded Leave definition, submitted a leave approval and approved its task. Instance serial `202612070001` transitioned `PENDING → APPROVED`; task recorded `APPROVED`; events recorded `SUBMITTED/TASK_CREATED/APPROVED/FINISHED`. The default direct-manager rule correctly fell back to admin when no manager existed (`emptyAssignee: TO_ADMIN`). |
| **Leave/time-off** | ✅ seeded config live | Startup seeds 9 leave types: annual, marriage, child-marriage, bereavement, unpaid, compensatory, sick, maternity, prenatal-checkup; paid-by vocabulary distinguishes company vs social insurance. Tables cover holidays, policies, balances, balance changes. |
| **Work shifts + attendance** | ✅ live partial | Startup seeds an `OFFICE` shift (08:00–17:00, 8h). Tables cover work locations (geofence lat/long/radius, IP ranges, Wi-Fi BSSIDs, QR secret), logs, daily calculations, overtime rules, recalculations, periods/summaries/locks. |
| Manual attendance ingestion + recalculation | ✅ live verified | `POST /attendance-logs/add` created a `MANUAL` log with status `VALID`. `POST /attendance-days/recalculate` returned `dayCount:1`; the attendance day appeared as `MISSING_PUNCH` because only one punch existed and no shift was assigned. This verifies ingestion/recalculation wiring, not payroll-grade calculation correctness. |
| Attendance requests | 🫙 artifact+routes | Attendance adjustments, overtime requests, business trips, shift-change requests, plus admin-lane `my-*` self-service routes. Not yet live-tested end-to-end. |
| **Payroll** | 🫙 artifact+seeded config | Salary components are seeded (base salary, work days, time salary, commission, gross income, employee/employer SI/HI/UI, taxable income, deductions, PIT, net salary). Formula engine visible in component definitions, e.g. time salary formula uses base salary × work days / standard days. Tables cover templates, assignments, payroll periods/items/values/sources, payment batches/payments/vouchers. No calculation correctness verified yet. |
| Payroll legal data | 🫙 artifact | Insurance rates, wage references, PIT brackets/settings are present as configurable legal-reference tables. This is framework/data model, not proof of current Vietnamese legal compliance. |
| **Insurance + tax/PIT** | 🫙 artifact+routes | Insurance changes/submissions/reconciliations/benefit claims; PIT period settings, deadline rules, declarations, withholding certificates, finalizations/items/authorizations. Broad route surface exists, but calculations and statutory outputs are unverified. |
| **Inventory/stock** | 🫙 artifact+routes | 18 inventory/stock tables: items, units, components/BOM, warehouse limits, balances/costs/reservations, documents/items/serials/sequences, ledger entries, lots/serials, warehouse permissions, opening balances, partner payments. Items reuse ecommerce variant dimensions (`product_id,size_id,color_id,material_id`). No end-to-end stock movement verified yet. |
| **Integration-service framework** | ✅ live framework verified | Service types observed live: `E_FILING_PROVIDER`, `E_FILING_SIGNER`, `TAX_CERTIFICATE`, `CONTRACT_SIGNER`, `MESSAGE_CHANNEL`, `BANK_PAYMENT`, `E_INVOICE`. Built-ins are `MANUAL`, `SANDBOX`, `INTERNAL`, `NONE`, `PKCS12`, `EMAIL`, `NOTIFICATION` depending on type. Live activation + connection test of sandbox e-invoice succeeded (`SANDBOX: connected`). |
| Real external vendor connectors | ❌ absent in artifact scan | No production vendor implementation class was found for VNPT/MISA/meInvoice/etc.; production use requires a custom extension implementing the SPI. Sandbox/manual implementations are scaffolding/operations aids, not real statutory integrations. |
| Integration secret storage | ✅ artifact-positive | Secret config keys are resolved from `ErpConfigurableExtension.getSecretConfigKeys()` and encrypted through the platform `AdminSettingService.encryptValue` before storage in data-meta; a rotation-time re-encryptor exists for integration-service secrets. PKCS12 certificate/password fields are marked secret. |
| Integration environment semantics | ✅ live verified | Valid environment enum is `TEST`/`PRODUCTION`; literal `SANDBOX` is rejected even for the service named `SANDBOX`. |
| Deadline reminders/export | 🫙 artifact | Generic deadline reminder and form-export-file tables/routes exist; not behaviorally verified. |

### Attendance-device ingress — important security read

`POST/GET /api/v1/ezyerp/attendance-devices/{protocol}/{action}` is intentionally anonymous at the platform route layer because physical devices cannot use normal user sessions. Bytecode shows two very different security models:

- `GENERIC_HTTP` requires `X-Device-Serial` + `X-Api-Key`, compares against a stored API-key hash, supports optional exact IP allowlisting, then requires device status `ACTIVE`.
- `ZK_PUSH` uses the ZKTeco push protocol shape. It self-registers an unknown serial as `PENDING` (capped at 50 pending devices) and rejects punches until an admin activates the device. After activation, however, bytecode shows no per-device API-key/signature check — possession/knowledge of the serial is effectively the credential. This is a protocol-compatibility tradeoff and should be network-restricted in production.
- If the attendance protocol setting is absent, all registered protocol codes are enabled by default. The controller caps POST bodies at 4 MiB and returns 404 when the protocol is disabled/unknown.

### Operational meaning of 0.0.3

0.0.3 is a serious ERP foundation, not just a UI shell: the approval engine, seeded HR/payroll vocabularies, attendance pipeline, and integration SPI are real. But it is **not yet a turnkey Vietnamese ERP production system** without further verification/configuration:

1. Payroll/insurance/tax formulas and legal reference values need domain verification against current Vietnamese rules.
2. Inventory stock documents, valuation, reservations, warehouse permissions, negative-stock behavior, and ecommerce-order integration are not yet exercised.
3. Real statutory e-invoice/e-filing/bank/tax-certificate vendors require custom SPI implementations; bundled providers are manual/sandbox/internal only.
4. Attendance calculation correctness needs multi-punch, shift-assignment, overtime, leave, holiday, locked-period, and device-ingest scenarios.
5. Contract/PDF signing remains present, but the old `0.0.1` PDF-ingestion tension has not been re-verified under `0.0.3`.
6. Web lane remains mostly signing/customer-facing; employee self-service appears intentionally admin-lane-centric rather than a public web-lane HR portal.

---

## ezyerp 0.0.1 baseline feature inventory

The following inventory was verified against `0.0.1` on core `1.6.1` and still describes the contract/signing subsystem present in `0.0.3`. Treat route counts and marketplace metadata inside this legacy section as historical, not current.


Status in this historical 0.0.1 inventory: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| **Partner management** (customers + suppliers, keyword search, per-partner contract list) | ✅ dev-verified | `POST /ezyerp/api/v1/partners/add` `{"name","email","contactName","taxCode","status":"ACTIVATED"}` → `200 {"id":1,...}`. DB row `ezyerp_partners id=1 Acme Verification Corp TAX-001 ACTIVATED`. Validator: `name` required, `status` must be enum `ACTIVATED/INACTIVATED`, `userId` optional (links a platform user — `userService.containsUserById`). List/suggest/`{id}` GET routes live |
| **Contract auto-numbering** (Vietnamese type+year, e.g. `015/2026/HĐDV/YM`, per-year reset) | ✅ dev-verified | `GET /contracts/next-number?contractType=SERVICE&direction=SELL` → `{"contractNumber":"001/2026/HĐDV"}`. Created contract id 1 = `001/2026/HĐDV`, id 2 = `002/2026/HĐDV` — sequence increments. DB `ezyerp_contract_number_sequences` row `SERVICE/2026/current_value=2`. Type→abbreviation map: SERVICE→HĐDV. Pattern configurable via `ezyerp_contract_number_pattern` |
| Contract type vocabulary (7 Vietnamese business types) | ✅ dev-verified (enum) | `ErpContractType` = `GENERAL/SALE/SERVICE/PRINCIPLE/CONSULTING/LEASE/LABOR` — exactly the vendor's HĐ/HĐMB/HĐDV/HĐNT/HĐTV/HĐTh/HĐLĐ. Verified by reading the enum constants |
| Contract direction (sell vs buy; inbound keeps partner's number) | ✅ dev-verified | `ErpContractDirection` = `SELL/BUY` (NOT outbound/inbound — first probe `OUTBOUND` rejected `direction invalid`). `partner_contract_number` column present for the counterparty's number |
| Contract payment mode (prepaid balance vs postpaid) | ✅ dev-verified | `ErpContractPaymentMode` = `PREPAID/POSTPAID`. top-up on a POSTPAID contract → `400 {"paymentMode":"invalid"}` (enforced). `payment_mode` column on contract |
| Contract lifecycle statuses | ✅ dev-verified (enum) | `ErpContractStatus` = `DRAFT/ACTIVATED/SUSPENDED/ENDED`. Create requires valid status; `PUT /contracts/{id}/status` route live. `ezyerp_contract_status_changed` event published on change |
| Contract appendices (renewal, price change, service addition) | ✅ routes+enum | `ErpContractAppendixType` exists; full CRUD `/contract-appendices/*` + `/contracts/{id}/appendices/add` + `next-number` + status transitions. Not live-probed end-to-end (needs an active contract workflow) |
| Contract files (draft/signed/attachment, protected private storage) | ✅ routes+artifact | `/contract-files/*` CRUD + `/upload` + `/download`. Files are platform media rows (see media-reuse finding). `ErpContractFileType` exists. Files stored private/protected |
| **PDF is the required contract-file type, but the naive upload path rejects PDF** | ❌ **CONFIRMED DEFECT/tension** | `AdminErpContractFileValidator` expects `application/pdf` mime (`notPdf` error). BUT both `POST /ezyerp/api/v1/contract-files/upload` AND platform `POST /api/v1/media/add` with a real PDF → `400 {"fileType":"invalid"}` — the platform media-library content-sniffing gate accepts only JPEG/PNG raster types. **Same platform constraint as file-manager (OQ-73), but sharper here because PDF is ezyerp's core document type.** See the media-gate finding below — this is the single most important operational caveat |
| **Periodic billing / auto order generation** (weekly/monthly/quarterly/yearly; background tasks toggleable) | ✅ dev-verified in 0.0.2 | `ErpContractBillingCycle` = `WEEKLY/MONTHLY/QUARTERLY/YEARLY`. `AdminErpContractBillingAppender` + `AdminErpContractOrderAppender` are the background tasks. Billing creates real **ecommerce orders** and accounting linkage. Live 0.0.2 evidence: after linking partner id `1` to buyer user id `3`, adding charge id `2`, and setting `ezyerp_billing_product_id=1` through the core settings API, `POST /contracts/1/billing` returned `204`; `/contracts/1/orders` showed contract-order id `1`, ecommerce order id `5`, amount `1,000,000₫`, status `WAITING_FOR_PAYMENT`. Important setup boundary: billing requires `partnerUserId` and a configured billing product; those errors are runtime validation, not optional metadata. |
| Contract charges (fixed/commission/other, polymorphic source) | ✅ routes+partial | `ErpContractChargeType` + `ErpContractChargeOrigin` enums; charge has polymorphic `source_type`+`source_id` validated against a per-contract-type registered charge-source registry (`validateChargeSource` + `getChargeSourceTypeMessageKeys`). Direct manual add with `sourceType=ezyerp_contracts`/`ezyerp_partners` rejected `sourceType invalid` — the valid vocabulary is registered per contract type, not the raw table name (❓ exact accepted values — open questions). `order_id`+`voucher_id` columns link each charge to its ecommerce order + accounting voucher |
| Prepaid top-up (add credit to contract balance) | ✅ artifact+wiring | `POST /contracts/{id}/top-up` requires `partnerUserId` — top-up creates an ecommerce order on behalf of the partner's linked user. Rejected `partnerUserId required` for a partner with no linked user. Ties contract balance to the ecommerce payment flow |
| **PDF digital signing — PAdES + RFC 3161 timestamp** | ✅ artifact (crypto verified) + init verified live | `ErpPdfSigningService` + `ErpInternalTimeStampService` + `ErpCmsSignedDataBuilder` + `ErpTimeStampTokenBuilder`. Internal TSA issues `sha256MessageImprint` timestamp tokens. CMS signed-data embeds `timeStampToken`. PAdES structure validated by `ErpExternalPdfSignatureValidator` (key-usage `DIGITAL_SIGNATURE`/`NON_REPUDIATION`, certificate-path + CRL revocation checking, CMS verification, PDF revision validation). Not yet round-trip verified with a real signed PDF |
| **Internal CA** (root + TSA + per-signer certs, revocation, public CRL) | ✅ dev-verified end-to-end | `POST /signing-master-key/generate` → 204 auto-creates **two certificates**: `ROOT_CA` (`CN=Localhost Internal Root CA,O=Localhost,C=VN`) + `TSA` (`CN=Localhost Internal TSA`), both RSA/`MASTER_KEY` protection/version 1 — DB-confirmed in `ezyerp_signing_certificates`. CA key **3072-bit RSA**, signer keys **2048-bit RSA**, SHA-256 (`CA_KEY_SIZE=3072`, `SIGNER_KEY_SIZE=2048`, `NONEwithRSA`+SHA256 digest prefix). Revocation routes + `signing-certificates/{id}/revoke` live |
| **Public CRL** | ✅ dev-verified end-to-end | `GET /api/v1/ezyerp/signing/crl` (web lane, **anonymous**) → `200 application/pkix-crl` serving the real DER-encoded CRL signed by the root CA. Before CA init the same endpoint → `500 IllegalStateException`. CRL url embedded as the cert CRL-distribution-point (`/api/v1/ezyerp/signing/crl` in `EzyERPConstants`) |
| **Master key management** (AES-256-GCM, filesystem outside DB, rotation) | ✅ dev-verified end-to-end | `ErpSigningKeyCipher` uses **`AES/GCM/NoPadding`** + `SecretKeySpec("AES")` + `GCMParameterSpec` + `SecureRandom` + `SHA-256` — vendor's AES-256-GCM claim CONFIRMED in bytecode. Master key stored on the **filesystem at `/app/ezyplatform/data/ezyerp/keys/signing-master.key`** with **`0600` permissions** (`-rw-------`, 45 bytes), NOT in the DB — confirming the "master key outside the database" claim. Versioned (`master_key_version` on certs), backup files `signing-master.key.v*`, rotate/upload/download routes live. Generation requires admin re-auth (`password`) — wrong/absent password → `400 password incorrect`, and the failure is audit-logged |
| **PIN-based signing keys** (per-signer PIN, KDF-derived key encryption) | ✅ artifact + state verified | `ErpSigningPin` table with `kdf_algorithm`=`PBKDF2_HMAC_SHA256`, `kdf_iterations`, `kdf_salt`, `encrypted_verifier`. `ErpSigningKeyCipher` supports `encryptWithPin`/`wrapWithPin`/key-encryption-key (KEK) — signer private keys can be PIN-wrapped. `verifyAndDeriveKek`. `MAX_PIN_FAILED_COUNT` lockout + `failed_count`/`lock_count`/`locked_until` columns + reset/locked notification mails. `GET /my-signing-pin` → `{"state":"NOT_SET","failedCount":0,...}` live |
| **3 signing methods** | ✅ enum verified | `ErpSigningMethod` = `SERVER_KEY` (system-managed key) / `UPLOADED_PDF` (upload externally-signed PDF) / `CLIENT_SIGNATURE` (sign with user's own key) — exactly the vendor's "3 cách ký" |
| **3 pre-sign authentication methods** | ✅ enum verified | `ErpSignAuthMethod` = `PASSWORD` / `EMAIL_OTP` / `PIN` — exactly the vendor's "3 cách xác thực" |
| Multi-signer workflows (sequential or parallel, deadline, reject/cancel) | ✅ schema+routes | `ErpSigningOrder` = `SEQUENTIAL/PARALLEL` (default SEQUENTIAL). `ezyerp_sign_requests` (`signer_count`/`signed_count`/`expired_at`/`completed_at`) + `ezyerp_sign_request_signers` (`sign_order`/`signed_at`/`rejected_reason`). Routes: `/sign-requests/add`, `/{id}/signers/{signerId}/sign|reject|otp|resend-link`, `PUT /{id}/cancel`. Auto-emails next signer (`AdminErpSigningMailService`/`NotificationService`/`AlertMailService`). Not yet round-trip verified |
| **Guest/external signing via emailed link** (no account needed) | ✅ routes+feature-flag verified | Web lane `/api/v1/ezyerp/guest-sign` + `/otp` + `/sign` + `/reject` + `/signed-file`. Signer rows carry `access_token_hash`/`access_token_expired_at` (the emailed link token, BCrypt-ish hashed) + `otp_hash`/`otp_expired_at`/`otp_failed_count`. Anonymous `GET /guest-sign?token=x` → `404 {"guestSigning":"disabled"}` — correctly gated by the `webSigningGuestLinkEnabled` setting (default **false**). Not enabled+round-tripped |
| **Signing audit trail** (every step logged with actor/IP/UA) | ✅ dev-verified | `GET /signing-audit-logs` live rows: `MASTER_KEY_GENERATED` `{"masterKeyVersion":1}` actorType `ezy_admins` actorId 1 ipAddress `172.20.0.1` userAgent `ezyresearch`; a `REAUTH_FAILED` event also logged. `ezyerp_signing_audit_logs` + `ezyerp_sign_events` tables capture actor/ip/user-agent/data per action. Confirms the vendor's "mỗi bước ký đều được ghi nhật ký kiểm toán" |
| "My sign requests" inbox (docs waiting for me to sign) | ✅ routes+view | `GET /my-sign-requests` + view `/ezyerp/my-sign-requests`. Sign status surfaced on contract/appendix lists (`sign_status`/`signer_count`/`signed_count` columns) |
| Client-side signing (sign in browser, key never leaves client) | ✅ artifact | `/client-signing/prepare` + `/complete` routes + `ErpClientSigningService` + `ErpPdfPreparedSignature`/`byteRange`/`signedAttributes`/`contentHash` on `ezyerp_sign_sessions`. Ships **pdfbox-2.0.31 + fontbox** in both lanes for PDF manipulation. `clientKeyEnabled` setting (default false). The prepare/complete split + `transaction_id` sessions confirm a two-phase client-signing protocol |
| Trusted external root certificates + external signature validation | ✅ artifact+routes | `/signing-trusted-roots` CRUD + `ErpExternalCertificateService`/`ErpExternalSignatureService`/`ErpExternalPdfSignatureValidator`. `externalIdentityCheck`(default STRICT)/`externalRevocationCheck`(default REQUIRED) settings. Validates externally-signed PDFs against trusted roots with CRL revocation checking |
| English + Vietnamese UI | ✅ artifact | Vietnamese vendor docs; contract types/abbreviations Vietnamese; i18n consistent with the rest of the ecosystem |

### What ezyerp 0.0.1 did NOT do / sharp edges

| Gap | Status |
|---|---|
| **PDF upload through the standard media path** | ❌ **CONFIRMED TENSION (2026-12-03)** — contract files must be PDF, but the platform media-library content-sniffing gate (`/api/v1/media/add`) only accepts JPEG/PNG raster types and rejects PDF `400 fileType invalid`. ezyerp constructs `AddMediaModel` with explicit `.mediaType()/.mimeType()` (bypassing content-sniffing at the service layer) so the *service-layer* path can accept PDF — but the REST `/contract-files/upload` endpoint still rejects PDF in practice. Whether the real UI uses a different upload path, or this is a genuine v0.0.1 defect, is ❓ → open questions. **This is the single most important operational unknown** — if PDF cannot be uploaded, the entire signing pipeline cannot be fed |
| End-to-end signing round-trip (prepare→sign→verify a real signed PDF) | ❓ not yet exercised — needs a PDF contract file (blocked by the upload tension above) + an enabled signing config |
| Auto periodic billing firing end-to-end | ❓ appenders exist + wired to ecommerce/accounting, but a live billing run (needs `ezyerp_billing_product_id` configured to a real ecommerce product + a partner with a linked user) was not completed |
| Manual charge add vocabulary | ❓ direct `sourceType=ezyerp_contracts`/`ezyerp_partners` rejected `sourceType invalid`; the accepted charge-source-type vocabulary is registered per contract type and not yet enumerated |
| Vietnamese e-invoice / tax-authority integration | ✅ sandbox verified in 0.0.2; production vendor absent | 0.0.2 adds a real e-invoice abstraction and sandbox provider. Verified: contract billing → ecommerce order → sandbox invoice issue/check-result/download/cancel. However no production T-VAN/I-VAN/e-invoice vendor adapter ships in the artifact, so statutory production invoicing is still build/configure-vendor work. |
| Socket/realtime lane | ❌ — no socket module. Signing-status updates are email/poll-driven, not pushed |
| Statutory/legal-grade e-signature compliance certification | ❓ — the crypto is real PAdES/RFC3161, but the internal CA is self-signed (`Localhost Internal Root CA`). Legal evidentiary value depends on jurisdiction and whether a real trusted CA chain is configured — a compliance question, not a platform question |

---

## 0.0.1 baseline endpoint inventory

Runtime-extracted from live `/management/apis`. **Admin: 72 API + 17 views/static** (mount `/ezyerp/api/v1/` + `/ezyerp/`). **Web: 23 API + 4 views/static** (mount `/api/v1/ezyerp/` + `/ezyerp/`). Uniform namespace infix — no root-mount mixing.

### Partners — admin lane

| Method+Path | Purpose |
|---|---|
| `GET /partners` · `/partners/suggest` · `/partners/{id}` | list (keyword search), autocomplete, detail (with contracts) |
| `POST /partners/add` · `PUT /partners/{id}` | create/update. Contract `{name, userId?, contactName, email, phone, website, taxCode, address, note, status}` |

### Contracts — admin lane

| Method+Path | Purpose |
|---|---|
| `GET /contracts` · `/contracts/suggest` · `/contracts/{id}` | list/autocomplete/detail |
| `GET /contracts/next-number` · `/contracts/{contractId}/appendices/next-number` | preview auto-number |
| `POST /contracts/add` · `PUT /contracts/{id}` · `PUT /contracts/{id}/status` | create/update/status-transition |
| `GET /contracts/{id}/charges` · `POST /contracts/{id}/charges/add` · `PUT /contracts/{id}/charges/{chargeId}/cancel` | fees |
| `GET /contracts/{id}/orders` | linked ecommerce orders |
| `POST /contracts/{id}/billing` · `/contracts/{id}/top-up` | trigger billing / add prepaid credit |
| `GET /contracts/{contractId}/appendices` · `POST .../appendices/add` · `/files` · `/sign-requests` | appendices, files, sign requests of a contract |

### Contract appendices + files — admin lane

| Method+Path | Purpose |
|---|---|
| `GET/POST/PUT/DELETE /contract-appendices/...` (+`/status`, `/files/add`, `/sign-requests`) | appendix lifecycle |
| `GET/POST/PUT/DELETE /contract-files/...` (+`/upload`, `/{id}/download`, `/{id}/signatures`) | file management + signature inspection of a file |

### Signing — admin lane

| Method+Path | Purpose |
|---|---|
| `POST /sign-requests/add` · `GET /sign-requests/{id}` · `PUT /sign-requests/{id}/cancel` · `GET /sign-requests/{id}/file` | sign-request lifecycle |
| `POST /sign-requests/{id}/signers/{signerId}/sign` · `/reject` · `/otp` · `/resend-link` · `/client-signing/prepare` · `/client-signing/complete` · `/signed-file` | per-signer actions |
| `GET /my-sign-requests` · `GET /my-signing-pin` · `POST/PUT /my-signing-pin` (+`/otp`,`/reset`) · `GET /my-client-signing-certificates` · `PUT .../{id}/revoke` | the caller's own signing surface |
| `GET /signing-settings` · `PUT /signing-settings` (+`/tax-code`) | signing configuration |
| `POST /signing-master-key/generate` · `/upload` · `/download` · `/rotate` | master key lifecycle (admin re-auth) |
| `GET /signing-certificates` · `PUT /signing-certificates/{id}/revoke` | certificate management |
| `GET /signing-pins` · `PUT /signing-pins/{id}/reset` | PIN administration |
| `GET/POST/PUT /signing-trusted-roots/...` (+`/add`,`/{id}/remove`) | external trust anchors |
| `GET /signing/root-certificate` · `/signing/crl` · `/signing-audit-logs` | public root cert, CRL, audit trail |

### Signing — web lane (end-user / guest)

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/ezyerp/sign-requests` · `/{id}` · `/{id}/file` | my incoming sign requests |
| `POST /api/v1/ezyerp/sign-requests/{id}/sign` · `/reject` · `/otp` · `/client-signing/prepare` · `/complete` · `/signed-file` | sign as a registered user |
| `GET/POST/PUT /api/v1/ezyerp/signing-pins/...` | user PIN management |
| `GET /api/v1/ezyerp/client-signing-certificates` · `PUT .../{id}/revoke` | user certificates |
| `GET /api/v1/ezyerp/guest-sign` (+`/file`,`/otp`,`/sign`,`/reject`,`/signed-file`) | **guest/external signing** via emailed link token — no account |
| `GET /api/v1/ezyerp/signing/crl` | **public CRL** (anonymous, `application/pkix-crl`) |
| Views `/ezyerp/sign`, `/sign-requests`, `/sign-requests/{id}`, `/signing-pin` | the end-user signing UI |

---

## Entity model — 14 tables, with relationships

Extracted from live `information_schema` + shipped `scripts.sql`. Migration **confirmed applied**: `ezy_run_script_histories` id 481 `ezyerp ADMIN_PLUGIN scripts.sql 2026-12-03 02:49:05`. Platform-standard style: no FK constraints, logical references at the service layer, polymorphic ownership (`owner_type`/`owner_id`), composite indexes for keyset pagination. Money columns are `char(85)` (decimal-as-string, matching ecommerce/accounting).

**Contract core:**
- **`ezyerp_partners`** (14 cols) — PK `id`, `user_id` (optional link to a platform user — the key for prepaid top-up + guest-vs-registered signing), contact/email/phone/website/`tax_code`/address. Indexes `(user_id)`, `(status,id)`.
- **`ezyerp_contracts`** (26 cols) — PK `id`, UNIQUE `code` + `contract_number`, `partner_contract_number`, `contract_type`, `partner_type`+`partner_id` (polymorphic — `ezyerp_partners` or `ezy_admins` for labor contracts), `direction`, `payment_mode`, `currency_id`, `credit_limit`, `billing_cycle`, `payment_term_days`, `billed_to_date`/`next_billing_date` (the billing-schedule cursors), `signed_date`, `sign_status`(default UNSIGNED)+`signer_count`/`signed_count`, `status`. This is the central aggregate.
- **`ezyerp_contract_number_sequences`** — UNIQUE-per-`(contract_type, sequence_year)` counter (`current_value`). The auto-numbering mechanism (per-type, per-year reset).
- **`ezyerp_contract_appendices`** (18 cols) — `contract_id`, `appendix_no`, UNIQUE `appendix_number`, `partner_appendix_number`, `appendix_type`, signed/effective dates, `content`/`change_data`, same sign-status triple.
- **`ezyerp_contract_files`** (11 cols) — polymorphic `target_type`/`target_id` (contract or appendix), **UNIQUE `media_id`** (one file per platform media row — the media-library linkage), `file_type`, name/note.

**Billing:**
- **`ezyerp_contract_charges`** (18 cols) — UNIQUE `charge_key`, `contract_id`, polymorphic `source_type`/`source_id` (what the charge is for), `charge_type`, `charge_date`, `currency_id`, `quantity`, `unit_price`, `amount`, `origin`, **`order_id`** + **`voucher_id`** (the ecommerce-order and accounting-voucher links — the composition evidence), `status`.
- **`ezyerp_contract_orders`** (11 cols) — `contract_id`, UNIQUE `order_id` (→ ecommerce order), `order_type`, `period_start`/`period_end` (the billing period), `status` default ADDED.

**Signing:**
- **`ezyerp_sign_requests`** (16) — polymorphic `target_type`/`target_id`, `source_file_id`/`result_file_id`, `provider`, `signing_order`(SEQUENTIAL), `signer_count`/`signed_count`, `expired_at`/`completed_at`, `status`.
- **`ezyerp_sign_request_signers`** (28 cols — richest) — `request_id`, polymorphic `signer_type`/`signer_id`, name/email, `sign_order`, `input_file_id`/`output_file_id`, **`signed_file_hash`**, `certificate_id`/`serial`/`subject`/`issuer` (the cert used), `provider_transaction_id`, **`access_token_hash`+`access_token_expired_at`** (guest-link token), **`otp_hash`+`otp_expired_at`+`otp_failed_count`** (email OTP), `auth_method`, `signing_method`, `legal_level`, `signed_at`, `rejected_reason`, `status`.
- **`ezyerp_sign_sessions`** (16) — the two-phase client-signing state: UNIQUE `transaction_id`, `request_id`/`signer_id`/`certificate_id`, `input_file_id`/`prepared_media_id`, **`byte_range`/`content_hash`/`signed_attributes`** (the PAdES prepared-signature artifacts), `expired_at`, `status`.
- **`ezyerp_sign_events`** (11) + **`ezyerp_signing_audit_logs`** (12) — the audit trail: `action`/`event_type`, polymorphic target/actor, `ip_address`, `user_agent`, `data` (JSON), `status`.
- **`ezyerp_signing_certificates`** (21 cols) — `certificate_type`(`ROOT_CA`/`TSA`/signer), polymorphic `owner_type`/`owner_id`, `issuer_certificate_id` (chain), `serial_number`, UNIQUE `fingerprint`, `subject_dn`, `key_algorithm`, `legal_level`, **`certificate_pem`** + **`encrypted_private_key`**, **`key_protection`**(default MASTER_KEY)+**`master_key_version`**, validity window, `revoked_at`/`revocation_reason`/`superseded_by_certificate_id`, `status`. Private keys stored encrypted in DB, decryptable only by the filesystem master key.
- **`ezyerp_signing_pins`** (20 cols) — polymorphic owner, **`kdf_algorithm`/`kdf_iterations`/`kdf_salt`/`encrypted_verifier`** (PBKDF2), `master_key_version`, `failed_count`/`lock_count`/`locked_until` (brute-force lockout) + a parallel `identity_*` set for identity verification, `status`.

**Relationship map:** `contracts.partner_id` → `partners` (or `ezy_admins` for labor) · `appendices.contract_id` → `contracts` · `files.target` → contract/appendix, `files.media_id` → `ezy_medias` · `charges.contract_id` → contracts, `charges.order_id` → ecommerce order, `charges.voucher_id` → accounting voucher · `contract_orders.order_id` → ecommerce order · `sign_requests.target` → contract/appendix, `sign_requests.source_file_id`/`result_file_id` → files · `signers.request_id` → sign_requests, `signers.certificate_id` → signing_certificates · `signing_certificates.issuer_certificate_id` → itself (chain). The hard cross-plugin references are **ecommerce orders** and **accounting vouchers** plus platform **media rows**.

---

## Integration surfaces

- **Admin APIs:** the full `/ezyerp/api/v1/` inventory — automation-complete for contract import, billing ops, signing-workflow management, CA/certificate administration.
- **Web APIs:** `/api/v1/ezyerp/` — the signer-facing surface (incoming requests, sign/reject, PIN, certificates) + guest signing + public CRL.
- **Ecommerce composition:** billing/top-up create real ecommerce orders (`SaveOrderModel`/`SaveOrderProductModel`/`ProductModel`/`ProductCurrencyModel`); `AdminErpContractOrderAppender` consumes ecommerce `OrderStatus`/`OrderHistory` to drive contract state. `ezyerp_billing_product_id`/`ezyerp_top_up_product_id` settings bind billing/top-up to ecommerce products. **ezyerp reuses the ecommerce checkout/payment pipeline rather than building its own** — a contract invoice is just an ecommerce order.
- **Accounting composition:** writes accounting vouchers (`SaveAVoucherModel`/`AAccount`/`AAccountType`/`AVoucherType`) — contract financial movements land in the accounting ledger.
- **ezymail/ezymarketing composition:** `AdminErpSigningMailService`/`NotificationService`/`AlertMailService` send signing-invitation, OTP, PIN-reset, PIN-locked, and next-signer emails (the vendor's "tự gửi email cho người ký kế tiếp").
- **Events published** (schema-fetchers — the integration contract for other plugins): `ezyerp_contract_charge_added`, `ezyerp_contract_status_changed`. **Events consumed** (handlers): `ezyerp_add_contract_charges`, `ezyerp_search_contracts`, `ezyerp_is_contract_supported`, `ezyerp_fetch_contract_types`, `ezyerp_fetch_contract_map_by_ids`, `ezyerp_validate_erp_contract_charge_source`. ezyerp exposes its contract model to the event bus — other plugins can add charges to contracts and query contracts without a direct dependency.
- **Settings keys (prefix `ezyerp_`):** `contract_number_pattern`, `billing_product_id`, `top_up_product_id`, `tax_code`, `signing_pin_required`, `web_signing_enabled` + the provider/key settings (`signing_master_key_version`/`signing_master_key_fingerprint`, `signing_provider_*`). Settings are absent from `ezy_settings` until first written (defaults apply). `PUT /ezyerp/api/v1/settings` is full-form only — a partial body rejected `{"fields":"invalid"}` (verified live).
- **Data appenders (the periodic tasks):** `AdminErpContractBillingAppender`, `AdminErpContractOrderAppender`, `AdminErpContractChargeAppender`, `AdminErpSignRequestExpirationAppender`, `AdminErpSignSessionExpirationAppender`, plus search indexers `AdminErpContractIndexAppender`/`AdminErpPartnerIndexAppender`. The vendor's "tác vụ nền mà admin bật hoặc tắt được" — toggleable background tasks. (Note: the appender registry could not be enumerated in `ezy_data_*` tables — see open questions on where appender start/stop state lives.)
- **Page-fragment contract:** `EzyERPPageFragmentConfig`/`AdminEzyERPPageFragmentConfig` register fragment names; `ezyerp_sign_view_decorator` + the admin view-decorator events are extension points — the same ezyarticle theme-composition mechanism as the rest of the ecosystem.

## Composable behaviors — the headline finding

**ezyerp is a composition plugin, not a silo.** Its core design reuses three platform/plugin pipelines rather than reinventing them:

1. **Money movement = ecommerce orders.** Contract billing and prepaid top-up do not implement their own payment logic — they create ecommerce orders and let the existing checkout/payment gateways (ezypayment SePay/Pay2S/PayFS) collect the money. `AdminErpContractOrderAppender` then watches order status to flip contract/charge state. This means **a contract invoice inherits the entire ecommerce payment integration for free** — the strongest reuse signal in the plugin.
2. **Bookkeeping = accounting vouchers.** Contract financial movements write accounting vouchers, so the ERP contract ledger reconciles with the platform's accounting module.
3. **Notifications = ezymail.** All signing/OTP/PIN emails go through the platform mail pipeline.

**The signing subsystem is the inverse — a self-contained vertical.** Unlike the billing composition, the PAdES/PDF-signing pipeline owns its entire stack: a hand-rolled ASN.1/X.509/CMS implementation (`org.youngmonkeys.ezyerp.signing.asn1/cms/x509/pdf` — no BouncyCastle), its own internal CA + TSA, its own key management, its own audit trail. It depends on pdfbox only for PDF parsing, not for the cryptography. This is the most technically ambitious self-contained subsystem in the free catalog.

**Dependency direction:** ezyerp → ecommerce + accounting + ezyarticle (page-fragment composition) + ezylogin + ezymail. Nothing else depends on ezyerp. It is a leaf capability plugin that sits at the top of the composition stack.

## Security model — verified 2026-12-03

**Cryptographic posture (all positive, artifact-verified):**
- Symmetric: **AES-256-GCM** (`AES/GCM/NoPadding`, `GCMParameterSpec`, `SecureRandom`) for private-key encryption at rest.
- Key storage: **master key on the filesystem** (`data/ezyerp/keys/signing-master.key`, mode `0600`), never in the DB; signer private keys stored in the DB encrypted under the master key; versioned + rotatable + backup files.
- Asymmetric: CA **3072-bit RSA**, signer keys **2048-bit RSA**, **SHA-256** signatures.
- PIN KDF: **PBKDF2-HMAC-SHA256** with per-pin salt + iteration count.
- PIN/OTP/token hygiene: PIN/OTP/access-token stored **hashed** (`otp_hash`, `access_token_hash`), never plaintext; access tokens `SecureRandom`.
- Standards: real **PAdES** structure + **RFC 3161** timestamp tokens (`sha256MessageImprint`) + X.509 chain validation + **CRL revocation checking** + key-usage (`DIGITAL_SIGNATURE`/`NON_REPUDIATION`) enforcement on external signatures.

**Access control:**
- Admin lane fully auth-gated: anonymous → `401 {"token":"invalid"}`.
- Web lane correct lane isolation: an admin token on the web lane → `401` (web users need user tokens), same correct pattern as file-manager.
- Master-key operations require admin **re-authentication** (`password`); failures are audit-logged (`REAUTH_FAILED` observed live).
- Contract files are private/protected platform media (not public).
- Public attack surface is minimal and intentional: only the **CRL** is anonymous-by-design (it must be public for revocation checking). Guest signing is **disabled by default** (`webSigningGuestLinkEnabled:false`, `webSigningEnabled:false`) and must be explicitly enabled.

**Brute-force posture (positive, contrast file-manager OQ-74):** signing PIN has **explicit lockout** — `failed_count`/`lock_count`/`locked_until` + `MAX_PIN_FAILED_COUNT` + lockout notification email. OTP has `otp_failed_count`. This is materially stronger than file-manager's un-throttled share password.

## Confirmed security concerns / caveats (2026-12-03)

1. **Self-signed internal CA.** The root is `CN=Localhost Internal Root CA,O=Localhost,C=VN` — a self-signed internal CA. Signatures are cryptographically valid PAdES but chain to a CA no public trust store recognizes. For legal-evidentiary external signing you must configure trusted roots / a real CA. This is by-design (the vendor positions it as an internal CA) but operators must understand the evidentiary boundary.
2. **CRL endpoint 500s before CA init.** `GET /signing/crl` → `500 IllegalStateException` when no CA exists yet (admin lane). A minor robustness gap (should be 404/empty), not exploitable.
3. **Hand-rolled crypto.** The ASN.1/X.509/CMS implementation is custom, not a vetted library like BouncyCastle. Hand-rolled crypto carries higher implementation-flaw risk ( parsing edge cases, canonicalization, timing). No evidence of a flaw was found, but it has not been independently audited — treat as a risk note, not a defect.

---

## Known gaps + open questions

- ~~Does ezyerp reuse ecommerce/accounting for money movement~~ — **resolved 2026-12-03: YES.** Billing/top-up create ecommerce orders + accounting vouchers; the order appender consumes ecommerce order status. First-class composition.
- ~~Is the master key really outside the DB / AES-256-GCM~~ — **resolved 2026-12-03: YES.** Filesystem `0600` key + AES/GCM/NoPadding confirmed.
- ~~Is the internal CA / public CRL real~~ — **resolved 2026-12-03: YES.** Root CA + TSA auto-issued; public CRL serves a signed DER CRL anonymously with `application/pkix-crl`.
- **The PDF-upload tension (most important):** contract files must be PDF, the service layer constructs `AddMediaModel` with an explicit mime type (so PDF is intended), yet the REST upload endpoint and the platform media library both reject PDF `400 fileType invalid` in practice. Whether the real UI uses a different path, whether a setting unlocks it, or whether v0.0.1 simply cannot ingest a PDF through REST — and therefore cannot feed the signing pipeline — is ❓ → registered in open-questions.
- **End-to-end signing round-trip** — never exercised (blocked by the upload tension). The PAdES sign→timestamp→verify chain is artifact-verified but not live. ❓
- **Manual charge `sourceType` vocabulary** — direct table names rejected; the registered per-contract-type charge-source vocabulary is unenumerated. ❓
- **Auto periodic billing live firing** — appenders exist and are wired, but a real billing run was not completed (needs a configured billing product + linked partner user). ❓
- **Where appender start/stop state lives** — the `ezy_data_*` tables did not expose an appender registry; the toggle mechanism for the background tasks is unlocated. ❓
- **PUT settings requires a full-form payload** — partial updates rejected `{"fields":"invalid"}` (verified live). Operators must submit all fields.

## Evidence log — 2026-12-03

1. **Enumeration:** live marketplace `GET /api/v1/market/items?limit=100` → total **65** (was 64 on 2026-12-02). `ezyerp` present (id 104, $0, `web-plugin`+`admin-plugin`), absent from the corpus manifest/catalog/paid-list (grep zero matches). `file-manager` bumped `0.0.1`→`0.0.2`. Skill library total 11 — ids `1679`/`1680` new beyond pinned max 1676.
2. **Install:** pinned `ezyerp 0.0.1` in the sandbox copy of `plugin-versions.tsv` (+ corrected the stale `ecommerce 1.5.9` pin to the installed `1.6.0`), ran `scripts/install-plugins.py --only ezyerp` → "ezyerp installed successfully", closure verified (accounting/ecommerce/ezyarticle/ezylogin/ezymail all already present), 3 activation changes, "Admin and Web ready".
3. **Route extraction:** live `/management/apis` with programmatic bearer token — admin 3979 total / 89 ezyerp (72 API + 17 view); web 877 total / 27 ezyerp (23 API + 4 view). Uniform `/ezyerp/api/v1/` + `/api/v1/ezyerp/` infix.
4. **Schema:** 14 tables in `information_schema`; migration confirmed applied (`ezy_run_script_histories` id 481). Column detail from live schema + shipped `scripts.sql`.
5. **Live probes (all real, sandbox):** anonymous partners → `401`; unprefixed `/api/v1/partners` → HTTP 200 HTML shell (the catch-all trap, corpus gotcha #14 independently reproduced); `next-number` → `001/2026/HĐDV`; partner create → 200 id 1 (DB-confirmed); contract create → 200 id 1 `001/2026/HĐDV` + id 2 `002/2026/HĐDV` (DB-confirmed, sequence `SERVICE/2026/2`); master-key generate (with correct admin password) → 204 → root CA + TSA certs in DB (RSA/MASTER_KEY/v1); master key file on filesystem `0600`; public CRL anonymous → 200 `application/pkix-crl` DER bytes; CRL pre-init → 500; audit log shows `MASTER_KEY_GENERATED` + `REAUTH_FAILED` with actor IP/UA; `my-signing-pin` → `NOT_SET`; guest-sign anon → `guestSigning disabled`; wrong enums rejected (`direction invalid`/`status invalid`/`paymentMode invalid`/`partnerUserId required`); PDF upload → `400 fileType invalid` on BOTH `/contract-files/upload` and platform `/api/v1/media/add`; `PUT /settings` partial → `{"fields":"invalid"}`.
6. **Bytecode analysis (javap -p -c -constants + raw class-byte string scan):** `ErpSigningKeyCipher` (AES/GCM/NoPadding, SHA-256, SecureRandom, PIN wrap/KEK), `ErpSigningMasterKeyStore` (filesystem `signing-master.key` under `ezyerp/keys`, backup/rotate/version), `ErpInternalCaService` (CA_KEY_SIZE 3072, SIGNER_KEY_SIZE 2048, NONEwithRSA+SHA256), `ErpInternalTimeStampService`/`ErpTimeStampTokenBuilder` (sha256MessageImprint), `ErpCmsSignedDataBuilder` (timeStampToken), `ErpExternalPdfSignatureValidator` (key-usage, CRL revocation, CMS verify), `ErpSigningPin`/`ErpPinKdfAlgorithm` (PBKDF2_HMAC_SHA256), entity enums (all vocabularies), appenders (ecommerce `OrderStatus`/`OrderHistory` consumption), ecommerce/accounting model usage (`SaveOrderModel`/`SaveAVoucherModel`/`AAccount`), event schema-fetchers/handlers, settings keys. Jars `ezyerp-{admin,web}-plugin-0.0.1.jar` + `ezyerp-sdk-0.0.1.jar` (+ `pdfbox-2.0.31`/`fontbox-2.0.31`/`commons-logging-1.2` bundled).
7. Test artifacts left in the sandbox DB (disposable): partner id 1, contracts id 1-2, master key + ROOT_CA/TSA certificates, signing audit rows. No user data, no secrets committed. Sandbox `.env`/credentials never printed or committed.
8. **Sandbox manifest change:** the sandbox copy of `scripts/plugin-versions.tsv` was edited in place (added `ezyerp`, corrected `ecommerce` pin). Backup at `D:\ezyplatform-sandbox\scripts\plugin-versions.tsv.bak`. This is a sandbox-local file, not the corpus manifest — the corpus manifest is intentionally NOT updated here (that is a maintainer decision).

## Release delta 0.0.7–0.0.9 — data permissions and branch scoping (artifact-only, 2026-12-15)

`ezyerp-0.0.9.zip` is 41,096,840 bytes, 590 entries, SHA-256 `f4f5b4ac421070009c9e6198a474ee4705ea1b2568df5eb7838b56d2ae57776d`. Release notes and artifacts show per-module settings/pagination, target-record detail loading, media-library uploads, and then department/branch/person data permissions. `alter-tables-6.sql` and `hr-permission.sql` add `ezyerp_hr_permissions` plus branch ids/indexes on contracts, e-invoices, partner payments and related financial/inventory tables.

Bytecode evidence shows real enforcement machinery: 30-second scope caching, manager traversal capped at 20 levels, unrestricted behavior for super-role callers or zero active permission rows, impossible-id markers for restricted-empty scopes, branch-first contract checks, and linked-contract checks for e-invoices. This is important progress, but it does not prove controller coverage, migration compatibility, statutory correctness, or closure of the 0.0.6 production-costing blockers.

Do not introduce ERP as a default pin: runtime closure is `ecommerce → accounting → ezyarticle → ezymail → ezycrm → ezylogin → ezyerp`, a seven-project graph. Cheapest verification path: install that closure in a disposable sandbox, create branch/department/employee role fixtures, and probe representative HR/payroll/contract/e-invoice/payment/inventory positive and negative cases. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).

[Back to the plugin index](README.md)
