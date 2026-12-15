# Evaluation (1 runs per spec, 4 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-15T12:36:14)

413 specs, 413 runs scored.

Asked of the LLM, on average per run: 60 requests, 40,101 tokens of prompts and 17,589 tokens of answers. The round took 84 minutes, many runs at once on the server.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default | 131/143 | 60/68 | 71/75 | 36/92 | 474 | 58/135 | 19 | 106 |
| doubtful conflicts set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without step 6 (no questions, nothing checked) | 133/143 | 61/68 | 72/75 | 40/92 | 496 | 45/135 | 16 | 76 |
| without step 6, doubtful set aside | 125/143 | 61/68 | 64/75 | 8/92 | 56 | 45/135 | 16 | 76 |
| without checks of links and facts | 133/143 | 61/68 | 72/75 | 40/92 | 496 | 58/135 | 19 | 106 |
| without assumed facts and links | 83/143 | 36/68 | 47/75 | 19/92 | 331 | 58/135 | 19 | 106 |
| facts vote without the parentheses repair | 129/143 | 60/68 | 69/75 | 37/92 | 475 | 58/135 | 19 | 106 |
| without the questions about outcomes | 123/143 | 54/68 | 69/75 | 31/92 | 449 | 58/135 | 19 | 106 |
| without the questions about outcomes, doubtful set aside | 118/143 | 54/68 | 64/75 | 6/92 | 48 | 58/135 | 19 | 106 |
| without the questions about conditions | 132/143 | 60/68 | 72/75 | 36/92 | 481 | 58/135 | 19 | 106 |
| without the questions about conditions, doubtful set aside | 127/143 | 60/68 | 67/75 | 12/92 | 77 | 58/135 | 19 | 106 |
| a run read as one moment, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| examples read as rules, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| links that only rename not asked about, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| one example of a conflict is enough, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| an example need not exclude the other rules, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without the question whether two rules speak of the same thing, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without the question whether two rules clash as they are written, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 57 | 58/135 | 19 | 106 |
| without the question whether one count is a part of another, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without the ends of a range, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without both of step 59, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| without the questions whether a rule applies | 131/143 | 60/68 | 71/75 | 36/92 | 475 | 58/135 | 19 | 106 |
| without the questions whether a rule applies, doubtful set aside | 124/143 | 60/68 | 64/75 | 8/92 | 52 | 58/135 | 19 | 106 |
| pairs of rules only | 131/143 | 60/68 | 71/75 | 36/92 | 473 | 58/135 | 19 | 106 |

## Planted ambiguities found, by kind

| Configuration | and/or | andor | boundary | if | ifscope | only |
|---|---|---|---|---|---|---|
| default | 11/27 | 0/1 | 7/33 | 11/27 | 1/2 | 21/30 |
| without step 6 (no questions, nothing checked) | 5/27 | 0/1 | 6/33 | 6/27 | 0/2 | 22/30 |

## Ambiguity flags and the other reading (default)

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 49 | 3 | 17 | 29 |
| other | 87 | 13 | 29 | 45 |

## Gaps (default)

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/50 | 0/50 | 0 | 238 |
| once for each event | 49/50 | 6/50 | 105 | 197 |
| once for each event, doubtful set aside | 49/50 | 6/50 | 105 | 197 |

