# ezyiot

IoT device infrastructure — **in reality an MQTT-shaped device registry with a realtime socket lane**: devices with credential pairs (`username`/`password`/`client_id`) and live `connection_status` tracking, polymorphically owned by shops/users/admins and linked to catalog products, with a socket-plugin lane carrying MQTT connector controllers — the device backbone for shop-floor or warehouse hardware.

- **Marketplace version on core 1.6.1:** `0.0.4` · **Verified:** 2026-11-30 on sandbox (admin + web + socket lanes active; dep ecommerce — active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL; artifact analysis for socket lane.
- **Maturity warning:** `0.0.4` — early-version plugin; the smallest table footprint (1 table) of any data-owning plugin in the catalog.

---

> **Round-2 socket/MQTT live verification (core 1.6.3 sandbox, 2026-12-04):** when the socket lane is started correctly, the embedded MQTT broker binds 1883 and authenticates activated device credentials. Live probes distinguished anonymous connect (CONNACK rc=4), wrong client (rc=5), wrong password (rc=4), valid device (rc=0), and completed an exact QoS0 publish/subscribe round trip. Device statuses are `ACTIVATED`/`INACTIVATED`/`BLOCKED`; connection statuses are `CONNECTED`/`DISCONNECTED`. The socket lane still does not auto-start in standard compose; see [../verification/ezyplatform-1.6.3-runtime-runbook.md](../verification/ezyplatform-1.6.3-runtime-runbook.md) §10.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Device registry CRUD | ✅ | 5 API routes (`GET/POST /devices[/add]`, `PUT /devices/{id}`, `DELETE /devices`, batch-shaped) + probe `GET /ezyiot/api/v1/devices` → 200 empty list with pagination envelope |
| **Device credentials in-database** | ✅ | `ezyiot_devices` carries `username` UNI + `password` + `client_id` — devices authenticate with per-device credential pairs, MQTT-shaped (client id + username/password is the MQTT auth triple); **credentials stored server-side in the registry** |
| **Live connection-status tracking** | ✅ | `connection_status` column default `DISCONNECTED` + `PUT /devices/status` bulk status-update endpoint — the socket lane reports device connect/disconnect back into the registry |
| **Polymorphic device ownership** | ✅ | `owner_type` MUL + `owner_id` — devices belong to different principal types (shop/user/admin-shaped, matches ecommerce dependency) — one registry serves multi-tenant device fleets |
| Product linkage | ✅ | `product_id` MUL on device — devices bind to catalog products (→ ecommerce): hardware-as-product or device-model-as-product shape |
| Device status lifecycle | ✅ routes | `status` column MUL + dedicated `PUT /devices/status` — activation lifecycle separate from connection state |
| Admin UI | ✅ | pages `/ezyiot/` + `/ezyiot/devices` + `/ezyiot/settings`; templates `device/list.html`, `device/save-modal.html`, `settings.html`; menus include a `dashboard` entry (`/dashboard` menu key declared though no matching route extracted — ❓) |
| **Socket lane with MQTT connector** | 🫙 artifact | socket-plugin carries `SocketEzyIoTConnectorController`/`Validator`, `SocketMqttController`, `SessionRemovedController`, `UserAddedController` + `org.youngmonkeys.ezyiot.*.mqtt` packages in all three lanes + `ezyfox-server-java-client` library — **devices connect over the platform's websocket/socket layer using MQTT semantics bridged through it**; runtime verification with a real client not performed |
| Web lane presence | 🫙 artifact | web-plugin lane exists with device services/repositories (`EzyIoTDeviceService`, pagination repos) but **zero extracted web routes** — services packaged for other plugins/themes to consume, no user-facing HTTP surface |

### What ezyiot does NOT do

| Gap | Status |
|---|---|
| Telemetry/time-series storage | ❌ — 1 table total, no measurements/telemetry tables; the registry tracks devices, not their data streams |
| Device shadowing / digital twin state | ❌ no shadow/state-document columns beyond connection status |
| OTA firmware management | ❌ no firmware/release endpoints (contrast ezyocr's app-releases) |
| Rules/alerting engine | ❌ nothing in route surface |
| MQTT broker itself | 🫙 embedded broker implementation ships in the socket-plugin artifact | 0.0.4 contains a substantial MQTT broker implementation (server transports including websocket/TLS, packet codecs, subscriptions, wills, CBOR/MsgPack payload codecs). MQTT client classes also exist, so exact deployment topology still needs a socket-lane live probe; do not assume an external broker is mandatory. |

---

## Complete endpoint inventory — 10 routes (5 API + 5 pages/static)

All runtime-extracted. Admin API prefix `/ezyiot/api/v1/`; admin pages under `/ezyiot/`; **no web-lane HTTP routes** despite the web-plugin lane existing.

### API — devices (5)

| Method+Path | Purpose |
|---|---|
| `GET /devices` | list devices (pagination envelope verified, probe → 200 empty) |
| `POST /devices/add` | register device |
| `PUT /devices/{id}` | update device |
| `DELETE /devices` | delete devices (no path id — batch/query-param shaped) |
| `PUT /devices/status` | status update (bulk/device-status reporting endpoint) |

### Admin UI pages + static (5)

`GET /ezyiot/` (dashboard) · `GET /ezyiot/devices` (device management UI) · `GET /ezyiot/settings` · static `css/style.css` (+HEAD twin)

### Socket lane (artifact-only, no HTTP routes)

`SocketEzyIoTConnectorController` (device connect handshake), `SocketMqttController` (MQTT message bridging), `SessionRemovedController`/`UserAddedController` (session lifecycle hooks) — the realtime device channel. Entry loader `org.youngmonkeys.ezyiot.socket.plugin.PluginEntryLoader` verified in artifact.

---

## Entity model — 1 table, 11 columns

Extracted from sandbox `information_schema` (complete — the smallest schema of any data-owning plugin):

**`ezyiot_devices`** (11 cols):
- `id` bigint unsigned PK auto_increment
- **ownership:** `owner_type` varchar(120) MUL, `owner_id` bigint unsigned default 0 — polymorphic owner (indexed for fleet-per-owner queries)
- **catalog link:** `product_id` bigint unsigned MUL default 0 — logical ref → ecommerce product
- **credentials:** `client_id` varchar(200), `username` varchar(120) UNI NOT NULL, `password` varchar(255) NOT NULL — the MQTT auth triple; username globally unique across the fleet
- **state:** `status` varchar(50) MUL (lifecycle: activation state), `connection_status` varchar(50) default `DISCONNECTED` (live state, written by socket lane)
- `created_at`, `updated_at` datetime

**Relationship style:** platform standard — no FK constraints; `product_id` → ecommerce catalog logical, `owner_*` → polymorphic principals logical. The single-table design means **all device heterogeneity is either in the polymorphic owner or externalized** — no device-type/telemetry shadow tables exist.

## Integration surfaces

- **Admin APIs:** the 5 device routes — minimal but automation-complete for registry provisioning (register/configure/decommission fleets).
- **Socket lane:** the realtime device channel — MQTT-shaped messaging over the platform's socket infrastructure; other plugins can presumably subscribe/publish through it (artifact-evidenced, runtime-unverified).
- **Web lane services:** device services/repositories packaged in web-plugin with no HTTP routes — **consumed in-process by other web plugins/themes**, an internal SDK surface.
- **Settings:** `/ezyiot/settings` page exists; exact keys unverified (likely broker connection parameters — batched into OQ-55).
- **No events/webhooks surface** visible in routes.

## Composable behaviors

- **Depends on** ecommerce — `product_id` linkage and owner shapes ride the commerce layer (shops as device owners fit the ecommerce shop/branch model).
- **Provides** the hardware-identity layer for physical operations: any plugin needing "a machine did something" can key off `owner_type/owner_id` + `client_id`. Natural fits: warehouse scan stations in [ezydelivery](ezydelivery.md)/[ezyocr](ezyocr.md) (the scanning-station desktop app is device-shaped hardware in a warehouse), smart-shop devices under ecommerce shops.
- **Socket lane composes with the platform socket** — devices become realtime participants like users in ezychat/ezygame; `UserAddedController`/`SessionRemovedController` show devices share the session lifecycle machinery.
- The credentials-in-registry design means the socket lane can authenticate device connections by looking up `username/password` — **the registry is the device auth authority**.

## Known gaps + open questions

- Socket-lane runtime verification — no real device/client connected during verification; MQTT-over-socket wire protocol unverified (OQ-51).
- Exact socket message contract (topic shapes, auth handshake, payload formats) — ❓ artifact-only, part of OQ-51.
- Settings keys content — unverified (broker host/port/credentials presumed) — batched into OQ-55.
- The `dashboard` menu key exists in menus.properties but no `/dashboard` route was extracted — dashboard may be the `/` index or a missing route (❓).
- Telemetry data path — if devices stream measurements, where they land is entirely absent from this plugin; presumably consumer plugins own their own telemetry tables.
- Password storage format (hashed or plaintext) — column is `varchar(255)`; device credentials often need plaintext-comparable storage for MQTT auth, a security-relevant unknown (already registered as OQ-28).
- Whether `DELETE /devices` without path id is batch-delete — unverified semantics.

## Evidence log — 2026-11-30

1. Complete route extraction: 10 routes (5 API + 5 pages/static incl. HEAD twin), 0 web-lane HTTP routes despite web-plugin lane.
2. Schema extraction: 1 table / 11 columns from sandbox `information_schema` — full column listing above.
3. Live probe: `GET /ezyiot/api/v1/devices` → 200 empty list with standard pagination envelope.
4. Startup: 10 log mentions, 0 errors on sandbox core 1.6.1 (admin+web+socket lanes active).
5. Key verification: `username` UNI + `password` + `client_id` triple + `connection_status` default DISCONNECTED — the MQTT device-registry shape confirmed at schema level; socket-lane MQTT controllers confirmed at artifact level (`SocketMqttController`, connector validator, entry loader).

[Back to the plugin index](README.md)
