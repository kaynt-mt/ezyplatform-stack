# ezyblockchain

Blockchain infrastructure — **in reality a multi-chain scanning and block-explorer platform**: EVM-shaped chains registered with RPC endpoint pools, background chain-scanning processors with start/stop/restart lifecycle and block-height progress tracking, normalized storage of blocks/transactions/transfers/addresses down to NFT ownership, **plus wallet-address linking for both admins and end users** — the chain-data backbone for token/NFT-gated or payment-verified applications.

- **Marketplace version on core 1.6.1:** `0.0.4` · **Verified:** 2026-11-30 on sandbox (admin + web lanes active, no declared deps).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL; live probes of chain registry, scan progress and explorer queries.
- **Maturity warning:** `0.0.4` — early-version plugin; artifact ships heavy Ethereum libraries (web3j `abi`, Java-WebSocket) and a migration that warned about dropping a nonexistent index.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| **Multi-chain registry** | ✅ | chains CRUD (`POST /chains/add`, `PUT/DELETE /chains/{chainId}`) + probe `GET /ezyblockchain/api/v1/chains/current` (web) → 200 live: **BSC mainnet `0x38`** seeded with 13 RPC HTTP URLs (pool of bsc-dataseed endpoints), `networkType: MAIN_NET`, `provider: Binance`, `symbol: BNB`, `defaultDecimals: 18`, `storeAllData: true`, `explorerUrl: https://bscscan.com` |
| **"Current chain" concept** | ✅ | `PUT /chains/{chainId}/set-as-current` (admin) + `GET /chains/current` (web) — the platform operates with one active chain at a time for user-facing features while scanning many |
| **Background chain-scanning processors** | ✅ | `POST /{chainId}/processors/start` `/stop` `/restart` — explicit lifecycle control of per-chain scanning daemons; scan state in `ezyblockchain_processing_block_height` (`processing` flag, `processor` identity, `processor_delay_time`) — **resumable, controllable chain indexers inside the platform** |
| **Scan-progress tracking** | ✅ | probes: `GET /{chainId}/latest-block-height` → `{"latestBlockHeight": 136606909}` (**live chain tip read through RPC** — the plugin queries the real BSC network) vs `GET /{chainId}/processing-block-height` → `{"processingBlockHeight": 0}` (scanner not started on sandbox) — operational gap monitoring built in |
| **Full block-explorer query surface** | ✅ | web-lane routes: blocks list, blocks/{height}/transactions, transactions/{txIndex}/transfers — the classic explorer drill-down path block→tx→transfer; all probe → 200 empty (scanner never run) but contract live |
| **Normalized transfer model incl. NFTs** | ✅ | `ezyblockchain_transfers` carries `transfer_index` (multiple transfers per tx), `event_type`, `asset_type`, `token_id`, `amount` char(78) — **uint256-precision asset movement ledger**; separate `ezyblockchain_nfts` table with `owner`/`price`/`uri`/`metadata`/`last_tx_height` — NFT ownership tracked with marketplace-shaped fields |
| **Address-centric views** | ✅ | `GET /addresses/{address}/transactions` + `ezyblockchain_address_transactions` table keyed by `(chain_id, address, address_tx_type)` — per-address transaction history precomputed during scanning (the expensive part of explorers, solved at scan time) |
| Token/contract registry | ✅ | `GET /chains/{chainId}/contracts` + `ezyblockchain_addresses` rows carry `address_type`, `name`, `symbol`, `decimals`, `total_supply` — **ERC-20-shaped token metadata auto-discovered during scanning**; `balance` column tracks holdings |
| **Wallet linking — admins AND end users** | ✅ | `POST /ezyblockchain/api/v1/admins/me/link-wallet-address` + `GET .../admins/me/wallet-addresses` (admin lane, probe → 200 `[]`) AND `POST .../users/me/link-wallet-address` + `GET .../users/me/wallet-addresses` (web lane, probe → 401 unauthenticated — endpoint exists, auth-gated correctly) — platform identities bind to chain addresses, the foundation for token-gating/web3-login/payment-verification |
| Admin control panel + chain UI | ✅ | `/ezyblockchain/control-panel` probe → 200 HTML; chain CRUD pages `/chains[/add|/{chainId}|/{chainId}/edit]`; templates incl. `chains/scripts.html` |
| Chain-data retention control | ✅ | `store_all_data` tinyint on chains — per-chain choice between full archival scanning and selective indexing |
| Per-business scan cursors | ✅ | `ezyblockchain_processed_block_height` keyed by `(chain_id, business_name)` — **multiple consumers track independent scan positions over the same chain data** (composable multi-consumer architecture) |

