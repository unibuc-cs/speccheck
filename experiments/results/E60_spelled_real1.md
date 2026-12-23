# Evaluation of the change check (5 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-23T18:45:41)

1 specs, 5 runs scored.

Asked of the LLM, on average per run: 310 requests, 407,643 tokens of prompts and 240,115 tokens of answers. The round took 18 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found |  | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|
| default | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 18 |
| doubtful conflicts set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without assumed facts and links | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 7 |
| without the questions about conditions | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 21 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 13 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 18 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 0 | 0/0 | 0/0 | 9 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/0 | 6 |
| doubtful findings set aside | 0/0 |  | 0/0 | 6 |
| without the questions about conditions | 0/0 |  | 0/0 | 6 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 6 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 6 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 6 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 6 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 6 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 6 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 6 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 6 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 1 where nothing was planted.
- Labels: 5 of 5 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 310 requests, 407,643 tokens read, 240,115 tokens written (5 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| real1__2026-10-19-fix-cli-local-date-semantics_real | 5 | nothing expected | none | 6 | 0 | 18 |
