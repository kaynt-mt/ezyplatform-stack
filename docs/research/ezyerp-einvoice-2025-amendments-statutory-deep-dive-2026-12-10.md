# EzyERP 0.0.4 — E-Invoice Statutory Deep-Dive (NĐ123/2020 consolidated as amended by NĐ70/2025, TT78/2021, TT32/2025)

> **Framework correction note (2026-12-10 second statutory round).** This lane is useful **historical** analysis of NĐ123/NĐ70/TT78/TT32, not the controlling current baseline. TT91 Article 25(2) repeals TT32/2025, NĐ123/2020 and NĐ70/2025 from 2026-07-01; use Luật 108/2025 + NĐ254/2026 + TT91/2026 for current periods. The cancellation/correction verdict survives because TT91 Article 10 preserves adjustment/replacement requirements and Article 10(5)(c.4) requires adjustment even for later-cancelled covered transactions.

**Artifact:** `ezyerp` 0.0.4 for platform 1.6.3, SHA256 `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46`, downloaded from the exact released-projects endpoint.
**Method:** CFR-decompiled bytecode of `ezyerp-admin-plugin-0.0.4` + `ezyerp-sdk-0.0.4`, SQL DDL (`resources/scripts/e-invoice.sql`, `alter-tables-2/3.sql`), admin UI templates. No runtime testing, no production access.
**Legal baseline (original official texts):**
- Nghị định 123/2020/NĐ-CP — full text extracted from Công báo số 1011+1012 (01/11/2020), digitally signed Công báo PDF (congbaocdn.chinhphu.vn, `32290/32999-1-20201011-1012123-2020-nd-cp.pdf`).
- Nghị định 70/2025/NĐ-CP (effective 01/06/2025) — full text from Công báo số 613+614 (02/4/2025) signed PDF (`44623/55799-1-2025613-61470-2025-nd-cp.pdf`).
- Thông tư 78/2021/TT-BTC — full text from Công báo số 849+850 (12/10/2021) signed PDF (`34547/37156-1-2021849-85078-2021-tt-btc.pdf`).
- Thông tư 32/2025/TT-BTC (signed 31/5/2025) — full text from Công báo số 765+766 (21/6/2025) signed PDF (`45039/56688-1-2025765-76632-2025-tt-btc.pdf`).
- Cross-reference: consolidated 18/VBHN-BTC scanned PDF (vanban.chinhphu.vn) was downloaded; the consolidated content was verified article-by-article against the exact amendment instructions in NĐ70 above (NĐ70 item 7 = Điều 10 amendments, item 13 = Điều 19 replacement, item 6 = Điều 9 amendments, item 8 = Điều 11 replacement, item 14 = Điều 22 amendments). Parent coordinator independently verified Điều 10.5(b), 10.6, 19 directly on the consolidated scan.
- Verdict classes: **exact match** / **definite deviation** / **definite capability gap** / **insufficient evidence**.

---



**Parent spot-check note.** Parent direct bytecode inspection confirmed the decisive implementation facts behind the most severe claims: `ErpEInvoiceResultModel` has no MCCQT/tax-authority-code field; the provider SPI has only issue/check/cancel/download and no adjustment/replacement/notification operation; cancellation is accepted only for `ISSUED` invoices with a free-text reason and then calls `clearInvoiceNumber`; deletion is restricted to `PENDING`/`FAILED`. Parent also directly read consolidated-scan pages confirming the amended Điều 10 item-content requirements and current Điều 19 adjustment/replacement requirements. These checks support, but do not independently re-prove every legal-form extraction in, the classifications below.
## 1. Artifact e-invoice implementation inventory (exact evidence)

