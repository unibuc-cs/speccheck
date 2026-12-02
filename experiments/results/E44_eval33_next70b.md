# Evaluation of the change check (3 runs per spec, 1 symbol sets per run, temperature 0.7, model thelamapi/next-70b, 2026-12-02T23:00:49)

24 specs, 72 runs scored.

Only findings that involve the change count; see change_run in evaluate.py.

## Conflicts, by configuration

| Configuration | Planted conflicts found | chain | direct | sum | Quiet changes with a conflict about them | Other conflicts about the change | The old conflict, shown as the change's | The old conflict, found and not shown | All conflicts among existing rules, not shown |
|---|---|---|---|---|---|---|---|---|---|
| default (1 symbol set) | 5/36 | 5/12 | 0/12 | 0/12 | 0/36 | 4 | 0/0 | 0/0 | 2 |
| doubtful conflicts set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| without assumed facts and links | 4/36 | 4/12 | 0/12 | 0/12 | 0/36 | 2 | 0/0 | 0/0 | 0 |
| without the questions about conditions | 5/36 | 5/12 | 0/12 | 0/12 | 0/36 | 4 | 0/0 | 0/0 | 2 |
| without the questions about conditions, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| a run read as one moment, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| examples read as rules, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 2 |
| links that only rename not asked about, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| one example of a conflict is enough, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| an example need not exclude the other rules, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| without the question whether two rules speak of the same thing, doubtful set aside | 5/36 | 5/12 | 0/12 | 0/12 | 0/36 | 2 | 0/0 | 0/0 | 1 |
| without the question whether two rules clash as they are written, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 3 | 0/0 | 0/0 | 1 |
| without the question whether one count is a part of another, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| without the ends of a range, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| without both of step 59, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |
| without the questions whether a rule applies | 5/36 | 5/12 | 0/12 | 0/12 | 0/36 | 4 | 0/0 | 0/0 | 2 |
| without the questions whether a rule applies, doubtful set aside | 2/36 | 2/12 | 0/12 | 0/12 | 0/36 | 1 | 0/0 | 0/0 | 1 |

## Gaps

| Configuration | Planted gaps found |  | Quiet changes with a gap about them | Gaps about the change, all |
|---|---|---|---|
| default (1 symbol set) | 0/0 |  | 3/36 | 4 |
| doubtful findings set aside | 0/0 |  | 3/36 | 4 |
| without the questions about conditions | 0/0 |  | 3/36 | 4 |
| without the questions about conditions, doubtful set aside | 0/0 |  | 3/36 | 4 |
| a run read as one moment, doubtful set aside | 0/0 |  | 3/36 | 4 |
| examples read as rules, doubtful set aside | 0/0 |  | 3/36 | 4 |
| links that only rename not asked about, doubtful set aside | 0/0 |  | 3/36 | 4 |
| one example of a conflict is enough, doubtful set aside | 0/0 |  | 3/36 | 4 |
| an example need not exclude the other rules, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without the question whether two rules speak of the same thing, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without the question whether two rules clash as they are written, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without the question whether one count is a part of another, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without the ends of a range, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without both of step 59, doubtful set aside | 0/0 |  | 3/36 | 4 |
| without the questions whether a rule applies | 0/0 |  | 3/36 | 4 |
| without the questions whether a rule applies, doubtful set aside | 0/0 |  | 3/36 | 4 |

## Ambiguities, labels and cost (default (1 symbol set))

- Ambiguity flags on rules of the change: 45 where nothing was planted.
- Labels: 72 of 72 runs returned every scenario label as a rule id. In 0 of them the read step also made rules without a label (0 rules, 0 counted as part of the change).
- What a change cost the LLM, on average: 29 requests, 15,251 tokens read, 17,872 tokens written (72 runs).

## By case (default (1 symbol set))

| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) | Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |
|---|---|---|---|---|---|---|
| greenhouse_chain | 3 | [R1, R6]: 1/3 | [R1, R7]: 1, [R6, R7]: 1 | 0 | 0 | 0 |
| greenhouse_direct | 3 | [R4, R6]: 0/3 | none | 0 | 0 | 0 |
| greenhouse_fits | 3 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_other | 3 | nothing expected | none | 1 | 0 | 0 |
| greenhouse_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| greenhouse_sum | 3 | [R2, R3, R6]: 0/3 | [R1, R6]: 1 | 0 | 0 | 2 |
| harbour_chain | 3 | [R1, R5]: 1/3 | none | 0 | 0 | 0 |
| harbour_direct | 3 | [R3, R5]: 0/3 | none | 0 | 0 | 0 |
| harbour_fits | 3 | nothing expected | none | 0 | 0 | 0 |
| harbour_other | 3 | nothing expected | none | 1 | 0 | 0 |
| harbour_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| harbour_sum | 3 | [R2, R5]: 0/3 | none | 0 | 0 | 0 |
| mint_chain | 3 | [R1, R6]: 1/3 | [R4, R6]: 1 | 1 | 0 | 0 |
| mint_direct | 3 | [R4, R6]: 0/3 | none | 0 | 0 | 0 |
| mint_fits | 3 | nothing expected | none | 0 | 0 | 0 |
| mint_other | 3 | nothing expected | none | 1 | 0 | 0 |
| mint_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| mint_sum | 3 | [R2, R3, R6]: 0/3 | none | 0 | 0 | 0 |
| weaving_chain | 3 | [R1, R5]: 2/3 | none | 0 | 0 | 0 |
| weaving_direct | 3 | [R3, R5]: 0/3 | none | 0 | 0 | 0 |
| weaving_fits | 3 | nothing expected | none | 0 | 0 | 0 |
| weaving_other | 3 | nothing expected | none | 0 | 0 | 0 |
| weaving_setting | 3 | nothing expected | none | 0 | 0 | 0 |
| weaving_sum | 3 | [R2, R5]: 0/3 | none | 0 | 0 | 0 |
