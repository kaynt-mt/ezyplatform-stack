# EzyERP 0.0.6 production, inventory-costing and statutory deep dive — 2026-12-13

Status: **DONE_WITH_CONCERNS**. This is engineering evidence, not legal advice, not accountant sign-off, and not a compliance certification.

Scope: exact `0.0.4 → 0.0.5 → 0.0.6` artifact deltas; production/BOM/stock-document/costing behavior; TT99 inventory and production-cost clauses; fixed-asset synchronization/depreciation boundary; attendance-device ingress; migration and integration boundaries. Disposable-sandbox runtime evidence is recorded in [ezyerp-0.0.6-runtime-matrix-2026-12-13.json](ezyerp-0.0.6-runtime-matrix-2026-12-13.json); parent artifact corroboration is in [ezyerp-0.0.6-parent-artifact-matrix-2026-12-13.json](ezyerp-0.0.6-parent-artifact-matrix-2026-12-13.json).

**Cross-check limitation:** independent child lanes could not be created because session creation repeatedly returned `out_of_quota`. This report therefore does **not** claim independent cross-check. Decisive claims are either runtime-confirmed in the disposable sandbox or explicitly marked artifact-only.

## 1. Executive verdict

`ezyerp 0.0.6` is a large, real production/inventory release, not a patch. It implements a usable operational production loop, BOM-scoped component schema, multi-level explosion, production-order material controls, scrap recovery, fixed-asset allocation cards, and TT99 chart initialization. Those positive controls matter.

It is **not safe to adopt as a statutory Vietnamese production-costing system without upstream correction and accountant review**. The decisive runtime defect is that month-end production-order costing omitted positive direct-material cost and revalued finished goods downward. In the controlled fixture, material issues of `700` and `400` were absent from costing; the calculated rows contained only negative scrap recovery plus labor (`-10+100=90` and `-5+50=45`). Finished stock ledger entries were rewritten from `690/395` to `90/45`, while the aggregate stock balance still retained approximately `1085` of value. That is both a costing error and a stock-ledger-versus-balance integrity mismatch.

Do not infer compliance from the existence of TT99 accounts, BOM tables, production orders, or successful sandbox postings. The legally sensitive gaps are concrete: no fixed/variable overhead split or normal-capacity allocation, no automatic abnormal-consumption transfer to 632, FIFO/SPECIFIC fallback to non-layered average cost for uncovered quantity, configurable scrap accounting that can bypass the TK 154 credit, and default negative-stock behavior.

## 2. Exact release evidence

Artifact hashes:

| artifact | sha256 |
|---|---|
| `ezyerp-0.0.4.zip` | `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` |
| `ezyerp-0.0.5.zip` | `bd200293bb1cbfeb053f3120ea7c7568e4b6ee24580bf3aa6948fc1b4544cb38` |
| `ezyerp-0.0.6.zip` | `01b9a067318c9bc5674323ef1f090b9ae142e8f4b8c0ebcb27c184ad9df48e7c` |

Zip shape: `0.0.4` 479 entries / 375 files; `0.0.5` 547 / 430; `0.0.6` 574 / 450. Class-byte deltas `0.0.5→0.0.6`: SDK +115 / -0 / 50 changed; admin +90 / -1 / 43 changed; web +16 / -0 / 0 changed. The `0.0.6` route declaration census is 1,473 routes: 1,439 admin and 34 web, across 246 admin controllers and 6 web controllers. Admin unauthenticated routes: zero. Web unauthenticated routes: 15, concentrated in guest signing, signing CRL, `/ezyerp/sign`, and attendance-device `/iclock/*` or generic device endpoints.

Declared dependencies did not become optional. Web depends on `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm`; admin depends on `ecommerce,accounting,ezyarticle,ezycrm`.

The embedded `ezyerp/gl/regimes/tt99.json` is byte-identical across `0.0.4/0.0.5/0.0.6`: length 63,292, sha256 `908bf636376a0039e3a927322ab259f1f8627a1dd71c3059b47dc5088d3ec058`.

## 3. Migration evidence and limits

`alter-tables-4.sql` is the central production migration. It adds sellable/topping columns to inventory items; converts inventory components into BOM-scoped lines with `bom_id`, `unit_id`, `conversion_rate`, `unit_quantity`, `scrap_rate`, `line_type`, `recovery_price`, `output_quantity`, `sort_order`; replaces the old parent/component unique key with a larger BOM/line-type key; backfills:

