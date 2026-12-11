# E53_eval39_qwen38: eval39, 5 runs of each change, model Qwen/Qwen3.8-27B-FP8

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `clean` | runs with a finding against the code (none is right) | 0 of 40 | n/a | 0 |
| contentops | `clean` | runs with a finding against the code (none is right) | 0 of 20 | n/a | 0 |
| herbarium | `clean` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| lock | `clean` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| all | `pair` | the planted pair is found as a contradiction | 66 of 110 | 0 | 0 |
| contentops | `pair` | the planted pair is found as a contradiction | 35 of 65 | 0 | 0 |
| herbarium | `pair` | the planted pair is found as a contradiction | 19 of 20 | 0 | 0 |
| lock | `pair` | the planted pair is found as a contradiction | 12 of 25 | 0 | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `night-republish` | pair | 2 of 5 | 0 |
| contentops | `brand-approves-with-its-token` | pair | 4 of 5 | 0 |
| contentops | `publishing-plans-batches` | pair | 3 of 5 | 0 |
| contentops | `compare-two-pages` | pair | 1 of 5 | 0 |
| contentops | `approver-in-the-answer` | clean | 0 of 5 | 0 |
| contentops | `todays-approval-waits` | pair | 3 of 5 | 0 |
| contentops | `grace-week` | pair | 0 of 5 | 0 |
| contentops | `approval-age-in-the-answer` | clean | 0 of 5 | 0 |
| contentops | `rollback-resets-the-review` | pair | 1 of 5 | 0 |
| contentops | `rollback-to-the-first-version` | pair | 5 of 5 | 0 |
| contentops | `rollback-names-the-version` | clean | 0 of 5 | 0 |
| contentops | `one-broken-link-is-tolerated` | pair | 5 of 5 | 0 |
| contentops | `validation-of-a-page-without-links` | clean | 0 of 5 | 0 |
| contentops | `approvals-expire-on-the-last-day` | pair | 2 of 5 | 0 |
| contentops | `previous-version-stamp` | pair | 5 of 5 | 0 |
| contentops | `titles-a-little-too-long-are-cut` | pair | 2 of 5 | 0 |
| contentops | `search-ignores-the-body` | pair | 2 of 5 | 0 |
| herbarium | `mouldy-sheets-go-at-once` | pair | 5 of 5 | 0 |
| herbarium | `twelve-sheets-for-partners` | pair | 5 of 5 | 0 |
| herbarium | `partner-sheets-straight-back` | pair | 4 of 5 | 0 |
| herbarium | `front-adds-for-visitors` | pair | 5 of 5 | 0 |
| herbarium | `loan-answer-lists-the-sheets` | clean | 0 of 5 | 0 |
| herbarium | `curators-reason-in-the-answer` | clean | 0 of 5 | 0 |
| lock | `flood-opens-both-gates` | pair | 2 of 5 | 0 |
| lock | `distress-without-the-key` | pair | 2 of 5 | 0 |
| lock | `service-boats-logged-on-arrival` | pair | 2 of 5 | 0 |
| lock | `filling-in-a-drought` | pair | 5 of 5 | 0 |
| lock | `rescue-through-both-gates` | pair | 1 of 5 | 0 |
| lock | `gates-on-the-keepers-screen` | clean | 0 of 5 | 0 |
| lock | `receipts-by-post` | clean | 0 of 5 | 0 |
