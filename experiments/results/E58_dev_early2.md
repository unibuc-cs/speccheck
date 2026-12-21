# Evaluation of the change check (1 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-21T11:51:30)

60 specs, 60 runs scored.

Asked of the LLM, on average per run: 62 requests, 34,153 tokens of prompts and 39,340 tokens of answers. The round took 26 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | direct | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default | 30/32 | 14/16 | 12/12 | 4/4 | 2/28 | 4 | 0/0 | 0/0 | 5 |
| doubtful conflicts set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without assumed facts and links | 14/32 | 0/16 | 10/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 30/32 | 14/16 | 12/12 | 4/4 | 2/28 | 4 | 0/0 | 0/0 | 5 |
| without the questions about conditions, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| a run read as one moment, doubtful set aside | 1/32 | 0/16 | 0/12 | 1/4 | 0/28 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 2/28 | 4 | 0/0 | 0/0 | 5 |
| links that only rename not asked about, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| one example of a conflict is enough, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| an example need not exclude the other rules, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 2/28 | 2 | 0/0 | 0/0 | 3 |
| without the question whether two rules speak of the same thing, doubtful set aside | 30/32 | 14/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without the question whether two rules clash as they are written, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without the question whether one count is a part of another, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without the ends of a range, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without both of step 59, doubtful set aside | 29/32 | 13/16 | 12/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |
| without the questions whether a rule applies | 29/32 | 14/16 | 11/12 | 4/4 | 2/28 | 5 | 0/0 | 0/0 | 5 |
| without the questions whether a rule applies, doubtful set aside | 17/32 | 2/16 | 11/12 | 4/4 | 0/28 | 0 | 0/0 | 0/0 | 1 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 11/28 | 18 |
| doubtful findings set aside | 0/0 |  | 6/28 | 8 |
| without the questions about conditions | 0/0 |  | 11/28 | 18 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 6/28 | 8 |
| a run read as one moment, doubtful set aside | 0/0 |  | 6/28 | 8 |
| examples read as rules, doubtful set aside | 0/0 |  | 6/28 | 8 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 6/28 | 8 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 6/28 | 8 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without the ends of a range, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without both of step 59, doubtful set aside | 0/0 |  | 6/28 | 8 |
| without the questions whether a rule applies | 0/0 |  | 11/28 | 18 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 6/28 | 8 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 3 where nothing was planted.
- Labels: 60 of 60 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 62 requests, 34,153 tokens read, 39,340 tokens written (60 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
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
| eval23__vet_chain | 1 | [R1, R4]: 1/1 | [R3, R5]: 1 | 0 | 0 | 0 |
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
| eval24__zoo_breaks | 1 | [R1, R5]: 1/1 | none | 0 | 0 | 0 |
| eval24__zoo_direct | 1 | [R2, R5]: 1/1 | none | 1 | 0 | 1 |
| eval24__zoo_quiet | 1 | nothing expected | none | 1 | 0 | 1 |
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
| eval31__foundry_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 0 |
| eval31__foundry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| eval31__foundry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__foundry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__foundry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__laundry_apart | 1 | nothing expected | none | 0 | 0 | 0 |
| eval31__laundry_breaks | 1 | [R2, R6]: 0/1 | none | 0 | 0 | 0 |
| eval31__laundry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__laundry_pair | 1 | nothing expected | none | 0 | 0 | 0 |
| eval31__laundry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__quarry_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 1 |
| eval31__quarry_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 0 |
| eval31__quarry_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__quarry_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__quarry_refused | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__theatre_apart | 1 | nothing expected | none | 0 | 0 | 0 |
| eval31__theatre_breaks | 1 | [R2, R6]: 0/1 | [R2, R4, R6]: 1 | 1 | 0 | 0 |
| eval31__theatre_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| eval31__theatre_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| eval31__theatre_refused | 1 | nothing expected | none | 1 | 0 | 1 |