```sql
UPDATE `ezyerp_inventory_components` SET `unit_quantity` = `quantity`;
```

A scratch SQL rehearsal against a `0.0.5`-shaped subset succeeded: a row with `quantity=3` became `unit_quantity=3`, while new columns received `bom_id=0`, `line_type=COMPONENT`, `output_quantity=1`, and the new unique key existed. This is a positive scratch-schema control only. It is **not** a full real upgrade rehearsal from production-shaped `0.0.4/0.0.5` data, and it does not validate framework migration ordering, failure atomicity, rollback, or interactions with existing duplicate component rows. A full backup-and-rehearse upgrade remains mandatory.

## 4. Runtime production loop — positive controls

The sandbox loop used a simple BOM: finished output quantity 2; component RAW quantity/unit quantity 3 with 10% scrap rate; declared SCRAP output quantity 1 at recovery price 5.

Runtime-confirmed positives:

1. A production order could be released and created/reused a production cost object.
2. Materials were expanded as expected: first order required RAW `7` and SCRAP `2` for output quantity 4.
3. Over-issue was blocked at the order-required quantity when the default over-issue rate was zero: quantity `8` against required `7` returned HTTP 400 `{"items":"overIssueQuantity"}`.
4. Declared scrap recovery reduced production close cost under the default setting: material `700` minus scrap `10` produced finished close value `690` for quantity `4` (`172.5/unit` before month-end revaluation).
5. Simple costing cancellation restored the original finished ledger value, removed adjustment rows, and cancelled the costing-transfer document.
6. The tested post-release product mutation did **not** persist; an explicit mismatched BOM returned HTTP 400 `{"bomId":"invalid"}`. This corrects the earlier artifact-inferred mutability exploit for the tested path. The ignored update input still returns HTTP 204, so the API remains misleading even though persistence was not corrupted.

These are operational positives only. They do not overcome the GL/costing defects below.

## 5. Decisive production-costing defect

### 5.1 Exact runtime evidence

Two independent sequences were exercised. The second used the intended order: production stock documents were completed and closed before month-end costing.

For the correct-sequence order:

- RAW material issue quantity `4` completed, value `-400`.
- declared SCRAP quantity `1` at price `5` completed, value `+5`.
- finished receipt quantity `2` completed and close final state was material `400`, scrap `5`, finished `395`, adjusted `0`.
- manual labor `50` was posted to the production cost object.
- month-end production-order calculation produced material `-5`, labor `50`, overhead `0`, total `45`, finished quantity `2`, unit cost `22.5`.

The first order showed the same pattern: material `-10`, labor `100`, total `90`, finished quantity `4`, unit cost `22.5`. Thus direct materials were not merely late or allocated to the other order; positive material cost was absent in both.

The only stock-sourced GL documents after calculation were finished-receipt `STOCK_RECEIPT` documents. No `MATERIAL_ISSUE` GL source documents existed. Costing-transfer lines contained only WIP/labor transfers for `100` and `50`.

### 5.2 Artifact root cause boundary

Artifact corroboration is precise:

- `AdminErpStockDocumentControllerService.completeStockDocument` calls `stockPostingService.completeDocument(...)`; the admin stock posting subclass then synchronizes partner-accounting state. Neither visible path regenerates GL source documents for a completed `MATERIAL_ISSUE`.
- `AdminErpGlCostingCollector.addLedgerCosts` derives direct-material cost through WIP GL entries whose source document is a non-cancelled stock-sourced `MATERIAL_ISSUE` or `MATERIAL_RETURN` GL document.
- `AdminErpGlCostingService.calculateCosting` regenerates GL documents only for stock document ids returned by finished-receipt cost adjustment. Those are finished receipt ids, not the upstream material issue ids.
- `ErpStockProductionCostService.applyDocumentCosts` returns false when no actual ledger value changed; therefore even a zero-delta close regenerates nothing.
- `AdminErpProductionOrderControllerService.regenerateStockDocuments` regenerates only the ids passed to it and returns immediately when the set is empty or GL is disabled.
- Stock recalculation has a regeneration hook when document values change, but that is not proof that ordinary completion generates material-issue GL documents.

This is an integration coverage gap, not merely a UI display error. It is runtime-confirmed in the exact intended sequence.

### 5.3 Statutory comparison