### What ezyblockchain does NOT do

| Gap | Status |
|---|---|
| Transaction signing / sending | ❌ no write-to-chain endpoints anywhere — **read-only indexing + wallet identity binding**; no private-key management visible |
| Wallet signature verification flows (web3 login) | ❓ linking endpoints exist but the proof-of-ownership mechanism is invisible in routes — challenge/sign flow unverified (already registered as OQ-29) |
| Smart-contract interaction/ABI decoding beyond transfer events | 🫙 partial — `abi-5.0.0.jar` (web3j) ships in both lanes so decoding capability exists artifact-side; the extracted route surface exposes no contract-call/ABI endpoints |
| Mempool/pending tx monitoring | ❌ nothing in surface |
| Multi-chain user-facing aggregation | ❌ web queries are all per-chain (`/{chainId}/...`); cross-chain portfolio views absent |

---

## Complete endpoint inventory — 28 routes (17 admin + 11 web)

All runtime-extracted. Admin lane mixes `/ezyblockchain/api/v1/` API with `/ezyblockchain/` pages. Web lane is pure API at `/ezyblockchain/api/v1/` — interestingly **the user-facing explorer surface is API-only, no themed pages** (consuming themes/apps render it).

### Admin API (11)

| Method+Path | Purpose |
|---|---|
| `POST /chains/add` | register chain (chain_id, network, RPC pool, explorer link) |
| `PUT/DELETE /chains/{chainId}` | chain maintenance |
| `PUT /chains/{chainId}/set-as-current` | designate active chain |
| `POST /{chainId}/processors/start` · `/stop` · `/restart` | scanning-daemon lifecycle control |
| `GET /{chainId}/latest-block-height` | live chain tip via RPC |
| `GET /{chainId}/processing-block-height` | scanner position |
| `POST /admins/me/link-wallet-address` · `GET /admins/me/wallet-addresses` | admin wallet binding |

### Admin UI pages (6)

`GET /ezyblockchain/` · `/control-panel` (probe → 200) · `/chains` `/add` `/{chainId}` `/{chainId}/edit`

### Web API (11)

| Method+Path | Purpose |
|---|---|
| `GET /chains/current` | active chain (probe → live BSC config) |
| `GET /chains/{chainId}` | chain detail |
| `GET /chains/{chainId}/blocks` | block list (explorer) |
| `GET /chains/{chainId}/blocks/{blockHeight}/transactions` | txs in block |
| `GET /chains/{chainId}/blocks/{blockHeight}/transactions/{txIndex}/transfers` | transfers in tx — full drill-down |
| `GET /chains/{chainId}/transactions` | chain-wide tx list |
| `GET /chains/{chainId}/accounts` | account/address list |
| `GET /chains/{chainId}/addresses/{address}/transactions` | per-address history (scan-time precomputed) |
| `GET /chains/{chainId}/contracts` | token/contract registry |
| `POST /users/me/link-wallet-address` · `GET /users/me/wallet-addresses` | end-user wallet binding |

---

## Entity model — 9 tables, 76 columns, with relationships

Extracted from sandbox `information_schema` (complete key-column analysis):

