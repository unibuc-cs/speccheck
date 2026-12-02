# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-02T23:37:27)

36 specs, 100 runs scored, 8 failed.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | modified | property | status | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 17/67 | 8/17 | 3/15 | 3/18 | 3/17 | 0/17 | 3 | 0/0 | 0/0 | 12 |
| doubtful conflicts set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without assumed facts and links | 13/67 | 4/17 | 3/15 | 3/18 | 3/17 | 0/17 | 1 | 0/0 | 0/0 | 2 |
| without the questions about conditions | 17/67 | 8/17 | 3/15 | 3/18 | 3/17 | 0/17 | 3 | 0/0 | 0/0 | 12 |
| without the questions about conditions, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| a run read as one moment, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| examples read as rules, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| links that only rename not asked about, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| one example of a conflict is enough, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| an example need not exclude the other rules, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without the question whether two rules speak of the same thing, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without the question whether two rules clash as they are written, doubtful set aside | 9/67 | 8/17 | 0/15 | 1/18 | 0/17 | 0/17 | 2 | 0/0 | 0/0 | 12 |
| without the question whether one count is a part of another, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without the ends of a range, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without both of step 59, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |
| without the questions whether a rule applies | 17/67 | 8/17 | 3/15 | 3/18 | 3/17 | 0/17 | 3 | 0/0 | 0/0 | 12 |
| without the questions whether a rule applies, doubtful set aside | 7/67 | 6/17 | 0/15 | 1/18 | 0/17 | 0/17 | 1 | 0/0 | 0/0 | 12 |

## Gaps

| Configuration | Planted gaps found | gap | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|
| default (1 symbol set) | 7/16 | 7/16 | 5/17 | 21 |
| doubtful findings set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the questions about conditions | 7/16 | 7/16 | 5/17 | 21 |
| without the questions about conditions, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| a run read as one moment, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| examples read as rules, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| links that only rename not asked about, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| one example of a conflict is enough, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| an example need not exclude the other rules, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the question whether two rules speak of the same thing, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the question whether two rules clash as they are written, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the question whether one count is a part of another, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the ends of a range, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without both of step 59, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |
| without the questions whether a rule applies | 7/16 | 7/16 | 5/17 | 21 |
| without the questions whether a rule applies, doubtful set aside | 7/16 | 7/16 | 4/17 | 20 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 51 where nothing was planted.
- Labels: 100 of 108 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 32 requests, 17,372 tokens read, 16,583 tokens written (100 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| airfield_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| airfield_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| airfield_gap | 3 | gap R5: 1/3 | none | 1 | 0 | 0 |
| airfield_modified | 3 | [R4, R5]: 0/3 | none | 0 | 0 | 0 |
| airfield_property | 3 | [R1, R8]: 0/3 | none | 0 | 0 | 0 |
| airfield_status | 3 | [R5, R8]: 0/3 | none | 0 | 0 | 0 |
| bakery_clean | 3 | nothing expected | none | 1 | 0 | 0 |
| bakery_direct | 3 | [R7, R8]: 0/3 | none | 3 | 0 | 0 |
| bakery_gap | 3 | gap R5: 1/3 | none | 1 | 0 | 0 |
| bakery_modified | 3 | [R4, R5]: 0/3 | none | 0 | 0 | 1 |
| bakery_property | 3 | [R1, R8]: 0/3 | none | 0 | 0 | 0 |
| bakery_status | 3 | [R5, R8]: 0/3 | none | 0 | 0 | 0 |
| bowling_clean | 3 | nothing expected | none | 1 | 0 | 0 |
| bowling_direct | 3 | [R7, R8]: 1/3 | none | 0 | 0 | 0 |
| bowling_gap | 3 | gap R5: 2/3 | none | 2 | 0 | 0 |
| bowling_modified | 3 | [R4, R5]: 2/3 | none | 0 | 0 | 0 |
| bowling_property | 3 | [R1, R8]: 0/3 | none | 0 | 0 | 0 |
| bowling_status | 3 | [R5, R8]: 0/3 | [R5, R6]: 1 | 3 | 0 | 0 |
| escaperoom_clean | 3 | nothing expected | none | 1 | 0 | 4 |
| escaperoom_direct | 3 | [R3, R4]: 0/3 | none | 0 | 0 | 1 |
| escaperoom_gap | 3 | gap R8: 0/3 | none | 0 | 0 | 0 |
| escaperoom_modified | 3 | [R1, R7]: 0/3 | [R6, R7]: 1 | 0 | 0 | 2 |
| escaperoom_property | 3 | [R4, R5]: 0/3 | none | 0 | 0 | 2 |
| escaperoom_status | 3 | [R3, R8]: 0/3 | [R2, R8]: 1 | 0 | 0 | 0 |
| observatory_clean | 3 | nothing expected | none | 2 | 0 | 0 |
| observatory_direct | 2 | [R7, R8]: 2/2 | none | 0 | 0 | 0 |
| observatory_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| observatory_modified | 3 | [R4, R5]: 1/3 | none | 0 | 0 | 0 |
| observatory_property | 3 | [R1, R8]: 3/3 | none | 2 | 0 | 0 |
| observatory_status | 3 | [R5, R8]: 3/3 | none | 1 | 0 | 0 |
| tailor_clean | 2 | nothing expected | none | 0 | 0 | 0 |
| tailor_direct | 3 | [R3, R4]: 2/3 | none | 0 | 0 | 0 |
| tailor_gap | 1 | gap R8: 0/1 | none | 0 | 0 | 0 |
| tailor_modified | 0 | nothing expected | none | 0 | 0 | 0 |
| tailor_property | 3 | [R4, R5]: 0/3 | none | 0 | 0 | 0 |
| tailor_status | 2 | [R3, R8]: 0/2 | none | 0 | 0 | 2 |
