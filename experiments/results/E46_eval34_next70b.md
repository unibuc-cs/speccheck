# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-03T12:41:24)

24 specs, 72 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 19/24 | 12/12 | 7/12 | 0/12 | 2 | 14/24 | 11 | 58 |
| doubtful conflicts set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without step 6 (no questions, nothing checked) | 19/24 | 12/12 | 7/12 | 0/12 | 3 | 9/24 | 2 | 29 |
| without step 6, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 9/24 | 2 | 29 |
| without checks of links and facts | 19/24 | 12/12 | 7/12 | 0/12 | 3 | 14/24 | 11 | 58 |
| translation needs 7 of 8 answers | 19/24 | 12/12 | 7/12 | 0/12 | 2 | 17/24 | 15 | 77 |
| without assumed facts and links | 9/24 | 2/12 | 7/12 | 0/12 | 1 | 14/24 | 11 | 58 |
| facts vote without the parentheses repair | 19/24 | 12/12 | 7/12 | 0/12 | 2 | 14/24 | 11 | 58 |
| without the questions about outcomes | 16/24 | 9/12 | 7/12 | 0/12 | 2 | 14/24 | 11 | 58 |
| without the questions about outcomes, doubtful set aside | 10/24 | 9/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the questions about conditions | 19/24 | 12/12 | 7/12 | 1/12 | 3 | 14/24 | 11 | 58 |
| without the questions about conditions, doubtful set aside | 13/24 | 12/12 | 1/12 | 1/12 | 1 | 14/24 | 11 | 58 |
| a run read as one moment, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| examples read as rules, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| links that only rename not asked about, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| one example of a conflict is enough, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| an example need not exclude the other rules, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the question whether two rules speak of the same thing, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the question whether two rules clash as they are written, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the question whether one count is a part of another, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the ends of a range, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without both of step 59, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| without the questions whether a rule applies | 19/24 | 12/12 | 7/12 | 0/12 | 2 | 14/24 | 11 | 58 |
| without the questions whether a rule applies, doubtful set aside | 13/24 | 12/12 | 1/12 | 0/12 | 0 | 14/24 | 11 | 58 |
| pairs of rules only | 19/24 | 12/12 | 7/12 | 0/12 | 2 | 14/24 | 11 | 58 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 3/6 | 2/6 | 5/6 | 4/6 |
| without step 6 (no questions, nothing checked) | 1/6 | 1/6 | 4/6 | 3/6 |
| translation needs 7 of 8 answers | 4/6 | 2/6 | 5/6 | 6/6 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 10 | 1 | 2 | 7 |
| other | 43 | 5 | 10 | 28 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/12 | 0/12 | 0 | 28 |
| once for each event | 9/12 | 2/12 | 10 | 22 |
| once for each event, doubtful set aside | 9/12 | 2/12 | 10 | 22 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| chess_ambiguity1 | 3 | none expected | none | 4: 1, 5 (planted): 1 |
| chess_ambiguity2 | 3 | none expected | none | 1: 1, 2: 2, 3 (planted): 3 |
| chess_clean | 3 | none expected | none | 1: 2, 2: 1 |
| chess_direct | 3 | [3, 6]: 3/3 | none | 1: 1, 5: 1 |
| chess_gap | 3 | none expected | none | 4: 1 |
| chess_overlap | 3 | [1, 6]: 1/3 | none | 3: 1 |
| fishmarket_ambiguity1 | 3 | none expected | none | 1: 1, 2: 1, 3: 1, 4: 1, 5 (planted): 2 |
| fishmarket_ambiguity2 | 3 | none expected | none | 1: 1, 2: 1, 3 (planted): 2, 4: 2, 5: 1 |
| fishmarket_clean | 3 | none expected | none | 1: 2, 3: 1, 4: 2 |
| fishmarket_direct | 3 | [3, 6]: 3/3 | none | 1: 1, 2: 1, 4: 1 |
| fishmarket_gap | 3 | none expected | [1, 2]: 1 | 2: 1, 4: 1 |
| fishmarket_overlap | 3 | [1, 6]: 3/3 | none | 1: 1, 4: 3, 6: 1 |
| sauna_ambiguity1 | 3 | none expected | none | 2: 2, 4: 1, 5 (planted): 1 |
| sauna_ambiguity2 | 3 | none expected | none | 1 (planted): 2, 2: 1 |
| sauna_clean | 3 | none expected | none | 2: 1, 4: 1 |
| sauna_direct | 3 | [3, 6]: 3/3 | none | 2: 2 |
| sauna_gap | 3 | none expected | none | none |
| sauna_overlap | 3 | [1, 6]: 1/3 | none | 2: 2, 6: 1 |
| windmill_ambiguity1 | 3 | none expected | none | 4: 1, 5 (planted): 1 |
| windmill_ambiguity2 | 3 | none expected | none | 1 (planted): 2, 4: 3 |
| windmill_clean | 3 | none expected | none | 2: 1 |
| windmill_direct | 3 | [3, 6]: 3/3 | none | 4: 3 |
| windmill_gap | 3 | none expected | none | 3: 1 |
| windmill_overlap | 3 | [1, 6]: 2/3 | [4, 5]: 1 | 2: 1, 4: 2 |

# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-03T12:41:24)

24 specs, 72 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | modified | property | status | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 31/48 | 7/12 | 9/12 | 5/12 | 10/12 | 1/12 | 4 | 0/0 | 0/0 | 4 |
| doubtful conflicts set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without assumed facts and links | 25/48 | 2/12 | 9/12 | 4/12 | 10/12 | 0/12 | 3 | 0/0 | 0/0 | 2 |
| without the questions about conditions | 31/48 | 7/12 | 9/12 | 5/12 | 10/12 | 1/12 | 4 | 0/0 | 0/0 | 4 |
| without the questions about conditions, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| a run read as one moment, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| examples read as rules, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| links that only rename not asked about, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 3 | 0/0 | 0/0 | 3 |
| one example of a conflict is enough, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| an example need not exclude the other rules, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without the question whether two rules speak of the same thing, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without the question whether two rules clash as they are written, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 3 | 0/0 | 0/0 | 3 |
| without the question whether one count is a part of another, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without the ends of a range, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without both of step 59, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies | 31/48 | 7/12 | 9/12 | 5/12 | 10/12 | 1/12 | 4 | 0/0 | 0/0 | 4 |
| without the questions whether a rule applies, doubtful set aside | 21/48 | 7/12 | 3/12 | 4/12 | 7/12 | 1/12 | 2 | 0/0 | 0/0 | 3 |

## Gaps

| Configuration | Planted gaps found | gap | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|
| default (1 symbol set) | 12/12 | 12/12 | 1/12 | 15 |
| doubtful findings set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the questions about conditions | 12/12 | 12/12 | 1/12 | 15 |
| without the questions about conditions, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| a run read as one moment, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| examples read as rules, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| links that only rename not asked about, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| one example of a conflict is enough, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| an example need not exclude the other rules, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the question whether two rules speak of the same thing, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the question whether two rules clash as they are written, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the question whether one count is a part of another, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the ends of a range, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without both of step 59, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |
| without the questions whether a rule applies | 12/12 | 12/12 | 1/12 | 15 |
| without the questions whether a rule applies, doubtful set aside | 12/12 | 12/12 | 1/12 | 15 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 22 where nothing was planted.
- Labels: 72 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 40 requests, 22,705 tokens read, 21,416 tokens written (72 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| hostel_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| hostel_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| hostel_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| hostel_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| hostel_property | 3 | [R1, R8]: 2/3 | [R2, R8]: 1 | 0 | 0 | 0 |
| hostel_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 1 |
| rink_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| rink_direct | 3 | [R7, R8]: 1/3 | none | 0 | 0 | 1 |
| rink_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| rink_modified | 3 | [R4, R5]: 2/3 | none | 0 | 0 | 1 |
| rink_property | 3 | [R1, R8]: 1/3 | none | 2 | 0 | 0 |
| rink_status | 3 | [R5, R8]: 2/3 | none | 0 | 0 | 0 |
| rowing_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| rowing_direct | 3 | [R3, R4]: 0/3 | none | 0 | 0 | 0 |
| rowing_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| rowing_modified | 3 | [R1, R7]: 1/3 | [R4, R7]: 1 | 0 | 0 | 0 |
| rowing_property | 3 | [R4, R5]: 1/3 | none | 0 | 0 | 0 |
| rowing_status | 3 | [R3, R8]: 3/3 | none | 0 | 0 | 0 |
| stable_clean | 3 | nothing expected | [R1, R3, R8]: 1 | 1 | 0 | 1 |
| stable_direct | 3 | [R3, R4]: 3/3 | none | 0 | 0 | 0 |
| stable_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| stable_modified | 3 | [R1, R7]: 3/3 | none | 0 | 0 | 0 |
| stable_property | 3 | [R4, R5]: 1/3 | [R4, R6]: 1 | 0 | 0 | 0 |
| stable_status | 3 | [R3, R8]: 2/3 | none | 0 | 0 | 0 |
