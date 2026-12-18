# Lane B deep-dive and trial deployment: ezyerp 0.1.0 + ezyai 0.2.1

Status: **DONE_WITH_CONCERNS**

Scope honored: no repository edits, no PR, no production writes, no marketplace writes. Runtime work was confined to the disposable `ezyplatform-sandbox` compose project. The sandbox and mock provider were stopped at the end; no volume was deleted.

## 1. Executive verdict

| Area | Verdict | Evidence label |
|---|---|---|
| ezyerp 0.1.0 artifact | Exact public artifact verified; very large ERP surface, not a small plugin | VERIFIED |
| ezyerp installation/migrations | Installs and activates on core 1.6.3; creates exactly 171 `ezyerp_%` tables | VERIFIED |
| ezyerp core operations | Master data, organization, attendance/payroll setup, inventory setup, integration sandbox, GL initialization are usable | VERIFIED_WITH_CONCERNS |
| ezyerp production readiness | Operationally promising but must be rolled out in phases; GL initialization is seed-like and effectively one-way in normal operation | VERIFIED_WITH_CONCERNS |
| ezyai 0.2.1 artifact | Exact artifact verified; 0.2.0→0.2.1 is a narrow maintenance diff | VERIFIED |
| ezyai installation/profile management | Installs, activates, stores profile keys as password-type settings, model discovery works against a mock OpenAI-compatible endpoint | VERIFIED |
| ezyai admin chat/completion | **Broken in the tested admin chat-stream path**: HTTP 200 SSE with empty body; provider is never called | VERIFIED_DEFECT |
| ezyai production readiness | **Do not enable as a production chatbot solely on 0.2.1 evidence**. Profile/model management is deployable, but actual chat/completion remains unproven and the admin stream path is defective | DONE_WITH_CONCERNS |
| Socket runtime | Not verified because the sandbox compose service does not start Socket | UNVERIFIED |
| External real LLM providers | Not verified; no real provider keys were used and no behavior was fabricated | UNVERIFIED |

The two most important operational findings are:

1. **Missing dependencies are fail-dangerous, not graceful.** With `ezyai` active and `ezychat` deactivated, startup logs show `ClassNotFoundException` for `org.youngmonkeys.ezychat.sdk...`, followed by cascading bean initialization failure and broken admin UI/API behavior. Dependency order and activation state are therefore hard production prerequisites, not optional hygiene.
2. **Deactivation can look like HTTP 200 HTML fallback.** After ezyai deactivation, `/ezyai/api/v1/ai-skills` no longer behaved as the JSON API but could still return an HTML page with status 200. Runbook smoke checks must assert `Content-Type: application/json` and a JSON-shaped body, not merely HTTP 200.

## 2. Exact artifacts

Download endpoint used:

```text
https://ezyplatform.com/api/v1/released-projects/{name}/{version}/download?platformVersion=1.6.3
```

| Artifact | Size | SHA-256 | Status |
|---|---:|---|---|
| `ezyerp-0.1.0.zip` | 41,184,554 | `f116f0843ad12e33e24e3e332f1be15532d54f5363ac9bcf3a8449916c282694` | VERIFIED exact match |
| `ezyai-0.2.1.zip` | 1,338,936 | `4ff24bb978c3a477e1a8f8de74f6ad0e53dadd0b73e660a75ebd357e39fb8284` | VERIFIED exact match |
| `ezyai-0.2.0.zip` | 1,339,032 | `112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189` | VERIFIED |
| `ecommerce-1.6.4.zip` | 11,036,304 | `5af9f1a42bd73fb956b6de0c47a8760ae8ec9ac8652546d250309c9eeb43f2d7` | VERIFIED; needed because marketplace latest drifted |

Representative verification commands:

