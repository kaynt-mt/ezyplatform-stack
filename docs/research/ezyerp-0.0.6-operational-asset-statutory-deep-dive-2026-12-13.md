# EzyERP operational-asset expansion deep-dive — release delta, migration, runtime lifecycle, and TT99 boundary

**Status:** DONE_WITH_CONCERNS (parent-only)  
**Date:** 2026-12-13  
**Versions compared:** `ezyerp 0.0.4`, `0.0.5`, `0.0.6` marketplace zips  
**Method:** exact ZIP/class/SQL hashes, bytecode decompilation, route/feature census, scratch MySQL SQL rehearsal, disposable-sandbox runtime fixtures, exact TT99/2025 text comparison.  
**Runtime boundary:** disposable sandbox only; no production system.  
**Independent cross-check:** **not claimed**; this report does **not** claim independent cross-check. No independent lane was available; prior child-session creation attempts in this workflow were quota-blocked, so this is a parent-only report with exact raw values and explicit evidence levels.  
**Legal boundary:** engineering evidence only, not legal/accounting certification.

## 1. Executive verdict

`0.0.6` is not just the production/BOM release covered in the targeted costing report. The operational asset-management subsystem was introduced in `0.0.5` and carried into `0.0.6` essentially unchanged. It is real machinery — assets, holdings/history, allocation/transfer/recovery/loss/broken/maintenance/lease documents, count sessions, QR scanning, approval requests, accounting conversion, print/export, branch/object access and granular feature flags — but it is not yet a safe statutory fixed-asset control plane.

The decisive new concerns are:

1. **Fresh-install migration packaging defect (runtime SQL proof).** In `0.0.6`, `inventory.sql` already creates the new `sellable`, `is_topping` and BOM columns/indexes, while `alter-tables-4.sql` unconditionally adds the same objects. Replaying the non-alter script then the alter script on scratch MySQL fails immediately with `ERROR 1060 (42S21) at line 17: Duplicate column name 'sellable'`. The alter is useful for old databases, but the fresh final schema and alter chain contradict each other. This is release-blocking even before the already-known production-costing defect.
2. **Asset-count resolution can be marked resolved by merely creating a draft document (runtime proof).** A cross-branch scan was accepted into a branch-A count as `SURPLUS`; resolution created draft transfer document `DC26000001`, but completing it failed with `{"items":"assetBranchMismatch","assetCode":"ASSETX-BA1"}`. The count item nevertheless remained `resolution=DOCUMENT_CREATED`, pointing to the unpostable draft. Even without the cross-branch case, the artifact marks resolution at draft creation, not document completion.
3. **Allocation confirmation/rejection is an incomplete lifecycle in the shipped artifact (runtime + artifact proof).** With confirmation disabled by default, allocation completes directly. After enabling the setting, completion correctly enters `PENDING_CONFIRMATION`; however rejecting the allocation changed only the item to `REJECTED` while the asset remained `usageStatus=PENDING_CONFIRMATION`, `holderType=EMPLOYEE`, assigned to the target employee. No shipped web operational-asset controller exists for the receiver to confirm/reject, and the SDK receiver methods have no caller in the shipped artifacts. Admin on-behalf endpoints exist, but rejection does not restore availability.
4. **Operational count output is not, by itself, a TT99 fixed-asset inventory minute.** TT99 Form 05-TSCĐ requires book/actual/difference values for all three indicators — quantity, original cost (`nguyên giá`) and remaining value — plus causes and signatures. The shipped count print/export artifact has quantity/location/holder/condition, member and signature areas, but no original-cost or remaining-value columns. Treat it as operational custody evidence unless the enterprise separately compiles the required accounting values.
5. **Statutory payroll/PIT/insurance/e-invoice/attendance findings carry forward.** Bytecode for those statutory-sensitive areas is byte-identical from `0.0.4` through `0.0.6` in the class-name groups measured below, and their SQL scripts are unchanged. Therefore `0.0.6` does not remediate the previously documented payroll/PIT/insurance/e-invoice/attendance risks. Byte-identity proves no code change, not compliance.

Adoption verdict remains: **do not adopt `ezyerp 0.0.6`**. In addition to the production-costing failure, require upstream evidence for the migration packaging defect, count-resolution semantics, allocation rejection lifecycle, and statutory fixed-asset count/accounting boundary before reconsidering.

