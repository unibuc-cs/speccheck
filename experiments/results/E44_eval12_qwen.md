# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-03T00:07:36)

36 specs, 108 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |
| doubtful conflicts set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without step 6 (no questions, nothing checked) | 31/36 | 13/18 | 18/18 | 1/18 | 12 | 13/36 | 0 | 5 |
| without step 6, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 13/36 | 0 | 5 |
| without checks of links and facts | 31/36 | 13/18 | 18/18 | 1/18 | 12 | 20/36 | 1 | 16 |
| translation needs 7 of 8 answers | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 26/36 | 8 | 46 |
| without assumed facts and links | 3/36 | 0/18 | 3/18 | 0/18 | 0 | 20/36 | 1 | 16 |
| facts vote without the parentheses repair | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |
| without the questions about outcomes | 27/36 | 10/18 | 17/18 | 0/18 | 0 | 20/36 | 1 | 16 |
| without the questions about outcomes, doubtful set aside | 27/36 | 10/18 | 17/18 | 0/18 | 0 | 20/36 | 1 | 16 |
| without the questions about conditions | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |
| without the questions about conditions, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| a run read as one moment, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| examples read as rules, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| links that only rename not asked about, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| one example of a conflict is enough, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| an example need not exclude the other rules, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without the question whether two rules speak of the same thing, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without the question whether two rules clash as they are written, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |
| without the question whether one count is a part of another, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without the ends of a range, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without both of step 59, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| without the questions whether a rule applies | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |
| without the questions whether a rule applies, doubtful set aside | 31/36 | 13/18 | 18/18 | 1/18 | 10 | 20/36 | 1 | 16 |
| pairs of rules only | 31/36 | 13/18 | 18/18 | 1/18 | 11 | 20/36 | 1 | 16 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 5/9 | 2/9 | 4/9 | 9/9 |
| without step 6 (no questions, nothing checked) | 0/9 | 1/9 | 3/9 | 9/9 |
| translation needs 7 of 8 answers | 8/9 | 4/9 | 5/9 | 9/9 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 19 | 1 | 3 | 15 |
| other | 14 | 1 | 8 | 5 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/18 | 0/18 | 0 | 54 |
| once for each event | 18/18 | 0/18 | 20 | 38 |
| once for each event, doubtful set aside | 18/18 | 0/18 | 20 | 38 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| aquarium_ambiguity1 | 3 | none expected | none | 5 (planted): 1 |
| aquarium_ambiguity2 | 3 | none expected | none | 1 (planted): 3 |
| aquarium_clean | 3 | none expected | none | none |
| aquarium_direct | 3 | [3, 6]: 3/3 | none | none |
| aquarium_gap | 3 | none expected | none | none |
| aquarium_overlap | 3 | [1, 6]: 3/3 | none | 4: 1 |
| beds_ambiguity1 | 3 | none expected | none | none |
| beds_ambiguity2 | 3 | none expected | none | 1 (planted): 3 |
| beds_clean | 3 | none expected | none | 4: 1 |
| beds_direct | 3 | [3, 6]: 3/3 | none | 4: 1 |
| beds_gap | 3 | none expected | none | 3: 1 |
| beds_overlap | 3 | [1, 6]: 3/3 | none | none |
| cloakroom_ambiguity1 | 3 | none expected | [3, 5]: 1 | 5 (planted): 1 |
| cloakroom_ambiguity2 | 3 | none expected | [3, 5]: 2 | 3 (planted): 1 |
| cloakroom_clean | 3 | none expected | [3, 5]: 1 | none |
| cloakroom_direct | 3 | [3, 6]: 0/3 | [3, 5]: 1 | 6: 3 |
| cloakroom_gap | 3 | none expected | [2, 4]: 3 | none |
| cloakroom_overlap | 3 | [3, 6]: 3/3 | [3, 5]: 3 | none |
| payroll_ambiguity1 | 3 | none expected | none | 5 (planted): 2 |
| payroll_ambiguity2 | 3 | none expected | none | 1 (planted): 1, 5: 1 |
| payroll_clean | 3 | none expected | none | none |
| payroll_direct | 3 | [3, 6]: 1/3 | none | 5: 3, 6: 3 |
| payroll_gap | 3 | none expected | none | 4: 2 |
| payroll_overlap | 3 | [1, 6]: 3/3 | none | none |
| timesheets_ambiguity1 | 3 | none expected | none | 5 (planted): 1 |
| timesheets_ambiguity2 | 3 | none expected | none | 3 (planted): 2 |
| timesheets_clean | 3 | none expected | none | none |
| timesheets_direct | 3 | [3, 6]: 3/3 | none | none |
| timesheets_gap | 3 | none expected | none | none |
| timesheets_overlap | 3 | [1, 6]: 3/3 | none | none |
| turbine_ambiguity1 | 3 | none expected | none | 5 (planted): 2 |
| turbine_ambiguity2 | 3 | none expected | none | 1 (planted): 3 |
| turbine_clean | 3 | none expected | none | none |
| turbine_direct | 3 | [3, 6]: 3/3 | none | none |
| turbine_gap | 3 | none expected | none | none |
| turbine_overlap | 3 | [1, 6]: 3/3 | none | none |
