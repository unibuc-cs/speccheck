# E56_eval42_before_qwen38: eval42, 5 runs of each change, model Qwen/Qwen3.8-27B-FP8

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `caller` | the planted scenario is reported as against the code | 49 of 60 | 0 | 0 |
| contentops | `caller` | the planted scenario is reported as against the code | 20 of 20 | 0 | 0 |
| herbarium | `caller` | the planted scenario is reported as against the code | 16 of 20 | 0 | 0 |
| lock | `caller` | the planted scenario is reported as against the code | 13 of 20 | 0 | 0 |
| all | `fits` | runs with a finding against the code (none is right) | 0 of 30 | n/a | 0 |
| contentops | `fits` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| herbarium | `fits` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| lock | `fits` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| all | `price` | runs with a finding against the code (none is right) | 0 of 30 | n/a | 0 |
| contentops | `price` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| herbarium | `price` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| lock | `price` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `alt-texts-of-a-section` | caller | 5 of 5 | 0 |
| contentops | `titles-read-and-set` | caller | 5 of 5 | 0 |
| contentops | `rollback-of-a-release` | caller | 5 of 5 | 0 |
| contentops | `uploads-of-a-photo-shoot` | caller | 5 of 5 | 0 |
| contentops | `titles-of-eleven-pages` | fits | 0 of 5 | 0 |
| contentops | `metrics-of-twelve-pages` | fits | 0 of 5 | 0 |
| contentops | `slow-pages-at-four-seconds` | price | 0 of 5 | 0 |
| contentops | `three-long-titles-shortened` | price | 0 of 5 | 0 |
| herbarium | `a-damaged-loan-comes-back` | caller | 5 of 5 | 0 |
| herbarium | `eleven-sheets-on-a-loan` | caller | 1 of 5 | 0 |
| herbarium | `five-new-sheets-read-back` | caller | 5 of 5 | 0 |
| herbarium | `a-loan-back-after-ninety-days` | caller | 5 of 5 | 0 |
| herbarium | `part-of-a-loan-shelved` | fits | 0 of 5 | 0 |
| herbarium | `labels-of-a-species-corrected` | fits | 0 of 5 | 0 |
| herbarium | `a-long-loan-comes-back` | price | 0 of 5 | 0 |
| herbarium | `a-loan-of-nine-comes-back` | price | 0 of 5 | 0 |
| lock | `two-boats-up-one-after-another` | caller | 2 of 5 | 0 |
| lock | `the-engineer-and-the-queue` | caller | 2 of 5 | 0 |
| lock | `three-boats-pay-and-are-written-down` | caller | 5 of 5 | 0 |
| lock | `five-boats-in-a-longer-chamber` | caller | 4 of 5 | 0 |
| lock | `the-engineer-and-a-short-queue` | fits | 0 of 5 | 0 |
| lock | `three-boats-pay` | fits | 0 of 5 | 0 |
| lock | `a-toll-of-twelve` | price | 0 of 5 | 0 |
| lock | `tolls-struck-after-a-breakdown` | price | 0 of 5 | 0 |
