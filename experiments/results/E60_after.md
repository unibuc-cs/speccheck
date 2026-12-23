# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-23T17:47:06)

3 specs, 15 runs scored.

Asked of the LLM, on average per run: 156 requests, 211,431 tokens of prompts and 111,418 tokens of answers. The round took 18 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | planted | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|
| default | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 17 |
| doubtful conflicts set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without assumed facts and links | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 18 |
| without the questions about conditions, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 17 |
| a run read as one moment, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| examples read as rules, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| links that only rename not asked about, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| one example of a conflict is enough, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| an example need not exclude the other rules, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without the question whether two rules speak of the same thing, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without the question whether two rules clash as they are written, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without the question whether one count is a part of another, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without the ends of a range, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without both of step 59, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |
| without the questions whether a rule applies | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 17 |
| without the questions whether a rule applies, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 16 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/0 | 27 |
| doubtful findings set aside | 0/0 |  | 0/0 | 27 |
| without the questions about conditions | 0/0 |  | 0/0 | 27 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 27 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 27 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 27 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 27 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 27 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 27 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 27 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 27 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 20 where nothing was planted.
- Labels: 15 of 15 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 156 requests, 211,431 tokens read, 111,418 tokens written (15 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| real1__2026-10-19-fix-cli-local-date-semantics_real | 5 | nothing expected | none | 7 | 0 | 17 |
| real4__2025-12-25-add-change-manager_planted | 5 | [R2, R15]: 5/5 | none | 10 | 0 | 0 |
| real4__2025-12-25-add-change-manager_real | 5 | nothing expected | none | 10 | 0 | 0 |