### 1.1 Persistence (DDL)
`resources/scripts/e-invoice.sql` creates exactly one table, `ezyerp_e_invoices`: `id`, `contract_id`, `contract_order_id`, `order_id`, `gl_document_id` (added in `alter-tables-3.sql`), `provider_code`, `buyer_name`, `buyer_tax_code` (nullable, varchar 50), `buyer_address`, `buyer_email`, `currency_id`, `amount_before_tax`/`tax_amount`/`total_amount` (char(85) decimal strings), `form_symbol` (varchar 20), `serial` (varchar 20), `invoice_no` (varchar 50), `lookup_code` (varchar 100), `provider_reference`, `media_id`, `issued_at`, `cancelled_at`, `cancel_reason`, `error_message`, creator fields, `status`, timestamps.

**There is no invoice-items table at all.** Line items exist only transiently in the provider-call model `ErpEInvoiceDataModel.items` and are never persisted in ezyerp's own schema. No adjustment/replacement linkage columns (no `original_invoice_id`, no adjustment type, no reference text), no seller identity columns, no payment-method column, no tax-authority-code (MCCQT) column, no signing-timestamp columns other than `issued_at`, no XML payload column (only `media_id` pointing at a media file).

### 1.2 Model classes (bytecode)
- `ErpEInvoiceItemModel` (sdk): fields exactly `productId, productCode, name, quantity (BigInteger), unitPrice, discountAmount, taxPercent, taxAmount, amount`. **No unit-of-measure field. `quantity` is `java.math.BigInteger` — decimal quantities (e.g. 1.5 kg) are not representable.**
- `ErpEInvoiceModel` / `ErpEInvoiceDataModel`: invoice header + `contractNumber/orderCode/glDocumentNo/currencyCode` + items list.
- `ErpEInvoiceContext`: `config`, `sellerName`, `sellerTaxCode`, `sellerAddress`, `sellerPhone` — populated in `AdminErpEInvoiceControllerService.getEInvoiceContext` from **global singleton settings**: `settingService.getSigningOrganizationName()`, `getInsuranceUnitTaxCode()`, `getInsuranceUnitAddress()`, `getInsuranceUnitPhone()`. One seller identity per installation; **no per-branch seller identity**; the seller tax code is literally read from the insurance-unit settings keys.
- `ErpEInvoiceResultModel`: `status, formSymbol, serial, invoiceNo, lookupCode, providerReference, issuedAt (long), file (ErpFormFileModel), message` — **no tax-authority code (MCCQT) anywhere in the SPI result contract.**
- `ErpEInvoiceStatus` enum: `PENDING, PROCESSING, ISSUED, FAILED, CANCELLED` — no ADJUSTED/REPLACED concepts.

### 1.3 Provider SPI and implementations
`ErpEInvoiceProvider` interface methods exactly: `isIssuedByApi()`, `issueInvoice(data, ctx)`, `checkResult(invoice, ctx)`, `cancelInvoice(invoice, reason, ctx)`, `downloadInvoiceFile(invoice, ctx)`. **No adjust/replace operations, no Mẫu 04/SS-HĐĐT notification operation, no XML-schema validation, no signing operation in the contract.**
Only two implementations exist in the artifact:
- `AdminErpManualEInvoiceProvider` — a no-op class (code `MANUAL`, always active): every method is the interface default; it never produces or transmits anything.
- `AdminErpSandboxEInvoiceProvider` — simulates issuance; generates a toy XML file (see §6). Its configurable `formSymbol` default `"1"`, `serial` default `"C26TSB"`.
**No production vendor integration (no MISA/VNPT/Viettel/Sinvoice/any T-VAN code) exists anywhere in the artifact.**

