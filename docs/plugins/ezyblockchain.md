# ezyblockchain

EVM chain indexing infrastructure — **not a wallet/payment product**. It combines a multi-chain registry, RPC endpoint pools, sequential block scanning, normalized explorer tables, public explorer APIs, processor lifecycle controls, and wallet-address linking for admins/users.

- **Marketplace version verified:** `0.0.4` on disposable sandbox core 1.6.1
- **Evidence deep-dive:** [../research/ezyblockchain-deep-dive-2026-12-11.md](../research/ezyblockchain-deep-dive-2026-12-11.md)
- **Artifact matrix:** [../research/ezyblockchain-parent-artifact-matrix-2026-12-11.json](../research/ezyblockchain-parent-artifact-matrix-2026-12-11.json)
- **Runtime matrix:** [../research/ezyblockchain-0.0.4-runtime-matrix-2026-12-11.json](../research/ezyblockchain-0.0.4-runtime-matrix-2026-12-11.json)
- **Cross-check status:** parent-only; independent lane creation failed with `out_of_quota`

## What it is

| Capability | Verification | Notes |
|---|---|---|
| Multi-chain registry | ✅ runtime | Seeded BSC mainnet (`0x38`) plus admin CRUD; arbitrary `bc-fake` accepted |
| RPC endpoint pool | ✅ runtime | Full RPC URL set is returned by anonymous public chain APIs |
| Latest-height RPC query | ✅ runtime | Seeded BSC RPC returned live tip; controlled internal endpoint was contacted |
| Sequential scanner lifecycle | ✅ runtime | Start/stop/restart exist; controlled fake chain advanced 1→5 and persisted empty blocks |
| Public block-explorer API | ✅ runtime | Unauthenticated block/tx/transfer/address/contract query surface |
| Wallet linking | ✅ runtime | Real `personal_sign` verification exists but is nonceless/replayable |
| Token/NFT indexing model | ✅ artifact + schema | Transfer, address, contract and NFT tables exist; heavy real-chain behavior unproven |
| Chain write/signing/private-key management | ❌ absent | No transaction signing/sending endpoints or key custody were observed |

## Critical security and correctness facts

### Wallet proof exists but is weak attestation

`POST /users/me/link-wallet-address` and `POST /admins/me/link-wallet-address` verify Ethereum `personal_sign` recovery. However the signed message is exactly the wallet address itself. There is no server nonce, expiry, domain separation, account binding, or one-time challenge.

Runtime proof:

- valid signature → 204 for first user
- **same static signature** → 204 for second independent user
- both users listed the same wallet address
- malformed `0x00` or omitted sign returned 500 instead of clean 400

Use this only as weak address association. Do not use it alone for wallet login, withdrawals, token gating, or high-value authorization.

### RPC configuration is public and sensitive

`GET /chains/current` and `GET /chains/{chainId}` are unauthenticated and include the full `rpcHttpUrls` array. Runtime proved a controlled internal endpoint `http://172.17.0.1:18765/` was exposed verbatim. Treat all configured RPC URLs as public. Never put credentials in them; use a private egress proxy if secrecy/quota protection matters.

### Chain validation is syntactic

Registration validates required fields and URL syntax, but not semantic chain consistency. It does not call `eth_chainId`, does not verify endpoint ownership, and does not constrain `chainId` to hex. Runtime accepted `bc-fake`; omitting `networkType` produced a persistence 500 rather than validation 400.

### Authorization is not uniformly feature-scoped

Chain management/control-panel routes are feature-gated (`blockchain_management`, `blockchain_control_panel`). But `GET /{chainId}/latest-block-height` and admin wallet APIs are only `@Authenticated` in artifact. Do not infer least-privilege scoping without deployment-level testing.

### Scanner is local and non-canonical

Artifact and runtime agree:

- scanner state/thread is local memory, while DB records a processing flag/height
- duplicate start while active returns 403
- after restart, DB can still say processing while no pipeline is active
- no automatic resume bytecode was found
- no distributed lease/atomic ownership exists
- no block-hash continuity, confirmation depth, canonical/orphan marking, rollback, or reorg handling exists
- editing a chain saves `startBlockHeight` back into the processing row, silently resetting scan progress
- deleting a chain leaves indexed scan rows orphaned

