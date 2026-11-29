# Evaluation of the change check (1 runs per spec, 3 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-11-29T16:31:12)

10 specs, 10 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 4/4 | 2/2 | 2/2 | 3/6 | 3 | 0/0 | 0/0 | 5 |
| doubtful conflicts set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 1/4 | 0/2 | 1/2 | 0/6 | 0 | 0/0 | 0/0 | 1 |
| without the questions about conditions | 4/4 | 2/2 | 2/2 | 3/6 | 3 | 0/0 | 0/0 | 5 |
| without the questions about conditions, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/4 | 0/2 | 0/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 4/4 | 2/2 | 2/2 | 2/6 | 2 | 0/0 | 0/0 | 5 |
| links that only rename not asked about, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 1 |
| without the question whether two rules speak of the same thing, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 3/4 | 2/2 | 1/2 | 3/6 | 3 | 0/0 | 0/0 | 5 |
| without the questions whether a rule applies, doubtful set aside | 2/4 | 1/2 | 1/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |
| 3 symbol sets, found with any, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 1 |
| 3 symbol sets, found with most, doubtful set aside | 4/4 | 2/2 | 2/2 | 0/6 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 5/6 | 7 |
| doubtful findings set aside | 0/0 |  | 4/6 | 6 |
| without the questions about conditions | 0/0 |  | 5/6 | 7 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 4/6 | 6 |
| a run read as one moment, doubtful set aside | 0/0 |  | 4/6 | 6 |
| examples read as rules, doubtful set aside | 0/0 |  | 4/6 | 6 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 4/6 | 6 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 4/6 | 6 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 4/6 | 6 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 4/6 | 6 |
| without the questions whether a rule applies | 0/0 |  | 5/6 | 7 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 4/6 | 6 |
| 3 symbol sets, found with any, doubtful set aside | 0/0 |  | 4/6 | 6 |
| 3 symbol sets, found with most, doubtful set aside | 0/0 |  | 4/6 | 6 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 10 of 10 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 188 requests, 102,058 tokens read, 115,359 tokens written (10 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| apiary_apart | 1 | nothing expected | [R2, R4, R6]: 1 | 1 | 0 | 1 |
| apiary_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| apiary_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 1 |
| apiary_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| apiary_refused | 1 | nothing expected | none | 1 | 0 | 1 |
| printshop_apart | 1 | nothing expected | [R2, R6]: 1 | 0 | 0 | 0 |
| printshop_breaks | 1 | [R2, R6]: 1/1 | none | 1 | 0 | 1 |
| printshop_chain | 1 | [R1, R6]: 1/1 | none | 0 | 0 | 0 |
| printshop_pair | 1 | nothing expected | none | 1 | 0 | 0 |
| printshop_refused | 1 | nothing expected | [R5, R6]: 1 | 1 | 0 | 0 |