**Chain configuration:**
- **`ezyblockchain_chains`** (9 cols) — `chain_id` varchar(128) UNI (`0x38` hex-shaped, EVM chain ids), `network_name`, `network_type` MUL (`MAIN_NET`/`TEST_NET`-shaped), `provider` (Binance…), `symbol` MUL, `default_decimals`, **`store_all_data` tinyint default 1** (archival vs selective scanning), `rpc_http_urls` mediumtext (**JSON array of pooled endpoints** — 13 urls in the seeded BSC row), `explorer_url`. Chains are string-keyed (`chain_id` varchar) and everything downstream references it logically.

**Scan-progress bookkeeping (the processor machinery):**
- **`ezyblockchain_processing_block_height`** (5) — `chain_id` UNI + `height` + `processing` tinyint + `processor` varchar(128) + `processor_delay_time` int — **a per-chain scan cursor with lease semantics**: the `processor` column records which node/instance owns the scan (multi-instance-safe scanning), `processor_delay_time` throttles scan speed.
- **`ezyblockchain_processed_block_height`** (4) — `(chain_id, business_name)` composite-shaped + `height` — **per-consumer cursors**: downstream business modules (nft indexer, payment watcher, ...) track their own positions independent of the raw scan — the composability key.

**Chain data (scan output):**
- **`ezyblockchain_blocks`** (6) — `(chain_id, height)` natural key + `hash` MUL + `num_txs` MUL + `size` + `block_time` — minimal explorer block header.
- **`ezyblockchain_transactions`** (8) — `(chain_id, height, tx_index)` positioning + `hash` MUL, `tx_from`/`tx_to` both indexed, `tx_value` **char(78) — uint256 as decimal string** (no precision loss, the correct EVM-money representation), `status`.
- **`ezyblockchain_transfers`** (10) — `(chain_id, height, tx_index, transfer_index)` — **multiple asset movements per transaction** (event-log shaped); `event_type` MUL, `asset_type` MUL (native/ERC-20/ERC-721-shaped), `token_id` nullable MUL (NFT), `amount` char(78) — a normalized asset-movement ledger across all token types.
- **`ezyblockchain_addresses`** (10) — `(chain_id, address)` + `address_type` MUL (wallet vs contract), token metadata `name/symbol/decimals/total_supply` for contract rows, **`balance` char(78) MUL** — holdings tracking, `first_block_height` — first-seen positioning.
- **`ezyblockchain_address_transactions`** (6) — `(chain_id, address, address_index, address_tx_type)` → `(height, tx_index)` — **the precomputed per-address history index**; `address_tx_type` distinguishes sender/receiver/contract-involvement roles.

**NFT layer:**
- **`ezyblockchain_nfts`** (12) — `(chain_id, contract_address, token_id)` natural key + `name`, `uri` varchar(1200), `description`, `metadata` varchar(500), `status` MUL, **`owner` MUL, `price` char(78) MUL**, `last_tx_height` — NFT ownership with marketplace-shaped pricing: not just indexing but **trade-ready NFT state**.

**Relationship style:** platform standard — zero FK constraints, all logical references. The composite natural keys `(chain_id, height, tx_index[, transfer_index])` mirror chain structure exactly; `chain_id` varchar is the universal join key. No table links wallets to `ezy_users`/`ezy_admins` in this schema — **wallet-linkage rows live elsewhere** (❓ presumably core user/admin meta tables — the linking endpoints exist but no `ezyblockchain_wallets`/`user_wallets` table exists here; already registered as OQ-29).

## Integration surfaces

