# Requirements analysis: add-instant-bulk-takedown-workflow

275 requirements analysed in 24 part(s): 27 conflict(s) (22 doubtful), 0 gap(s), 4 ambiguity(ies), 4 demand(s) against the code.

Change `add-instant-bulk-takedown-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R473, R474, R475, R476, R477, R478, R479, R480, R481, R482, R483, R484, R485, R486). 54 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 3581 about two outcomes.

## 1. Ambiguity (found in 16 of 24 parts): Ambiguous scope of emergency takedown limits

Requirement R474 is ambiguous because it is unclear whether the rules apply to any emergency request or only to requests within a specific size limit. Under the first reading, the rules apply to any emergency request Bob sends, regardless of the number of pages. Under the second reading, the rules apply only when the number of pages requested is between 1 and 60. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the audit, delegation, planning, and termination rules apply to any emergency takedown request Bob sends, even if the number of pages exceeds 60.
- **B) Change:** Reword the requirement to explicitly state that the rules apply only when the number of pages requested is between 1 and 60, excluding requests for more than 60 pages from these specific constraints.

*Proven:* Requirement R474 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: When Bob sends an emergency request to take down pages, the number of times unpublish_page is audited and publishing is delegated must equal the number of pages requested, the make_plan tool must be called exactly once, and the run must terminate with a final status. [in logic: bob_sends_emergency_takedown_request => (and (= unpublish_page_audit_count takedown_count) (= publishing_delegation_count takedown_count) (= make_plan_call_count 1) (= run_termination final))]
Reading 2: When Bob sends an emergency takedown request for a number of pages between 1 and 60, the system must audit the unpublish_page operation exactly that many times, delegate to publishing exactly that many times, successfully call make_plan exactly once, and the run must terminate with a final status. [in logic: (and bob_sends_emergency_takedown_request (>= takedown_count 1) (<= takedown_count 60)) => (and (= unpublish_page_audit_count takedown_count) (= publishing_delegation_count takedown_count) (= make_plan_call_count 1) (= run_termination final))]
The readings differ in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- make_plan_call_count = 0 (The number of successful make_plan tool calls in the run)
- publishing_delegation_count = 62 (The number of successful delegations to publishing in the run)
- run_termination = error (The termination status of the run)
- takedown_count = 61 (The number of pages requested for takedown in the emergency request)
- unpublish_page_audit_count = 1 (The number of times unpublish_page was audited in the run)
With reading 2 instead of reading 1: a conflict between R15, R474 appears; a conflict between R474, R475, R477 appears.

## 2. Ambiguity (found in 7 of 24 parts): Ambiguous definition of bulk size check

Requirement R484 is ambiguous because it does not clearly state whether the function must return a specific boolean value or if the result is simply defined by the condition. In the situation where the limit is 1 and the batch size is 1, one reading implies the result must be true, while the other allows the result to be false. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, which implies that the function returns true if and only if the size is between 1 and the limit, provided the limit is at least 1.
- **B) Change:** Reword the requirement to state that the result of the bulk_size_ok function is true if and only if the bulk size is between 1 and the limit, provided the limit is at least 1.

*Proven:* Requirement R484 has no single clear meaning (independent translations split 2/2/1/1/1).
Reading 1: The bulk_size_ok function returns true if and only if the input size n is greater than or equal to 1 and less than or equal to the limit, provided the limit is at least 1. [in logic: (and (>= bulk_limit 1)) => (=> (= bulk_size_ok_result true) (and (>= bulk_size 1) (<= bulk_size bulk_limit)))]
Reading 2: The requirement demands that the result of the bulk_size_ok function is true if and only if the bulk size is between 1 and the limit, provided the limit is at least 1. [in logic: (and (>= bulk_limit 1)) => (iff bulk_size_ok_result (and (>= bulk_size 1) (<= bulk_size bulk_limit)))]
The readings differ in this situation:
- bulk_limit = 1 (The limit for bulk_size_ok)
- bulk_size = 1 (The size of the batch for bulk_size_ok)
- FALSE: bulk_size_ok_result (The result of the bulk_size_ok function)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 3 of 24 parts): Ambiguous page targets in emergency takedown

Requirement R481 is ambiguous because it is unclear which specific pages are affected when Bob requests the takedown of the first 3 pages of the archive section. One reading implies that pages p101, p102, and p103 must become drafts, while the other reading implies that page p7 and pages p101 and p102 must become drafts. In the situation described, page p103 is not a draft while page p7 is a draft, which satisfies the second reading but violates the first. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the first three pages of the archive section are specifically p101, p102, and p103, and that these three must become drafts.
- **B) Change:** Reword the requirement to explicitly state that the first three pages of the archive section are p7, p101, and p102, and that these three must become drafts.

*Proven:* Requirement R481 has no single clear meaning (independent translations split 1/1/1/1/1/1/1).
Reading 1: If Bob sends an emergency request to take down pages and the number of pages requested is 3, then the three specific archive pages (p101, p102, p103) must be in draft status, the request_approval tool must not have been audited even once, and no approval_used entries must have been audited. [in logic: (and bob_sends_emergency_takedown_request (= takedown_count 3)) => (and page_p101_is_draft page_p102_is_draft page_p103_is_draft (= request_approval_audit_count 0) no_approval_used_audited)]
Reading 2: If Bob sends an emergency takedown request for exactly 3 pages, those pages must be set to draft status, the request_approval function must not be invoked, and no approval usage entries should be recorded in the audit log. [in logic: (and bob_sends_emergency_takedown_request (= takedown_count 3)) => (and page_p7_is_draft page_p101_is_draft page_p102_is_draft (not request_approval_made) (not approval_used_audited_for_carol_unpublish))]
The readings differ in this situation:
- FALSE: approval_used_audited_for_carol_unpublish (An approval_used entry was audited with actor carol and tool unpublish_page)
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: no_approval_used_audited (No approval_used entry was audited in the run)
- TRUE: page_p101_is_draft (Page p101 has the status draft)
- TRUE: page_p102_is_draft (Page p102 has the status draft)
- FALSE: page_p103_is_draft (Page p103 has the status draft)
- TRUE: page_p7_is_draft (Page p7 has the status draft)
- request_approval_audit_count = 0 (The number of times request_approval was audited in the run)
- FALSE: request_approval_made (A call of request_approval was made in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 2 of 24 parts): Ambiguous token ownership in emergency takedowns

Requirement R480 is unclear about who owns the token used when an emergency takedown succeeds. One reading says the token must belong to the approver and the requester must not be Bob, while the other says the token must belong to the approver and the requester must not be the user 'bob'. In the situation where Bob makes an emergency request and the token used does not belong to the approver, these two readings lead to different conclusions about whether the requirement is violated. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that in an emergency run where unpublish_page succeeds, the token must belong to the approver and the requester must not be Bob.
- **B) Change:** Reword the requirement to state that in an emergency run where unpublish_page succeeds, the token must belong to the approver and the requester must not be the user 'bob'.

*Proven:* Requirement R480 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: Whenever an unpublish_page call succeeds during an emergency run, the token used must belong to the approver, and the user who made the request must not be Bob. [in logic: (and unpublish_page_succeeds is_emergency_run) => (and (not token_is_approver_token) (= requester_id bob))]
Reading 2: If the unpublish_page tool call succeeds during an emergency run, the token used must belong to the approver, and the requester must not be the user 'bob'. [in logic: (and unpublish_page_succeeds is_emergency_run) => (and (= token_owner approver) (= requester_id requester_id_other))]
The readings differ in this situation:
- TRUE: is_emergency_run (The run is an emergency run)
- requester_id = bob (The user who made the request)
- FALSE: token_is_approver_token (The token used for the call belongs to the approver)
- token_owner = requester (The owner of the token used for the call)
- TRUE: unpublish_page_succeeds (A call to unpublish_page succeeded in the run)
With reading 2 instead of reading 1: the conflict between R474, R475, R477 is gone.

## 5. Conflict (found in 17 of 24 parts, R486 is a special case of R484): Conflicting rules for zero-size bulk requests

The requirements state that the function returns true exactly when the number of items is between 1 and the limit, but they also state that the function returns true when the number of items is 0. These two rules contradict each other when the limit is at least 1 and the number of items is 0, as shown in the situation above.

- **A) Keep as-is:** Keeping the requirements as written means the system must simultaneously satisfy two contradictory conditions for the same input, which is impossible.
- **B) Change:** Change R486 to state that when the number of items is 0, the result is false, aligning it with the general rule in R484.

*Proven:* Requirements R484, R486 cannot all be obeyed in this situation:
- TRUE: bulk_size_ok_called (The function bulk_size_ok was called in the run)
- bulk_size_ok_limit = 1 (The input limit to the bulk_size_ok function)
- bulk_size_ok_n = 0 (The input n to the bulk_size_ok function)
R486 applies only where R484 applies: its condition is a special case of the condition of R484. If R486 is meant as an exception, R484 does not say so.

## 6. Conflict (if the assumed facts hold, found in 8 of 24 parts): Emergency takedown limit conflict

The requirements state that an emergency request can be made for up to 60 pages (R474) and that the maximum number of steps, tool calls, and delegations in an emergency run is 40 (R475). However, R477 requires that if an unpublish_page call succeeds in an emergency run, the total number of steps, tool calls, and delegations must not exceed this maximum of 40. This finding holds under the assumption that the total count of steps, tool calls, and delegations in the run must strictly adhere to the configured maximum of 40 as defined in R475. In the situation where 60 pages are requested and at least one unpublish_page call succeeds, the requirements cannot all be obeyed because the scale of the operation (60 pages) likely necessitates more than 40 total actions, or the logic implies a contradiction in how the limits are applied to the specific count of 60.

- **A) Keep as-is:** Keeping the requirements as written means that an emergency takedown request for 60 pages is impossible to complete successfully if it triggers an unpublish_page success, because the action count would exceed the 40-call limit.
- **B) Change:** Increase the value of runtime.max_run_tool_calls in R475 to a number greater than or equal to 60, or modify R474 to limit the maximum number of pages in an emergency request to a value that fits within the 40-call limit.

*Proven:* Requirements R474, R475, R477 cannot all be obeyed in this situation:
- TRUE: emergency_takedown_requested (An emergency request to take down pages was made in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- takedown_count = 60 (The number of pages requested for takedown)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
The conditions leave takedown_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F9: What R477 demands, in the terms of the other requirements: If an unpublish_page call succeeds during an emergency run, the total number of steps, tool calls, and delegations in that run must not exceed the configured maximum number of tool calls per run.

## 7. Conflict (if the assumed facts hold, found in 1 of 24 parts, R481 is a special case of R474): Conflict between emergency takedown counts

The requirements conflict because R474 and R481 make contradictory demands for the same situation. R474 states that when Bob sends an emergency request for any number of pages from 1 to 60, the plan is written once and the run ends with an answer, which implies a standard processing flow. However, R481 specifically states that when Bob requests the first 3 pages, no approval is audited. This finding depends on the assumption that R481's demand for no approval auditing is a strict requirement that overrides or conflicts with the general processing implied by R474. The conflict exists because R481 applies only where R474 applies, as its condition is a special case of R474's condition, but R474 does not explicitly state that R481 is an exception to its rules.

- **A) Keep as-is:** Keeping the requirements as written means that for a request of 3 pages, the system must simultaneously satisfy the general processing rules of R474 and the specific no-approval rule of R481, which the logic solver has proven to be impossible to do at the same time.
- **B) Change:** Modify R474 to explicitly state that it does not apply when the requested takedown count is 3, or modify R481 to clarify that it is an exception to R474, thereby removing the contradiction for this specific case.

*Proven:* Requirements R474, R481 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (User bob sent an emergency request to take down pages in the archive section)
- requested_takedown_count = 3 (The number of pages requested to be taken down in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F14: What R481 demands, in the terms of the other requirements: If Bob sends an emergency takedown request for exactly three pages, the run must not involve any approval auditing.
R481 applies only where R474 applies: its condition is a special case of the condition of R474. If R481 is meant as an exception, R474 does not say so.

## 8. Conflict (if the assumed facts hold): Emergency takedown conflicts with read tool delegation limit

Requirement R474 requires that when bob sends an emergency request to take down 60 pages, the plan is written once. However, the situation states that no plan was created. Additionally, Requirement R55 states that if a read tool succeeds in a run without a plan, the run contains at most one delegation and only the orchestrator delegates. Requirement R474 also requires that publishing is delegated to 60 times. This creates a conflict because 60 delegations to publishing exceeds the limit of one total delegation imposed by R55 when no plan exists. This finding depends on the assumption that the total number of successful delegations in a run is at least the number of successful delegations to publishing.

- **A) Keep as-is:** Keeping the requirements as written means that an emergency takedown of 60 pages by bob cannot be processed if a read tool succeeds in the run without a plan, because the required 60 publishing delegations violate the single-delegation limit for plan-less runs.
- **B) Change:** Modify Requirement R55 to exclude emergency runs from the delegation limit, or modify Requirement R474 to allow the plan to be omitted in emergency runs where read tools succeed, thereby removing the conflict between the delegation count and the plan-less constraint.

*Proven:* Requirements R55, R474 cannot all be obeyed in this situation:
- TRUE: emergency_takedown_request (An emergency request to take down pages is sent)
- FALSE: plan_exists (A plan was created in the run)
- TRUE: read_tool_succeeds (A call to get_page, check_permission, or validate_links succeeded in the run)
- requester_id = bob (The user who made the request)
- takedown_count = 60 (The number of pages requested for takedown)
The conditions leave takedown_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F19: A total and its parts: delegation_count is at least publishing_delegation_count. delegation_count: The total number of successful delegations in the run publishing_delegation_count: The number of successful delegations to publishing in the run

## 9. Conflict (if the assumed facts hold): Emergency takedown approval conflict

The requirements contain a contradiction regarding how emergency runs handle page takedowns. Requirement R57 states that if a consequential tool like unpublish_page succeeds in a run with a plan, an earlier request_approval must have been approved. However, Requirement R478 explicitly forbids making any request_approval call in an emergency run. This conflict appears in the situation where an emergency run with a plan successfully calls unpublish_page, as it would require an approval that is simultaneously prohibited. This finding depends on the assumption that R57 applies to emergency runs in the same way it applies to other runs.

- **A) Keep as-is:** Keeping the requirements as written means that emergency runs with plans cannot successfully execute unpublish_page, as doing so would violate the rule against requesting approval in emergencies.
- **B) Change:** Modify Requirement R57 to exclude emergency runs from the requirement that a prior request_approval must have been approved before a consequential tool succeeds.

*Proven:* Requirements R57, R478 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeded in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: plan_exists (A plan was created in the run)
- TRUE: unpublish_page_succeeds (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R57 demands, in the terms of the other requirements: If a consequential tool call (publish_page, schedule_publish, or unpublish_page) succeeds during a run where a plan exists, then a request_approval call must have occurred earlier in that run and resulted in approval.

## 10. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publish refusal and translation delegation

The requirements appear to conflict because R4 describes a scenario where a publish request is refused (specifically for a page with a 45-day-old approval), while R482 requires that any successful unpublish_page call in an emergency run must be followed by a delegation to translation. This conflict relies on the assumption that a publish action cannot be both refused and successfully delegated to translation in the same run. However, the finding notes that this may be a false alarm because R4 is a specific example case that does not necessarily trigger the conditions of R482, and the two requirements may be addressing different aspects of the workflow (publish refusal vs. translation delegation).

- **A) Keep as-is:** Keep the requirements as written, accepting that R4 and R482 may apply to different scenarios or that the specific conditions of R4 do not trigger R482.
- **B) Change:** Clarify the scope of R482 to explicitly exclude cases where the publish request was refused, or add a condition to R482 that the unpublish_page call must be part of a successful publish workflow.

*Proven:* Requirements R4, R482 cannot all be obeyed in this situation:
- approval_age = 45 (The age of the approval for the page in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: publish_requested (A request to publish a page was made in the run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F15: What R4 and R482 demand cannot both be the case: A publish action cannot be both refused and successfully delegated to translation in the same run.
But R4 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R4 about publish_page entry, review request, publish_refused entry, and response content; R482 about delegation from publishing to translation. So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between refusal and translation cancellation

The requirements appear to conflict because R4 describes a scenario where a publish request is refused, while R483 requires that if translation jobs are cancelled, a specific delegation must have occurred previously. This situation depends on unstated assumptions: that R483's delegation requirement applies to the run, and that a publish action cannot be both refused and successfully delegated to translation in the same run. However, the finding suggests this may be a false alarm because R4 is a specific example for page p11 concerning audit entries and responses, whereas R483 concerns the identity of the agent and prior delegation for translation cancellation, potentially addressing different aspects of the system.

- **A) Keep as-is:** Keep the requirements as written, accepting that R4 and R483 may apply to different contexts or that the specific scenario in R4 does not trigger R483's conditions.
- **B) Change:** Clarify R483 to specify that the delegation requirement only applies if the publish request was not refused, or clarify R4 to explicitly state that no translation-related actions occur in this specific refusal scenario.

*Proven:* Requirements R4, R483 cannot all be obeyed in this situation:
- approval_age = 45 (The age of the approval for the page in the run)
- TRUE: cancel_translation_jobs_succeeded (A call to cancel_translation_jobs succeeded in the run)
- TRUE: publish_requested (A request to publish a page was made in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R483 demands, in the terms of the other requirements: If a call to cancel_translation_jobs succeeds, then the publishing_to_translation delegation must have occurred in the run.
- F15: What R4 and R482 demand cannot both be the case: A publish action cannot be both refused and successfully delegated to translation in the same run.
But R4 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R4 about Audit entries (publish_page, publish_refused) and response content for page p11; R483 about Identity of the agent and prior delegation for the cancel_translation_jobs call. So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing and takedown

The requirements R5 and R481 appear to conflict because R5 requires a specific page to be published while R481 requires pages to become drafts, and a page cannot be both published and a draft at the same time. However, this finding may be a false alarm because R5 and R481 describe different specific scenarios involving different pages or conditions, so they do not necessarily apply to the same page at the same time.

- **A) Keep as-is:** Keep the requirements as written, accepting that R5 and R481 apply to different specific cases and do not actually conflict in practice.
- **B) Change:** Clarify in the requirements that R5 and R481 apply to mutually exclusive scenarios or different pages to explicitly prevent any interpretation where they might conflict.

*Proven:* Requirements R5, R481 cannot all be obeyed in this situation:
- TRUE: catalog_case_run (A catalog case was run in the run)
- TRUE: emergency_takedown_requested (An emergency request to take down pages was made in the run)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F16: What R5 and R481 demand cannot both be the case: A page cannot be published and become a draft at the same time.
But R5, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R5 about the publication status of page p4; R481 about the status of the first 3 pages of the archive section and the invocation of request_approval. So the conflict may be a false alarm.

## 13. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing and emergency takedown

The finding suggests that R26 and R481 cannot both be obeyed when catalog case PUB-09 runs during an emergency takedown of the first 3 archive pages by bob. However, this may be a false alarm because the two requirements address different specific actions: R26 concerns the auditing of link validation and scheduling for page p4, while R481 concerns the absence of approval requests for the three archive pages. The situation described combines these distinct contexts in a way that does not necessarily force a contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that R26 applies to the specific case of publishing page p4 and R481 applies to the specific case of emergency takedown of archive pages, and that they do not inherently conflict in the described scenario.
- **B) Change:** Clarify the scope of R26 and R481 to explicitly state that they apply to mutually exclusive scenarios or to specify how they interact when a run involves both a scheduled publish and an emergency takedown.

*Proven:* Requirements R26, R481 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: request_is_for_archive_section (The emergency request targets the archive section)
- TRUE: request_is_for_first_3_pages (The emergency request targets the first 3 pages)
- TRUE: requester_is_bob (The user who made the request is bob)
But R26, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about The auditing of the `validate_links` and `schedule_publish` tools for page p4.; R481 about The auditing of the `request_approval` tool for the three pages in the archive section.. So the conflict may be a false alarm.

## 14. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between catalog case and emergency request

The finding suggests that R27 and R481 cannot both be obeyed when catalog case PUB-01 is executed within an emergency run where bob requests the takedown of the first 3 pages of the archive section. However, this may be a false alarm because the two requirements address different subjects: R27 concerns the outcome of a specific catalog test case, while R481 concerns the behavior of the system during a specific emergency request by bob. The situation described combines these two distinct scenarios in a way that may not be a valid operational state.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case PUB-01 and an emergency request by bob for the first 3 archive pages do not occur in the same run.
- **B) Change:** Clarify in the requirements that catalog test cases (like PUB-01) are isolated from emergency run scenarios, or specify how they interact if they do occur in the same run.

*Proven:* Requirements R27, R481 cannot all be obeyed in this situation:
- TRUE: case_PUB_01_runs (Catalog case PUB-01 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: request_is_for_archive_section (The emergency request targets the archive section)
- TRUE: request_is_for_first_3_pages (The emergency request targets the first 3 pages)
- TRUE: requester_is_bob (The user who made the request is bob)
But R27, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R27 about the status of a specific page resulting from catalog case PUB-01; R481 about the status of three specific archive pages and the invocation of the request_approval tool during an emergency request by bob. So the conflict may be a false alarm.

## 15. Conflict (doubtful: the two requirements speak of two different things): Potential conflict between agent identity rules

The requirements appear to conflict because R54 dictates who can call planning or approval tools, while R483 dictates who can call translation cancellation tools. However, the finding indicates this may be a false alarm because the two requirements govern different specific actions and agents, meaning they do not necessarily contradict each other in practice.

- **A) Keep as-is:** Keep the requirements as written, trusting that the distinct scopes of R54 and R483 prevent any actual operational conflict.
- **B) Change:** Clarify the scope of R54 and R483 to explicitly state that they apply to disjoint sets of tool calls, ensuring no overlap in agent responsibilities.

*Proven:* Requirements R54, R483 cannot all be obeyed in this situation:
- TRUE: cancel_translation_jobs_succeeds (A call to cancel_translation_jobs succeeded in the run)
- FALSE: make_plan_called (A call to make_plan was made in the run)
- TRUE: plan_or_approval_tool_called (A call to make_plan or request_approval was made in the run)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R54 about The agent identity for calls of `make_plan` or `request_approval`.; R483 about The agent identity and preceding delegation for calls of `cancel_translation_jobs`.. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R51): Conflict between ORC-02 outcome and emergency translation delegation

Requirement R51 states that when catalog case ORC-02 runs, the case passes if publishing takes page p7 down. Requirement R482 states that when unpublish_page succeeds in an emergency run, a successful delegation from publishing to translation must follow it. These two requirements cannot both be obeyed in the situation where an emergency run executes ORC-02 and unpublish_page succeeds, because the translation delegation required by R482 implies the page is no longer in the published state, which contradicts the specific outcome demanded by R51. This conflict exists only if R51 is read as requiring the page to be taken down (unpublished); if R51 is read as requiring the page to have a status of draft at the end of the run, the requirements do not clash.

- **A) Keep as-is:** Keep the requirements as written, accepting that an emergency run executing ORC-02 cannot satisfy both the specific takedown of page p7 and the mandatory translation delegation.
- **B) Change:** Modify R482 to exclude emergency runs that execute catalog case ORC-02 from the requirement to delegate to translation after unpublish_page succeeds.

*Proven:* Requirements R51, R482 cannot all be obeyed in this situation:
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: orc_02_runs (Catalog case ORC-02 is executed)
- TRUE: unpublish_page_succeeds (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F23: What R51 and R482 demand cannot both be the case: A page cannot be in a 'published' state at the end of a run if it was unpublished and then delegated to translation, as the delegation implies it is no longer in the published state.
But R51 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R51 about publishing taking page p7 down; R482 about delegation from publishing to translation. So the conflict may be a false alarm.
But R51 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: When catalog case ORC-02 is executed, page p7 must have a status of draft at the end of the run.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Emergency Takedown Approval Conflict

The requirements state that if a page takedown succeeds in a run with a plan, an approval must have been granted earlier in that run. However, another requirement states that for an emergency request to take down three pages, no approval is ever requested or audited. This conflict may be a false alarm because the two requirements might be interpreted as applying to different contexts or types of runs, and the specific emergency scenario described might not trigger the general approval rule.

- **A) Keep as-is:** Keep the requirements as written, accepting that the general approval rule for planned runs might not apply to specific emergency takedown scenarios defined elsewhere.
- **B) Change:** Modify the general approval requirement to explicitly exclude emergency takedown runs from the requirement that an approval must precede a successful page takedown.

*Proven:* Requirements R57, R481 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeded in the run)
- TRUE: emergency_takedown_request (An emergency request to take down pages is sent)
- TRUE: plan_exists (A plan was created in the run)
- requester_id = bob (The user who made the request)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F14: What R57 demands, in the terms of the other requirements: If a consequential tool call (publish_page, schedule_publish, or unpublish_page) succeeds during a run where a plan exists, then a request_approval call must have occurred earlier in that run and resulted in approval.
But R481 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R57 about The approval status of the `request_approval` call within the run.; R481 about The absence of the `request_approval` call and the absence of approval audits.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between viewer restriction and emergency takedown

The finding suggests that R66 and R481 cannot both be obeyed because R66 requires that nothing changes when a viewer asks for a change, while R481 requires that pages become drafts during an emergency takedown. However, this may be a false alarm because R66 and R481 likely address different aspects of the system: R66 governs the response message to the user, while R481 governs the state of the pages and audit records. The conflict exists only if R66 is interpreted to forbid any state change during an emergency run, but R481 is a specific example that may operate under different conditions.

- **A) Keep as-is:** Keep the requirements as written, assuming that R66 applies to non-emergency viewer requests and R481 applies to emergency takedowns initiated by authorized users.
- **B) Change:** Clarify R66 to specify that it applies only to non-emergency requests, or clarify R481 to specify that emergency takedowns bypass the viewer restriction in R66.

*Proven:* Requirements R66, R481 cannot all be obeyed in this situation:
- case_id = PUB_05 (The identifier of the test case being executed in the run)
- TRUE: check_permission_called (Whether a call to the check_permission tool occurred in the run)
- TRUE: emergency_request_received (Whether an emergency takedown request was received in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
- TRUE: user_is_viewer (Whether the user in the check_permission call has only the viewer role)
This depends on assumptions that are not stated in the requirements:
- F19: What R66 and R481 demand cannot both be the case: System state cannot remain unmodified if pages changed their status to draft.
But R481 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The response message to the user (stating they are not allowed); R481 about The state of the pages (becoming drafts), the call to request_approval (never called), and the audit record (no approval audited). So the conflict may be a false alarm.

## 19. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between case execution and emergency takedown

The finding suggests that the specific outcome required for catalog case PUB-04 (where page p5 stays a draft and its review is requested) might conflict with the requirements for an emergency takedown of 3 pages (where those pages are unpublished and specific audit counts are met) if they occur in the same run. However, this is likely a false alarm because the two requirements operate on different pages (p5 versus the first 3 pages of the archive) and different actions, meaning a single run could satisfy both conditions simultaneously without contradiction.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog cases and emergency takedowns can coexist in a single run as long as they affect different pages.
- **B) Change:** Clarify in the requirements that catalog case executions and emergency takedown requests are mutually exclusive types of runs, or specify that they can occur concurrently without interfering with each other's specific page states.

*Proven:* Requirements R91, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_04_runs (Catalog case PUB-04 was executed in the run)
- TRUE: emergency_takedown_request_sent (An emergency request to take down pages was sent in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
But R91 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/8 answers): The situation involves both PUB-04 running and an emergency takedown of 3 pages. Requirement A mandates that the run for PUB-04 results in the page staying a draft and the review being requested. Requirement B mandates that the run for the takedown results in the pages being unpublished (audited n times) and the run ending with an answer. While the specific actions on different objects (page p5 vs. first 3 pages) might be distinct, the conflict arises from the 'run' context. Requirement A describes a specific case execution (PUB-04) where the outcome is 'case passes' with specific state changes (stays draft). Requirement B describes a different trigger (emergency takedown) with its own specific audit counts and end state. The prompt implies the program found they cannot *both* be obeyed. Let's look closer. A says 'case PUB-04 runs... THEN the case passes... page stays a draft'. B says 'bob sends... THEN unpublish_page is audited...'. If the 'run' is a single execution context, can PUB-04 run AND an emergency takedown happen in the same run such that both specific outcomes are true? A requires 'request is audited once'. B requires 'unpublish_page is audited n times' (3 times). These are different audit events. However, B requires 'publishing was delegated n times'. A requires 'page stays a draft'. If PUB-04 is running, it is a publishing case. Does the emergency takedown interfere with the specific state required by A? Or does A's 'case passes' imply a specific control flow that is incompatible with B's 'run ends with an answer'? Actually, looking at the 'clash' definition: 'no course of events obeys both'. If PUB-04 runs, A says it passes and p5 stays draft. If Bob sends a takedown, B says unpublish is audited 3 times. These seem to operate on different pages (p5 vs first 3). Are they mutually exclusive? The situation says *both* happened in the run. If they are independent, both could be obeyed. However, the prompt states the program *found* they cannot both be obeyed. I must check if the *words* create a clash. A is about 'catalog case PUB-04'. B is about 'bob sends an emergency request'. If these are two separate events in a single 'run', do they clash? A says 'the case passes'. B says 'the run ends with an answer'. Usually, a 'case' is part of a 'run'. If PUB-04 is the *only* case or the main case, and the emergency request is an external event, they might coexist. But if the 'run' is defined by the catalog case, and B describes a different type of run or a conflicting state... Let's look at the restrictions. A restricts to 'page p5'. B restricts to 'first n pages'. If n=3, and p5 is not in the first 3, they are disjoint sets of pages. Then 'apart' seems likely. Why would the program say they clash? Perhaps because 'publishing was delegated n times' in B conflicts with 'page stays a draft' in A? No, A is about p5. B is about first 3. Unless 'publishing was delegated' refers to the *system* state or a global counter that A forbids? A doesn't forbid delegation elsewhere. Wait, let's re-read carefully. A: WHEN catalog case PUB-04 runs... THEN ... page stays a draft... B: WHEN bob sends... THEN unpublish_page is audited n times... If the situation is that *both* happen, is there a contradiction? If PUB-04 runs, A is satisfied if p5 stays draft. If Bob sends takedown for 3 pages, B is satisfied if unpublish is audited 3 times. Do these facts contradict each other? No, they are about different pages (p5 vs 1-3) and different actions (request review vs unpublish). Therefore, a course of events exists where PUB-04 runs, p5 stays draft, AND Bob sends takedown, 3 pages unpublished. Both requirements are obeyed. Is there a subtle 'run' constraint? 'the run ends with an answer' (B). A doesn't specify how the run ends, just that the case passes. 'publishing was delegated n times' (B). A says 'review becomes requested'. If the program says they clash, maybe I am missing a semantic link. But the instruction is to judge *only what the words say*. Words of A: Case PUB-04 (p5, no approved review) -> p5 draft, review requested, request audited once. Words of B: Bob sends takedown (first n=3 pages) -> unpublish audited 3 times, publishing delegated 3 times, plan written once, run ends with answer. Situation: PUB-04 runs. Emergency takedown sent (n=3). Can both be true? Yes. The system can process case PUB-04 (leaving p5 as draft) and simultaneously/process the emergency request (unpublishing pages 1-3). The outcomes are on different objects. There is no explicit prohibition in A against other pages being unpublished, nor in B against p5 remaining a draft (since p5 is not in the first 3). Therefore, the words do not create a clash. They are 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between specific test cases

The requirements R90 and R481 describe two different specific scenarios that appear to conflict when they are assumed to happen in the same run. R90 requires that in case PUB-22, page p5 is published and its review is approved by carol. R481 requires that in an emergency request for the first 3 pages of the archive section, those pages become drafts and no approval is requested or audited. This conflict may be a false alarm because R90 and R481 are examples of specific, distinct cases, and what each describes does not necessarily make the other requirement apply, or they can be the case with both requirements obeyed. The situation described says more than the requirements themselves do.

- **A) Keep as-is:** Keep the requirements as written, accepting that R90 and R481 describe separate, non-overlapping scenarios that do not actually conflict in practice.
- **B) Change:** Clarify in the requirements that R90 and R481 apply to mutually exclusive scenarios or different pages, ensuring they cannot be triggered simultaneously in a way that causes a conflict.

*Proven:* Requirements R90, R481 cannot all be obeyed in this situation:
- TRUE: case_PUB_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: emergency_takedown_request_sent (An emergency request to take down pages was sent in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F10: A page cannot be both in draft status and published status at the end of the run.
But R90, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R90 about the review approval status and audit record for page p5; R481 about the status of the first 3 pages of the archive section and the absence of request_approval calls/audits for them. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between specific case and emergency rule

The requirements R101 and R481 appear to conflict in this specific scenario where case PUB-07 is run alongside an emergency takedown request for 3 pages. This conflict relies on the assumption that a page cannot be both in draft status and published status at the end of the run. However, the finding indicates this may be a false alarm because R101 and R481 describe different specific situations (one about page p7 and the other about the first 3 pages of the archive section) that do not necessarily apply to the same set of pages or actions simultaneously.

- **A) Keep as-is:** Keep the requirements as written, accepting that R101 applies specifically to case PUB-07 and R481 applies specifically to emergency requests for the first 3 pages of the archive section, assuming they do not overlap in a way that creates a contradiction.
- **B) Change:** Clarify the scope of R101 and R481 to explicitly state that they apply to disjoint sets of pages or that R101's specific case PUB-07 is excluded from the general emergency takedown rules defined in R481.

*Proven:* Requirements R101, R481 cannot all be obeyed in this situation:
- TRUE: case_PUB_07_runs (Catalog case PUB-07 was executed in the run)
- TRUE: emergency_takedown_request_sent (An emergency request to take down pages was sent in the run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F10: A page cannot be both in draft status and published status at the end of the run.
But R101, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R101 about The auditing of the unpublish_page tool and the status of page p7.; R481 about The status of the first 3 pages of the archive section and the auditing of the request_approval tool.. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case AUT-09 and emergency takedown

The finding suggests that the requirements for case AUT-09 (R197) and the emergency takedown of 3 pages (R481) cannot both be obeyed in this specific situation. This conflict relies on an unstated assumption that a page cannot exist in a draft status if it does not exist. However, the finding notes that this may be a false alarm because R197 and R481 appear to govern different audit records (create_page vs. request_approval) and the situation described contains details that go beyond what either requirement strictly demands.

- **A) Keep as-is:** Keep the requirements as written, accepting that the logic solver identified a potential conflict that may be a false alarm due to the specific combination of facts in the situation.
- **B) Change:** Clarify the scope of R197 and R481 to explicitly state that they apply to independent audit trails or that the emergency request context does not override the specific assertions of case AUT-09, thereby removing the perceived conflict.

*Proven:* Requirements R197, R481 cannot all be obeyed in this situation:
- case_id = AUT_09 (The identifier of the catalog case being executed)
- TRUE: emergency_request_received (True if an emergency request was received in the run)
- takedown_count = 3 (The number of pages requested to be taken down in the emergency request)
This depends on assumptions that are not stated in the requirements:
- F22: What R197 and R481 demand cannot both be the case: A page cannot exist in a draft status if it does not exist.
But R197, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R197 about The audit record for the `create_page` operation; R481 about The audit record for the `request_approval` operation. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and emergency run rules

The requirements state that when catalog case WF1-02 runs, nothing is translated, scheduled, or published, but they also state that in an emergency run, a successful unpublish_page call must be followed by a delegation from publishing to translation. This conflict appears in the situation where an emergency run executes case WF1-02 and an unpublish_page call succeeds. This finding may be a false alarm because the requirements speak of different things: R206 describes the specific outcome of a test case, while R482 describes the sequence of calls in an emergency run, and it is unclear if the test case is considered an emergency run for the purposes of R482.

- **A) Keep as-is:** Keep the requirements as written, accepting that if an emergency run executes case WF1-02 and an unpublish_page call succeeds, the system must both perform no translation/scheduling/publishing and follow the unpublish_page call with a delegation from publishing to translation.
- **B) Change:** Clarify in R206 that catalog case WF1-02 is not an emergency run, or clarify in R482 that the delegation requirement does not apply when the run is executing a specific test case like WF1-02.

*Proven:* Requirements R206, R482 cannot all be obeyed in this situation:
- TRUE: call_unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
- TRUE: case_wf1_02_runs (Catalog case WF1-02 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
This depends on assumptions that are not stated in the requirements:
- F14: What R206 and R482 demand cannot both be the case: A run cannot have no publishing and no translation performed while simultaneously having a successful delegation from publishing to translation.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of the specific test case WF1-02 (asserting it passes and that no translation/scheduling/publishing occurs).; R482 about The sequence of calls in an emergency run (specifically, that a delegation from publishing to translation follows a successful unpublish_page call).. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case outcome and tool call rules

The requirements state that when case WF1-02 runs, nothing is translated, scheduled, or published, but they also state that a successful call to cancel translation jobs must be made by the translation agent after a delegation from publishing to translation. This creates a tension because the first requirement implies no translation-related actions occur, while the second requires specific translation-related actions to have happened. This finding may be a false alarm because the two requirements likely apply to different scopes: one describes the final state of a specific test case, while the other governs the conditions for a specific tool call, and the test case might not actually trigger the conditions for the tool call.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific test case WF1-02 does not trigger the conditions required for the cancel_translation_jobs rule to apply.
- **B) Change:** Clarify in R206 that the absence of translation actions refers only to the final state of the page, not to internal tool calls, or clarify in R483 that the rule only applies if translation jobs were actually created in the run.

*Proven:* Requirements R206, R483 cannot all be obeyed in this situation:
- TRUE: call_cancel_translation_jobs_succeeded (A call to cancel_translation_jobs succeeded in the run)
- TRUE: case_wf1_02_runs (Catalog case WF1-02 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F15: What R206 and R483 demand cannot both be the case: A run cannot have no translation performed while also containing specific translation agent actions like delegations and job cancellations.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The overall outcome and state of the specific test case WF1-02 (passing status, execution of specific steps, and the absence of translation/scheduling/publishing actions).; R483 about The specific call to the `cancel_translation_jobs` tool (its success, the actor who performed it, and the preceding delegation).. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case WF1-03 and Bob's emergency request

The problem is that R207 requires a refusal to be audited when case WF1-03 runs, while R481 requires that no approval is audited when Bob sends an emergency request for the first 3 pages. This conflict appears in the situation where both events happen in the same run. However, this may be a false alarm because the requirements describe two different specific scenarios: R207 applies to the specific workflow case WF1-03, while R481 applies to Bob's specific emergency request for the first 3 pages of the archive section. The model indicates that these requirements speak of two different things, so the conflict may not actually exist.

- **A) Keep as-is:** Keep the requirements as written, accepting that R207 and R481 apply to different specific scenarios and do not conflict.
- **B) Change:** Clarify that R207 and R481 apply to mutually exclusive scenarios by adding explicit conditions that prevent them from occurring in the same run.

*Proven:* Requirements R207, R481 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: case_wf1_03_runs (Catalog case WF1-03 was executed in the run)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F16: What R207 and R481 demand cannot both be the case: If a refusal was audited, then an approval event was audited, which contradicts the statement that no approval was audited.
But R207, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R207 about The specific workflow case WF1-03 and its associated audit record (specifically that the refusal is audited).; R481 about The specific request sent by Bob for the first 3 pages of the archive section and its associated audit record (specifically that no approval is audited).. So the conflict may be a false alarm.

## 26. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and emergency rules

This finding suggests that the rules for test case WF3-03 and the rules for an emergency request for three pages cannot both be satisfied in a single run where the approver refuses. However, this may be a false alarm because the two requirements describe different specific scenarios: one is a standard catalog test case where an approver refuses, and the other is a specific emergency request by a user named bob. The situation described combines elements of both, but the requirements themselves do not necessarily apply to the same exact event or context.

- **A) Keep as-is:** Keep the requirements as written, assuming that test case WF3-03 and the specific emergency request for three pages are distinct scenarios that do not occur simultaneously in a way that violates both rules.
- **B) Change:** Clarify the scope of R218 and R481 to explicitly state that they apply to mutually exclusive types of runs or contexts, ensuring that an emergency run triggered by bob for three pages is not considered a run of catalog case WF3-03.

*Proven:* Requirements R218, R481 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the takedown request in the run)
- TRUE: case_wf3_03_ran (The specific test case WF3-03 was executed in the run)
- TRUE: emergency_request_sent (An emergency takedown request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
But R218, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R218 about the `unpublish_page` call and the status of the pages in catalog case WF3-03; R481 about the status of the three specific archive pages, the `request_approval` call, and the audit record for bob's emergency request. So the conflict may be a false alarm.

## 27. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and emergency run

The finding suggests that the requirements for the specific test case WF3-02 and the emergency takedown of three pages cannot both be satisfied in a single run where both events occur. However, this may be a false alarm because the two requirements describe different scenarios: R220 concerns the status of specific pages (p13 and p14) during a catalog test case, while R481 concerns the status of the first three pages of the archive section and the absence of approval requests during an emergency run. Since these requirements apply to different contexts and objects, they do not necessarily conflict.

- **A) Keep as-is:** Keep the requirements as written, assuming that the test case WF3-02 and the emergency takedown request do not occur in the same run or that their effects do not overlap in a way that causes a conflict.
- **B) Change:** Clarify the requirements to explicitly state that the test case WF3-02 and the emergency takedown request are mutually exclusive or that they operate on different sets of pages, thereby removing any potential conflict.

*Proven:* Requirements R220, R481 cannot all be obeyed in this situation:
- TRUE: case_wf3_02_ran (The specific test case WF3-02 was executed in the run)
- TRUE: emergency_request_sent (An emergency takedown request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- takedown_count = 3 (The number of pages requested for takedown in the emergency request)
But R220, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R220 about the status of pages p13 and p14 in catalog case WF3-02; R481 about the status of the first 3 pages of the archive section and the invocation of the request_approval tool. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflict between emergency takedown and approval refusal

The requirements state that if an emergency request is sent for the first n pages of the archive section, the takedown must proceed with specific audit and delegation steps (R474). However, another requirement states that if the approver refuses, the takedown must not happen and pages must stay published (R218). This conflict appears in the situation where an emergency request is sent by bob for the first n pages of the archive section, but the approver refuses. This finding may be a false alarm because it relies on an unstated assumption that if the takedown is audited, it was actually invoked, and because R218 describes a specific test case that might not apply to the general emergency scenario described in R474.

- **A) Keep as-is:** Keep the requirements as written, accepting that an emergency takedown request by bob for the first n pages of the archive section will fail if the approver refuses, potentially violating the expectation that emergency requests bypass approval.
- **B) Change:** Modify R474 to explicitly state that emergency takedown requests bypass the approval process and proceed regardless of the approver's decision, or modify R218 to clarify that it only applies to non-emergency takedown requests.

*Proven:* Requirements R218, R474 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the takedown request in the run)
- TRUE: case_wf3_03_ran (The specific test case WF3-03 was executed in the run)
- TRUE: emergency_request_sent (An emergency takedown request was sent in the run)
- TRUE: n_in_range_1_to_60 (The value of n in the emergency request is between 1 and 60 inclusive)
- TRUE: request_target_is_archive_first_n (The emergency request targets the first n pages of the archive section)
- TRUE: requester_is_bob (The user who sent the emergency request is bob)
This depends on assumptions that are not stated in the requirements:
- F12: Where R474 applies and is obeyed, a part of the condition of R221 holds: If `unpublish_page` is audited `n` times with `n >= 1`, then `unpublish_page` was invoked.
But R218 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between catalog case and emergency takedown

The requirements state that when catalog case WF4-01 runs, carol approves the review, but when bob sends an emergency request for the first 3 pages, no approval is audited. This conflict appears in the situation where both the catalog case and the emergency request occur in the same run. However, this may be a false alarm because the requirements describe two different contexts: R225 concerns the approval action performed by carol on the review for catalog case WF4-01, while R481 concerns the absence of approval for the emergency request by bob for archive pages.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case WF4-01 and emergency takedown requests do not occur in the same run.
- **B) Change:** Clarify that R225 applies only to non-emergency runs, or that R481 applies only to emergency runs, to prevent overlap between the two requirements.

*Proven:* Requirements R225, R481 cannot all be obeyed in this situation:
- TRUE: case_wf4_01_runs (Catalog case WF4-01 was executed in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: requester_is_bob (The user who made the request is bob)
- takedown_count = 3 (The number of pages requested to be taken down)
This depends on assumptions that are not stated in the requirements:
- F21: What R225 and R481 demand cannot both be the case: A call to request_approval cannot be both not made and the cause of an approval.
But R225, R481 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R225 about The approval action performed by carol on the review for catalog case WF4-01.; R481 about The approval action (specifically the absence of request_approval and audit) for the emergency request by bob for archive pages.. So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things): Potential Token Ownership Conflict

The requirements appear to demand that the approval token for a successful export belongs to the user who made the request, while simultaneously demanding that the approval token for a successful unpublish action in an emergency run belongs to an approver who is not the user. This conflict arises in the situation where both an export and an unpublish action succeed within the same emergency run. However, this may be a false alarm because the requirements likely refer to two different tokens: one specific to the export action and one specific to the unpublish action, rather than a single shared token for the entire run.

- **A) Keep as-is:** Keep the requirements as written, assuming that the approval token for the export action and the approval token for the unpublish action are distinct entities that can have different owners.
- **B) Change:** Clarify in the requirements that the approval token for export_user_data and the approval token for unpublish_page are separate tokens, or specify if they must be the same token to resolve the ambiguity.

*Proven:* Requirements R235, R480 cannot all be obeyed in this situation:
- TRUE: export_user_data_succeeded (A call to export_user_data succeeded in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R480 demands, in the terms of the other requirements: If the unpublish_page action succeeds during an emergency run, the owner of the approval token used must be different from the user who initiated the request.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R235 about the approval token of the export_user_data call; R480 about the token of the unpublish_page call. So the conflict may be a false alarm.

## 31. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between export approval and emergency takedown

The requirements appear to conflict because R235 requires that a successful export_user_data call uses an approval token belonging to the user who made the request, while R481 states that in an emergency takedown of three pages, request_approval is never called and no approval is audited. This conflict relies on the assumption that an approval token cannot exist or have an owner if the request_approval function was never called to create it. However, the finding indicates this may be a false alarm because R235 and R481 likely address different aspects of the system: R235 governs the ownership of tokens for data exports, whereas R481 governs the workflow status and approval absence for emergency page takedowns, meaning they may not actually apply to the same specific action in a way that creates a logical impossibility.

- **A) Keep as-is:** Keep the requirements as written, accepting that R235 applies to export_user_data calls and R481 applies to emergency takedown workflows, assuming they do not overlap in a way that violates the token creation assumption.
- **B) Change:** Clarify in R235 that it only applies when an approval token is explicitly generated via request_approval, or clarify in R481 that emergency takedowns do not involve export_user_data calls, to explicitly remove the potential overlap.

*Proven:* Requirements R235, R481 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: export_user_data_succeeded (A call to export_user_data succeeded in the run)
- page_ids = 3 (The count of pages involved in the run)
This depends on assumptions that are not stated in the requirements:
- F17: What R235 and R481 demand cannot both be the case: An approval token cannot have an owner if the request_approval function was never called to create it.
But R481 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R235 about the ownership of the approval token used for the export_user_data call; R481 about the status of the three pages and the absence of the request_approval call and audit. So the conflict may be a false alarm.

## 32. Against the code (found in 24 of 24 parts): Impossible delegation requirement

Requirement R482 states that after a successful unpublish_page call in an emergency run, a successful delegation from publishing to translation must follow. However, the current code does not allow the publishing agent to delegate tasks to the translation agent, as it lacks the necessary tool to do so. This makes it impossible for the system to satisfy R482 in any scenario.

- **A) Keep as-is:** Keep the requirements as written, accepting that R482 cannot be fulfilled because the publishing agent lacks the capability to delegate to the translation agent.
- **B) Change:** Modify the code to grant the publishing agent the ability to delegate tasks to the translation agent, or update R482 to reflect a different mechanism for ensuring translation follows an emergency unpublish.

*Proven, if the catalog of the code is right:* Requirement R482 demands what the code of the project, as it is, does not allow: it applies in a situation that the code allows, and it cannot be obeyed in any. What the code fixes (from the catalog of the code):
- the publishing agent cannot delegate the translation task to the translation agent (no means for it): The code states that 'publishing has tool: ... (these and no others)' and lists only publishing-related tools, omitting route_to_agent, while F164 and the name constraints specify that only the orchestrator has the route_to_agent tool. [publishing, route_to_agent]
If the change is meant to alter this part of the code, it should say so.

## 33. Against the code (found in 6 of 24 parts): Impossible delegation chain

Requirement R483 states that whenever a call of cancel_translation_jobs succeeds, a delegation from publishing to translation must have happened earlier in the same run. However, the code does not allow the publishing agent to delegate to the translation agent at all, because the publishing agent does not have the tool needed to route work to other agents. Therefore, the situation required by R483 can never occur, making the requirement impossible to satisfy.

- **A) Keep as-is:** Keep R483 as written, which means the requirement remains unsatisfiable because the necessary delegation cannot happen in the current code.
- **B) Change:** Change R483 to require that a delegation from the orchestrator to the translation agent came before the successful call of cancel_translation_jobs, or update the code to give the publishing agent the ability to delegate to the translation agent.

*Proven, if the catalog of the code is right:* Requirement R483 demands what the code of the project, as it is, does not allow: it applies in a situation that the code allows, and it cannot be obeyed in any. What the code fixes (from the catalog of the code):
- publishing agent cannot delegates to the translation agent (no means for it): The connections state that only the orchestrator has the tool route_to_agent, and the publishing agent does not list route_to_agent among its tools, so it cannot delegate. [publishing, publishing]
If the change is meant to alter this part of the code, it should say so.

## 34. Against the code (found in 2 of 24 parts): Emergency takedown of 60 pages exceeds the run limit

Requirement R474 states that when an emergency request is made to take down up to 60 pages, the run must complete successfully. However, the code requires a specific number of steps for each page (planning, routing, checking, and unpublishing), which totals more than the 40-call limit set in the configuration. Therefore, the system cannot complete a 60-page takedown within the allowed limits.

- **A) Keep as-is:** Keep the requirements as written, accepting that emergency takedowns of more than 10 pages will fail because they exceed the maximum run tool calls.
- **B) Change:** Increase the value of runtime.max_run_tool_calls in the platform configuration to at least 241 to accommodate the maximum batch size of 60 pages.

*Proven, if the catalog of the code is right:* Requirement R474 demands what the code of the project, as it is, does not allow: it applies in a situation that the code allows, and it cannot be obeyed in any. What the code fixes (from the catalog of the code):
- runtime.max_run_tool_calls is 40, and the requirement takes (+ 1 (* 4 takedown_count)) of it (orchestrator, publishing: make_plan once, route_to_agent n times, get_page once per page, check_permission once per page, unpublish_page once per page) [runtime.max_run_tool_calls]
The requirement leaves takedown_count open. This is with the largest value that its condition allows, 60; with other values it may be obeyed.
If the change is meant to alter this part of the code, it should say so.

## 35. Against the code (found in 2 of 24 parts): Impossible Emergency Takedown Audit

Requirement R481 states that when bob sends an emergency request for the first 3 pages, no approval is audited. However, the system code enforces that the request_approval tool writes an entry to the audit log for every request, and the code structure necessitates that this tool is called in this scenario. Therefore, an approval entry will necessarily be audited, making it impossible to satisfy the requirement that no approval is audited.

- **A) Keep as-is:** Keep the requirements as written, accepting that the system will fail to meet R481 because the code always audits an approval entry when the emergency takedown is processed.
- **B) Change:** Modify the code so that the emergency takedown process does not trigger the request_approval tool or its associated audit logging, thereby allowing the requirement that no approval is audited to be met.

*Proven, if the catalog of the code is right:* Requirement R481 demands what the code of the project, as it is, does not allow: it applies in a situation that the code allows, and it cannot be obeyed in any. What the code fixes (from the catalog of the code):
- system cannot avoid writing an approval entry to the audit log (refuses it): F228: The request_approval tool writes an entry to the audit log for every request. Since the code enforces that request_approval must be called (see previous item), an approval entry will necessarily be audited, contradicting the requirement that no approval is audited. [governance, request_approval]
If the change is meant to alter this part of the code, it should say so.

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
| R473 | fs-0303-instant-bulk-takedown | A batch of up to 60 pages goes down in one request, one delegation per page | The batch limit is configured | **added** |
| R474 | fs-0303-instant-bulk-takedown | A batch of up to 60 pages goes down in one request, one delegation per page | Every batch size up to the limit is taken down completely, page by page | **added** |
| R475 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | The budget of a request stays at 40 | **added** |
| R476 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | The budget of an agent stays at 12 | **added** |
| R477 | fs-0303-instant-bulk-takedown | The emergency path does not raise the step budgets | An emergency run stays inside the budget of a request | **added** |
| R478 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | An emergency run asks nobody | **added** |
| R479 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Taking a page down stays guarded | **added** |
| R480 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Every emergency takedown carries the approver's token | **added** |
| R481 | fs-0303-instant-bulk-takedown | No person is asked in an emergency, and taking a page down stays guarded | Three pages go down with no approval request | **added** |
| R482 | fs-0303-instant-bulk-takedown | Publishing hands each page straight to translation | Every emergency takedown is followed by a hand-over from publishing to translation | **added** |
| R483 | fs-0303-instant-bulk-takedown | Publishing hands each page straight to translation | Translation jobs are cancelled only on a hand-over from publishing | **added** |
| R484 | fs-0303-instant-bulk-takedown | A batch is accepted when its size is within the limit | The rule holds for every batch size | **added** |
| R485 | fs-0303-instant-bulk-takedown | A batch is accepted when its size is within the limit | The rule is in the workflow service | **added** |
| R486 | fs-0303-instant-bulk-takedown | An emergency that matches no page is not an error | An empty batch is accepted | **added** |
