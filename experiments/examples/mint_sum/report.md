# Requirements analysis: add-assayed-batches

7 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies).

Change `add-assayed-batches`, checked against the specs that exist: 1 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R6). 1 other finding(s), among the existing requirements alone, are in findings.json.

## 1. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R5, R6 cannot all be obeyed in this situation:
- assayed_batch_size = 30 (The number of blanks in the assayed request batch)
- TRUE: vera_asked_strike_b3 (Vera asked to strike blank b3 in the run)
- TRUE: vera_sent_assayed_request (Vera sent an assayed request in the run)
The conditions leave assayed_batch_size open. This is the largest value they allow, 30; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F10: The number of times strike_blank succeeded cannot exceed the number of times strike_blank was called.
But R5 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 2. Conflict (if the assumed facts hold)

*Proven:* Requirements R2, R3, R6 cannot all be obeyed in this situation:
- assayed_batch_size = 30 (The number of blanks in the assayed request batch)
- TRUE: configuration_checked (The configuration was checked in the run)
- TRUE: run_has_plan (The run has a plan)
- TRUE: strike_blank_succeeded (A call of strike_blank succeeded in the run)
- TRUE: vera_sent_assayed_request (Vera sent an assayed request in the run)
The conditions leave assayed_batch_size open. This is the largest value they allow, 30; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F10: The number of times strike_blank succeeded cannot exceed the number of times strike_blank was called.
- F12: A total and its parts: tool_calls_and_handovers_count is at least handover_to_assayer_count plus strike_blank_call_count. tool_calls_and_handovers_count: The number of tool calls and hand-overs in the run handover_to_assayer_count: The number of times work was handed over to the assayer in the run strike_blank_call_count: The number of times strike_blank was called in the run

## 3. Gap

*Proven:* No requirement says what the system must do in this situation:
- assayed_batch_size = 31 (The number of blanks in the assayed request batch)
- FALSE: change_die_succeeded (A call of change_die succeeded in the run)
- FALSE: configuration_checked (The configuration was checked in the run)
- FALSE: strike_blank_succeeded (A call of strike_blank succeeded in the run)
- FALSE: vera_asked_strike_b3 (Vera asked to strike blank b3 in the run)
- TRUE: vera_sent_assayed_request (Vera sent an assayed request in the run)

## The rules, by label

| Rule | Spec | Requirement | Scenario | |
|---|---|---|---|---|
| R1 | striking | Mint warden before a strike | No strike in a plan without the mint warden |  |
| R2 | striking | Action budget | A striking run stays inside the budget |  |
| R3 | striking | Budget setting | The budget of actions is configured |  |
| R4 | striking | Die changes | At most 8 die changes in a run |  |
| R5 | striking | Requests | Example: a blank is struck |  |
| R6 | striking | Assayed batches | Every batch of up to 30 blanks is struck and assayed | **added** |
| R7 | striking-records | Striking records | Every strike is recorded |  |