```bash
curl -fL \
  'https://ezyplatform.com/api/v1/released-projects/ezyerp/0.1.0/download?platformVersion=1.6.3' \
  -o ezyerp-0.1.0.zip
sha256sum ezyerp-0.1.0.zip

curl -fL \
  'https://ezyplatform.com/api/v1/released-projects/ezyai/0.2.1/download?platformVersion=1.6.3' \
  -o ezyai-0.2.1.zip
sha256sum ezyai-0.2.1.zip
```

## 3. Dependency closure and deployment order

Exact dependency metadata observed inside the sandbox:

| Plugin | Admin dependencies | Web dependencies | Socket dependencies |
|---|---|---|---|
| ezyerp | `ecommerce,accounting,ezyarticle,ezycrm` | `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm` | n/a |
| ezyai | `graphql,ezychat` | `graphql,ezychat` | `graphql,ezychat` |
| accounting | `ecommerce` | `ecommerce` | n/a |
| ezycrm | `ecommerce,ezyarticle,ezymail` | `ecommerce,ezyarticle` | n/a |
| ezylogin | `ezyarticle,ezymail` | `ezyarticle,ezymail` | n/a |
| ezymail | `ezyarticle` | `ezyarticle` | n/a |
| ezychat | `ezyarticle` | `ezyarticle` | none observed |
| graphql | `ezyarticle,ecommerce` | `ezyarticle,ecommerce` | `ecommerce` |

A valid topological order is:

```text
ezyarticle
ecommerce
ezymail
accounting
ezylogin
ezycrm
ezychat
graphql
ezyerp
ezyai
```

The successful sandbox pins were:

```text
ecommerce 1.6.4
accounting 0.3.9
ezycrm 0.6.4
ezyarticle 1.5.8
ezylogin 0.4.9
ezymail 0.3.4
graphql 0.3.3
ezychat 0.4.4
ezyerp 0.1.0
ezyai 0.2.1
```

Installation evidence: `runtime/install-plugins.log` ends with `Applied 19 activation changes` and `Admin and Web ready`. The installer initially failed because the marketplace only serves latest and accounting had drifted from the older pin `0.3.8` to `0.3.9`; the pin adjustment was sandbox-local only.

## 4. Artifact analysis

### 4.1 ezyerp 0.1.0

**Schema**: 35 SQL files, 171 `CREATE TABLE` statements and 38 alter-table operations. Largest groups:

| SQL file | Create tables |
|---|---:|
| `general-ledger.sql` | 40 |
| `inventory.sql` | 18 |
| `asset.sql` | 17 |
| `scripts.sql` | 14 |
| `workflow.sql` | 10 |
| `attendance.sql` | 8 |
| `tax.sql` | 7 |
| `production.sql` | 5 |

Runtime database count after migration was exactly:

```text
ezyerp_tables=171
ezyai_tables=0
```

**Control surface**:

| Module | Controllers | Routes | Feature groups |
|---|---:|---:|---:|
| ezyerp admin | 250 | 1,474 | 82 |
| ezyerp web | 6 | 36 | 0 annotated |

Major feature areas verified from annotations:

- contracts, partners, contract signing, partner payments
- organization/HR profile/permissions
- attendance, shifts, QR display, attendance requests, leave, payroll, my-attendance/my-leave/my-payslips
- inventory items/units/lots/serials/costing/stock/documents/reports/warehouse permissions
- production BOMs/orders/materials/reports
- general ledger initialization/catalogs/documents/posting/books/reports/period end/data migration
- tax, insurance, e-invoice
- assets, asset documents/count/lease/requests/reports
- approval definitions, approval execution, workflow

Integration service types in bytecode:

```text
E_FILING_PROVIDER
E_FILING_SIGNER
TAX_CERTIFICATE
CONTRACT_SIGNER
MESSAGE_CHANNEL
BANK_PAYMENT
E_INVOICE
```

Bundled integration codes are only:

```text
MANUAL
SANDBOX
```

Artifact-level inference: real external banking/tax/e-invoice/e-filing/signing providers are extension points rather than fully bundled production connectors. The artifact includes manual/sandbox/internal/email/notification implementations. Therefore, enabling a production integration type requires a separate provider plugin or custom extension; do not interpret the presence of the integration menu as proof of a real external connector.

