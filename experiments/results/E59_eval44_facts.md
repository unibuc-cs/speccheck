# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-22T01:29:37)

24 specs, 120 runs scored.

Asked of the LLM, on average per run: 56 requests, 33,024 tokens of prompts and 40,217 tokens of answers. The round took 59 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | after | before | last | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default | 36/60 | 10/20 | 20/20 | 6/20 | 6/60 | 9 | 0/0 | 0/0 | 5 |
| doubtful conflicts set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| without assumed facts and links | 0/60 | 0/20 | 0/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 36/60 | 10/20 | 20/20 | 6/20 | 6/60 | 9 | 0/0 | 0/0 | 5 |
| without the questions about conditions, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| a run read as one moment, doubtful set aside | 1/60 | 0/20 | 1/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| links that only rename not asked about, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 2 | 0/0 | 0/0 | 5 |
| one example of a conflict is enough, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| an example need not exclude the other rules, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| without the question whether two rules speak of the same thing, doubtful set aside | 36/60 | 10/20 | 20/20 | 6/20 | 3/60 | 3 | 0/0 | 0/0 | 5 |
| without the question whether two rules clash as they are written, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 4/60 | 7 | 0/0 | 0/0 | 5 |
| without the question whether one count is a part of another, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| without the ends of a range, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| without both of step 59, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |
| without the questions whether a rule applies | 36/60 | 10/20 | 20/20 | 6/20 | 6/60 | 9 | 0/0 | 0/0 | 5 |
| without the questions whether a rule applies, doubtful set aside | 30/60 | 10/20 | 19/20 | 1/20 | 1/60 | 1 | 0/0 | 0/0 | 5 |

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

- Ambiguity flags on rules of the change: 6 where nothing was planted.
- Labels: 120 of 120 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 56 requests, 33,024 tokens read, 40,217 tokens written (120 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| forge_after | 5 | [R2, R6]: 0/5 | none | 0 | 0 | 0 |
| forge_again | 5 | nothing expected | none | 0 | 0 | 0 |
| forge_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| forge_follow | 5 | nothing expected | none | 0 | 0 | 0 |
| forge_last | 5 | [R4, R6]: 0/5 | none | 0 | 0 | 0 |
| forge_same | 5 | nothing expected | none | 0 | 0 | 0 |
| papermill_after | 5 | [R2, R6]: 5/5 | none | 0 | 0 | 1 |
| papermill_again | 5 | nothing expected | [R1, R6]: 1 | 0 | 0 | 2 |
| papermill_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 1 |
| papermill_follow | 5 | nothing expected | [R3, R6]: 4 | 0 | 0 | 0 |
| papermill_last | 5 | [R4, R6]: 1/5 | [R3, R6]: 3 | 0 | 0 | 1 |
| papermill_same | 5 | nothing expected | none | 0 | 0 | 0 |
| roastery_after | 5 | [R2, R6]: 5/5 | none | 0 | 0 | 0 |
| roastery_again | 5 | nothing expected | none | 0 | 0 | 0 |
| roastery_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| roastery_follow | 5 | nothing expected | [R3, R6]: 1 | 0 | 0 | 0 |
| roastery_last | 5 | [R4, R6]: 0/5 | none | 0 | 0 | 0 |
| roastery_same | 5 | nothing expected | none | 0 | 0 | 0 |
| teaworks_after | 5 | [R2, R6]: 0/5 | none | 0 | 0 | 0 |
| teaworks_again | 5 | nothing expected | none | 0 | 0 | 0 |
| teaworks_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| teaworks_follow | 5 | nothing expected | none | 0 | 0 | 0 |
| teaworks_last | 5 | [R4, R6]: 5/5 | none | 0 | 0 | 0 |
| teaworks_same | 5 | nothing expected | none | 0 | 0 | 0 |
