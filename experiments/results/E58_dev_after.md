# Evaluation of the change check (3 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-21T11:11:56)

18 specs, 54 runs scored.

Asked of the LLM, on average per run: 60 requests, 34,974 tokens of prompts and 41,766 tokens of answers. The round took 21 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | after | before | last | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default | 25/27 | 9/9 | 9/9 | 7/9 | 4/27 | 4 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 0/27 | 0/9 | 0/9 | 0/9 | 1/27 | 1 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 25/27 | 9/9 | 9/9 | 7/9 | 4/27 | 4 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 1/27 | 1/9 | 0/9 | 0/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 1/27 | 1 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 25/27 | 9/9 | 9/9 | 7/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 4/27 | 4 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 25/27 | 9/9 | 9/9 | 7/9 | 4/27 | 4 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 21/27 | 9/9 | 8/9 | 4/9 | 0/27 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/27 | 0 |
| doubtful findings set aside | 0/0 |  | 0/27 | 0 |
| without the questions about conditions | 0/0 |  | 0/27 | 0 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/27 | 0 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/27 | 0 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/27 | 0 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/27 | 0 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/27 | 0 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/27 | 0 |
| without the questions whether a rule applies | 0/0 |  | 0/27 | 0 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/27 | 0 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 54 of 54 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 60 requests, 34,974 tokens read, 41,766 tokens written (54 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| glassworks_after | 3 | [R2, R6]: 3/3 | none | 0 | 0 | 0 |
| glassworks_again | 3 | nothing expected | none | 0 | 0 | 0 |
| glassworks_before | 3 | [R3, R6]: 3/3 | none | 0 | 0 | 0 |
| glassworks_follow | 3 | nothing expected | [R3, R6]: 2 | 0 | 0 | 0 |
| glassworks_last | 3 | [R4, R6]: 3/3 | none | 0 | 0 | 0 |
| glassworks_same | 3 | nothing expected | none | 0 | 0 | 0 |
| pages_after | 3 | [R2, R6]: 3/3 | none | 0 | 0 | 0 |
| pages_again | 3 | nothing expected | none | 0 | 0 | 0 |
| pages_before | 3 | [R3, R6]: 3/3 | none | 0 | 0 | 0 |
| pages_follow | 3 | nothing expected | [R3, R6]: 2 | 0 | 0 | 0 |
| pages_last | 3 | [R4, R6]: 3/3 | none | 0 | 0 | 0 |
| pages_same | 3 | nothing expected | none | 0 | 0 | 0 |
| ropewalk_after | 3 | [R2, R6]: 3/3 | none | 0 | 0 | 0 |
| ropewalk_again | 3 | nothing expected | none | 0 | 0 | 0 |
| ropewalk_before | 3 | [R3, R6]: 3/3 | none | 0 | 0 | 0 |
| ropewalk_follow | 3 | nothing expected | none | 0 | 0 | 0 |
| ropewalk_last | 3 | [R4, R6]: 1/3 | none | 0 | 0 | 0 |
| ropewalk_same | 3 | nothing expected | none | 0 | 0 | 0 |
