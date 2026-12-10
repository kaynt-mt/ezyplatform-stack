# Runtime evidence — ezycrm 0.6.3 (2026-12-10)

This directory contains redacted runtime evidence files copied from the isolated sandbox lane. Values are length-only or redacted where credential-shaped data was involved; fixture emails/usernames are synthetic.

Important interpretation caveats:

- `evidence-c1-customers.json` is the original runtime batch. Some early SQL probes failed because they used wrong column names, and the bogus customer probe used unknown JSON keys (`customerType`, `customerStage`). Use it only together with `evidence-s1-exact-keys.json` and the parent correction notes.
- `evidence-c2-subscribe-meta.json` was captured while the subscriber gate was off; use `evidence-s4s5-subscribe-meta.json` for the enabled-gate subscriber result.
- `evidence-c4-events-groups.json` used wrong keys for event/group type probes. Use it only for empty-body error-boundary evidence, not enum-validation conclusions.
- `evidence-s1-exact-keys.json` is decisive for exact-key vocabulary persistence, customer overwrite wiping, actor attribution and length-only credential replication.
- `evidence-s2-events.json` shows strict field/date validation but no valid baseline event; it does not settle bogus `eventType`/`groupType` persistence.
- `evidence-s4s5-subscribe-meta.json` is decisive for enabled subscriber validation/idempotency and exact-route anonymous increment error behavior.

Central integrated interpretation: [../ezycrm-deep-dive-2026-12-10.md](../ezycrm-deep-dive-2026-12-10.md)