## 2. Exact release-delta and carry-forward evidence

### 2.1 Asset subsystem timing

- `0.0.4`: no `asset.sql`; only about 50 admin class paths containing `asset`, mostly GL fixed-asset/tool support.
- `0.0.5`: `asset.sql` first appears; broad asset-related admin class census rises to 317.
- `0.0.6`: same broad admin asset-related class census, 317; SDK broad asset-related class census, 440.
- Every class path containing `asset` in the 0.0.5 and 0.0.6 admin/SDK jars compared byte-identically in this census: **0 changed, 0 added, 0 removed**.
- `asset.sql` is byte-identical in `0.0.5` and `0.0.6`: sha256 `f621d1ef3ae24dc786e61083a4c1ac20b499b2f05546aceaa888ab0246382bde`.

Correction therefore needed in any release narrative: the operational asset layer is a **`0.0.5` introduction carried forward by `0.0.6`**, not a new `0.0.6` fix. `0.0.6` does not harden it.

### 2.2 Statutory-sensitive carry-forward map

Measured class-name groups whose bytecode was byte-identical `0.0.4 → 0.0.6`:

| area | SDK classes | admin classes | interpretation |
|---|---:|---:|---|
| payroll | 259 | 180 | no payroll calculation/controller bytecode change detected in this group |
| PIT | 41 | 24 | prior PIT findings carry forward as unchanged-code evidence |
| insurance | 172 | 124 | prior insurance eligibility/cap/filing findings carry forward |
| tax declaration | 26 | 37 | no declaration bytecode change detected |
| tax finalization | 64 | 51 | no finalization bytecode change detected |
| withholding | 22 | 21 | no withholding bytecode change detected |
| e-invoice | 34 | 19 | no e-invoice bytecode change detected |
| attendance | 258 | 148 | prior attendance/punch/payroll-input concerns carry forward |
| leave | 88 | 46 | no leave bytecode change detected |

These are exact class-name/byte censuses, not proof that every semantically related class was captured. They are sufficient to say there is **no evidence of remediation** in those groups. SQL evidence is stronger for schema/config: `attendance-device.sql`, `attendance-request.sql`, `attendance.sql`, `insurance-benefit.sql`, `insurance-reconciliation.sql`, `insurance-submission.sql`, `insurance.sql`, `payroll-legal.sql`, `payroll-payment.sql`, `payroll-period.sql`, `payroll.sql`, and `tax.sql` are byte-identical between `0.0.4` and `0.0.6`.

The embedded TT99 chart/config resource `ezyerp/gl/regimes/tt99.json` is also byte-identical across `0.0.4/0.0.5/0.0.6` (length 63,292, sha256 `908bf636376a0039e3a927322ab259f1f8627a1dd71c3059b47dc5088d3ec058`).

Fixed-asset depreciation itself is unchanged: `org.youngmonkeys.ezyerp.gl.ErpGlFixedAssetHistory` is byte-identical across `0.0.4/0.0.5/0.0.6`. Only filter/request/UI-adjacent fixed-asset classes changed. Thus the previous depreciation-formula caveats are not fixed by this release.

## 3. Operational asset subsystem census

The operational asset surface has 15 admin API controllers and 115 route declarations in the shipped `0.0.6` admin artifact. Broadly it includes:

- asset CRUD/detail/suggest, components, files/images, print and QR deep links;
- asset categories/locations and QR tokens;
- asset documents and document items for increase/allocation/transfer/recovery/loss/broken/repair/maintenance/liquidation/incident/disposal/lease flows;
- 21 count-session routes including scan/import/export/ignore/create-documents/members;
- 19 lease-contract routes and lease payment/deposit/charge surfaces;
- asset requests and approval actions;
- asset-to-accounting and accounting-to-asset conversion routes;
- pseudo-permission probes for view value and completion rights.

Feature annotations are more granular than a first glance suggests: ordinary mutations are not all under `erp_asset_view`. Examples include `erp_asset_management`, `erp_asset_count_management`, `erp_asset_document_management`, `erp_asset_lease_management`, `erp_asset_request_management`, and `erp_asset_request_approval`. Completion/incident/disposal/allocation confirmation has additional pseudo-permission checks.

