# EzyERP 0.0.4 — Runtime Legal-Fixture Rehearsal Evidence (sandbox)

> **Framework correction note (2026-12-10 second statutory round).** Runtime HTTP/SQL facts in this rehearsal remain evidence of artifact behavior, but legal interpretation must use the current framework: TT89/TT90/NĐ252 for post-2026-07-01 tax filing and TT91/NĐ254 for e-invoice. In particular the exported `80/2021/TT-BTC` label is now evidence of a repealed-framework label for current periods, not merely harmless metadata.

**Environment:** isolated Docker Compose sandbox on the lane VM (project `ezyplatform-sandbox`, MySQL 8.0 + core 1.6.3, admin `127.0.0.1:19090`). Installed from the marketplace at runtime: ecommerce 1.6.2, ezyarticle 1.5.9, ezycrm 0.6.3, ezylogin 0.4.9, ezymail 0.3.4, accounting 0.3.9, ezyerp 0.0.4 (all verified in-container via `module.properties`). ezypayment 0.2.6 install was still running when fixtures executed and is not needed by any fixture below. All evidence is disposable-sandbox only; no production, no real provider, no external filing. Credentials redacted (sandbox-generated random admin password stored only in the lane workspace).

> **Parent correction/spot-check note.** Parent inspected the raw evidence bundle and artifact bytecode/DDL before inclusion. The XML shape, empty taxpayer header fields, wrong-mapping preview/import evidence, duplicate invoice issuance, bogus-upload acceptance, and seeded account detail-rule absence are supported. Three points are narrowed before reliance: (1) conversion detail loss is proven for the seeded chart configuration; a later follow-up runtime fixture proved a manual detail-rule escape path exists, but it is unguided and not seeded; (2) cancellation demonstrably preserves number/reference fields on the e-invoice row itself, while a later three-stage fixture runtime-confirmed issuance overwrites and cancellation wipes the GL document tax-row invoice fields; (3) the single 15% CIT data point did not settle rate-tier logic at the time, but a later decisive fixture runtime-confirmed current-period rather than prior-year tier basis. See [ezyerp-runtime-followup-legal-fixtures-2026-12-10.md](ezyerp-runtime-followup-legal-fixtures-2026-12-10.md).

**Method:** exact HTTP requests against `/ezyerp/api/v1` with a bearer token from `POST /api/v1/login`, plus direct MySQL reads through `docker compose exec -T mysql`. Evidence JSON files: `evidence-f1-init.json`, `evidence-f1-migration.json`, `evidence-f2-einvoice.json`, `evidence-f3-tax.json` in the lane workspace; raw XML exports preserved.
**Classification per fixture:** runtime-confirmed exact behavior / runtime-refuted artifact inference / insufficient runtime evidence / blocked.

---

## Fixture 1 — TT99 initialization, opening-balance migration, regime lock

### 1.1 Initialization (runtime-confirmed exact behavior)
- `POST /ezyerp/api/v1/gl-initialization` `{regime:"TT99", fiscalYearStartMonth:1, startDate:1767225600000, baseCurrencyId:6 (VND), headOfficeCode:"HO", …}` → **HTTP 200** `{"regime":"TT99","addedAccounts":192,"addedDetailRules":62,"addedDefaultAccounts":149,"addedTransferAccounts":29,"addedTaxRates":10,"addedRoles":7,"headOfficeBranchId":1,"retailCustomerPartnerId":1}`.
- Re-running the same payload (TT99 again) → 200, all `added*` counts 0 (idempotent).
- **Regime change attempt**: identical payload with `regime:"TT133"` after TT99 → **HTTP 400 `{"regime":"locked"}`**. Runtime-confirms the artifact inference that chart transition is impossible by design; no TT133→TT99 path exists.
- DB evidence: chart persisted in the **accounting plugin's** tables, not ezyerp's — `accounting_ledger_accounts` (192 rows, `regime` column = `TT99` uniformly; parent DDL spot-check shows `UNIQUE(code)`, preventing overlapping chart codes from coexisting in one installation) and `accounting_ledger_account_detail_rules`. Conversion-relevant rows verified: `138` id 25 (BOTH, non-leaf), `1381/1383/1388` leaf children, `2281` id 57 (DEBIT, leaf), `2414` id 69, `332` id 74, `4118` id 133, `335` id 90; `441`/`466` absent. Parent artifact spot-check confirms the same seeded detail-rule facts: `1388` has an optional PARTNER rule, while **2281/2414/332 have no detail rules at all**.

