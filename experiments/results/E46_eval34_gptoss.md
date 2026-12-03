# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model openai/gpt-oss-120b, 2026-12-03T13:54:53)

24 specs, 72 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| doubtful conflicts set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without step 6 (no questions, nothing checked) | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 4/24 | 5 | 17 |
| without step 6, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 4/24 | 5 | 17 |
| without checks of links and facts | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| translation needs 7 of 8 answers | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 8/24 | 3 | 13 |
| without assumed facts and links | 1/24 | 0/12 | 1/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| facts vote without the parentheses repair | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| without the questions about outcomes | 17/24 | 9/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| without the questions about outcomes, doubtful set aside | 11/24 | 9/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the questions about conditions | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| without the questions about conditions, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| a run read as one moment, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| examples read as rules, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| links that only rename not asked about, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| one example of a conflict is enough, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| an example need not exclude the other rules, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the question whether two rules speak of the same thing, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the question whether two rules clash as they are written, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the question whether one count is a part of another, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the ends of a range, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without both of step 59, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| without the questions whether a rule applies | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |
| without the questions whether a rule applies, doubtful set aside | 14/24 | 12/12 | 2/12 | 0/12 | 0 | 5/24 | 2 | 10 |
| pairs of rules only | 20/24 | 12/12 | 8/12 | 0/12 | 1 | 5/24 | 2 | 10 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 1/6 | 0/6 | 3/6 | 1/6 |
| without step 6 (no questions, nothing checked) | 1/6 | 0/6 | 3/6 | 0/6 |
| translation needs 7 of 8 answers | 1/6 | 0/6 | 3/6 | 4/6 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 5 | 0 | 1 | 4 |
| other | 8 | 0 | 0 | 8 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/12 | 0/12 | 0 | 34 |
| once for each event | 12/12 | 3/12 | 12 | 24 |
| once for each event, doubtful set aside | 12/12 | 0/12 | 9 | 21 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| chess_ambiguity1 | 3 | none expected | none | 4: 2, 5 (planted): 1 |
| chess_ambiguity2 | 3 | none expected | none | 4: 1 |
| chess_clean | 3 | none expected | none | 4: 1 |
| chess_direct | 3 | [3, 6]: 3/3 | none | 4: 1 |
| chess_gap | 3 | none expected | none | 3: 1 |
| chess_overlap | 3 | [1, 6]: 3/3 | none | none |
| fishmarket_ambiguity1 | 3 | none expected | none | none |
| fishmarket_ambiguity2 | 3 | none expected | none | 3 (planted): 3 |
| fishmarket_clean | 3 | none expected | none | 5: 1 |
| fishmarket_direct | 3 | [3, 6]: 3/3 | none | 5: 1 |
| fishmarket_gap | 3 | none expected | none | none |
| fishmarket_overlap | 3 | [1, 6]: 3/3 | [2, 3]: 1 | none |
| sauna_ambiguity1 | 3 | none expected | none | none |
| sauna_ambiguity2 | 3 | none expected | none | none |
| sauna_clean | 3 | none expected | none | none |
| sauna_direct | 3 | [3, 6]: 3/3 | none | 5: 1 |
| sauna_gap | 3 | none expected | none | none |
| sauna_overlap | 3 | [1, 6]: 0/3 | none | none |
| windmill_ambiguity1 | 3 | none expected | none | none |
| windmill_ambiguity2 | 3 | none expected | none | 1 (planted): 1 |
| windmill_clean | 3 | none expected | none | none |
| windmill_direct | 3 | [3, 6]: 3/3 | none | none |
| windmill_gap | 3 | none expected | none | 3: 1 |
| windmill_overlap | 3 | [1, 6]: 2/3 | none | none |

# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model openai/gpt-oss-120b, 2026-12-03T13:54:53)

24 specs, 72 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | modified | property | status | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 45/48 | 12/12 | 10/12 | 12/12 | 11/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 23/48 | 0/12 | 5/12 | 8/12 | 10/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 45/48 | 12/12 | 10/12 | 12/12 | 11/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 45/48 | 12/12 | 10/12 | 12/12 | 11/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 24/48 | 12/12 | 2/12 | 6/12 | 4/12 | 0/12 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found | gap | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|
| default (1 symbol set) | 12/12 | 12/12 | 0/12 | 14 |
| doubtful findings set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the questions about conditions | 12/12 | 12/12 | 0/12 | 14 |
| without the questions about conditions, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| a run read as one moment, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| examples read as rules, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| links that only rename not asked about, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| one example of a conflict is enough, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| an example need not exclude the other rules, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the question whether two rules speak of the same thing, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the question whether two rules clash as they are written, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the question whether one count is a part of another, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the ends of a range, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without both of step 59, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |
| without the questions whether a rule applies | 12/12 | 12/12 | 0/12 | 14 |
| without the questions whether a rule applies, doubtful set aside | 12/12 | 12/12 | 0/12 | 12 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 72 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 60 requests, 33,986 tokens read, 84,595 tokens written (72 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| hostel_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| hostel_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| hostel_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| hostel_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| hostel_property | 3 | [R1, R8]: 3/3 | none | 1 | 0 | 0 |
| hostel_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 0 |
| rink_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| rink_direct | 3 | [R7, R8]: 3/3 | none | 0 | 0 | 0 |
| rink_gap | 3 | gap R5: 3/3 | none | 3 | 0 | 0 |
| rink_modified | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| rink_property | 3 | [R1, R8]: 3/3 | none | 1 | 0 | 0 |
| rink_status | 3 | [R5, R8]: 3/3 | none | 0 | 0 | 0 |
| rowing_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| rowing_direct | 3 | [R3, R4]: 3/3 | none | 0 | 0 | 0 |
| rowing_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| rowing_modified | 3 | [R1, R7]: 1/3 | none | 0 | 0 | 0 |
| rowing_property | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| rowing_status | 3 | [R3, R8]: 2/3 | none | 0 | 0 | 0 |
| stable_clean | 3 | nothing expected | none | 0 | 0 | 0 |
| stable_direct | 3 | [R3, R4]: 3/3 | none | 0 | 0 | 0 |
| stable_gap | 3 | gap R8: 3/3 | none | 3 | 0 | 0 |
| stable_modified | 3 | [R1, R7]: 3/3 | none | 0 | 0 | 0 |
| stable_property | 3 | [R4, R5]: 3/3 | none | 0 | 0 | 0 |
| stable_status | 3 | [R3, R8]: 3/3 | none | 0 | 0 | 0 |