### 1.4 Workflows (bytecode, `AdminErpEInvoiceControllerService` / `AdminErpEInvoiceValidator`)
- **Issue from contract order** (`issueEInvoice`): buyer fields copied from partner (`name/taxCode/address/email`); `amountBeforeTax = order.totalAmountMoney − order.tax`; items built from order products: `quantity = orderProduct.amount` (BigInteger), `unitPrice = orderProduct.price`, `taxPercent/taxAmount` per line, `amount = unitPrice × quantity − discountAmount`. No timing rule checks; issuance is whenever an admin clicks.
- **Issue from GL document** (`issueGlDocumentEInvoice`): only `SALES` documents; `amountBeforeTax` = Σ line `amountOc`; `taxAmount` = Σ VAT taxes; per-line tax percent resolved from line tax or the single document-level tax rate; `quantity` forced to `BigInteger.valueOf(line.quantity)` or `1` — note `line.getQuantity()` is a `long` compared `> 0`, i.e. GL quantities are also integral in this path.
- **Validator issuance gates:** contract order status `ADDED`, contract direction `SELL`, order not in DRAFT/INVALIDATED/EXPIRED/REJECTED/DELETED, and *one active invoice per order/GL document* (`getActiveEInvoiceByOrderId`/`...ByGlDocumentId` duplicate check). **No validation of buyer tax-code/personal-ID semantics, no validation of serial structure, no validation of invoice content completeness.**
- **Manual issuance** (`validateIssueEInvoiceManually`): invoice in PENDING or ISSUED; provider must be non-API; required free-text `formSymbol` (≤20), `serial` (≤20), `invoiceNo` (≤50); optional `lookupCode`; `issuedAt` must be ≤ now. **The admin types in whatever numbers they want — there is no check that the invoice was actually created, signed, coded or transmitted anywhere, and no file is required.**
- **Cancel** (`validateCancelEInvoice` + `cancelEInvoice`): allowed from status `ISSUED` with only a non-blank free-text `cancel_reason` (≤500 chars). Sets status `CANCELLED`, stores `cancelled_at`/`cancel_reason`, and **clears the recorded invoice number** (`clearInvoiceNumber`). No buyer agreement, no Mẫu 04/SS-HĐĐT, no replacement/adjustment invoice, no check whether the invoice was transmitted to the tax authority.
- **Reissue**: allowed from PENDING/FAILED.
- **Delete** (`validateDeleteEInvoice`): allowed only for PENDING/FAILED — deletes the row and permanently deletes the media file (`deleteMediaPermanently`). Issued/cancelled invoices cannot be deleted (positive control).
- **File storage:** invoice files live in the generic media store (`media_id`), streamed through `contractMediaService.streamMedia`; the sandbox/manual files are just byte blobs — no format enforcement, no integrity/signature verification on upload (`uploadEInvoiceFile` accepts any file).
- Cross-feed: on issuance, `saveInvoiceNumber` writes form+serial+number into the ecommerce order record and into the GL document VAT invoice book (`updateGlDocumentTaxInvoices`) — linking invoice identity into the VAT declaration lane.

---

## 2. Invoice content fields (Điều 10 as amended by NĐ70 item 7)

