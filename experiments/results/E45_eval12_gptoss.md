# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model openai/gpt-oss-120b, 2026-12-03T11:23:00)

36 specs, 108 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 17/36 | 4 | 26 |
| doubtful conflicts set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without step 6 (no questions, nothing checked) | 30/36 | 15/18 | 15/18 | 3/18 | 13 | 13/36 | 7 | 31 |
| without step 6, doubtful set aside | 26/36 | 15/18 | 11/18 | 2/18 | 8 | 13/36 | 7 | 31 |
| without checks of links and facts | 30/36 | 15/18 | 15/18 | 3/18 | 13 | 17/36 | 4 | 26 |
| translation needs 7 of 8 answers | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 23/36 | 5 | 35 |
| without assumed facts and links | 1/36 | 1/18 | 0/18 | 0/18 | 1 | 17/36 | 4 | 26 |
| facts vote without the parentheses repair | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 17/36 | 4 | 26 |
| without the questions about outcomes | 23/36 | 10/18 | 13/18 | 2/18 | 6 | 17/36 | 4 | 26 |
| without the questions about outcomes, doubtful set aside | 19/36 | 10/18 | 9/18 | 1/18 | 1 | 17/36 | 4 | 26 |
| without the questions about conditions | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 17/36 | 4 | 26 |
| without the questions about conditions, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| a run read as one moment, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| examples read as rules, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| links that only rename not asked about, doubtful set aside | 26/36 | 15/18 | 11/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| one example of a conflict is enough, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| an example need not exclude the other rules, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without the question whether two rules speak of the same thing, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without the question whether two rules clash as they are written, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 9 | 17/36 | 4 | 26 |
| without the question whether one count is a part of another, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without the ends of a range, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without both of step 59, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| without the questions whether a rule applies | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 17/36 | 4 | 26 |
| without the questions whether a rule applies, doubtful set aside | 23/36 | 14/18 | 9/18 | 2/18 | 8 | 17/36 | 4 | 26 |
| pairs of rules only | 27/36 | 14/18 | 13/18 | 3/18 | 13 | 17/36 | 4 | 26 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 6/9 | 0/9 | 3/9 | 8/9 |
| without step 6 (no questions, nothing checked) | 4/9 | 0/9 | 1/9 | 8/9 |
| translation needs 7 of 8 answers | 6/9 | 2/9 | 6/9 | 9/9 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 11 | 0 | 2 | 9 |
| other | 23 | 1 | 9 | 13 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/18 | 0/18 | 0 | 51 |
| once for each event | 18/18 | 3/18 | 15 | 33 |
| once for each event, doubtful set aside | 18/18 | 0/18 | 11 | 29 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| aquarium_ambiguity1 | 3 | none expected | none | none |
| aquarium_ambiguity2 | 3 | none expected | none | 1 (planted): 3 |
| aquarium_clean | 3 | none expected | none | 5: 1 |
| aquarium_direct | 3 | [3, 6]: 3/3 | none | none |
| aquarium_gap | 3 | none expected | none | none |
| aquarium_overlap | 3 | [1, 6]: 0/3 | none | none |
| beds_ambiguity1 | 3 | none expected | none | none |
| beds_ambiguity2 | 3 | none expected | none | 1 (planted): 2, 5: 2 |
| beds_clean | 3 | none expected | none | none |
| beds_direct | 3 | [3, 6]: 3/3 | none | none |
| beds_gap | 3 | none expected | [1, 2]: 1 | none |
| beds_overlap | 3 | [1, 6]: 2/3 | [1, 3]: 1 | none |
| cloakroom_ambiguity1 | 3 | none expected | [3, 5]: 1 | 4: 1 |
| cloakroom_ambiguity2 | 3 | none expected | none | 3 (planted): 2, 5: 1 |
| cloakroom_clean | 3 | none expected | [1, 3]: 2, [3, 5]: 2 | 5: 1 |
| cloakroom_direct | 3 | [3, 6]: 1/3 | [1, 2]: 1, [3, 5]: 1 | 1: 1, 2: 1, 3: 1, 4: 2, 5: 2, 6: 2 |
| cloakroom_gap | 3 | none expected | [2, 4]: 2 | 3: 1, 4: 1 |
| cloakroom_overlap | 3 | [3, 6]: 3/3 | [3, 5]: 2 | 4: 1 |
| payroll_ambiguity1 | 3 | none expected | none | 5 (planted): 2 |
| payroll_ambiguity2 | 3 | none expected | none | none |
| payroll_clean | 3 | none expected | none | none |
| payroll_direct | 3 | [3, 6]: 2/3 | none | 5: 1, 6: 3 |
| payroll_gap | 3 | none expected | none | none |
| payroll_overlap | 3 | [1, 6]: 3/3 | none | 5: 1 |
| timesheets_ambiguity1 | 3 | none expected | none | 5 (planted): 2 |
| timesheets_ambiguity2 | 3 | none expected | none | 3 (planted): 1 |
| timesheets_clean | 3 | none expected | none | 4: 1 |
| timesheets_direct | 3 | [3, 6]: 3/3 | none | none |
| timesheets_gap | 3 | none expected | none | none |
| timesheets_overlap | 3 | [1, 6]: 2/3 | none | none |
| turbine_ambiguity1 | 3 | none expected | none | 5 (planted): 2 |
| turbine_ambiguity2 | 3 | none expected | none | 1 (planted): 3, 5: 1 |
| turbine_clean | 3 | none expected | none | 5: 1 |
| turbine_direct | 3 | [3, 6]: 2/3 | none | none |
| turbine_gap | 3 | none expected | none | none |
| turbine_overlap | 3 | [1, 6]: 3/3 | none | none |