There are **no operational asset controllers in the web plugin jar**. The web lane contains only a few GL allocation pagination wrappers. Receiver self-service confirmation/rejection is therefore not a shipped web feature; it is an integration capability at most.

## 4. Migration packaging defect — runtime SQL proof

`0.0.6` `inventory.sql` already creates:

- `ezyerp_inventory_items.sellable` and `is_topping`, plus `index_is_topping_item_type_status_id`;
- BOM columns on `ezyerp_inventory_components` (`bom_id`, `unit_id`, `conversion_rate`, `unit_quantity`, `scrap_rate`, `line_type`, `recovery_price`, `output_quantity`, `sort_order`);
- the new `key_bom_id_line_type_parent_key_component_key` unique index.

`alter-tables-4.sql` then unconditionally executes `ADD COLUMN`/`ADD INDEX` for the same names and drops/adds the component key. In a scratch MySQL database:

- applying `inventory.sql` succeeded (`rc=0`);
- immediately applying `alter-tables-4.sql` failed (`rc=1`) with:
  `ERROR 1060 (42S21) at line 17: Duplicate column name 'sellable'`;
- post-check showed `sellable` already existed exactly once.

This is not a full application migration rehearsal and does not by itself prove what the migration history table records after the failure. It is nevertheless decisive packaging evidence: the fresh final schema and the unconditional alter script cannot both run cleanly in the normal non-alter-then-alter ordering. For an old database missing those columns, the alter is needed; for a fresh database created by `0.0.6` `inventory.sql`, it is contradictory. Operators must not assume a clean fresh install or upgrade until upstream provides idempotent/fixed migration evidence.

This complements, but does not answer, the still-open real `0.0.4/0.0.5 → 0.0.6` upgrade rehearsal question.

## 5. Runtime asset lifecycle evidence

### 5.1 Default allocation behavior

With `ezyerp_asset_require_allocation_confirmation` absent/false, completing an allocation document produced:

- item `confirmationStatus=NONE`;
- asset `usageStatus=IN_USE` immediately;
- target employee holder assigned immediately.

Artifact confirms the default is false: `AdminEzyERPSettingService.isAssetRequireAllocationConfirmation()` reads key `ezyerp_asset_require_allocation_confirmation` with default `false`.

This is a deliberate configuration-sensitive positive control when enabled, but the default is weaker custody control.

### 5.2 Enabled confirmation and rejection non-reversal

After inserting the sandbox setting as true:

- completing a second allocation returned item `confirmationStatus=PENDING` and asset `usageStatus=PENDING_CONFIRMATION`, `holderType=EMPLOYEE`, `holderEmployeeId=2` — a correct pending state;
- calling the admin reject endpoint with reason `runtime rejection probe` returned HTTP 200 and changed the item to `confirmationStatus=REJECTED`, `rejectReason="runtime rejection probe"`;
- the asset still remained `usageStatus=PENDING_CONFIRMATION`, `holderType=EMPLOYEE`, `holderEmployeeId=2`.

Artifact explains the exact asymmetry: `respondAllocation` writes rejection status/history but does not move the asset/holding back. No automatic recovery/return document is created. Classification: **runtime-confirmed lifecycle defect or at minimum undocumented manual-recovery trap**. Until a maintainer contract proves otherwise, operators must treat rejection as non-restorative and reconcile custody manually.

### 5.3 No shipped receiver self-service surface

`ErpAssetDocumentItemService` SDK methods for receiver confirmation/rejection exist, but grep/caller analysis found no caller in the shipped admin artifact and no operational asset controller in the web artifact. The shipped admin endpoints are operator-on-behalf actions, not receiver self-service. Classification: **artifact-confirmed capability/integration gap**; do not claim impossible for a custom integrator, only absent in the shipped lanes.

### 5.4 Cross-branch count scan and unpostable resolution — runtime proof

Fixture shape:

- count `ASSETX-COUNT1` belonged to branch `ASSETX` (branch id 2);
- asset `ASSETX-BA1` belonged to branch `ASSETX-B` (branch id 3).

Runtime sequence:

