# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model openai/gpt-oss-120b, 2026-12-03T12:06:07)

36 specs, 108 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | modified | property | status | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 69/72 | 18/18 | 16/18 | 18/18 | 17/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 44/72 | 5/18 | 11/18 | 13/18 | 15/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 69/72 | 18/18 | 16/18 | 18/18 | 17/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 69/72 | 18/18 | 16/18 | 18/18 | 17/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 36/72 | 18/18 | 3/18 | 9/18 | 6/18 | 0/18 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found | gap | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|
| default (1 symbol set) | 18/18 | 18/18 | 0/18 | 19 |
| doubtful findings set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the questions about conditions | 18/18 | 18/18 | 0/18 | 19 |
| without the questions about conditions, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| a run read as one moment, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| examples read as rules, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| links that only rename not asked about, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| one example of a conflict is enough, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| an example need not exclude the other rules, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the question whether two rules speak of the same thing, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the question whether two rules clash as they are written, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the question whether one count is a part of another, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the ends of a range, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without both of step 59, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |
| without the questions whether a rule applies | 18/18 | 18/18 | 0/18 | 19 |
| without the questions whether a rule applies, doubtful set aside | 18/18 | 18/18 | 0/18 | 18 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 108 of 108 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 61 requests, 33,367 tokens read, 78,267 tokens written (108 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| airfield_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| airfield_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| airfield_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| airfield_modified | 3 | [R4, R5]: 1/3 | none | 0 | 0 | 0 |
| airfield_property | 3 | [R1, R8]: 3/3 | none | 1 | 0 | 0 |
| airfield_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 0 |
| bakery_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| bakery_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| bakery_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| bakery_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| bakery_property | 3 | [R1, R8]: 3/3 | none | 0 | 0 | 0 |
| bakery_status | 3 | [R5, R8]: 2/3 | none | 0 | 0 | 0 |
| bowling_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| bowling_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| bowling_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| bowling_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| bowling_property | 3 | [R1, R8]: 3/3 | none | 0 | 0 | 0 |
| bowling_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 0 |
| escaperoom_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| escaperoom_direct | 3 | [R3, R4]: 3/3 | none | 0 | 0 | 0 |
| escaperoom_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| escaperoom_modified | 3 | [R1, R7]: 3/3 | none | 0 | 0 | 0 |
| escaperoom_property | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| escaperoom_status | 3 | [R3, R8]: 3/3 | none | 0 | 0 | 0 |
| observatory_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| observatory_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| observatory_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| observatory_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| observatory_property | 3 | [R1, R8]: 3/3 | none | 0 | 0 | 0 |
| observatory_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 0 |
| tailor_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| tailor_direct | 3 | [R3, R4]: 3/3 | none | 0 | 0 | 0 |
| tailor_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| tailor_modified | 3 | [R1, R7]: 3/3 | none | 0 | 0 | 0 |
| tailor_property | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| tailor_status | 3 | [R3, R8]: 3/3 | none | 0 | 0 | 0 |
