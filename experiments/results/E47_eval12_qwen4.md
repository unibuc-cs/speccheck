# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen4-35B-A3B-FP8, 2026-12-09T13:09:20)

36 specs, 108 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 21/36 | 24 | 142 |
| doubtful conflicts set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without step 6 (no questions, nothing checked) | 28/36 | 12/18 | 16/18 | 2/18 | 12 | 3/36 | 1 | 4 |
| without step 6, doubtful set aside | 24/36 | 12/18 | 12/18 | 0/18 | 2 | 3/36 | 1 | 4 |
| without checks of links and facts | 28/36 | 12/18 | 16/18 | 2/18 | 12 | 21/36 | 24 | 142 |
| translation needs 7 of 8 answers | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 22/36 | 47 | 251 |
| without assumed facts and links | 6/36 | 0/18 | 6/18 | 0/18 | 0 | 21/36 | 24 | 142 |
| facts vote without the parentheses repair | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 21/36 | 24 | 142 |
| without the questions about outcomes | 23/36 | 7/18 | 16/18 | 1/18 | 9 | 21/36 | 24 | 142 |
| without the questions about outcomes, doubtful set aside | 19/36 | 7/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without the questions about conditions | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 21/36 | 24 | 142 |
| without the questions about conditions, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| a run read as one moment, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| examples read as rules, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| links that only rename not asked about, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| one example of a conflict is enough, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| an example need not exclude the other rules, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without the question whether two rules speak of the same thing, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without the question whether two rules clash as they are written, doubtful set aside | 28/36 | 13/18 | 15/18 | 1/18 | 9 | 21/36 | 24 | 142 |
| without the question whether one count is a part of another, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without the ends of a range, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without both of step 59, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| without the questions whether a rule applies | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 21/36 | 24 | 142 |
| without the questions whether a rule applies, doubtful set aside | 25/36 | 13/18 | 12/18 | 0/18 | 3 | 21/36 | 24 | 142 |
| pairs of rules only | 29/36 | 13/18 | 16/18 | 2/18 | 13 | 21/36 | 24 | 142 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 9/9 | 0/9 | 6/9 | 6/9 |
| without step 6 (no questions, nothing checked) | 1/9 | 0/9 | 1/9 | 1/9 |
| translation needs 7 of 8 answers | 9/9 | 1/9 | 6/9 | 6/9 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 21 | 2 | 6 | 13 |
| other | 140 | 8 | 51 | 81 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/18 | 0/18 | 0 | 48 |
| once for each event | 18/18 | 0/18 | 18 | 36 |
| once for each event, doubtful set aside | 18/18 | 0/18 | 18 | 36 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| aquarium_ambiguity1 | 3 | none expected | none | 3: 1, 4: 1 |
| aquarium_ambiguity2 | 3 | none expected | none | 1 (planted): 2 |
| aquarium_clean | 3 | none expected | none | none |
| aquarium_direct | 3 | [3, 6]: 3/3 | none | 1: 1, 4: 2 |
| aquarium_gap | 3 | none expected | none | none |
| aquarium_overlap | 3 | [1, 6]: 3/3 | none | none |
| beds_ambiguity1 | 3 | none expected | none | 1: 1, 4: 1 |
| beds_ambiguity2 | 3 | none expected | none | 1 (planted): 3, 4: 1 |
| beds_clean | 3 | none expected | none | 1: 2, 3: 1 |
| beds_direct | 3 | [3, 6]: 3/3 | none | 1: 1 |
| beds_gap | 3 | none expected | none | 3: 1 |
| beds_overlap | 3 | [1, 6]: 3/3 | none | 1: 1, 4: 1 |
| cloakroom_ambiguity1 | 3 | none expected | none | 1: 1, 2: 2, 3: 3, 4: 3 |
| cloakroom_ambiguity2 | 3 | none expected | [3, 5]: 3 | 2: 3, 3 (planted): 3, 4: 2 |
| cloakroom_clean | 3 | none expected | [3, 5]: 1 | 2: 2, 3: 1, 4: 2 |
| cloakroom_direct | 3 | [3, 6]: 0/3 | [3, 5]: 1 | 2: 1, 3: 1, 4: 3, 6: 3 |
| cloakroom_gap | 3 | none expected | [1, 2]: 1 | 1: 3, 3: 3, 4: 1 |
| cloakroom_overlap | 3 | [3, 6]: 2/3 | [3, 5]: 2, [5, 6]: 1 | 1: 3, 3: 2, 4: 2 |
| payroll_ambiguity1 | 3 | none expected | none | 2: 1, 4: 1, 5 (planted): 3 |
| payroll_ambiguity2 | 3 | none expected | none | 1 (planted): 3, 4: 1 |
| payroll_clean | 3 | none expected | none | 1: 1, 4: 3, 5: 1 |
| payroll_direct | 3 | [3, 6]: 3/3 | none | 1: 1, 2: 1, 4: 2, 5: 2 |
| payroll_gap | 3 | none expected | none | 1: 1, 3: 3, 4: 2 |
| payroll_overlap | 3 | [1, 6]: 2/3 | none | 4: 2, 5: 1 |
| timesheets_ambiguity1 | 3 | none expected | none | 2: 1, 3: 1, 4: 3, 5 (planted): 3 |
| timesheets_ambiguity2 | 3 | none expected | [2, 3]: 1 | 1: 1, 5: 3, 6: 2 |
| timesheets_clean | 3 | none expected | [2, 3]: 1 | 1: 1, 3: 1, 4: 3, 5: 2 |
| timesheets_direct | 3 | [3, 6]: 1/3 | [3, 4]: 1, [3, 8]: 1 | 1: 1, 2: 1, 4: 1, 5: 1, 7: 1 |
| timesheets_gap | 3 | none expected | none | 1: 2, 3: 2 |
| timesheets_overlap | 3 | [1, 6]: 3/3 | none | 1: 1, 2: 1, 4: 3, 5: 2 |
| turbine_ambiguity1 | 3 | none expected | none | 1: 1, 2: 2, 4: 2, 5 (planted): 3 |
| turbine_ambiguity2 | 3 | none expected | none | 1 (planted): 1, 2: 3, 4: 2 |
| turbine_clean | 3 | none expected | none | 2: 2, 4: 2 |
| turbine_direct | 3 | [3, 6]: 3/3 | none | 2: 2, 4: 3 |
| turbine_gap | 3 | none expected | none | 1: 2, 3: 2 |
| turbine_overlap | 3 | [1, 6]: 3/3 | none | 1: 1, 2: 3, 4: 2 |
