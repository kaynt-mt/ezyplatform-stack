# Runtime verification: commerce-chain releases on EzyPlatform core 1.6.3

**Status: `DONE_WITH_CONCERNS`**

The order → payment → ERP GL → voucher chain works after the upgrade, but it needs extra setup. Five concerns are listed under "Regressions / concerns" below. No regression was found in the order/payment path that passed before the upgrade.

The test ran in an isolated sandbox Compose project: Admin on `127.0.0.1:19090`, Web on `127.0.0.1:18080`. It never used the stack's LOCAL project or production. Credentials were fresh and random, buyers were disposable, and tokens and checksums are redacted in the evidence log. No paid plugins were used. The cockpit harness was not changed, so there is no PR. Nothing was committed to `ezyplatform-stack`; the manifest change was applied only to the sandbox copy.

Labels: **[RT]** means verified at runtime (HTTP + DB + logs). **[ART]** means artifact-only (bytecode or SQL inspection, not exercised at runtime).

## Sandbox versions

| Module | Before (A) | After (B) | Kinds |
|---|---|---|---|
| core image | 1.6.3 | 1.6.3 | admin + web |
| ecommerce | 1.6.1 | **1.6.2** | admin, web, socket |
| ezypayment | 0.2.5 | **0.2.6** | admin, web |
| accounting | 0.3.8 | **0.3.9** | admin, web |
| ezyerp | 0.0.3 | **0.0.4** | admin, web |
| ezyarticle | 1.5.8 | **1.5.9** | admin, web, socket |

Other modules did not change: ezycrm 0.6.3, ezylogin 0.4.9, ezymail 0.3.4, graphql 0.3.3, freestyle 0.3.0. Versions were read back from Admin and Web after install.

The route inventory grew from 3473 to 4025 mapping lines. The new routes include 214 `ezyerp/api/v1/gl-*` lines (there were 0 before) and 18 `accounting/api/v1/ledger*` lines (there were 2 before).

## Install

- Artifacts came from the marketplace API: `/api/v1/released-projects/<name>/<version>/download?platformVersion=1.6.3`. The installer is `scripts/install-plugins.py`, which checks exact pins and the dependency closure.
- **Failure on the first combined upgrade:** ezyarticle, ecommerce, ezypayment and accounting verified. Then:
  `Plugin setup failed: Command '['docker','compose','exec','-T','ezyplatform','bash','cli.sh']' returned non-zero exit status 137.`
  The container recovered and became healthy. Docker did not report `OOMKilled`. The host has no swap.
- **Workaround:** a targeted retry with `--only ezyerp` verified ezyerp 0.0.4 and its closure, then restarted cleanly. Verification was not weakened.
- **Pin coupling [ART]:** ezyerp 0.0.4 statically references accounting ledger classes that are new in 0.3.9. Paired with accounting 0.3.8, those references do not resolve. **Upgrade accounting and ezyerp together** in any manifest.

## Pass/fail matrix

| # | Probe | A (old) | B (new) | Evidence |
|---|---|---|---|---|
| 1 | Buyer register/login, available payment services | PASS | PASS | HTTP 200 |
| 2 | Cart → checkout → `POST /api/v1/orders/create-payment-url` (SEPAY) | PASS (orders 1–3) | PASS (orders 4–9) | 200, returns `/checkout/sepay?orderId=…&amount=399000&checksum=…`; order row `WAITING_FOR_PAYMENT`, `total_amount_money=399000`, `currency_id=6` |
| 3 | SePay `PUT /api/v1/sepay/orders/{id}/bank-transferred` with a bad checksum | PASS (rejected) | PASS (rejected) | 400 `{"checksum":"invalid"}` |
| 4 | Same call with a valid checksum (query param) | PASS | PASS | 204; order `WAITING_FOR_CONFIRMATION`, payment still `WAITING_FOR_PAYMENT` |
| 5 | Admin `PUT /ecommerce/api/v1/orders/{id}/approve?status=PAID` | PASS | PASS | 204; order and payment both `PAID`; history rows: created → waiting confirmation → approved |
| 6 | ecommerce 1.6.2 cart currency validation (new) | n/a | PASS | currencyId 6 → 200; inactive 4 → 400 `{"currencyId":"invalid"}`; 9999 → 400 `{"currencyId":"notFound"}` |
| 7 | SePay checkout page render `/checkout/sepay` | not compared | **PASS after setup** | Without an ecommerce bank: page shows generic "Not found", log `HttpNotFoundException {bank=notFound}`. After setup (bank, shop bank account, SEPAY `bankId=1`): 200 "Pay with SePay" with bank, account, QR and "I Have Transferred The Money" |
| 8 | Editing SePay settings while orders are pending | not compared | **CONCERN** | Old URL checksum → 400 `checksum invalid`; the page-embedded checksum also fails (400). Recovery: `POST /api/v1/orders/{id}/create-payment-url` `{"paymentServiceCode":"SEPAY","message":"…"}` → 200 new URL → bank-transferred 204 |
| 9 | Accounting manual RECEIPT voucher add → approve | PASS | PASS | vouchers 1–2 `APPROVED` (amount 399000, category `sales`) |
| 10 | Accounting voucher → ledger (`accounting_ledger_entry_from_voucher` appender, started) | n/a (no ledger layer) | **CONCERN** | Log: `convert avoucher 1..3 - RECEIPT to aledger entry: REVENUE`; page token advanced; `accounting_ledger_entries` = **0 rows** |
| 11 | ERP `POST /ezyerp/api/v1/gl-initialization` (TT133, VND, HO) | n/a (route absent) | PASS | 200; 123 accounts, 22 detail rules, 145 default accounts, 13 transfer accounts, 10 tax rates, 1 branch, 1 retail partner |
| 12 | Paid order → ERP GL document (appenders `ezyerp_gl_orders` and `ezyerp_gl_document_from_source` started) with no GL bank account | n/a | **CONCERN** | doc 1 `BANK_RECEIPT` source `ecommerce_orders:5:BANK_RECEIPT` stays `DRAFT`, `bank_account_id=0`; WARN `{lines[0].bankAccountId=required}`; `POST …/gl-documents/1/post` → 400 same error |
| 13 | Paid order → ERP GL document with GL bank account 1 configured | n/a | PASS | doc 2 `BANK_RECEIPT` `NTTK00002` amount 399000, `POSTED`, `posted_at` set; 2 GL entries (Dr acct 5 / Cr acct 11, 399000); accounting voucher 3 `RECEIPT` `APPROVED`, ref `NTTK00002`, `ezyerp_partners:1 → ecommerce_shops:1`, category `erp_gl_document` |
| 14 | EzyArticle PAGE `/operations` (cockpit marker) | PASS | PASS | 200, marker present |
| 15 | EzyArticle POST `/posts/release-notes-post` | PASS | PASS | 200, marker present |
| 16 | `/release-notes-post` (POST slug at the root) | "Not found" | "Not found" | 200 page with "Not found" text both times. Posts mount under `/posts/{slug}`; no change |
| 17 | `/` home | PASS | PASS | 200 |

