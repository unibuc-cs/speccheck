# Evaluation of the change check (5 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-11-29T21:53:40)

24 specs, 120 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | opposite | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 59/60 | 19/20 | 20/20 | 20/20 | 38/60 | 40 | 0/0 | 0/0 | 30 |
| doubtful conflicts set aside | 57/60 | 17/20 | 20/20 | 20/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without assumed facts and links | 29/60 | 2/20 | 7/20 | 20/20 | 3/60 | 3 | 0/0 | 0/0 | 12 |
| without the questions about conditions | 59/60 | 19/20 | 20/20 | 20/20 | 38/60 | 40 | 0/0 | 0/0 | 30 |
| without the questions about conditions, doubtful set aside | 57/60 | 17/20 | 20/20 | 20/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| a run read as one moment, doubtful set aside | 21/60 | 1/20 | 0/20 | 20/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 59/60 | 19/20 | 20/20 | 20/20 | 37/60 | 37 | 0/0 | 0/0 | 30 |
| links that only rename not asked about, doubtful set aside | 57/60 | 17/20 | 20/20 | 20/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| one example of a conflict is enough, doubtful set aside | 57/60 | 17/20 | 20/20 | 20/20 | 20/60 | 20 | 0/0 | 0/0 | 3 |
| an example need not exclude the other rules, doubtful set aside | 59/60 | 19/20 | 20/20 | 20/20 | 14/60 | 14 | 0/0 | 0/0 | 24 |
| without the question whether two rules speak of the same thing, doubtful set aside | 57/60 | 17/20 | 20/20 | 20/20 | 0/60 | 1 | 0/0 | 0/0 | 3 |
| without the question whether two rules clash as they are written, doubtful set aside | 57/60 | 17/20 | 20/20 | 20/20 | 0/60 | 1 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies | 52/60 | 16/20 | 16/20 | 20/20 | 36/60 | 36 | 0/0 | 0/0 | 30 |
| without the questions whether a rule applies, doubtful set aside | 52/60 | 16/20 | 16/20 | 20/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 27/60 | 47 |
| doubtful findings set aside | 0/0 |  | 26/60 | 46 |
| without the questions about conditions | 0/0 |  | 27/60 | 47 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 26/60 | 46 |
| a run read as one moment, doubtful set aside | 0/0 |  | 26/60 | 46 |
| examples read as rules, doubtful set aside | 0/0 |  | 26/60 | 46 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 26/60 | 46 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 26/60 | 46 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 26/60 | 46 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 26/60 | 46 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 26/60 | 46 |
| without the questions whether a rule applies | 0/0 |  | 27/60 | 47 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 26/60 | 46 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 3 where nothing was planted.
- Labels: 120 of 120 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 58 requests, 31,490 tokens read, 35,172 tokens written (120 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| bakery_apart | 5 | nothing expected | [R2, R6]: 5 | 0 | 0 | 1 |
| bakery_breaks | 5 | [R2, R6]: 5/5 | none | 5 | 0 | 1 |
| bakery_chain | 5 | [R1, R6]: 5/5 | none | 0 | 0 | 0 |
| bakery_opposite | 5 | [R6, R7]: 5/5 | none | 0 | 0 | 0 |
| bakery_pair | 5 | nothing expected | none | 5 | 0 | 0 |
| bakery_variant | 5 | nothing expected | [R5, R6]: 5 | 0 | 0 | 0 |
| cinema_apart | 5 | nothing expected | [R2, R4, R6]: 2, [R2, R6]: 3 | 2 | 0 | 4 |
| cinema_breaks | 5 | [R2, R6]: 4/5 | none | 5 | 0 | 1 |
| cinema_chain | 5 | [R1, R6]: 5/5 | [R2, R7]: 1 | 0 | 0 | 4 |
| cinema_opposite | 5 | [R6, R7]: 5/5 | none | 0 | 0 | 1 |
| cinema_pair | 5 | nothing expected | none | 5 | 0 | 0 |
| cinema_variant | 5 | nothing expected | [R5, R6]: 5 | 0 | 0 | 1 |
| tankerwash_apart | 5 | nothing expected | [R2, R6]: 5 | 0 | 0 | 2 |
| tankerwash_breaks | 5 | [R2, R6]: 5/5 | none | 5 | 0 | 4 |
| tankerwash_chain | 5 | [R1, R6]: 5/5 | [R2, R7]: 1 | 0 | 0 | 2 |
| tankerwash_opposite | 5 | [R6, R7]: 5/5 | none | 0 | 0 | 0 |
| tankerwash_pair | 5 | nothing expected | [R2, R6]: 1 | 5 | 0 | 1 |
| tankerwash_variant | 5 | nothing expected | [R5, R6]: 5 | 0 | 0 | 0 |
| tannery_apart | 5 | nothing expected | [R2, R6]: 1 | 5 | 0 | 1 |
| tannery_breaks | 5 | [R2, R6]: 5/5 | none | 5 | 0 | 4 |
| tannery_chain | 5 | [R1, R6]: 5/5 | none | 0 | 0 | 2 |
| tannery_opposite | 5 | [R6, R7]: 5/5 | none | 0 | 0 | 1 |
| tannery_pair | 5 | nothing expected | [R2, R6]: 1 | 5 | 0 | 0 |
| tannery_variant | 5 | nothing expected | [R5, R6]: 5 | 0 | 0 | 0 |