Exact controlling TT99 passages used for the comparison (quoted from the official consolidated text extraction; wording may contain line-break normalization but no substantive paraphrase):

- **Inventory principle 9 under “NGUYÊN TẮC KẾ TOÁN HÀNG TỒN KHO”**: the enterprise applies one of the listed methods — specific identification, weighted average, FIFO, retail price, standard cost — and applies the chosen method consistently across periods. FIFO is defined by first-received/first-issued layer logic; specific identification is based on the actual value of each identifiable item.
- **TK 154, principle 1(c)-(d) and industrial-accounting section 2**: TK 154 may be detailed by cost location, product/group/component or service/stage. It collects direct materials, direct labor and production overhead serving production. The same principle requires fixed production overhead allocation by normal capacity, recognition of unallocated fixed overhead in cost of goods sold, and full allocation of variable overhead by actual cost.
- **TK 154, section 5 “Kết cấu…” and industrial entries, section 6(a)-(d)**: debits include direct materials/direct labor/machine-use/overhead; credits include finished-product cost and recovered scrap/unrepairable defective-product value. At period end, 621/622 are transferred to 154 for normal cost and 632 for the above-normal portion; 627 is transferred to 154 and 632 according to normal-capacity logic.
- **TK 621, principle and entry 3(e)**: direct material cost is detailed by cost object; period-end transfer is `Nợ TK 154`, `Nợ TK 632 (phần vượt trên mức bình thường)`, `Có TK 621`.
- **TK 622, principle 1(đ) and entry 3(e)**: direct labor above the normal level is not included in product cost and is transferred directly to 632; normal direct labor transfers to 154.
- **TK 627, principle 1(đ)**: production overhead must be detailed into fixed and variable manufacturing overhead. Fixed overhead uses normal capacity; if actual output is below normal capacity, the unallocated fixed overhead is recognized in cost of goods sold; variable overhead is fully allocated by actual cost.
- **TK 154 industrial scrap passage**: scrap recovered into inventory is `Nợ TK 152` / `Có TK 154`; scrap sold immediately without warehousing is also credited to 154, with output VAT where applicable.

These are article/section-level statutory requirements, not optional implementation preferences.

The observed behavior violates the substance of that model in the tested default production-order path: normal direct-material cost was not accumulated into product cost at all, and finished goods were rewritten to a lower value. Classification: **runtime-confirmed critical correctness defect with direct statutory impact**. It is not yet proof that every conceivable manual repair path fails, but no exposed regeneration route or ordinary automatic path was found.

## 6. Inventory valuation and stock integrity

TT99 permits exactly these inventory valuation families: specific identification, weighted average, FIFO, retail price, and standard cost, applied consistently. FIFO means issue value follows the earliest receipt layers; specific identification means actual value of the identified item.

Current `0.0.6` artifact logic is more sophisticated than `0.0.4`: it has cost layers, layer consumption rollback/replay, opening-layer creation, periodic-costing support and serial cost queues. Nevertheless two decisive conditional deviations remain in `ErpStockCostLayerBook.issue`:

1. if the issue quantity is not covered by layers, the uncovered remainder is valued at `fallbackUnitCost` rather than a FIFO/specific layer;
2. under SPECIFIC, untracked items with neither lot nor serial identity do not consume layers at all (`isTracked(lotId)` is false for `lotId=0`), so the entire quantity can fall back to average cost.

This is not a theoretical edge in the default configuration because `ezyerp_inventory_allow_negative_stock` defaults to `true`. Runtime confirmed that after only three units remained, a material issue of four completed; raw quantity became `-1`, and the ledger row itself had `on_hand_after=-1`. Negative stock is configurable and can be disabled, but the default makes the uncovered-layer/fallback path easy to reach.

Classifications:

- FIFO fallback for uncovered quantity: **definite deviation in that configuration/path**.
- SPECIFIC fallback for untracked quantity: **definite deviation in that configuration/path**.
- Default negative stock: **runtime-confirmed high-risk behavior**, configuration-sensitive rather than automatic statutory noncompliance.
- Retail-price and standard-cost methods: **definite capability gap**; no implementation was found.