### 2.1 Seller identity (Điều 10.4)
Law: invoice must show seller name/address/tax code exactly per registration certificates.
Artifact: seller fields exist only in the transient `ErpEInvoiceContext` (single installation-wide identity read from settings incl. insurance-unit keys); nothing is persisted per invoice, nothing per branch. Verdict: **definite deviation** (branch operations cannot be represented; seller identity on a stored invoice is not reproducible from the artifact's own data) — partially **capability gap** for multi-branch sellers.

### 2.2 Buyer identity incl. personal ID (Điều 10.5 as amended)
Law (NĐ70 item 7a exact text): “5. Tên, địa chỉ, mã số thuế **hoặc mã số đơn vị có quan hệ với ngân sách hoặc số định danh cá nhân** của người mua … Trường hợp người mua cung cấp mã số thuế, số định danh cá nhân thì trên hóa đơn phải thể hiện mã số thuế, số định danh cá nhân.” Also: foreign customers may use passport number + nationality instead of address.
Artifact: `buyer_tax_code` (varchar 50, free text, nullable), `buyer_name`, `buyer_address`, `buyer_email`. The single free-text field can physically hold a personal-ID string, but there is **no field distinguishing tax code vs personal identification number vs budget-unit code vs passport**, no buyer phone, no bank account, no nationality. In the TT78 XML schema these are distinct elements (MST vs CCCDan/MDQHNS vs passport info). Verdict: **definite capability gap** (typed buyer-ID fields); insufficient evidence that a downstream provider could reconstruct the distinction — nothing in the SPI carries it, so effectively **definite deviation** for buyers who supply a personal ID (the data cannot be transmitted in the correct schema element through this SPI).

### 2.3 Line items (Điều 10.6(a) as amended)
Law: each line requires tên hàng hóa/dịch vụ (Vietnamese), **đơn vị tính** (unit of measure, mandatory for goods), **số lượng** (Arabic numerals — decimal quantities are routine), **đơn giá** per unit, thành tiền.
Artifact evidence:
- `ErpEInvoiceItemModel` has **no unit-of-measure field** — definite capability gap (goods invoices cannot be correctly constructed).
- `quantity` is `BigInteger` in both paths (`toEInvoiceItem`: `orderProduct.getAmount()` BigInteger; `toGlDocumentEInvoiceItem`: `BigInteger.valueOf(line.getQuantity())` with `long` quantity) — **definite deviation**: decimal quantities (0.5 tấn, 1.75 m³) cannot be represented even though Điều 10.6(a.3) requires quantity per the unit of measure.
- Item name/product code present — exact match for that sub-element.
- No persisted item lines at all (no items table) — definite capability gap: after issuance the artifact cannot re-render or re-transmit the invoice content it claims was issued; the invoice of record is whatever bytes sit in the media store.
- No support for bảng kê (detailed list) attachment mechanics referenced in Điều 10.6(a.3) (“kèm theo bảng kê số…”) — capability gap.

### 2.4 Per-rate VAT totals (Điều 10.6 opening sentence)
Law: “…thành tiền chưa có thuế giá trị gia tăng, thuế suất thuế giá trị gia tăng, **tổng số tiền thuế giá trị gia tăng theo từng loại thuế suất**, tổng cộng tiền thuế giá trị gia tăng, tổng tiền thanh toán đã có thuế giá trị gia tăng.”
Artifact: invoice stores exactly one `amount_before_tax`, one `tax_amount`, one `total_amount`. Items carry per-line `taxPercent/taxAmount`, but no grouping into per-rate totals exists in the model, the SPI, or the DDL (the TT78 schema element `TToan/LTSuatu` rate-schedule cannot be populated for mixed-rate invoices). Verdict: **definite capability gap** for multi-rate invoices; exact-match arithmetic only for single-rate trivial cases.

### 2.5 Amount in words, currency, discounts
Law: total payment in digits **and in words** (10.6(d)); commercial-discount/promotion display (10.6(đ)); foreign-currency rules incl. exchange rate display (10.13(c)).
Artifact: no amount-in-words generation anywhere (grepped — none); `discountAmount` exists per line — partial match; `currencyId`+ISO code exists but **no exchange-rate field**. Verdicts: amount-in-words **definite capability gap**; exchange rate **definite capability gap**; line discount **exact match** (item level only — no invoice-level chiết khấu thương mại mechanics).

### 2.6 Payment method
Standard invoice content per display templates (TT78 Phụ lục II) includes “Hình thức thanh toán”. Artifact: no payment-method field anywhere in model/DDL/SPI. **Definite capability gap.**

### 2.7 Serial structure (TT78 Điều 4 as amended by TT32 Điều 5)
Law: ký hiệu mẫu số = one digit 1–9 (TT32 added 7/8/9 for commercial-invoice and integrated-fee types); ký hiệu hóa đơn = 6 chars `C|K` + 2-digit year + type letter `T/D/L/M/N/B/G/H/X` + 2 seller-defined letters; invoice number max 8 digits, continuous ascending (Điều 10.3).
Artifact: `formSymbol`/`serial` are free-text ≤20 chars with zero structural validation; the sandbox default `C26TSB` happens to be structurally valid but nothing enforces structure, year-currency, or type letters; `invoice_no` free-text ≤50 chars, no numeric/ordering/uniqueness control (uniqueness across the series is not enforced — only one-active-invoice-per-order is enforced). Numbering continuity/ascending is entirely the operator's problem. Verdict: **definite capability gap** (no series management, no structural validation, no numbering control).

### 2.8 Reduced-VAT invoice wording (NĐ174/2025 + NQ204)
Law (verified in the VAT lane report): deduction-method sellers write rate “8%” on the invoice; direct-method sellers must note “đã giảm … (số tiền) tương ứng 20% mức tỷ lệ % để tính thuế giá trị gia tăng theo Nghị quyết số 204/2025/QH15”.
Artifact: nothing — no reduced-VAT wording support, no 8% rate constants in the invoice path, no deduction-note templating. Verdict: **definite capability gap** (same finding as VAT lane, confirmed at invoice level: `ErpEInvoiceItemModel.taxPercent` is free numeric input per line, so an 8% value can be typed but no statutory wording mechanics exist).

---

## 3. Digital signature and timestamps

Law:
- Điều 10.7(b): seller digital signature mandatory on e-invoices (organization's digital signature), except enumerated khoản-14 cases.
- Điều 10.9 as amended by NĐ70 item 7c: “Thời điểm ký số trên hóa đơn điện tử … Trường hợp hóa đơn điện tử đã lập có thời điểm ký số trên hóa đơn khác thời điểm lập hóa đơn thì thời điểm ký số và thời điểm gửi cơ quan thuế cấp mã … hoặc thời điểm chuyển dữ liệu hóa đơn điện tử đến cơ quan thuế … **chậm nhất là ngày làm việc tiếp theo kể từ thời điểm lập hóa đơn**”.
- Điều 12.2: invoice format = business-data component + **digital-signature-data component** (+ tax-code component for coded invoices).

Artifact evidence:
- **No digital-signature code exists anywhere in the artifact** — no signing, no certificate management, no signature verification, no signature component in generated files. The SPI delegates everything to a provider, but the only shipped providers are Manual (nothing) and Sandbox (nothing). Verdict: **definite capability gap** as shipped; architecturally delegated — insufficient evidence any real provider integration could be added without core model changes (see MCCQT below).
- Timestamps: only `issued_at` (single datetime, admin-editable in manual flow, merely bounded `≤ now`). No creation time vs signing time distinction, no next-working-day transmission deadline enforcement or even tracking. Verdict: **definite capability gap** (no signing-timestamp semantics); **insufficient evidence** for deadline compliance since transmission time is never recorded.

---

## 4. Tax-authority code (MCCQT) and lookup codes

Law: coded invoices carry the tax authority's code (Điều 10.10); the code is the invoice's legal validity token.
Artifact: **no MCCQT field in the DDL, the model, or the SPI result contract** — `ErpEInvoiceResultModel` has `formSymbol/serial/invoiceNo/lookupCode/providerReference` only. Even if a real provider were integrated, the tax-authority code could not be stored or displayed. `lookup_code` exists (varchar 100) but is just copied through; lookup codes themselves are a service-provider/portal feature, not a statutory element. Verdict: **definite capability gap** (structural — blocks any compliant coded-invoice flow); lookup-code storage: exact match as a convenience feature, statutorily neutral.

---

## 5. XML data format (Điều 12 NĐ123, TT78)

Law: Điều 12.1–12.2 — e-invoice format is XML per the published standard, with business-data + signature (+ tax-code) components; TCT publishes the component schemas; display must be full and faithful (12.5). TT78 Phụ lục II prescribes display layouts with the item grid “STT | Tên hàng hóa, dịch vụ | Đơn vị tính | Số lượng | Đơn giá | Thành tiền” (verbatim from the TT78 Công báo text).
Artifact evidence: the **only** XML produced anywhere is `AdminErpSandboxEInvoiceProvider.newInvoiceFile`, emitting `<HDon><TTChung><KHMSHDon/><KHHDon/><SHDon/><MTCuu/></TTChung><NBan><Ten/><MST/></NBan><NMua><Ten/><MST/><DChi/></NMua><TToan><TgTCThue/><TgTThue/><TgTTTBSo/></TToan></HDon>`. Compared with the statutory structure: no `DLHDon` envelope/`Id`, **no item lines at all (`HHDVu` list absent)**, no per-rate schedule (`LTSuatu`), no signature component (`DSCKS` absent), no tax-authority-code component (`MCCQT` absent), no creation/signing datetime elements, no currency/amount-in-words/payment-method elements, no buyer address/email completeness. Some element names echo the TT78 schema but the document cannot validate against the standard. This is explicitly a sandbox toy — but nothing else in the artifact produces XML at all, and `uploadEInvoiceFile`/`downloadInvoiceFile` handle opaque bytes with no schema validation. Verdict: **definite deviation** (the artifact's only XML output is non-conformant) / **definite capability gap** (no conformant XML generation or validation capability).

---

## 6. Adjustment, replacement, cancellation (Điều 19 as wholly replaced by NĐ70 item 13)

Law (exact, post-01/06/2025):
- Điều 19.1(a): wrong buyer name/address only → notify buyer + notify tax authority **Mẫu 04/SS-HĐĐT**; no new invoice.
- Điều 19.1(b): wrong tax code/amounts/rates/goods → seller issues **adjustment** invoice bearing exact text “Điều chỉnh cho hóa đơn Mẫu số... ký hiệu... số... ngày... tháng... năm” **or replacement** invoice bearing “Thay thế cho hóa đơn Mẫu số... ký hiệu... số... ngày... tháng... năm”; before adjusting/replacing, with business buyers the parties **must execute a written agreement** (“văn bản thỏa thuận ghi rõ nội dung sai”), retained and produced on demand; with individual consumers the seller must notify the buyer or post on its website. One adjustment/replacement may cover multiple same-month invoices with a Mẫu 01/BK-ĐCTT list. Consistency rule 19.5(a): once a method is chosen for an invoice, later corrections use the same method. 19.5(c): adjustment amounts signed +/- correctly. 19.5(d/đ): both parties declare supplementary in the correct periods.
- **Post-NĐ70 there is no “hủy” (cancellation) workflow for e-invoices at all** — even pre-amendment, cancellation existed only for coded invoices *not yet sent to the buyer* and required the Mẫu 04/SS-HĐĐT notification (original Điều 19.1).

Artifact evidence:
- SPI has **no adjustment/replacement operations**; no reference-text fields; no original-invoice linkage columns in DDL; no multiple-invoice adjustment list support; no signed +/- amount semantics guidance; no agreement-document capture (nothing links văn bản thỏa thuận or Mẫu 04/SS-HĐĐT notifications to an invoice; no upload/retention mechanics for them). Verdict: **definite capability gap**, total — the statutorily mandatory error-handling regime cannot be executed or evidenced in the artifact.
- The artifact instead implements **`cancelEInvoice`**: any `ISSUED` invoice can be “cancelled” with nothing but a free-text reason; the status becomes `CANCELLED` and the invoice number is scrubbed from the order/GL records (`clearInvoiceNumber`). This workflow **has no statutory basis** for issued invoices post-NĐ70 — treating a transmitted/issued invoice as simply “cancelled” destroys the audit trail the law requires (the original invoice remains legally valid/declarable until adjusted or replaced). Verdict: **definite deviation**, material: users can silently void issued invoices without replacement/adjustment, bilateral agreement, or tax-authority notification, and the duplicate-check (`getActiveEInvoiceByOrderId`) then permits issuing a fresh “clean” invoice for the same order — a pattern matching invoice-fraud risk scenarios, not the statutory correction regime.
- Positive control note: `validateDeleteEInvoice` blocks deletion of ISSUED/CANCELLED rows — exact-match-grade hygiene for record retention, but undercut because CANCELLED invoices retain no linkage to any corrective document.

---

## 7. Data transfer to the tax authority (Điều 22 as amended)

Law: non-coded-invoice data must be transferred to the tax authority — either full-content per-invoice transfer (a.2/a.3) or **summary-table** transfer Mẫu 01/TH-HĐĐT by the VAT-return deadline for enumerated sectors (điện, nước, bưu chính viễn thông, bảo hiểm, tài chính ngân hàng, vận tải hàng không, chứng khoán, cross-border digital platforms); adjustments on summary tables fill column 14 “thông tin hóa đơn liên quan”.
Artifact: no transfer capability of any kind — no transmission, no summary-table generation, no column-14 linkage support, no aggregation export. Verdict: **definite capability gap**.

## 8. Issuance timing by business type (Điều 9 as amended by NĐ70 item 6)

Law: goods — at transfer of ownership/use rights regardless of payment; exports — seller-determined but no later than the next working day after customs clearance; services — at completion (or at payment time for prepayment, with enumerated deposit exceptions); periodic reconciliation sectors — by reconciliation but no later than the 7th of the following month or 7 days after period end; plus sector-specific rules (taxi per trip, medical end-of-day aggregation, insurance at revenue recognition, casino within 1 day, etc.).
Artifact: issuance is a manual admin action with **no timing rules at all** — no invoice-date constraints tied to delivery/service-completion events, no end-of-day aggregation, no periodic reconciliation support, nothing sector-specific. The only date control is `issuedAt ≤ now` in manual entry. Verdict: **definite capability gap** (timing compliance is entirely external to the software); the order/GL-document linkage provides evidence data a timing engine *could* use, but none exists.

## 9. Aggregate retail / cash-register invoices (Điều 11 as replaced by NĐ70 item 8)

Law: businesses with direct-to-consumer retail (supermarkets, restaurants, hotels, passenger transport, entertainment, etc.) use cash-register-instantiated e-invoices connected for data transfer; content per Điều 11.3 incl. buyer phone/personal-ID optional elements; no signature required.
Artifact: no POS/cash-register integration, no end-of-day aggregated retail invoices, no per-day consolidation from receipts, no QR/lookup-link delivery mechanics. Verdict: **definite capability gap**.

## 10. Storage and retention (Điều 6 NĐ123)

Law: invoices must be preserved safely, intact, unaltered, retrievable throughout the statutory retention period per accounting law; e-invoices stored by electronic means.
Artifact: invoice files in the media store — retention depends on deployment, not enforceable in-artifact; **the invoice business data itself is largely not persisted** (no items, no seller snapshot, no XML payload of record), so the artifact cannot independently reproduce stored invoices. Manual-provider invoices can consist of nothing but typed-in numbers with **no file at all** (`media_id` may stay 0 — nothing requires an upload). Verdict: **definite capability gap** for lawful archiving as shipped; insufficient evidence for media-store durability (deployment-dependent).

## 11. Reduced-consolidation checks: what is genuinely fine

- Duplicate issuance guard (one active invoice per order/GL document) — sensible control, statutorily neutral.
- Delete restriction to PENDING/FAILED — exact-match-grade record hygiene.
- Item name/product-code/unit-price/discount/per-line tax data model elements exist and flow through both issuance paths — partial exact matches at the model level (not persisted).
- Sandbox serial default `C26TSB` structurally consistent with TT32 format — trivial.

---

## 12. Summary matrix

| # | Area | Verdict |
|---|---|---|
| 1 | Seller identity (10.4) — single global, non-persisted, no branch | definite deviation |
| 2 | Buyer personal-ID/budget-code/passport typed fields (10.5 amended) | definite capability gap |
| 3 | Unit of measure per line (10.6a.2) | definite capability gap |
| 4 | Decimal quantities (10.6a.3) — BigInteger throughout | definite deviation |
| 5 | Item lines persistence | definite capability gap |
| 6 | Per-rate VAT totals (10.6) | definite capability gap |
| 7 | Amount in words (10.6d) | definite capability gap |
| 8 | Foreign currency + exchange rate display (10.13c) | definite capability gap |
| 9 | Payment method | definite capability gap |
| 10 | Line-level discount display | exact match (model level) |
| 11 | Serial/form-symbol structure & series/numbering control (TT78 Đ4, TT32 Đ5, Đ10.3) | definite capability gap |
| 12 | Reduced-VAT wording NĐ174/NQ204 | definite capability gap |
| 13 | Digital signature implementation (10.7b, 12.2) | definite capability gap |
| 14 | Signing-timestamp semantics + next-working-day transmission (10.9 amended) | definite capability gap |
| 15 | Tax-authority code MCCQT storage (10.10) | definite capability gap (structural) |
| 16 | Lookup code storage | exact match (non-statutory convenience) |
| 17 | XML conformance to Điều 12/TT78 | definite deviation (sandbox toy XML only) |
| 18 | XML validation on upload/download | definite capability gap |
| 19 | Adjustment invoices w/ exact reference text (19.1b.1) | definite capability gap |
| 20 | Replacement invoices w/ exact reference text (19.1b.2) | definite capability gap |
| 21 | Bilateral written agreement / consumer notification evidence | definite capability gap |
| 22 | Mẫu 04/SS-HĐĐT notification support (19.1a) | definite capability gap |
| 23 | Cancel-issued-invoice workflow | definite deviation (no statutory basis post-NĐ70) |
| 24 | Multi-invoice same-month adjustment list (01/BK-ĐCTT) | definite capability gap |
| 25 | Summary-table transfer 01/TH-HĐĐT (22.3a.1) | definite capability gap |
| 26 | Per-invoice data transfer to tax authority | definite capability gap |
| 27 | Issuance timing rules by business type (Điều 9) | definite capability gap |
| 28 | Cash-register/aggregate retail invoices (Điều 11) | definite capability gap |
| 29 | Lawful retention/reproducibility (Điều 6) | definite capability gap |
| 30 | Delete-guard on issued invoices | exact match (hygiene) |
| 31 | Duplicate active-invoice guard | exact match (control, statutorily neutral) |
| 32 | Manual file = legal invoice of record | insufficient evidence (media durability; no file required) |
| 33 | Buyer email delivery / buyer copy provision | insufficient evidence (email field exists; no sending mechanics verified) |

Counts: exact match 3, definite deviation 5, definite capability gap 22, insufficient evidence 2 (row 16 counted as exact match; rows overlap by design).

## 13. Open questions / insufficient evidence

1. Whether a real third-party provider integration could be grafted onto `ErpEInvoiceProvider` without platform changes — the SPI's missing MCCQT/adjustment operations and the non-persisted item lines suggest refactoring is required regardless of provider capability.
2. Whether deployments use the media store durably enough for statutory archiving (deployment-dependent, unverifiable from artifact).
3. Whether anything downstream (themes/web modules) renders invoice files to buyers — no rendering code exists in the artifact beyond raw byte streaming.
4. The `gl-tax-invoice-book` templates exist in the artifact; whether the purchase/sales invoice books capture enough invoice metadata for audit reconstruction was not fully traced (they reuse the same header-only fields).

## 14. Bottom line

As shipped, EzyERP 0.0.4's e-invoice subsystem is a **record-keeping scaffold** — it tracks that an invoice number was assigned — but it is not an e-invoice system in the statutory sense: it cannot create conformant invoice XML, cannot sign, cannot obtain or store the tax-authority code, cannot transmit, cannot adjust or replace under Điều 19, cannot persist the very line items it invoices, and it ships a cancellation workflow that contradicts the post-01/06/2025 legal regime. Even the manual-entry path — the only usable path in production today — creates records indistinguishable from lawful invoices with no evidentiary file requirement. Production use as the system of record for Vietnamese e-invoices would create direct legal exposure under NĐ123/2020 as amended, independent of any external provider the operator might use in parallel.
