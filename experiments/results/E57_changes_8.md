# Evaluation of the change check (1 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-15T08:37:53)

125 specs, 125 runs scored.

Asked of the LLM, on average per run: 70 requests, 35,175 tokens of prompts and 31,134 tokens of answers. The round took 42 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | direct | mixed | modified | overlap | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default | 42/43 | 9/10 | 3/3 | 18/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 39 |
| doubtful conflicts set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without assumed facts and links | 32/43 | 5/10 | 2/3 | 15/18 | 10/12 | 0/30 | 0 | 0/37 | 25/37 | 25 |
| without the questions about conditions | 42/43 | 9/10 | 3/3 | 18/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 41 |
| without the questions about conditions, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| a run read as one moment, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| examples read as rules, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| links that only rename not asked about, doubtful set aside | 40/43 | 10/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| one example of a conflict is enough, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| an example need not exclude the other rules, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without the question whether two rules speak of the same thing, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without the question whether two rules clash as they are written, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without the question whether one count is a part of another, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without the ends of a range, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without both of step 59, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |
| without the questions whether a rule applies | 42/43 | 9/10 | 3/3 | 18/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 39 |
| without the questions whether a rule applies, doubtful set aside | 39/43 | 9/10 | 3/3 | 15/18 | 12/12 | 0/30 | 3 | 0/37 | 36/37 | 37 |

## Gaps

