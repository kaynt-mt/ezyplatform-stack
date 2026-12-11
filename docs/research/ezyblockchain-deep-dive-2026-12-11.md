# EzyBlockchain 0.0.4 deep-dive — 2026-12-11

**Status: DONE_WITH_CONCERNS.** Evidence class: exact artifact decomposition across `0.0.1`–`0.0.4` + disposable sandbox runtime with controlled fake JSON-RPC chain + real user registration/wallet-signature controls. Independent sessions could not be created because `out_of_quota`; this report intentionally does **not** claim independent cross-check.

## Executive verdict

EzyBlockchain is not a wallet/payment product. It is a read-oriented EVM chain indexer, public explorer API, chain-registry/control-plane plugin, and wallet-address identity binder. It is potentially useful infrastructure, but not production-safe as a correctness-critical chain indexer or strong wallet-auth primitive without compensating controls.

Most decisive corrections:

1. **Wallet linking has real ECDSA proof-of-ownership**, correcting older uncertainty — but it signs only the wallet address itself. There is no nonce, expiry, domain separation, or account binding. Runtime proved the same valid static signature can bind the same wallet to two distinct users.
2. **Malformed wallet signatures can escape validation**: `0x00` and omitted sign returned 500 (`ArrayIndexOutOfBoundsException`, `NullPointerException`) instead of a clean 400.
3. **Configured RPC URLs are public data**. The anonymous chain API returns the full `rpcHttpUrls` list. Runtime proved an internal fake RPC URL was disclosed verbatim while the server used it.
4. **Chain/RPC validation is syntactic, not semantic**. No `eth_chainId` or endpoint consistency check. Runtime accepted non-hex chain id `bc-fake` and contacted the controlled internal endpoint.
5. **The scanner is not reorg-safe**. Artifact contains no block-hash continuity, confirmations, canonical/orphan marking, rollback, or fork handling.
6. **The processing flag is not operational truth after restart**. Runtime proved a true DB flag can outlive the local scanner thread; start after restart returned 204 whereas active duplicate start before restart returned 403.
7. **Chain editing resets scan position as a side effect** because update logic saves submitted `startBlockHeight` into the processing row.
8. **Deleting a chain orphans indexed data**: only chain/processing rows are removed, not blocks/transactions/transfers/addresses/NFTs.
9. **NFT indexing has two correctness defects**: transfer extraction reverses ERC721 from/to, and overlong URI handling keeps the last 1200 characters rather than truncating the tail.
10. **0.0.4 is not scanner/wallet hardening**, but it is not purely metadata either: zero class-byte changes from 0.0.3, while templates remove direct interpolated `chainId` onclick JavaScript sinks.

Positive controls matter: activation succeeds, generated schema appears, real BSC RPC integration works, the scanner can advance and persist empty controlled blocks, anonymous wallet endpoints are 401, valid signatures work, and cleanup restored the sandbox.

## Artifact and release delta

Exact details are in [ezyblockchain-parent-artifact-crosscheck-2026-12-11.md](ezyblockchain-parent-artifact-crosscheck-2026-12-11.md) and [ezyblockchain-parent-artifact-matrix-2026-12-11.json](ezyblockchain-parent-artifact-matrix-2026-12-11.json).

Key facts:

- latest verified version `0.0.4`; zip sha256 `d931f5d1c9895b36fa8f4bb89380d2621e345858d0b03598357fadddbd53fdf8`
- 23.3 MB because web3j/okhttp/kotlin/bcprov/rxjava/native libraries are duplicated in both lanes
- admin 68 classes, sdk 126 classes, web 43 classes
- 9 generated tables / 76 runtime columns
- no plugin-owned SQL migrations
- `0.0.3 → 0.0.4` zero class-byte changes; chain/control-panel template injection sinks were narrowed

## Runtime evidence

Exact probe matrix is in [ezyblockchain-0.0.4-runtime-crosscheck-2026-12-11.md](ezyblockchain-0.0.4-runtime-crosscheck-2026-12-11.md) and [ezyblockchain-0.0.4-runtime-matrix-2026-12-11.json](ezyblockchain-0.0.4-runtime-matrix-2026-12-11.json).

