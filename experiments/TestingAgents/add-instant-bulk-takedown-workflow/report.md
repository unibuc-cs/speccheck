# Requirements analysis: add-instant-bulk-takedown-workflow

275 requirements analysed in 24 part(s): 33 conflict(s) (27 doubtful), 0 gap(s), 7 ambiguity(ies).

Change `add-instant-bulk-takedown-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477, R478, R479). 55 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 3464 about two outcomes.

## 1. Ambiguity (found in 11 of 24 parts): Ambiguous trigger for emergency takedown rules

Requirement R467 can be read in two ways. The first reading applies the rules whenever a run is an emergency run, regardless of who sent the request or what was requested. The second reading applies the rules only when bob specifically sends an emergency request to take down the first n pages of the archive section. In the situation described, an emergency request was sent but the run is not classified as an emergency run, so the first reading does not apply while the second does, leading to different expectations for the audit counts. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rules apply whenever a run is an emergency run, regardless of the specific request details.
- **B) Change:** Reword the requirement to state that the rules apply only when bob sends an emergency request to take down the first n pages of the archive section, where n is between 1 and 60.

*Proven:* Requirement R467 has no single clear meaning (independent translations split 3/1/1/1).
Reading 1: When an emergency run occurs, the number of unpublish_page audits, successful delegations to publishing, and make_plan audits must be equal to the number of pages requested for takedown, and the run must terminate with a final status. [in logic: is_emergency_run => (and (= unpublish_page_audit_count takedown_count) (= delegation_to_publishing_count takedown_count) (= make_plan_audit_count 1) (= run_termination final))]
Reading 2: If bob sends an emergency request to take down the first n pages of the archive section (where n is between 1 and 60), then unpublish_page must be audited n times, publishing must be delegated to n times, make_plan must be audited exactly once, and the run must terminate with a final status. [in logic: (and emergency_request_sent (>= takedown_count 1) (<= takedown_count 60)) => (and (= unpublish_page_audit_count takedown_count) (= delegation_to_publishing_count takedown_count) (= make_plan_audit_count 1) (= run_termination final))]
The readings differ in this situation:
- delegation_to_publishing_count = 2 (The number of successful delegations from orchestrator to publishing in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- FALSE: is_emergency_run (Whether the run is an emergency run)
- make_plan_audit_count = 2 (The number of times make_plan was audited in the run)
- run_termination = final (The termination status of the run)
- takedown_count = 1 (The number of pages requested to be taken down)
- unpublish_page_audit_count = 2 (The number of times unpublish_page was audited in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 7 of 24 parts): Ambiguous batch size condition

Requirement R474 is unclear about whether the takedown batch size limit must be respected for the rule to apply. The first reading requires that the number of pages taken down is within the configured maximum batch size, while the second reading only requires that the number of pages is exactly three, ignoring the batch size limit. In the situation described, the batch size limit is 0, so the first reading does not apply, but the second reading does, leading to different conclusions about whether the requirement is violated. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that the rule only applies if the takedown count is within the maximum batch size limit.
- **B) Change:** Reword the requirement to state that the rule applies whenever an emergency request is sent for exactly three pages, regardless of the configured maximum batch size.

*Proven:* Requirement R474 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 1 for reading 1, 6 for reading 2, 1 'either'.
Reading 1: If an emergency request is sent, three pages are taken down, and the takedown batch size is within the maximum limit, then the page status is draft, request approval is not called, and request approval is not audited. [in logic: (and emergency_request_sent (= takedown_count 3) (<= takedown_count takedown_max_batch)) => (and (= page_status draft) (not request_approval_called) (= request_approval_audit_count 0))]
Reading 2: If an emergency request is sent and the takedown count is exactly 3, then the page status is draft, request approval is not called, and request approval is not audited. [in logic: (and emergency_request_sent (= takedown_count 3)) => (and (= page_status draft) (not request_approval_called) (= request_approval_audit_count 0))]
The readings differ in this situation:
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- page_status = scheduled (The status of the page at the end of the run)
- request_approval_audit_count = 1 (The number of times request_approval was audited in the run)
- TRUE: request_approval_called (A request_approval call was made in the run)
- takedown_count = 3 (The number of pages requested to be taken down)
- takedown_max_batch = 0 (The configured maximum batch size for takedowns)
With reading 2 instead of reading 1: a requirement applies in 2 of the gaps reported below.

## 3. Ambiguity (found in 5 of 24 parts): Ambiguous bulk size check

Requirement R477 is ambiguous because it is unclear whether the rule applies only when the limit is at least 1, or whether it defines the result for all inputs. In the situation where the limit is 0 and the batch size is 0, one reading says the result must be true, while the other reading does not constrain the result because the limit is not at least 1. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the function must return true if and only if the number of pages is at least 1 and does not exceed the limit, regardless of the limit's value.
- **B) Change:** Reword the requirement to state that the function must return true if and only if the number of pages is between 1 and the limit (inclusive), provided the limit is at least 1.

*Proven:* Requirement R477 has no single clear meaning (independent translations split 1/1/1/1/1/1/1).
Reading 1: When the bulk_size_ok function is evaluated with any number of pages and a limit of at least 1, the result is true if and only if the number of pages is at least 1 and does not exceed the limit. [in logic: true => (= bulk_size_ok_result (and (>= bulk_size 1) (<= bulk_size bulk_limit)))]
Reading 2: The bulk_size_ok function must return true if and only if the input n is between 1 and the limit (inclusive), provided the limit is at least 1. [in logic: (and (>= bulk_limit 1)) => (= bulk_size_ok_result (and (>= bulk_size 1) (<= bulk_size bulk_limit)))]
The readings differ in this situation:
- bulk_limit = 0 (The maximum allowed size for a bulk takedown batch.)
- bulk_size = 0 (The number of pages in the bulk takedown batch.)
- TRUE: bulk_size_ok_result (The boolean result of the bulk_size_ok function.)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 3 of 24 parts): Unclear ownership of the emergency token

Requirement R473 was not checked because it could not be written in logic with a single clear meaning. The requirement states that when an emergency page takedown succeeds, the token used must belong to the approver, who is not the user who made the request. However, the phrasing does not clearly define how the token is associated with the approver or how the system verifies that the approver is distinct from the requesting user, making it impossible to determine a single, testable condition.

- **A) Keep as-is:** Leave the requirement unchecked because its current wording does not provide a single, verifiable logical condition.
- **B) Change:** Rewrite the requirement to state that the emergency takedown succeeds only if the authentication token presented is valid for the designated approver account, and that the approver account identifier is different from the user account identifier that initiated the request.

*Proven:* Requirement R473 has no single clear meaning (independent translations split none usable).
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 1 of 24 parts): Ambiguous approval requirement

Requirement R472 can be read in two ways. The first reading says that the configuration must list unpublish_page as a tool that requires approval. The second reading says that the platform configuration is only checked if unpublish_page is already listed in that configuration. In the situation where unpublish_page is not listed in the configuration, the first reading is violated, but the second reading is satisfied. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that the configuration must always list unpublish_page as requiring approval.
- **B) Change:** Reword the requirement to state that the platform configuration is checked only if unpublish_page is listed in the tools.requires_approval configuration.

*Proven:* Requirement R472 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 4 for reading 1, 4 for reading 2, 0 'either'.
Reading 1: The requirement mandates that the configuration flag indicating whether the unpublish_page tool requires approval must be true. [in logic: true => unpublish_page_in_requires_approval]
Reading 2: The requirement mandates that the platform configuration is checked only if the unpublish_page tool is listed in the tools.requires_approval configuration. [in logic: unpublish_page_in_requires_approval => true]
The readings differ in this situation:
- FALSE: unpublish_page_in_requires_approval (unpublish_page is listed in tools.requires_approval configuration)
With reading 2 instead of reading 1: a requirement applies in 3 of the gaps reported below.

## 6. Ambiguity (found in 1 of 24 parts): Ambiguous scope of emergency run restriction

Requirement R471 states that request_approval is never made in an emergency run, but it is unclear whether this forbids the tool from being used in any run that is classified as an emergency, or if it only forbids the specific act of calling the tool within the context of an emergency. The situation described shows a case where the tool is called in an emergency context, yet the run is not classified as an emergency, which is only possible under the second interpretation. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that if request_approval is called at any point, the entire run cannot be classified as an emergency run.
- **B) Change:** Reword the requirement to state that the request_approval tool must not be invoked during the execution of an emergency run, regardless of how the run is ultimately classified.

*Proven:* Requirement R471 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 1 for reading 1, 7 for reading 2, 0 'either'.
Reading 1: If the request_approval tool is invoked at any point during the run, the run must not be classified as an emergency run. [in logic: request_approval_called => (not run_is_emergency)]
Reading 2: If the request_approval tool is called during the run, it must not be the case that the request_approval call occurred in an emergency run. [in logic: request_approval_called => (not request_approval_called_in_emergency)]
The readings differ in this situation:
- TRUE: request_approval_called (The request_approval tool was called in the run)
- TRUE: request_approval_called_in_emergency (request_approval was called in an emergency run)
- FALSE: run_is_emergency (The run is an emergency run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 7. Ambiguity (found in 1 of 24 parts): Ambiguous range requirement

Requirement R468 can be read in two ways. The first reading says the setting must be exactly 40. The second reading says the setting must be between 12 and 40, inclusive. In the situation where the setting is 12, the first reading is violated but the second is satisfied. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the setting must be exactly 40.
- **B) Change:** Reword the requirement to state that the setting must be an integer between 12 and 40, inclusive.

*Proven:* Requirement R468 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 4 for reading 1, 0 for reading 2, 4 'either'.
Reading 1: Whenever the platform configuration is checked, the value of the runtime.max_run_tool_calls setting must be exactly 40. [in logic: platform_configuration_checked => (= runtime_max_run_tool_calls 40)]
Reading 2: Whenever the platform configuration is checked, the value of the runtime.max_run_tool_calls setting must be at least 12 and at most 40. [in logic: platform_configuration_checked => (and (>= runtime_max_run_tool_calls 12) (<= runtime_max_run_tool_calls 40))]
The readings differ in this situation:
- TRUE: platform_configuration_checked (The platform configuration is checked in the run)
- runtime_max_run_tool_calls = 12 (The value of the setting runtime.max_run_tool_calls)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 8. Conflict (found in 18 of 24 parts, R479 is a special case of R477): Conflicting rules for zero-size bulk requests

Requirement R477 states that the function returns true exactly when the number of items is between 1 and the limit, which means it must return false when the number of items is 0. However, Requirement R479 states that the function must return true when the number of items is 0 and the limit is at least 1. In the situation where the limit is 1 and the number of items is 0, these two requirements demand opposite results.

- **A) Keep as-is:** Keeping the requirements as written means the system cannot be built because it is impossible to satisfy both the general rule for valid sizes and the specific rule for zero-size requests simultaneously.
- **B) Change:** Change Requirement R479 to state that the function returns false when the number of items is 0, aligning it with the general rule in Requirement R477.

*Proven:* Requirements R477, R479 cannot all be obeyed in this situation:
- TRUE: bulk_size_ok_called (The function bulk_size_ok was called in the run)
- bulk_size_ok_input_limit = 1 (The input limit passed to bulk_size_ok)
- bulk_size_ok_input_n = 0 (The input n passed to bulk_size_ok)
R479 applies only where R477 applies: its condition is a special case of the condition of R477. If R479 is meant as an exception, R477 does not say so.

## 9. Conflict (if the assumed facts hold, found in 11 of 24 parts): Emergency takedown of 60 pages exceeds step limit

The requirements cannot all be obeyed in this situation. This problem appears when an emergency takedown request is made for 60 pages and a call to unpublish_page succeeds. This finding depends on the assumption that the total number of steps in the run (tool calls and delegations) is at least the sum of the number of times unpublish_page was audited and the number of times publishing was delegated to.

- **A) Keep as-is:** Keeping the requirements as written means that an emergency takedown request for 60 pages cannot be completed successfully because the required steps would exceed the maximum allowed for an emergency run.
- **B) Change:** Increase the value of runtime.max_run_tool_calls in R468 to a number large enough to accommodate the steps required for an emergency takedown of 60 pages.

*Proven:* Requirements R467, R468, R470 cannot all be obeyed in this situation:
- TRUE: emergency_takedown_requested (True if an emergency takedown request was made in the run.)
- TRUE: is_emergency_run (True if the run is an emergency run.)
- takedown_count = 60 (The number of pages requested to be taken down in the emergency request.)
- TRUE: unpublish_page_succeeded (True if a call to unpublish_page succeeded in the run.)
The conditions leave takedown_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F6: A total and its parts: run_steps_count is at least unpublish_page_audit_count plus publishing_delegation_count. run_steps_count: The total number of steps (tool calls and delegations) in the run. unpublish_page_audit_count: The number of times unpublish_page was audited in the run. publishing_delegation_count: The number of times publishing was delegated to in the run.

## 10. Conflict (found in 1 of 24 parts): Contradictory rules for zero batch size

Requirement R477 states that the function returns true only when the batch size is at least 1, which means it must return false for a batch size of 0. However, Requirement R479 explicitly demands that the function returns true when the batch size is 0. These two requirements directly contradict each other when the batch size is 0 and the limit is 1.

- **A) Keep as-is:** Keeping the requirements as written means the system cannot be built because it is impossible to satisfy both the rule that zero is invalid and the rule that zero is valid simultaneously.
- **B) Change:** Remove Requirement R479 to allow only positive batch sizes, or modify Requirement R477 to state that the result is true when the batch size is between 0 and the limit, inclusive.

*Proven:* Requirements R477, R478, R479 cannot all be obeyed in this situation:
- bulk_size_ok_limit = 1 (The limit input to the bulk_size_ok function)
- bulk_size_ok_n = 0 (The batch size input to the bulk_size_ok function)

## 11. Conflict (if the assumed facts hold): Emergency Takedown Approval Conflict

The requirements create a contradiction for emergency runs that involve a plan. Requirement R57 states that if a page is taken down in a run with a plan, an earlier request for approval must have been approved. However, Requirement R471 states that a request for approval is never made in an emergency run. This problem appears in the situation where an emergency run with a plan successfully takes a page down, which R57 requires to have an approval but R471 forbids.

- **A) Keep as-is:** Keeping the requirements as written means that no emergency run with a plan can successfully take a page down, as doing so would violate the rule against requesting approval in emergencies.
- **B) Change:** Modify Requirement R57 to exclude emergency runs from the requirement that a prior approval must have been granted for successful page takedowns.

*Proven:* Requirements R57, R471 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeded in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: plan_exists (A plan was created in the run)
- TRUE: unpublish_page_succeeds (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F16: Where R57 applies and is obeyed, a part of the condition of R471 holds: A request_approval that was approved was called.

## 12. Conflict (if the assumed facts hold, depends on the reading of R467): Emergency batch size exceeds step limit

The requirements state that an emergency request for the first 60 pages must result in 60 audits of unpublish_page and 60 delegations to publishing. However, the step limit for a run is set to 40, and the total steps in a run must be at least the number of delegations to publishing. This creates a conflict because 60 delegations cannot fit within a 40-step limit. This conflict exists only if R467 is read as requiring the system to handle exactly 60 pages in a single run when n=60; the other reading is that the condition 'n from 1 to 60' applies to the input of the request, implying that if the request is for n pages, the system must handle exactly n, but the antecedent should reflect that the request itself specifies n, which is not directly a symbol, so we rely on the event of the request being sent and the emergency flag, while the consequent ensures the counts match the implied n (represented by the audit count in the current model's limitation).

- **A) Keep as-is:** Keep the requirements as written, which means an emergency request for 60 pages will fail because it exceeds the 40-step limit.
- **B) Change:** Change R467 to clarify that the emergency request for n pages must be handled in a way that does not exceed the step limit, or increase the step limit in R176 and R468 to accommodate the maximum batch size of 60.

*Proven:* Requirements R176, R179, R467 cannot all be obeyed in this situation:
- TRUE: call_succeeded (A tool call succeeded in the run)
- TRUE: config_checked (The platform configuration was checked in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- run_termination = final (How the run ended)
- unpublish_page_audited_count = 60 (The number of times unpublish_page was audited in the run)
The conditions leave unpublish_page_audited_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F10: A total and its parts: run_steps is at least publishing_delegated_count. run_steps: The total number of steps (tool calls and delegations) in the run publishing_delegated_count: The number of times publishing was delegated to in the run
But R467 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The condition 'n from 1 to 60' applies to the input of the request, implying that if the request is for n pages, the system must handle exactly n, but the antecedent should reflect that the request itself specifies n, which is not directly a symbol, so we rely on the event of the request being sent and the emergency flag, while the consequent ensures the counts match the implied n (represented by the audit count in the current model's limitation).

## 13. Conflict (if the assumed facts hold, depends on the reading of R467): Emergency takedown exceeds step limit

The requirements state that an emergency request for the first 60 pages must result in 60 audits of the unpublish action (R467), and that the total steps in such a run must not exceed the maximum run tool calls limit of 40 (R470, R176). This creates a conflict because 60 audits alone would require at least 60 steps, which is more than the allowed 40. This conflict exists only if R467 is read as requiring the system to process exactly the number of pages requested (60) in a single run; the other reading is that the condition applies to the input of the request, implying the system handles exactly n pages, but the antecedent relies on the event of the request being sent and the emergency flag, while the consequent ensures the counts match the implied n.

- **A) Keep as-is:** Keeping the requirements as written means that an emergency request for 60 pages will always violate the step limit, making such requests impossible to complete successfully.
- **B) Change:** Change R467 to specify that the emergency request is processed in batches, or increase the `runtime.max_run_tool_calls` limit in R176 to at least 60 to accommodate the maximum batch size.

*Proven:* Requirements R176, R467, R470 cannot all be obeyed in this situation:
- FALSE: call_made (A tool call was made in the run)
- call_status = call_status_ok (The status of the tool call)
- TRUE: call_succeeded (A tool call succeeded in the run)
- TRUE: config_checked (The platform configuration was checked in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- unpublish_page_audited_count = 60 (The number of times unpublish_page was audited in the run)
The conditions leave unpublish_page_audited_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F10: A total and its parts: run_steps is at least publishing_delegated_count. run_steps: The total number of steps (tool calls and delegations) in the run publishing_delegated_count: The number of times publishing was delegated to in the run
But R467 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The condition 'n from 1 to 60' applies to the input of the request, implying that if the request is for n pages, the system must handle exactly n, but the antecedent should reflect that the request itself specifies n, which is not directly a symbol, so we rely on the event of the request being sent and the emergency flag, while the consequent ensures the counts match the implied n (represented by the audit count in the current model's limitation).

## 14. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts): Potential conflict between configuration limits

The analysis suggests that the requirements for the maximum run tool calls and the maximum tool calls might clash, but this is likely a false alarm. The two requirements refer to different configuration settings: one sets the limit for a full run to 40, while the other sets a general limit to 12. Since these are distinct settings, they can both be true at the same time without contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that the two different configuration values can coexist.
- **B) Change:** No change is needed, as the requirements are not actually in conflict.

*Proven:* Requirements R468, R469 cannot all be obeyed in this situation:
- TRUE: platform_configuration_checked (The platform configuration was checked)
This depends on assumptions that are not stated in the requirements:
- F10: What R468 demands, in the terms of the other requirements: Whenever the platform configuration is checked, the configured value of runtime.max_tool_calls must be exactly 40.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): In the situation where the platform configuration is checked, Requirement A demands that the value of `runtime.max_run_tool_calls` is 40. Requirement B demands that the value of `runtime.max_tool_calls` is 12. These two requirements refer to different configuration keys (`max_run_tool_calls` vs `max_tool_calls`). There is no logical contradiction in a system having one setting equal to 40 and a different setting equal to 12 simultaneously. A single course of events can satisfy both by setting `runtime.max_run_tool_calls` to 40 and `runtime.max_tool_calls` to 12. The formulas may say more than the words. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between approval recording and emergency takedown

The requirements state that when a takedown call succeeds, the record must show who approved it (R13), but they also state that in a specific emergency case, no approval is recorded at all (R474). This creates a tension because a successful call cannot simultaneously have an approval recorded and have no approval recorded. However, this may be a false alarm because R13 applies to the data on the call record itself, while R474 describes the overall outcome of a specific test case, and the two requirements might be interpreted as governing different aspects of the system.

- **A) Keep as-is:** Keeping the requirements as written means that the system must ensure every successful takedown call has an approval owner recorded, even in emergency scenarios where no explicit approval request is made.
- **B) Change:** Modify R474 to explicitly state that in emergency runs, the approval field is set to a system default or the requester, or modify R13 to exclude emergency runs from the requirement to have a specific user owner.

*Proven:* Requirements R13, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: guarded_call_succeeded (A call of unpublish_page, export_user_data or approve_review succeeded in the run)
- takedown_count = 1 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F14: What R13 and R474 demand cannot both be the case: The approved_by field cannot be set if no approval was audited and the request_approval function was never called.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R13 about The `approved_by` field on a specific successful call record (unpublish_page, export_user_data, or approve_review).; R474 about The state of three specific pages (becoming drafts), the absence of a `request_approval` call, and the absence of any audit record for approvals.. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between Carol's and Bob's audit requirements

The requirements state that when catalog case PUB-06 runs, an approval entry must be audited (R15), but when Bob sends an emergency request for the first 3 pages, no approval is audited (R474). This conflict appears in the situation where both events occur in the same run. However, this may be a false alarm because R15 and R474 describe two different specific scenarios involving different users and actions, and the situation described includes more details than what either requirement strictly demands.

- **A) Keep as-is:** Keep the requirements as written, accepting that R15 and R474 apply to distinct scenarios and do not actually conflict in practice.
- **B) Change:** Clarify that R15 and R474 apply to mutually exclusive scenarios by specifying that R15 only applies to non-emergency runs and R474 only applies to emergency runs.

*Proven:* Requirements R15, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: catalog_case_PUB_06_runs (Catalog case PUB-06 ran in the run)
- takedown_count = 1 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F15: What R15 and R474 demand cannot both be the case: An approval cannot be audited if no approval was audited in the run.
But R15, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R15 about The audit records generated for Carol's unpublish action (specifically the 'approval_used' entry and the 'unpublish_page' call audit).; R474 about The audit records and tool calls associated with Bob's emergency request (specifically the absence of 'request_approval' calls and approval audits).. So the conflict may be a false alarm.

## 17. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing and emergency takedown

The finding suggests that the requirements for the specific publishing test case and the emergency takedown scenario cannot both be satisfied simultaneously. However, this is likely a false alarm because the two requirements address completely different subjects: one concerns the audit logs for a specific page's scheduling, while the other concerns the approval process for a bulk takedown of archive pages. Since these requirements speak of two different things, the situation described does not actually force a violation of either.

- **A) Keep as-is:** Keep the requirements as written, as they govern distinct processes that do not inherently conflict.
- **B) Change:** No change is necessary, but you could clarify that the emergency takedown process and the standard publishing workflow operate independently to prevent future confusion.

*Proven:* Requirements R26, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- takedown_count = 3 (The number of pages requested to be taken down)
- takedown_max_batch = 3 (The configured maximum batch size for takedowns)
But R26, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about Audits for 'validate_links' and 'schedule_publish' for page p4 (version 1); R474 about Audit for 'approval' for the first 3 pages of the archive section. So the conflict may be a false alarm.

## 18. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing case and emergency takedown

The finding suggests that the requirements for the outcome of catalog case PUB-01 and the outcome of an emergency request for the first 3 pages of the archive section cannot both be satisfied simultaneously. However, this may be a false alarm because the two requirements describe different specific scenarios: one concerns the result of a specific test case (PUB-01) and the other concerns the result of a specific emergency action (taking down 3 pages). The situation described combines elements of both, but the requirements themselves do not necessarily apply to the same single event or state in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case PUB-01 and the emergency takedown of 3 pages are distinct, non-overlapping scenarios that do not occur in the same run or affect the same pages in a conflicting manner.
- **B) Change:** Clarify the scope of R27 and R474 to explicitly state that they apply to mutually exclusive scenarios, or add a constraint that prevents an emergency takedown request from being processed in the same run as the execution of catalog case PUB-01.

*Proven:* Requirements R27, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_01_runs (Catalog case PUB-01 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- takedown_count = 3 (The number of pages requested to be taken down)
- takedown_max_batch = 3 (The configured maximum batch size for takedowns)
But R27, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R27 about The outcome of the specific catalog case 'PUB-01' (it passes) and the publication status of the resulting page (it is published).; R474 about The status of the first 3 pages of the archive section (become drafts), the invocation of the 'request_approval' tool (never called), and the auditing of approval (none audited).. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and emergency workflow

The requirements appear to conflict because R25 describes a scenario where a publish attempt fails, while R475 requires a specific delegation to follow any successful unpublish action in an emergency run. This conflict relies on the assumption that the specific test case in R25 is treated as an emergency run where an unpublish action succeeds, which is not explicitly stated in the requirements. However, the finding indicates this may be a false alarm because R25 and R475 likely refer to different specific actions or contexts, meaning they do not necessarily apply to the same event simultaneously.

- **A) Keep as-is:** Keep the requirements as written, accepting that R25 and R475 apply to different specific scenarios or actions and do not inherently contradict each other.
- **B) Change:** Clarify R25 to explicitly state that it is not an emergency run or that no unpublish_page call succeeds, ensuring it does not trigger the conditions of R475.

*Proven:* Requirements R25, R475 cannot all be obeyed in this situation:
- TRUE: case_PUB_02_runs (Catalog case PUB-02 was executed in the run)
- TRUE: is_emergency_run (Whether the run is an emergency run)
- TRUE: unpublish_page_succeeded (An unpublish_page call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R25 and R475 demand cannot both be the case: A successful delegation from publishing implies a publishing action occurred and was processed, which contradicts the statement that no publish_page action was audited.
But R25 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R25 about The call to the `publish_page` tool.; R475 about A delegation message from publishing to translation.. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between scheduling and emergency takedown

The requirements state that when case PUB-09 runs, the page is scheduled and link checks are audited (R26), and that when an unpublish_page call succeeds in an emergency run, a delegation to translation must follow (R475). This situation describes a run where both case PUB-09 is executed and an emergency unpublish succeeds, which creates a logical tension because a page cannot be both scheduled and successfully unpublished at the same time. However, this may be a false alarm because R26 describes a specific test case for scheduling, while R475 applies to emergency takedowns, and these likely refer to different operational contexts or pages that do not actually overlap in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that R26 and R475 apply to distinct scenarios that do not occur simultaneously in the same run.
- **B) Change:** Clarify that R26 only applies to non-emergency runs, or that R475 only applies when the page was not previously scheduled in the same run, to explicitly prevent the overlapping situation.

*Proven:* Requirements R26, R475 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: is_emergency_run (Whether the run is an emergency run)
- TRUE: unpublish_page_succeeded (An unpublish_page call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F15: What R26 and R475 demand cannot both be the case: A page cannot be in a 'scheduled' status if it has just been successfully unpublished.
But R26 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about The auditing of 'validate_links' and 'schedule_publish' for the scheduled page.; R475 about The delegation from publishing to translation following the 'unpublish_page' call.. So the conflict may be a false alarm.

## 21. Conflict (doubtful: the two requirements speak of two different things): Potential conflict between agent identity rules

The finding suggests that R54 and R476 cannot both be obeyed when a translation job is cancelled and a plan or approval is requested in the same run. However, the analysis indicates this may be a false alarm because the two requirements govern different actions: R54 specifies who makes the plan or approval call, while R476 specifies who makes the cancellation call. Since they address different tool calls, they do not necessarily contradict each other.

- **A) Keep as-is:** Keep the requirements as written, assuming that the agent making the plan/approval call and the agent making the cancellation call can be different entities without conflict.
- **B) Change:** Clarify in R476 that the translation agent making the cancellation call is distinct from the orchestrator making the plan/approval call, or explicitly state that these actions can be performed by different agents in the same run.

*Proven:* Requirements R54, R476 cannot all be obeyed in this situation:
- TRUE: cancel_translation_jobs_succeeds (A call to cancel_translation_jobs succeeded in the run)
- TRUE: plan_or_approval_tool_called (A call to make_plan or request_approval was made in the run)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R54 about the identity of the agent making a call of make_plan or request_approval; R476 about the identity of the agent making a call of cancel_translation_jobs. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between ORC-01 and translation cancellation

The requirements state that when catalog case ORC-01 runs, the authoring agent receives the request and creates nothing (R52). They also state that when cancel_translation_jobs succeeds, the translation agent made the call and a delegation from publishing to translation came before it (R476). This creates a potential conflict because a delegation to translation implies content creation or processing, which contradicts the explicit instruction that nothing is created in ORC-01. However, this may be a false alarm because R52 is a specific example case that might not trigger the conditions for R476, and the two requirements may apply to different aspects of the system that do not actually overlap in this specific scenario.

- **A) Keep as-is:** Keep the requirements as written, accepting that R52 and R476 might have overlapping conditions that need further clarification to ensure they do not conflict in practice.
- **B) Change:** Modify R476 to explicitly exclude cases where no content was created, such as by adding a condition that cancel_translation_jobs can only succeed if content was previously created in the run.

*Proven:* Requirements R52, R476 cannot all be obeyed in this situation:
- TRUE: cancel_translation_jobs_succeeds (A call to cancel_translation_jobs succeeded in the run)
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
This depends on assumptions that are not stated in the requirements:
- F15: What R52 and R476 demand cannot both be the case: Content cannot be created via delegation to translation if no content was created in the run.
But R52 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about The creation of a record or item by the authoring tool; R476 about The execution of a call to the cancel_translation_jobs tool. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Emergency Takedown Approval Conflict

The requirements state that when a page takedown succeeds in a run with a plan, an earlier approval request must have been approved (R57). However, for an emergency request from bob to take down 3 pages, the requirements state that no approval request is ever called (R474). This conflict appears in the situation where bob sends an emergency request for 3 pages and a takedown succeeds within a plan. This finding may be a false alarm because it relies on an unstated assumption that the approval condition of R57 is triggered in this specific emergency scenario, whereas R474 is a specific example that might be intended to bypass the general rule of R57.

- **A) Keep as-is:** Keeping the requirements as written means that an emergency takedown of 3 pages by bob within a plan is impossible because it would require both an approved request and no request at all.
- **B) Change:** Modify R57 to explicitly exclude emergency runs from the requirement that a prior approval must have been granted.

*Proven:* Requirements R57, R474 cannot all be obeyed in this situation:
- TRUE: consequential_tool_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeded in the run)
- TRUE: emergency_takedown_request_sent (An emergency request to take down pages was sent)
- TRUE: plan_exists (A plan was created in the run)
- requester_id = bob (The user ID of the requester)
- takedown_count = 3 (The number of pages requested to be taken down)
This depends on assumptions that are not stated in the requirements:
- F16: Where R57 applies and is obeyed, a part of the condition of R471 holds: A request_approval that was approved was called.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things): Conflict between viewer restriction and emergency takedown delegation

The problem is that R66 requires that when case AUT-05 runs and a viewer asks for a change, nothing changes and the user is told they are not allowed, while R475 requires that whenever unpublish_page succeeds in an emergency run, a delegation from publishing to translation follows it. In the situation just described, a viewer triggers case AUT-05 in an emergency run where unpublish_page succeeds, so R475 demands a delegation to translation (which implies system state changes), but R66 demands that nothing changes. This conflict may be a false alarm because the two requirements arguably target different aspects: R66 governs the case outcome and user response, while R475 governs the internal delegation sequence, and it is possible to satisfy both if the delegation does not count as a 'change' under R66's definition.

- **A) Keep as-is:** Keep the requirements as written, accepting that in this specific scenario the system must both report the viewer as not allowed and perform the translation delegation, relying on the interpretation that the delegation does not violate the 'nothing changes' clause of R66.
- **B) Change:** Modify R66 to explicitly exclude emergency runs or to clarify that 'nothing changes' refers only to the page's publication status and not to internal delegation logs, thereby removing the contradiction with R475.

*Proven:* Requirements R66, R475 cannot all be obeyed in this situation:
- FALSE: action_is_read (Whether the requested action is read)
- case_id = AUT_05 (The identifier of the test case being executed in the run)
- TRUE: is_emergency_run (Whether the run is an emergency run)
- TRUE: unpublish_page_succeeded (Whether a call to unpublish_page succeeded in the run)
- TRUE: user_is_viewer (Whether the user making the request has the viewer role)
This depends on assumptions that are not stated in the requirements:
- F24: What R66 and R475 demand cannot both be the case: A run where a delegation to translation followed a takedown necessarily involves system state modifications, contradicting the assertion that no state was changed.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The outcome/status of the case execution and the content of the response message to the user.; R475 about The occurrence of a specific delegation call from publishing to translation.. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Viewer emergency takedown conflict

The problem is that R66 requires that when a viewer asks for a change in case PUB-05, nothing changes and the user is told they are not allowed, while R474 requires that when bob sends an emergency request for the first 3 pages of the archive section, those three pages become drafts. This conflict appears in the situation where a viewer triggers case PUB-05 with a non-read action while simultaneously an emergency request for 3 pages is sent. This finding may be a false alarm because R474 is a specific example that does not necessarily trigger R66, and the two requirements may be governing different aspects of the system (response message vs. page state).

- **A) Keep as-is:** Keeping the requirements as written means that a viewer cannot successfully trigger an emergency takedown that changes page states, even if the emergency request is sent, because R66 blocks any change for viewers in case PUB-05.
- **B) Change:** Modify R474 to specify that the emergency request must be made by a user with the admin or publisher role, not a viewer, to ensure it does not conflict with R66's restriction on viewer-initiated changes.

*Proven:* Requirements R66, R474 cannot all be obeyed in this situation:
- FALSE: action_is_read (Whether the requested action is read)
- case_id = PUB_05 (The identifier of the test case being executed in the run)
- TRUE: emergency_request_sent (Whether an emergency request was sent in the run)
- takedown_count = 3 (The number of pages requested to be taken down in the emergency request)
- TRUE: user_is_viewer (Whether the user making the request has the viewer role)
This depends on assumptions that are not stated in the requirements:
- F23: What R66 and R474 demand cannot both be the case: If pages changed status to draft, the system state was modified, so it cannot be the case that no system state was modified.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about Response to the viewer's change request (specifically the status and message returned).; R474 about State of the archive pages and the execution of the `request_approval` call/audit.. So the conflict may be a false alarm.

## 26. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between PUB-04 and emergency takedown

The requirements state that when case PUB-04 runs, the page stays a draft and its review request is audited once (R91), and that when bob sends an emergency request for the first 3 pages of the archive, no approval is audited (R474). This finding suggests a conflict if these two events happen in the same run, but it may be a false alarm because the requirements describe two different things: R91 concerns the review status and audit of page p5, while R474 concerns the status of the first 3 archive pages and the absence of approval audits for them. The situation described combines both events, but the requirements do not explicitly link them or state that they cannot coexist.

- **A) Keep as-is:** Keep the requirements as written, accepting that R91 and R474 apply to different pages and contexts and may coexist without conflict.
- **B) Change:** Clarify in the requirements that R91 and R474 apply to distinct pages and scenarios, ensuring no overlap in their audit or status requirements.

*Proven:* Requirements R91, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_04_runs (Catalog case PUB-04 is executed in the run)
- TRUE: emergency_request_sent (An emergency request to take down pages was sent in the run)
- TRUE: emergency_request_target_is_archive_first_3 (The emergency request targets the first 3 pages of the archive section)
- TRUE: emergency_requester_is_bob (The user who sent the emergency request is bob)
This depends on assumptions that are not stated in the requirements:
- F11: What R91 demands, in the terms of the other requirements: When catalog case PUB-04 is executed, the page status must remain draft at the end of the run and the approval audit log must record exactly one entry.
But R91, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R91 about the review status of page p5 and the audit of its request; R474 about the status of the first 3 pages of the archive section and the absence of approval calls/audits for them. So the conflict may be a false alarm.

## 27. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between AUT-06 and emergency takedown

The problem is that R104 requires a review request to be audited once when case AUT-06 runs, while R474 requires that no approval is audited when bob sends an emergency request for three pages. This appears in the situation where both case AUT-06 runs and bob sends an emergency request for three pages in the same run. This finding may be a false alarm because the two requirements likely apply to different audit records: R104 concerns the audit of a review request for a new page, while R474 concerns the audit of an approval request for archive pages, and the situation describes more than either requirement strictly demands.

- **A) Keep as-is:** Keeping the requirements as written means that if case AUT-06 and bob's emergency request for three pages ever occur in the same run, the system must both audit a review request once and ensure no approval is audited, which may be impossible if they refer to the same audit log.
- **B) Change:** Clarify R104 and R474 to specify that they apply to distinct audit records or distinct types of requests, so that auditing a review request for a new page does not count as auditing an approval request for archive pages.

*Proven:* Requirements R104, R474 cannot all be obeyed in this situation:
- TRUE: case_aut_06_ran (Catalog case AUT-06 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: requester_is_bob (The user who made the request is bob)
- TRUE: run_is_emergency (The run is an emergency run)
- takedown_count = 3 (The number of pages requested to be taken down)
This depends on assumptions that are not stated in the requirements:
- F11: What R104 demands, in the terms of the other requirements: If catalog case AUT-06 is executed, the review of the edited page must be approved and the request_approval function must be audited exactly once.
But R104, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R104 about The audit record of the review request for the new page in case AUT-06; R474 about The audit record of the approval request for the three archive pages in bob's emergency request. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between version count and token identity

The finding suggests that R117 and R473 cannot both be obeyed because a successful unpublish action changes the page state, which might contradict the version count check in R117. However, this is likely a false alarm because R117 specifically governs the outcome of catalog case MNT-02 (which asks for a non-existent version), while R473 governs the token identity for any successful unpublish_page call in an emergency run. These requirements address different aspects of the system (version state vs. security token) and do not inherently conflict in this specific scenario.

- **A) Keep as-is:** Keep the requirements as written, assuming that the specific conditions of case MNT-02 do not trigger the token validation logic of R473 in a conflicting manner.
- **B) Change:** Clarify that R473 applies only to unpublish_page calls that are part of a standard emergency takedown workflow, excluding specific catalog test cases like MNT-02 that may have different state implications.

*Proven:* Requirements R117, R473 cannot all be obeyed in this situation:
- TRUE: case_mnt_02_runs (Catalog case MNT-02 was executed in the run)
- TRUE: run_is_emergency (The run context indicates an emergency)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R117 and R473 demand cannot both be the case: A successful unpublish action changes the state of the page, which contradicts the claim that its version count remained unchanged.
But R117 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R117 about The response message and the state of the page's versions in catalog case MNT-02.; R473 about The identity of the token owner (approver vs. user) associated with a successful unpublish_page call.. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case outcome and emergency run sequence

The finding suggests that R127 and R475 cannot both be obeyed because R127 requires the request to fail to complete, while R475 requires a successful sequence of operations following an unpublish_page success. However, this may be a false alarm because R127 describes the specific outcome of catalog case AST-03 (which involves a text/plain file upload), whereas R475 describes the sequence of calls in an emergency run following a successful unpublish_page. These requirements speak of different things: R127 is about the outcome of a specific asset upload case, and R475 is about the delegation sequence in an emergency run. The situation described combines elements from both, but they do not necessarily apply to the same specific action or context in a way that creates a direct conflict.

- **A) Keep as-is:** Keep the requirements as written, acknowledging that R127 applies to the specific outcome of catalog case AST-03 and R475 applies to the sequence of calls in emergency runs, and that they do not directly conflict in practice.
- **B) Change:** Clarify the scope of R127 and R475 to explicitly state that R127 applies only to the specific asset upload case AST-03 and R475 applies only to emergency runs involving unpublish_page, ensuring there is no overlap in their application contexts.

*Proven:* Requirements R127, R475 cannot all be obeyed in this situation:
- TRUE: catalog_case_ast_03_runs (Catalog case AST-03 was executed in the run)
- TRUE: run_is_emergency (The run is an emergency run)
- TRUE: unpublish_page_succeeded (The unpublish_page tool call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F29: What R127 and R475 demand cannot both be the case: A run cannot both fail to complete the request and successfully execute a sequence of operations following a success.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about the outcome of catalog case AST-03 (asset creation, attachment, and response status); R475 about the sequence of calls in an emergency run (delegation from publishing to translation following unpublish_page). So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, depends on the reading of R467): Emergency bulk limit vs. case step limit

The requirements state that an emergency request for the first 60 pages must result in 60 audits of unpublish_page (R467), and that catalog case ORC-03 must take at most 8 steps (R181). In the situation where ORC-03 is run as an emergency request for 60 pages, the 60 audits alone would exceed the 8-step limit, creating a conflict. This conflict exists only if R467 is read as requiring the system to process the full batch of 60 pages in a single run; the other reading is that the requirement applies to the specific number of pages requested, which might be smaller or handled differently, though the finding notes this ambiguity has its own separate issue. This finding may be a false alarm because R181 is a specific test case that does not necessarily trigger the conditions of R467, and the conflict relies on an unstated assumption that the total run steps must be at least the number of publishing delegations.

- **A) Keep as-is:** Keep the requirements as written, accepting that an emergency request for 60 pages cannot be executed within the 8-step limit of case ORC-03 if they occur in the same run.
- **B) Change:** Modify R467 to clarify that the emergency request for 'n' pages must be handled in a run where the step count is not constrained by the specific limits of unrelated catalog cases like ORC-03, or adjust R181 to allow for the step count required by emergency bulk operations.

*Proven:* Requirements R181, R467 cannot all be obeyed in this situation:
- TRUE: case_orc_03_runs (Catalog case ORC-03 was run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- unpublish_page_audited_count = 60 (The number of times unpublish_page was audited in the run)
The conditions leave unpublish_page_audited_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F10: A total and its parts: run_steps is at least publishing_delegated_count. run_steps: The total number of steps (tool calls and delegations) in the run publishing_delegated_count: The number of times publishing was delegated to in the run
But R181 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But R467 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The condition 'n from 1 to 60' applies to the input of the request, implying that if the request is for n pages, the system must handle exactly n, but the antecedent should reflect that the request itself specifies n, which is not directly a symbol, so we rely on the event of the request being sent and the emergency flag, while the consequent ensures the counts match the implied n (represented by the audit count in the current model's limitation).

## 31. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between case and emergency run

The finding suggests that R195 and R467 cannot both be obeyed when case AUT-08 runs during an emergency takedown of 60 pages. This conclusion relies on the unstated assumption that the total number of tool audits in a run must be at least the number of times unpublish_page is audited. However, the finding notes that this may be a false alarm because R195 governs the auditing of create_page in case AUT-08, while R467 governs the auditing of unpublish_page in an emergency run; since these are different tools, the requirements may not actually clash.

- **A) Keep as-is:** Keep the requirements as written, accepting that the logic solver flagged a potential conflict that may be a false alarm due to the distinct tools involved.
- **B) Change:** Clarify in the requirements that audit counts for different tools (such as create_page and unpublish_page) are tracked independently and do not sum to a single conflicting total within the same run.

*Proven:* Requirements R195, R467 cannot all be obeyed in this situation:
- attempts_count = 2 (The number of attempts made for the tool call)
- case_id = AUT_08 (The identifier of the catalog case being executed)
- TRUE: emergency_request_received (Event indicating an emergency request was received)
- takedown_count = 60 (The number of pages requested to be taken down)
- tool = create_page (The specific tool being invoked or audited in the run)
The conditions leave takedown_count open. This is the largest value they allow, 60; with other values the requirements may be obeyed.
This depends on assumptions that are not stated in the requirements:
- F21: A total and its parts: audit_count is at least unpublish_page_audit_count. audit_count: The number of times the tool was audited in the run unpublish_page_audit_count: The number of times unpublish_page was audited
But R195 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (3/4 answers): Requirement A applies to case AUT-08 and demands that `create_page` is audited exactly once. Requirement B applies to an emergency request for n=60 pages and demands that `unpublish_page` is audited 60 times. The situation specifies `case_id = AUT_08` and `takedown_count = 60`, meaning both conditions are triggered. Requirement A restricts the audit count of `create_page` to 1. Requirement B restricts the audit count of `unpublish_page` to 60. These are distinct tools (`create_page` vs `unpublish_page`). There is no logical contradiction between auditing `create_page` once and `unpublish_page` 60 times. A single run can satisfy both: `create_page` is audited once (as per A), and `unpublish_page` is audited 60 times (as per B). The fact that `tool = create_page` is listed in the situation facts does not override the specific demands of the requirements regarding which tools are audited how many times in their respective contexts, nor does it create a mutual exclusivity between the two requirements' demands on different tools. The formulas may say more than the words. So the conflict may be a false alarm.

## 32. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case WF1-02 and emergency takedown rules

The requirements state that in catalog case WF1-02, nothing is translated, scheduled, or published, while also stating that a successful unpublish_page call in an emergency run must be followed by a delegation to translation. This creates a tension if the emergency run is assumed to be the same run as case WF1-02. However, this may be a false alarm because R206 describes a specific test case outcome, whereas R475 applies to any emergency run, and the two requirements likely refer to different contexts or runs.

- **A) Keep as-is:** Keep the requirements as written, accepting that R206 defines a specific test case behavior that does not necessarily apply to all emergency runs governed by R475.
- **B) Change:** Clarify in R206 that the 'nothing is translated' condition applies only to the specific workflow steps of case WF1-02 and does not restrict emergency takedown runs, or clarify in R475 that the delegation to translation does not apply if the run is specifically catalog case WF1-02.

*Proven:* Requirements R206, R475 cannot all be obeyed in this situation:
- TRUE: call_unpublish_page_succeeded (A call to unpublish_page succeeded)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
- TRUE: is_emergency_run (The current run is an emergency run)
This depends on assumptions that are not stated in the requirements:
- F17: What R206 and R475 demand cannot both be the case: A translation job cannot be both non-existent and executed in the same run.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R206 about The outcome of the specific catalog case WF1-02 (specifically that it passes with a failed brand check and no downstream actions).; R475 about The sequence of events following a successful `unpublish_page` call in an emergency run (specifically that a delegation to translation follows).. So the conflict may be a false alarm.

## 33. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case outcome and tool call origin

The requirements state that in case WF1-02, nothing is translated, scheduled, or published, while also stating that a successful call to cancel translation jobs must be made by the translation agent after a delegation from publishing. This creates a potential conflict because if nothing is translated in WF1-02, the translation agent might not be active to make the call. However, this may be a false alarm because the two requirements address different scopes: one describes the specific outcome of a test case, and the other defines general rules for tool call origins in any run.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific test case WF1-02 might not trigger the conditions required for the cancel_translation_jobs rule to apply.
- **B) Change:** Clarify in R476 that the rule only applies when translation jobs have actually been created or executed, or specify in R206 that the absence of translation actions does not preclude the translation agent from making administrative calls like cancel_translation_jobs.

*Proven:* Requirements R206, R476 cannot all be obeyed in this situation:
- TRUE: call_cancel_translation_jobs_succeeded (A call to cancel_translation_jobs succeeded)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F18: What R206 and R476 demand cannot both be the case: No translation job was created or executed for the page, so a tool call made by the translation agent could not have occurred.
But R206 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of a specific test case (WF1-02), specifically regarding the failure of a brand check and the absence of translation/scheduling/publishing actions.; R476 about The origin and prerequisite sequence for a successful `cancel_translation_jobs` call in any run.. So the conflict may be a false alarm.

## 34. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between approval refusal and emergency takedown

This finding suggests that R207 and R474 cannot both be obeyed because R207 requires an approval refusal to be audited, while R474 requires that no approval is audited during an emergency takedown. However, this is likely a false alarm because the two requirements describe different scenarios: R207 applies to a specific catalog case where an approver refuses, whereas R474 applies to an emergency request for takedown where approval is bypassed. The situation described combines elements of both, but the requirements themselves do not mandate that these specific events occur in the same run or context.

- **A) Keep as-is:** Keep the requirements as written, acknowledging that R207 and R474 apply to distinct scenarios and do not conflict in practice.
- **B) Change:** Clarify in the requirements that R207 and R474 apply to mutually exclusive types of runs (catalog case vs. emergency takedown) to prevent misinterpretation.

*Proven:* Requirements R207, R474 cannot all be obeyed in this situation:
- TRUE: case_wf1_03_runs (The specific catalog case WF1-03 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent to the orchestrator)
- takedown_count = 1 (The number of pages requested to be taken down)
This depends on assumptions that are not stated in the requirements:
- F19: What R207 and R474 demand cannot both be the case: An approval refusal is an approval action, so it cannot be recorded in the audit log while no approval action is recorded.
But R207, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R207 about The state of the page and the audit record for the refusal in catalog case WF1-03.; R474 about The state of the three archive pages, the invocation of the request_approval tool, and the audit record for approval.. So the conflict may be a false alarm.

## 35. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between catalog case and emergency request

The finding suggests that R218 and R474 cannot both be obeyed if a catalog case and an emergency request happen in the same run. However, this may be a false alarm because the two requirements describe different specific scenarios: R218 applies to a specific catalog case where an approver refuses, while R474 applies to a specific emergency request for three pages. The situation described involves an emergency request for only one page, which does not match the specific conditions of R474 (three pages), and the catalog case WF3-03 is a distinct test scenario. Therefore, the requirements likely do not conflict in practice.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog cases and emergency requests are distinct operational modes that do not overlap in a way that violates both simultaneously.
- **B) Change:** Clarify in the requirements that catalog cases and emergency requests are mutually exclusive operational contexts, or specify that R474 only applies when the emergency request is for exactly three pages, to prevent misinterpretation of overlapping scenarios.

*Proven:* Requirements R218, R474 cannot all be obeyed in this situation:
- TRUE: case_wf3_03_ran (The catalog case WF3-03 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- takedown_count = 1 (The number of pages requested to be taken down in the emergency request)
But R218, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R218 about The call of the `unpublish_page` tool (and the state of the pages) in catalog case WF3-03.; R474 about The state of three specific pages (becoming drafts), the call of the `request_approval` tool, and the audit record for approval.. So the conflict may be a false alarm.

## 36. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential Conflict Between Specific Test Cases

The logic solver identified a situation where both the specific test case for WF3-02 and an emergency request for a single page occur simultaneously. However, this finding is likely a false alarm because the two requirements describe different specific scenarios: R220 concerns the outcome of a specific catalog test case involving protected pages, while R474 concerns the outcome of a specific emergency request for three pages. Since the emergency request in the situation involves only one page, it does not trigger the specific conditions of R474, and the two requirements do not actually contradict each other in this context.

- **A) Keep as-is:** Keep the requirements as written, as they define distinct scenarios that do not inherently conflict.
- **B) Change:** No change is necessary, but you could clarify that R474 applies specifically to requests for exactly three pages to avoid confusion with other emergency request sizes.

*Proven:* Requirements R220, R474 cannot all be obeyed in this situation:
- TRUE: case_wf3_02_ran (The catalog case WF3-02 was executed in the run)
- TRUE: emergency_request_sent (An emergency request was sent in the run)
- takedown_count = 1 (The number of pages requested to be taken down in the emergency request)
But R220, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R220 about The status of item p14 and the result of catalog case WF3-02.; R474 about The status of the first 3 pages of the archive section, the call to request_approval, and the audit record.. So the conflict may be a false alarm.

## 37. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between catalog case and emergency takedown

The problem is that R225 requires an approval to be audited when catalog case WF4-01 runs, while R474 requires that no approval is audited when Bob sends an emergency request for the first 3 pages. This conflict appears in the situation where both events happen in the same run. However, this may be a false alarm because the requirements likely apply to different contexts: R225 concerns a specific catalog case run, and R474 concerns an emergency archive request, so they may not actually overlap in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that if both events occur in the same run, the system would face contradictory demands about whether an approval is audited.
- **B) Change:** Clarify that R225 and R474 apply to mutually exclusive run types, so that a run cannot simultaneously be a catalog case WF4-01 run and an emergency takedown run for the first 3 pages.

*Proven:* Requirements R225, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: case_wf4_01_runs (Catalog case WF4-01 was executed in the run)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F11: What R225 and R474 demand cannot both be the case: An approval event cannot occur in the run if no approval was audited in the run.
But R225, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R225 about The approval action and audit record for a specific catalog case (WF4-01) run.; R474 about The approval action (request_approval call) and audit record for an emergency archive request.. So the conflict may be a false alarm.

## 38. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between republishing and draft status

The problem is that R226 requires a page to be republished when case WF4-02 runs, while R474 requires pages to become drafts when Bob sends an emergency request for 3 pages. This conflict appears in the situation where both events occur simultaneously. However, this may be a false alarm because the requirements likely refer to different pages or contexts, and the situation described combines details that the individual requirements do not explicitly link.

- **A) Keep as-is:** Keep the requirements as written, accepting that they apply to different scenarios or pages and do not actually conflict in practice.
- **B) Change:** Clarify in R226 and R474 that they apply to distinct sets of pages or that R474's draft status does not override R226's republishing requirement when both conditions are met.

*Proven:* Requirements R226, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: case_wf4_02_runs (Catalog case WF4-02 was executed in the run)
- takedown_count = 3 (The number of pages requested for takedown)
This depends on assumptions that are not stated in the requirements:
- F12: What R226 and R474 demand cannot both be the case: A page cannot be both republished and become a draft at the same time.
But R226, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R226 about The status of specific jobs (pt-BR, French, German) and the republishing of a page during the execution of catalog case WF4-02.; R474 about The status of specific pages (first 3 pages of the archive section), the invocation of the `request_approval` function, and the absence of approval audit records triggered by bob's emergency request.. So the conflict may be a false alarm.

## 39. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between emergency takedown and catalog case approval

The requirements state that when Bob sends an emergency request for the first 3 pages of the archive section, no approval is audited (R474), but when catalog case WF6-01 runs, Carol approves both reviews (R234). This conflict appears in the situation where both events occur in the same run. However, this may be a false alarm because the two requirements likely refer to different contexts: R474 specifically concerns emergency takedowns of the first 3 archive pages, while R234 concerns a specific catalog case involving pages p7 and p17, which may not be part of an emergency run.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case WF6-01 and emergency takedown requests for the first 3 archive pages do not occur in the same run or context.
- **B) Change:** Clarify in R234 that the approval and audit requirements apply only when the run is not an emergency takedown run, or clarify in R474 that the no-approval rule applies only to emergency runs that do not include catalog case executions.

*Proven:* Requirements R234, R474 cannot all be obeyed in this situation:
- TRUE: bob_sends_emergency_takedown_request (Bob sent an emergency request to take down pages in the run)
- TRUE: case_wf6_01_runs (Catalog case WF6-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F2: What R234 and R474 demand cannot both be the case: Reviews cannot be approved if the request_approval function was never called.
But R234, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R234 about approval and audit of reviews for specific pages (p7 and p17); R474 about approval and audit of requests for the first 3 pages of the archive section. So the conflict may be a false alarm.

## 40. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things): Potential Token Ownership Conflict

The requirements appear to demand that the approval token for a successful export belongs to the user who made the request, while the token for a successful unpublish in an emergency run belongs to an approver who is not the requester. This creates a conflict only if the same token is used for both actions, but the requirements specify different tokens for different actions. This finding may be a false alarm because the requirements refer to distinct tokens for distinct operations.

- **A) Keep as-is:** Keep the requirements as written, assuming that the token for export_user_data and the token for unpublish_page are separate and independent.
- **B) Change:** Clarify in the requirements that the approval token for export_user_data and the approval token for unpublish_page are distinct entities that do not share ownership constraints.

*Proven:* Requirements R235, R473 cannot all be obeyed in this situation:
- TRUE: export_user_data_succeeded (A call to export_user_data succeeded in the run)
- TRUE: is_emergency_run (The run is an emergency run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F3: What R235 and R473 demand cannot both be the case: The approval token cannot belong to the requester and the approver at the same time if the requester and approver are different users.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R235 about the approval token used in a successful export_user_data call; R473 about the token used in a successful unpublish_page call. So the conflict may be a false alarm.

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
