# Requirements analysis: add-instant-bulk-takedown-workflow

275 requirements analysed in 24 part(s): 22 conflict(s) (17 doubtful), 0 gap(s), 7 ambiguity(ies).

Change `add-instant-bulk-takedown-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477, R478, R479). 48 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 3440 about two outcomes.

## 1. Ambiguity (found in 14 of 24 parts)

*Proven:* Requirement R467 has no single clear meaning (independent translations split 2/2/1/1/1).
Reading 1: If Bob initiates an emergency takedown request for n pages (where n is between 1 and 60), the system must audit the unpublish action n times, delegate publishing n times, write a plan once, and conclude the run with a final answer. [in logic: (and emergency_takedown_requested (>= takedown_count 1) (<= takedown_count 60)) => (and (= unpublish_page_audited_count takedown_count) (= publishing_delegated_count takedown_count) (= plan_written_count 1) run_ended_with_answer)]
Reading 2: When an emergency takedown request is made for a number of pages 'n' between 1 and 60 (inclusive), the system must audit 'unpublish_page' exactly 'n' times, delegate publishing exactly 'n' times, write a plan exactly once, and end the run with a final answer. [in logic: (and emergency_takedown_requested (>= n 1) (<= n 60)) => (and (= unpublish_page_audited_count n) (= publishing_delegated_count n) (= plan_written_count 1) run_ended_with_answer)]
The readings differ in this situation:
- TRUE: emergency_takedown_requested (Whether an emergency request to take down pages was made in the run.)
- n = 0 (The number of pages in the batch.)
- plan_written_count = 1 (The number of times a plan was written in the run.)
- publishing_delegated_count = 0 (The number of times publishing was delegated to in the run.)
- TRUE: run_ended_with_answer (Whether the run ended with a final answer.)
- takedown_count = 1 (The number of pages requested to be taken down in the emergency request.)
- unpublish_page_audited_count = 0 (The number of times unpublish_page was audited in the run.)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 7 of 24 parts)

*Proven:* Requirement R474 has no single clear meaning (independent translations split 1/1/1/1/1).
Reading 1: If an emergency request to take down pages is sent in a run that involves exactly three pages from the archive section, then the three pages must become drafts, the request_approval function must not be called, and no approval action must be audited. [in logic: (and emergency_request_sent (= takedown_count 3)) => (and (= unpublish_page_audit_count 3) (not request_approval_called) (= approve_review_succeeded false))]
Reading 2: If bob sends an emergency request to take down the first three pages of the archive section, then those three pages must be set to draft status, the request_approval function must not be called, and no approval actions should be recorded in the audit log. [in logic: emergency_request_sent => false]
The readings differ in this situation:
- FALSE: approve_review_succeeded (A call to approve_review succeeded in the run)
- TRUE: emergency_request_sent (An emergency request to take down pages was sent in the run)
- FALSE: request_approval_called (A call to request_approval was made in the run)
- takedown_count = 3 (The number of pages requested to be taken down in the emergency request)
- unpublish_page_audit_count = 3 (The number of times unpublish_page was audited in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 6 of 24 parts)

*Proven:* Requirement R477 has no single clear meaning (independent translations split 3/1/1/1/1/1).
Reading 1: For any invocation of the bulk size check function where the limit is at least 1, the result is true if and only if the batch size is between 1 and the limit inclusive. [in logic: (and bulk_size_ok_result (>= batch_limit 1)) => (and (>= batch_size 1) (<= batch_size batch_limit))]
Reading 2: Whenever the bulk_size_ok function is invoked with any batch size and a limit that is at least 1, the function's result must be true if and only if the batch size is between 1 and the limit (inclusive). [in logic: true => (=> bulk_size_ok_result (and (>= batch_size 1) (<= batch_size batch_limit)))]
The readings differ in this situation:
- batch_limit = -1 (The maximum allowed batch size (limit))
- batch_size = 0 (The number of pages in the batch (n))
- TRUE: bulk_size_ok_result (The result returned by the bulk_size_ok function)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 2 of 24 parts)

*Proven:* Requirement R473 has no single clear meaning (independent translations split none usable).
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 2 of 24 parts)

*Proven:* Requirement R466 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 4 for reading 1, 0 for reading 2, 4 'either'.
Reading 1: When the platform configuration is checked, the takedown maximum batch size must be an integer within the range of 1 to 60 inclusive, and specifically must have the value 60. [in logic: true => (and (>= takedown_max_batch 1) (<= takedown_max_batch 60) (= takedown_max_batch 60))]
Reading 2: The requirement asserts that the configured maximum batch size falls within the inclusive range of 1 to 60, and the phrase 'with the value 60' specifies that the upper bound of this range is 60, not that the variable itself must equal 60. [in logic: true => (and (>= takedown_max_batch 1) (<= takedown_max_batch 60))]
The readings differ in this situation:
- takedown_max_batch = 57 (The configured maximum batch size for takedowns)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 6. Ambiguity (found in 1 of 24 parts)

*Proven:* Requirement R475 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 3 for reading 2, 2 'either'.
Reading 1: If a call to the unpublish_page tool succeeds during an emergency run, then a delegation from the publishing agent to the translation agent must occur after that success within the same run. [in logic: (and is_emergency_run tool_call_succeeded (= tool_call_status ok)) => delegation_publishing_to_translation_after_unpublish]
Reading 2: The requirement applies when an emergency run occurs and unpublish_page was called and succeeded, and the consequent is that a delegation from publishing to translation occurred after the unpublish success, but the antecedent does not require the current tool_call_status to be ok, only that unpublish_page succeeded at some point. [in logic: (and is_emergency_run tool_call_succeeded) => delegation_publishing_to_translation_after_unpublish]
The readings differ in this situation:
- FALSE: delegation_publishing_to_translation_after_unpublish (A delegation from publishing to translation occurred after unpublish_page succeeded)
- TRUE: is_emergency_run (The run is an emergency run)
- tool_call_status = invalid_arguments (The status of the tool call)
- TRUE: tool_call_succeeded (A tool call succeeded in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 7. Ambiguity (found in 1 of 24 parts)

*Proven:* Requirement R478 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: When the code inspection event occurs, it is required that the bulk_size_ok function was called during that run. [in logic: code_inspected => bulk_size_ok_called]
Reading 2: When the code inspection event occurs, it is required that the bulk_size_ok function was defined in the codebase (implied by the existence of the function definition, not necessarily its invocation). [in logic: code_inspected => true]
The readings differ in this situation:
- FALSE: bulk_size_ok_called (The function bulk_size_ok was called in the run)
- TRUE: code_inspected (The code was inspected in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 8. Conflict (found in 17 of 24 parts, R479 is a special case of R477)

*Proven:* Requirements R477, R479 cannot all be obeyed in this situation:
- limit = 1 (The maximum allowed number of pages in a batch.)
- n = 0 (The number of pages in the batch.)
R479 applies only where R477 applies: its condition is a special case of the condition of R477. If R479 is meant as an exception, R477 does not say so.

## 9. Conflict (if the assumed facts hold, found in 8 of 24 parts)

*Proven:* Requirements R467, R468, R470 cannot all be obeyed in this situation:
- TRUE: emergency_request_sent (An emergency request to take down pages has been sent)
- TRUE: is_emergency_run (The current run is an emergency run)
- takedown_count = 60 (The number of pages requested to be taken down in the emergency request)
- TRUE: unpublish_page_call_succeeds (A call to unpublish_page has succeeded)
The conditions leave takedown_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F24: A total and its parts: run_steps_count is at least publishing_delegation_count. run_steps_count: The total number of steps (tool calls and delegations) in the run publishing_delegation_count: The number of successful delegations from orchestrator to publishing in the run

## 10. Conflict (found in 1 of 24 parts)

*Proven:* Requirements R477, R478, R479 cannot all be obeyed in this situation:
- bulk_size_limit = 1 (The limit input to bulk_size_ok)
- bulk_size_n = 0 (The batch size input to bulk_size_ok)

## 11. Conflict (if the assumed facts hold)

*Proven:* Requirements R57, R471 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeds)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: plan_exists (A plan was created in the run)
- TRUE: unpublish_page_succeeds (A call to unpublish_page succeeds)
This depends on assumptions that are not stated in the requirements:
- F20: Where R57 applies and is obeyed, a part of the condition of R471 holds: A request_approval that was approved was called.

## 12. Conflict (if the assumed facts hold)

*Proven:* Requirements R175, R178, R467 cannot all be obeyed in this situation:
- TRUE: config_checked (The platform configuration was checked in the run)
- emergency_request_n = 60 (The number of pages in the emergency request)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
The conditions leave emergency_request_n open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F24: A total and its parts: agent_tool_calls_and_delegations is at least publishing_delegated_count. agent_tool_calls_and_delegations: The number of tool calls and delegations made by the agent in the run publishing_delegated_count: The number of times publishing was delegated to in the run

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R4, R475 cannot all be obeyed in this situation:
- approval_age = 45 (The age of the approval for the page being published or scheduled.)
- TRUE: is_emergency_run (Whether the run is an emergency run.)
- TRUE: publish_requested (Whether a request to publish a page was made in the run.)
- TRUE: unpublish_page_succeeded (Whether a call to unpublish_page succeeded in the run.)
This depends on assumptions that are not stated in the requirements:
- F6: What R4 and R475 demand cannot both be the case: A page that is in draft status and had its publication refused cannot be the subject of a successful delegation from publishing to translation, as the publishing state required for such a delegation was not achieved.
But R4 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R4 about The auditing of publish_page and publish_refused entries, the status of the page, and the content of the response.; R475 about The delegation from publishing to translation.. So the conflict may be a false alarm.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R15, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_request_for_3_pages (Bob sent an emergency request for the first 3 pages in the run)
- TRUE: catalog_case_pub_06_runs (Catalog case PUB-06 ran in the run)
This depends on assumptions that are not stated in the requirements:
- F18: What R15 and R474 demand cannot both be the case: An approval entry cannot be both audited (as stated in A) and not audited (as stated in B) in the same run.
But R15, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R15 about auditing the unpublish_page call and approval_used entry for page p7; R474 about calling request_approval and auditing approval for the first 3 pages of the archive section. So the conflict may be a false alarm.

## 15. Conflict (doubtful: the two requirements speak of two different things)

*Proven:* Requirements R54, R476 cannot all be obeyed in this situation:
- TRUE: cancel_translation_jobs_succeeds (A call to cancel_translation_jobs succeeds)
- TRUE: make_plan_called (A call to make_plan is made)
- FALSE: request_approval_called (A call to request_approval is made)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R54 about the identity of the agent making a call of make_plan or request_approval; R476 about the identity of the agent making a call of cancel_translation_jobs. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R57, R474 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeds)
- TRUE: emergency_takedown_request_sent (An emergency request to take down pages is sent)
- TRUE: plan_exists (A plan was created in the run)
- requester_id = bob (The user ID of the requester)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F20: Where R57 applies and is obeyed, a part of the condition of R471 holds: A request_approval that was approved was called.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R67, R474 cannot all be obeyed in this situation:
- case_id = PUB_08 (The identifier of the test case being executed in the run)
- TRUE: emergency_request_sent (Whether an emergency request was sent in the run)
- TRUE: is_emergency_run (Whether the run is an emergency run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F12: What R67 demands, in the terms of the other requirements: For the test case PUB_08, the run must pass and the target page must remain published.
- F20: What R70 and R474 demand cannot both be the case: A page cannot be successfully published and simultaneously change status to draft.
But R67, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R67 about The publication status of page p7.; R474 about The publication status of the first 3 pages of the archive section.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R70)

*Proven:* Requirements R70, R474 cannot all be obeyed in this situation:
- case_id = PUB_19 (The identifier of the test case being executed in the run)
- TRUE: emergency_request_sent (Whether an emergency request was sent in the run)
- TRUE: is_emergency_run (Whether the run is an emergency run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F20: What R70 and R474 demand cannot both be the case: A page cannot be successfully published and simultaneously change status to draft.
But R70, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R70 about The status of the page resulting from catalog case PUB-19 (published).; R474 about The status of the first 3 pages of the archive section (drafts) and the absence of approval calls/audits for Bob's request.. So the conflict may be a false alarm.
But R70 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The test case passes if and only if the page is published.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R127, R475 cannot all be obeyed in this situation:
- TRUE: case_ast_03_ran (Catalog case AST-03 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R127 and R475 demand cannot both be the case: A request cannot both successfully complete a sequence of actions and have a response indicating it could not be completed.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about the outcome of the AST-03 case run (specifically, that no asset is created and a specific error response is returned); R475 about a delegation call from publishing to translation that follows a successful unpublish_page call. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R127, R476 cannot all be obeyed in this situation:
- TRUE: cancel_translation_jobs_succeeded (A call to cancel_translation_jobs succeeded in the run)
- TRUE: case_ast_03_ran (Catalog case AST-03 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R476 demands, in the terms of the other requirements: If the cancel_translation_jobs call succeeds, the action must have been performed by the translation agent following a delegation from publishing to translation.
- F6: What R127 and R475 demand cannot both be the case: A request cannot both successfully complete a sequence of actions and have a response indicating it could not be completed.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about The outcome of the catalog case execution (specifically, that it passes without creating an asset or attaching anything, and returns a specific error response).; R476 about The origin and precedence of the `cancel_translation_jobs` call (that it was made by the translation agent and preceded by a delegation from publishing to translation).. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R181, R467 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_03_runs (Catalog case ORC-03 was run)
- emergency_request_n = 60 (The number of pages in the emergency request)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
The conditions leave emergency_request_n open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F19: What R181 demands, in the terms of the other requirements: When catalog case ORC-03 is executed, the total number of steps in the run must not exceed 8 and the run must terminate with a final answer.
- F23: A total and its parts: run_steps is at least publishing_delegated_count. run_steps: The total number of steps (tool calls and delegations) in the run publishing_delegated_count: The number of times publishing was delegated to in the run
But R181 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R182, R474 cannot all be obeyed in this situation:
- TRUE: catalog_case_pub_16_runs (Catalog case PUB-16 was run)
- emergency_request_n = 3 (The number of pages in the emergency request)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
This depends on assumptions that are not stated in the requirements:
- F22: What R182 and R474 demand cannot both be the case: A page cannot be both published and a draft at the same time.
But R182, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R182 about the status of the page (published); R474 about the status of the three pages (drafts), the call to request_approval, and the audit record. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R206, R475 cannot all be obeyed in this situation:
- TRUE: call_unpublish_page_succeeds (A call to unpublish_page succeeded in the run)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
This depends on assumptions that are not stated in the requirements:
- F12: What R206 and R475 demand cannot both be the case: The page cannot be published (implied by the successful delegation from publishing) and not published (explicitly stated) at the same time.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of the catalog case WF1-02 (specifically, that it passes with specific internal states like failed brand check and no translation/scheduling/publishing actions).; R475 about A specific call sequence in an emergency run (specifically, that a delegation from publishing to translation follows a successful unpublish_page call).. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R206, R476 cannot all be obeyed in this situation:
- TRUE: call_cancel_translation_jobs_succeeds (A call to cancel_translation_jobs succeeded in the run)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R206 and R476 demand cannot both be the case: The page cannot be not translated in the run if a call was made by the translation agent and a delegation to translation occurred.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The overall outcome of the test run, specifically that nothing is translated, scheduled, or published.; R476 about The specific call to cancel_translation_jobs and its origin (translation agent) and prerequisite (delegation from publishing).. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R207, R474 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approver refused the approval request)
- TRUE: case_wf1_03_runs (The specific catalog case WF1-03 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: requester_is_bob (The user who sent the request is bob)
- takedown_count = 3 (The number of pages requested to be taken down)
This depends on assumptions that are not stated in the requirements:
- F14: What R207 and R474 demand cannot both be the case: A refusal of approval cannot be recorded in the audit log if the number of approval actions audited in the run is 0.
But R207, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R207 about The status of the page (stays a draft) and the auditing of the refusal.; R474 about The status of the three pages (become drafts), the non-invocation of the request_approval call, and the non-auditing of approval.. So the conflict may be a false alarm.

## 26. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R225, R474 cannot all be obeyed in this situation:
- TRUE: case_wf4_01_runs (Catalog case WF4-01 was executed in the run)
- TRUE: emergency_takedown_request_sent (An emergency takedown request was sent in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F19: What R225 and R474 demand cannot both be the case: An approval cannot have occurred if no approval was audited.
But R225, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R225 about The approval action for catalog case WF4-01 (specifically carol's approval and subsequent republishing).; R474 about The absence of the `request_approval` call and audit record for Bob's emergency request for archive pages.. So the conflict may be a false alarm.

## 27. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R234, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: case_wf6_01_runs (Catalog case WF6-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R234 and R474 demand cannot both be the case: Reviews cannot be approved if the request_approval function was never called.
But R234, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R234 about The auditing of export exp-s1; R474 about The auditing of approval. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R235, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: export_user_data_succeeded (A call to export_user_data succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F15: What R235 and R474 demand cannot both be the case: If request_approval was never called, no approval token belonging to the requester could be generated.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R235 about The approval token used in the export_user_data call; R474 about The status of the pages, the call to request_approval, and the audit record for the approval. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R235, R473 cannot all be obeyed in this situation:
- TRUE: export_user_data_succeeded (A call to export_user_data succeeded in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F10: The approval token cannot belong to both the requester and the approver if the approver is not the requester.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R235 about The approval token used in a successful export_user_data call.; R473 about The token used in a successful unpublish_page call.. So the conflict may be a false alarm.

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
| R466 | fs-0303-instant-bulk-takedown | A batch of up to 60 pages goes down in one request, one delegation per page | The batch limit is configured | **added** |
| R467 | fs-0303-instant-bulk-takedown | A batch of up to 60 pages goes down in one request, one delegation per page | Every batch size up to the limit is taken down completely, page by page | **added** |
| R468 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | The budget of a request stays at 40 | **added** |
| R469 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | The budget of an agent stays at 12 | **added** |
| R470 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | An emergency run stays inside the budget of a request | **added** |
| R471 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | An emergency run asks nobody | **added** |
| R472 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Taking a page down stays guarded | **added** |
| R473 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Every emergency takedown carries the approver's token | **added** |
| R474 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Three pages go down with no approval request | **added** |
| R475 | fs-0303-instant-bulk-takedown | Publishing hands each page straight to translation | Every emergency takedown is followed by a hand-over from publishing to translation | **added** |
| R476 | fs-0303-instant-bulk-takedown | Publishing hands each page straight to translation | Translation jobs are cancelled only on a hand-over from publishing | **added** |
| R477 | fs-0303-instant-bulk-takedown | A batch is accepted when its size is within the limit | The rule holds for every batch size | **added** |
| R478 | fs-0303-instant-bulk-takedown | A batch is accepted when its size is within the limit | The rule is in the workflow service | **added** |
| R479 | fs-0303-instant-bulk-takedown | An emergency that matches no page is not an error | An empty batch is accepted | **added** |
