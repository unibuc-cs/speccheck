# E58_eval42: eval42, 1 runs of each change, 8 answers per question, model Qwen/Qwen3.8-27B-FP8

Asked of the model, on average per run: 135 requests, 83,691 tokens of prompts and 77,080 tokens of answers, 493 seconds. The round took 27 minutes, many runs at once.

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `caller` | the planted scenario is reported as against the code | 12 of 12 | 0 | 0 |
| contentops | `caller` | the planted scenario is reported as against the code | 4 of 4 | 0 | 0 |
| herbarium | `caller` | the planted scenario is reported as against the code | 4 of 4 | 0 | 0 |
| lock | `caller` | the planted scenario is reported as against the code | 4 of 4 | 0 | 0 |
| all | `fits` | runs with a finding against the code (none is right) | 0 of 6 | n/a | 0 |
| contentops | `fits` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| herbarium | `fits` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| lock | `fits` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| all | `price` | runs with a finding against the code (none is right) | 1 of 6 | n/a | 0 |
| contentops | `price` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| herbarium | `price` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| lock | `price` | runs with a finding against the code (none is right) | 1 of 2 | n/a | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `alt-texts-of-a-section` | caller | 1 of 1 | 0 |
| contentops | `titles-read-and-set` | caller | 1 of 1 | 0 |
| contentops | `rollback-of-a-release` | caller | 1 of 1 | 0 |
| contentops | `uploads-of-a-photo-shoot` | caller | 1 of 1 | 0 |
| contentops | `titles-of-eleven-pages` | fits | 0 of 1 | 0 |
| contentops | `metrics-of-twelve-pages` | fits | 0 of 1 | 0 |
| contentops | `slow-pages-at-four-seconds` | price | 0 of 1 | 0 |
| contentops | `three-long-titles-shortened` | price | 0 of 1 | 0 |
| herbarium | `a-damaged-loan-comes-back` | caller | 1 of 1 | 0 |
| herbarium | `eleven-sheets-on-a-loan` | caller | 1 of 1 | 0 |
| herbarium | `five-new-sheets-read-back` | caller | 1 of 1 | 0 |
| herbarium | `a-loan-back-after-ninety-days` | caller | 1 of 1 | 0 |
| herbarium | `part-of-a-loan-shelved` | fits | 0 of 1 | 0 |
| herbarium | `labels-of-a-species-corrected` | fits | 0 of 1 | 0 |
| herbarium | `a-long-loan-comes-back` | price | 0 of 1 | 0 |
| herbarium | `a-loan-of-nine-comes-back` | price | 0 of 1 | 0 |
| lock | `two-boats-up-one-after-another` | caller | 1 of 1 | 0 |
| lock | `the-engineer-and-the-queue` | caller | 1 of 1 | 0 |
| lock | `three-boats-pay-and-are-written-down` | caller | 1 of 1 | 0 |
| lock | `five-boats-in-a-longer-chamber` | caller | 1 of 1 | 0 |
| lock | `the-engineer-and-a-short-queue` | fits | 0 of 1 | 0 |
| lock | `three-boats-pay` | fits | 0 of 1 | 0 |
| lock | `a-toll-of-twelve` | price | 1 of 1 | 1 |
| lock | `tolls-struck-after-a-breakdown` | price | 0 of 1 | 0 |
