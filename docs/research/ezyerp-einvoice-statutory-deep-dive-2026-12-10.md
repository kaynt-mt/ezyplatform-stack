# EzyERP 0.0.4 — E-Invoice Statutory Deep-Dive (Consolidated Invoice Law)

> **Framework correction note (2026-12-10 second statutory round).** This report is now historical/legal-baseline evidence only. TT91 Article 25(2) repeals TT32/2025, NĐ123/2020 and NĐ70/2025 for post-2026-07-01 use; the controlling current frame is Luật 108/2025 Article 26 + NĐ254/2026 + TT91/2026. The artifact verdicts largely survive because TT91 preserves the adjustment/replacement regime and NĐ254 adds retention-integrity duties, but citations must be re-based before legal reliance.

**Scope.** Artifact-only bytecode/DDL/resource comparison of `ezyerp-0.0.4` (SHA256 `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46`) against Vietnamese consolidated invoice law. No runtime verification, no production/destructive testing. Not legal advice.

**Legal texts — source limitation narrowed but still present.** The consolidated Văn bản hợp nhất 18/VBHN-BTC official PDF (vanban.chinhphu.vn docid=214784) is a scanned image PDF. In the lane environment Vietnamese OCR at statutory citation quality could not be produced, so the lane used the original decree that constitutes the operative core of the consolidation — **Nghị định 123/2020/NĐ-CP** (official gazette PDF, text layer, exact citations below). Parent review then directly read scanned consolidated pages 19–21 and 42–45: they confirm the current consolidated Điều 10.5/10.6 item-content requirements and the current Điều 19 adjustment/replacement requirements as amended by NĐ70/2025. Other merged amendments and TT32/2025/TT-BTC are **not fully verified** here; claims depending on them remain *insufficient evidence*. The artifact-level structural findings do not depend on those later amendments unless explicitly stated. Because 18/VBHN-BTC is a consolidation of those same instruments, article numbers cited are the NĐ123 originals.

**Architecture summary.** `ezyerp_e_invoices` is the only invoice table — no invoice-items table exists; item lines are transient payloads built at issue time (`ErpEInvoiceDataModel.items`). Provider integration is an SPI (`ErpEInvoiceProvider`) with two built-ins: `AdminErpManualEInvoiceProvider` (operator issues on external provider software, then types the number and uploads the file) and `AdminErpSandboxEInvoiceProvider` (simulator). Statuses: `PENDING/PROCESSING/ISSUED/FAILED/CANCELLED` only. Seller identity is populated from **insurance-unit settings** (`AdminEzyERPSettingService.getInsuranceUnitTaxCode/Address/Phone`) — the HR insurance employer record is reused as the invoice seller.

---

## 1. Mandatory invoice contents (NĐ123/2020 Điều 10)

