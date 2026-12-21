# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-21T15:37:04)

24 specs, 120 runs scored.

Asked of the LLM, on average per run: 54 requests, 29,601 tokens of prompts and 32,931 tokens of answers. The round took 57 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | after | before | last | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default | 30/60 | 6/20 | 18/20 | 6/20 | 20/60 | 25 | 0/0 | 0/0 | 3 |
| doubtful conflicts set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without assumed facts and links | 9/60 | 0/20 | 9/20 | 0/20 | 13/60 | 18 | 0/0 | 0/0 | 3 |
| without the questions about conditions | 30/60 | 6/20 | 18/20 | 6/20 | 20/60 | 25 | 0/0 | 0/0 | 3 |
| without the questions about conditions, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| a run read as one moment, doubtful set aside | 5/60 | 2/20 | 3/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| examples read as rules, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| links that only rename not asked about, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| one example of a conflict is enough, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| an example need not exclude the other rules, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without the question whether two rules speak of the same thing, doubtful set aside | 30/60 | 6/20 | 18/20 | 6/20 | 1/60 | 3 | 0/0 | 0/0 | 3 |
| without the question whether two rules clash as they are written, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 18/60 | 21 | 0/0 | 0/0 | 3 |
| without the question whether one count is a part of another, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without the ends of a range, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without both of step 59, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies | 30/60 | 6/20 | 18/20 | 6/20 | 20/60 | 25 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies, doubtful set aside | 24/60 | 6/20 | 18/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 3 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/60 | 0 |
| doubtful findings set aside | 0/0 |  | 0/60 | 0 |
| without the questions about conditions | 0/0 |  | 0/60 | 0 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/60 | 0 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/60 | 0 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/60 | 0 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/60 | 0 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/60 | 0 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/60 | 0 |
| without the questions whether a rule applies | 0/0 |  | 0/60 | 0 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/60 | 0 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 5 where nothing was planted.
- Labels: 120 of 120 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 54 requests, 29,601 tokens read, 32,931 tokens written (120 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| chocolatier_after | 5 | [R2, R6]: 2/5 | none | 0 | 0 | 0 |
| chocolatier_again | 5 | nothing expected | none | 0 | 0 | 3 |
| chocolatier_before | 5 | [R3, R6]: 3/5 | none | 0 | 0 | 0 |
| chocolatier_follow | 5 | nothing expected | [R3, R6]: 3 | 0 | 0 | 0 |
| chocolatier_last | 5 | [R4, R6]: 4/5 | [R3, R6]: 1 | 0 | 0 | 0 |
| chocolatier_same | 5 | nothing expected | none | 0 | 0 | 0 |
| lighthouse_after | 5 | [R2, R6]: 1/5 | none | 0 | 0 | 0 |
| lighthouse_again | 5 | nothing expected | none | 0 | 0 | 0 |
| lighthouse_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| lighthouse_follow | 5 | nothing expected | [R3, R6]: 5 | 0 | 0 | 0 |
| lighthouse_last | 5 | [R4, R6]: 0/5 | none | 0 | 0 | 0 |
| lighthouse_same | 5 | nothing expected | none | 0 | 0 | 0 |
| pottery_after | 5 | [R2, R6]: 0/5 | none | 0 | 0 | 0 |
| pottery_again | 5 | nothing expected | none | 0 | 0 | 0 |
| pottery_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| pottery_follow | 5 | nothing expected | [R3, R6]: 5 | 0 | 0 | 0 |
| pottery_last | 5 | [R4, R6]: 1/5 | none | 0 | 0 | 0 |
| pottery_same | 5 | nothing expected | none | 0 | 0 | 0 |
| winery_after | 5 | [R2, R6]: 3/5 | none | 0 | 0 | 0 |
| winery_again | 5 | nothing expected | [R2, R6]: 1, [R5, R6]: 1 | 0 | 0 | 0 |
| winery_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| winery_follow | 5 | nothing expected | [R3, R6]: 5 | 0 | 0 | 0 |
| winery_last | 5 | [R4, R6]: 1/5 | [R3, R6]: 4 | 0 | 0 | 0 |
| winery_same | 5 | nothing expected | none | 0 | 0 | 0 |
