# EzyERP 0.0.4 — TT99/2025 Opening-Balance Conversion & Chart-Transition Deep-Dive

**Artifact:** `ezyerp` 0.0.4 for platform 1.6.3, SHA256 `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` (same verified artifact as the VAT/CIT and e-invoice lanes).
**Method:** CFR-decompiled bytecode of `ezyerp-admin-plugin-0.0.4` + `ezyerp-sdk-0.0.4`, SQL DDL, embedded regime resources (`ezyerp/gl/regimes/tt99.json`, `tt133.json` inside `ezyerp-sdk-0.0.4.jar`). No runtime testing.
**Legal baseline (exact original text):** Thông tư 99/2025/TT-BTC (signed 27/10/2025, effective 01/01/2026), extracted from the digitally signed Công báo text-PDFs, all 10 parts (Công báo 1563+1564 through 1581+1582, congbaocdn.chinhphu.vn doc series 46529/59631–59658). Article 29/30/31 quotes below are verbatim from Công báo 1563+1564 (16/11/2025), pages 52–55.
**Verdict classes:** exact match / definite deviation / definite capability gap / insufficient evidence.

---



**Parent spot-check note.** Parent direct inspection confirmed two decisive structural facts: only `tt133.json` and `tt99.json` exist as embedded regime resources, and `AdminErpGlInitializationService` throws `ForbiddenActionException("changeRegime")` when attempting to initialize a different regime after one is already configured. Parent has not independently rechecked every chart/account or Article 29 extraction; those remain lane-level artifact/legal citations subject to the classifications below.
## 1. Exact statutory requirements (verbatim baseline)

**Điều 29. Chuyển đổi số dư trên sổ kế toán** — “1. Doanh nghiệp thực hiện chuyển đổi số dư các tài khoản sau:
- … căn cứ vào số dư của các Tài khoản chi tiết 111, 112, 113, 121, 153, 154, 156, 211, 212, 213 để chuyển chi tiết cho phù hợp với yêu cầu quản lý của doanh nghiệp (nếu có).
- Các doanh nghiệp là bên tham gia góp vốn nhưng không phải là bên kế toán cho hợp đồng hợp tác kinh doanh nếu đến thời điểm Thông tư này có hiệu lực thi hành mà hợp đồng hợp tác kinh doanh chưa kết thúc thì căn cứ vào số dư chi tiết của Tài khoản 138 - Phải thu khác (chi tiết giá trị vốn đem đi góp vốn vào hợp đồng hợp tác kinh doanh không đồng kiểm soát) để chuyển đổi số dư sang TK 2281 - Đầu tư góp vốn vào đơn vị khác cho phù hợp với bản chất và địa vị của doanh nghiệp trong hợp đồng hợp tác kinh doanh…
- … căn cứ vào sổ chi tiết Tài khoản 2413 - Sửa chữa lớn TSCĐ về phần chi phí về nâng cấp, cải tạo TSCĐ còn chưa hoàn thành sang Tài khoản 2414 - Nâng cấp, cải tạo TSCĐ.
- … căn cứ vào số dư Có chi tiết của Tài khoản 338 - Phải trả, phải nộp khác về số phải trả cổ tức, lợi nhuận để chuyển sang Tài khoản 332 - Phải trả cổ tức, lợi nhuận.
- … căn cứ vào số dư Tài khoản 441 - Nguồn vốn đầu tư xây dựng cơ bản và số dư Tài khoản 466 - Nguồn kinh phí đã hình thành TSCĐ để chuyển sang Tài khoản 4118 - Vốn khác.
2. Các nội dung khác đang phản ánh chi tiết trên các tài khoản có liên quan nếu khác so với Thông tư này thì phải điều chỉnh lại theo quy định của Thông tư này.”

**Điều 30. Điều khoản chuyển tiếp** — (1) accounting-policy change rules per VAS 29 (retrospective / simplified-retrospective / prospective); (2) bond discount/premium investor election; (3) “Trường hợp doanh nghiệp có chênh lệch tỷ giá hối đoái … đã được phản ánh trên số dư Có hoặc số dư Nợ Tài khoản 412 … thì kết chuyển số dư … sang Tài khoản 421 … (Tài khoản 4211) đồng thời phải trình bày rõ trên Bản thuyết minh Báo cáo tài chính về lý do và những ảnh hưởng…”; (4) stop accruing major repair costs, offset actuals against accrual, allocate the difference over periods.

**Điều 31. Điều khoản thi hành** — effective 01/01/2026 for fiscal years starting on/after 01/01/2026; replaces TT200/2014, TT75/2015, TT53/2016, TT195/2012 (with carve-outs for state-owned-equization accounting in TT200 that continue until replaced); SMEs and non-public units **may choose** TT99; changing accounting regime requires restating comparatives with disclosure (khoản 3).