A separate runtime integrity defect appeared after month-end calculation: finished ledger entries were adjusted to `90` and `45` (`135` total), while the aggregate finished-product stock balance remained quantity `6`, average cost approximately `180.8333333333`, value approximately `1084.9999999998`. This means ledger-entry values and aggregate balance values diverged after the costing adjustment. TT99 requires inventory accounting to track both value and quantity in detail by item/location; this split-brain state is **runtime-confirmed internal inconsistency** requiring upstream correction/reconciliation. It is not yet isolated whether the missing update belongs in cost adjustment, replay, or a reconciliation job.

## 7. TT99 production-cost clauses beyond direct material

Exact TT99 clauses matter here:

- fixed manufacturing overhead is allocated based on normal capacity;
- if actual output is below normal capacity, unallocated fixed overhead is not included in product cost and is recognized in cost of goods sold;
- variable overhead is fully allocated by actual cost;
- direct material and direct labor above normal levels go to 632 rather than product cost;
- recovered scrap and unrepairable defective product value are credits of TK 154.

Artifact comparison:

| requirement | verdict | evidence |
|---|---|---|
| Cost object/detail by production object or order | **exact capability match** | production order creates/reuses cost object; GL entries carry cost-object dimensions |
| Direct material/labor/overhead accumulation structure | **structural match but runtime-broken for material** | costing rows have material/labor/overhead columns; runtime material positive cost absent because source GL docs absent |
| Fixed/variable overhead split | **definite capability gap** | no fixed/variable overhead field, parameter or classification logic found |
| Normal-capacity allocation of fixed overhead | **definite capability gap** | no normal-capacity input/calculation; no automatic unallocated-fixed-overhead transfer to 632 |
| Abnormal direct material/labor transfer to 632 | **definite capability gap** | no normal-consumption benchmark or automatic 632 split; over-issue rate is an allowance/control, not statutory abnormal-cost accounting |
| Scrap recovered into stock reducing production cost | **runtime-confirmed positive under default** | default `productionScrapReduceCost=true`; close value was material minus scrap |
| Configurable scrap treatment as other income | **configuration-sensitive statutory risk** | artifact posts SCRAP_RECEIPT to OTHER_INCOME when scrap does not reduce cost; TT99 industrial scrap recovered into inventory is a credit of 154. Enterprises must not use that mode for manufacturing scrap without accountant-approved rationale |
| Scrap input validation | **runtime-confirmed control concern** | a SCRAP_RECEIPT for RAW material not declared as a BOM SCRAP line was accepted/completed, then cancelled; declared-scrap membership is not enforced |
| Multi-level BOM cycle protection and semi-finished consumption | **artifact positive, not runtime-exhaustive** | resolver/calculator artifact detects path cycles, caps levels, and consumes available semi-finished quantity before deeper explosion; no lot/serial grouping in material requirement aggregation |

The correction from the earlier artifact-only review is important: `0.0.6` now has real production-order machinery, but statutory production costing is still not correct in the default integrated path.

## 8. Fixed assets and depreciation boundary

Runtime positives:

- Before GL initialization, asset sync failed explicitly with `{"accounting":"notEnabled"}` rather than silently writing accounting state.
- TT99 initialization succeeded and reported 192 accounts, 62 detail rules, 149 default accounts, 29 transfer accounts, 10 tax rates and 7 roles.
- An operational asset allocation created fixed-asset card data: original cost `2400`, 36 months, straight-line, residual `0`, active status, department/branch links.
- The generated draft `ASSET_INCREASE` GL document amount `2400` debited account code `211` and credited account code `331`.

Runtime/artifact concerns:

1. `INCREASE` document synchronization returned success/`SYNCED` but empty `gl_document_ids` and created neither card nor GL document. Artifact explains that this synchronization path does not handle INCREASE itself. Classification: **runtime-confirmed misleading no-op**. Whether it is a statutory timing defect depends on intended workflow, but the UI/API result is not trustworthy evidence of accounting synchronization.
2. Operational asset item validation accepts `ACTIVE` even though the item enum is `ACTIVATED`; completion then fails with `{"items":"required"}`. Classification: **runtime-confirmed validation defect**.
3. Depreciation now includes straight-line, declining-balance coefficients `1.5/2.0/2.5`, units-of-production, stop/resume, revaluation history and dynamic remaining-value allocation. TT99 itself defers depreciation formulas to separate depreciation law. Exact TT30/2015 text extraction remains unresolved in this corpus, so the residual-value and units-denominator questions remain **insufficient evidence**, not settled noncompliance.

