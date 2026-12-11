# EzyBlockchain parent artifact cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** The independent artifact lane could not be created: `out_of_quota`. This is the parent spot-check against exact marketplace zips `0.0.1`–`0.0.4` and CFR output for `0.0.4`.

## Exact artifact identity

`ezyblockchain-0.0.4.zip` is 23,279,197 bytes, 97 files, sha256 `d931f5d1c9895b36fa8f4bb89380d2621e345858d0b03598357fadddbd53fdf8`. It contains an admin plugin, web plugin, and a large duplicated third-party lane payload.

| artifact | sha256 | classes |
|---|---|---:|
| `ezyblockchain-admin-plugin-0.0.4.jar` | `788fee384e81aba79197cdb8455122f262828e54686bbe53cf2e6c80f239d3bf` | 68 |
| `ezyblockchain-sdk-0.0.4.jar` | `02b94cf51fec22933207badf524c74d34c9fc41b44f101dbb7a390a2895e4cb8` | 126 |
| `ezyblockchain-web-plugin-0.0.4.jar` | `a87c5d6a352a2b509fa1532c8c4a4ea07cf1caf476bebfdeb6dee7e1d7cd485e` | 43 |

Both lanes bundle web3j 5.0.0, okhttp 4.3.1, Kotlin stdlib 1.3.61, bcprov-jdk15on 1.65, Java-WebSocket 1.3.8, rxjava 2.2.2 and related native/jnr libraries. This is dependency-hygiene evidence, not a claim about exact CVEs.

## Release archaeology

Verified downloadable versions: `0.0.1`–`0.0.4`.

- `0.0.1 → 0.0.2`: large rename from unprefixed entities/services/repositories to `B*` classes plus broad controller/converter changes. These zips use leading-slash entry paths.
- `0.0.2 → 0.0.3`: broad class-byte churn plus normalized zip entries and admin menu/messages/info packaging.
- `0.0.3 → 0.0.4`: **zero class-byte changes in all three plugin jars**. Changes are dependencies/module/info metadata plus three admin chain/control-panel templates.

The template delta is security-relevant but narrow: `0.0.3` interpolated `chain.chainId` directly into generated onclick JavaScript strings; `0.0.4` moves those values into `data-chain-chain-id` attributes. This closes those specific admin JS-injection sinks. It does **not** change scanner, wallet-signature, RPC-validation, or public-disclosure logic.

## Route/authorization corrections

Feature-gated admin routes exist and are meaningful:

- `blockchain_management`: chain add/update/delete/set-current and chain pages
- `blockchain_control_panel`: processor start/stop/restart and control-panel page

But not every sensitive admin API is feature-gated:

- `GET /{chainId}/latest-block-height` is only `@Authenticated` and causes server-side RPC calls
- admin wallet linking/listing is only `@Authenticated`, no `@EzyFeature`

Web explorer APIs are unauthenticated by design. Wallet APIs are authenticated. The public chain response model includes the complete `rpcHttpUrls` set; this is not redacted.

## Wallet proof-of-ownership mechanism

The old profile was right that ECDSA proof exists, but incomplete about its strength. Exact bytecode:

- `LinkWalletAddressValidator` requires `[a-zA-Z0-9]{8,64}` then calls `Web3js.verifySignature(walletAddress, walletAddress, request.sign)`
- the signed message is exactly the wallet address itself
- verification is Ethereum `personal_sign` recovery and case-insensitive address comparison
- there is no server-issued nonce, expiry, domain separator, chain binding, account binding, or single-use challenge

Malformed signatures are outside clean validation: short hex input can raise `ArrayIndexOutOfBoundsException`; missing/null sign can raise `NullPointerException` before a controlled 400.

## Chain registration and RPC trust

`SaveChainRequest` validation checks required strings, nonnegative decimals/start height/delay, duplicate chain id, non-empty RPC URL set, and syntactic URL validity. It does **not** validate chain-id shape beyond blank/duplicate checks, does not require `networkType`, does not call `eth_chainId`, and does not verify endpoint ownership/chain consistency. Arbitrary syntactically valid internal or external URLs can be registered by a `blockchain_management` admin and are then used server-side by scanner/latest-height calls.

## Scanner architecture and correctness limits

The scanner is a local sequential height loop:

1. fetch `ethGetBlockByNumber(height, true)`
2. extract transactions and receipts in parallel
3. save blocks/transactions/transfers/addresses/NFTs
4. increment `processingBlockHeight`

Decisive artifact limits:

- no block-hash/parent-hash continuity check
- no confirmation-depth delay
- no canonical/orphan flags or rollback/rescan logic
- no atomic lease acquisition despite lease-shaped `processor` columns
- in-memory `PipelineManager` ownership only, so multiple admin instances can start duplicate scanners for the same chain
- no plugin bytecode automatically restarts pipelines after runtime restart
- `height=0` means start at current chain tip, not genesis
- `PUT /chains/{id}` rewrites `startBlockHeight` into the processing row, silently resetting scan progress as a side effect
- deletion removes only chain/processing rows and leaves normalized scan data orphaned
- round-robin RPC selection is not the same as validated failover; failed requests bubble into scanner retry

NFT data collection is contract-call only (`ownerOf`, `tokenURI`); it does not fetch off-chain metadata. Overlong token URIs are “standardized” by keeping the **last** 1200 characters, which corrupts normal URL prefixes rather than truncating the tail.

Two more NFT/selective-indexing artifact facts are decisive:

- web3j generated ERC721 `TRANSFER_EVENT` indexed order is `from,to,tokenId` (confirmed in bundled `contracts-5.0.0.jar`: Address, Address, Uint256), but the plugin extractor uses position 1 as `from` and position 0 as `to`. Thus NFT transfer direction is reversed while ERC721 approval uses the normal order.
- `storeAllData=false` filters transactions to addresses explicitly registered in `NftDataFetcherManager`. The stock registry starts empty and there is no management API in the plugin surface, so selective indexing is integration-dependent: without a downstream plugin registering contract fetchers, the scanner can advance while indexing no transactions/blocks at all.
- NFT enrichment calls current `ownerOf`/`tokenURI` at scan time rather than state at the historical block height. Backfilled NFT rows are therefore current-state-shaped, not historical ownership truth.
- Missing receipts have no skip/quarantine path; receipt results are collected directly, so lagging/inconsistent RPC nodes can repeatedly fail the scan loop at that height.
- Persistence is staged across repositories without a block-wide transaction boundary. Natural-key upserts reduce duplicate corruption, but block/transaction/transfer/address/NFT persistence is not atomic.

## Schema and migration boundary

No plugin-owned SQL migration scripts ship in the zip or jars. Runtime activation generated 9 tables/76 columns from JPA entity metadata: chains, processing height, processed height, blocks, transactions, transfers, addresses, address transactions, NFTs. Indexes enforce logical natural uniqueness alongside surrogate `id` primary keys, but there are no foreign keys/cascades. Backup/rollback must therefore explicitly handle generated scan data and wallet meta rows; removing plugin files does not clean the schema or indexed chain data.