Notable unauthenticated or public web surface identified in artifacts includes attendance-device endpoints under `/iclock/...` and `/api/v1/ezyerp/attendance-devices/{protocol}/{action}`, plus guest signing endpoints under `/api/v1/ezyerp/guest-sign...`. These were not security-tested end to end and remain UNVERIFIED.

### 4.2 ezyai 0.2.1 and 0.2.0→0.2.1 diff

Control surface:

| Module | Controllers | Routes | Feature groups |
|---|---:|---:|---:|
| ezyai admin | 11 | 52 | 4 |
| ezyai web | 4 | 16 | 0 annotated |
| ezyai socket | 1 class | 0 HTTP routes | n/a |

Built-in provider defaults:

| Service | Default endpoint | Default model |
|---|---|---|
| CHATGPT | `https://api.openai.com` | `gpt-4o` |
| CLAUDE | `https://api.anthropic.com` | `claude-opus-5` |
| DEEPSEEK | `https://api.deepseek.com` | `deepseek-chat` |
| GEMINI | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash` |
| GROK | `https://api.x.ai` | `grok-4.6` |
| QWEN | `https://dashscope-intl.aliyuncs.com/compatible-mode` | `qwen-plus` |

Exact 0.2.0→0.2.1 diff summary:

```text
outer same:    45
outer changed: 13
added:          0
removed:        0
```

Normalized class-bytecode comparison found changes only in each SDK copy of:

```text
EzyAIConstants.class
EzyAIPostKnowledgeDataFetcher.class
```

No normalized class changes were detected in the admin/web/socket plugin jar controller code. The visible template/JS delta is a skill modal description addition:

```html
<p class="eya-modal-desc" id="skillModalDescription" hidden></p>
```

with JavaScript setting `skillModalDescription.textContent = skill.descriptionText || ''` and hiding it when absent.

Conclusion: **0.2.1 is artifact-narrow** — no schema change, no added/removed outer file, no controller diff. It should not be treated as a feature release beyond the small knowledge/skill presentation/constant cleanup delta.

## 5. Runtime verification matrix

Legend: statuses are exact runtime outcomes on the disposable sandbox. Raw request/response records are in `runtime/raw-probes.jsonl`.

