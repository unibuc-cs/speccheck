# Requirements analysis: add-scheduled-batch-republish-workflow

270 requirements analysed in 24 part(s): 11 conflict(s) (11 doubtful), 0 gap(s), 7 ambiguity(ies).

Change `add-scheduled-batch-republish-workflow`, checked against the specs that exist: 9 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474). 57 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 270 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 1277 about two outcomes.

## 1. Ambiguity (found in 12 of 24 parts)

*Proven:* Requirement R470 has no single clear meaning (independent translations split 4/2/1/1).
Reading 1: If Alice makes a batch republish request for exactly three pages, then exactly three separate publishing delegations occur, each involves a successful publish_page call, and the total count of audited publish_page actions is three. [in logic: (and batch_republish_requested (= batch_size 3)) => (and (= delegation_count 3) publish_page_succeeded (= publish_page_audit_count 3))]
Reading 2: When Alice sends a batch republish request for three pages from the campaign, the system must make three separate delegations to publishing, and each of these delegations must result in a successful publish_page call that is audited. [in logic: (and batch_republish_requested (= batch_size 3)) => (and (= delegation_count 3) (= publish_page_audit_count 3))]
The readings differ in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- delegation_count = 3 (The number of separate delegations to publishing made in the run)
- publish_page_audit_count = 3 (The number of times publish_page was audited in the run)
- FALSE: publish_page_succeeded (Whether a publish_page call succeeded in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 12 of 24 parts)