Note: TT99 does **not** replace TT133/2016 — small enterprises may stay on TT133 or opt into TT99.

---

## 2. Artifact inventory (exact evidence)

### 2.1 Regime machinery
- `ErpGlRegimeCode` enum = exactly `{TT133, TT99}` — **there is no TT200 regime anywhere in the artifact** (grepped all decompiled jars and resources).
- `ErpGlResourceRegime` loads `ezyerp/gl/regimes/<code>.json` from the SDK jar. `tt99.json` (63,292 bytes) contains: `accounts` (192 entries with `code/name/parentCode/nature/systemAccount/currencyTracking/detailRules/leaf`), `roleAccounts` (56 roles), `defaultAccounts` (93), `transferAccounts` (29), `taxRates` (10, incl. VAT 8% preseeded with `effectiveFrom 2025-07-01, effectiveTo 2026-12-31`), report templates B01/B02/B03_DIRECT/B03_INDIRECT/B09.
- Chart spot checks (tt99.json): `2281 Đầu tư góp vốn vào đơn vị khác` DEBIT ✓; `2414 Nâng cấp, cải tạo TSCĐ` DEBIT ✓; `332 Phải trả cổ tức, lợi nhuận` CREDIT ✓; `4118 Vốn khác` CREDIT ✓; `4211 …lũy kế đến cuối năm trước` BOTH ✓; `412 Chênh lệch đánh giá lại tài sản` BOTH present; `441`/`466` correctly absent; `113/212/213/215/221/222/2295/242/335` present. TT99 chart appears substantially seeded (192 accounts); full account-by-account fidelity vs the official TT99 chart was **not** exhaustively verified (insufficient evidence — see open questions).
- `transferAccounts` in regime data are **period-end closing transfer definitions** (521→5111→911 style: `[{fromAccountCode 521, toAccountCode 5111, transferSide CREDIT}…]`) — they are the year-end closing engine configuration, **not** opening-balance conversion mappings. Nothing in the regime JSON carries source-regime→target-regime account correspondence.
- `AdminErpGlInitializationService.initialize`: one-time wizard seeds the chosen regime's chart/tax rates/default accounts/transfer accounts, sets base currency + fiscal year start + start date, and stores `glRegime` in settings. Critical control: `if currentRegime not blank and != model.regime → throw ForbiddenActionException("changeRegime")` — **the regime is immutable once initialized**. Re-running with the *same* regime only adds missing accounts.

### 2.2 Data-migration machinery (generic, not statutory)
- DDL: `ezyerp_gl_migrations` (source_code, data_type, media file, total/success/error row counts, errors mediumtext, status), `ezyerp_gl_migration_records` (per-record `source_key`→`target_table/target_id`, UNIQUE on source_code+data_type+source_key — a genuine audit/idempotency trail), `ezyerp_gl_migration_mappings` (source_value→target_id manual mappings per source, UNIQUE per source+type+value).
- `ErpGlMigrationDataType` = `{ACCOUNT, PARTNER, EMPLOYEE, INVENTORY_ITEM, OPENING_BALANCE, OPENING_STOCK, FIXED_ASSET, TOOL, DOCUMENT}` — 9 importable types including full historical GL **documents**.
- Sources: `GENERIC` Excel + `MISA_SME` Excel (`AdminErpGlMisaSmeDataMigrationSource`, Vietnamese-header normalization for object/partner types, per-type header maps).
- `ErpGlDataMigrationSource.mapAccountCode(regime, sourceAccountCode)` default implementation returns the source code **unchanged** — no transformation; no implementation in the artifact overrides it with statutory conversion rules (both Generic and MISA sources inherit the identity default; verified no other overrides exist).
- Account resolution in every handler goes through `AdminErpGlMigrationLookup.resolveAccount`: manual mapping first, then direct same-code match (`SUGGESTED`), else `NOT_FOUND`; rows with unresolved accounts fail validation (`notFound`, `notLeaf`, `inactive` — leaf-only posting enforced).
- `AdminErpGlAccountMigrationControllerService` lets users bulk-import account mappings themselves (source accountCode + optional targetAccountCode), stored in `ezyerp_gl_migration_mappings`. All mapping content is user-supplied; **nothing statutory is preseeded**.