Operational asset custody/history must not be equated with statutory fixed-asset accounting correctness.

## 9. Attendance-device ingress security

The web lane exposes unauthenticated device endpoints by design. The protocol split is decisive:

- `GENERIC_HTTP` artifact requires `X-Device-Serial`, nonblank `X-Api-Key`, hash equality with the device API-key hash, ACTIVE status, and optional exact-IP allowlist. It caps punches/users and validates future timestamps/code lengths. This is a meaningful positive control.
- `ZK_PUSH` validates only serial-number shape, protocol match and ACTIVE state. It self-registers unknown serials as PENDING, and pending devices are correctly rejected. But after an operator approves a serial, there is no shared secret or message authentication.

Runtime proof: a first request for `ERPZKPROBE1` created only a PENDING device and returned `DEVICE NOT APPROVED`. After admin activation, an unauthenticated synthetic ATTLOG POST returned `OK: 1`. Initially it persisted as UNMATCHED; after a matching employee attendance-code fixture existed, a second synthetic punch became VALID and created a DEVICE_PUNCH recalculation.

Classification: **runtime-confirmed attendance-integrity vulnerability/weakness**. It is not anonymous takeover of an arbitrary unapproved device, but once a serial is approved anyone who can reach the endpoint and knows/guesses the serial plus an attendance code can fabricate punches. Serial numbers are device labels/protocol metadata, not secrets. Treat this as payroll-impacting unless network-level restrictions or a fixed upstream protocol control exist.

## 10. Security and integration boundaries

Positive boundaries:

- Admin route scan found zero unauthenticated admin routes.
- Featureless admin routes were limited to navigation/branch endpoints such as `/accounting`, `/asset-management`, `/digital-signature`, `/hr-management`, `/inventory`, `/partners-and-contracts`, `/production`, `/workflow` and GL working-branch APIs; this is not evidence that mutation APIs are unauthenticated.
- Asset QR routes are feature-gated `erp_asset_view`; they are authenticated deep links, not public unauthenticated oracle evidence.
- GENERIC_HTTP device protocol has real API-key hash validation.

Remaining boundaries not settled here:

- guest-signing token/OTP/PAdES security was not re-deep-dived in `0.0.6`; the older signing profile remains the baseline.
- attendance day/payroll recalculation correctness after spoofed punches was not retested beyond recalculation-row creation.
- physical ZKTeco firmware behavior, replay resistance, clock/timezone behavior and network deployment controls remain untested.
- no independent cross-check exists because of quota.
- full real-data `0.0.4/0.0.5→0.0.6` upgrade rehearsal remains absent.

## 11. Adoption guidance

Do not adopt `ezyerp 0.0.6` for production inventory/product costing yet. Minimum gate before reconsideration:

1. upstream or compensating integration proves ordinary completion of MATERIAL_ISSUE/MATERIAL_RETURN creates the WIP GL source documents needed by costing;
2. month-end calculation reproduces positive direct material + labor + allocated overhead minus statutory scrap recovery;
3. stock ledger entries, cost layers, aggregate balances and GL inventory accounts reconcile after adjustments;
4. fixed/variable overhead and normal-capacity logic are either implemented upstream or externally controlled with accountant-signed journal procedures;
5. negative stock is disabled or explicitly justified and reconciled;
6. FIFO/SPECIFIC fallback behavior is either fixed or blocked by configuration/data validation;
7. scrap receipt item membership is restricted or operationally approved;
8. ZK_PUSH is network-isolated or upstream adds device authentication/replay protection;
9. a full backup-and-rehearse `0.0.4/0.0.5→0.0.6` migration validates the BOM backfill and GL/inventory interaction;
10. a Vietnamese accountant reviews the exact posting map and enterprise accounting policy before live use.

## 12. Cleanup and reproducibility

Runtime evidence was captured before cleanup. Transactional fixture rows for production orders, stock documents/ledger/adjustments/balances, GL documents/entries/lines/history, fixed assets, attendance device/employee/log/recalculation and the scratch migration database were removed from the disposable sandbox. TT99 chart rows and initialization metadata created solely for the probe were also removed; seeded non-probe payroll/legal reference data was not touched. No production system was used.

The sandbox evidence snapshot exists only as session-local scratch evidence; the durable public evidence is the redacted matrix and exact values in this report. No tokens, passwords, private keys, password hashes, QR bearer tokens, or session-local secret values are included here.
