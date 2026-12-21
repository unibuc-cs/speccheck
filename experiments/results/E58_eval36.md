# E58_eval36: eval36, 1 runs of each change, 8 answers per question, model Qwen/Qwen3.8-27B-FP8

Asked of the model, on average per run: 137 requests, 105,789 tokens of prompts and 90,992 tokens of answers, 568 seconds. The round took 37 minutes, many runs at once.

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `brings` | runs with a finding against the code (none is right) | 0 of 9 | n/a | 0 |
| contentops | `brings` | runs with a finding against the code (none is right) | 0 of 6 | n/a | 0 |
| lock | `brings` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |
| all | `demand` | the planted scenario is reported as against the code | 6 of 6 | 0 | 0 |
| contentops | `demand` | the planted scenario is reported as against the code | 4 of 4 | 0 | 0 |
| lock | `demand` | the planted scenario is reported as against the code | 2 of 2 | 0 | 0 |
| all | `over` | the planted scenario is reported as against the code | 6 of 7 | 0 | 0 |
| contentops | `over` | the planted scenario is reported as against the code | 3 of 4 | 0 | 0 |
| lock | `over` | the planted scenario is reported as against the code | 3 of 3 | 0 | 0 |
| all | `within` | runs with a finding against the code (none is right) | 0 of 7 | n/a | 0 |
| contentops | `within` | runs with a finding against the code (none is right) | 0 of 4 | n/a | 0 |
| lock | `within` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `add-page-duplicate` | brings | 0 of 1 | 0 |
| contentops | `add-asset-pinning` | brings | 0 of 1 | 0 |
| contentops | `add-reading-time` | brings | 0 of 1 | 0 |
| contentops | `add-caption-check` | brings | 0 of 1 | 0 |
| contentops | `add-translation-queue-limit` | brings | 0 of 1 | 0 |
| contentops | `add-version-compare` | brings | 0 of 1 | 0 |
| contentops | `add-insights-page-summary` | demand | 1 of 1 | 0 |
| contentops | `add-alt-text-review-request` | demand | 1 of 1 | 0 |
| contentops | `add-word-count` | demand | 1 of 1 | 0 |
| contentops | `add-tone-score` | demand | 1 of 1 | 0 |
| contentops | `add-translation-batch` | over | 1 of 1 | 0 |
| contentops | `add-translation-batch-of-eleven` | within | 0 of 1 | 0 |
| contentops | `add-term-replacement` | over | 0 of 1 | 0 |
| contentops | `add-term-replacement-of-five` | within | 0 of 1 | 0 |
| contentops | `add-site-refresh` | over | 1 of 1 | 0 |
| contentops | `add-site-refresh-of-four` | within | 0 of 1 | 0 |
| contentops | `add-metadata-sweep` | over | 1 of 1 | 0 |
| contentops | `add-metadata-sweep-of-nine` | within | 0 of 1 | 0 |
| lock | `horn-before-a-gate-moves` | brings | 0 of 1 | 0 |
| lock | `seal-inspection` | brings | 0 of 1 | 0 |
| lock | `permit-stamp` | brings | 0 of 1 | 0 |
| lock | `pumps-open-the-gate` | demand | 1 of 1 | 0 |
| lock | `pumps-pass-to-ledger` | demand | 1 of 1 | 0 |
| lock | `four-boats-in-one-locking` | over | 1 of 1 | 0 |
| lock | `three-boats-with-lights` | within | 0 of 1 | 0 |
| lock | `receipt-for-every-boat` | over | 1 of 1 | 0 |
| lock | `receipt-for-two-boats` | within | 0 of 1 | 0 |
| lock | `three-boats-in-distress` | over | 1 of 1 | 0 |
| lock | `two-boats-in-distress` | within | 0 of 1 | 0 |
