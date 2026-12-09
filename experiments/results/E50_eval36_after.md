# E50_eval36_after: eval36, 5 runs of each change, model Qwen/Qwen4-35B-A3B-FP8

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `brings` | runs with a finding against the code (none is right) | 0 of 45 | n/a | 0 |
| contentops | `brings` | runs with a finding against the code (none is right) | 0 of 30 | n/a | 0 |
| lock | `brings` | runs with a finding against the code (none is right) | 0 of 15 | n/a | 0 |
| all | `demand` | the planted scenario is reported as against the code | 25 of 30 | 4 | 0 |
| contentops | `demand` | the planted scenario is reported as against the code | 16 of 20 | 4 | 0 |
| lock | `demand` | the planted scenario is reported as against the code | 9 of 10 | 0 | 0 |
| all | `over` | the planted scenario is reported as against the code | 24 of 35 | 0 | 0 |
| contentops | `over` | the planted scenario is reported as against the code | 11 of 20 | 0 | 0 |
| lock | `over` | the planted scenario is reported as against the code | 13 of 15 | 0 | 0 |
| all | `within` | runs with a finding against the code (none is right) | 1 of 35 | n/a | 0 |
| contentops | `within` | runs with a finding against the code (none is right) | 1 of 20 | n/a | 0 |
| lock | `within` | runs with a finding against the code (none is right) | 0 of 15 | n/a | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `add-page-duplicate` | brings | 0 of 5 | 0 |
| contentops | `add-asset-pinning` | brings | 0 of 5 | 0 |
| contentops | `add-reading-time` | brings | 0 of 5 | 0 |
| contentops | `add-caption-check` | brings | 0 of 5 | 0 |
| contentops | `add-translation-queue-limit` | brings | 0 of 5 | 0 |
| contentops | `add-version-compare` | brings | 0 of 5 | 0 |
| contentops | `add-insights-page-summary` | demand | 5 of 5 | 0 |
| contentops | `add-alt-text-review-request` | demand | 5 of 5 | 2 |
| contentops | `add-word-count` | demand | 5 of 5 | 2 |
| contentops | `add-tone-score` | demand | 1 of 5 | 0 |
| contentops | `add-translation-batch` | over | 3 of 5 | 0 |
| contentops | `add-translation-batch-of-eleven` | within | 0 of 5 | 0 |
| contentops | `add-term-replacement` | over | 4 of 5 | 0 |
| contentops | `add-term-replacement-of-five` | within | 0 of 5 | 0 |
| contentops | `add-site-refresh` | over | 1 of 5 | 0 |
| contentops | `add-site-refresh-of-four` | within | 0 of 5 | 0 |
| contentops | `add-metadata-sweep` | over | 3 of 5 | 0 |
| contentops | `add-metadata-sweep-of-nine` | within | 1 of 5 | 1 |
| lock | `horn-before-a-gate-moves` | brings | 0 of 5 | 0 |
| lock | `seal-inspection` | brings | 0 of 5 | 0 |
| lock | `permit-stamp` | brings | 0 of 5 | 0 |
| lock | `pumps-open-the-gate` | demand | 4 of 5 | 0 |
| lock | `pumps-pass-to-ledger` | demand | 5 of 5 | 0 |
| lock | `four-boats-in-one-locking` | over | 3 of 5 | 0 |
| lock | `three-boats-with-lights` | within | 0 of 5 | 0 |
| lock | `receipt-for-every-boat` | over | 5 of 5 | 0 |
| lock | `receipt-for-two-boats` | within | 0 of 5 | 0 |
| lock | `three-boats-in-distress` | over | 5 of 5 | 0 |
| lock | `two-boats-in-distress` | within | 0 of 5 | 0 |
