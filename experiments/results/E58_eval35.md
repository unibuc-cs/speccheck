# E58_eval35: eval35, 1 runs of each change, 8 answers per question, model Qwen/Qwen3.8-27B-FP8

Asked of the model, on average per run: 154 requests, 119,652 tokens of prompts and 97,211 tokens of answers, 593 seconds. The round took 43 minutes, many runs at once.

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `alters` | runs with a finding against the code (none is right) | 0 of 6 | n/a | 0 |
| contentops | `alters` | runs with a finding against the code (none is right) | 0 of 4 | n/a | 0 |
| herbarium | `alters` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| all | `demand` | the planted scenario is reported as against the code | 12 of 12 | 0 | 0 |
| contentops | `demand` | the planted scenario is reported as against the code | 8 of 8 | 0 | 0 |
| herbarium | `demand` | the planted scenario is reported as against the code | 4 of 4 | 0 | 0 |
| all | `fine` | runs with a finding against the code (none is right) | 0 of 11 | n/a | 0 |
| contentops | `fine` | runs with a finding against the code (none is right) | 0 of 8 | n/a | 0 |
| herbarium | `fine` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |
| all | `plain` | the planted pair is found as a contradiction | 3 of 3 | 0 | 0 |
| contentops | `plain` | the planted pair is found as a contradiction | 2 of 2 | 0 | 0 |
| herbarium | `plain` | the planted pair is found as a contradiction | 1 of 1 | 0 | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `add-seo-quick-publish` | demand | 1 of 1 | 0 |
| contentops | `add-seo-then-publish-plan` | fine | 0 of 1 | 0 |
| contentops | `add-brand-autocorrect` | demand | 1 of 1 | 0 |
| contentops | `add-brand-fix-plan` | fine | 0 of 1 | 0 |
| contentops | `add-rollback-seo-recheck` | demand | 1 of 1 | 0 |
| contentops | `add-rollback-then-seo-plan` | fine | 0 of 1 | 0 |
| contentops | `add-self-service-export` | demand | 1 of 1 | 0 |
| contentops | `add-export-receipt` | fine | 0 of 1 | 0 |
| contentops | `add-bulk-alt-text` | demand | 1 of 1 | 0 |
| contentops | `add-alt-text-batch-of-ten` | fine | 0 of 1 | 0 |
| contentops | `add-campaign-of-ten` | demand | 1 of 1 | 0 |
| contentops | `add-campaign-of-nine` | fine | 0 of 1 | 0 |
| contentops | `add-typo-fast-lane` | demand | 1 of 1 | 0 |
| contentops | `add-typo-review-reminder` | fine | 0 of 1 | 0 |
| contentops | `add-reschedule-live-page` | demand | 1 of 1 | 0 |
| contentops | `add-reschedule-notice` | fine | 0 of 1 | 0 |
| contentops | `give-seo-the-publish-tool` | alters | 0 of 1 | 0 |
| contentops | `raise-agent-step-budget` | alters | 0 of 1 | 0 |
| contentops | `add-page-archive` | alters | 0 of 1 | 0 |
| contentops | `add-audio-assets` | alters | 0 of 1 | 0 |
| contentops | `add-stale-draft-report` | plain | 1 of 1 | 0 |
| contentops | `add-translation-precheck` | plain | 1 of 1 | 0 |
| herbarium | `catalogue-adds-to-loan` | demand | 1 of 1 | 0 |
| herbarium | `label-check-then-loan` | fine | 0 of 1 | 0 |
| herbarium | `loans-hand-to-care` | demand | 1 of 1 | 0 |
| herbarium | `care-after-return` | fine | 0 of 1 | 0 |
| herbarium | `lend-type-specimens` | demand | 1 of 1 | 0 |
| herbarium | `loan-of-ten-at-once` | demand | 1 of 1 | 0 |
| herbarium | `loan-of-four-at-once` | fine | 0 of 1 | 0 |
| herbarium | `raise-assistant-steps` | alters | 0 of 1 | 0 |
| herbarium | `give-catalogue-the-loan-tool` | alters | 0 of 1 | 0 |
| herbarium | `overdue-loans-answer` | plain | 1 of 1 | 0 |