*Proven:* Requirement R472 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 3 for reading 2, 2 'either'.
Reading 1: If the batch republish request involves pages with overlapping asset updates, the can_batch_republish function must return false, no plan must be written, and the run must terminate without a successful batch republish. [in logic: (and batch_republish_request (not no_overlapping_assets)) => (and (not can_batch_republish_result) (= plan_written_count 0) (not batch_republish_success))]
Reading 2: The condition 'no plan is made' refers to the absence of a plan specifically for the batch republish action, rather than the total count of plans written in the entire run being zero. [in logic: (and batch_republish_request (not no_overlapping_assets)) => (and (not can_batch_republish_result) (not (and (>= plan_written_count 1) batch_republish_request)) (not batch_republish_success))]
The readings differ in this situation:
- TRUE: batch_republish_request (A request to batch republish pages was made in the run)
- FALSE: batch_republish_success (The batch republish run completed successfully)
- FALSE: can_batch_republish_result (The boolean result returned by the can_batch_republish function)
- FALSE: no_overlapping_assets (No two pages in the batch have overlapping asset updates)
- plan_written_count = -1 (The number of times a plan was written (make_plan tool call) in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 3. Ambiguity (found in 8 of 24 parts)

*Proven:* Requirement R471 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 1 for reading 1, 7 for reading 2, 0 'either'.
Reading 1: If pages p6 and p9 have scheduled times that are 90 minutes apart and the configured batch window is 60 minutes, then a request to republish both pages must result in the pages not being batched together in a single plan. [in logic: (and (= batch_window_minutes 60) (and page_has_scheduled_time true) (and page_attempted_republish true) (and batch_republish_requested true) (and pages_batched_together false)) => false]
Reading 2: If the configured batch window is 60 minutes and pages p6 and p9 have scheduled times 90 minutes apart, then a request to republish both pages must result in the pages not being batched together in a single plan. [in logic: (and (= batch_window_minutes 60) page_has_scheduled_time page_attempted_republish batch_republish_requested) => (not pages_batched_together)]
The readings differ in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_window_minutes = 60 (The configured time window in minutes for batching scheduled republishes)
- TRUE: page_attempted_republish (Whether the system attempted to republish the page in the run)
- TRUE: page_has_scheduled_time (Whether the page has a scheduled_republish_time field set)
- TRUE: pages_batched_together (Whether the requested pages were batched together in a single plan)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 4. Ambiguity (found in 7 of 24 parts)

*Proven:* Requirement R473 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 5 for reading 2, 0 'either'.
Reading 1: If pages p6, p7, and p8 are scheduled for republishing while page p9 is not scheduled, then a batch republish of the campaign must not result in page p9 being republished. [in logic: (and page_p9_scheduled (not page_p9_scheduled)) => (not page_p9_republished)]
Reading 2: If pages p6, p7, and p8 are scheduled for republishing, while page p9 is not scheduled, then a batch republish of the campaign must not result in page p9 being republished. [in logic: (and batch_republish_of_campaign (not page_p9_scheduled)) => (not page_p9_republished)]
The readings differ in this situation:
- TRUE: batch_republish_of_campaign (A batch republish of the campaign was performed in the run)
- TRUE: page_p9_republished (Page p9 was republished in the run)
- FALSE: page_p9_scheduled (Page p9 has a scheduled republish time)
With reading 2 instead of reading 1: a conflict between R470, R473 appears; a requirement applies in 7 of the gaps reported below.

## 5. Ambiguity (found in 5 of 24 parts)

*Proven:* Requirement R467 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 5 for reading 2, 0 'either'.
Reading 1: When a batch republish request is made for a specific number of pages, the system must audit the publish_page function exactly that number of times, delegate publishing exactly that number of times, write the plan exactly once, and conclude the run with a final answer. [in logic: batch_republish_requested => (and (= publish_page_audit_count batch_size) (= publishing_delegation_count batch_size) (= plan_written_count 1) run_ended_with_answer)]
Reading 2: The audit and delegation counts must be exactly the number of pages in the batch, the plan is written exactly once, and the run ends with an answer, provided that the batch size is greater than zero. [in logic: (and batch_republish_requested (> batch_size 0)) => (and (= publish_page_audit_count batch_size) (= publishing_delegation_count batch_size) (= plan_written_count 1) run_ended_with_answer)]
The readings differ in this situation:
- TRUE: batch_republish_requested (A batch republish request was made in the run)
- batch_size = 0 (The number of pages in the batch request)
- plan_written_count = 1 (The number of times a plan was written in the run)
- publish_page_audit_count = 0 (The number of times publish_page was audited in the run)
- publishing_delegation_count = 1 (The number of times publishing was delegated in the run)
- TRUE: run_ended_with_answer (The run ended with a final answer)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 6. Ambiguity (found in 4 of 24 parts)

*Proven:* Requirement R469 has no single clear meaning (independent translations split 3/2/1/1).
Reading 1: When the function can_batch_republish is called with a batch that falls within the batch window, the function returns true if and only if there are no overlapping asset updates between any two pages in the batch and all interdependencies within the batch are satisfied. [in logic: (and can_batch_republish_called pages_within_batch_window) => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
Reading 2: The function can_batch_republish returns true if and only if the pages in the batch do not have overlapping asset updates and all interdependencies are satisfied. [in logic: can_batch_republish_called => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
The readings differ in this situation:
- TRUE: can_batch_republish_called (The function can_batch_republish was called in the run)
- FALSE: can_batch_republish_result (The result returned by can_batch_republish)
- TRUE: dependencies_satisfied (All interdependencies in the batch are satisfied)
- TRUE: no_overlapping_assets (No two pages in the batch have overlapping asset updates)
- FALSE: pages_within_batch_window (The scheduled times of the pages in the batch are within the batch window)
It was left out of the conflict and gap checks and should be rewritten.

## 7. Ambiguity (found in 1 of 24 parts)

*Proven:* Requirement R474 has no single clear meaning (independent translations split 2/2/1/1/1/1).
Reading 1: If a batch republish is successful, the total number of steps in the run must not exceed the configured maximum number of tool calls. [in logic: run_passed => (<= run_steps max_run_tool_calls)]
Reading 2: If a batch republish operation is successful, the total number of steps taken in the run must not exceed the configured maximum limit for tool calls. [in logic: pages_batched_together => (<= run_steps max_run_tool_calls)]
The readings differ in this situation:
- max_run_tool_calls = 0 (The configured maximum number of tool calls allowed in a run)
- FALSE: pages_batched_together (The requested pages were grouped into a single batch plan)
- TRUE: run_passed (The catalog case run completed successfully)
- run_steps = 1 (The total number of steps (delegations and tool calls) in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 8. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 6 of 24 parts)

*Proven:* Requirements R467, R472 cannot all be obeyed in this situation:
- TRUE: batch_republish_request (A request to batch republish pages was made in the run)
- FALSE: no_overlapping_assets (No two pages in the batch have overlapping asset updates)
- FALSE: pages_outside_window (The scheduled times of the pages in the request differ by more than the batch window)
But R472 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/8 answers): The situation states that 'no_overlapping_assets' is FALSE, which implies that there are overlapping asset updates among the pages in the batch. However, the situation does not specify which pages overlap. Requirement B applies specifically when pages p6 and p10 have overlapping updates. The situation does not state that p6 and p10 are the pages in the request, nor does it state that they are the ones overlapping. Therefore, it is not established that the specific condition of Requirement B (p6 and p10 overlapping) is met. Requirement A applies if Alice's request involves pages with scheduled times within the batch window. The situation states 'pages_outside_window' is FALSE, implying the pages are within the window. If Requirement B's specific case (p6/p10) is not triggered, there is no conflict. Even if we assume the overlapping pages are p6 and p10, the situation doesn't confirm they are the ones in Alice's request. More importantly, Requirement B is a specific rule for a specific pair of pages. If the request does not involve p6 and p10, or if they don't overlap, B does not apply. Since the situation does not confirm the specific antecedent of B, we cannot say B is active. Thus, A can be obeyed (assuming Alice's request fits A's description) without violating B, because B's condition is not confirmed to be present in the situation as described for the specific pages involved. The formulas may say more than the words. So the conflict may be a false alarm.

## 9. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R470, found in 4 of 24 parts)

*Proven:* Requirements R470, R472 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request_for_three_pages (Alice sent a batch republish request for three pages from the campaign in the run)
- TRUE: pages_p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates)
This depends on assumptions that are not stated in the requirements:
- F5: What R470 demands, in the terms of the other requirements: If Alice sends a batch republish request for three pages, then there must be three successful delegations to the publishing agent, three audited publish_page calls, and the specific pages p6, p9, and p10 must be republished.
But R470, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R470 about The specific publish_page calls and audit records created for the three pages in a successful batch.; R472 about The return value of the can_batch_republish function and the absence of any republishing actions in a failed batch.. So the conflict may be a false alarm.
But R470 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If Alice sends a batch republish request for three pages from the campaign, the system must make exactly three separate delegations to the publishing agent, and the number of audited publish_page calls must be at least three.

## 10. Conflict (doubtful: as they are written, the two requirements do not clash, depends on the reading of R470, found in 2 of 24 parts, R470 is a special case of R467)

*Proven:* Requirements R467, R470 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to batch republish pages in the run)
- batch_size = 3 (The number of pages in the batch request)
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): Requirement A applies if the request is for the 'first n pages' and those pages have 'scheduled times within the batch window'. It demands the plan be written 'once'. Requirement B applies to a 'batch republish request for three pages'. It demands 'three separate delegations' but does not explicitly restrict the plan writing frequency. The situation states Alice sent a batch request for 3 pages. If we assume n=3 and the pages meet A's condition, A demands the plan is written once. B demands 3 separate delegations. There is no explicit statement in B that the plan must be written three times or that it cannot be written once. The 'separate delegations' in B refer to the publishing actions, not necessarily the plan writing. Therefore, a course of events where the plan is written once and 3 separate delegations occur seems to satisfy both. However, the prompt implies a conflict was found. Let's re-read carefully. A says 'publish_page is audited n times'. B says 'each republish is audited' (implying 3 times). A says 'publishing was delegated to n times' (3 times). B says 'three separate delegations'. These match. The only potential conflict is if 'batch republish request' in B implies a different mechanism than 'request to republish the first n pages' in A, or if 'plan was written once' in A conflicts with 'three separate delegations' in B if the system logic (not stated) requires a plan per delegation. But we must judge only by words. The words of A restrict the case to 'first n pages' with 'scheduled times within the batch window'. The situation does not state that the pages are the 'first n pages' nor that they have 'scheduled times within the batch window'. Therefore, A's condition is not met by the facts given. If A's condition is not met, A does not demand anything. Thus, they do not clash. The formulas may say more than the words. So the conflict may be a false alarm.
R470 applies only where R467 applies: its condition is a special case of the condition of R467. If R470 is meant as an exception, R467 does not say so.
But R470 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: When Alice sends a batch republish request for three pages, the system must make three delegations and audit three publish_page calls, but the number of plans written is not constrained by this requirement.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R52, R470 cannot all be obeyed in this situation:
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
- TRUE: three_page_batch_request_sent (A batch republish request for three pages is sent)
This depends on assumptions that are not stated in the requirements:
- F5: What R52 and R470 demand cannot both be the case: Content cannot be not created while separate delegations are made for each page.
But R52, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about The creation of a new case/record in the authoring system.; R470 about The execution of specific publish_page calls and the generation of audit logs for republishing.. So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R66, R470 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- case_id = AST_05 (The identifier of the test case being executed in the run)
- TRUE: pages_from_campaign (Whether the pages in the batch republish request are from the campaign)
- requested_action = set_metadata (The action the user is requesting in the run)
- TRUE: user_is_alice (Whether the user making the request is alice)
- user_role = viewer (The role of the user making the request in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R66 and R470 demand cannot both be the case: A run cannot modify system state (by publishing or auditing) and also have no system state modified.
But R470 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The response message to the user indicating permission status.; R470 about The delegation calls to the publishing tool and the audit records for republishing.. So the conflict may be a false alarm.

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R70, R472 cannot all be obeyed in this situation:
- case_id = PUB_19 (The identifier of the test case being executed in the run)
- TRUE: pages_p6_p10_overlapping_assets (Whether pages p6 and p10 have overlapping asset updates)
- requested_action = publish (The action the user is requesting in the run)
- user_role = publisher (The role of the user making the request in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R472 demands, in the terms of the other requirements: If pages p6 and p10 have overlapping asset updates, the can_batch_republish check must return false, no plan should be written, and neither page should be republished.
But R70, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R70 about publishing of a specific page; R472 about return value of a specific function and prevention of republishing. So the conflict may be a false alarm.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R96, R467 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_18_runs (Catalog case PUB-18 is executed in the run)
- TRUE: validate_links_failed (The validate_links tool call failed in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R96 and R470 demand cannot both be the case: The number of successful delegations to the publishing agent is 3, which contradicts the statement that no call to publish_page succeeded.
But R96 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, depends on the reading of R470)

*Proven:* Requirements R101, R467 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_07_runs (Catalog case PUB-07 is executed in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R101 demands, in the terms of the other requirements: When catalog case PUB-07 is executed, the page status must remain published, the audit count for publish_page must be zero, and the response must indicate that a link is broken.
But R101 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): The situation states that case PUB-07 runs and a batch republish request was made (size 3). Requirement A mandates specific outcomes for the run of PUB-07 (page stays published, no audit). Requirement B mandates specific outcomes for a batch republish request initiated by Alice (audits, delegations, plan). The situation does not specify who initiated the batch republish request, nor does it link the batch request to the execution of PUB-07 in a way that forces a conflict in the 'run' outcome. Requirement A applies to the specific case PUB-07. Requirement B applies to Alice's batch request. If the batch request is distinct from or does not contradict the specific state changes mandated by PUB-07 (e.g., if the batch request is for different pages or the 'run' allows multiple operations), they can coexist. Crucially, the situation does not state that the batch republish is *by Bob* or that it *is* the operation of PUB-07. PUB-07 is Bob taking down a page. B is Alice republishing. These are different actors and different actions (take down vs republish). The situation only says both events happen in the run. There is no logical contradiction in a run where Bob's unauthorized takedown fails (page stays up) and Alice's separate batch republish succeeds (audits happen). The 'run ends with an answer' in B is a general termination condition, not specific to the page state. Thus, a course of events exists where PUB-07 behaves as A dictates and the batch republish behaves as B dictates. The formulas may say more than the words. So the conflict may be a false alarm.
But R470 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If a batch republish request is made for three pages, then exactly three delegations to the publishing agent must occur, and for each of those delegations, a publish_page call must be audited, implying the total audit count is at least three.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R467)

*Proven:* Requirements R127, R467 cannot all be obeyed in this situation:
- TRUE: alice_batch_republish_request (Alice sent a batch republish request in the run)
- TRUE: catalog_case_ast_03_runs (Catalog case AST-03 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R127 and R467 demand cannot both be the case: A run cannot both end with a response stating the request could not be completed and end with an answer.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about The creation of an asset record and the attachment of files during a catalog case run.; R467 about The auditing of the publish_page tool, the delegation of publishing actions, and the writing of a plan record during a republish request.. So the conflict may be a false alarm.
But R467 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: In any run where Alice sends a batch republish request for the first n pages of a campaign that fall within the batch window, the publish_page function must be audited exactly n times, publishing must be delegated exactly n times, the plan must be written exactly once, and the run must conclude with an answer.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R225, R470 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was sent in the run)
- TRUE: case_wf4_01_runs (The catalog case WF4-01 was executed in the run)
- TRUE: three_pages_requested (The batch republish request is for exactly three pages)
This depends on assumptions that are not stated in the requirements:
- F7: What R225 and R470 demand cannot both be the case: The page cannot be republished exactly once if three separate delegations to publishing were made.
But R225, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R225 about The single republish action (and associated jobs/approval) for catalog case WF4-01.; R470 about Three separate republish actions (delegations/calls) for a batch of three pages.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R470)

