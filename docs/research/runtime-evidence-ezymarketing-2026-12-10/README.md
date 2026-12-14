# ezymarketing 0.3.8 runtime evidence — redacted index

Date: 2026-12-10. Source: isolated sandbox runtime lane on core 1.6.3. These files are evidence inputs, not standalone publishable truth; the integrated verdicts are in [../ezymarketing-deep-dive-2026-12-10.md](../ezymarketing-deep-dive-2026-12-10.md).

- `evidence-m0-install.json` — plugin-owned table inventory and initial settings/auth checks. It does not disprove the artifact's cross-plugin `ALTER TABLE` migration statements.
- `evidence-m1-conversions.json` — conversion ingestion exact payloads/statuses. Event keys and user ids are visible; password hashes, activation keys, emails and phone values are not present.
- `evidence-m2-campaigns-shorturl.json` — campaign bogus-vocabulary persistence and initial wrong-column SQL correction trail.
- `evidence-m3-shorturl.json` — early short-url probes. The `name` key was wrong; use `evidence-m6-workflow.json` for exact-key redirect evidence.
- `evidence-m4-executor.json` — executor start/stop/restart statuses. `TIMEOUT` means no response within the lane's 8-second client timeout, not proof of a universal deadlock mechanism.
- `evidence-m5-segments.json` — dynamic participant-segment JPQL probes. Only lengths/counts are captured for credential-shaped fields; raw hashes/keys are not included.
- `evidence-m6-workflow.json` — workflow/step validation and exact-key short-url redirect probes. The `javascript:alert(1)` value is a benign canonical scheme probe; no browser execution was tested or claimed.
- `lanec-correction-delta.json` — the runtime lane's structured correction matrix after parent spot-checking.

Do not treat lane fixture users, timestamps, localhost URLs or random short URIs as product defaults.