| Check | Result | Label | Evidence |
|---|---|---|---|
| Install/activate closure | All target and dependency modules active on Admin/Web; 19 activation changes applied | VERIFIED | `install-plugins.log`, `final-active-modules.json` |
| Migration | 171 `ezyerp_%` tables; zero `ezyai_%` tables | VERIFIED | `migration-counts.txt` |
| Admin HTML smoke | `/ezyerp/partners`, `/ezyerp/employees`, `/ezyai/ai-chat-services`, `/ezyai/ai-skills` HTTP 200 and contain plugin-specific API route JavaScript markers | VERIFIED | `admin-ui-html-smoke.json` |
| Unauthenticated API boundary | ERP partners and EzyAI models return `401 {"token":"invalid"}` | VERIFIED | raw probes |
| RBAC negative case | Admin with empty `laneb_noop` role receives `403 {"permission":"denied"}` for ERP partners, EzyAI models, EzyAI skills | VERIFIED | raw probes/manual RBAC entries |
| Partner create/update | Create, update, list, `searchKeyword`, and suggest work | VERIFIED | raw probes |
| Partner delete | `DELETE /partners/{id}` returned 404; no API delete route exposed in artifact inventory | VERIFIED limitation | cleanup probes |
| Department create/update/delete | Create/update/delete all succeed; delete is soft-delete | VERIFIED | raw + cleanup DB status |
| Employee create/update | Create/update/detail work | VERIFIED | raw probes |
| Employee delete | `DELETE /employees/{id}` returned 404; no API delete route exposed | VERIFIED limitation | cleanup probes |
| Work shift CRUD | Create/update/delete succeed when code uses `^[A-Z0-9_]+$`; hyphenated code is invalid | VERIFIED | supplemental probes |
| Holiday CRUD | Create/update/delete succeed | VERIFIED | supplemental probes |
| Salary component | Create/update succeed; delete fails persistently with `{"salaryComponent":"referencedByFormulas"}` | VERIFIED concern | cleanup probes |
| Inventory item/unit | Create/update/delete succeed after ecommerce currency/shop/product prerequisites exist | VERIFIED | supplemental probes |
| E-commerce cleanup behavior | Product delete is soft-delete (`status=DELETED`); shop/currency rows were removed | VERIFIED | cleanup DB checks |
| Integration sandbox | Configure/activate/test/deactivate `E_INVOICE/SANDBOX` succeeds; test result `SUCCESS`, message `SANDBOX: connected` | VERIFIED | raw probes |
| GL initialization | First run: 123 accounts, 22 detail rules, 145 default accounts, 13 transfer accounts, 10 tax rates, 7 roles; repeat returns zeros | VERIFIED | raw probes |
| GL voucher posting | Not run | UNVERIFIED | — |
| Approval workflow execution | Not run | UNVERIFIED | — |
| EzyAI profile create/update/delete | All succeed; deleting profile removes `ezyai_chatgpt_profile_1_api_key` setting row | VERIFIED | raw + cleanup DB checks |
| EzyAI key persistence | Profile key stored in `ezy_settings` with `data_type=PASSWORD`, length 44 for fixture; plaintext not exposed | VERIFIED | DB evidence |
| EzyAI model discovery | `GET /ezyai/api/v1/ai-chat-services/CHATGPT/models` returns `["mock-model"]`; mock saw `GET /v1/models` with redacted Authorization | VERIFIED | mock log |
| EzyAI admin chat stream | Returns HTTP 200 `text/event-stream` but empty body; mock receives no POST | VERIFIED defect | raw probe + mock log |
| Real LLM provider completion | No real external provider key/call tested | UNVERIFIED | — |
| Restart persistence | ERP fixture data and EzyAI model endpoint survived `docker compose restart` | VERIFIED | `restart-persistence.json` |
| ezyai deactivation | JSON API behavior removed after deactivate+restart, but endpoint can return HTML 200 fallback; reactivation+restart restores JSON 200 | VERIFIED warning | `deactivation-probe.json`, `restore-probe.json` |
| Missing dependency | Deactivating ezychat while ezyai active causes classloading/bean failures and broken admin behavior; restoration succeeds after reactivate+restart | VERIFIED | `missing-dependency-root-cause.log` |
| Socket runtime | Not exercised; compose states socket is not started | UNVERIFIED | install log |

### 5.1 EzyAI admin chat-stream defect detail

Observed request:

```http
POST /ezyai/api/v1/ai-chat-services/CHATGPT/chat/stream
Authorization: Bearer <redacted>
Content-Type: application/json

{
  "profileName":"laneb-mock",
  "model":"mock-model",
  "systemMessage":"You are a fixture.",
  "maxTokens":64,
  "messages":[{"role":"user","content":"Say the fixture word."}]
}
```

Observed result:

```text
HTTP 200
Content-Type: text/event-stream;charset=utf-8
body length: 0
```

The mock OpenAI-compatible server recorded repeated authenticated `GET /v1/models` calls but **no** `POST /v1/chat/completions` call.

Log excerpt:

```text
AdminAIChatControllerService write the error event of the chat stream via ai chat service: CHATGPT failed
java.lang.NullPointerException: null
  at org.youngmonkeys.ezyai.admin.converter.AdminEzyAIModelToResponseConverter.toErrorChatResponse(...:343)
  at org.youngmonkeys.ezyai.admin.controller.service.AdminAIChatControllerService.writeErrorEventQuietly(...:232)
```

High-confidence bytecode root-cause inference:

