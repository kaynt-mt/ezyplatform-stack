# AgentKit installer drift recheck — beta-only generated pin churn (2026-12-16)

> **Track B — evidence / mechanism / gap.** Byte-level diff evidence for the mutable `https://agentkit.best/install.sh` installer drift first detected in the 2026-12-15 evening scan, re-verified during the 2026-12-16 trial-deployment wave.

## Verdict

**Accept the new installer hash. The drift is beta-channel generated pin churn only; the stable 3.4.0 supply chain is unchanged.**

## Evidence (VERIFIED, disposable-environment)

- Previous pinned installer SHA-256: `7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142` (adopted 2026-12-15 in the 3.4.0 upgrade).
- Current installer SHA-256: `cb4fdb1e0c830c20e97da2e31d8910582d4252bb7540ed4bd648ae9e0581291e`, length **35,249 bytes** unchanged, server `Last-Modified: Tue, 15 Dec 2026 17:26:36 GMT`.
- Byte-level diff between the two installer copies: the **only** differences are in the generated pin block — beta artifact pins moved `3.5.0-beta.5` → `3.5.0-beta.7` (URLs/hashes/sizes for the beta channel). All six stable `3.4.0` URL/hash/size entries, the bootstrap verifier pin (`2.2.0-beta.8`), and all non-generated installer text are byte-identical.
- Re-downloaded stable linux/amd64 `3.4.0` archive: SHA-256 `cc9c884a8c6010081d3294e090f1fc5fa7c20dc297b1bdff7660eee11bc06d5f`, 21,796,073 bytes — **unchanged** from the 3.4.0 upgrade evidence.
- Rechecked again at the end of the 2026-12-16 trial wave: hash/length/Last-Modified unchanged — no further drift during the day.

## Policy consequence

This is the second beta-only drift in two days. Treating every beta-pin churn as stable supply-chain drift would make fresh syncs fail continuously for no stable-channel reason; treating arbitrary installer hashes as acceptable would defeat the pin. The adopted policy:

1. **Pin the installer hash, but accept a new hash when byte-diff evidence shows the delta is confined to the beta generated-pin block** (stable entries, bootstrap pin, and installer logic byte-identical). That is exactly this case.
2. **Long-term direction: pin the stable artifact/version pair rather than the mutable installer** where the environment permits, so beta churn never breaks stable installs. This remains the recommended upstream-facing improvement.
3. Never auto-accept an installer hash without the byte-diff evidence above. Any change outside the beta pin block — stable artifact entries, bootstrap verifier, installer logic — is a hard stop requiring fresh review.

Adopted in this change: installer SHA-256 `cb4fdb1e0c830c20e97da2e31d8910582d4252bb7540ed4bd648ae9e0581291e` replaces `7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142` in `upstream.lock.json`. CLI/kits remain pinned at stable `3.4.0`; no beta channel is adopted.

## Second drift same policy — beta.7 → beta.9 (2026-12-17)

- New installer SHA-256: `959246b14a6eb0318362c7bdd6452362f226b7ff7892a03ad8e711c90bd22596`, length unchanged at 35,249 bytes.
- Byte-diff against the `cb4fdb1e` copy: exactly **14 changed lines**, all confined to the beta generated-pin block (`3.5.0-beta.7` → `3.5.0-beta.9`, six platform artifact entries plus the beta version selector). Stable `3.4.0` entries (incl. linux/amd64 `cc9c884a...`), bootstrap verifier `2.2.0-beta.8`, and all installer logic byte-identical.
- Same acceptance policy applied: beta-only churn accepted with evidence; stable supply chain untouched.