### 1.2 Migration mappings + wrong-mapping acceptance (runtime-confirmed exact behavior)
- `PUT /gl-data-migration/mappings` requires a registered source code — arbitrary `sourceCode:"CONV2026"` → 400 `{"sourceCode":"invalid"}`; using `GENERIC_EXCEL` → 204. Three test mappings persisted in `ezyerp_gl_migration_mappings`: `1388→57 (2281)` correct-Article-29-style, `1381→69 (2414)` **deliberately wrong**, `1383→74 (332)` nature-mismatch.
- `POST /gl-data-migration/preview` (multipart xlsx) → mapping resolution evidence: all three resolve `matchType:"MAPPED"` regardless of semantic correctness; TT200-only account `441` → `matchType:"NOT_FOUND"` + error `rows[5].accountId:"notFound"`; nature-mismatch debit row onto credit-nature 332 → `rows[4].debitOc:"invalidNature"`. **The only nets are mechanical (leaf/nature/existence) — zero statutory or semantic validation.**
- **Critical detail-loss finding (runtime-confirmed):** the economically correct conversion payload — `1388` with `objectType:PARTNER`, object, invoice no/date/due date — **fails validation when mapped to 2281**: `{"rows[2].objectType":"invalid"}` because target 2281 has no detail rules in the seeded chart. The same row stripped of object/invoice detail passes with `errorRows:0`. So the migration pipeline **cannot carry partner/invoice detail across the 138→2281 conversion in the seeded configuration** unless users manually alter account detail rules — and nothing warns about this. A later follow-up proved those rules can be altered manually through the accounting plugin API, but the software does not seed or guide that migration requirement.
- `POST /gl-data-migration/import` with the stripped file (incl. the deliberately wrong `1381→2414` row) → **HTTP 200, status COMPLETED, successRows 2, errorRows 0**. DB evidence: `ezyerp_gl_opening_balances` row 2 = account **2414 "Nâng cấp, cải tạo TSCĐ"** debit 50,000,000, object_type NONE — a receivable silently sitting on a fixed-asset-upgrade account. Migration records keyed `1381|NONE||VND|` → target id 2 (audit trail works).

### 1.3 Reconciliation (runtime-confirmed exact behavior)
- `GET /gl-opening-balances/summary?branchId=1` → `totalDebit:"150000000", totalCredit:"0", difference:"150000000", balanced:false` with per-account rollup. **Internal-consistency only**: no source-system trial-balance tie-out exists, the wrong-mapping balance is invisible as a risk, and **nothing blocks or even warns at import time about the 150tr debit/credit imbalance** — import succeeded with zero credits. `balanced:false` is a report flag, not a control.

Fixture-1 verdicts: regime lock, idempotent init, mapping machinery, wrong-mapping silent acceptance, detail-loss on conversion, internal-only reconciliation, no equilibrium enforcement — all **runtime-confirmed exact behavior** consistent with the artifact analysis. Nothing artifact-inferred was refuted.

---

## Fixture 2 — e-invoice lifecycle

Setup: MANUAL provider active by default (`GET /integration-services?type=E_INVOICE` → MANUAL `alwaysActive:true, defaultService:true`; SANDBOX provider listed but not needed). Test document: `POST /gl-documents/add` type SALES (paymentMethod must be `CASH|BANK|CREDIT` — enum discovered at runtime after a 400), debit 131/credit 5111 amountOc 110,000,000 → document id 1; `POST /gl-documents/1/post` → `status:"POSTED"`.

