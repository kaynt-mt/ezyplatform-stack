# ezyocr

OCR operations — **in reality a scriptable OCR station platform for warehouse desks**: published Python "business scripts" extract structured data (tracking numbers, customer codes, product, quantity, weight) from scanned waybills, operated by assigned admin staff with per-operator settings, plus **distribution of a companion desktop capture app** (Windows MSI from a GitHub releases feed) — the data-capture layer of a Vietnam–China cross-border logistics operation.

- **Marketplace version on core 1.6.1:** `0.0.3` · **Verified:** 2026-11-30 on sandbox (admin-plugin lane only; dep ezyarticle — active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; live API probes of scripts, categories, operators and the app-release feed.
- **Maturity warning:** `0.0.3` — early-version plugin; expect sharp edges and unannounced change.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| **Scriptable OCR pipelines ("business scripts")** | ✅ | `GET /ezyocr/api/v1/ocr-business-scripts` → 200 live data: seeded script **"Waybill CN Extended"** (`PUBLISHED`) whose `content` is real Python importing `from ezyocr.business import BusinessScript` and `ezyocr.recognition.extract` helpers (`compact, detect_carrier, extract_recipient, longest_number, pick_master_tracking, pick_tracking`) — **the platform ships a Python OCR scripting SDK** and scripts are versioned content artifacts, not static config |
| Script publishing workflow | ✅ | `PUT .../ocr-business-scripts/{scriptId}/publish` + `.../unpublish` + `status`/`publishedAt` fields in the payload — draft→published lifecycle per script |
| Script categories | ✅ | `GET .../ocr-business-scripts/categories` → 200 live data: seeded category **"Waybill"** (`ACTIVATED`) — scripts organize by document type; categories backed by ezyarticle terms (`AdminEzyocrTermTypeConfig` in artifact) |
| **Waybill-CN extraction shape (Vietnam–China logistics)** | ✅ | the seeded script's regexes parse Chinese waybill text: customer codes with letter prefixes (`KST254, MS208...`), recipient extraction, carrier detection, master/child tracking-number picking, Chinese address hints (`省|自治区|市|区|县|镇`), product labels (`品名|物品名称|货物名称|托寄物`), quantity (`总件数|件数|数量`), weight in kg (`计费重量|实际重量|毛重`) — **full Chinese-domestic-waybill parsing aimed at consolidation warehouses receiving goods in China** |
| **Operator management with per-operator settings** | ✅ | `GET/POST /ocr-operators[/add]` + `DELETE .../{adminId}` + `PUT .../{adminId}/settings` + `GET .../me/settings` → probe returned `{"ocrOperator": false, "settings": {"requireBarcode": true}}` — OCR work is done by designated **admins** (staff at scanning stations), each with own settings; `requireBarcode` shows scan-station workflow constraints |
| **Desktop capture-app distribution** | ✅ | `GET /app-releases/latest` → 200 live: platform proxies GitHub releases of `youngmonkeys/ezyocr-apps` — current `0.0.2` with Windows x64 MSI asset (297 MB, sha256-pinned); release notes (Vietnamese) describe a **station app with webcam capture** ("Lật ảnh" camera-flip options, server-address retry/change screens); `GET /app-releases/latest/{os}` adds per-OS download instructions (`download.method/url/headers/followRedirects`) — **an update-feed service for the scanning-station desktop client** |
| Admin UI for script management | ✅ | page routes `/ezyocr/ocr-business-scripts[/add|/{scriptId}|/{scriptId}/edit]` + `/ezyocr/settings` — full CRUD UI; templates include `category-list.html`, `script-list.html`, `form.html` |
| Global plugin settings | ✅ routes | `PUT /api/v1/settings` + `/ezyocr/settings` page (`AdminEzyocrSettingService`/`SettingsValidator` in artifact) — exact keys unverified |
| Rich script content model | ✅ | script payload carries `title/slug/description/categoryName/featuredImageUrl/content` — scripts are content-managed like articles (dep **ezyarticle**: scripts and categories ride the posts/terms machinery, `AdminEzyocrPostConfig`/`AdminEzyocrTermTypeConfig` in artifact) |

### What ezyocr does NOT do

| Gap | Status |
|---|---|
| OCR engine execution inside the platform | ❌ no scan/upload/process endpoints in the inventory — **the platform side is script distribution + operator management + app distribution; actual OCR runs in the desktop station app** (which consumes published scripts) |
| Web-lane endpoints | ❌ zero web routes — pure admin/station tooling |
| Results/scan-record storage | ❓ no scan-result or OCR-output entities visible (0 own tables) — where extracted waybill data lands is unverified; the natural target is [ezydelivery](ezydelivery.md) shipment records (OQ-31) |
| Non-waybill document types (invoices, ID cards) | ❓ category system supports them structurally, but only Waybill ships seeded |

---

## Complete endpoint inventory — 26 routes

All runtime-extracted. Admin API prefix `/ezyocr/api/v1/`; admin pages under `/ezyocr/`; **no web-lane routes** (admin-only plugin).

### API — business scripts (10)

| Method+Path | Purpose |
|---|---|
| `GET /ocr-business-scripts` | list published/draft scripts (pagination envelope verified) |
| `POST /ocr-business-scripts/add` | create script |
| `GET/PUT/DELETE /ocr-business-scripts/{scriptId}` | script CRUD |
| `PUT /ocr-business-scripts/{scriptId}/publish` · `.../unpublish` | publishing lifecycle |
| `GET /ocr-business-scripts/categories` | script categories (waybill etc.) |

### API — operators (6)

| Method+Path | Purpose |
|---|---|
| `GET /ocr-operators` · `POST /ocr-operators/add` | operator registry |
| `DELETE /ocr-operators/{adminId}` | remove operator |
| `PUT /ocr-operators/{adminId}/settings` | per-operator settings write |
| `GET /ocr-operators/me/settings` | operator self-settings read (probe: `requireBarcode` key) |

### API — app distribution + settings (3)

| Method+Path | Purpose |
|---|---|
| `GET /app-releases/latest` | latest desktop-app release metadata (GitHub-proxied, sha256-pinned assets) |
| `GET /app-releases/latest/{os}` | per-OS download instructions for station app |
| `PUT /settings` | global plugin settings |

### Admin UI pages + static assets (7)

`GET /ezyocr/` (dashboard) · `GET /ocr-business-scripts` `/add` `/{scriptId}` `/{scriptId}/edit` (script management UI) · `GET /settings` · static `css/style.css`, `images/waybill-cn-extended-script.png` (seeded script's featured image — itself evidence of the waybill-CN focus)

---

## Entity model — 0 own tables

Schema census on the sandbox: **zero `ezyocr*` tables**. The plugin is settings-and-content-based:

- **Scripts + categories ride ezyarticle** — posts/terms machinery reused (`AdminEzyocrPostConfig`, `AdminEzyocrTermTypeConfig` in artifact; script payload shape mirrors article fields: title/slug/description/featured image/content/publishedAt). Scripts are literally articles of a custom type; categories are terms of a custom taxonomy.
- **Operator registry + settings** live in `ezy_settings`-style key-value storage — probe of `me/settings` returns a settings document (`requireBarcode`), no relational rows.
- **App-release feed** is a cached proxy of GitHub releases (`fetchedAt`/`nextFetchAt` fields in payload — a 12-hour fetch cycle observed: `nextFetchAt - fetchedAt = 43,200,000 ms`), not a table.

This is the same no-migration shape as [data-backup](data-backup.md): the plugin is an integration/operations layer, not a data owner — with the twist that its "data" (OCR scripts) lives in ezyarticle's content tables.

## Integration surfaces

- **Admin APIs:** full inventory above — automation-complete for script publishing pipelines (CI could push updated extraction scripts), operator provisioning, and release-feed queries.
- **Desktop-app update feed:** the `/app-releases/latest[/{os}]` endpoints form a stable machine-readable contract for the station app — sha256-pinned downloads, per-OS assets, update prompts (`updateAvailable`, `showUpdatePrompt` fields exist in per-OS payload).
- **Script SDK contract:** scripts import `ezyocr.business.BusinessScript` + `ezyocr.recognition.extract` — the Python-side SDK ships with the desktop app (the platform is the distribution channel, the app the runtime). Extension authors write scripts against this SDK and publish through the API/UI.
- **Settings keys:** `requireBarcode` verified on operator settings; global settings keys unverified (batched into OQ-55).

## Composable behaviors

- **Depends on** ezyarticle — scripts/categories are content artifacts (posts/terms configs in artifact).
- **Natural consumer of output:** [ezydelivery](ezydelivery.md) — the waybill-CN extraction shape (customer codes like `KST254`, tracking numbers, product/quantity/weight in kg) matches ezydelivery's consolidation-freight data model one-to-one: **the scan station reads the Chinese domestic waybill, the script extracts customer code + tracking + weight, and the downstream record is an ezydelivery shipment input at the China-side warehouse**. The wiring between them is unverified — no cross-plugin endpoint in either inventory (OQ-31); possibly the desktop app writes into ezydelivery directly.
- Complements ezydelivery's own barcode-scan warehouse workflows: ezyocr covers the **document** side (printed waybills via camera), ezydelivery the **barcode** side — note `requireBarcode: true` in operator settings tying the two capture modes together at the station.
- **No socket lane** — realtime is unneeded since capture is station-local.

## Known gaps + open questions

- Where OCR extraction results land (ezydelivery shipment creation? direct API posts from the desktop app?) — unverified, registered as OQ-31 for the logistics chain.
- Which OCR engine the desktop app uses (Tesseract? cloud OCR? the regex layer is visible but the image→text layer is app-side) — artifact of `ezyocr-apps` repo, not this plugin.
- Global settings keys content — unverified — batched into OQ-55.
- Script versioning/rollback — publish/unpublish exists but no revision history endpoints.
- Multi-language waybills beyond CN→VN — only the CN shape ships seeded; the category system permits more.
- Whether scripts execute server-side at all (any eval/upload endpoint?) — none in inventory, believed app-side only; server-side script execution would be a major security surface if present.

## Evidence log — 2026-11-30

1. Complete route extraction: 26 routes (16 API + 10 pages/static incl. HEAD twins deduped above), 0 web-lane routes.
2. Schema census: zero own tables — content/settings-based plugin (scripts ride ezyarticle).
3. Live probes (admin token): `GET /ocr-business-scripts` → 200, 1 seeded script **Waybill CN Extended** PUBLISHED with full Python content visible; `GET .../categories` → 1 seeded category **Waybill** ACTIVATED; `GET /ocr-operators` → 200 empty list; `GET /ocr-operators/me/settings` → `{"ocrOperator": false, "settings": {"requireBarcode": true}}`; `GET /app-releases/latest` → GitHub-proxied release `0.0.2` of `youngmonkeys/ezyocr-apps` with sha256-pinned Windows MSI; `GET /app-releases/latest/WINDOWS` → per-OS download instructions.
4. Startup: 26 log mentions, 0 errors on sandbox core 1.6.1.
5. Key verification: script `content` field carries executable Python with `ezyocr.*` SDK imports and Chinese-waybill regexes — evidence for both the scripting-SDK shape and the VN–CN logistics target.

[Back to the plugin index](README.md)
