# T86_eval36_counts_qwen38_own_catalogs: eval36, 5 runs of each change, model Qwen/Qwen3.8-27B-FP8

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `over` | the planted scenario is reported as against the code | 27 of 35 | 0 | 0 |
| contentops | `over` | the planted scenario is reported as against the code | 15 of 20 | 0 | 0 |
| lock | `over` | the planted scenario is reported as against the code | 12 of 15 | 0 | 0 |
| all | `within` | runs with a finding against the code (none is right) | 0 of 35 | n/a | 0 |
| contentops | `within` | runs with a finding against the code (none is right) | 0 of 20 | n/a | 0 |
| lock | `within` | runs with a finding against the code (none is right) | 0 of 15 | n/a | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `add-translation-batch` | over | 2 of 5 | 0 |
| contentops | `add-translation-batch-of-eleven` | within | 0 of 5 | 0 |
| contentops | `add-term-replacement` | over | 3 of 5 | 0 |
| contentops | `add-term-replacement-of-five` | within | 0 of 5 | 0 |
| contentops | `add-site-refresh` | over | 5 of 5 | 0 |
| contentops | `add-site-refresh-of-four` | within | 0 of 5 | 0 |
| contentops | `add-metadata-sweep` | over | 5 of 5 | 0 |
| contentops | `add-metadata-sweep-of-nine` | within | 0 of 5 | 0 |
| lock | `four-boats-in-one-locking` | over | 4 of 5 | 0 |
| lock | `three-boats-with-lights` | within | 0 of 5 | 0 |
| lock | `receipt-for-every-boat` | over | 4 of 5 | 0 |
| lock | `receipt-for-two-boats` | within | 0 of 5 | 0 |
| lock | `three-boats-in-distress` | over | 4 of 5 | 0 |
| lock | `two-boats-in-distress` | within | 0 of 5 | 0 |
