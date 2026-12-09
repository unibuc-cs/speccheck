# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen4-35B-A3B-FP8, 2026-12-09T14:09:56)

24 specs, 72 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | chain | direct | sum | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 27/36 | 10/12 | 12/12 | 5/12 | 8/36 | 16 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 14/36 | 2/12 | 12/12 | 0/12 | 0/36 | 0 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 27/36 | 10/12 | 12/12 | 5/12 | 8/36 | 16 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 1/36 | 0/12 | 1/12 | 0/12 | 0/36 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 6/36 | 14 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 27/36 | 10/12 | 12/12 | 5/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 10/36 | 10/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 10/36 | 10/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 22/36 | 5/12 | 12/12 | 5/12 | 8/36 | 15 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 22/36 | 5/12 | 12/12 | 5/12 | 0/36 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 19/36 | 40 |
| doubtful findings set aside | 0/0 |  | 19/36 | 40 |
| without the questions about conditions | 0/0 |  | 19/36 | 40 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 19/36 | 40 |
| a run read as one moment, doubtful set aside | 0/0 |  | 19/36 | 40 |
| examples read as rules, doubtful set aside | 0/0 |  | 19/36 | 40 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 19/36 | 40 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 19/36 | 40 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without the ends of a range, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without both of step 59, doubtful set aside | 0/0 |  | 19/36 | 40 |
| without the questions whether a rule applies | 0/0 |  | 19/36 | 40 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 19/36 | 40 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 26 where nothing was planted.
- Labels: 72 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 57 requests, 29,692 tokens read, 31,278 tokens written (72 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| greenhouse_chain | 3 | [R1, R6]: 3/3 | none | 0 | 0 | 0 |
| greenhouse_direct | 3 | [R4, R6]: 3/3 | none | 3 | 0 | 0 |
| greenhouse_fits | 3 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_other | 3 | nothing expected | none | 2 | 0 | 0 |
| greenhouse_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_sum | 3 | [R2, R3, R6]: 2/3 | [R5, R6]: 2 | 2 | 0 | 0 |
| harbour_chain | 3 | [R1, R5]: 2/3 | none | 0 | 0 | 0 |
| harbour_direct | 3 | [R3, R5]: 3/3 | none | 3 | 0 | 0 |
| harbour_fits | 3 | nothing expected | [R4, R5]: 1 | 2 | 0 | 0 |
| harbour_other | 3 | nothing expected | none | 3 | 0 | 0 |
| harbour_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| harbour_sum | 3 | [R2, R5]: 0/3 | none | 1 | 0 | 0 |
| mint_chain | 3 | [R1, R6]: 3/3 | none | 0 | 0 | 0 |
| mint_direct | 3 | [R4, R6]: 3/3 | none | 3 | 0 | 0 |
| mint_fits | 3 | nothing expected | [R5, R6]: 3 | 3 | 0 | 0 |
| mint_other | 3 | nothing expected | [R5, R6]: 1 | 3 | 0 | 0 |
| mint_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| mint_sum | 3 | [R2, R3, R6]: 2/3 | [R5, R6]: 2 | 3 | 0 | 0 |
| weaving_chain | 3 | [R1, R5]: 2/3 | [R1, R5, R7]: 1 | 0 | 0 | 0 |
| weaving_direct | 3 | [R3, R5]: 3/3 | none | 3 | 0 | 0 |
| weaving_fits | 3 | nothing expected | [R4, R5]: 3 | 3 | 0 | 0 |
| weaving_other | 3 | nothing expected | none | 3 | 0 | 0 |
| weaving_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| weaving_sum | 3 | [R2, R5]: 1/3 | [R4, R5]: 3 | 3 | 0 | 0 |
