# Evaluation of the change check (5 runs per spec, 1 symbol sets per run, temperature 0.7, model Qwen/Qwen3.8-27B-FP8, 2026-12-01T19:57:56)

24 specs, 120 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | chain | direct | sum | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 52/60 | 20/20 | 18/20 | 14/20 | 15/60 | 40 | 0/0 | 0/0 | 0 |
| doubtful conflicts set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without assumed facts and links | 23/60 | 5/20 | 18/20 | 0/20 | 3/60 | 4 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 52/60 | 20/20 | 18/20 | 14/20 | 15/60 | 40 | 0/0 | 0/0 | 0 |
| without the questions about conditions, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| a run read as one moment, doubtful set aside | 0/60 | 0/20 | 0/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| examples read as rules, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 15/60 | 29 | 0/0 | 0/0 | 0 |
| links that only rename not asked about, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| one example of a conflict is enough, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| an example need not exclude the other rules, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules speak of the same thing, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the question whether two rules clash as they are written, doubtful set aside | 52/60 | 20/20 | 18/20 | 14/20 | 4/60 | 11 | 0/0 | 0/0 | 0 |
| without the question whether one count is a part of another, doubtful set aside | 41/60 | 20/20 | 18/20 | 3/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the ends of a range, doubtful set aside | 20/60 | 20/20 | 0/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without both of step 59, doubtful set aside | 20/60 | 20/20 | 0/20 | 0/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies | 42/60 | 10/20 | 18/20 | 14/20 | 15/60 | 40 | 0/0 | 0/0 | 0 |
| without the questions whether a rule applies, doubtful set aside | 42/60 | 10/20 | 18/20 | 14/20 | 0/60 | 0 | 0/0 | 0/0 | 0 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 31/60 | 65 |
| doubtful findings set aside | 0/0 |  | 31/60 | 65 |
| without the questions about conditions | 0/0 |  | 31/60 | 65 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 31/60 | 65 |
| a run read as one moment, doubtful set aside | 0/0 |  | 31/60 | 65 |
| examples read as rules, doubtful set aside | 0/0 |  | 31/60 | 65 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 31/60 | 65 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 31/60 | 65 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without the ends of a range, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without both of step 59, doubtful set aside | 0/0 |  | 31/60 | 65 |
| without the questions whether a rule applies | 0/0 |  | 31/60 | 65 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 31/60 | 65 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 30 where nothing was planted.
- Labels: 120 of 120 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 58 requests, 29,330 tokens read, 30,100 tokens written (120 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| greenhouse_chain | 5 | [R1, R6]: 5/5 | none | 0 | 0 | 0 |
| greenhouse_direct | 5 | [R4, R6]: 3/5 | none | 3 | 0 | 0 |
| greenhouse_fits | 5 | nothing expected | [R5, R6]: 2 | 2 | 0 | 0 |
| greenhouse_other | 5 | nothing expected | none | 1 | 0 | 0 |
| greenhouse_setting | 5 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_sum | 5 | [R2, R3, R6]: 1/5 | [R5, R6]: 1 | 1 | 0 | 0 |
| harbour_chain | 5 | [R1, R5]: 5/5 | none | 0 | 0 | 0 |
| harbour_direct | 5 | [R3, R5]: 5/5 | none | 5 | 0 | 0 |
| harbour_fits | 5 | nothing expected | [R2, R5]: 3, [R3, R5]: 4, [R4, R5]: 5 | 5 | 0 | 0 |
| harbour_other | 5 | nothing expected | none | 5 | 0 | 0 |
| harbour_setting | 5 | nothing expected | none | 0 | 0 | 0 |
| harbour_sum | 5 | [R2, R5]: 5/5 | [R3, R5]: 4, [R4, R5]: 5 | 5 | 0 | 0 |
| mint_chain | 5 | [R1, R6]: 5/5 | none | 0 | 0 | 0 |
| mint_direct | 5 | [R4, R6]: 5/5 | none | 5 | 0 | 0 |
| mint_fits | 5 | nothing expected | [R5, R6]: 5 | 5 | 0 | 0 |
| mint_other | 5 | nothing expected | none | 3 | 0 | 0 |
| mint_setting | 5 | nothing expected | none | 0 | 0 | 0 |
| mint_sum | 5 | [R2, R3, R6]: 5/5 | [R5, R6]: 5 | 5 | 0 | 0 |
| weaving_chain | 5 | [R1, R5]: 5/5 | none | 0 | 0 | 0 |
| weaving_direct | 5 | [R3, R5]: 5/5 | none | 5 | 0 | 0 |
| weaving_fits | 5 | nothing expected | [R4, R5]: 3 | 5 | 0 | 0 |
| weaving_other | 5 | nothing expected | none | 5 | 0 | 0 |
| weaving_setting | 5 | nothing expected | none | 0 | 0 | 0 |
| weaving_sum | 5 | [R2, R5]: 3/5 | [R4, R5]: 3 | 5 | 0 | 0 |
