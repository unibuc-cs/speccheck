# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-21T15:38:10)

24 specs, 120 runs scored.

Asked of the LLM, on average per run: 58 requests, 34,819 tokens of prompts and 42,319 tokens of answers. The round took 58 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | after | before | last | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default | 58/60 | 19/20 | 20/20 | 19/20 | 5/60 | 5 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 1/60 | 0/20 | 1/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 58/60 | 19/20 | 20/20 | 19/20 | 5/60 | 5 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/60 | 0/20 | 0/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 58/60 | 19/20 | 20/20 | 19/20 | 2/60 | 2 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 3/60 | 3 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 58/60 | 19/20 | 20/20 | 19/20 | 5/60 | 5 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 39/60 | 17/20 | 20/20 | 2/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |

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

- Ambiguity flags on rules of the change: 9 where nothing was planted.
- Labels: 120 of 120 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 58 requests, 34,819 tokens read, 42,319 tokens written (120 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| chocolatier_after | 5 | [R2, R6]: 5/5 | none | 0 | 0 | 0 |
| chocolatier_again | 5 | nothing expected | none | 0 | 0 | 0 |
| chocolatier_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| chocolatier_follow | 5 | nothing expected | [R3, R6]: 2 | 0 | 0 | 0 |
| chocolatier_last | 5 | [R4, R6]: 5/5 | none | 0 | 0 | 0 |
| chocolatier_same | 5 | nothing expected | none | 0 | 0 | 0 |
| lighthouse_after | 5 | [R2, R6]: 4/5 | none | 0 | 0 | 0 |
| lighthouse_again | 5 | nothing expected | none | 0 | 0 | 0 |
| lighthouse_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| lighthouse_follow | 5 | nothing expected | [R3, R6]: 2 | 0 | 0 | 0 |
| lighthouse_last | 5 | [R4, R6]: 5/5 | none | 0 | 0 | 0 |
| lighthouse_same | 5 | nothing expected | none | 0 | 0 | 0 |
| pottery_after | 5 | [R2, R6]: 5/5 | none | 0 | 0 | 0 |
| pottery_again | 5 | nothing expected | none | 0 | 0 | 0 |
| pottery_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| pottery_follow | 5 | nothing expected | none | 0 | 0 | 0 |
| pottery_last | 5 | [R4, R6]: 4/5 | none | 0 | 0 | 0 |
| pottery_same | 5 | nothing expected | none | 0 | 0 | 0 |
| winery_after | 5 | [R2, R6]: 5/5 | none | 0 | 0 | 0 |
| winery_again | 5 | nothing expected | [R3, R6]: 1 | 0 | 0 | 0 |
| winery_before | 5 | [R3, R6]: 5/5 | none | 0 | 0 | 0 |
| winery_follow | 5 | nothing expected | none | 0 | 0 | 0 |
| winery_last | 5 | [R4, R6]: 5/5 | none | 0 | 0 | 0 |
| winery_same | 5 | nothing expected | none | 0 | 0 | 0 |