### 2.3 Opening-balance machinery
- DDL `ezyerp_gl_opening_balances`: `branch_id, account_id, object_type, object_id, currency_id, debit_oc, credit_oc, debit, credit, invoice_no, invoice_date, due_date` — UNIQUE key on (branch, account, object, currency, invoice_no). Detail preservation: object-level (partners resolved to ids), per-currency original + base amounts, invoice-level for receivables/payables — structurally capable of carrying the detail Article 29 conversions require.
- Import pipeline (`AdminErpGlOpeningBalanceMigrationControllerService`): Excel rows → account/object/partner resolution → strict validation (`AdminErpGlOpeningBalanceValidator`): required amounts, **no both-sides rows** (`bothSides`), **nature validation** (DEBIT-nature accounts reject credit balances and vice versa), object-type requirements per account detail rules (`ErpGlBalanceObjects`), currency rules, duplicate-key detection, **branch lock check** (`lockedUntilDate > 0 → "locked"`), `offsetsExist` protection (an opening balance already offset by documents cannot be overwritten), zero-rows skipped. Errors abort the import — effectively all-or-validated-nothing per file.
- Reconciliation: `AdminErpGlOpeningBalanceSummaryService` computes per-account debit/credit rollups **through the account hierarchy** (walks parent chain), total debit/credit, difference, `balanced` flag, and issue detection (UNKNOWN_ACCOUNT, plus detail/currency/nature issues per row) — a genuine internal-consistency reconciliation report. **However**: nothing compares imported totals against the *source system's* trial balance or last-year closing — migration completeness vs source is unverifiable inside the software.
- `ezyerp_stock_opening_balances` + opening-stock migration handler exist for inventory quantities (product/size/color/material/warehouse keyed) — quantity-only, no valuation layering evidence examined in depth.

### 2.4 Historical-document migration
`AdminErpGlDocumentMigrationControllerService` imports full documents grouped by `documentType:documentNo`, resolving debit/credit account codes through the same mapping pipeline, with duplicate skip logic, permissions enforcement, and a `postDocuments` import flag. This means TT200/TT133-era history *can* be re-created in the artifact under mapped (new) account codes — **if** the user manually builds correct mappings. Historical documents reference target account ids; the original source keys remain auditable in `ezyerp_gl_migration_records`.

### 2.5 Period/opening locking
- `ezyerp_gl_period_closings` (branch, locked_until_date, action, reason, actor) with lock/unlock controllers; opening-balance validation rejects edits on locked branches (`"locked"` error); document posting lock machinery exists (period-closing steps).
- Regime immutability (`changeRegime` forbidden) is itself a hard lock on chart identity.

---

## 3. Field-level comparison vs Article 29/30

