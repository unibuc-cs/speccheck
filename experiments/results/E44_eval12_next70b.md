# Evaluation (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-02T23:16:59)

36 specs, 108 runs scored.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| doubtful conflicts set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without step 6 (no questions, nothing checked) | 22/36 | 14/18 | 8/18 | 0/18 | 5 | 11/36 | 18 | 101 |
| without step 6, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 11/36 | 18 | 101 |
| without checks of links and facts | 22/36 | 14/18 | 8/18 | 0/18 | 5 | 20/36 | 31 | 161 |
| translation needs 7 of 8 answers | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 38 | 192 |
| without assumed facts and links | 7/36 | 5/18 | 2/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| facts vote without the parentheses repair | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| without the questions about outcomes | 17/36 | 9/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| without the questions about outcomes, doubtful set aside | 13/36 | 9/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without the questions about conditions | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| without the questions about conditions, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| a run read as one moment, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| examples read as rules, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| links that only rename not asked about, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| one example of a conflict is enough, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| an example need not exclude the other rules, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without the question whether two rules speak of the same thing, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without the question whether two rules clash as they are written, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 2 | 20/36 | 31 | 161 |
| without the question whether one count is a part of another, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without the ends of a range, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without both of step 59, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| without the questions whether a rule applies | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |
| without the questions whether a rule applies, doubtful set aside | 18/36 | 14/18 | 4/18 | 0/18 | 0 | 20/36 | 31 | 161 |
| pairs of rules only | 22/36 | 14/18 | 8/18 | 0/18 | 3 | 20/36 | 31 | 161 |

## Planted ambiguities found, by kind

| Configuration | and/or | boundary | if | only |
|---|---|---|---|---|
| default (1 symbol set) | 2/9 | 6/9 | 5/9 | 7/9 |
| without step 6 (no questions, nothing checked) | 0/9 | 2/9 | 5/9 | 4/9 |
| translation needs 7 of 8 answers | 2/9 | 6/9 | 5/9 | 7/9 |

## Ambiguity flags and the other reading (default (1 symbol set))

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 14 | 0 | 6 | 8 |
| other | 88 | 16 | 15 | 57 |

## Gaps (default (1 symbol set))

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/18 | 0/18 | 0 | 37 |
| once for each event | 15/18 | 7/18 | 16 | 34 |
| once for each event, doubtful set aside | 15/18 | 7/18 | 16 | 34 |

## By spec (default (1 symbol set))

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| aquarium_ambiguity1 | 3 | none expected | none | 1: 2, 2: 1, 3: 1, 5 (planted): 3 |
| aquarium_ambiguity2 | 3 | none expected | none | 1 (planted): 1, 2: 3, 3: 3, 4: 3, 5: 3 |
| aquarium_clean | 3 | none expected | none | 1: 2, 2: 1, 3: 2, 4: 2, 5: 2 |
| aquarium_direct | 3 | [3, 6]: 3/3 | none | 1: 1, 2: 2, 4: 2, 5: 1, 6: 1 |
| aquarium_gap | 3 | none expected | none | 1: 3, 2: 2, 3: 1, 4: 3 |
| aquarium_overlap | 3 | [1, 6]: 1/3 | none | 1: 2, 2: 3, 3: 2, 4: 1, 5: 3 |
| beds_ambiguity1 | 3 | none expected | none | 1: 1, 3: 1, 5 (planted): 1 |
| beds_ambiguity2 | 3 | none expected | none | 1 (planted): 3, 3: 1 |
| beds_clean | 3 | none expected | none | 2: 1, 3: 1, 5: 1 |
| beds_direct | 3 | [3, 6]: 2/3 | none | 3: 1, 5: 1, 6: 1 |
| beds_gap | 3 | none expected | none | 2: 1, 4: 1 |
| beds_overlap | 3 | [1, 6]: 0/3 | [3, 6]: 1 | 1: 1, 2: 2, 4: 1, 5: 3, 6: 2 |
| cloakroom_ambiguity1 | 3 | none expected | none | 1: 1, 2: 2, 3: 1, 5 (planted): 2 |
| cloakroom_ambiguity2 | 3 | none expected | none | 2: 1, 3 (planted): 2, 4: 1, 5: 1 |
| cloakroom_clean | 3 | none expected | none | 1: 1, 2: 3, 4: 2 |
| cloakroom_direct | 3 | [3, 6]: 0/3 | none | 2: 1, 3: 1, 5: 1 |
| cloakroom_gap | 3 | none expected | none | 1: 1 |
| cloakroom_overlap | 3 | [3, 6]: 2/3 | none | 2: 1, 6: 1 |
| payroll_ambiguity1 | 3 | none expected | none | 2: 1, 3: 2 |
| payroll_ambiguity2 | 3 | none expected | none | 2: 1, 3: 1, 4: 2, 5: 2 |
| payroll_clean | 3 | none expected | none | 2: 1, 3: 1, 4: 1 |
| payroll_direct | 3 | [3, 6]: 3/3 | none | 3: 1, 6: 2 |
| payroll_gap | 3 | none expected | none | 2: 1 |
| payroll_overlap | 3 | [1, 6]: 2/3 | [1, 2]: 1 | 2: 1, 3: 2, 4: 1, 5: 1 |
| timesheets_ambiguity1 | 3 | none expected | none | 1: 2, 2: 2, 3: 2, 4: 1, 5 (planted): 2 |
| timesheets_ambiguity2 | 3 | none expected | none | 1: 1, 2: 3, 3 (planted): 3 |
| timesheets_clean | 3 | none expected | none | 1: 2, 3: 1 |
| timesheets_direct | 3 | [3, 6]: 3/3 | [2, 3]: 1 | 1: 1, 2: 1, 4: 1 |
| timesheets_gap | 3 | none expected | none | 1: 2, 2: 1, 3: 1 |
| timesheets_overlap | 3 | [1, 6]: 0/3 | none | 1: 1, 2: 1, 3: 1, 6: 1 |
| turbine_ambiguity1 | 3 | none expected | none | 1: 2, 2: 1 |
| turbine_ambiguity2 | 3 | none expected | none | 1 (planted): 3, 2: 2, 4: 2 |
| turbine_clean | 3 | none expected | none | 1: 3, 2: 1, 4: 3 |
| turbine_direct | 3 | [3, 6]: 3/3 | none | 2: 1, 6: 1 |
| turbine_gap | 3 | none expected | none | 1: 3, 3: 1 |
| turbine_overlap | 3 | [1, 6]: 3/3 | none | 1: 2, 2: 1, 4: 1 |
