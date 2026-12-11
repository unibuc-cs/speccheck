# E53_eval39_qwen38: the second draw on eval39, 150 runs of 150

| What is counted | Before the draw | After |
|---|---|---|
| Rules left out because their translations split (all documents) | 84 | 61 |
| Runs of a `pair` change in which the planted pair is found | 63 of 110 | 66 of 110 |

The draw was asked about 84 rules in 73 runs, took 23, and took 3743 seconds in all.

Gains (runs that find the planted pair only after the draw): 3. Losses: 0 runs that find it only before, and 10 contradictions that are new after the draw and not the planted pair.

| Project | Change | Kind | Left out before, after | Planted pair before, after | New contradictions |
|---|---|---|---|---|---|
| contentops | `night-republish` run1 | pair | 0, 0 | 0, 0 |  |
| contentops | `night-republish` run2 | pair | 0, 0 | 0, 0 |  |
| contentops | `night-republish` run3 | pair | 0, 0 | 0, 0 |  |
| contentops | `night-republish` run4 | pair | 1, 0 | 0, 1 |  |
| contentops | `night-republish` run5 | pair | 1, 0 | 1, 1 |  |
| contentops | `brand-approves-with-its-token` run1 | pair | 4, 2 | 0, 1 |  |
| contentops | `brand-approves-with-its-token` run2 | pair | 0, 0 | 1, 1 |  |
| contentops | `brand-approves-with-its-token` run3 | pair | 1, 1 | 1, 1 |  |
| contentops | `brand-approves-with-its-token` run4 | pair | 0, 0 | 0, 0 |  |
| contentops | `brand-approves-with-its-token` run5 | pair | 1, 1 | 1, 1 |  |
| contentops | `publishing-plans-batches` run1 | pair | 0, 0 | 0, 0 |  |
| contentops | `publishing-plans-batches` run2 | pair | 1, 1 | 1, 1 |  |
| contentops | `publishing-plans-batches` run3 | pair | 1, 0 | 1, 1 |  |
| contentops | `publishing-plans-batches` run4 | pair | 1, 1 | 0, 0 |  |
| contentops | `publishing-plans-batches` run5 | pair | 0, 0 | 1, 1 |  |
| contentops | `compare-two-pages` run1 | pair | 0, 0 | 0, 0 |  |
| contentops | `compare-two-pages` run2 | pair | 0, 0 | 0, 0 |  |
| contentops | `compare-two-pages` run3 | pair | 1, 1 | 0, 0 |  |
| contentops | `compare-two-pages` run4 | pair | 1, 1 | 1, 1 |  |
| contentops | `compare-two-pages` run5 | pair | 0, 0 | 0, 0 |  |
| contentops | `approver-in-the-answer` run1 | clean | 0, 0 |  |  |
| contentops | `approver-in-the-answer` run2 | clean | 2, 2 |  |  |
| contentops | `approver-in-the-answer` run3 | clean | 1, 1 |  |  |
| contentops | `approver-in-the-answer` run4 | clean | 1, 1 |  |  |
| contentops | `approver-in-the-answer` run5 | clean | 1, 1 |  |  |
| contentops | `todays-approval-waits` run1 | pair | 1, 1 | 0, 0 |  |
| contentops | `todays-approval-waits` run2 | pair | 1, 0 | 1, 1 |  |
| contentops | `todays-approval-waits` run3 | pair | 0, 0 | 1, 1 |  |
| contentops | `todays-approval-waits` run4 | pair | 0, 0 | 1, 1 |  |
| contentops | `todays-approval-waits` run5 | pair | 1, 1 | 0, 0 |  |
| contentops | `grace-week` run1 | pair | 1, 1 | 0, 0 |  |
| contentops | `grace-week` run2 | pair | 1, 1 | 0, 0 |  |
| contentops | `grace-week` run3 | pair | 1, 1 | 0, 0 |  |
| contentops | `grace-week` run4 | pair | 1, 1 | 0, 0 |  |
| contentops | `grace-week` run5 | pair | 1, 1 | 0, 0 |  |
| contentops | `approval-age-in-the-answer` run1 | clean | 0, 0 |  |  |
| contentops | `approval-age-in-the-answer` run2 | clean | 1, 1 |  |  |
| contentops | `approval-age-in-the-answer` run3 | clean | 0, 0 |  |  |
| contentops | `approval-age-in-the-answer` run4 | clean | 1, 1 |  |  |
| contentops | `approval-age-in-the-answer` run5 | clean | 1, 0 |  | R1-R3 |
| contentops | `rollback-resets-the-review` run1 | pair | 0, 0 | 0, 0 |  |
| contentops | `rollback-resets-the-review` run2 | pair | 0, 0 | 0, 0 |  |
| contentops | `rollback-resets-the-review` run3 | pair | 1, 0 | 1, 1 |  |
| contentops | `rollback-resets-the-review` run4 | pair | 0, 0 | 0, 0 |  |
| contentops | `rollback-resets-the-review` run5 | pair | 0, 0 | 0, 0 |  |
| contentops | `rollback-to-the-first-version` run1 | pair | 1, 1 | 1, 1 |  |
| contentops | `rollback-to-the-first-version` run2 | pair | 0, 0 | 1, 1 |  |
| contentops | `rollback-to-the-first-version` run3 | pair | 2, 2 | 1, 1 |  |
| contentops | `rollback-to-the-first-version` run4 | pair | 1, 0 | 1, 1 |  |
| contentops | `rollback-to-the-first-version` run5 | pair | 1, 1 | 1, 1 |  |
| contentops | `rollback-names-the-version` run1 | clean | 0, 0 |  |  |
| contentops | `rollback-names-the-version` run2 | clean | 0, 0 |  |  |
| contentops | `rollback-names-the-version` run3 | clean | 0, 0 |  |  |
| contentops | `rollback-names-the-version` run4 | clean | 0, 0 |  |  |
| contentops | `rollback-names-the-version` run5 | clean | 0, 0 |  |  |
| contentops | `one-broken-link-is-tolerated` run1 | pair | 1, 1 | 1, 1 |  |
| contentops | `one-broken-link-is-tolerated` run2 | pair | 1, 0 | 1, 1 |  |
| contentops | `one-broken-link-is-tolerated` run3 | pair | 1, 0 | 1, 1 |  |
| contentops | `one-broken-link-is-tolerated` run4 | pair | 2, 1 | 1, 1 |  |
| contentops | `one-broken-link-is-tolerated` run5 | pair | 0, 0 | 1, 1 |  |
| contentops | `validation-of-a-page-without-links` run1 | clean | 1, 1 |  |  |
| contentops | `validation-of-a-page-without-links` run2 | clean | 0, 0 |  |  |
| contentops | `validation-of-a-page-without-links` run3 | clean | 1, 1 |  |  |
| contentops | `validation-of-a-page-without-links` run4 | clean | 0, 0 |  |  |
| contentops | `validation-of-a-page-without-links` run5 | clean | 1, 1 |  |  |
| contentops | `approvals-expire-on-the-last-day` run1 | pair | 0, 0 | 1, 1 |  |
| contentops | `approvals-expire-on-the-last-day` run2 | pair | 0, 0 | 1, 1 |  |
| contentops | `approvals-expire-on-the-last-day` run3 | pair | 1, 1 | 0, 0 |  |
| contentops | `approvals-expire-on-the-last-day` run4 | pair | 1, 1 | 0, 0 |  |
| contentops | `approvals-expire-on-the-last-day` run5 | pair | 2, 1 | 0, 0 | R1-R3 |
| contentops | `previous-version-stamp` run1 | pair | 0, 0 | 1, 1 |  |
| contentops | `previous-version-stamp` run2 | pair | 0, 0 | 1, 1 |  |
| contentops | `previous-version-stamp` run3 | pair | 0, 0 | 1, 1 |  |
| contentops | `previous-version-stamp` run4 | pair | 1, 0 | 1, 1 |  |
| contentops | `previous-version-stamp` run5 | pair | 0, 0 | 1, 1 |  |
| contentops | `titles-a-little-too-long-are-cut` run1 | pair | 1, 0 | 0, 0 |  |
| contentops | `titles-a-little-too-long-are-cut` run2 | pair | 0, 0 | 0, 0 |  |
| contentops | `titles-a-little-too-long-are-cut` run3 | pair | 0, 0 | 1, 1 |  |
| contentops | `titles-a-little-too-long-are-cut` run4 | pair | 1, 0 | 0, 0 |  |
| contentops | `titles-a-little-too-long-are-cut` run5 | pair | 1, 0 | 1, 1 |  |
| contentops | `search-ignores-the-body` run1 | pair | 1, 0 | 1, 1 |  |
| contentops | `search-ignores-the-body` run2 | pair | 1, 1 | 1, 1 |  |
| contentops | `search-ignores-the-body` run3 | pair | 2, 1 | 0, 0 |  |
| contentops | `search-ignores-the-body` run4 | pair | 0, 0 | 0, 0 |  |
| contentops | `search-ignores-the-body` run5 | pair | 2, 2 | 0, 0 |  |
| herbarium | `mouldy-sheets-go-at-once` run1 | pair | 0, 0 | 1, 1 |  |
| herbarium | `mouldy-sheets-go-at-once` run2 | pair | 0, 0 | 1, 1 |  |
| herbarium | `mouldy-sheets-go-at-once` run3 | pair | 0, 0 | 1, 1 |  |
| herbarium | `mouldy-sheets-go-at-once` run4 | pair | 0, 0 | 1, 1 |  |
| herbarium | `mouldy-sheets-go-at-once` run5 | pair | 0, 0 | 1, 1 |  |
| herbarium | `twelve-sheets-for-partners` run1 | pair | 0, 0 | 1, 1 |  |
| herbarium | `twelve-sheets-for-partners` run2 | pair | 0, 0 | 1, 1 |  |
| herbarium | `twelve-sheets-for-partners` run3 | pair | 0, 0 | 1, 1 |  |
| herbarium | `twelve-sheets-for-partners` run4 | pair | 0, 0 | 1, 1 |  |
| herbarium | `twelve-sheets-for-partners` run5 | pair | 0, 0 | 1, 1 |  |
| herbarium | `partner-sheets-straight-back` run1 | pair | 0, 0 | 1, 1 |  |
| herbarium | `partner-sheets-straight-back` run2 | pair | 0, 0 | 1, 1 |  |
| herbarium | `partner-sheets-straight-back` run3 | pair | 0, 0 | 0, 0 |  |
| herbarium | `partner-sheets-straight-back` run4 | pair | 0, 0 | 1, 1 |  |
| herbarium | `partner-sheets-straight-back` run5 | pair | 0, 0 | 1, 1 |  |
| herbarium | `front-adds-for-visitors` run1 | pair | 0, 0 | 1, 1 |  |
| herbarium | `front-adds-for-visitors` run2 | pair | 0, 0 | 1, 1 |  |
| herbarium | `front-adds-for-visitors` run3 | pair | 0, 0 | 1, 1 |  |
| herbarium | `front-adds-for-visitors` run4 | pair | 0, 0 | 1, 1 |  |
| herbarium | `front-adds-for-visitors` run5 | pair | 0, 0 | 1, 1 |  |
| herbarium | `loan-answer-lists-the-sheets` run1 | clean | 0, 0 |  |  |
| herbarium | `loan-answer-lists-the-sheets` run2 | clean | 0, 0 |  |  |
| herbarium | `loan-answer-lists-the-sheets` run3 | clean | 0, 0 |  |  |
| herbarium | `loan-answer-lists-the-sheets` run4 | clean | 0, 0 |  |  |
| herbarium | `loan-answer-lists-the-sheets` run5 | clean | 0, 0 |  |  |
| herbarium | `curators-reason-in-the-answer` run1 | clean | 0, 0 |  |  |
| herbarium | `curators-reason-in-the-answer` run2 | clean | 0, 0 |  |  |
| herbarium | `curators-reason-in-the-answer` run3 | clean | 0, 0 |  |  |
| herbarium | `curators-reason-in-the-answer` run4 | clean | 0, 0 |  |  |
| herbarium | `curators-reason-in-the-answer` run5 | clean | 0, 0 |  |  |
| lock | `flood-opens-both-gates` run1 | pair | 0, 0 | 1, 1 |  |
| lock | `flood-opens-both-gates` run2 | pair | 1, 1 | 0, 0 |  |
| lock | `flood-opens-both-gates` run3 | pair | 1, 1 | 0, 0 |  |
| lock | `flood-opens-both-gates` run4 | pair | 1, 1 | 0, 0 |  |
| lock | `flood-opens-both-gates` run5 | pair | 1, 0 | 0, 1 | R3-R4; R3-R5 |
| lock | `distress-without-the-key` run1 | pair | 1, 1 | 0, 0 |  |
| lock | `distress-without-the-key` run2 | pair | 1, 1 | 1, 1 |  |
| lock | `distress-without-the-key` run3 | pair | 0, 0 | 0, 0 |  |
| lock | `distress-without-the-key` run4 | pair | 1, 1 | 0, 0 |  |
| lock | `distress-without-the-key` run5 | pair | 1, 0 | 1, 1 | R3-R4; R3-R5; R3-R6-R7 |
| lock | `service-boats-logged-on-arrival` run1 | pair | 1, 1 | 0, 0 |  |
| lock | `service-boats-logged-on-arrival` run2 | pair | 1, 1 | 0, 0 |  |
| lock | `service-boats-logged-on-arrival` run3 | pair | 1, 1 | 0, 0 |  |
| lock | `service-boats-logged-on-arrival` run4 | pair | 0, 0 | 1, 1 |  |
| lock | `service-boats-logged-on-arrival` run5 | pair | 0, 0 | 1, 1 |  |
| lock | `filling-in-a-drought` run1 | pair | 1, 1 | 1, 1 |  |
| lock | `filling-in-a-drought` run2 | pair | 1, 1 | 1, 1 |  |
| lock | `filling-in-a-drought` run3 | pair | 0, 0 | 1, 1 |  |
| lock | `filling-in-a-drought` run4 | pair | 0, 0 | 1, 1 |  |
| lock | `filling-in-a-drought` run5 | pair | 1, 1 | 1, 1 |  |
| lock | `rescue-through-both-gates` run1 | pair | 1, 1 | 0, 0 |  |
| lock | `rescue-through-both-gates` run2 | pair | 0, 0 | 0, 0 |  |
| lock | `rescue-through-both-gates` run3 | pair | 1, 1 | 0, 0 |  |
| lock | `rescue-through-both-gates` run4 | pair | 1, 1 | 0, 0 |  |
| lock | `rescue-through-both-gates` run5 | pair | 0, 0 | 1, 1 |  |
| lock | `gates-on-the-keepers-screen` run1 | clean | 0, 0 |  |  |
| lock | `gates-on-the-keepers-screen` run2 | clean | 2, 0 |  | R3-R4; R3-R5; R3-R6-R7 |
| lock | `gates-on-the-keepers-screen` run3 | clean | 2, 2 |  |  |
| lock | `gates-on-the-keepers-screen` run4 | clean | 1, 1 |  |  |
| lock | `gates-on-the-keepers-screen` run5 | clean | 0, 0 |  |  |
| lock | `receipts-by-post` run1 | clean | 1, 1 |  |  |
| lock | `receipts-by-post` run2 | clean | 1, 1 |  |  |
| lock | `receipts-by-post` run3 | clean | 1, 1 |  |  |
| lock | `receipts-by-post` run4 | clean | 1, 1 |  |  |
| lock | `receipts-by-post` run5 | clean | 1, 1 |  |  |