| # | Requirement | Artifact reality | Verdict |
|---|---|---|---|
| 1 | 138 detail (JV capital) → 2281 | No preseeded rule, no JV-contract awareness, no conversion engine. Manual migration mapping can express it row-by-row. Nothing validates the "unfinished BCC contract" condition. | definite capability gap |
| 2 | 2413 unfinished upgrade costs → 2414 | Same — manual mapping only; target account 2414 exists in seeded chart. | definite capability gap |
| 3 | 338 credit detail (dividends) → 332 | Same; detail-level opening balances (object/invoice keyed) can carry the split, but split logic is entirely manual. | definite capability gap |
| 4 | 441 + 466 → 4118 | 441/466 absent from TT99 chart (correctly); conversion possible only via manual mapping; no consolidation tooling (two source accounts → one target is expressible in mappings since mapping is per source_value). | definite capability gap |
| 5 | Detail re-mapping of 111/112/113/121/153/154/156/211/212/213 | Generic machinery; no guidance, no validation. | definite capability gap |
| 6 | Art 29.2 catch-all detail adjustment | Nothing. | definite capability gap |
| 7 | Art 30.3: 412 balance → 4211 with financial-statement disclosure | 412 and 4211 both exist in chart; no conversion transaction support, no disclosure-note tooling. | definite capability gap |
| 8 | Art 30.4: major-repair accrual offset/allocation | No accrual-conversion mechanics. | definite capability gap |
| 9 | Art 30.1: retrospective/simplified/prospective policy machinery, restated comparatives | None — no comparative restatement, no VAS-29 disclosure support. | definite capability gap |
| 10 | Art 30.2: bond discount/premium investor election | None. | definite capability gap |
| 11 | TT99 chart preseeded for fresh initialization | 192-account chart incl. all conversion target accounts, detail rules, role accounts, tax rates, 5 report templates; seeded via one-time initialization. | exact match (fresh installs; full chart fidelity unverified — open question) |
| 12 | Chart transition within an existing installation (TT133→TT99 opt-in, or any re-initialization) | **Impossible**: `ForbiddenActionException("changeRegime")` once `glRegime` is set. No re-initialization path, no account-coexistence design (accounts are keyed by code per single regime), no document-history re-pointing. | definite capability gap |
| 13 | TT200 source chart/data awareness | TT200 regime absent entirely (only TT133/TT99 exist). Migration is Excel-file driven so technically source-system-agnostic, but no TT200-specific mapping templates/knowledge (MISA SME source implies MISA's TT200-era exports but applies no conversion). | definite capability gap |
| 14 | Object/currency/detail preservation in conversion | Opening balances: object type+id, currency OC+base pairs, invoice no/date/due date all preserved per row; validation enforces detail-type consistency. | exact match (structural capability) |
| 15 | Migration completeness checks | Internal: row-level errors abort import; unknown/leaf/inactive account rejection; duplicate keys; bothSides/nature validation; summary reconciliation with hierarchy rollup + balanced flag + issue list. External: nothing ties totals to source-system closing trial balance; skipped-zero-rows counted but unvalidated. | exact match (internal) / definite capability gap (external completeness) |
| 16 | Reconciliation reports | Opening-balance summary (per-account rollup, totals, difference, issues) — exact match. No source-vs-target reconciliation, no conversion-specific report (e.g. "138→2281 movement statement"). | definite capability gap (statutory reporting) |
| 17 | Period/opening locking | Branch `lockedUntilDate` blocks opening-balance mutation; offsetsExist blocks overwriting used balances; period-closing ledger exists. | exact match |
| 18 | Audit trail of conversion | `ezyerp_gl_migration_records` per-record source_key→target id, unique, permanent — strong traceability. | exact match |
| 19 | Preserving TT200/TT133 history under detailed subaccounts | Historical documents importable with mapped accounts; original codes survive only as migration-record source keys, not as accounting-visible data; added subaccounts are user-created leaf accounts under the single immutable regime chart — nothing carries TT200/TT133 chart identity forward. | insufficient evidence (partial capability; no statutory validation possible) |
| 20 | SME choice disclosure / restated comparatives when changing regime (Đ31.3) | No regime-change path at all → requirement moot inside artifact, but artifact gives no support for the disclosure either. | definite capability gap |

Counts: exact match 5 · definite deviation 0 · definite capability gap 12 · insufficient evidence 2 (row 11 partial, row 15 split, counted once each in their primary class; row 19).

---

## 4. Analysis: what a converting company would actually face

A TT200-company adopting EzyERP for fiscal year 2026 must: export opening balances from its old system, **manually perform every Article 29 conversion outside the software** (including judging which 138 balances are unfinished-BCC capital, splitting 338 credit details, merging 441+466 into 4118, moving 412 into 4211, handling repair accruals), build Excel files, manually create account mappings for every source account code, and import. The software will faithfully store object/currency/invoice-level detail, enforce nature/leaf consistency, lock periods, and preserve a per-record audit trail — but it contributes **zero statutory knowledge**: no conversion rules, no completeness proof against the source trial balance, no conversion reports, and no disclosure outputs. A mistake in manual mapping is undetectable by the system (e.g. mapping 138→3381 passes all validation).

Companies already running EzyERP on TT133 who opt into TT99 for 2026 have **no upgrade path at all** — the regime flag cannot change; their only route is a fresh installation plus full data migration through the generic Excel pipeline (with the same absence of statutory support), and there is no documented/tooling-supported procedure for that re-initialization.

---

## 5. Open questions / insufficient evidence

1. Full 192-account chart fidelity vs the official TT99 chart (names, hierarchy, natures, detail rules) — spot checks passed (2281/2414/332/4118/4211/412, absence of 441/466), exhaustive comparison not performed.
2. Whether opening-stock valuation (cost layers) migration is adequate for inventory valuation continuity under TT99 — quantity-focused DDL observed, valuation path not fully traced.
3. Whether `postDocuments` import of historical documents correctly reconstructs debt/inventory/cost side-effects across the conversion boundary (bytecode suggests full posting pipeline reuse, unverified end-to-end).
4. Whether the TT133 report templates and TT99 templates match the official TT99 B01/B02/B03/B09 forms field-by-field (not in scope of this assignment; TT99 report-form fidelity unverified).

## 6. Bottom line

The artifact ships a **genuinely preseeded TT99 regime** (chart, roles, default accounts, closing transfers, tax rates, report templates) for fresh installations, plus strong generic migration plumbing (manual mappings, strict validation, detail preservation, audit trail, locking, internal reconciliation). It contains **zero TT99-specific conversion support**: nothing preseeded or validated for any Article 29 conversion (138→2281, 2413→2414, 338→332, 441/466→4118, detail re-mapping), nothing for Article 30 transition provisions (412→4211, repair accruals, VAS-29 restatements), no source-completeness reconciliation, no chart-transition path for existing installations, and no TT200 awareness. Every statutory conversion judgment is pushed onto the operator with no validation safety net — in the sensitive opening-balance domain, errors would be silent.