1. scan of branch-B asset code inside the branch-A count returned HTTP 200;
2. the count created a `SURPLUS` item with expected location in branch B and actual scanned location in branch A;
3. completing the count succeeded;
4. `items/create-documents` returned HTTP 200 and created draft transfer document `DC26000001` in branch A;
5. the count item became `resolution=DOCUMENT_CREATED`, `resolutionDocumentId=5`;
6. completing the document failed HTTP 400 with `{"assetCode":"ASSETX-BA1","items":"assetBranchMismatch"}`;
7. the count item still remained `DOCUMENT_CREATED` pointing to the unpostable draft.

The artifact shows why: `scanAssetCount` looks up the scanned asset by QR token/code without requiring `asset.branchId == count.branchId`; resolution generation creates a same-branch transfer; posting correctly rejects the branch mismatch. Posting-side validation is a positive control, but count ingestion creates a dead-end and the count item is marked resolved before the correction document is even posted.

Classification: **runtime-confirmed audit-integrity defect**. Even when branches match, `markAssetCountItemsResolved` is called immediately after draft document creation; it does not wait for completion. Artifact inspection also shows `deleteDraftDocument` deletes draft document rows/items without clearing count-item resolution backreferences, so a draft can remain unposted or be deleted while the count still says `DOCUMENT_CREATED`.

## 6. TT99 fixed-asset count/form comparison

Exact TT99/2025 Form 05-TSCĐ substance requires the fixed-asset inventory minute to confirm quantity and value, comparing book vs actual and difference across **three indicators**:

1. quantity;
2. original cost (`nguyên giá`);
3. remaining value (`giá trị còn lại`).

It also requires the cause of surplus/shortage, opinions/recommendations of the inventory committee, and signatures/review/approval roles. The regulation says this is the basis for assigning material responsibility and recording accounting differences.

The shipped count print template has positive elements: count code/name/type, start/completion time, scope, members and roles, per-asset expected/counted/difference **quantity**, expected/actual location and holder, result, note, and signature blocks for count leader/chief accountant/director. It does **not** print original cost or remaining value for book/actual/difference. The Excel export/import headers are likewise operational (`itemId`, asset code/name/serial/unit, expected/counted quantity, location, condition, note/result), not statutory value columns.

Classification: **definite capability gap/form-substance mismatch if used as the statutory fixed-asset inventory minute**. TT99 permits redesigned forms only when required substance is preserved; this output alone does not preserve the value substance. It can still be a valid operational custody count if the enterprise separately compiles accounting value data and accountant-approved minutes. This is not a claim that the entire ERP is illegal; it is a precise boundary on what the shipped count document proves.

## 7. Operational asset → accounting integration boundary

### 7.1 Positive machinery

Artifact evidence shows real conversion machinery in both directions:

- operational allocation/transfer-to-user can create fixed-asset cards and GL draft increase documents;
- accounting fixed-asset/tool cards without operational assets can be listed and converted into operational assets;
- conversion from accounting preserves card branch, increase date, start-depreciation date for fixed assets, original cost, useful life/allocation periods, department and links the card id;
- quantity-tool conversion distributes quantities across allocation-target departments using largest remainder logic;
- repair/upgrade/liquidation/compensation source generators have structurally meaningful account mappings: ordinary repair expense/payable, upgrade fixed-asset revaluation/payable, liquidation proceeds receivable/other income, compensation other receivable/other income.

TT99/2025 account 211 requires detailed tracking of original cost by individual asset and location/use/management. The operational model has branch/location/holder/history/original cost fields and links to GL card ids — a structurally useful foundation. That does not make the statutory accounting result correct without complete synchronization.

### 7.2 Date/method semantics requiring accountant review

`AdminErpAssetAccountingService.createFixedAssetCard` uses the operational document date as both `increaseDate` and `startDepreciationDate`, hardcodes `STRAIGHT_LINE`, residual value zero and total units zero. It does not use the operational asset's purchase/in-use dates for this path. Depending on workflow, the allocation document date may indeed be the put-into-use date, but if purchase/in-use dates differ the system discards them. Classification: **artifact-confirmed integrity risk / insufficient evidence of statutory violation**. Exact depreciation timing belongs to separate depreciation regulation, and this report does not overclaim a legal breach.

