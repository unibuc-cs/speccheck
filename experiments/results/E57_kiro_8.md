# Evaluation (3 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-14T16:01:29)

3 specs, 9 runs scored.

Asked of the LLM, on average per run: 35 requests, 16,234 tokens of prompts and 19,787 tokens of answers. The round took 4 minutes, many runs at once on the server.

## By configuration

| Configuration | Planted conflicts found | direct | overlap | Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found | Ambiguity flags on clean specs | Other ambiguity flags |
|---|---|---|---|---|---|---|---|---|
| default | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| doubtful conflicts set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without step 6 (no questions, nothing checked) | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 1 |
| without step 6, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 1 |
| without checks of links and facts | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without assumed facts and links | 9/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| facts vote without the parentheses repair | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions about outcomes | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions about outcomes, doubtful set aside | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions about conditions | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions about conditions, doubtful set aside | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| a run read as one moment, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| examples read as rules, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| links that only rename not asked about, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| one example of a conflict is enough, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the ends of a range, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without both of step 59, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions whether a rule applies | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 10/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |
| pairs of rules only | 13/15 | 0/0 | 0/0 | 0/0 | 0 | 0/0 | 0 | 0 |

## Ambiguity flags and the other reading (default)

| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |
|---|---|---|---|---|
| planted | 0 | 0 | 0 | 0 |
| other | 0 | 0 | 0 | 0 |

## Gaps (default)

| Gap search | Planted gaps found | Clean runs with a gap on a covered event | Gaps on clean specs, with an event | Gaps on clean specs, all |
|---|---|---|---|---|
| over all situations (as before step 26) | 0/0 | 0/0 | 0 | 0 |
| once for each event | 0/0 | 0/0 | 0 | 0 |
| once for each event, doubtful set aside | 0/0 | 0/0 | 0 | 0 |

## By spec (default)

| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) | Ambiguity flags (rule: runs) |
|---|---|---|---|---|
| specs__auth_openspec | 3 | [1, 4]: 3/3, [3, 5]: 3/3 | none | none |
| specs__delete_property | 3 | [2, 4]: 1/3 | none | none |
| specs__order | 3 | [1, 5]: 3/3, [2, 3]: 3/3 | none | none |

# Evaluation of the change check (3 runs per spec, 8 answers per question, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-14T16:01:29)

1 specs, 3 runs scored.

Asked of the LLM, on average per run: 39 requests, 16,662 tokens of prompts and 19,491 tokens of answers. The round took 4 minutes, many runs at once on the server.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | change | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|
| default | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| doubtful conflicts set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without assumed facts and links | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the questions about conditions, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| a run read as one moment, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| examples read as rules, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| links that only rename not asked about, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| one example of a conflict is enough, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| an example need not exclude the other rules, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the question whether two rules speak of the same thing, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the question whether two rules clash as they are written, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the question whether one count is a part of another, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the ends of a range, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without both of step 59, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the questions whether a rule applies | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |
| without the questions whether a rule applies, doubtful set aside | 3/3 | 3/3 | 0/0 | 0 | 0/0 | 0/0 | 2 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default | 0/0 |  | 0/0 | 0 |
| doubtful findings set aside | 0/0 |  | 0/0 | 0 |
| without the questions about conditions | 0/0 |  | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/0 | 0 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without both of step 59, doubtful set aside | 0/0 |  | 0/0 | 0 |
| without the questions whether a rule applies | 0/0 |  | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/0 | 0 |

## Ambiguities, labels and cost (default)

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 3 of 3 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 39 requests, 16,662 tokens read, 19,491 tokens written (3 runs).

## By case (default)

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| specs__auth_change | 3 | [R3, R5]: 3/3 | none | 0 | 0 | 2 |