## Regressions / concerns

No regression was found between A and B on the paths both versions support (rows 1–5 and 14–17). The concerns below are about behaviour that is new or that needs setup:

1. **Combined upgrade exit 137 (install).** It was transient, and a targeted retry fixed it. To reduce the risk, run upgrades with `--only` in dependency order, or give the host swap.
2. **ERP GL documents created before the GL bank account exists stay DRAFT and cannot be posted.** The post API returns 400 `bankAccountId required`. No repair path was found: I did not test an update endpoint, and I did not mutate the database directly. Configure `POST /ezyerp/api/v1/gl-bank-accounts/add` **before** starting `ezyerp_gl_orders`.
3. **The accounting 0.3.9 voucher→ledger appender writes nothing by default.** [RT] It produced 0 rows. [ART] The likely cause is that `AdminALedgerEntryFromAVoucherAppender.toDataRecord` returns `null` unless the entry type (here `REVENUE`) is in an accepted-type set. That set is only filled by registration methods, so another plugin is expected to opt in. This is unconfirmed: I found no caller in the plugins tested. Meanwhile, the posted ERP path wrote its own `ezyerp_gl_entries`.
4. **SePay checkout needs ecommerce bank setup that is separate from ERP.** The required setup is `POST /ecommerce/api/v1/banks/add`, then `POST /ecommerce/api/v1/shops/1/bank-accounts/add`, then setting `bankId` on the SEPAY payment-service settings. Without it, buyers see a generic "Not found" page with no hint. [ART] The ezypayment controller checks order → payment service → `getBankId` → default shop bank account.
5. **Saving the SePay settings invalidates the checksums of pending orders.** Both the URL checksum and the one embedded in the page stop working. Buyers on open payment pages fail until a new payment URL is created; `message` is required in that request (400 `{"message":"required"}` without it).

## Artifact-only notes [ART]

- ezypayment 0.2.6: the changes are in `PaymentSubscription*` and `WebPaymentRequiredValidator`, plus SQL index scripts. None of them is in the SePay order path tested here.
- accounting 0.3.9: adds the ledger layer and SQL migrations, including `alter_drop_invoice_tables.sql`. Any data in the old invoice tables needs review before upgrading.
- ezyarticle 1.5.9: the `fetch_post_by_id` event payload gains `summary` before `content`. Rendering of the tested routes did not change.

## Remaining probes

- ERP approval definitions and instances, contract billing, and e-invoice endpoints. None was exercised; the only approval touchpoint tested was GL posting and the voucher it auto-approved.
- How to recover a DRAFT GL document after the bank account is added later: an update or regenerate endpoint, or a source-version bump.
- Which plugin or setting registers accepted ledger entry types for the accounting appenders. Also untested: `accounting_ledger_entry_from_order`, which was started but had no new order after it started, and the shop debt/revenue appenders.
- Real SePay webhook or IPN confirmation. Approval here was done manually by the admin.
- A clean, non-incremental combined upgrade on a host with swap, to confirm exit 137 is resource-related.
- A before/after comparison of the `/checkout/sepay` render. The old version was not rendered with bank setup.

## Evidence

The evidence is kept outside the public repositories because it contains sandbox data:
- A JSONL probe log with 185 redacted records (method, path, status, body, SQL output).
- Version and route-mapping snapshots before and after.
- The install log.
- Screenshots of the SePay checkout and `/operations` after the upgrade.