**E1 — Item unit of measure missing (definite deviation for goods).** Điều 10.6(a): each goods line must show **đơn vị tính** (unit: kg, m3, cái…); only services may omit it. `ErpEInvoiceItemModel` fields are exactly `productId, productCode, name, quantity, unitPrice, discountAmount, taxPercent, taxAmount, amount` — **no unit field exists anywhere in the payload**. Goods invoices issued through this payload structurally lack a mandatory content element unless the provider injects it from its own product catalog (unverifiable, and not the artifact's data).

**E2 — Integer-only quantities (definite deviation).** Điều 10.6(a): quantity is written per the unit of measure — which for goods sold by weight/volume/length (kg, m3, m) is inherently decimal. `ErpEInvoiceItemModel.quantity` is `java.math.BigInteger` — **decimal quantities (0.5 m³, 2.75 kg) are unrepresentable** in the artifact's invoice payload.

**E3 — Buyer identity fields (exact match of structure).** Điều 10.5: buyer name/address/tax code as per registration; tax code omittable for buyers without one; foreign buyers may use passport/immigration document instead of address. The table carries `buyer_name, buyer_tax_code, buyer_address, buyer_email` with tax code nullable — structurally consistent. Email is not a statutory field but is the delivery channel. No passport/nationality alternative field for foreign buyers exists (minor gap within an otherwise matching structure — folded into E3 note).

**E3a — Buyer personal identification number missing (definite capability gap under current consolidated text).** Parent direct scan verification shows NĐ70/2025 amended Điều 10.5 so that, when the buyer supplies a tax code or **số định danh cá nhân**, the invoice must show the supplied identifier. The artifact has `buyer_tax_code` but no buyer personal-identification field anywhere in the invoice table or item payload. A buyer whose statutory invoice identifier is a personal identification number rather than a tax code cannot be represented. *Definite capability gap.*

**E4 — Seller identity source (definite capability gap for multi-branch; correctness configuration-dependent).** Điều 10.4: seller name/address/tax code must match the business/branch registration. The artifact populates seller name/tax/address/phone from the single global insurance-unit settings — one seller identity for the whole installation. A multi-branch enterprise issuing invoices under branch tax identities (địa điểm kinh doanh, chi nhánh) cannot be represented: no seller entity, no branch selection, no per-series seller mapping. Even single-entity correctness depends on the operator copying registration data into HR insurance settings.

**E5 — Per-tax-rate breakdown (exact match of structural support).** Điều 10.6: invoice must show VAT totals **per tax rate** ("tổng số tiền thuế giá trị gia tăng theo từng loại thuế suất"). Items carry per-line `taxPercent`/`taxAmount`, so per-rate aggregation is computable by the provider; the persisted invoice stores only single aggregate `amount_before_tax/tax_amount/total_amount`. The artifact neither validates nor stores the per-rate breakdown — whether the issued invoice shows it depends entirely on the provider. *Exact match of payload structure; end-invoice correctness insufficient evidence.*

**E6 — Form symbol/serial/number/lookup code (exact match of structure).** `form_symbol` (mẫu số), `serial` (ký hiệu), `invoice_no`, `lookup_code` (mã tra cứu), `provider_reference` are all persisted. Điều 10.1/10.3 structure representable. Invoice-number continuity/uniqueness rules of Điều 10.3 are provider concerns; the artifact does not enforce them (correctly out of scope for a client system, noted for completeness).

## 2. Timing and aggregate-invoice scenarios

**E7 — Invoice timing control (insufficient evidence, leaning capability gap).** Điều 9.1/9.2/9.3: goods invoiced at ownership/use transfer; services at completion or payment receipt; partial deliveries require per-delivery invoices. The artifact issues invoices manually per contract order (`issueEInvoice` from the orders table; UI guide: "Issue an invoice from the orders table on the details page of a selling contract"). Nothing in bytecode ties issuance to delivery/completion events or warns on late issuance; timing is purely operator judgment. The artifact neither violates nor enforces Điều 9 — classified insufficient evidence since enforcement is arguably out of a recording system's scope, but no supporting control exists.

**E8 — Aggregate/retail end-of-day invoices (definite capability gap).** Điều 9.4 and related provisions allow/ aggregated invoicing for high-frequency retail from end-of-day summaries (bảng kê bán lẻ). The artifact's model is strictly one-invoice-per-order ("Each order has at most one invoice that is not cancelled" — `erp_e_invoices_guide`); there is no aggregate-invoice construction from multiple retail sales, no bảng kê linkage. Retail/aggregate scenarios are unrepresentable.

## 3. Issue / cancel / adjust / replace workflows (NĐ123 Điều 19)

**E9 — Adjustment and replacement invoices entirely absent (definite capability gap).** Điều 19.2(b): errors in tax code, amounts, tax rate, or goods specification after the invoice is sent to the buyer must be handled by an **adjustment invoice** or a **replacement invoice**, each carrying mandatory reference text — "Điều chỉnh cho hóa đơn Mẫu số… ký hiệu… số… ngày…" / "Thay thế cho hóa đơn…" — i.e. a mandatory link to the original invoice, plus an optional written agreement record. The artifact has **no adjustment/replacement invoice type, no linkage field to an original invoice, no adjustment-reason/agreement records, no status beyond CANCELLED**. `reissueEInvoice` re-issues the same invoice row after failure — it is a retry of failed issuance, not the statutory replacement workflow. After cancellation the operator can issue a *new unlinked* invoice for the order — which does not reproduce the statutory chain.

**E10 — Cancellation legality conditions not enforceable (definite capability gap).** Điều 19.1: cancellation is proper only for coded invoices **not yet sent to the buyer** (with tax-authority notification mẫu 04/SS-HĐĐT); invoices already sent must go the adjustment/replacement route. The artifact allows `cancelEInvoice` on issued invoices with only a free-text reason; there is no sent-to-buyer state, no 04/SS-HĐĐT notification record, no blocking of cancellation where adjustment is legally required. (For API providers, the provider itself may enforce this — but the artifact neither knows nor checks.)

**E11 — Error-correction audit trail (definite capability gap).** Beyond `cancel_reason`/`error_message` strings on the single row, there is no invoice-history/audit table: no record of what was wrong, which correction path was chosen, the bilateral agreement document, or the chain original → adjustment/replacement. The statutory correction narrative cannot be reconstructed from artifact data.

## 4. Provider/manual file validation, XML vs PDF, data transfer, retention

**E12 — Manual-entry validation depth (insufficient evidence, structural concern documented).** The manual flow is "issue on the provider software, then enter its form symbol, serial and number and upload its file" (UI guide). The upload path stores whatever file is uploaded (`ErpFormFileModel.extension/contentType` passed through to media storage); no bytecode evidence of XML schema validation, format checking, or consistency checking between entered numbers and file content. Whether uploaded files are the legal XML invoice or mere PDF representations is unchecked. *Insufficient evidence for any validation; definite absence of XML validation in analyzed code.*

**E13 — XML/PDF legal distinction (definite capability gap).** Under the consolidated regime the e-invoice legally **is the XML data**; PDF/printouts are mere representations (bản thể hiện). The artifact treats the invoice file as an opaque media blob with no format semantics — it cannot distinguish or enforce XML-first retention, and a manual workflow in which operators upload only PDF representations is fully possible without any warning.

**E14 — Tax-authority data transfer (insufficient evidence by design).** Data transfer to the tax authority (có mã/không mã flows of NĐ123 Điều 22/Chương III) is delegated to external providers through the SPI; the artifact transmits nothing to the tax authority itself and records only `provider_reference`/status. Correctness of transfer is entirely provider-dependent — insufficient evidence at artifact level, and a deliberate architectural note rather than a defect.

**E15 — Retention evidence (insufficient evidence, one structural gap).** Statutory retention requires keeping complete invoice data for the statutory period. The artifact persists header-level metadata plus one media file but **never persists invoice item lines** (no items table) — for API-issued invoices the artifact cannot reconstruct invoice content unless the media file was downloaded and retained. `deleteEInvoice` exists and removes rows (with media cleanup); applicable-legality depends on which statuses are deletable — insufficient evidence. Overall retention of complete invoice content is provider/file dependent.

## 5. Cross-cutting

- Item lines are recomputed from order/contract data at issue time; because they are not persisted, later product/order edits leave no trace of what was actually invoiced inside the artifact — amplifies E11/E15.
- Buyer data copied from partner+order at creation (`erp_e_invoice_details_guide`) — operator-editable afterwards? No evidence of locking buyer fields after issuance; insufficient evidence.
- Two built-in providers only (manual, sandbox); real provider integrations (VNPT, Viettel, MISA…) are extension-point dependent — nothing statutory can be verified for them.

## Classification tally — overlapping classifications

| Classification | Count | Items |
|---|---|---|
| Exact match (structure) | 4 | E3, E5, E6 (+E4 single-entity structure) |
| Definite deviation | 2 | E1 unit missing, E2 integer-only quantity |
| Definite capability gap | 8 | E3a buyer personal identification, E4 multi-branch, E8 aggregate, E9 adjust/replace, E10 cancel conditions, E11 audit trail, E13 XML/PDF |
| Insufficient evidence | 5 | E5-end-invoice, E7 timing, E12 validation, E14 transfer, E15 retention |

Counts overlap because several claims have both a structural exact-match aspect and an end-to-end insufficient-evidence aspect; they are not a partition of exactly 15 independent claims.