Therefore treat scan output as best-effort analytics, not settlement or payment truth.

## Endpoint inventory

### Admin API

Feature-gated chain management/control panel:

- `POST /chains/add`
- `PUT/DELETE /chains/{chainId}`
- `PUT /chains/{chainId}/set-as-current`
- `POST /{chainId}/processors/start`
- `POST /{chainId}/processors/stop`
- `POST /{chainId}/processors/restart`
- `GET /{chainId}/processing-block-height`
- `GET /control-panel` page and chain CRUD pages

Coarse authenticated-only APIs:

- `GET /{chainId}/latest-block-height` — triggers outbound RPC
- `POST /admins/me/link-wallet-address`
- `GET /admins/me/wallet-addresses`

### Web API

Unauthenticated explorer/config:

- `GET /chains/current`
- `GET /chains/{chainId}`
- `GET /chains/{chainId}/blocks`
- `GET /chains/{chainId}/blocks/{height}/transactions`
- `GET /chains/{chainId}/blocks/{height}/transactions/{txIndex}/transfers`
- `GET /chains/{chainId}/transactions`
- `GET /chains/{chainId}/accounts`
- `GET /chains/{chainId}/addresses/{address}/transactions`
- `GET /chains/{chainId}/contracts`

Authenticated user wallets:

- `POST /users/me/link-wallet-address`
- `GET /users/me/wallet-addresses`

## Schema and data lifecycle

No plugin-owned SQL migrations ship. Runtime activation generated 9 tables / 76 columns from JPA metadata:

- `ezyblockchain_chains`
- `ezyblockchain_processing_block_height`
- `ezyblockchain_processed_block_height`
- `ezyblockchain_blocks`
- `ezyblockchain_transactions`
- `ezyblockchain_transfers`
- `ezyblockchain_addresses`
- `ezyblockchain_address_transactions`
- `ezyblockchain_nfts`

Important shape:

- monetary/token amounts use long decimal strings (`char(78)`), correct for uint256 precision
- natural keys mirror `(chain_id,height,tx_index[,transfer_index])`
- no foreign keys or cascades
- ERC721 transfer extraction reverses `from`/`to` relative to the bundled web3j event order; NFT transfer direction is not trustworthy
- NFT owner/URI enrichment queries current chain state at scan time, not state at the scanned historical height
- missing transaction receipts have no quarantine path and block persistence is staged/non-atomic
- NFT URI is limited to 1200 chars, but overlong input keeps the **last** 1200 chars, corrupting normal URL prefixes
- `storeAllData=false` only indexes transactions touching contract addresses explicitly registered by downstream integrations; the stock registry starts empty, so it is not automatic broad selective indexing
- wallet links live in core user/admin meta as `walletAddress`, not a dedicated wallet table

## Integration guidance

Use as:

- a low-risk experimental explorer/indexing base
- a source of normalized chain rows for analytics
- a controlled scanner in a single-node deployment

Do **not** use as:

- sole payment/settlement confirmation source
- strong wallet-login proof
- multi-node scanner without external coordination
- canonical chain-history source on reorg-prone chains

Before production:

1. put RPC behind a private egress proxy and assume URLs are public
2. implement nonce/domain/expiry-bound wallet challenge
3. add confirmation-depth/finality/reorg reconciliation outside the plugin
4. enforce exactly one scanner instance per chain externally
5. back up generated chain tables explicitly before uninstall/upgrade
6. archive/delete scan rows intentionally before deleting a chain
7. monitor actual scanner process/lag rather than trusting the processing flag

## Release note

`0.0.4` has zero class-byte changes from `0.0.3`, but its admin templates move `chainId` values out of directly interpolated onclick JavaScript strings into data attributes. That is narrow UI hardening only; it does not change scanner correctness, RPC validation, public disclosure, or wallet proof semantics.

[Back to the plugin index](README.md)