## By spec (default)

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| eval10__allotments_ambiguity1 | 1 | none expected | none | 1 (planted): 1, 4: 1 |
| eval10__allotments_ambiguity2 | 1 | none expected | none | 1: 1 |
| eval10__allotments_clean | 1 | none expected | none | none |
| eval10__allotments_direct | 1 | [4, 6]: 1/1 | none | none |
| eval10__allotments_gap | 1 | none expected | none | none |
| eval10__baggage_ambiguity1 | 1 | none expected | none | 3 (planted): 1 |
| eval10__baggage_ambiguity2 | 1 | none expected | none | 4: 1 |
| eval10__baggage_clean | 1 | none expected | none | none |
| eval10__baggage_gap | 1 | none expected | none | none |
| eval10__baggage_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval10__fuel_ambiguity1 | 1 | none expected | none | 4: 1 |
| eval10__fuel_ambiguity2 | 1 | none expected | none | none |
| eval10__fuel_clean | 1 | none expected | none | none |
| eval10__fuel_direct | 1 | [3, 6]: 1/1 | none | none |
| eval10__fuel_gap | 1 | none expected | none | none |
| eval10__inspection_ambiguity1 | 1 | none expected | none | none |
| eval10__inspection_ambiguity2 | 1 | none expected | none | 4: 1 |
| eval10__inspection_clean | 1 | none expected | none | none |
| eval10__inspection_direct | 1 | [1, 6]: 1/1 | none | none |
| eval10__inspection_gap | 1 | none expected | none | none |
| eval10__passports_ambiguity1 | 1 | none expected | none | 3 (planted): 1 |
| eval10__passports_ambiguity2 | 1 | none expected | none | none |
| eval10__passports_clean | 1 | none expected | none | none |
| eval10__passports_gap | 1 | none expected | none | 4: 1 |
| eval10__passports_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval10__visitors_ambiguity1 | 1 | none expected | none | 4: 1 |
| eval10__visitors_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval10__visitors_clean | 1 | none expected | none | none |
| eval10__visitors_gap | 1 | none expected | none | none |
| eval10__visitors_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval12__aquarium_ambiguity1 | 1 | none expected | none | none |
| eval12__aquarium_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval12__aquarium_clean | 1 | none expected | none | none |
| eval12__aquarium_direct | 1 | [3, 6]: 1/1 | none | none |
| eval12__aquarium_gap | 1 | none expected | none | none |
| eval12__aquarium_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval12__beds_ambiguity1 | 1 | none expected | none | none |
| eval12__beds_ambiguity2 | 1 | none expected | none | 1 (planted): 1, 4: 1 |
| eval12__beds_clean | 1 | none expected | none | none |
| eval12__beds_direct | 1 | [3, 6]: 1/1 | none | none |
| eval12__beds_gap | 1 | none expected | none | none |
| eval12__beds_overlap | 1 | [1, 6]: 1/1 | none | 4: 1 |
| eval12__cloakroom_ambiguity1 | 1 | none expected | none | none |
| eval12__cloakroom_ambiguity2 | 1 | none expected | none | 3 (planted): 1 |
| eval12__cloakroom_clean | 1 | none expected | [3, 5]: 1 | none |
| eval12__cloakroom_direct | 1 | [3, 6]: 0/1 | none | 6: 1 |
| eval12__cloakroom_gap | 1 | none expected | [2, 4]: 1 | none |
| eval12__cloakroom_overlap | 1 | [3, 6]: 1/1 | [3, 5]: 1 | none |
| eval12__payroll_ambiguity1 | 1 | none expected | none | 5 (planted): 1 |
| eval12__payroll_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval12__payroll_clean | 1 | none expected | none | none |
| eval12__payroll_direct | 1 | [3, 6]: 0/1 | none | 6: 1 |
| eval12__payroll_gap | 1 | none expected | none | none |
| eval12__payroll_overlap | 1 | [1, 6]: 1/1 | none | 5: 1 |
| eval12__timesheets_ambiguity1 | 1 | none expected | none | 5 (planted): 1 |
| eval12__timesheets_ambiguity2 | 1 | none expected | none | 3 (planted): 1 |
| eval12__timesheets_clean | 1 | none expected | none | none |
| eval12__timesheets_direct | 1 | [3, 6]: 1/1 | none | none |
| eval12__timesheets_gap | 1 | none expected | none | none |
| eval12__timesheets_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval12__turbine_ambiguity1 | 1 | none expected | none | 5 (planted): 1 |
| eval12__turbine_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval12__turbine_clean | 1 | none expected | none | none |
| eval12__turbine_direct | 1 | [3, 6]: 1/1 | none | none |
| eval12__turbine_gap | 1 | none expected | none | none |
| eval12__turbine_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval16__backup_clean | 1 | none expected | none | none |
| eval16__backup_direct | 1 | [4, 15]: 1/1 | none | none |
| eval16__backup_gap | 1 | none expected | none | none |
| eval16__backup_overlap | 1 | [3, 15]: 1/1 | [2, 4]: 1, [2, 7]: 1, [2, 11]: 1, [2, 12]: 1, [4, 7]: 1, [4, 11]: 1, [4, 12]: 1, [7, 11]: 1, [7, 12]: 1 | none |
| eval16__filesync_clean | 1 | none expected | [6, 7]: 1 | 7: 1 |
| eval16__filesync_direct | 1 | [4, 15]: 1/1 | none | 13: 1 |
| eval16__filesync_gap | 1 | none expected | [4, 7]: 1, [6, 7]: 1 | none |
| eval16__filesync_overlap | 1 | [3, 15]: 1/1 | [4, 7]: 1 | none |
| eval16__logship_clean | 1 | none expected | [2, 11]: 1, [2, 12]: 1 | none |
| eval16__logship_direct | 1 | [5, 15]: 1/1 | [2, 11]: 1, [2, 12]: 1 | none |
| eval16__logship_gap | 1 | none expected | [2, 11]: 1 | none |
| eval16__logship_overlap | 1 | [4, 15]: 1/1 | [2, 11]: 1, [2, 12]: 1 | 11: 1 |
| eval16__registry_clean | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [1, 12]: 1, [1, 13]: 1, [3, 5]: 1, [3, 12]: 1, [3, 13]: 1, [5, 12]: 1, [5, 13]: 1, [6, 7]: 1, [12, 13]: 1 | 2: 1, 4: 1, 7: 1 |
| eval16__registry_direct | 1 | [2, 15]: 1/1 | [1, 3]: 1, [1, 5]: 1, [1, 12]: 1, [1, 13]: 1, [3, 5]: 1, [3, 12]: 1, [3, 13]: 1, [5, 12]: 1, [5, 13]: 1, [6, 7]: 1, [12, 13]: 1 | 2: 1, 4: 1, 7: 1, 9: 1 |
| eval16__registry_gap | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [1, 12]: 1, [2, 3]: 1, [2, 5]: 1, [2, 12]: 1, [3, 5]: 1, [3, 12]: 1, [5, 12]: 1, [6, 7]: 1 | 4: 1, 7: 1 |
| eval16__registry_overlap | 1 | [1, 15]: 1/1 | [1, 3]: 1, [1, 5]: 1, [1, 12]: 1, [1, 13]: 1, [2, 3]: 1, [2, 12]: 1, [2, 13]: 1, [3, 5]: 1, [3, 12]: 1, [3, 13]: 1, [5, 12]: 1, [5, 13]: 1, [6, 7]: 1, [6, 15]: 1, [12, 13]: 1 | 7: 1 |
| eval16__runner_clean | 1 | none expected | [1, 5]: 1, [1, 6]: 1, [1, 7]: 1, [1, 9]: 1, [1, 10]: 1, [1, 14]: 1, [2, 5]: 1, [2, 6]: 1, [2, 7]: 1, [2, 9]: 1, [2, 10]: 1, [2, 13]: 1, [2, 14]: 1, [5, 6]: 1, [5, 7]: 1, [5, 9]: 1, [5, 10]: 1, [5, 13]: 1, [6, 7]: 1, [6, 9]: 1, [6, 10]: 1, [6, 13]: 1, [6, 14]: 1, [7, 9]: 1, [7, 10]: 1, [7, 13]: 1, [7, 14]: 1, [9, 13]: 1, [9, 14]: 1, [10, 13]: 1, [10, 14]: 1, [13, 14]: 1 | none |
| eval16__runner_direct | 1 | [5, 15]: 1/1 | [1, 6]: 1, [1, 7]: 1, [1, 9]: 1, [1, 10]: 1, [1, 14]: 1, [2, 6]: 1, [2, 7]: 1, [2, 9]: 1, [2, 10]: 1, [2, 13]: 1, [2, 14]: 1, [6, 7]: 1, [6, 9]: 1, [6, 10]: 1, [6, 13]: 1, [6, 14]: 1, [7, 9]: 1, [7, 10]: 1, [7, 13]: 1, [7, 14]: 1, [9, 13]: 1, [9, 14]: 1, [10, 13]: 1, [10, 14]: 1, [13, 14]: 1 | none |
| eval16__runner_gap | 1 | none expected | [1, 5]: 1, [1, 6]: 1, [1, 7]: 1, [1, 9]: 1, [1, 13]: 1, [2, 5]: 1, [2, 6]: 1, [2, 7]: 1, [2, 9]: 1, [2, 12]: 1, [2, 13]: 1, [5, 7]: 1, [5, 9]: 1, [5, 12]: 1, [6, 7]: 1, [6, 9]: 1, [6, 12]: 1, [6, 13]: 1, [7, 9]: 1, [7, 12]: 1, [7, 13]: 1, [9, 12]: 1, [9, 13]: 1, [12, 13]: 1 | 10: 1 |
| eval16__runner_overlap | 1 | [6, 15]: 1/1 | [1, 5]: 1, [1, 6]: 1, [1, 7]: 1, [1, 9]: 1, [1, 10]: 1, [1, 14]: 1, [2, 5]: 1, [2, 6]: 1, [2, 7]: 1, [2, 9]: 1, [2, 10]: 1, [2, 13]: 1, [2, 14]: 1, [5, 7]: 1, [5, 9]: 1, [5, 10]: 1, [5, 13]: 1, [6, 7]: 1, [6, 9]: 1, [6, 10]: 1, [6, 13]: 1, [6, 14]: 1, [7, 9]: 1, [7, 10]: 1, [7, 13]: 1, [7, 14]: 1, [9, 13]: 1, [9, 14]: 1, [10, 13]: 1, [10, 14]: 1, [13, 14]: 1 | none |
| eval16__thumbs_clean | 1 | none expected | none | none |
| eval16__thumbs_direct | 1 | [4, 15]: 1/1 | none | none |
| eval16__thumbs_gap | 1 | none expected | none | none |
| eval16__thumbs_overlap | 1 | [7, 15]: 1/1 | [2, 6]: 1, [2, 7]: 1, [2, 8]: 1, [6, 7]: 1, [6, 8]: 1 | 14: 1 |
| eval17__deploy_clean | 1 | none expected | [1, 7]: 1 | none |
| eval17__deploy_direct | 1 | [2, 11]: 1/1 | [1, 7]: 1 | none |
| eval17__deploy_gap | 1 | none expected | [1, 7]: 1 | none |
| eval17__deploy_overlap | 1 | [1, 11]: 1/1 | [1, 7]: 1, [2, 8]: 1, [8, 11]: 1 | none |
| eval17__dns_clean | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [2, 8]: 1 | none |
| eval17__dns_direct | 1 | [4, 11]: 1/1 | [1, 3]: 1, [2, 8]: 1 | 4: 1 |
| eval17__dns_gap | 1 | none expected | [1, 3]: 1, [1, 4]: 1 | 7: 1 |
| eval17__dns_overlap | 1 | [7, 11]: 1/1 | [1, 3]: 1, [1, 4]: 1, [2, 8]: 1 | 7: 1 |
| eval17__flags_clean | 1 | none expected | none | 1: 1 |
| eval17__flags_direct | 1 | [4, 11]: 1/1 | none | none |
| eval17__flags_gap | 1 | none expected | none | none |
| eval17__flags_overlap | 1 | [5, 11]: 1/1 | none | 1: 1 |
| eval17__issues_clean | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [2, 3]: 1, [2, 4]: 1, [2, 7]: 1, [3, 7]: 1, [4, 7]: 1 | 10: 1 |
| eval17__issues_direct | 1 | [1, 11]: 1/1 | [2, 3]: 1, [2, 4]: 1, [2, 7]: 1, [3, 7]: 1, [4, 7]: 1 | none |
| eval17__issues_gap | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [2, 3]: 1, [2, 4]: 1, [2, 7]: 1, [3, 7]: 1, [4, 7]: 1 | none |
| eval17__issues_overlap | 1 | [3, 11]: 1/1 | [1, 3]: 1, [1, 4]: 1, [2, 3]: 1, [2, 4]: 1, [2, 7]: 1, [3, 7]: 1, [4, 7]: 1 | 6: 1 |
| eval17__mailq_clean | 1 | none expected | none | none |
| eval17__mailq_direct | 1 | [2, 11]: 1/1 | none | none |
| eval17__mailq_gap | 1 | none expected | [2, 3]: 1 | none |
| eval17__mailq_overlap | 1 | [3, 11]: 1/1 | [2, 4]: 1, [4, 5]: 1, [4, 6]: 1, [4, 7]: 1, [4, 8]: 1, [4, 9]: 1, [4, 10]: 1 | none |
| eval17__payments_clean | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [1, 6]: 1, [1, 8]: 1, [2, 3]: 1, [2, 4]: 1, [2, 5]: 1, [2, 6]: 1, [2, 8]: 1, [3, 5]: 1, [4, 6]: 1, [4, 8]: 1, [6, 8]: 1 | none |
| eval17__payments_direct | 1 | [2, 11]: 1/1 | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [1, 6]: 1, [1, 8]: 1, [3, 5]: 1, [4, 6]: 1, [4, 8]: 1, [6, 8]: 1 | none |
| eval17__payments_gap | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [1, 7]: 1, [2, 3]: 1, [2, 4]: 1, [2, 7]: 1, [4, 7]: 1 | 5: 1 |
| eval17__payments_overlap | 1 | [5, 11]: 0/1 | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [1, 6]: 1, [1, 8]: 1, [2, 3]: 1, [2, 4]: 1, [2, 5]: 1, [2, 6]: 1, [2, 8]: 1, [3, 5]: 1, [4, 6]: 1, [4, 8]: 1, [6, 8]: 1 | none |
| eval18__linter_ambiguity1 | 1 | none expected | [1, 5]: 1, [2, 5]: 1 | none |
| eval18__linter_ambiguity2 | 1 | none expected | [1, 5]: 1, [2, 5]: 1 | 3 (planted): 1 |
| eval18__linter_clean | 1 | none expected | [1, 5]: 1, [2, 5]: 1 | none |
| eval18__linter_direct | 1 | [2, 8]: 1/1 | [1, 5]: 1 | 3: 1 |
| eval18__linter_gap | 1 | none expected | [1, 4]: 1, [2, 4]: 1 | 3: 1 |
| eval18__migrate_ambiguity1 | 1 | none expected | [2, 6]: 1, [3, 6]: 1, [4, 6]: 1 | none |
| eval18__migrate_ambiguity2 | 1 | none expected | [2, 6]: 1, [3, 6]: 1, [4, 6]: 1 | 6 (planted): 1 |
| eval18__migrate_clean | 1 | none expected | [2, 6]: 1, [3, 6]: 1, [4, 6]: 1 | none |
| eval18__migrate_direct | 1 | [2, 8]: 1/1 | [4, 6]: 1 | none |
| eval18__migrate_gap | 1 | none expected | [2, 5]: 1 | none |
| eval18__pager_ambiguity1 | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [2, 3]: 1, [2, 5]: 1, [3, 5]: 1 | none |
| eval18__pager_ambiguity2 | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [2, 3]: 1, [2, 5]: 1, [3, 5]: 1 | 6 (planted): 1 |
| eval18__pager_clean | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [2, 3]: 1, [2, 5]: 1, [3, 5]: 1 | none |
| eval18__pager_direct | 1 | [2, 8]: 1/1 | [1, 3]: 1, [1, 5]: 1, [3, 5]: 1 | 7: 1 |
| eval18__pager_gap | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [2, 3]: 1, [2, 5]: 1, [3, 5]: 1 | none |
| eval18__scheduler_ambiguity1 | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [2, 3]: 1, [2, 4]: 1 | none |
| eval18__scheduler_ambiguity2 | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [2, 3]: 1, [2, 4]: 1, [2, 5]: 1, [3, 5]: 1 | none |
| eval18__scheduler_clean | 1 | none expected | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [2, 3]: 1, [2, 4]: 1, [2, 5]: 1, [3, 5]: 1 | 6: 1 |
| eval18__scheduler_direct | 1 | [2, 8]: 1/1 | [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [3, 5]: 1 | none |
| eval18__scheduler_gap | 1 | none expected | [1, 2]: 1, [1, 3]: 1, [1, 4]: 1, [1, 5]: 1, [2, 4]: 1, [2, 5]: 1, [3, 5]: 1 | 5: 1 |
| eval18__vault_ambiguity1 | 1 | none expected | none | none |
| eval18__vault_ambiguity2 | 1 | none expected | none | 4: 1, 6 (planted): 1 |
| eval18__vault_clean | 1 | none expected | none | none |
| eval18__vault_direct | 1 | [2, 8]: 1/1 | none | 4: 1 |
| eval18__vault_gap | 1 | none expected | none | none |
| eval18__webhooks_ambiguity1 | 1 | none expected | none | none |
| eval18__webhooks_ambiguity2 | 1 | none expected | none | none |
| eval18__webhooks_clean | 1 | none expected | none | none |
| eval18__webhooks_direct | 1 | [2, 8]: 1/1 | none | 4: 1 |
| eval18__webhooks_gap | 1 | none expected | none | none |
| eval19__freezers_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__freezers_direct | 1 | [4, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__freezers_gap | 1 | none expected | [6, 7]: 1 | 1: 1 |
| eval19__freezers_overlap1 | 1 | [6, 9]: 1/1 | none | none |
| eval19__freezers_overlap2 | 1 | [5, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__gates_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__gates_direct | 1 | [2, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__gates_gap | 1 | none expected | [6, 7]: 1 | none |
| eval19__gates_overlap1 | 1 | [6, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__gates_overlap2 | 1 | [1, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__greenhouse_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__greenhouse_direct | 1 | [4, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__greenhouse_gap | 1 | none expected | [6, 7]: 1 | none |
| eval19__greenhouse_overlap1 | 1 | [5, 9]: 1/1 | [7, 8]: 1 | 9: 1 |
| eval19__greenhouse_overlap2 | 1 | [6, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__holds_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__holds_direct | 1 | [2, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__holds_gap | 1 | none expected | [6, 7]: 1 | none |
| eval19__holds_overlap1 | 1 | [6, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__holds_overlap2 | 1 | [3, 9]: 1/1 | [1, 4]: 1, [1, 9]: 1, [7, 8]: 1 | none |
| eval19__photos_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__photos_direct | 1 | [4, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__photos_gap | 1 | none expected | [6, 7]: 1 | none |
| eval19__photos_overlap1 | 1 | [6, 9]: 1/1 | [2, 3]: 1, [7, 8]: 1 | none |
| eval19__photos_overlap2 | 1 | [5, 9]: 1/1 | [7, 8]: 1 | 2: 1 |
| eval19__playlists_clean | 1 | none expected | [7, 8]: 1 | none |
| eval19__playlists_direct | 1 | [4, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__playlists_gap | 1 | none expected | [6, 7]: 1 | none |
| eval19__playlists_overlap1 | 1 | [6, 9]: 1/1 | [7, 8]: 1 | none |
| eval19__playlists_overlap2 | 1 | [5, 9]: 1/1 | [7, 8]: 1 | none |
| eval2__discounts_ambiguity1 | 1 | none expected | none | 3 (planted): 1 |
| eval2__discounts_ambiguity2 | 1 | none expected | none | 2 (planted): 1 |
| eval2__discounts_clean | 1 | none expected | none | none |
| eval2__discounts_direct | 1 | [1, 2, 6]: 1/1 | none | none |
| eval2__discounts_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval2__exam_ambiguity1 | 1 | none expected | none | none |
| eval2__exam_ambiguity2 | 1 | none expected | none | 3 (planted): 1 |
| eval2__exam_clean | 1 | none expected | none | none |
| eval2__exam_direct | 1 | [2, 6]: 1/1 | none | none |
| eval2__exam_overlap | 1 | [5, 6]: 1/1 | none | none |
| eval2__newsletter_ambiguity1 | 1 | none expected | none | none |
| eval2__newsletter_ambiguity2 | 1 | none expected | none | none |
| eval2__newsletter_clean | 1 | none expected | none | none |
| eval2__newsletter_direct | 1 | [1, 6]: 0/1 | none | none |
| eval2__newsletter_overlap | 1 | [3, 6]: 0/1 | none | 6: 1 |
| eval2__pharmacy_ambiguity1 | 1 | none expected | none | none |
| eval2__pharmacy_ambiguity2 | 1 | none expected | none | 1: 1, 5 (planted): 1 |
| eval2__pharmacy_clean | 1 | none expected | [4, 5]: 1 | none |
| eval2__pharmacy_direct | 1 | [3, 6]: 1/1 | none | none |
| eval2__pharmacy_overlap | 1 | [1, 6]: 1/1 | [5, 6]: 1 | none |
| eval2__rental_ambiguity1 | 1 | none expected | none | none |
| eval2__rental_ambiguity2 | 1 | none expected | none | 4 (planted): 1, 5: 1 |
| eval2__rental_clean | 1 | none expected | none | none |
| eval2__rental_direct | 1 | [5, 6]: 1/1 | none | 5: 1 |
| eval2__rental_overlap | 1 | [4, 6]: 1/1 | none | none |
| eval2__transfer_ambiguity1 | 1 | none expected | none | none |
| eval2__transfer_ambiguity2 | 1 | none expected | none | none |
| eval2__transfer_clean | 1 | none expected | none | none |
| eval2__transfer_direct | 1 | [4, 6]: 1/1 | none | none |
| eval2__transfer_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval3__claims_ambiguity1 | 1 | none expected | [2, 3]: 1 | none |
| eval3__claims_ambiguity2 | 1 | none expected | none | 2 (planted): 1 |
| eval3__claims_clean | 1 | none expected | [2, 3]: 1 | none |
| eval3__claims_overlap | 1 | [3, 6]: 1/1 | [2, 3]: 1 | none |
| eval3__doors_ambiguity1 | 1 | none expected | none | 3 (planted): 1 |
| eval3__doors_ambiguity2 | 1 | none expected | [2, 5]: 1, [3, 5]: 1 | none |
| eval3__doors_clean | 1 | none expected | [2, 5]: 1, [3, 5]: 1 | none |
| eval3__doors_overlap | 1 | [2, 6]: 1/1, [3, 6]: 1/1 | [2, 5]: 1, [3, 5]: 1 | none |
| eval3__gym_ambiguity1 | 1 | none expected | [1, 2]: 1 | 3 (planted): 1 |
| eval3__gym_ambiguity2 | 1 | none expected | [1, 2]: 1 | 3: 1, 4: 1, 5 (planted): 1 |
| eval3__gym_clean | 1 | none expected | [1, 2]: 1 | 3: 1 |
| eval3__gym_direct | 1 | [4, 6]: 1/1 | [1, 2]: 1 | none |
| eval3__helpdesk_ambiguity1 | 1 | none expected | none | 2: 1 |
| eval3__helpdesk_ambiguity2 | 1 | none expected | none | none |
| eval3__helpdesk_clean | 1 | none expected | none | none |
| eval3__helpdesk_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval3__moderation_ambiguity1 | 1 | none expected | [1, 5]: 1, [2, 4]: 1, [2, 5]: 1, [4, 5]: 1 | none |
| eval3__moderation_ambiguity2 | 1 | none expected | [1, 3]: 1, [1, 5]: 1, [2, 5]: 1, [3, 4]: 1, [3, 5]: 1, [4, 5]: 1 | none |
| eval3__moderation_clean | 1 | none expected | [1, 3]: 1, [2, 5]: 1, [3, 4]: 1, [3, 5]: 1 | none |
| eval3__moderation_direct | 1 | [5, 6]: 1/1 | [1, 3]: 1, [3, 4]: 1 | none |
| eval3__streaming_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval3__streaming_ambiguity2 | 1 | none expected | none | 5 (planted): 1 |
| eval3__streaming_clean | 1 | none expected | none | none |
| eval3__streaming_direct | 1 | [3, 6]: 1/1 | none | 5: 1 |
| eval4__attendance_ambiguity1 | 1 | none expected | [1, 4]: 1, [2, 4]: 1 | 5: 1 |
| eval4__attendance_ambiguity2 | 1 | none expected | [1, 4]: 1, [2, 4]: 1 | 5: 1 |
| eval4__attendance_clean | 1 | none expected | [1, 4]: 1, [2, 4]: 1 | none |
| eval4__attendance_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval4__delivery_ambiguity1 | 1 | none expected | none | 1 (planted): 1 |
| eval4__delivery_ambiguity2 | 1 | none expected | none | 2 (planted): 1 |
| eval4__delivery_clean | 1 | none expected | none | none |
| eval4__delivery_direct | 1 | [3, 6]: 1/1 | none | none |
| eval4__elevator_ambiguity1 | 1 | none expected | [1, 2]: 1, [1, 3]: 1 | none |
| eval4__elevator_ambiguity2 | 1 | none expected | [1, 2]: 1, [1, 3]: 1 | none |
| eval4__elevator_clean | 1 | none expected | none | none |
| eval4__elevator_direct | 1 | [2, 6]: 1/1 | none | none |
| eval4__irrigation_ambiguity1 | 1 | none expected | [1, 3]: 1 | 5: 1 |
| eval4__irrigation_ambiguity2 | 1 | none expected | [1, 3]: 1 | 3 (planted): 1 |
| eval4__irrigation_clean | 1 | none expected | [1, 3]: 1 | 5: 1 |
| eval4__irrigation_direct | 1 | [3, 6]: 1/1 | none | 5: 1 |
| eval4__lockers_ambiguity1 | 1 | none expected | none | none |
| eval4__lockers_ambiguity2 | 1 | none expected | none | none |
| eval4__lockers_clean | 1 | none expected | none | none |
| eval4__lockers_overlap | 1 | [1, 6]: 1/1, [3, 6]: 1/1 | none | 4: 1 |
| eval4__printing_ambiguity1 | 1 | none expected | none | none |
| eval4__printing_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval4__printing_clean | 1 | none expected | none | 5: 1 |
| eval4__printing_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval5__backup_ambiguity1 | 1 | none expected | [3, 4]: 1 | 3: 1 |
| eval5__backup_ambiguity2 | 1 | none expected | [3, 4]: 1 | none |
| eval5__backup_clean | 1 | none expected | none | none |
| eval5__backup_overlap | 1 | [5, 6]: 1/1 | none | 3: 1 |
| eval5__cards_ambiguity1 | 1 | none expected | [3, 4]: 1 | 3: 1 |
| eval5__cards_ambiguity2 | 1 | none expected | none | none |
| eval5__cards_clean | 1 | none expected | none | none |
| eval5__cards_direct | 1 | [1, 6]: 1/1 | none | none |
| eval5__hotel_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval5__hotel_ambiguity2 | 1 | none expected | none | none |
| eval5__hotel_clean | 1 | none expected | none | none |
| eval5__hotel_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval5__messages_ambiguity1 | 1 | none expected | none | 4: 1 |
| eval5__messages_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval5__messages_clean | 1 | none expected | none | 4: 1 |
| eval5__messages_direct | 1 | [3, 6]: 0/1 | none | 6: 1 |
| eval5__oven_ambiguity1 | 1 | none expected | [2, 4]: 1 | 1 (planted): 1 |
| eval5__oven_ambiguity2 | 1 | none expected | [1, 2]: 1, [2, 4]: 1 | none |
| eval5__oven_clean | 1 | none expected | [1, 2]: 1, [2, 4]: 1 | none |
| eval5__oven_direct | 1 | [2, 6]: 1/1 | none | none |
| eval5__polls_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval5__polls_ambiguity2 | 1 | none expected | [4, 5]: 1 | none |
| eval5__polls_clean | 1 | none expected | [4, 5]: 1 | none |
| eval5__polls_overlap | 1 | [1, 6]: 1/1 | [4, 5]: 1 | 2: 1 |
| eval6__auctions_ambiguity1 | 1 | none expected | none | 2: 1 |
| eval6__auctions_ambiguity2 | 1 | none expected | none | 3 (planted): 1, 5: 1 |
| eval6__auctions_clean | 1 | none expected | [2, 3]: 1 | none |
| eval6__auctions_direct | 1 | [4, 6]: 0/1 | none | 6: 1 |
| eval6__bikes_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval6__bikes_ambiguity2 | 1 | none expected | [4, 5]: 1 | 3 (planted): 1 |
| eval6__bikes_clean | 1 | none expected | [4, 5]: 1 | 4: 1 |
| eval6__bikes_direct | 1 | [3, 6]: 1/1 | none | 2: 1, 4: 1 |
| eval6__carwash_ambiguity1 | 1 | none expected | none | none |
| eval6__carwash_ambiguity2 | 1 | none expected | none | none |
| eval6__carwash_clean | 1 | none expected | none | none |
| eval6__carwash_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval6__charging_ambiguity1 | 1 | none expected | none | 5 (planted): 1 |
| eval6__charging_ambiguity2 | 1 | none expected | none | none |
| eval6__charging_clean | 1 | none expected | none | none |
| eval6__charging_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval6__tickets_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval6__tickets_ambiguity2 | 1 | none expected | none | none |
| eval6__tickets_clean | 1 | none expected | none | none |
| eval6__tickets_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval6__warehouse_ambiguity1 | 1 | none expected | none | none |
| eval6__warehouse_ambiguity2 | 1 | none expected | none | 2 (planted): 1 |
| eval6__warehouse_clean | 1 | none expected | [3, 5]: 1 | none |
| eval6__warehouse_overlap | 1 | [3, 6]: 1/1 | [3, 5]: 1 | none |
| eval7__canteen_ambiguity1 | 1 | none expected | none | 3 (planted): 1 |
| eval7__canteen_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval7__canteen_clean | 1 | none expected | none | none |
| eval7__canteen_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval7__fleet_ambiguity1 | 1 | none expected | [3, 5]: 1 | none |
| eval7__fleet_ambiguity2 | 1 | none expected | none | 5 (planted): 1 |
| eval7__fleet_clean | 1 | none expected | none | none |
| eval7__fleet_overlap | 1 | [1, 6]: 1/1 | none | 4: 1 |
| eval7__lab_ambiguity1 | 1 | none expected | none | 4 (planted): 1 |
| eval7__lab_ambiguity2 | 1 | none expected | none | none |
| eval7__lab_clean | 1 | none expected | none | 4: 1 |
| eval7__lab_direct | 1 | [5, 6]: 1/1 | none | 6: 1 |
| eval7__photos_ambiguity1 | 1 | none expected | none | 5: 1 |
| eval7__photos_ambiguity2 | 1 | none expected | none | 5: 1 |
| eval7__photos_clean | 1 | none expected | none | 5: 1 |
| eval7__photos_direct | 1 | [4, 6]: 0/1 | none | 5: 1, 6: 1 |
| eval7__skipass_ambiguity1 | 1 | none expected | none | none |
| eval7__skipass_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval7__skipass_clean | 1 | none expected | none | none |
| eval7__skipass_direct | 1 | [5, 6]: 1/1 | none | none |
| eval7__taxi_ambiguity1 | 1 | none expected | none | none |
| eval7__taxi_ambiguity2 | 1 | none expected | none | none |
| eval7__taxi_clean | 1 | none expected | none | none |
| eval7__taxi_overlap | 1 | [1, 6]: 1/1 | [3, 6]: 1 | none |
| eval8__clinic_ambiguity1 | 1 | none expected | none | none |
| eval8__clinic_ambiguity2 | 1 | none expected | none | 5 (planted): 1 |
| eval8__clinic_clean | 1 | none expected | none | none |
| eval8__clinic_direct | 1 | [3, 6]: 0/1 | none | 6: 1 |
| eval8__clinic_gap | 1 | none expected | [1, 2]: 1 | none |
| eval8__donations_ambiguity1 | 1 | none expected | [1, 2]: 1 | 5: 1 |
| eval8__donations_ambiguity2 | 1 | none expected | none | 1 (planted): 1, 5: 1 |
| eval8__donations_clean | 1 | none expected | none | none |
| eval8__donations_gap | 1 | none expected | none | none |
| eval8__donations_overlap | 1 | [1, 6]: 1/1, [4, 6]: 1/1 | none | none |
| eval8__laundry_ambiguity1 | 1 | none expected | none | none |
| eval8__laundry_ambiguity2 | 1 | none expected | none | none |
| eval8__laundry_clean | 1 | none expected | none | none |
| eval8__laundry_direct | 1 | [4, 6]: 1/1 | none | none |
| eval8__laundry_gap | 1 | none expected | none | none |
| eval8__meters_ambiguity1 | 1 | none expected | none | none |
| eval8__meters_ambiguity2 | 1 | none expected | none | none |
| eval8__meters_clean | 1 | none expected | none | none |
| eval8__meters_gap | 1 | none expected | none | 4: 1 |
| eval8__meters_overlap | 1 | [4, 6]: 1/1 | none | none |
| eval8__recycling_ambiguity1 | 1 | none expected | none | none |
| eval8__recycling_ambiguity2 | 1 | none expected | none | none |
| eval8__recycling_clean | 1 | none expected | none | none |
| eval8__recycling_gap | 1 | none expected | none | none |
| eval8__recycling_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval8__tolls_ambiguity1 | 1 | none expected | [1, 5]: 1, [3, 5]: 1 | none |
| eval8__tolls_ambiguity2 | 1 | none expected | [1, 5]: 1, [3, 5]: 1 | 3 (planted): 1 |
| eval8__tolls_clean | 1 | none expected | [1, 5]: 1, [3, 5]: 1 | none |
| eval8__tolls_direct | 1 | [3, 6]: 1/1 | [1, 5]: 1 | none |
| eval8__tolls_gap | 1 | none expected | [1, 4]: 1, [2, 4]: 1 | none |
| eval9__crossing_ambiguity1 | 1 | none expected | [1, 3]: 1 | none |
| eval9__crossing_ambiguity2 | 1 | none expected | [1, 3]: 1 | none |
| eval9__crossing_clean | 1 | none expected | [1, 3]: 1 | none |
| eval9__crossing_direct | 1 | [3, 6]: 1/1 | none | none |
| eval9__crossing_gap | 1 | none expected | [1, 2]: 1 | none |
| eval9__grants_ambiguity1 | 1 | none expected | none | 1 (planted): 1, 4: 1 |
| eval9__grants_ambiguity2 | 1 | none expected | none | 3 (planted): 1 |
| eval9__grants_clean | 1 | none expected | none | 2: 1 |
| eval9__grants_gap | 1 | none expected | none | none |
| eval9__grants_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval9__kindergarten_ambiguity1 | 1 | none expected | none | 4: 1 |
| eval9__kindergarten_ambiguity2 | 1 | none expected | none | none |
| eval9__kindergarten_clean | 1 | none expected | none | none |
| eval9__kindergarten_gap | 1 | none expected | none | none |
| eval9__kindergarten_overlap | 1 | [3, 6]: 1/1 | none | none |
| eval9__pool_ambiguity1 | 1 | none expected | none | none |
| eval9__pool_ambiguity2 | 1 | none expected | none | 1 (planted): 1 |
| eval9__pool_clean | 1 | none expected | none | none |
| eval9__pool_gap | 1 | none expected | none | none |
| eval9__pool_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval9__shelter_ambiguity1 | 1 | none expected | [3, 4]: 1 | 4 (planted): 1 |
| eval9__shelter_ambiguity2 | 1 | none expected | [3, 4]: 1 | 3 (planted): 1 |
| eval9__shelter_clean | 1 | none expected | [3, 4]: 1 | 5: 1 |
| eval9__shelter_direct | 1 | [3, 6]: 1/1 | none | none |
| eval9__shelter_gap | 1 | none expected | [2, 3]: 1 | none |
| eval9__topup_ambiguity1 | 1 | none expected | none | none |
| eval9__topup_ambiguity2 | 1 | none expected | [1, 2]: 1 | 1 (planted): 1, 3: 1 |
| eval9__topup_clean | 1 | none expected | none | 3: 1 |
| eval9__topup_direct | 1 | [4, 6]: 1/1 | none | 3: 1, 5: 1 |
| eval9__topup_gap | 1 | none expected | none | none |
| eval__booking_ambiguity | 1 | none expected | none | 4 (planted): 1 |
| eval__booking_clean | 1 | none expected | none | none |
| eval__booking_direct | 1 | [4, 6]: 1/1 | none | none |
| eval__booking_overlap | 1 | [1, 6]: 0/1 | none | 6: 1 |
| eval__library_ambiguity | 1 | none expected | none | 5 (planted): 1 |
| eval__library_clean | 1 | none expected | none | none |
| eval__library_direct | 1 | [2, 6]: 1/1 | none | none |
| eval__library_overlap | 1 | [1, 6]: 1/1 | none | none |
| eval__parking_clean | 1 | none expected | none | none |
| eval__parking_direct | 1 | [1, 6]: 0/1 | none | 6: 1 |
| eval__parking_overlap | 1 | [4, 6]: 1/1 | none | none |
| eval__thermostat_clean | 1 | none expected | none | 4: 1 |
| eval__thermostat_direct | 1 | [1, 6]: 1/1 | none | none |
| eval__thermostat_overlap | 1 | [3, 6]: 1/1, [4, 6]: 1/1 | none | 3: 1, 4: 1 |
| eval__upload_clean | 1 | none expected | none | none |
| eval__upload_direct | 1 | [5, 6]: 1/1 | none | none |
| eval__upload_overlap | 1 | [2, 6]: 1/1, [3, 6]: 1/1, [4, 6]: 0/1 | none | none |
| eval__vending_ambiguity | 1 | none expected | none | none |
| eval__vending_clean | 1 | none expected | none | none |
| eval__vending_direct | 1 | [4, 6]: 1/1, [5, 6]: 1/1 | none | none |
| eval__vending_overlap | 1 | [1, 6]: 1/1 | none | none |
| size2__ferry_clean | 1 | none expected | [1, 4]: 1 | 21: 1 |
| size2__ferry_direct | 1 | [9, 101]: 1/1 | none | 4: 1, 21: 1, 60: 1 |
| size2__ferry_gap | 1 | none expected | none | 20: 1 |
| size2__ferry_overlap | 1 | [26, 101]: 1/1 | [1, 4]: 1 | 21: 1 |
| size__campsite_clean | 1 | none expected | [3, 6]: 1, [9, 11]: 1 | none |
| size__campsite_direct | 1 | [30, 31]: 1/1 | [9, 11]: 1 | none |
| size__campsite_gap | 1 | none expected | [8, 10]: 1 | none |
| size__campsite_overlap | 1 | [12, 31]: 1/1 | [9, 11]: 1 | none |