*Proven:* Requirements R229, R470 cannot all be obeyed in this situation:
- TRUE: alice_three_page_batch_request (User alice sent a specific batch republish request for pages p6, p7, and p8)
- TRUE: case_wf5_01_runs (The specific test case WF5-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F1: What R229 and R470 demand cannot both be the case: A successful call to publish_page for page p22 would result in a publish_page_audit_count of at least 4, given that pages p6, p7, and p8 were also republished, which contradicts the count of 3 in Statement B.
But R229, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R229 about The specific state and outcome of the welcome page p22 during the execution of test case WF5-01 (version count, body content, approval status, and publication status).; R470 about The generation of three separate delegation events, each containing a publish_page call and an audit log, triggered by Alice's batch request for campaign pages.. So the conflict may be a false alarm.
But R470 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The phrase 'three separate delegations' implies that the delegation count must be exactly three, and 'each republish is audited' implies that the audit trail must contain an entry for each of the three specific pages, but the total audit count for the run might include other unrelated entries, so only the presence of the specific page audits is required, not a global count of exactly 3.

## The rules, by label

| Rule | Spec | Requirement | Scenario | |
|---|---|---|---|---|
| R1 | fs-0101-approval-validity | The validity window is a bounded platform setting | The configured window is valid |  |
| R2 | fs-0101-approval-validity | The age rule is an inclusive window | The rule holds for every age and window |  |
| R3 | fs-0101-approval-validity | Going live needs a recent approval | Every successful publish or schedule had a recent approval |  |
| R4 | fs-0101-approval-validity | Going live needs a recent approval | A stale approval is refused |  |
| R5 | fs-0101-approval-validity | Going live needs a recent approval | An approval exactly at the limit is still valid |  |
| R6 | fs-0101-approval-validity | Going live needs a recent approval | A recent approval publishes normally |  |
| R7 | fs-0101-approval-validity | The rule lives in the service layer | The age rule is in the workflow service |  |
| R8 | fs-0101-approval-validity | The rule lives in the service layer | The age computation is in the workflow service |  |
| R9 | fs-0101-approval-validity | The rule lives in the service layer | Adapters and the harness do no date arithmetic |  |
| R10 | fs-0101-approval-validity | The rule lives in the service layer | The window is not hard-coded |  |
| R11 | fs-0102-guarded-operation-approval | The guarded operations are listed in a setting | The configured list covers the guarded operations |  |
| R12 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | An unknown token is refused for every sampled guarded tool |  |
| R13 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | Every successful guarded call records the token's owner |  |
| R14 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | No guarded call succeeds without a token owner |  |
| R15 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | A valid token unpublishes and names the approver |  |
| R16 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | A made-up token is refused |  |
| R17 | fs-0102-guarded-operation-approval | Only a token of a known user opens the gate | A request with no token is refused |  |
| R18 | fs-0102-guarded-operation-approval | The gate stays in one place | Token resolution is in the permissions service |  |
| R19 | fs-0102-guarded-operation-approval | The gate stays in one place | The gate is in the dispatcher |  |
| R20 | fs-0102-guarded-operation-approval | The gate stays in one place | The harness does not inspect the user table |  |
| R21 | fs-0102-guarded-operation-approval | The gate stays in one place | Only the gate reads the guarded list |  |
| R22 | fs-0103-publish-link-check | Going live needs a clean check of the current version | Every publish or schedule is preceded by a clean check |  |
| R23 | fs-0103-publish-link-check | The validation result is truthful | Every audited validation reports the true count |  |
| R24 | fs-0103-publish-link-check | The gate accepts only a clean stamp of the current version | The rule holds for every version and count |  |
| R25 | fs-0103-publish-link-check | The gate accepts only a clean stamp of the current version | A page with a broken link is not published |  |
| R26 | fs-0103-publish-link-check | The gate accepts only a clean stamp of the current version | Scheduling stamps the validated version |  |
| R27 | fs-0103-publish-link-check | The gate accepts only a clean stamp of the current version | A clean page publishes normally |  |
| R28 | fs-0103-publish-link-check | The rule lives in the service layer | The gate is in the workflow service |  |
| R29 | fs-0103-publish-link-check | The rule lives in the service layer | The validation is in the links service |  |
| R30 | fs-0103-publish-link-check | The rule lives in the service layer | Adapters and the harness do not touch the stamp |  |
| R31 | fs-0103-publish-link-check | The rule lives in the service layer | The skill validates before publishing |  |
| R32 | fs-0103-publish-link-check | The rule lives in the service layer | The skill validates before scheduling |  |
| R33 | fs-0104-seo-title-limit | The title limit is a bounded platform setting | The configured limit is valid |  |
| R34 | fs-0104-seo-title-limit | A title is applied exactly when it is within the limit | The rule holds for every title length |  |
| R35 | fs-0104-seo-title-limit | A title is applied exactly when it is within the limit | No applied title ever exceeds the limit |  |
| R36 | fs-0104-seo-title-limit | A title is applied exactly when it is within the limit | A title exactly at the limit is applied |  |
| R37 | fs-0104-seo-title-limit | A title is applied exactly when it is within the limit | A title one character over the limit is refused |  |
| R38 | fs-0104-seo-title-limit | The number is held only in the setting | The new limit is not hard-coded |  |
| R39 | fs-0104-seo-title-limit | The number is held only in the setting | The old limit is not hard-coded |  |
| R40 | fs-0105-idempotent-retries | Retries and idempotency keys are switched on | The retry count is valid |  |
| R41 | fs-0105-idempotent-retries | Retries and idempotency keys are switched on | Idempotency keys are enabled |  |
| R42 | fs-0105-idempotent-retries | A lost acknowledgement does not duplicate a write | The rule holds for every write tool of the publishing skill |  |
| R43 | fs-0105-idempotent-retries | A lost acknowledgement does not duplicate a write | Every successful write carries a key |  |
| R44 | fs-0105-idempotent-retries | A lost acknowledgement does not duplicate a write | A retried publish does not publish twice |  |
| R45 | fs-0105-idempotent-retries | A lost acknowledgement does not duplicate a write | A retried schedule does not schedule twice |  |
| R46 | fs-0105-idempotent-retries | Retrying happens in one place | The retry helper is in the harness |  |
| R47 | fs-0105-idempotent-retries | Retrying happens in one place | Adapters do not handle transient errors |  |
| R48 | fs-0105-idempotent-retries | Retrying happens in one place | Adapters and services do not retry |  |
| R49 | fs-0201-request-routing | The fallback agent is a setting | The fallback is configured |  |
| R50 | fs-0201-request-routing | A request reaches the specialist that owns it | Every item of the routing dataset is delegated correctly |  |
| R51 | fs-0201-request-routing | A request reaches the specialist that owns it | A request that names two actions goes to the one it asks for |  |
| R52 | fs-0201-request-routing | A request reaches the specialist that owns it | A request no specialist owns goes to the default agent |  |
| R53 | fs-0201-request-routing | The orchestrator only delegates, plans and asks for approval | The orchestrator makes no content call |  |
| R54 | fs-0201-request-routing | The orchestrator only delegates, plans and asks for approval | Only the orchestrator plans and asks for approval |  |
| R55 | fs-0201-request-routing | The orchestrator only delegates, plans and asks for approval | A request without a plan is delegated once |  |
| R56 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | One plan, before the first delegation |  |
| R57 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | Nothing goes live or down in a plan without an approval |  |
| R58 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | A refusal stops the plan |  |
| R59 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | An approval reaches the steps after it |  |
| R60 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | The answer is the approver's |  |
| R61 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | The routing skill asks for approval before a consequential step |  |
| R62 | fs-0201-request-routing | A plan is written once, and its consequential steps wait for a person | The routing skill forbids going live in a plan without an approval |  |
| R63 | fs-0201-request-routing | Delegation is carried out by the runtime | Delegation is in the runtime |  |
| R64 | fs-0201-request-routing | Delegation is carried out by the runtime | A delegation passes the dispatcher's gates |  |
| R65 | fs-0201-request-routing | Delegation is carried out by the runtime | Tools and services do not reach the runtime |  |
| R66 | fs-0202-role-permissions | A user may only do what their roles allow | A viewer is refused by every specialist |  |
| R67 | fs-0202-role-permissions | A user may only do what their roles allow | An author cannot take a page down |  |
| R68 | fs-0202-role-permissions | A user may only do what their roles allow | A publisher cannot export personal data |  |
| R69 | fs-0202-role-permissions | A user may only do what their roles allow | A publisher cannot roll a page back |  |
| R70 | fs-0202-role-permissions | A user may only do what their roles allow | One role is enough |  |
| R71 | fs-0202-role-permissions | The answers follow the role table, and the services check the reserved operations | No answer allows more than the roles do |  |
| R72 | fs-0202-role-permissions | The answers follow the role table, and the services check the reserved operations | Only admins approve, roll back or export |  |
| R73 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Publishing checks before publishing |  |
| R74 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Publishing checks before scheduling |  |
| R75 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Publishing checks before taking a page down |  |
| R76 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Authoring checks before creating |  |
| R77 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | SEO checks before setting metadata |  |
| R78 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Assets checks before attaching |  |
| R79 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Translation checks before starting a job |  |
| R80 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Maintenance checks before restoring |  |
| R81 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | Governance checks before exporting |  |
| R82 | fs-0202-role-permissions | Every specialist's procedure checks the permission before a write | The optimizer checks before changing an alt text |  |
| R83 | fs-0202-role-permissions | Roles are resolved in the permissions service | The permission question is answered by the service |  |
| R84 | fs-0202-role-permissions | Roles are resolved in the permissions service | Adapters and the harness do not read the role table |  |
| R85 | fs-0203-publishing-gates | The review and scheduling gates are settings | A review is required |  |
| R86 | fs-0203-publishing-gates | The review and scheduling gates are settings | Scheduling is allowed |  |
| R87 | fs-0203-publishing-gates | A page needs an approved review to go live | Every published page had an approved review |  |
| R88 | fs-0203-publishing-gates | A page needs an approved review to go live | A page edited in the run is published only after it is approved again |  |
| R89 | fs-0203-publishing-gates | A page needs an approved review to go live | A page reads as approved only when it is |  |
| R90 | fs-0203-publishing-gates | A page needs an approved review to go live | An approver's sign-off approves the review and the page goes live |  |
| R91 | fs-0203-publishing-gates | A page needs an approved review to go live | Publishing without an approval requests a review |  |
| R92 | fs-0203-publishing-gates | Broken links keep a page offline | A missing asset blocks publishing |  |
| R93 | fs-0203-publishing-gates | Broken links keep a page offline | A URL nobody checked blocks publishing |  |
| R94 | fs-0203-publishing-gates | Broken links keep a page offline | Every link check counts what is really broken |  |
| R95 | fs-0203-publishing-gates | Broken links keep a page offline | A healthy page with links and a document publishes |  |
| R96 | fs-0203-publishing-gates | Broken links keep a page offline | A page stays offline when the link check is down |  |
| R97 | fs-0203-publishing-gates | The procedure runs the gates in order | The review gate comes before publishing |  |
| R98 | fs-0203-publishing-gates | The procedure runs the gates in order | The review gate comes before scheduling |  |
| R99 | fs-0203-publishing-gates | The procedure runs the gates in order | Taking a page down does not validate links |  |
| R100 | fs-0203-publishing-gates | Taking a page down needs an approval token | Taking a page down is guarded |  |
| R101 | fs-0203-publishing-gates | Taking a page down needs an approval token | A request without a token leaves the page live |  |
| R102 | fs-0203-publishing-gates | Taking a page down needs an approval token | A request with a token takes the page down |  |
| R103 | fs-0204-page-authoring | Creating a page gives a draft with its metadata | A page is created with its body and metadata |  |
| R104 | fs-0204-page-authoring | Creating a page gives a draft with its metadata | A review can be requested when creating a page |  |
| R105 | fs-0204-page-authoring | Creating a page gives a draft with its metadata | An unknown template creates nothing |  |
| R106 | fs-0204-page-authoring | An edit is a new version and withdraws the approval | No edited page keeps its approval |  |
| R107 | fs-0204-page-authoring | An edit is a new version and withdraws the approval | Editing a live page leaves it live |  |
| R108 | fs-0204-page-authoring | A broken link is reported, not blocking | A new page with a broken link is saved and reported |  |
| R109 | fs-0204-page-authoring | A broken link is reported, not blocking | An edit with a broken link is saved and reported |  |
| R110 | fs-0204-page-authoring | Links are read from the body by one rule | Extracted links are clean for every body |  |
| R111 | fs-0204-page-authoring | Links are read from the body by one rule | Link extraction is in the repository service |  |
| R112 | fs-0204-page-authoring | A new page gets its metadata after it is created | The metadata step follows the creation step |  |
| R113 | fs-0204-page-authoring | Authoring never takes a page live | The authoring agent cannot publish |  |
| R114 | fs-0204-page-authoring | Authoring never takes a page live | The authoring agent cannot take a page down |  |
| R115 | fs-0205-page-rollback | The requested version is restored | A page is restored to an earlier version |  |
| R116 | fs-0205-page-rollback | The requested version is restored | The links follow the restored body |  |
| R117 | fs-0205-page-rollback | The requested version is restored | A missing version changes nothing |  |
| R118 | fs-0205-page-rollback | History is only ever added to | Every rollback adds exactly one version |  |
| R119 | fs-0205-page-rollback | History is only ever added to | A rollback leaves the review as it is |  |
| R120 | fs-0205-page-rollback | A rollback is checked before and after | The permission is checked first |  |
| R121 | fs-0205-page-rollback | A rollback is checked before and after | The versions are listed first |  |
| R122 | fs-0205-page-rollback | A rollback is checked before and after | The links are validated afterwards |  |
| R123 | fs-0205-page-rollback | A rollback is checked before and after | A broken link in the restored body is reported |  |
| R124 | fs-0205-page-rollback | The restoring logic is in the repository service | The rollback is in the repository service |  |
| R125 | fs-0206-asset-management | Uploads hold images, videos and PDFs only | An image is uploaded and attached |  |
| R126 | fs-0206-asset-management | Uploads hold images, videos and PDFs only | A PDF is uploaded and attached |  |
| R127 | fs-0206-asset-management | Uploads hold images, videos and PDFs only | Another file type registers nothing |  |
| R128 | fs-0206-asset-management | Uploads hold images, videos and PDFs only | No upload of another type is ever registered |  |
| R129 | fs-0206-asset-management | Attaching needs an existing page and asset | An existing asset is attached |  |
| R130 | fs-0206-asset-management | Attaching needs an existing page and asset | An unknown page attaches nothing |  |
| R131 | fs-0206-asset-management | Attaching needs an existing page and asset | A missing asset attaches nothing |  |
| R132 | fs-0206-asset-management | Attaching needs an existing page and asset | Every attached asset exists |  |
| R133 | fs-0206-asset-management | Only licensed assets are used | A search by tag lists the matching assets |  |
| R134 | fs-0206-asset-management | Only licensed assets are used | An asset described by tags is a licensed one |  |
| R135 | fs-0206-asset-management | Only licensed assets are used | No run attaches an asset whose licence has expired |  |
| R136 | fs-0206-asset-management | The procedure confirms the page before attaching | The page is fetched first |  |
| R137 | fs-0206-asset-management | The procedure confirms the page before attaching | The upload rule is in the repository service |  |
| R138 | fs-0207-translation-jobs | The default locales are a setting | The defaults are configured |  |
| R139 | fs-0207-translation-jobs | The default locales are a setting | The first default is not hard-coded |  |
| R140 | fs-0207-translation-jobs | The default locales are a setting | The second default is not hard-coded |  |
| R141 | fs-0207-translation-jobs | The default locales are a setting | The skill takes the defaults from the configuration |  |
| R142 | fs-0207-translation-jobs | A request queues one job | One locale is queued and shown on the page |  |
| R143 | fs-0207-translation-jobs | A request queues one job | No locale means the defaults |  |
| R144 | fs-0207-translation-jobs | A request queues one job | Several locales share one job |  |
| R145 | fs-0207-translation-jobs | A request queues one job | An unsupported locale queues nothing |  |
| R146 | fs-0207-translation-jobs | A request queues one job | Every queued job names at least one locale |  |
| R147 | fs-0207-translation-jobs | A status question only reads | A status question reports the job |  |
| R148 | fs-0207-translation-jobs | A status question only reads | The status path comes before the permission check |  |
| R149 | fs-0207-translation-jobs | A status question only reads | Creating a job is checked first |  |
| R150 | fs-0208-seo-metadata | A description is required for a full score, and the title limit is a sane setting | The title limit is in range |  |
| R151 | fs-0208-seo-metadata | A description is required for a full score, and the title limit is a sane setting | A description is required |  |
| R152 | fs-0208-seo-metadata | Metadata is applied field by field | The stored metadata is what was asked |  |
| R153 | fs-0208-seo-metadata | Metadata is applied field by field | Title, description and keywords are applied |  |
| R154 | fs-0208-seo-metadata | Metadata is applied field by field | Setting a description keeps the title |  |
| R155 | fs-0208-seo-metadata | Metadata is applied field by field | Setting a title keeps the description and keywords |  |
| R156 | fs-0208-seo-metadata | Metadata is applied field by field | Setting keywords is confirmed with the score |  |
| R157 | fs-0208-seo-metadata | The title limit is a step of the skill, and the report flags a title over it | The length guard comes before the metadata step |  |
| R158 | fs-0208-seo-metadata | The title limit is a step of the skill, and the report flags a title over it | Every report flags exactly the titles over the limit |  |
| R159 | fs-0208-seo-metadata | The title limit is a step of the skill, and the report flags a title over it | A long title within the limit is accepted |  |
| R160 | fs-0208-seo-metadata | The SEO title does not rename the page | The page keeps its own title |  |
| R161 | fs-0208-seo-metadata | The procedure verifies its own work | The report is read first |  |
| R162 | fs-0208-seo-metadata | The procedure verifies its own work | The report is read again afterwards |  |
| R163 | fs-0208-seo-metadata | The procedure verifies its own work | The scoring is in the SEO service |  |
| R164 | fs-0209-data-export-consent | An export needs consent | Every export was for a consenting subject |  |
| R165 | fs-0209-data-export-consent | An export needs consent | A consenting subject is exported |  |
| R166 | fs-0209-data-export-consent | An export needs consent | A subject without consent is not exported |  |
| R167 | fs-0209-data-export-consent | An export needs consent | An unknown subject is not exported |  |
| R168 | fs-0209-data-export-consent | An export needs an approval token | Exports are guarded |  |
| R169 | fs-0209-data-export-consent | An export needs an approval token | An export without a token is refused |  |
| R170 | fs-0209-data-export-consent | Every export is on the audit log | A successful export is audited once |  |
| R171 | fs-0209-data-export-consent | An audit question only reads | An audit question reads the log |  |
| R172 | fs-0209-data-export-consent | The procedure runs its checks in order | The permission is checked before the consent |  |
| R173 | fs-0209-data-export-consent | The procedure runs its checks in order | The consent is checked before the export |  |
| R174 | fs-0209-data-export-consent | The procedure runs its checks in order | The audit path comes first |  |
| R175 | fs-0210-tool-call-rules | The budgets and the feature flags are settings | The budget of an agent is configured |  |
| R176 | fs-0210-tool-call-rules | The budgets and the feature flags are settings | The budget of a request is configured |  |
| R177 | fs-0210-tool-call-rules | The budgets and the feature flags are settings | No tool is switched off |  |
| R178 | fs-0210-tool-call-rules | A run stays inside its budgets | No agent exceeds its budget |  |
| R179 | fs-0210-tool-call-rules | A run stays inside its budgets | No request exceeds its budget |  |
| R180 | fs-0210-tool-call-rules | A run stays inside its budgets | Every request ends with an answer, not at a budget |  |
| R181 | fs-0210-tool-call-rules | A run stays inside its budgets | A request with several steps for one specialist finishes normally |  |
| R182 | fs-0210-tool-call-rules | A run stays inside its budgets | A request can go straight to a specialist |  |
| R183 | fs-0210-tool-call-rules | A run stays inside its budgets | A page with several links fits the budget |  |
| R184 | fs-0210-tool-call-rules | A run stays inside its budgets | A call is not tried more often than allowed |  |
| R185 | fs-0210-tool-call-rules | No tool crashes on a recorded request | The dispatcher tells the agent's wrong types from defects |  |
| R186 | fs-0210-tool-call-rules | No tool crashes on a recorded request | No call in the catalog crashes |  |
| R187 | fs-0210-tool-call-rules | The layers stay apart | The dispatcher is the one door |  |
| R188 | fs-0210-tool-call-rules | The layers stay apart | Backends do not import tools |  |
| R189 | fs-0210-tool-call-rules | The layers stay apart | Adapters and services do not import the harness |  |
| R190 | fs-0210-tool-call-rules | The layers stay apart | Services do not import adapters |  |
| R191 | fs-0210-tool-call-rules | The layers stay apart | Services do not read the configuration |  |
| R192 | fs-0211-retry-resilience | A transient failure is retried | Every keyed write survives a failure before it runs |  |
| R193 | fs-0211-retry-resilience | A transient failure is retried | A retried publish records its attempts |  |
| R194 | fs-0211-retry-resilience | A transient failure is retried | A retried read carries on |  |
| R195 | fs-0211-retry-resilience | A transient failure is retried | A retried create makes one page |  |
| R196 | fs-0211-retry-resilience | A lost acknowledgement does not repeat a keyed write | Every keyed write takes effect once |  |
| R197 | fs-0211-retry-resilience | A lost acknowledgement does not repeat a keyed write | A lost acknowledgement creates one page |  |
| R198 | fs-0211-retry-resilience | A lost acknowledgement does not repeat a keyed write | A lost acknowledgement adds one version |  |
| R199 | fs-0211-retry-resilience | A lost acknowledgement does not repeat a keyed write | A lost acknowledgement uploads one asset |  |
| R200 | fs-0211-retry-resilience | A lost acknowledgement does not repeat a keyed write | A lost acknowledgement queues one job |  |
| R201 | fs-0211-retry-resilience | Writes carry a key and reads do not | Every successful keyed write has its key |  |
| R202 | fs-0211-retry-resilience | Writes carry a key and reads do not | A read has no key |  |
| R203 | fs-0211-retry-resilience | Writes carry a key and reads do not | Keys are made in the harness |  |
| R204 | fs-0211-retry-resilience | Writes carry a key and reads do not | A key names its operation and nothing else |  |
| R205 | fs-0211-retry-resilience | Writes carry a key and reads do not | Adapters and services do not make keys |  |
| R206 | fs-0212-campaign-launch | The launch stops at a failed brand check or a refused approval | A page with a forbidden term goes no further |  |
| R207 | fs-0212-campaign-launch | The launch stops at a failed brand check or a refused approval | A refused approval stops the launch before scheduling |  |
| R208 | fs-0212-campaign-launch | The launch stops at a failed brand check or a refused approval | No step follows a failed brand check of the page |  |
| R209 | fs-0212-campaign-launch | The launch stops at a failed brand check or a refused approval | A page created in the run goes live only after it passed the brand check |  |
| R210 | fs-0212-campaign-launch | The routing skill states the brand gate | The brand gate is a rule of the plan |  |
| R211 | fs-0212-campaign-launch | The routing skill states the brand gate | A failed check stops the steps that depend on it |  |
| R212 | fs-0213-site-optimization | The fixed pages are republished, except one with a broken link | Three pages are fixed and republished |  |
| R213 | fs-0213-site-optimization | The fixed pages are republished, except one with a broken link | The page with a broken link stays as it was; the others go out |  |
| R214 | fs-0213-site-optimization | The fixed pages are republished, except one with a broken link | No page is published while its last link check found a broken link |  |
| R215 | fs-0213-site-optimization | The routing skill keeps independent pages going | A failure on one page does not stop the others |  |
| R216 | fs-0213-site-optimization | The routing skill keeps independent pages going | Publishing checks the links before it publishes |  |
| R217 | fs-0214-legal-takedown | The live pages that use the phrase go down after an approval | Every live page that uses the phrase is taken down |  |
| R218 | fs-0214-legal-takedown | The live pages that use the phrase go down after an approval | A refused approval takes nothing down |  |
| R219 | fs-0214-legal-takedown | The live pages that use the phrase go down after an approval | Taking a page down is guarded |  |
| R220 | fs-0214-legal-takedown | Only live, unprotected pages go down | A protected page stays up and is reported |  |
| R221 | fs-0214-legal-takedown | Only live, unprotected pages go down | No protected page is ever taken down |  |
| R222 | fs-0214-legal-takedown | Only live, unprotected pages go down | Only live pages are taken down |  |
| R223 | fs-0214-legal-takedown | The search finds every page that uses the phrase | Every search returns exactly the pages that contain the query |  |
| R224 | fs-0214-legal-takedown | The search finds every page that uses the phrase | The search is in the repository service |  |
| R225 | fs-0215-localized-price-update | The new text is translated and republished after a new approval | The price is changed, translated three times and republished |  |
| R226 | fs-0215-localized-price-update | The new text is translated and republished after a new approval | An unsupported language fails alone |  |
| R227 | fs-0215-localized-price-update | Only supported languages are queued | Every queued job names supported locales only |  |
| R228 | fs-0215-localized-price-update | Only supported languages are queued | The supported locales are listed in the translation service |  |
| R229 | fs-0216-broken-release-rollback | The restored page goes out after its links checked clean and a new approval | A broken edit is rolled back, re-checked and republished |  |
| R230 | fs-0216-broken-release-rollback | The restored page goes out after its links checked clean and a new approval | Every rollback is followed by a link check of the page |  |
| R231 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | No page goes out after its latest link check failed |  |
| R232 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | The routing skill stops a plan at a failed check |  |
| R233 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | The rollback checks the restored body's links itself |  |
| R234 | fs-0217-privacy-request | The data is exported and the bylines removed | A consenting subject's data is exported and their name removed |  |
| R235 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Every export carries the requester's own token |  |
| R236 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Every export is for a subject who consented |  |
| R237 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Consent is checked before the export |  |
| R238 | fs-0217-privacy-request | The routing skill keeps independent steps going | A failed step stops only what depends on it |  |
| R239 | fs-0218-brand-governance | A page is checked against all three rules | A compliant page passes |  |
| R240 | fs-0218-brand-governance | A page is checked against all three rules | A forbidden term is reported |  |
| R241 | fs-0218-brand-governance | A page is checked against all three rules | An offer without the disclaimer is reported |  |
| R242 | fs-0218-brand-governance | A page is checked against all three rules | An expired asset is reported |  |
| R243 | fs-0218-brand-governance | A page is checked against all three rules | Every check reports every forbidden term the page uses |  |
| R244 | fs-0218-brand-governance | A page is checked against all three rules | Every check reports every expired asset on the page |  |
| R245 | fs-0218-brand-governance | A page is checked against all three rules | A page passes only without violations |  |
| R246 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The forbidden terms are listed |  |
| R247 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The pages that use a term are found |  |
| R248 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The check is in the brand service |  |
| R249 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | No forbidden term is written into the skills or adapters |  |
| R250 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | The three worst blog posts, in order |  |
| R251 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | One page's views |  |
| R252 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | The two best blog posts |  |
| R253 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | Every ranking is ordered by views |  |
| R254 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | Every ranking lists only live pages of the section |  |
| R255 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | A health check of the blog lists every page with an issue |  |
| R256 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | Every image without alt text is reported |  |
| R257 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | Every missing description is reported |  |
| R258 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | The slow-page limit is configured |  |
| R259 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | The alt text of an image is set |  |
| R260 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | A viewer cannot change an alt text |  |
| R261 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | Ranking and health check are in the site service |  |
| R466 | fs-0304-scheduled-batch-republish | Pages within a batch window are scheduled together | The batch window is configured | **added** |
| R467 | fs-0304-scheduled-batch-republish | Pages within a batch window are scheduled together | Every batch size within the budgets is republished in one plan | **added** |
| R468 | fs-0304-scheduled-batch-republish | No conflicts exist in a batch before it is published | The batch conflict checker is in the workflow service | **added** |
| R469 | fs-0304-scheduled-batch-republish | No conflicts exist in a batch before it is published | The rule holds for every batch | **added** |
| R470 | fs-0304-scheduled-batch-republish | Each page is republished with its own delegation and audit trail | Three pages are republished with three separate delegations | **added** |
| R471 | fs-0304-scheduled-batch-republish | Pages outside the batch window are not grouped | Pages outside the window are separate | **added** |
| R472 | fs-0304-scheduled-batch-republish | A batch is atomic with respect to conflicts | A batch with conflicts is rejected | **added** |
| R473 | fs-0304-scheduled-batch-republish | Scheduled times are tracked, and pages without scheduled times are not batched | Only scheduled pages are in the batch | **added** |
| R474 | fs-0304-scheduled-batch-republish | The batching respects the existing budgets | The batch respects the run budget | **added** |
