# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-11-28T23:15:35)

15 specs, 45 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | breaks | chain | far | near | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 86 | 0/0 | 0/0 | 192 |
| doubtful conflicts set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 79 | 0/0 | 0/0 | 94 |
| without assumed facts and links | 1/36 | 0/9 | 1/9 | 0/9 | 0/9 | 1/9 | 30 | 0/0 | 0/0 | 131 |
| without the questions about conditions | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 86 | 0/0 | 0/0 | 192 |
| without the questions about conditions, doubtful set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 79 | 0/0 | 0/0 | 94 |
| a run read as one moment, doubtful set aside | 18/36 | 0/9 | 0/9 | 9/9 | 9/9 | 0/9 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 86 | 0/0 | 0/0 | 190 |
| links that only rename not asked about, doubtful set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 79 | 0/0 | 0/0 | 94 |
| one example of a conflict is enough, doubtful set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 79 | 0/0 | 0/0 | 94 |
| an example need not exclude the other rules, doubtful set aside | 35/36 | 8/9 | 9/9 | 9/9 | 9/9 | 9/9 | 82 | 0/0 | 0/0 | 148 |
| without the questions whether a rule applies | 30/36 | 8/9 | 4/9 | 9/9 | 9/9 | 9/9 | 89 | 0/0 | 0/0 | 193 |
| without the questions whether a rule applies, doubtful set aside | 22/36 | 0/9 | 4/9 | 9/9 | 9/9 | 9/9 | 78 | 0/0 | 0/0 | 95 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 8/9 | 35 |
| doubtful findings set aside | 0/0 |  | 8/9 | 34 |
| without the questions about conditions | 0/0 |  | 8/9 | 35 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 8/9 | 34 |
| a run read as one moment, doubtful set aside | 0/0 |  | 8/9 | 34 |
| examples read as rules, doubtful set aside | 0/0 |  | 8/9 | 34 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 8/9 | 34 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 8/9 | 34 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 8/9 | 34 |
| without the questions whether a rule applies | 0/0 |  | 8/9 | 35 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 8/9 | 34 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 16 where nothing was planted.
- Labels: 45 of 45 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 289 requests, 265,712 tokens read, 178,663 tokens written (45 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| airport_breaks | 3 | [R26, R38]: 2/3 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R28, R38]: 2, [R3, R33]: 3, [R33, R37]: 1 | 0 | 0 | 15 |
| airport_chain | 3 | [R10, R38]: 3/3 | [R3, R33]: 3 | 1 | 0 | 6 |
| airport_quiet | 3 | nothing expected | [R11, R33]: 3, [R19, R33]: 3, [R27, R33]: 3, [R3, R33]: 3 | 2 | 0 | 36 |
| airport_words_far | 3 | [R25, R38]: 3/3 | [R11, R33]: 2, [R19, R33]: 2, [R27, R33]: 2, [R3, R33]: 3, [R33, R36]: 1 | 1 | 0 | 30 |
| airport_words_near | 3 | [R1, R38]: 3/3 | [R3, R33]: 3 | 0 | 0 | 10 |
| campus_breaks | 3 | [R26, R38]: 3/3 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R28, R38]: 3, [R3, R33]: 3 | 3 | 0 | 18 |
| campus_chain | 3 | [R10, R38]: 3/3 | [R3, R33]: 3 | 3 | 0 | 12 |
| campus_quiet | 3 | nothing expected | [R3, R33]: 3 | 3 | 0 | 8 |
| campus_words_far | 3 | [R25, R38]: 3/3 | [R11, R33]: 3, [R19, R33]: 3, [R27, R33]: 3, [R3, R33]: 3 | 3 | 0 | 18 |
| campus_words_near | 3 | [R1, R38]: 3/3 | [R3, R33]: 3 | 3 | 0 | 7 |
| festival_breaks | 3 | [R26, R38]: 3/3 | [R3, R33]: 2 | 4 | 0 | 2 |
| festival_chain | 3 | [R10, R38]: 3/3 | [R12, R39]: 1, [R3, R33]: 3 | 3 | 0 | 4 |
| festival_quiet | 3 | nothing expected | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 3 | 3 | 0 | 7 |
| festival_words_far | 3 | [R25, R38]: 3/3 | [R3, R33]: 3 | 3 | 0 | 1 |
| festival_words_near | 3 | [R1, R38]: 3/3 | [R11, R33]: 1, [R19, R33]: 1, [R27, R33]: 1, [R3, R33]: 1 | 3 | 0 | 18 |