- **Admin APIs:** chain registry + processor lifecycle + scan monitoring — automation-complete for operating an indexing fleet (wire into ops dashboards: `latest-block-height` minus `processing-block-height` = indexer lag).
- **Web APIs:** the full explorer surface + user wallet binding — consumable by any theme/app; API-only means the plugin is pure infrastructure, presentation belongs to consumers.
- **Per-business cursors:** the `(chain_id, business_name)` processed-height table is itself an integration contract — downstream plugins register as scan consumers and replay chain data at their own pace **without re-scanning the chain** (event-sourcing-over-blockchain pattern).
- **Processor lifecycle control:** start/stop/restart per chain enables blue-green scanning maintenance and controlled catch-up after outages.
- **Library payload (artifact):** web3j `abi` + Java-WebSocket in both lanes — contract ABI decoding and WS-RPC subscriptions are technically available to the processors; how much is wired is unverified.
- **Settings:** `BlockchainSettingsConfig` artifact-evidenced; exact keys unverified.

## Composable behaviors

- **No declared runtime dependencies** — pure infrastructure plugin; everything composes downward into it.
- **The scan-consumer architecture is the composition story:** any plugin needing chain events (payment confirmation for [ezypayment](ezypayment.md)-shaped crypto checkout, NFT-gating for content, token balances for loyalty) registers a `business_name` cursor and consumes normalized blocks/transactions/transfers instead of running its own node integration. This is the platform-level answer to "every crypto feature re-implements chain scanning".
- **Wallet-linked identities compose platform-wide:** user/admin wallet binding + the `user_id`-centric platform model means any plugin can gate features on chain state of linked wallets (holdings in `addresses.balance`, NFT ownership in `nfts.owner`).
- The NFT table's `price`/`status` fields are marketplace-shaped — an NFT-trading feature could be built directly on this indexed state without additional chain scanning.
- Natural pairing with [ezypayment](ezypayment.md) for crypto payment verification: transfers to a merchant wallet address are already normalized and queryable per-address.

## Known gaps + open questions

- **Where wallet-link rows live** — no linkage table in the plugin schema despite linking endpoints; presumably user/admin meta or settings storage (already registered as OQ-29, important for integration design).
- **Proof-of-ownership mechanism for linking** — challenge/signature flow invisible in routes; if linking is bare-address-assertion that's a security-relevant fact (part of OQ-29).
- Processor runtime behavior — scanner never run on sandbox (`processingBlockHeight: 0`); scan throughput, RPC failover across the 13-url pool, `store_all_data` selective indexing all unverified (OQ-56). Reorg handling specifically: no `orphaned`/`canonical` flags in the schema — **unclear how chain reorganizations are handled at all** (already registered as OQ-30).
- Whether `store_all_data=false` selective indexing is implemented or aspirational.
- Web3j ABI decoding usage — artifact present, runtime wiring unknown.
- Migration warning observed on 1.5.9 artifact review: dropping a nonexistent index — benign but noisy; unclear if fixed in 0.0.4 on 1.6.1.
- Non-EVM chains — `chain_id`/`network_type`/`provider` model is generic but everything else (decimals, char(78) uint256, hex chain ids) is EVM-shaped; non-EVM support ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 28 routes — 17 admin (11 API + 6 pages) + 11 web API; no web UI pages (API-only consumer surface).
2. Schema extraction: 9 tables / 76 columns from sandbox `information_schema` — full analysis above.
3. Live probes (2026-11-30): `GET web /chains/current` → 200 seeded **BSC mainnet** config with 13-RPC pool; `GET admin /0x38/latest-block-height` → `136606909` (**live RPC reachability proven**); `GET .../processing-block-height` → `0` (scanner idle); explorer endpoints (blocks/transactions/contracts/accounts) → 200 empty (nothing scanned yet); `GET admin /admins/me/wallet-addresses` → 200 `[]`; `GET web /users/me/wallet-addresses` → 401 (auth correctly gated); `GET /ezyblockchain/control-panel` → 200 HTML.
4. Startup: 35 log mentions, 0 errors on sandbox core 1.6.1.
5. Key verifications: uint256-as-char(78) representation across value columns; scan-cursor lease semantics in `processing_block_height`; per-business consumer cursors in `processed_block_height`; the explorer drill-down route triple block→tx→transfers.

[Back to the plugin index](README.md)
