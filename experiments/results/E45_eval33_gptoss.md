# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model openai/gpt-oss-120b, 2026-12-03T10:46:24)

24 specs, 62 runs scored, 10 failed.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | chain | direct | sum | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 25/33 | 12/12 | 11/12 | 2/9 | 8/29 | 17 | 0/0 | 0/0 | 1 |
| doubtful conflicts set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 11/33 | 0/12 | 11/12 | 0/9 | 3/29 | 7 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 25/33 | 12/12 | 11/12 | 2/9 | 8/29 | 17 | 0/0 | 0/0 | 1 |
| without the questions about conditions, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/33 | 0/12 | 0/12 | 0/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 8/29 | 17 | 0/0 | 0/0 | 1 |
| links that only rename not asked about, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 24/33 | 12/12 | 11/12 | 1/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 12/33 | 12/12 | 0/12 | 0/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 12/33 | 12/12 | 0/12 | 0/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 25/33 | 12/12 | 11/12 | 2/9 | 8/29 | 17 | 0/0 | 0/0 | 1 |
| without the questions whether a rule applies, doubtful set aside | 25/33 | 12/12 | 11/12 | 2/9 | 0/29 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 17/29 | 38 |
| doubtful findings set aside | 0/0 |  | 8/29 | 16 |
| without the questions about conditions | 0/0 |  | 17/29 | 38 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 8/29 | 16 |
| a run read as one moment, doubtful set aside | 0/0 |  | 8/29 | 16 |
| examples read as rules, doubtful set aside | 0/0 |  | 8/29 | 16 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 8/29 | 16 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 8/29 | 16 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without the ends of a range, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without both of step 59, doubtful set aside | 0/0 |  | 8/29 | 16 |
| without the questions whether a rule applies | 0/0 |  | 17/29 | 38 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 8/29 | 16 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 0 where nothing was planted.
- Labels: 62 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 71 requests, 37,798 tokens read, 124,560 tokens written (62 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| greenhouse_chain | 3 | [R1, R6]: 3/3 | none | 0 | 0 | 0 |
| greenhouse_direct | 3 | [R4, R6]: 3/3 | none | 3 | 0 | 0 |
| greenhouse_fits | 3 | nothing expected | [R5, R6]: 3 | 3 | 0 | 0 |
| greenhouse_other | 2 | nothing expected | none | 2 | 0 | 0 |
| greenhouse_setting | 1 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_sum | 3 | [R2, R3, R6]: 0/3 | [R5, R6]: 3 | 3 | 0 | 0 |
| harbour_chain | 3 | [R1, R5]: 3/3 | none | 0 | 0 | 1 |
| harbour_direct | 3 | [R3, R5]: 3/3 | none | 3 | 0 | 0 |
| harbour_fits | 0 | nothing expected | none | 0 | 0 | 0 |
| harbour_other | 3 | nothing expected | none | 3 | 0 | 0 |
| harbour_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| harbour_sum | 3 | [R2, R5]: 1/3 | [R4, R5]: 3 | 3 | 0 | 0 |
| mint_chain | 3 | [R1, R6]: 3/3 | none | 0 | 0 | 0 |
| mint_direct | 3 | [R4, R6]: 2/3 | none | 3 | 0 | 0 |
| mint_fits | 2 | nothing expected | [R5, R6]: 2 | 2 | 0 | 0 |
| mint_other | 3 | nothing expected | none | 2 | 0 | 0 |
| mint_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| mint_sum | 1 | [R2, R3, R6]: 1/1 | [R5, R6]: 1 | 1 | 0 | 0 |
| weaving_chain | 3 | [R1, R5]: 3/3 | none | 0 | 0 | 0 |
| weaving_direct | 3 | [R3, R5]: 3/3 | none | 3 | 0 | 0 |
| weaving_fits | 3 | nothing expected | [R4, R5]: 3 | 3 | 0 | 0 |
| weaving_other | 3 | nothing expected | none | 2 | 0 | 0 |
| weaving_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| weaving_sum | 2 | [R2, R5]: 0/2 | [R4, R5]: 2 | 2 | 0 | 0 |
