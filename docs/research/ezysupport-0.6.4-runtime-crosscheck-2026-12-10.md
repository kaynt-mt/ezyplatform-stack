# Ezysupport 0.6.4 runtime cross-check — 2026-12-10

Status: **DONE_WITH_CONCERNS**. Sandbox-only, benign fixtures, no independent lane. No real certificate issuance, outbound provider call, destructive host payload, real secret or PII was used.

## Runtime matrix

| ID | Probe | Result | Verdict |
|---|---|---|---|
| R1 | Certbot domain arithmetic probe `x;echo $((1337*3));#` | `400`, message `4011\n` | shell interpolation confirmed |
| R2 | PASSWORD normal value | 204, ciphertext stored | encryption confirmed |
| R3 | PASSWORD mask `********` | 204, ciphertext unchanged | mask-preserve confirmed |
| R4 | PASSWORD blank | 204, ciphertext cleared | blank-clear confirmed |
| R5 | Resubmit visible ciphertext | ciphertext length 44 → 88 | double-encryption corruption confirmed |
| R6 | nginx encoded traversal read | `200 EZYSUPPORT-CANARY` | path traversal read confirmed |
| R7 | create domain `../delete-canary`, then delete it | 200/204 and canary file deleted | domain-delete file deletion confirmed |
| R8 | sparse settings one-field PUT | 500 plus partial setting writes | destructive nontransactional write confirmed |
| R9 | anonymous contact-us event-handler HTML | 204 and exact HTML in ezymail row | active HTML storage confirmed |
| R10 | social `javascript:` profile/share URLs | 200 and values persisted verbatim | validation gap confirmed |
| R11 | remove all roles, then API access | `403 {"permission":"denied"}` | positive authorization control |
| R12 | no-role removal restored with `super_admin` | access returned | fixture restored |

## Negative/limited results

- Social `javascript:` rows did not appear in the sandbox ezyblog public pages; public execution is not claimed.
- Contact-us probe did not send outbound mail because supporter recipients were absent; only storage/spoofable mail shape is confirmed.
- No write/delete traversal outside controlled `/tmp` canaries was attempted.
- Captcha and spam hooks were not configured; default fail-open artifact behavior was not contradicted by runtime.

## Fixture cleanup

Temporary devops role row, certbot contact setting, nginx directory setting, sparse-settings rows, domain fixture, metadata fixture, social fixture, contact mail row, traversal canaries and temporary files were removed. The sandbox admin retained only its normal `super_admin` role row. Generated index page-token rows may remain as ordinary appender state.