| Configuration | Planted gaps found | gap | mixed | narrowed | removed | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|---|---|---|---|
| default | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| doubtful findings set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the questions about conditions | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the questions about conditions, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| a run read as one moment, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| examples read as rules, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| links that only rename not asked about, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| one example of a conflict is enough, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| an example need not exclude the other rules, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the question whether two rules speak of the same thing, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the question whether two rules clash as they are written, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the question whether one count is a part of another, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the ends of a range, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without both of step 59, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the questions whether a rule applies | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |
| without the questions whether a rule applies, doubtful set aside | 45/45 | 18/18 | 3/3 | 12/12 | 12/12 | 0/30 | 52 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 0 where nothing was planted; planted ambiguities found: 5/12.
- Labels: 125 of 125 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 70 requests, 35,175 tokens read, 31,134 tokens written (125 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| change_dev__allotments_ambiguity1 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__allotments_ambiguity2 | 1 | nothing expected | none | 1 | 0 | 0 |
| change_dev__allotments_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| change_dev__grants_ambiguity1 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__grants_ambiguity2 | 1 | nothing expected | none | 1 | 0 | 0 |
| change_dev__grants_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| change_dev__grants_overlap | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| change_dev__passports_ambiguity1 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__passports_ambiguity2 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__passports_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| change_dev__passports_overlap | 1 | [R3, R6]: 1/1 | none | 0 | 0 | 0 |
| change_dev__shelter_ambiguity1 | 1 | nothing expected | [R3, R4]: 1 | 0 | 0 | 0 |
| change_dev__shelter_ambiguity2 | 1 | nothing expected | [R3, R4]: 1 | 1 | 0 | 0 |
| change_dev__shelter_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| change_dev__topup_ambiguity1 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__topup_ambiguity2 | 1 | nothing expected | none | 1 | 0 | 0 |
| change_dev__topup_direct | 1 | [R4, R5]: 1/1 | none | 1 | 0 | 0 |
| change_dev__topup_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| change_dev__visitors_ambiguity1 | 1 | nothing expected | none | 0 | 0 | 0 |
| change_dev__visitors_ambiguity2 | 1 | nothing expected | none | 1 | 0 | 0 |
| change_dev__visitors_gap | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| change_dev__visitors_overlap | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval11__cinema_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__cinema_gap | 1 | gap R7: 1/1 | none | 1 | 0 | 0 |
| eval11__cinema_modified | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval11__cinema_narrowed | 1 | gap R4: 1/1 | none | 1 | 0 | 0 |
| eval11__cinema_overlap | 1 | [R6, R7]: 1/1 | none | 0 | 0 | 0 |
| eval11__conference_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__conference_direct | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval11__conference_gap | 1 | gap R5: 1/1 | none | 1 | 0 | 0 |
| eval11__conference_modified | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval11__conference_narrowed | 1 | gap R2: 1/1 | none | 1 | 0 | 0 |
| eval11__coworking_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__coworking_gap | 1 | gap R7: 1/1 | none | 1 | 0 | 0 |
| eval11__coworking_modified | 1 | [R2, R6]: 1/1 | none | 0 | 0 | 0 |
| eval11__coworking_narrowed | 1 | gap R4: 1/1 | none | 1 | 0 | 0 |
| eval11__coworking_overlap | 1 | [R4, R7]: 1/1 | none | 0 | 0 | 0 |
| eval11__foodbank_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__foodbank_gap | 1 | gap R7: 1/1 | none | 1 | 0 | 0 |
| eval11__foodbank_modified | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval11__foodbank_narrowed | 1 | gap R4: 1/1 | none | 1 | 0 | 0 |
| eval11__foodbank_overlap | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval11__marina_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__marina_direct | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| eval11__marina_gap | 1 | gap R4: 1/1 | none | 1 | 0 | 0 |
| eval11__marina_modified | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval11__marina_narrowed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval11__museum_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval11__museum_direct | 1 | [R4, R7]: 1/1 | none | 0 | 0 | 0 |
| eval11__museum_gap | 1 | gap R4: 1/1 | none | 1 | 0 | 0 |
| eval11__museum_modified | 1 | [R3, R5]: 1/1 | none | 0 | 0 | 0 |
| eval11__museum_narrowed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval13__bloodbank_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__bloodbank_modified | 1 | [R1, R9]: 1/1 | none | 0 | 0 | 1 |
| eval13__bloodbank_narrowed | 1 | gap R5: 1/1 | none | 1 | 0 | 1 |
| eval13__bloodbank_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| eval13__bloodbank_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__bloodbank_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__courses_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__courses_modified | 1 | [R1, R9]: 1/1 | none | 0 | 0 | 1 |
| eval13__courses_narrowed | 1 | gap R5: 1/1 | none | 1 | 0 | 1 |
| eval13__courses_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| eval13__courses_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__courses_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__dorm_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__dorm_modified | 1 | [R5, R6]: 1/1 | none | 0 | 0 | 1 |
| eval13__dorm_narrowed | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| eval13__dorm_removed | 1 | gap R6: 1/1 | none | 1 | 0 | 1 |
| eval13__dorm_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__dorm_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__makerspace_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__makerspace_modified | 1 | [R1, R9]: 1/1 | none | 0 | 0 | 1 |
| eval13__makerspace_narrowed | 1 | gap R5: 1/1 | none | 1 | 0 | 1 |
| eval13__makerspace_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval13__makerspace_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__makerspace_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__newsroom_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__newsroom_modified | 1 | [R1, R9]: 1/1 | none | 0 | 0 | 1 |
| eval13__newsroom_narrowed | 1 | gap R5: 1/1 | none | 1 | 0 | 1 |
| eval13__newsroom_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| eval13__newsroom_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__newsroom_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__permits_clean | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__permits_modified | 1 | [R1, R9]: 1/1 | none | 0 | 0 | 1 |
| eval13__permits_narrowed | 1 | gap R5: 1/1 | none | 1 | 0 | 1 |
| eval13__permits_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 1 |
| eval13__permits_retired | 1 | nothing expected | none | 0 | 0 | 1 |
| eval13__permits_sibling | 1 | nothing expected | none | 0 | 0 | 1 |
| eval14__brewery_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__brewery_direct | 1 | [R3, R4]: 0/1 | none | 0 | 0 | 0 |
| eval14__brewery_gap | 1 | gap R8: 1/1 | none | 1 | 0 | 0 |
| eval14__brewery_modified | 1 | [R1, R7]: 1/1 | none | 0 | 0 | 0 |
| eval14__brewery_overlap | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__brewery_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval14__climbing_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__climbing_direct | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| eval14__climbing_gap | 1 | gap R8: 1/1 | none | 1 | 0 | 0 |
| eval14__climbing_modified | 1 | [R1, R7]: 1/1 | none | 0 | 0 | 0 |
| eval14__climbing_overlap | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__climbing_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval14__drivingschool_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__drivingschool_direct | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| eval14__drivingschool_gap | 1 | gap R8: 1/1 | none | 1 | 0 | 0 |
| eval14__drivingschool_modified | 1 | [R1, R7]: 1/1 | [R3, R7]: 1 | 0 | 0 | 0 |
| eval14__drivingschool_overlap | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__drivingschool_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval14__florist_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__florist_direct | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| eval14__florist_gap | 1 | gap R8: 1/1 | none | 1 | 0 | 0 |
| eval14__florist_modified | 1 | [R1, R7]: 1/1 | none | 0 | 0 | 0 |
| eval14__florist_overlap | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__florist_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval14__musicschool_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__musicschool_direct | 1 | [R3, R4]: 1/1 | none | 0 | 0 | 0 |
| eval14__musicschool_gap | 1 | gap R8: 1/1 | none | 1 | 0 | 0 |
| eval14__musicschool_modified | 1 | [R1, R7]: 1/1 | none | 0 | 0 | 0 |
| eval14__musicschool_overlap | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__musicschool_removed | 1 | gap R1: 1/1 | none | 1 | 0 | 0 |
| eval14__tennis_clean | 1 | nothing expected | none | 0 | 0 | 0 |
| eval14__tennis_direct | 1 | [R7, R8]: 1/1 | none | 1 | 0 | 1 |
| eval14__tennis_gap | 1 | gap R5: 1/1 | none | 1 | 0 | 0 |
| eval14__tennis_modified | 1 | [R4, R5]: 1/1 | none | 0 | 0 | 0 |
| eval14__tennis_overlap | 1 | [R1, R8]: 1/1 | none | 0 | 0 | 0 |
| eval14__tennis_removed | 1 | gap R5: 1/1 | none | 1 | 0 | 0 |
| mixed__marathon_mixed | 1 | [R1, R22]: 1/1, [R16, R21]: 1/1, [R3, R7]: 1/1, gap R11: 1/1, gap R12: 1/1, gap R15: 1/1 | none | 3 | 0 | 2 |
