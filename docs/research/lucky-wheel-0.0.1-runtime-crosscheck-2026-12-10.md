# Lucky Wheel 0.0.1 runtime cross-check — 2026-12-10

**Status:** `DONE_WITH_CONCERNS`; parent-only because independent runtime lane creation failed with `out_of_quota`.

Runtime was the disposable sandbox. The socket process was started manually; `wheel.json` was temporarily patched only for controlled stock probes and restored byte-for-byte afterward.

## Positive controls

1. Marketplace install completed with signature fetch and all five lanes activated.
2. Correct socket boot logged dynamic decoration `zone: lucky-wheel added plugin: lucky-wheel` and `zone: lucky-wheel added app: lucky-wheel`, then `start apps: [lucky-wheel]` and `socket server start successfully!!!`.
3. Web `/` returned `302 /index.html`; `/api/v1/lucky-wheel` returned `{"name":"lucky-wheel"}`.
4. Anonymous `/lucky-wheel/settings` redirected to `/login`; authenticated admin returned `200` with only `Reward Table` content.
5. No `lucky`/`wheel` database tables existed after install and gameplay.

## Socket matrix evidence

- `Guest` with both correct and wrong passwords succeeded as anonymous.
- Arbitrary valid username `Attacker1` succeeded as anonymous.
- Invalid/blank usernames were normalized to generated `Guest#N` users.
- Unknown zone returned `zone not found`; chat zone rejected the guest-style login as `invalid token`.
- 20 simultaneous same-user connections produced exactly 15 successes and 5 `has gotten maximum sessions` errors.
- `APP_ACCESS` returned dynamic app id `3` in this installation.
- `spin` accepted `{}`, null, string, array and a 20,000-byte object payload; payload shape did not matter.
- Unknown app/commands and impossible app ids produced no response in the probe window; valid but non-accessed app ids returned `user hasn't accessed app yet`.
- A 120-request burst triggered `max request per second` followed by disconnect; slower spins at ~30 ms intervals continued without errors.

## Controlled stock evidence

Patch: index 0 quantity 2 ratio 100; all others quantity 0 ratio 0.

First process:

```text
spin 1 -> result 0
spin 2 -> result 3
spin 3 -> result 7
```

Restarted process, two independent users:

```text
StockUserA first  -> result 0
StockUserB first  -> result 3
StockUserA second -> result 7
StockUserB second -> result 7
```

This runtime behavior, combined with direct bytecode, confirms double decrement, global shared stock and restart reset. Restored `wheel.json` sha256 matched the artifact exactly.

## Negative/not-tested boundary

- No exact probability-quality test was performed; support-set probes are not RNG audits.
- No malformed websocket frame fuzzing was performed.
- No management-plane exploitation or credential probing was performed beyond unauthenticated `/management/health-check` returning `OK`.
- No HTTPS/reverse-proxy deployment was tested.
- No independent lane evidence exists.