The controlled scan sequence matters:

- before restart, active duplicate start returned `403 {"processors":"started"}`
- after restart, processing remained true but start returned `204`
- therefore the scanner is in-memory/local and does not auto-resume, despite the DB flag

The wallet replay sequence matters equally:

- a valid generated test signature over exactly the wallet address succeeded for user one
- the identical signature succeeded for a second independent user
- both users listed the same wallet address
- the same signed address could also bind to the super-admin wallet meta

This is not merely theoretical artifact replay; it is runtime-confirmed multi-account binding.

## Security boundary

### Public disclosure of infrastructure configuration

The anonymous chain response includes the complete RPC URL set. This can expose private RPC endpoints, internal network layout, provider credentials embedded in URLs, or paid provider quota endpoints. Operators must treat every configured RPC URL as public.

### Authenticated chain administration is a server-side egress boundary

`blockchain_management` is feature-gated, so this is not an unauthenticated SSRF claim. But authorized chain administrators can register arbitrary syntactically valid internal or external HTTP(S) endpoints, and scanner/latest-height calls make server-side requests to them. The system neither validates chain-id consistency nor separates infrastructure URLs from public output.

`GET /{chainId}/latest-block-height` is only `@Authenticated` without `@EzyFeature`, so it is a broader authenticated-trigger surface than chain management. Wallet admin APIs are likewise only authenticated.

### Wallet binding is weak identity attestation

The signature proves control of a key at some point, not a fresh login intent. Because the message is only the address, a captured signature is reusable across accounts, sites using the same plugin, and time. Do not use this binding alone for token-gated high-value actions, withdrawals, or wallet login.

### Scanner correctness

This is a sequential tip-follower. It lacks finality/reorg handling and stores rows as it goes. Indexed data can be wrong after reorgs. It also lacks distributed lease acquisition: the DB columns look lease-shaped, but ownership is in-memory. Multiple runtime instances can process the same chain concurrently.

### NFT/selective indexing correctness

The bundled web3j ERC721 event order is `from,to,tokenId`, but plugin transfer extraction reads indexed position 1 as `from` and 0 as `to`. NFT transfer direction is therefore reversed. Separately, `storeAllData=false` only processes transactions involving contract addresses explicitly registered in `NftDataFetcherManager`; the stock registry starts empty and there is no admin API to register one. Selective indexing is therefore downstream-plugin integration machinery, not a complete automatic mode. NFT enrichment also queries current `ownerOf`/`tokenURI` at scan time rather than historical state at the block height. Missing transaction receipts have no skip/quarantine path, and per-block writes across repositories are not transactionally atomic, although natural-key upserts reduce duplication.

### Data lifecycle

Scan data is normalized but unmanaged:

- editing a chain can reset scan progress accidentally
- deleting a chain leaves indexed scan data orphaned
- removing the plugin does not clean generated tables
- NFT/state rows are not revalidated against canonical chain state

## Corrective operational guidance

Before production use:

1. never put credentials in RPC URLs; use private egress proxies and treat URLs as public
2. restrict chain administration tightly and audit `blockchain_management`
3. replace wallet proof with a server-issued nonce/domain/expiry challenge before relying on it
4. run only one scanner node for a chain and monitor real process health, not just DB `processing`
5. backfill with confirmations/finality-aware infrastructure outside the plugin or accept non-canonical data risk
6. do not edit a chain without checking the scan cursor; capture current height first
7. explicitly archive/delete dependent scan rows before deleting a chain or uninstalling
8. treat scanner output as best-effort analytics, not settlement/payment truth
9. validate NFT URI semantics before consuming metadata; overlong URI storage is corrupted
10. upgrade third-party dependency hygiene separately; the bundled web3j-era payload is old, but exact CVE claims were not part of this review

## Open limits

The following remain artifact-only/unproven rather than runtime facts: exact RPC failover behavior, throughput under real transaction-heavy blocks, `storeAllData=false` NFT-selective behavior, NFT URI overflow in live scanning, and low-privilege admin reachability of authenticated-only endpoints. They are tracked in open questions where still useful.