1. `AdminApiAIChatServiceController.settingsAiChatServicesChatStreamPost` passes `aconst_null` as the `ChatProfileModel` argument to `toChatBotRequestModel`.
2. `AdminEzyAIRequestToModelConverter.toChatBotRequestModel` copies that value directly into `ChatBotRequestModel.profile`.
3. `AbstractAIChatService.createInputStream` dereferences `request.getProfile().getId()` before creating the provider request.
4. The original NPE is then masked by a second NPE while constructing the SSE error event, yielding an empty HTTP 200 stream.

This is not yet a source-confirmed upstream bug report, but runtime evidence plus bytecode makes it a high-confidence defect in the tested admin chat-stream path.

## 6. Security and side-effect observations

- Admin APIs are authenticated: unauthenticated probes returned 401.
- Feature/RBAC enforcement is active: a valid admin with an empty role received 403, distinct from unauthenticated 401.
- EzyAI profile keys are not stored as plaintext settings; runtime row used `data_type=PASSWORD`, and deleting the profile removed the key row.
- ezyerp's integration framework has clear secret-field support, but only sandbox/manual providers were exercised.
- The sandbox `E_INVOICE` provider test is local/deterministic (`SANDBOX: connected`) and did not require an external service.
- Production external side effects are INFERRED to depend on integration extension configuration. Do not activate production `BANK_PAYMENT`, `E_INVOICE`, `E_FILING`, tax certificate, contract signer, or message channel integrations without a separately reviewed provider and credentials.
- Attendance-device and guest-signing public endpoints exist. Their positive/negative authorization and replay behavior was not proven; treat as an exposed integration surface requiring explicit configuration review before production exposure.

## 7. RUNBOOK DRAFT — ezyerp 0.1.0

### 7.1 Prerequisites

1. Core 1.6.3 running with Admin/Web healthy.
2. Maintenance window and verified backups:
   - database dump
   - plugin/module metadata volumes or filesystem copy
   - media/uploads if applicable
3. Exact artifact checksum verified:
   `f116f0843ad12e33e24e3e332f1be15532d54f5363ac9bcf3a8449916c282694`.
4. Dependency artifacts available at tested versions or explicitly retested newer versions. Beware marketplace `/latest` drift; do not assume an old pin remains fetchable through latest.
5. A deployment plan for ecommerce baseline data: currency, shop, warehouse, product/inventory prerequisites.
6. RBAC plan: ezyerp exposes 82 admin feature groups. Do not give broad `settings_management` or all ERP features to ordinary operators.

### 7.2 Install/activate order

Use topological order; a valid order is:

```text
ezyarticle → ecommerce → ezymail → accounting → ezylogin → ezycrm → ezychat → graphql → ezyerp → ezyai
```

If deploying only ezyerp, ezychat/graphql/ezyai are not prerequisites. The ezyerp-specific order is:

```text
ezyarticle → ecommerce → ezymail → accounting → ezylogin → ezycrm → ezyerp
```

Representative sandbox command:

```bash
python3 scripts/install-plugins.py --only ezyerp
```

For a controlled production-like deployment, prefer exact downloaded artifacts/pins over implicit marketplace latest. After activation, restart Admin/Web and wait for readiness.

### 7.3 Post-install verification gates

Run these before business configuration:

```bash
# Database migration gate; expected 171 for the tested schema
SELECT COUNT(*)
FROM information_schema.tables
WHERE table_schema = '<db>' AND table_name LIKE 'ezyerp_%';

# Active-module gate; inspect .runtime/admin/plugins.txt and .runtime/web/plugins.txt
# ezyerp must be active in both admin and web.

# Authenticated API smoke; must be JSON 200, not merely HTTP 200
curl -i -H "Authorization: Bearer $ADMIN_TOKEN" \
  "$ADMIN_URL/ezyerp/api/v1/partners?limit=1"

# Negative auth gate; must be 401
curl -i "$ADMIN_URL/ezyerp/api/v1/partners"
```

RBAC negative gate: use a test admin with an empty role and verify ERP APIs return `403 {"permission":"denied"}`.

