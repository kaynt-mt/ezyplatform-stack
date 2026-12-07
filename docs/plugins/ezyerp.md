# ezyerp

A **broad Vietnamese ERP suite** in current Marketplace version `0.0.3`: contract lifecycle + PDF digital signing, organization/employee records, leave/attendance/overtime, payroll/insurance/PIT, approval workflow, inventory/stock, e-invoice/e-filing/tax-certificate/bank-payment integration SPI, deadline reminders, and partner payments. Version `0.0.1` was only a contract-lifecycle + PAdES signing layer; `0.0.3` is a major product-scope expansion, not a patch release.

- **Marketplace version on core 1.6.3:** `0.0.3` · free ($0) · category `erp` · modules `web-plugin` + `admin-plugin` (NO socket module, NO theme) · package `org.youngmonkeys.ezyerp` · author Young Monkeys · artifact approx. 33.6 MB (vs 9.9 MB for `0.0.1`) · Marketplace `latestVersion.updatedAt` 1796623994000 (`2026-12-07T06:13:14Z`). **Not in the pinned installer manifest** (`scripts/plugin-versions.tsv`) at research time. The original `0.0.1` deep-dive below remains useful for the contract/signing subsystem, but the current plugin surface is much larger.
- **Verified:** first deep-dive `2026-12-03` on `0.0.1`/core 1.6.1; re-researched `2026-12-07` on `0.0.3`/core 1.6.3 in the isolated sandbox. The `0.0.3` installation succeeded through the stack installer after temporarily pinning `ezyerp 0.0.3` in the sandbox manifest; the working-tree manifest was restored afterward.
- **0.0.3 method:** marketplace metadata + artifact download/diff; migration DDL and class inventory; route extraction from live `/management/apis` on both lanes; live probes for employee create/read, approval submit→approve, manual attendance log→day recalculation, integration-service activation/config/test; bytecode inspection of integration secret encryption and attendance-device protocols. Admin token obtained programmatically and never printed.
- **Declared dependencies in 0.0.3:** admin = `ecommerce,accounting,ezyarticle,ezycrm`; web = `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm`.
- **Runtime census in 0.0.3:** **701 ezyerp routes on the admin lane** (551 API + 144 views/non-resource + 6 static resources) and **29 on the web lane** (25 API + 4 views/static). **104 `ezyerp_*` tables.** Lane totals in the verification sandbox: admin 3281, web 705 routes.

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
| **Periodic billing / auto order generation** (weekly/monthly/quarterly/yearly; background tasks toggleable) | ✅ artifact + wiring verified | `ErpContractBillingCycle` = `WEEKLY/MONTHLY/QUARTERLY/YEARLY`. `AdminErpContractBillingAppender` + `AdminErpContractOrderAppender` are the background tasks. Billing creates real **ecommerce orders** (`SaveOrderModel`/`SaveOrderProductModel`/`ProductModel`) and **accounting vouchers** (`SaveAVoucherModel`/`AAccount`/`AAccountType`/`AVoucherType`). `ezyerp_billing_product_id` + `ezyerp_top_up_product_id` settings link billing/top-up to ecommerce products. Live order generation NOT exercised end-to-end (requires a configured billing ecommerce product + a partner with a linked user — see residual) |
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
| Vietnamese e-invoice / tax-authority integration | ❌ absent — contracts/billing are operational documents, not statutory invoices (same gap as accounting, OQ-35). No VAT/e-invoice provider hooks |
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

[Back to the plugin index](README.md)
