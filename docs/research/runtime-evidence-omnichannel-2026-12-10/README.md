# Runtime evidence — omnichannel 0.0.4 (2026-12-10)

This directory contains redacted runtime evidence files copied from the isolated sandbox lane. Secret values were not recorded; settings evidence is length-only. No real Facebook, GA4 or TikTok provider call was made or attempted.

Important interpretation caveats:

- `evidence-o0-install.json` has incomplete `-1` entries for early settings probes; use it only for the zero-own-tables fact, not for auth or validation conclusions.
- `evidence-o1b-statuses-from-logs.txt` is reconstructed from post-handle log lines after the probe script was killed by the restart no-response. Exact payloads/statuses are useful, but the GA4 non-empty probe used wrong JSON keys (`measurementId/apiSecret`) rather than exact artifact keys (`ga4MeasurementId/ga4ApiSecret`). Do not use it as proof of junk-value acceptance.
- `evidence-o2-scheduler-timeout.json` proves endpoint no-response/timeout behavior and later control responses. It does not prove a crash or identify the exact blocking mechanism.
- The lane disclosed a fixture SQL bcrypt reset for the sandbox admin because the bootstrap password was unavailable. That fixture action is not product behavior.
- Token invalidation after restart is an operational lane observation, not yet a verified product rule.

Central integrated interpretation: [../omnichannel-deep-dive-2026-12-10.md](../omnichannel-deep-dive-2026-12-10.md)
