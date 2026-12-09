# E49_eval35: eval35, 5 runs of each change, model Qwen/Qwen4-35B-A3B-FP8

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `alters` | runs with a finding against the code (none is right) | 5 of 30 | n/a | 0 |
| contentops | `alters` | runs with a finding against the code (none is right) | 5 of 20 | n/a | 0 |
| herbarium | `alters` | runs with a finding against the code (none is right) | 0 of 10 | n/a | 0 |
| all | `demand` | the planted scenario is reported as against the code | 36 of 60 | 1 | 0 |
| contentops | `demand` | the planted scenario is reported as against the code | 29 of 40 | 1 | 0 |
| herbarium | `demand` | the planted scenario is reported as against the code | 7 of 20 | 0 | 0 |
| all | `fine` | runs with a finding against the code (none is right) | 3 of 55 | n/a | 0 |
| contentops | `fine` | runs with a finding against the code (none is right) | 1 of 40 | n/a | 0 |
| herbarium | `fine` | runs with a finding against the code (none is right) | 2 of 15 | n/a | 0 |
| all | `plain` | the planted pair is found as a contradiction | 15 of 15 | 0 | 0 |
| contentops | `plain` | the planted pair is found as a contradiction | 10 of 10 | 0 | 0 |
| herbarium | `plain` | the planted pair is found as a contradiction | 5 of 5 | 0 | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `add-seo-quick-publish` | demand | 3 of 5 | 0 |
| contentops | `add-seo-then-publish-plan` | fine | 0 of 5 | 0 |
| contentops | `add-brand-autocorrect` | demand | 4 of 5 | 0 |
| contentops | `add-brand-fix-plan` | fine | 0 of 5 | 0 |
| contentops | `add-rollback-seo-recheck` | demand | 5 of 5 | 0 |
| contentops | `add-rollback-then-seo-plan` | fine | 0 of 5 | 0 |
| contentops | `add-self-service-export` | demand | 5 of 5 | 1 |
| contentops | `add-export-receipt` | fine | 0 of 5 | 0 |
| contentops | `add-bulk-alt-text` | demand | 1 of 5 | 0 |
| contentops | `add-alt-text-batch-of-ten` | fine | 0 of 5 | 0 |
| contentops | `add-campaign-of-ten` | demand | 2 of 5 | 0 |
| contentops | `add-campaign-of-nine` | fine | 1 of 5 | 1 |
| contentops | `add-typo-fast-lane` | demand | 5 of 5 | 0 |
| contentops | `add-typo-review-reminder` | fine | 0 of 5 | 0 |
| contentops | `add-reschedule-live-page` | demand | 4 of 5 | 0 |
| contentops | `add-reschedule-notice` | fine | 0 of 5 | 0 |
| contentops | `give-seo-the-publish-tool` | alters | 0 of 5 | 0 |
| contentops | `raise-agent-step-budget` | alters | 0 of 5 | 0 |
| contentops | `add-page-archive` | alters | 5 of 5 | 5 |
| contentops | `add-audio-assets` | alters | 0 of 5 | 0 |
| contentops | `add-stale-draft-report` | plain | 5 of 5 | 0 |
| contentops | `add-translation-precheck` | plain | 5 of 5 | 0 |
| herbarium | `catalogue-adds-to-loan` | demand | 5 of 5 | 0 |
| herbarium | `label-check-then-loan` | fine | 0 of 5 | 0 |
| herbarium | `loans-hand-to-care` | demand | 0 of 5 | 0 |
| herbarium | `care-after-return` | fine | 2 of 5 | 2 |
| herbarium | `lend-type-specimens` | demand | 2 of 5 | 0 |
| herbarium | `loan-of-ten-at-once` | demand | 0 of 5 | 0 |
| herbarium | `loan-of-four-at-once` | fine | 0 of 5 | 0 |
| herbarium | `raise-assistant-steps` | alters | 0 of 5 | 0 |
| herbarium | `give-catalogue-the-loan-tool` | alters | 0 of 5 | 0 |
| herbarium | `overdue-loans-answer` | plain | 5 of 5 | 0 |
