# EzyBlockchain 0.0.4 runtime cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** The independent runtime lane was not created because the artifact lane creation already failed with `out_of_quota`. All runtime work was parent-controlled in the disposable ezyblog sandbox; no real keys, funds, credentials, or production RPC credentials were used.

## Positive controls

Manual install/activation succeeded and admin/web health returned 200/200. Fresh activation auto-created exactly one seeded BSC mainnet chain (`0x38`) and 9 generated plugin tables. The admin control panel returned 200.

Public explorer APIs were live unauthenticated: current chain, chain detail, blocks, accounts and contracts all returned 200. The live BSC `latest-block-height` probe succeeded (`138716789`-class tip at probe time; exact observed value recorded in the runtime log), proving real RPC integration.

Anonymous wallet endpoints correctly returned 401.

## Controlled fake-chain scan

A controlled host-local JSON-RPC endpoint was registered as chain `bc-fake` with start height 1. The admin `latest-block-height` probe made the server call the fake endpoint and returned the fake height. Starting the processor advanced processing height from 1 to 5 and persisted blocks 1–4. A second start while active returned `403 {"processors":"started"}` — the positive active-state control.

After a container restart, the processing flag remained `true`, but `POST /processors/start` returned 204 rather than the active-state 403. Because the pre-restart control proves what an active pipeline returns, this confirms that plugin/runtime state does not auto-resume the local scanner thread even though the database still says processing. Operators can therefore see a false “processing” state after restart.

## Public RPC disclosure and server-side egress

The seeded public `chains/current` response exposed all 13 BSC RPC URLs. More importantly, after registering the controlled chain, the anonymous public chain-detail response exposed the internal fake RPC URL `http://172.17.0.1:18765/` verbatim, while the server actually contacted that endpoint. Thus private/credential-bearing RPC URLs configured by admins are public disclosure and server-side egress configuration, not hidden infrastructure detail.

## Validation and registration negatives

- Omitting `networkType` did not produce clean validation: it returned `500 javax.persistence.PersistenceException` and no row.
- Chain id `bc-fake` was accepted even though it is not a hex chain id.
- No evidence of chain-id/RPC consistency validation exists or appeared in the controlled probe.

## Wallet-linking positive/negative controls

Two independent users were registered through real ezylogin registration. Anonymous wallet access remained 401.

Malformed signature behavior is unsafe operationally:

- `sign: "0x00"` returned `500 ArrayIndexOutOfBoundsException`
- omitted sign returned `500 NullPointerException`

A valid generated test-key `personal_sign` over exactly the lowercase wallet address returned 204 and appeared in that user’s wallet list. The decisive negative control followed: submitting **the same static signature** as a second independent user also returned 204, and both users’ wallet lists contained the same address. This runtime-confirms cross-account replay/multi-binding. The same signed address could also be linked to the super-admin wallet meta through the coarse authenticated-only admin API.

## Cleanup verification

After probes:

- original admin/web plugin activation files were restored
- `admin/plugins/ezyblockchain` and `web/plugins/ezyblockchain` were removed and the container restarted
- generated `ezyblockchain_*` tables were dropped because they did not exist before the probe
- fixture users/tokens/meta were deleted
- the test wallet admin-meta row was deleted
- final fixture/table counts were zero
- admin/web health remained 200/200

## Not runtime-proven

- RPC failover under partial endpoint outage
- scanner throughput/memory behavior on transaction-heavy real-chain blocks
- `storeAllData=false` NFT-selective indexing correctness
- live reorg behavior (artifact already proves no reorg machinery)
- NFT URI overflow behavior in a live scan
- low-privilege admin positive control for authenticated-only admin APIs
