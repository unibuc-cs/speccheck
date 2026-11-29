# Evaluation of the change check (2 runs per spec, 3 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-11-29T17:06:24)

10 specs, 20 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 8/8 | 4/4 | 4/4 | 3/12 | 3 | 0/0 | 0/0 | 8 |
| doubtful conflicts set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 2/8 | 0/4 | 2/4 | 0/12 | 0 | 0/0 | 0/0 | 5 |
| without the questions about conditions | 8/8 | 4/4 | 4/4 | 3/12 | 3 | 0/0 | 0/0 | 8 |
| without the questions about conditions, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/8 | 0/4 | 0/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 8/8 | 4/4 | 4/4 | 3/12 | 3 | 0/0 | 0/0 | 8 |
| links that only rename not asked about, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 5 |
| without the question whether two rules speak of the same thing, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 8/8 | 4/4 | 4/4 | 3/12 | 3 | 0/0 | 0/0 | 8 |
| without the questions whether a rule applies, doubtful set aside | 7/8 | 3/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |
| 3 symbol sets, found with any, doubtful set aside | 8/8 | 4/4 | 4/4 | 0/12 | 1 | 0/0 | 0/0 | 2 |
| 3 symbol sets, found with most, doubtful set aside | 7/8 | 3/4 | 4/4 | 0/12 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 11/12 | 15 |
| doubtful findings set aside | 0/0 |  | 10/12 | 14 |
| without the questions about conditions | 0/0 |  | 11/12 | 15 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 10/12 | 14 |
| a run read as one moment, doubtful set aside | 0/0 |  | 10/12 | 14 |
| examples read as rules, doubtful set aside | 0/0 |  | 10/12 | 14 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 10/12 | 14 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 10/12 | 14 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 10/12 | 14 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 10/12 | 14 |
| without the questions whether a rule applies | 0/0 |  | 11/12 | 15 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 10/12 | 14 |
| 3 symbol sets, found with any, doubtful set aside | 0/0 |  | 10/12 | 14 |
| 3 symbol sets, found with most, doubtful set aside | 0/0 |  | 10/12 | 14 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 1 where nothing was planted.
- Labels: 20 of 20 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 171 requests, 96,900 tokens read, 109,932 tokens written (20 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| quarry_apart | 2 | nothing expected | [R2, R4, R6]: 1 | 1 | 0 | 1 |
| quarry_breaks | 2 | [R2, R6]: 2/2 | none | 2 | 0 | 2 |
| quarry_chain | 2 | [R1, R6]: 2/2 | none | 0 | 0 | 2 |
| quarry_pair | 2 | nothing expected | none | 2 | 0 | 0 |
| quarry_refused | 2 | nothing expected | none | 2 | 0 | 0 |
| theatre_apart | 2 | nothing expected | [R2, R4, R6]: 2 | 2 | 0 | 0 |
| theatre_breaks | 2 | [R2, R6]: 2/2 | none | 2 | 0 | 0 |
| theatre_chain | 2 | [R1, R6]: 2/2 | none | 0 | 0 | 2 |
| theatre_pair | 2 | nothing expected | none | 2 | 0 | 0 |
| theatre_refused | 2 | nothing expected | none | 2 | 0 | 1 |