- **Issuance**: `POST /e-invoices {"glDocumentId":1}` → 200, invoice id 1 status PENDING, provider MANUAL, amounts taken from document lines/taxes (amountBeforeTax 110tr, taxAmount 0). Runtime-confirms: **no invoice line items exist** — only header totals derived from GL lines.
- **Manual issue**: `PUT /e-invoices/1/issue` `{formSymbol:"1", serial:"C26TAA", invoiceNo:"0000001", lookupCode:"TESTLOOKUP1", issuedAt:…}` → 200. DB: status ISSUED, all number fields persisted; `buyer_tax_code` empty (partner had none — no blocking).
- **Cancel of ISSUED invoice** (the post-NĐ70-illegal path): `PUT /e-invoices/1/cancel {"cancelReason":"Sai sót…"}` → **HTTP 200**, DB status → CANCELLED, `cancelled_at` set. **References are NOT scrubbed**: form_symbol/serial/invoice_no/lookup_code/gl_document_id all remain on the row. (Runtime nuance vs the artifact lane's scrubbing inference — see below.)
- **Duplicate issuance**: `POST /e-invoices {"glDocumentId":1}` again after cancel → **HTTP 200, new invoice id 2** for the same posted document. Then `PUT /e-invoices/2/issue` with **the identical formSymbol/serial/invoiceNo/lookupCode as the cancelled invoice** → **HTTP 200**. Runtime-confirmed: no uniqueness control on invoice numbers, no one-invoice-per-document control; duplicates are silently possible.
- **Adjustment/replacement/notification absence**: `PUT /e-invoices/1/adjust`, `/replace`, `POST /adjustment`, `/replacement`, `/notify-error` → all genuine **404 `{"error":"404"}`** (not the HTML trap). Runtime-confirmed absence.
- **File upload validation**: `POST /e-invoices/2/file` with bogus non-schema XML (`<notValidInvoiceXml>`) → **HTTP 200 accepted**; random binary garbage named `invoice.xml` → **HTTP 200 accepted**. Runtime-confirmed: no XML schema, well-formedness, or even content-type validation on manual file upload.

Fixture-2 verdicts: all artifact-lane inferences **runtime-confirmed exact behavior** (cancel-ISSUED workflow, duplicate issuance, no adjustment regime, no XML validation). One partial refinement: cancellation does not scrub stored number/reference fields on the invoice row itself (they persist); the artifact lane's "scrubbing" concern was later runtime-confirmed on the GL document tax-row side: issuance overwrote operator-entered invoice values and cancellation blanked them.

---

## Fixture 3 — VAT/CIT declaration output smoke

- `POST /gl-tax-declarations/add` `{"formCode":"01/GTGT","formVersion":"80/2021/TT-BTC","branchId":1,"periodType":"MONTH","periodValue":"202601"}` → 200, declaration id 1. (periodValue format is `YYYYMM`/`YYYYQn`/`YYYY` — discovered after five 400s; the API gives no format hints.)
- Declaration detail: exactly **25 indicators** (22–43 range incl. 32a, 39a, 40a, 40b) — the adjustment rows **37/38/39a/40b/42 exist in the form shape but are all value 0**; `PUT /gl-tax-declarations/1` attempting to set indicator 37 → 400 `{"fields":"invalid"}` (no accepted input path found; consistent with the artifact finding of hard-coded zeros — evidence class: runtime-consistent, exact input-path absence not exhaustively proven).
- `POST /gl-tax-declarations/1/export {"fileType":"XML"}` + download → runtime XML file (preserved): root `<Form code="01/GTGT" periodType="MONTH" version="80/2021/TT-BTC">` with `<Header>` containing **empty** `<taxpayerName/><taxpayerTaxCode/><taxpayerAddress/>` (despite branch tax code existing) and flat `<ct22>0</ct22>…` elements. **Runtime-confirmed: custom generic XML, not the GDT/HTKK tờ khai schema** (no `HThong`/`NNT`/`TKhai` structure) — not uploadable to the tax portal as-is.
- CIT: `03/TNDN` YEAR 2026 declaration → export XML same generic `<Form>` shape, 27 indicators. **Notable runtime observation**: engine computed `ctrevenue=110,000,000` (picked up the December-2026 posted sales document within year 2026 — correct period behavior), `ctC8=15` (tax rate **15%**), `ctC9=16,500,000` exactly 15% of revenue, `ctC15=ctD=ctG=16,500,000`. The 15% corresponds to the 2025-CIT-law small-enterprise tier (revenue ≤ 3 tỷ); whether the engine chooses the tier correctly by revenue thresholds or applies 15% unconditionally **could not be determined from one data point — insufficient runtime evidence**; this refines (not refutes) the artifact lane's "wrong rate" suspicion and needs a >3tỷ/≤3tỷ comparative fixture to settle. No quarterly provisional/80% tracking elements appear anywhere in the form shape (consistent with artifact finding).

---

## Cross-cutting runtime facts (new, not in artifact reports)

1. GL chart of accounts lives in the **accounting plugin** tables (`accounting_ledger_accounts`/`…_detail_rules`) — ezyerp initialization writes into another plugin's schema. Parent DDL spot-check shows `UNIQUE(code)`, so two overlapping statutory charts cannot coexist as rows in the same installation even apart from the API regime lock.
2. `paymentMethod` is mandatory for SALES documents with enum `CASH|BANK|CREDIT` (undocumented in API errors beyond `invalid`).
3. Migration `sourceCode` must be a registered source (`GENERIC_EXCEL`/`MISA_SME`) — confirmed by `GET /gl-data-migration/options` listing exactly those two with all 9 data types.
4. Sandbox provider SANDBOX exists in integration-services listing with `environmentSupported` — not needed for fixtures since MANUAL is default-active.
5. ezypayment absence did not block any fixture (GL documents/invoices/declarations all operable without it).

## Not verified / insufficient runtime evidence

- Whether users can add detail rules to seeded accounts (e.g. give 2281 a PARTNER rule) through any API/UI — the conversion detail-loss might be escapable if so; not tested (time).
- CIT rate-tier selection logic (15% observed on one micro-revenue data point only).
- Whether cancel-of-ISSUED scrubs references on the GL document/order side (invoice-row references demonstrably persist).
- SANDBOX provider toy-XML shape, contract-order-based issuance path, XML/PDF upload of a *well-formed* file, `submit`/`supplement`/`reconciliation` endpoints, journal export.
- TT133 initialization in a separate fresh DB was unnecessary: the regime lock was already proven by the TT99→TT133 direction (same validator path).
