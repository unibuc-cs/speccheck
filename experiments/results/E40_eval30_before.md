# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-11-29T09:54:51)

16 specs, 48 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | token | who | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| doubtful conflicts set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| without assumed facts and links | 0/24 | 0/12 | 0/12 | 0/24 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| without the questions about conditions, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| a run read as one moment, doubtful set aside | 13/24 | 2/12 | 11/12 | 3/24 | 9 | 0/0 | 0/0 | 3 |
| examples read as rules, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| links that only rename not asked about, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| one example of a conflict is enough, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| an example need not exclude the other rules, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| without the question whether two rules speak of the same thing, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |
| without the questions whether a rule applies, doubtful set aside | 14/24 | 2/12 | 12/12 | 13/24 | 37 | 0/0 | 0/0 | 3 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 0/24 | 0 |
| doubtful findings set aside | 0/0 |  | 0/24 | 0 |
| without the questions about conditions | 0/0 |  | 0/24 | 0 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 0/24 | 0 |
| a run read as one moment, doubtful set aside | 0/0 |  | 0/24 | 0 |
| examples read as rules, doubtful set aside | 0/0 |  | 0/24 | 0 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 0/24 | 0 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 0/24 | 0 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 0/24 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 0/24 | 0 |
| without the questions whether a rule applies | 0/0 |  | 0/24 | 0 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 0/24 | 0 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 48 of 48 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 153 requests, 109,373 tokens read, 74,934 tokens written (48 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| aquarium_other_token | 3 | nothing expected | [R8, R21]: 1 | 0 | 0 | 0 |
| aquarium_other_who | 3 | nothing expected | [R1, R21]: 3, [R13, R21]: 3, [R7, R21]: 3 | 0 | 0 | 0 |
| aquarium_same_token | 3 | [R8, R21]: 0/3 | none | 0 | 0 | 0 |
| aquarium_same_who | 3 | [R1, R21]: 3/3 | none | 0 | 0 | 0 |
| brewery_other_token | 3 | nothing expected | none | 0 | 0 | 0 |
| brewery_other_who | 3 | nothing expected | [R1, R21]: 3, [R13, R21]: 3, [R7, R21]: 3 | 0 | 0 | 0 |
| brewery_same_token | 3 | [R8, R21]: 2/3 | none | 0 | 0 | 0 |
| brewery_same_who | 3 | [R1, R21]: 3/3 | none | 0 | 0 | 0 |
| sawmill_other_token | 3 | nothing expected | none | 0 | 0 | 0 |
| sawmill_other_who | 3 | nothing expected | [R1, R21]: 3, [R13, R21]: 3, [R7, R21]: 3 | 0 | 0 | 0 |
| sawmill_same_token | 3 | [R8, R21]: 0/3 | none | 0 | 0 | 0 |
| sawmill_same_who | 3 | [R1, R21]: 3/3 | none | 0 | 0 | 0 |
| tramway_other_token | 3 | nothing expected | none | 0 | 0 | 0 |
| tramway_other_who | 3 | nothing expected | [R1, R21]: 3, [R13, R21]: 3, [R7, R21]: 3 | 0 | 0 | 0 |
| tramway_same_token | 3 | [R8, R21]: 0/3 | none | 0 | 0 | 0 |
| tramway_same_who | 3 | [R1, R21]: 3/3 | none | 0 | 0 | 3 |
