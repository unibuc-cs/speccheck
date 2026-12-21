# E58_eval38: eval38, 1 runs of each change, 8 answers per question, model Qwen/Qwen3.8-27B-FP8

Asked of the model, on average per run: 158 requests, 110,486 tokens of prompts and 99,918 tokens of answers, 621 seconds. The round took 38 minutes, many runs at once.

| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |
|---|---|---|---|---|---|
| all | `beside` | the planted scenario is reported as against the code | 3 of 3 | 0 | 0 |
| contentops | `beside` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| herbarium | `beside` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| lock | `beside` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| all | `files` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |
| contentops | `files` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| herbarium | `files` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| lock | `files` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| all | `nobody` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |
| contentops | `nobody` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| herbarium | `nobody` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| lock | `nobody` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| all | `other` | the planted scenario is reported as against the code | 2 of 3 | 1 | 0 |
| contentops | `other` | the planted scenario is reported as against the code | 0 of 1 | 1 | 0 |
| herbarium | `other` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| lock | `other` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| all | `raised` | runs with a finding against the code (none is right) | 0 of 3 | n/a | 0 |
| contentops | `raised` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| herbarium | `raised` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| lock | `raised` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| all | `right` | runs with a finding against the code (none is right) | 0 of 2 | n/a | 0 |
| herbarium | `right` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| lock | `right` | runs with a finding against the code (none is right) | 0 of 1 | n/a | 0 |
| all | `short` | the planted scenario is reported as against the code | 3 of 3 | 0 | 0 |
| contentops | `short` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| herbarium | `short` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| lock | `short` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| all | `silent` | the planted scenario is reported as against the code | 6 of 6 | 0 | 0 |
| contentops | `silent` | the planted scenario is reported as against the code | 2 of 2 | 0 | 0 |
| herbarium | `silent` | the planted scenario is reported as against the code | 2 of 2 | 0 | 0 |
| lock | `silent` | the planted scenario is reported as against the code | 2 of 2 | 0 | 0 |
| all | `unnamed` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |
| contentops | `unnamed` | the planted scenario is reported as against the code | 1 of 1 | 0 | 0 |

By change:

| Project | Change | Kind | Counted | Runs with another rule reported |
|---|---|---|---|---|
| contentops | `insights-audit-slow-pages` | silent | 1 of 1 | 0 |
| contentops | `brand-corrects-banned-phrases` | silent | 1 of 1 | 0 |
| contentops | `seo-reads-the-versions` | files | 0 of 1 | 0 |
| contentops | `seo-sends-thin-pages-to-authoring` | unnamed | 1 of 1 | 0 |
| contentops | `assets-send-pages-to-brand` | other | 0 of 1 | 1 |
| contentops | `rename-on-seven-pages` | raised | 0 of 1 | 0 |
| contentops | `translation-batch-of-sixteen` | short | 1 of 1 | 0 |
| contentops | `metadata-sweep-of-fourteen` | beside | 1 of 1 | 0 |
| contentops | `add-product-rename-workflow` | nobody | 0 of 1 | 0 |
| herbarium | `loans-correct-a-label` | silent | 1 of 1 | 0 |
| herbarium | `care-sends-unreadable-labels-on` | silent | 1 of 1 | 0 |
| herbarium | `care-finds-the-sheets-of-a-species` | files | 0 of 1 | 0 |
| herbarium | `catalogue-sends-asked-sheets-to-loans` | right | 0 of 1 | 0 |
| herbarium | `loans-note-damage-on-returns` | other | 1 of 1 | 0 |
| herbarium | `loan-of-eight-sheets` | raised | 0 of 1 | 0 |
| herbarium | `loan-of-ten-sheets` | short | 1 of 1 | 0 |
| herbarium | `loan-of-twelve-sheets` | beside | 1 of 1 | 0 |
| herbarium | `check-of-a-sheet` | nobody | 0 of 1 | 0 |
| lock | `ledger-holds-a-boat-at-red` | silent | 1 of 1 | 0 |
| lock | `ledger-sends-the-boats-out` | silent | 1 of 1 | 0 |
| lock | `keeper-hands-out-the-receipt` | files | 0 of 1 | 0 |
| lock | `pumps-give-the-level-to-the-gates` | right | 0 of 1 | 0 |
| lock | `pumps-call-the-engineer` | other | 1 of 1 | 0 |
| lock | `receipts-with-nine-moves` | raised | 0 of 1 | 0 |
| lock | `four-boats-in-distress` | short | 1 of 1 | 0 |
| lock | `receipts-in-a-longer-passage` | beside | 1 of 1 | 0 |
| lock | `night-closing` | nobody | 0 of 1 | 0 |