### 7.3 Conversion-from-accounting silent-partial risk

`createAssetsFromGlFixedAssets` and `createAssetsFromGlTools` loop over selected cards, silently skip missing/decreased/linked/unmapped-category cards, create assets one at a time, and return only created ids internally while the API returns `204 No Content`. There is no enclosing transaction, no per-card error report, and no idempotency key beyond the existing-link skip. Quantity-tool individual conversion fans out one row per unit and can therefore create many rows in a nontransactional loop.

Classification: **artifact-confirmed silent-partial migration/conversion risk**. It is not proof of corruption in normal small happy paths, but operators must reconcile requested card ids vs created operational assets after every conversion batch.

### 7.4 Prior synchronization caveats remain

The targeted `0.0.6` report already documented the misleading `INCREASE` synchronization no-op and the `ACTIVE` vs `ACTIVATED` document-item validation inconsistency. This expansion does not treat them as new. They remain part of the adoption gate.

## 8. Branch and object-access boundary

Positive artifact evidence:

- document/item asset validation checks the asset branch against the document branch;
- posting locks document/items/assets and rejects branch mismatch (`assetBranchMismatch` runtime-confirmed);
- feature annotations are granular;
- asset-count access is checked before scan/import/export/resolution.

High-risk boundaries:

- scanning/count ingestion does not enforce the scanned asset branch before creating surplus rows, producing the dead-end above;
- branch permission filtering is null-unrestricted when multi-branch is disabled, the admin is super, or no branch-permission rows exist; bootstrap is therefore fail-open until permission rows exist;
- accessible-branch results are cached for 30 seconds, so revocation is not immediate;
- the inventory permission service is fail-open only when no feature is registered for an exact method/URI. This is not a blanket bypass for registered asset endpoints, but it makes exact route registration part of the security boundary.

Classification: mostly **artifact-confirmed deployment-sensitive access risk**; the cross-branch scan portion is runtime-confirmed.

## 9. Transactionality/audit concerns in count and conversion

Artifact-only, not runtime-exhaustive:

- count start saves status then snapshots items, with manual rollback rather than a single transaction;
- count completion batches unresolved rows into `MISSING`, then completes the count and clears `under_counting` outside an explicit transaction;
- resolution creation groups items, creates draft documents/items, then marks count items resolved one group at a time;
- accounting conversion loops are nontransactional.

These are classic partial-failure surfaces. Do not claim data corruption without a fault-injection rehearsal; the verified decisive defect is the already-proven draft-resolution/dead-end semantics.

## 10. Updated adoption gate

In addition to every gate in the production-costing report, require these before any `0.0.5/0.0.6` asset/statutory use:

1. fixed-version migration evidence showing fresh install and real old-schema upgrade both run without duplicate-column/index failure;
2. count resolution changes only after correction documents are completed/posted, or a maintainer-documented audit state distinguishes draft/complete/reversed;
3. cross-branch scans either create a supported inter-branch workflow or are rejected with a clear correction path;
4. allocation rejection restores availability/custody or automatically creates/uses a documented recovery workflow;
5. a shipped receiver confirmation surface exists or the integrator explicitly implements it with least privilege;
6. statutory fixed-asset count output includes quantity + original cost + remaining value for book/actual/difference, causes, committee and signatures, or the enterprise uses an external accountant-approved report;
7. conversion-from-accounting batches report skipped/failed/created card ids transactionally or are reconciled externally;
8. fixed-asset card date/method selection is accountant-approved, especially when purchase, in-use and allocation dates differ;
9. branch permission bootstrap/revocation behavior is documented and tested with the intended role matrix;
10. the already-open payroll/PIT/insurance/e-invoice/attendance findings are not assumed fixed merely because `0.0.6` is newer — bytecode evidence shows no remediation in those groups.

## 11. Cleanup and reproducibility

Runtime values above were captured before cleanup in the disposable sandbox. Fixture branch/employee/category/location/assets/documents/items/count rows and the temporary allocation-confirmation setting were removed; temporary admin authentication material was restored/removed separately. Scratch migration database `ezyerp006_asset_migprobe` was dropped. No production system or real personal data was used.

No tokens, passwords, password hashes, QR bearer tokens, credentials, session-local secret values or private URLs are included here.
