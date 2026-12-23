# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-23T17:50:43)

3 specs, 15 runs scored.

Asked of the LLM, on average per run: 144 requests, 189,355 tokens of prompts and 108,992 tokens of answers. The round took 21 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | planted | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|
| default | 5/5 | 5/5 | 0/0 | 17 | 0/0 | 0/0 | 23 |
| doubtful conflicts set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without assumed facts and links | 5/5 | 5/5 | 0/0 | 17 | 0/0 | 0/0 | 10 |
| without the questions about conditions | 5/5 | 5/5 | 0/0 | 17 | 0/0 | 0/0 | 25 |
| without the questions about conditions, doubtful set aside | 5/5 | 5/5 | 0/0 | 10 | 0/0 | 0/0 | 25 |
| a run read as one moment, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| examples read as rules, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| links that only rename not asked about, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| one example of a conflict is enough, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| an example need not exclude the other rules, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without the question whether two rules speak of the same thing, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without the question whether two rules clash as they are written, doubtful set aside | 5/5 | 5/5 | 0/0 | 7 | 0/0 | 0/0 | 21 |
| without the question whether one count is a part of another, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without the ends of a range, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without both of step 59, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without the questions whether a rule applies | 5/5 | 5/5 | 0/0 | 17 | 0/0 | 0/0 | 23 |
| without the questions whether a rule applies, doubtful set aside | 5/5 | 5/5 | 0/0 | 0 | 0/0 | 0/0 | 21 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/0 | 19 |
| doubtful findings set aside | 0/0 |  | 0/0 | 19 |
| without the questions about conditions | 0/0 |  | 0/0 | 19 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 19 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 19 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 19 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 19 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 19 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 19 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 19 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 19 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 55 where nothing was planted.
- Labels: 15 of 15 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 144 requests, 189,355 tokens read, 108,992 tokens written (15 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| real1__2026-10-19-fix-cli-local-date-semantics_real | 5 | nothing expected | none | 5 | 0 | 23 |
| real4__2025-12-25-add-change-manager_planted | 5 | [R2, R15]: 5/5 | [R5, R11]: 2, [R6, R11]: 3, [R7, R11]: 3 | 6 | 0 | 0 |
| real4__2025-12-25-add-change-manager_real | 5 | nothing expected | [R5, R11]: 1, [R5, R12]: 1, [R5, R13]: 1, [R6, R11]: 1, [R6, R12]: 1, [R6, R13]: 1, [R7, R11]: 1, [R7, R12]: 1, [R7, R13]: 1 | 8 | 0 | 0 |