### 7.4 Initial business configuration order

1. Create/verify base currency.
2. Create/verify shop and warehouse prerequisites from ecommerce.
3. Create partner/department/employee master data.
4. Configure attendance shifts/holidays/leave/payroll components.
5. Create inventory units/items only after product prerequisites exist.
6. Configure integration services in `TEST`/sandbox mode first.
7. Only then consider GL initialization.

### 7.5 GL initialization warning

`POST /ezyerp/api/v1/gl-initialization` seeded the TT133 regime with:

```json
{
  "addedAccounts": 123,
  "addedDetailRules": 22,
  "addedDefaultAccounts": 145,
  "addedTransferAccounts": 13,
  "addedTaxRates": 10,
  "addedRoles": 7
}
```

A repeated call returned zeros rather than duplicating rows, but this should still be treated as a one-time production bootstrap because it creates roles, branches/partner linkage, chart-of-accounts data, and tax/default-account configuration. Run it only after backup and business approval. Do not test it casually on production.

### 7.6 Integration configuration

1. Start with bundled `MANUAL` defaults.
2. Configure `SANDBOX` where available and run `test-connection`.
3. Verify `lastTestStatus=SUCCESS` and expected `lastTestMessage`.
4. Only activate production provider extensions after reviewing their external side effects, credentials, callback URLs, and secret storage.
5. Keep sandbox/test providers inactive in production unless intentionally used.

### 7.7 Rollback

There is no clean in-place schema rollback for 171 tables.

Recommended rollback levels:

1. **Functional rollback**: deactivate `ezyerp` admin/web modules, restart Admin/Web, verify dependent modules still work. Keep data intact.
2. **Full rollback**: restore the pre-deployment database and module/filesystem backup. This is the only reliable way to remove GL seeds/migrated schema state.
3. **Do not** deactivate dependencies (`ecommerce`, `accounting`, `ezyarticle`, `ezylogin`, `ezymail`, `ezycrm`) while ezyerp remains active. Missing dependencies are not graceful.
4. Do not manually drop `ezyerp_%` tables as a first-line rollback; dependent plugin data and cross-plugin references may exist.

## 8. RUNBOOK DRAFT — ezyai 0.2.1

### 8.1 Prerequisites

1. Core 1.6.3.
2. `graphql` and `ezychat` installed and active, with their own dependencies (`ezyarticle`, `ecommerce` transitively for graphql; `ezyarticle` for ezychat).
3. Exact artifact checksum verified:
   `4ff24bb978c3a477e1a8f8de74f6ad0e53dadd0b73e660a75ebd357e39fb8284`.
4. Provider decision and credentials: OpenAI/Claude/DeepSeek/Gemini/Grok/Qwen or an OpenAI-compatible internal endpoint.
5. Explicit decision whether socket service is in scope. This sandbox did not verify socket runtime.

### 8.2 Install/activate order

```text
ezyarticle → ecommerce → graphql
ezyarticle → ezychat
graphql + ezychat → ezyai
```

The broader full order used in the sandbox was:

```text
ezyarticle → ecommerce → ezymail → accounting → ezylogin → ezycrm → ezychat → graphql → ezyai
```

Activate admin/web modules and socket plugin only in an environment where socket is actually run and monitored. Restart after activation.

### 8.3 Profile configuration

Create a service profile with:

```json
{
  "profileName": "production-main",
  "apiKey": "<secret>",
  "endpoint": "https://api.openai.com",
  "model": "gpt-4o",
  "maxTokens": 1024,
  "timeoutInSecond": 30,
  "dataSource": "",
  "metadata": {},
  "status": "ACTIVATED"
}
```

Operational notes verified in sandbox:

- API key is stored as a password-type setting.
- Deleting the profile removed the stored key row.
- Model discovery calls the configured profile endpoint.
- Use least-privilege provider keys and rotate them outside the platform as required.

Smoke check:

