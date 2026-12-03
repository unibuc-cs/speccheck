# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-03T12:13:26)

24 specs, 72 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| doubtful conflicts set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without step 6 (no questions, nothing checked) | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 6/24 | 11 | 60 |
| without step 6, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 6/24 | 11 | 60 |
| without checks of links and facts | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| translation needs 7 of 8 answers | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 14/24 | 19 | 107 |
| without assumed facts and links | 7/24 | 2/12 | 5/12 | 0/12 | 2 | 12/24 | 15 | 81 |
| facts vote without the parentheses repair | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| without the questions about outcomes | 15/24 | 9/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| without the questions about outcomes, doubtful set aside | 11/24 | 9/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without the questions about conditions | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| without the questions about conditions, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| a run read as one moment, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| examples read as rules, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| links that only rename not asked about, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| one example of a conflict is enough, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| an example need not exclude the other rules, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without the question whether two rules speak of the same thing, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without the question whether two rules clash as they are written, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 2 | 12/24 | 15 | 81 |
| without the question whether one count is a part of another, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without the ends of a range, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without both of step 59, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| without the questions whether a rule applies | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |
| without the questions whether a rule applies, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 1 | 12/24 | 15 | 81 |
| pairs of rules only | 18/24 | 12/12 | 6/12 | 0/12 | 5 | 12/24 | 15 | 81 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 2/6 | 2/6 | 4/6 | 4/6 |
| without step 6 (no questions, nothing checked) | 0/6 | 0/6 | 4/6 | 2/6 |
| translation needs 7 of 8 answers | 3/6 | 3/6 | 4/6 | 4/6 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 8 | 1 | 2 | 5 |
| other | 35 | 4 | 8 | 23 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/12 | 0/12 | 0 | 24 |
| once for each event | 9/12 | 1/12 | 9 | 21 |
| once for each event, doubtful set aside | 8/12 | 1/12 | 9 | 21 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| chess_ambiguity1 | 3 | none expected | none | 1: 1, 4: 2 |
| chess_ambiguity2 | 3 | none expected | none | 3 (planted): 2 |
| chess_clean | 3 | none expected | none | 1: 2, 4: 1 |
| chess_direct | 3 | [3, 6]: 3/3 | none | 2: 1, 3: 1 |
| chess_gap | 3 | none expected | none | 1: 1, 3: 1, 4: 1 |
| chess_overlap | 3 | [1, 6]: 2/3 | none | 3: 1 |
| fishmarket_ambiguity1 | 3 | none expected | none | 2: 2, 4: 3, 5 (planted): 2 |
| fishmarket_ambiguity2 | 3 | none expected | [2, 3]: 1 | 1: 1, 2: 1, 3 (planted): 2, 4: 2, 5: 3 |
| fishmarket_clean | 3 | none expected | none | 1: 1, 2: 1, 4: 1, 5: 1 |
| fishmarket_direct | 3 | [3, 6]: 3/3 | none | 4: 1 |
| fishmarket_gap | 3 | none expected | [1, 2]: 1 | 1: 1 |
| fishmarket_overlap | 3 | [1, 6]: 3/3 | [3, 6]: 1 | 1: 1, 2: 2, 3: 1, 4: 2, 5: 1 |
| sauna_ambiguity1 | 3 | none expected | none | 4: 1, 5 (planted): 2 |
| sauna_ambiguity2 | 3 | none expected | none | 1 (planted): 2, 2: 2 |
| sauna_clean | 3 | none expected | none | 2: 2, 4: 1 |
| sauna_direct | 3 | [3, 6]: 3/3 | none | 2: 2, 6: 1 |
| sauna_gap | 3 | none expected | none | none |
| sauna_overlap | 3 | [1, 6]: 1/3 | none | 1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1 |
| windmill_ambiguity1 | 3 | none expected | none | 4: 2 |
| windmill_ambiguity2 | 3 | none expected | none | 1 (planted): 2, 4: 1 |
| windmill_clean | 3 | none expected | none | 1: 1, 2: 1, 3: 1, 4: 2 |
| windmill_direct | 3 | [3, 6]: 3/3 | none | 2: 1, 4: 3 |
| windmill_gap | 3 | none expected | [3, 4]: 1 | 1: 2, 2: 1, 3: 1 |
| windmill_overlap | 3 | [1, 6]: 0/3 | [1, 2]: 1 | 1: 1, 2: 2, 3: 3, 4: 2, 6: 2 |

# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-03T12:13:26)

24 specs, 72 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | modified | property | status | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 15/48 | 3/12 | 4/12 | 5/12 | 3/12 | 0/12 | 2 | 0/0 | 0/0 | 11 |
| doubtful conflicts set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without assumed facts and links | 12/48 | 0/12 | 4/12 | 5/12 | 3/12 | 0/12 | 2 | 0/0 | 0/0 | 1 |
| without the questions about conditions | 15/48 | 3/12 | 4/12 | 5/12 | 3/12 | 0/12 | 2 | 0/0 | 0/0 | 11 |
| without the questions about conditions, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| a run read as one moment, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| examples read as rules, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| links that only rename not asked about, doubtful set aside | 8/48 | 2/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| one example of a conflict is enough, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| an example need not exclude the other rules, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without the question whether two rules speak of the same thing, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without the question whether two rules clash as they are written, doubtful set aside | 10/48 | 3/12 | 0/12 | 4/12 | 3/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without the question whether one count is a part of another, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without the ends of a range, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without both of step 59, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |
| without the questions whether a rule applies | 15/48 | 3/12 | 4/12 | 5/12 | 3/12 | 0/12 | 2 | 0/0 | 0/0 | 11 |
| without the questions whether a rule applies, doubtful set aside | 9/48 | 3/12 | 0/12 | 4/12 | 2/12 | 0/12 | 2 | 0/0 | 0/0 | 8 |

## Gaps

| Configuration | Planted gaps found | gap | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|
| default (1 symbol set) | 6/12 | 6/12 | 4/12 | 12 |
| doubtful findings set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the questions about conditions | 6/12 | 6/12 | 4/12 | 12 |
| without the questions about conditions, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| a run read as one moment, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| examples read as rules, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| links that only rename not asked about, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| one example of a conflict is enough, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| an example need not exclude the other rules, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the question whether two rules speak of the same thing, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the question whether two rules clash as they are written, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the question whether one count is a part of another, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the ends of a range, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without both of step 59, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |
| without the questions whether a rule applies | 6/12 | 6/12 | 4/12 | 12 |
| without the questions whether a rule applies, doubtful set aside | 6/12 | 6/12 | 3/12 | 11 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 34 where nothing was planted.
- Labels: 72 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 37 requests, 19,597 tokens read, 19,543 tokens written (72 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| hostel_clean | 3 | nothing expected | none | 2 | 0 | 0 |
| hostel_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| hostel_gap | 3 | gap R5: 2/3 | none | 2 | 0 | 0 |
| hostel_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| hostel_property | 3 | [R1, R8]: 3/3 | none | 0 | 0 | 0 |
| hostel_status | 3 | [R5, R8]: 2/3 | none | 0 | 0 | 0 |
| rink_clean | 3 | nothing expected | none | 1 | 0 | 0 |
| rink_direct | 3 | [R7, R8]: 0/3 | none | 0 | 0 | 0 |
| rink_gap | 3 | gap R5: 2/3 | none | 2 | 0 | 0 |
| rink_modified | 3 | [R4, R5]: 1/3 | none | 0 | 0 | 1 |
| rink_property | 3 | [R1, R8]: 2/3 | none | 2 | 0 | 0 |
| rink_status | 3 | [R5, R8]: 0/3 | none | 0 | 0 | 0 |
| rowing_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| rowing_direct | 3 | [R3, R4]: 0/3 | none | 0 | 0 | 0 |
| rowing_gap | 3 | gap R8: 0/3 | none | 0 | 0 | 0 |
| rowing_modified | 3 | [R1, R7]: 0/3 | none | 0 | 0 | 0 |
| rowing_property | 3 | [R4, R5]: 0/3 | [R1, R4]: 1 | 0 | 0 | 4 |
| rowing_status | 3 | [R3, R8]: 0/3 | none | 0 | 0 | 3 |
| stable_clean | 3 | nothing expected | none | 1 | 0 | 0 |
| stable_direct | 3 | [R3, R4]: 0/3 | none | 0 | 0 | 1 |
| stable_gap | 3 | gap R8: 2/3 | none | 2 | 0 | 0 |
| stable_modified | 3 | [R1, R7]: 0/3 | none | 0 | 0 | 0 |
| stable_property | 3 | [R4, R5]: 0/3 | none | 0 | 0 | 0 |
| stable_status | 3 | [R3, R8]: 1/3 | [R1, R8]: 1 | 0 | 0 | 2 |
