# Evaluation of the change check (1 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-21T11:36:09)

56 specs, 56 runs scored.

Asked of the LLM, on average per run: 71 requests, 38,255 tokens of prompts and 44,802 tokens of answers. The round took 25 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | cross | direct | same | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|---|
| default | 31/32 | 12/12 | 8/8 | 3/4 | 4/4 | 4/4 | 9/24 | 20 | 0/0 | 0/0 | 9 |
| doubtful conflicts set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| without assumed facts and links | 13/32 | 0/12 | 5/8 | 0/4 | 4/4 | 4/4 | 5/24 | 8 | 0/0 | 0/0 | 1 |
| without the questions about conditions | 31/32 | 12/12 | 8/8 | 3/4 | 4/4 | 4/4 | 9/24 | 20 | 0/0 | 0/0 | 12 |
| without the questions about conditions, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| a run read as one moment, doubtful set aside | 8/32 | 0/12 | 0/8 | 0/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 6/24 | 10 | 0/0 | 0/0 | 8 |
| links that only rename not asked about, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| one example of a conflict is enough, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 1/24 | 1 | 0/0 | 0/0 | 4 |
| an example need not exclude the other rules, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 2 | 0/0 | 0/0 | 4 |
| without the question whether two rules speak of the same thing, doubtful set aside | 31/32 | 12/12 | 8/8 | 3/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| without the question whether two rules clash as they are written, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 1/24 | 1 | 0/0 | 0/0 | 4 |
| without the question whether one count is a part of another, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| without the ends of a range, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| without both of step 59, doubtful set aside | 28/32 | 10/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |
| without the questions whether a rule applies | 31/32 | 12/12 | 8/8 | 3/4 | 4/4 | 4/4 | 9/24 | 17 | 0/0 | 0/0 | 9 |
| without the questions whether a rule applies, doubtful set aside | 19/32 | 1/12 | 8/8 | 2/4 | 4/4 | 4/4 | 0/24 | 0 | 0/0 | 0/0 | 4 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 3/24 | 7 |
| doubtful findings set aside | 0/0 |  | 3/24 | 7 |
| without the questions about conditions | 0/0 |  | 3/24 | 7 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 3/24 | 7 |
| a run read as one moment, doubtful set aside | 0/0 |  | 3/24 | 7 |
| examples read as rules, doubtful set aside | 0/0 |  | 3/24 | 7 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 3/24 | 7 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 3/24 | 7 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without the ends of a range, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without both of step 59, doubtful set aside | 0/0 |  | 3/24 | 7 |
| without the questions whether a rule applies | 0/0 |  | 3/24 | 7 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 3/24 | 7 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 2 where nothing was planted.
- Labels: 56 of 56 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 71 requests, 38,255 tokens read, 44,802 tokens written (56 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| eval20__parcels_clean | 1 | nothing expected | [R2, R8]: 1, [R9, R10]: 1 | 1 | 0 | 1 |
| eval20__parcels_cross | 1 | [R2, R6]: 1/1 | [R6, R7]: 1, [R7, R9]: 1 | 0 | 0 | 2 |
| eval20__parcels_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 1 |
| eval20__parcels_twins | 1 | nothing expected | none | 0 | 0 | 1 |
| eval20__samples_clean | 1 | nothing expected | [R2, R5]: 1, [R4, R5]: 1 | 1 | 0 | 0 |
| eval20__samples_cross | 1 | [R4, R8]: 1/1 | [R4, R9]: 1 | 0 | 0 | 0 |
| eval20__samples_direct | 1 | [R3, R4]: 1/1 | none | 1 | 0 | 0 |
| eval20__samples_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval20__transfers_clean | 1 | nothing expected | [R8, R9]: 1, [R9, R10]: 1 | 1 | 0 | 1 |
| eval20__transfers_cross | 1 | [R2, R6]: 1/1 | none | 0 | 0 | 1 |
| eval20__transfers_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 0 |
| eval20__transfers_twins | 1 | nothing expected | none | 0 | 0 | 1 |
| eval20__trips_clean | 1 | nothing expected | [R9, R10]: 1 | 0 | 0 | 0 |
| eval20__trips_cross | 1 | [R2, R6]: 0/1 | [R2, R7]: 1 | 0 | 0 | 0 |
| eval20__trips_direct | 1 | [R8, R9]: 1/1 | none | 1 | 0 | 0 |
| eval20__trips_twins | 1 | nothing expected | none | 0 | 0 | 0 |
| eval21__garage_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__garage_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__garage_variant | 1 | nothing expected | [R1, R4]: 1, [R2, R4]: 1, [R4, R5]: 1 | 0 | 0 | 0 |
| eval21__irrigation_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__irrigation_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__irrigation_variant | 1 | nothing expected | none | 0 | 0 | 0 |
| eval21__library_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__library_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__library_variant | 1 | nothing expected | [R2, R4]: 1, [R4, R5]: 1 | 0 | 0 | 0 |
| eval21__pharmacy_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval21__pharmacy_same | 1 | [R2, R4]: 1/1 | none | 0 | 0 | 1 |
| eval21__pharmacy_variant | 1 | nothing expected | [R2, R4]: 1 | 0 | 0 | 0 |
| eval22__clinic_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__clinic_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__clinic_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval22__hotel_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__hotel_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__hotel_near | 1 | nothing expected | [R2, R4]: 1 | 0 | 0 | 0 |
| eval22__rental_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__rental_chain | 1 | [R1, R4]: 1/1 | [R3, R5]: 1 | 0 | 0 | 0 |
| eval22__rental_near | 1 | nothing expected | none | 0 | 0 | 0 |
| eval22__tickets_breaks | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__tickets_chain | 1 | [R1, R4]: 1/1 | none | 0 | 0 | 0 |
| eval22__tickets_near | 1 | nothing expected | [R3, R5]: 1 | 0 | 0 | 0 |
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
