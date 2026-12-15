# Evaluation of the change check (1 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-14T22:00:35)

227 specs, 227 runs scored.

Asked of the LLM, on average per run: 85 requests, 53,893 tokens of prompts and 49,656 tokens of answers. The round took 110 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | cross | direct | far | near | opposite | same | sum | token | who | words | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| default | 113/120 | 38/39 | 35/35 | 4/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 4/4 | 36/107 | 99 | 0/0 | 0/0 | 120 |
| doubtful conflicts set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |
| without assumed facts and links | 39/120 | 2/39 | 17/35 | 0/4 | 12/12 | 0/3 | 0/3 | 4/4 | 4/4 | 0/4 | 0/4 | 0/4 | 0/4 | 5/107 | 8 | 0/0 | 0/0 | 38 |
| without the questions about conditions | 113/120 | 38/39 | 35/35 | 4/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 4/4 | 36/107 | 99 | 0/0 | 0/0 | 120 |
| without the questions about conditions, doubtful set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |
| a run read as one moment, doubtful set aside | 27/120 | 1/39 | 0/35 | 0/4 | 7/12 | 3/3 | 3/3 | 4/4 | 4/4 | 0/4 | 1/4 | 4/4 | 0/4 | 0/107 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 110/120 | 38/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 27/107 | 35 | 0/0 | 0/0 | 117 |
| links that only rename not asked about, doubtful set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 1/107 | 1 | 0/0 | 0/0 | 65 |
| one example of a conflict is enough, doubtful set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 5/107 | 5 | 0/0 | 0/0 | 67 |
| an example need not exclude the other rules, doubtful set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 7/107 | 9 | 0/0 | 0/0 | 101 |
| without the question whether two rules speak of the same thing, doubtful set aside | 112/120 | 37/39 | 35/35 | 4/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 4/4 | 7/107 | 51 | 0/0 | 0/0 | 67 |
| without the question whether two rules clash as they are written, doubtful set aside | 109/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 0/107 | 2 | 0/0 | 0/0 | 67 |
| without the question whether one count is a part of another, doubtful set aside | 108/120 | 37/39 | 35/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 0/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |
| without the ends of a range, doubtful set aside | 104/120 | 37/39 | 35/35 | 2/4 | 8/12 | 3/3 | 3/3 | 4/4 | 4/4 | 0/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |
| without both of step 59, doubtful set aside | 104/120 | 37/39 | 35/35 | 2/4 | 8/12 | 3/3 | 3/3 | 4/4 | 4/4 | 0/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |
| without the questions whether a rule applies | 101/120 | 36/39 | 25/35 | 4/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 4/4 | 36/107 | 96 | 0/0 | 0/0 | 120 |
| without the questions whether a rule applies, doubtful set aside | 79/120 | 17/39 | 25/35 | 2/4 | 12/12 | 3/3 | 3/3 | 4/4 | 4/4 | 1/4 | 1/4 | 4/4 | 3/4 | 0/107 | 0 | 0/0 | 0/0 | 67 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 41/107 | 80 |
| doubtful findings set aside | 0/0 |  | 37/107 | 72 |
| without the questions about conditions | 0/0 |  | 41/107 | 80 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 37/107 | 72 |
| a run read as one moment, doubtful set aside | 0/0 |  | 37/107 | 72 |
| examples read as rules, doubtful set aside | 0/0 |  | 37/107 | 72 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 37/107 | 72 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 37/107 | 72 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without the ends of a range, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without both of step 59, doubtful set aside | 0/0 |  | 37/107 | 72 |
| without the questions whether a rule applies | 0/0 |  | 41/107 | 80 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 37/107 | 72 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 17 where nothing was planted.
- Labels: 227 of 227 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 85 requests, 53,893 tokens read, 49,656 tokens written (227 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| eval20__parcels_clean | 1 | nothing expected | [R9, R10]: 1 | 1 | 0 | 0 |
| eval20__parcels_cross | 1 | [R2, R6]: 1/1 | [R7, R9]: 1 | 0 | 0 | 0 |
| eval20__parcels_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 1 |
| eval20__parcels_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval20__samples_clean | 1 | nothing expected | [R4, R5]: 1 | 0 | 0 | 0 |
| eval20__samples_cross | 1 | [R4, R8]: 1/1 | none | 0 | 0 | 0 |
| eval20__samples_direct | 1 | [R3, R4]: 1/1 | none | 1 | 0 | 0 |
| eval20__samples_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval20__transfers_clean | 1 | nothing expected | [R8, R9]: 1, [R9, R10]: 1 | 1 | 0 | 1 |
| eval20__transfers_cross | 1 | [R2, R6]: 1/1 | [R2, R7]: 1, [R7, R9]: 1 | 0 | 0 | 0 |
| eval20__transfers_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 0 |
| eval20__transfers_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval20__trips_clean | 1 | nothing expected | [R9, R10]: 1 | 1 | 0 | 1 |
| eval20__trips_cross | 1 | [R2, R6]: 1/1 | [R2, R7]: 1 | 0 | 0 | 0 |
| eval20__trips_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 0 |
| eval20__trips_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval21__garage_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__garage_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__garage_variant | 1 | nothing expected | [R2, R4]: 1, [R4, R5]: 1 | 0 | 0 | 0 |
| eval21__irrigation_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__irrigation_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__irrigation_variant | 1 | nothing expected | [R2, R4]: 1, [R4, R5]: 1 | 0 | 0 | 0 |
| eval21__library_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__library_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__library_variant | 1 | nothing expected | [R2, R4]: 1, [R3, R5]: 1, [R4, R5]: 1, [R4, R6]: 1 | 0 | 0 | 1 |
| eval21__pharmacy_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__pharmacy_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__pharmacy_variant | 1 | nothing expected | [R2, R4]: 1 | 0 | 0 | 0 |
| eval22__clinic_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__clinic_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__clinic_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval22__hotel_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__hotel_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__hotel_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval22__rental_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__rental_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__rental_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval22__tickets_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__tickets_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__tickets_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval23__catering_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__catering_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__catering_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval23__loans_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__loans_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__loans_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval23__movers_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__movers_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__movers_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval23__vet_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__vet_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval23__vet_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval24__optician_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval24__optician_direct | 1 | [R2, R5]: 1/1 | none | 1 | 0 | 0 |
| eval24__optician_quiet | 1 | nothing expected | none | 1 | 0 | 0 |
| eval24__storage_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval24__storage_direct | 1 | [R2, R5]: 1/1 | none | 1 | 0 | 0 |
| eval24__storage_quiet | 1 | nothing expected | none | 1 | 0 | 0 |
| eval24__tutoring_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval24__tutoring_direct | 1 | [R2, R5]: 1/1 | none | 1 | 0 | 0 |
| eval24__tutoring_quiet | 1 | nothing expected | none | 1 | 0 | 0 |
| eval24__zoo_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 1 |
| eval24__zoo_direct | 1 | [R2, R5]: 1/1 | none | 2 | 0 | 1 |
| eval24__zoo_quiet | 1 | nothing expected | none | 1 | 0 | 1 |
| eval25__archive_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__archive_words | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval25__archive_works | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__dairy_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__dairy_words | 1 | [R1, R5]: 1/1 | [R4, R5]: 1 | 0 | 0 | 0 |
| eval25__dairy_works | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__nursery_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__nursery_words | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval25__nursery_works | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__radio_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval25__radio_words | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval25__radio_works | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__courier_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__courier_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__courier_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__courier_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__dentist_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__dentist_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__dentist_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__dentist_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__kennel_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__kennel_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__kennel_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__kennel_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__planetarium_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__planetarium_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval26__planetarium_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval26__planetarium_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__bookbinder_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__bookbinder_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__bookbinder_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__bookbinder_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__orchard_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__orchard_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__orchard_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__orchard_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__shipyard_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__shipyard_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__shipyard_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__shipyard_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__skischool_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__skischool_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval27__skischool_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval27__skischool_several | 1 | nothing expected | none | 0 | 0 | 0 |
| eval28__apiary_apart | 1 | nothing expected | [R2, R4, R6]: 1 | 1 | 0 | 1 |
| eval28__apiary_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval28__apiary_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval28__apiary_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__apiary_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__ferry_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 1 |
| eval28__ferry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval28__ferry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 1 |
| eval28__ferry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__ferry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__museum_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 1 |
| eval28__museum_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval28__museum_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval28__museum_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__museum_refused | 1 | nothing expected | [R5, R6]: 1 | 1 | 0 | 0 |
| eval28__printshop_apart | 1 | nothing expected | none | 0 | 0 | 1 |
| eval28__printshop_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval28__printshop_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval28__printshop_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval28__printshop_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval29__airport_breaks | 1 | [R26, R38]: 0/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1, [R33, R37]: 1 | 1 | 0 | 12 |
| eval29__airport_chain | 1 | [R10, R38]: 1/1 | [R12, R36]: 1, [R12, R39]: 1, [R3, R33]: 1 | 1 | 0 | 0 |
| eval29__airport_quiet | 1 | nothing expected | [R3, R33]: 1, [R33, R36]: 1 | 1 | 0 | 7 |
| eval29__airport_words_far | 1 | [R25, R38]: 1/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 0 | 0 | 13 |
| eval29__airport_words_near | 1 | [R1, R38]: 1/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 12 |
| eval29__campus_breaks | 1 | [R26, R38]: 1/1 | [R3, R33]: 1 | 1 | 0 | 0 |
| eval29__campus_chain | 1 | [R10, R38]: 1/1 | [R3, R33]: 1 | 1 | 0 | 4 |
| eval29__campus_quiet | 1 | nothing expected | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 10 |
| eval29__campus_words_far | 1 | [R25, R38]: 1/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 10 |
| eval29__campus_words_near | 1 | [R1, R38]: 1/1 | [R3, R33]: 1 | 1 | 0 | 4 |
| eval29__festival_breaks | 1 | [R26, R38]: 1/1 | [R3, R33]: 1 | 1 | 0 | 2 |
| eval29__festival_chain | 1 | [R10, R38]: 1/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 6 |
| eval29__festival_quiet | 1 | nothing expected | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 6 |
| eval29__festival_words_far | 1 | [R25, R38]: 1/1 | [R3, R33]: 1 | 1 | 0 | 0 |
| eval29__festival_words_near | 1 | [R1, R38]: 1/1 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 1 | 0 | 10 |
| eval30__aquarium_other_token | 1 | nothing expected | none | 0 | 0 | 0 |
| eval30__aquarium_other_who | 1 | nothing expected | [R1, R21]: 1, [R13, R21]: 1, [R7, R21]: 1 | 0 | 0 | 0 |
| eval30__aquarium_same_token | 1 | [R8, R21]: 0/1 | none | 0 | 0 | 0 |
| eval30__aquarium_same_who | 1 | [R1, R21]: 1/1 | none | 0 | 0 | 0 |
| eval30__brewery_other_token | 1 | nothing expected | none | 0 | 0 | 0 |
| eval30__brewery_other_who | 1 | nothing expected | [R1, R21]: 1, [R13, R21]: 1, [R7, R21]: 1 | 0 | 0 | 0 |
| eval30__brewery_same_token | 1 | [R8, R21]: 1/1 | none | 0 | 0 | 0 |
| eval30__brewery_same_who | 1 | [R1, R21]: 1/1 | none | 0 | 0 | 0 |
| eval30__sawmill_other_token | 1 | nothing expected | none | 0 | 0 | 0 |
| eval30__sawmill_other_who | 1 | nothing expected | [R1, R21]: 1, [R13, R21]: 1, [R7, R21]: 1 | 0 | 0 | 0 |
| eval30__sawmill_same_token | 1 | [R8, R21]: 0/1 | none | 0 | 0 | 0 |
| eval30__sawmill_same_who | 1 | [R1, R21]: 1/1 | none | 0 | 0 | 0 |
| eval30__tramway_other_token | 1 | nothing expected | none | 0 | 0 | 0 |
| eval30__tramway_other_who | 1 | nothing expected | [R1, R21]: 1, [R13, R21]: 1, [R7, R21]: 1 | 0 | 0 | 0 |
| eval30__tramway_same_token | 1 | [R8, R21]: 0/1 | none | 0 | 0 | 0 |
| eval30__tramway_same_who | 1 | [R1, R21]: 1/1 | none | 0 | 0 | 0 |
| eval31__foundry_apart | 1 | nothing expected | [R2, R6]: 1 | 1 | 0 | 0 |
| eval31__foundry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval31__foundry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__foundry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__foundry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__laundry_apart | 1 | nothing expected | [R2, R4, R6]: 1 | 1 | 0 | 0 |
| eval31__laundry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval31__laundry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__laundry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__laundry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__quarry_apart | 1 | nothing expected | [R2, R4, R6]: 1 | 0 | 0 | 1 |
| eval31__quarry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval31__quarry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 1 |
| eval31__quarry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__quarry_refused | 1 | nothing expected | [R5, R6]: 1 | 1 | 0 | 0 |
| eval31__theatre_apart | 1 | nothing expected | [R2, R6]: 1 | 1 | 0 | 0 |
| eval31__theatre_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval31__theatre_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 1 |
| eval31__theatre_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__theatre_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval32__bakery_apart | 1 | nothing expected | [R2, R4, R6]: 1 | 0 | 0 | 0 |
| eval32__bakery_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval32__bakery_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval32__bakery_opposite | 1 | [R6, R7]: 1/1 | none | 0 | 0 | 0 |
| eval32__bakery_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval32__bakery_variant | 1 | nothing expected | [R5, R6]: 1 | 0 | 0 | 0 |
| eval32__cinema_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 0 |
| eval32__cinema_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval32__cinema_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 1 |
| eval32__cinema_opposite | 1 | [R6, R7]: 1/1 | none | 0 | 0 | 0 |
| eval32__cinema_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval32__cinema_variant | 1 | nothing expected | [R5, R6]: 1 | 0 | 0 | 0 |
| eval32__tankerwash_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 1 |
| eval32__tankerwash_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval32__tankerwash_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval32__tankerwash_opposite | 1 | [R6, R7]: 1/1 | none | 0 | 0 | 0 |
| eval32__tankerwash_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval32__tankerwash_variant | 1 | nothing expected | [R5, R6]: 1 | 0 | 0 | 0 |
| eval32__tannery_apart | 1 | nothing expected | [R2, R6]: 1 | 1 | 0 | 0 |
| eval32__tannery_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval32__tannery_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval32__tannery_opposite | 1 | [R6, R7]: 1/1 | none | 0 | 0 | 0 |
| eval32__tannery_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval32__tannery_variant | 1 | nothing expected | [R5, R6]: 1 | 0 | 0 | 0 |
| eval33__greenhouse_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval33__greenhouse_direct | 1 | [R4, R6]: 1/1 | none | 1 | 0 | 0 |
| eval33__greenhouse_fits | 1 | nothing expected | [R5, R6]: 1 | 1 | 0 | 0 |
| eval33__greenhouse_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__greenhouse_setting | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__greenhouse_sum | 1 | [R2, R3, R6]: 0/1 | none | 0 | 0 | 0 |
| eval33__harbour_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval33__harbour_direct | 1 | [R3, R5]: 1/1 | none | 1 | 0 | 0 |
| eval33__harbour_fits | 1 | nothing expected | [R4, R5]: 1 | 1 | 0 | 0 |
| eval33__harbour_other | 1 | nothing expected | [R4, R5]: 1 | 1 | 0 | 0 |
| eval33__harbour_setting | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__harbour_sum | 1 | [R2, R5]: 1/1 | [R3, R5]: 1, [R4, R5]: 1 | 1 | 0 | 0 |
| eval33__mint_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval33__mint_direct | 1 | [R4, R6]: 1/1 | none | 1 | 0 | 0 |
| eval33__mint_fits | 1 | nothing expected | [R5, R6]: 1 | 1 | 0 | 0 |
| eval33__mint_other | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__mint_setting | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__mint_sum | 1 | [R2, R3, R6]: 0/1 | [R5, R6]: 1 | 1 | 0 | 0 |
| eval33__weaving_chain | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval33__weaving_direct | 1 | [R3, R5]: 1/1 | none | 1 | 0 | 0 |
| eval33__weaving_fits | 1 | nothing expected | none | 1 | 0 | 0 |
| eval33__weaving_other | 1 | nothing expected | none | 1 | 0 | 0 |
| eval33__weaving_setting | 1 | nothing expected | none | 0 | 0 | 0 |
| eval33__weaving_sum | 1 | [R2, R5]: 0/1 | [R4, R5]: 1 | 1 | 0 | 0 |