```bash
curl -i -H "Authorization: Bearer $ADMIN_TOKEN" \
  "$ADMIN_URL/ezyai/api/v1/ai-chat-services/CHATGPT/models"
```

Expected success in the mock was JSON:

```json
["mock-model"]
```

### 8.4 Chat/completion gate — currently blocking

Do **not** treat model discovery as proof of completion. In 0.2.1 the tested admin chat-stream endpoint returned an empty HTTP 200 SSE and never called the provider. Until upstream fixes or a corrected path is verified, production enablement must require a real end-to-end completion gate:

1. Configure a non-production provider key or internal mock.
2. Send a chat completion through the exact production-intended path (admin tester, web chatbot, or socket path as applicable).
3. Verify provider receives `POST /v1/chat/completions` or provider-equivalent request.
4. Verify SSE contains delta events and a terminal done/event payload, not empty HTTP 200.
5. Verify redaction: logs may record metadata but must not expose API keys or user content beyond policy.

### 8.5 Rollback

1. Delete test/temporary profiles through the admin API; this verified removal of stored key settings.
2. Deactivate ezyai admin/web/socket modules.
3. Restart affected services.
4. Verify dependent JSON APIs are gone or intentionally fallback, but do not use bare HTTP 200 as proof.
5. Because ezyai creates no `ezyai_%` tables, schema rollback is not the main concern; remaining concerns are settings/profile rows, skill-library content, and chat integration state.
6. Never deactivate `graphql` or `ezychat` before deactivating `ezyai`; missing dependencies cause cascading startup/bean failures.

## 9. Cleanup and residue

Cleaned successfully:

- mock OpenAI server stopped
- sandbox compose project stopped (not `down -v`)
- EzyAI `laneb-mock` profile deleted; stored key row removed
- limited `laneb-noerp` admin deleted
- `laneb_noop` role deleted
- work-shift and holiday fixtures deleted
- inventory item/unit fixtures deleted
- ecommerce shop/currency rows deleted
- ecommerce product soft-deleted
- department fixtures soft-deleted
- employee and fixture partner rows removed by manual disposable-sandbox SQL because public delete APIs returned 404
- salary component/orphan formula rows removed by manual disposable-sandbox SQL after API deletion remained blocked

Residual items disclosed:

1. GL initialization data remains in the disposable sandbox: generated accounts/rules/default accounts/transfer accounts/tax rates/roles/head-office branch.
2. GL-generated partner `LaneB Retail Customer` remains active.
3. `E_INVOICE/SANDBOX` remains configured but inactive; `MANUAL` was restored as default.
4. Soft-deleted product/department rows remain with `DELETED` status.
5. Database volume was not deleted.

Manual SQL cleanup was used only in the disposable sandbox because some fixture entities lack delete APIs or delete validation is blocked. It is **not** a production rollback procedure.

## 10. Remaining UNVERIFIED items

- real external LLM provider calls and billing behavior
- socket runtime and socket chatbot path
- end-to-end approval definition/task/comment/approval workflow
- GL voucher creation/posting/unposting/period close
- e-invoice issuance business flow beyond sandbox connection test
- attendance-device protocol positive/negative/replay behavior
- guest signing OTP/sign/reject/security behavior
- production external provider plugins for bank payment/e-invoice/e-filing/tax/signing
- upgrade/downgrade compatibility beyond the fresh install tested here

## 11. Evidence bundle

Machine-readable evidence: `erp-ai-lane-b-evidence.json`.

Raw probes: `runtime/raw-probes.jsonl` (76 records). Important supporting logs:

- `runtime/install-plugins.log`
- `runtime/migration-counts.txt`
- `runtime/admin-ui-html-smoke.json`
- `runtime/restart-persistence.json`
- `runtime/deactivation-probe.json`
- `runtime/missing-dependency-root-cause.log`
- `runtime/restore-probe.json`
- `runtime/mock-openai-requests.jsonl`
- `runtime/cleanup-final-db-check.txt`
