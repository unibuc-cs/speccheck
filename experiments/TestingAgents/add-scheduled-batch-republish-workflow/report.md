# Requirements analysis: add-scheduled-batch-republish-workflow

270 requirements analysed in 24 part(s): 12 conflict(s) (12 doubtful), 0 gap(s), 7 ambiguity(ies).

Change `add-scheduled-batch-republish-workflow`, checked against the specs that exist: 9 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474). 51 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 270 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 1214 about two outcomes.

## 1. Ambiguity (found in 10 of 24 parts): Ambiguous batch rejection behavior

Requirement R471 is unclear about what happens when pages are too far apart to be batched. One reading says the pages simply must not be batched together, while the other reading says the system must actively make separate delegations for each page or reject the second request. This difference matters in the situation where pages are batched together but no separate delegations are made. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that if pages are outside the batching window, they must not be batched together, but the system is not required to make separate delegations or explicitly reject the second request.
- **B) Change:** Reword the requirement to state that if pages are outside the batching window, the system must either make separate delegations to publishing for each page or reject the second request, ensuring a clear, observable outcome.

*Proven:* Requirement R471 has no single clear meaning (independent translations split 1/1/1).
Reading 1: If pages p6 and p9 are scheduled 90 minutes apart, which exceeds the 60-minute batching window, then a request to republish both must result in them not being batched together, either by making two separate requests or by rejecting the second one. [in logic: true => pages_batched_together]
Reading 2: If pages p6 and p9 have scheduled times that are 90 minutes apart and the configured batching window is 60 minutes, then the system must not batch them together; instead, they must be treated as two separate requests or the second request must be rejected. [in logic: true => (or separate_delegations_made (not pages_batched_together))]
The readings differ in this situation:
- TRUE: pages_batched_together (Whether the requested pages were batched together in a single plan)
- FALSE: separate_delegations_made (Whether separate delegations to publishing were made for each page in the batch)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 10 of 24 parts): Ambiguous batch size condition

Requirement R470 is ambiguous because it is unclear whether the requirement only applies when the batch size is exactly three, or if it applies to any batch republish request where the batch size happens to be three. The two readings differ in whether the batch size being three is a condition for the rule to apply or just a description of the specific scenario. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning it only applies when a batch republish request for exactly three pages is made, requiring three separate delegations and auditing for each.
- **B) Change:** Reword the requirement to state that whenever a batch republish request is made, the system must make one separate delegation for each page in the batch and audit each republish, regardless of the batch size.

*Proven:* Requirement R470 has no single clear meaning (independent translations split 2/1/1/1).
Reading 1: If a batch republish request for three pages is made, the system must make three separate delegations for publishing and ensure each republish is audited. [in logic: (and batch_republish_requested (= batch_size 3)) => (and (= publishing_delegation_count 3) separate_delegations_made each_republish_audited)]
Reading 2: If a batch republish request is made for three pages, the system must perform three separate delegations for the publishing and ensure that each individual republish operation is audited. [in logic: batch_republish_requested => (and (= batch_size 3) separate_delegations_made each_republish_audited)]
The readings differ in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: each_republish_audited (Whether each republish in the batch was audited separately)
- publishing_delegation_count = 4 (The number of times publishing was delegated in the run)
- TRUE: separate_delegations_made (Whether separate delegations were made for each page in the batch)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 8 of 24 parts): Ambiguous condition for batch rejection

Requirement R472 is unclear about whether the system must actively check for overlapping assets to reject a batch, or if it must simply ensure that a batch with overlapping assets is never processed. The difference matters in a situation where the check does not return false, the pages do not have overlapping assets, a page is republished, and no plan is made. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the system must prevent batching by returning false from the check, ensuring no plan is created, and ensuring neither page is republished when assets overlap.
- **B) Change:** Reword the requirement to state that if pages have overlapping asset updates, the system must ensure the check returns false, no plan is created, and neither page is republished.

*Proven:* Requirement R472 has no single clear meaning (independent translations split 2/1/1/1/1/1).
Reading 1: If pages p6 and p10 have overlapping asset updates, the system must prevent batching by returning false from can_batch_republish, ensuring no plan is created, and ensuring neither page is republished. [in logic: (not no_overlapping_assets) => (and (not can_batch_republish_result) (not plan_made) (not page_republished))]
Reading 2: If pages p6 and p10 have overlapping asset updates, the system must ensure that the can_batch_republish check returns false, no plan is created, and neither page is republished. [in logic: true => (and (not no_overlapping_assets) (not can_batch_republish_result) (not plan_made) (not page_republished))]
The readings differ in this situation:
- FALSE: can_batch_republish_result (The result of the can_batch_republish check)
- TRUE: no_overlapping_assets (Whether no two pages in the batch have overlapping asset updates)
- TRUE: page_republished (Whether a specific page was republished in the run)
- FALSE: plan_made (Whether a plan was made in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 6 of 24 parts): Ambiguous exclusion of unscheduled pages

Requirement R473 is unclear about what happens when a batch republish is requested for a campaign where some pages are scheduled and others are not. One reading says that if pages p6, p7, and p8 are scheduled but page p9 is not, the system must not attempt to republish page p9. The other reading says that in that same situation, the system must attempt to republish page p9. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that if pages p6, p7, and p8 are scheduled for a batch republish while page p9 is not, the system must not attempt to republish page p9.
- **B) Change:** Reword the requirement to state that if pages p6, p7, and p8 are scheduled for a batch republish while page p9 is not, the system must attempt to republish page p9.

*Proven:* Requirement R473 has no single clear meaning (independent translations split 2/1/1).
Reading 1: In the situation where pages p6, p7, and p8 are scheduled for a batch republish while page p9 is not, any attempted batch republish of the campaign must not attempt to republish page p9. [in logic: true => page_p9_not_republished]
Reading 2: If pages p6, p7, and p8 are scheduled for a batch republish of the campaign while page p9 is not scheduled, then the batch republish must not attempt to republish page p9. [in logic: true => (not page_p9_not_republished)]
The readings differ in this situation:
- FALSE: page_p9_not_republished (Page p9 was not attempted to be republished)
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 4 of 24 parts): Ambiguity in batch size zero

The requirement R467 is unclear about what happens when the number of pages in the batch is zero. One reading says the rule applies to any batch request, even if it contains no pages, meaning the system must still audit and delegate for zero pages (which is impossible) and write a plan once. The other reading says the rule only applies when there is at least one page in the batch, so a request with zero pages is simply outside the scope of this requirement. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that even a batch request with zero pages must result in one plan being written and the run ending with an answer, while auditing and delegating zero times.
- **B) Change:** Reword the requirement to explicitly state that it applies only when the batch contains at least one page, so that a request with zero pages does not trigger the plan writing or final answer obligations.

*Proven:* Requirement R467 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 2 for reading 1, 6 for reading 2, 0 'either'.
Reading 1: If Alice sends a request to republish pages in a batch, the system must audit the publish_page tool for each page, delegate publishing for each page, write the plan exactly once, and conclude the run with a final answer. [in logic: alice_sends_batch_republish_request => (and (= publish_page_audited_count batch_size) (= publishing_delegated_count batch_size) (= plan_written_count 1) run_ends_with_answer)]
Reading 2: The requirement applies only when the batch size is at least 1, ensuring that 'n' represents a non-empty set of pages. [in logic: (and alice_sends_batch_republish_request (>= batch_size 1)) => (and (= publish_page_audited_count batch_size) (= publishing_delegated_count batch_size) (= plan_written_count 1) run_ends_with_answer)]
The readings differ in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to republish pages in a batch in the run)
- batch_size = 0 (The number of pages in the batch request)
- plan_written_count = 0 (The number of times a plan was written)
- publish_page_audited_count = 1 (The number of times publish_page was audited)
- publishing_delegated_count = 1 (The number of times publishing was delegated)
- TRUE: run_ends_with_answer (The run ended with a final answer)
With reading 2 instead of reading 1: a conflict between R467, R470 appears.

## 6. Ambiguity (found in 2 of 24 parts): Ambiguous range boundaries

Requirement R466 states that the setting must be an integer between 1 and 120 with the value 60. It is unclear whether the phrase "between 1 and 120" includes the numbers 1 and 120 or excludes them. This matters in the situation where the value is 60 but the system does not recognize it as being within the range, because the two readings define the range differently. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the range includes the boundaries 1 and 120, so a value of 60 is valid.
- **B) Change:** Reword the requirement to explicitly state that the value must be strictly greater than 1 and strictly less than 120, while still being equal to 60.

*Proven:* Requirement R466 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 4 for reading 1, 2 for reading 2, 2 'either'.
Reading 1: When the platform configuration is checked, the value of the setting republish.batch_window_minutes must be an integer between 1 and 120 and must specifically be equal to 60. [in logic: true => (and batch_window_minutes_in_range (= batch_window_minutes 60))]
Reading 2: The phrase 'between 1 and 120' is interpreted as exclusive of the boundaries, meaning the value must be strictly greater than 1 and strictly less than 120, while still being equal to 60. [in logic: true => (and (> batch_window_minutes 1) (< batch_window_minutes 120) (= batch_window_minutes 60))]
The readings differ in this situation:
- batch_window_minutes = 60 (The value of the setting republish.batch_window_minutes)
- FALSE: batch_window_minutes_in_range (The batch window minutes value is between 1 and 120)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 7. Ambiguity (found in 1 of 24 parts): Ambiguous batch window condition

The requirement R469 is ambiguous because it is unclear if the function's result depends on the batch window setting being valid. One reading says the function returns true exactly when assets do not overlap and dependencies are satisfied, regardless of the window setting. The other reading says this rule only applies when the batch window setting is a valid integer between 1 and 120. In the situation described, the window setting is invalid, dependencies are not satisfied, and assets overlap, yet the function returned true. This matches the first reading but violates the second, which would require the function to return false or be undefined in this case. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the function's result is determined solely by asset overlaps and dependencies, ignoring the validity of the batch window setting.
- **B) Change:** Reword the requirement to state that the function returns true exactly when no two pages have overlapping asset updates and all interdependencies are satisfied, provided that the batch window setting is a valid integer between 1 and 120.

*Proven:* Requirement R469 has no single clear meaning (independent translations split 4/2/1/1).
Reading 1: When the can_batch_republish function is invoked, its returned result must be true if and only if no two pages in the batch have overlapping asset updates and all interdependencies between the pages are satisfied. [in logic: can_batch_republish_called => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
Reading 2: When the can_batch_republish function is invoked for a batch of pages within a configured batch window, its returned result must be true if and only if no two pages in the batch have overlapping asset updates and all interdependencies between the pages are satisfied. [in logic: (and can_batch_republish_called batch_window_in_range) => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
The readings differ in this situation:
- FALSE: batch_window_in_range (The batch_window_minutes value is an integer between 1 and 120 inclusive)
- TRUE: can_batch_republish_called (The function can_batch_republish was invoked in the run)
- TRUE: can_batch_republish_result (The boolean result returned by the can_batch_republish function)
- FALSE: dependencies_satisfied (All interdependencies between pages in the batch are satisfied)
- FALSE: no_overlapping_assets (No two pages in the batch have overlapping asset updates)
It was left out of the conflict and gap checks and should be rewritten.

## 8. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 8 of 24 parts): Potential conflict between batch republish auditing and overlap rejection

The requirements appear to conflict because R467 demands that a batch republish request results in specific auditing and delegation actions, while R472 demands that if pages have overlapping asset updates, no plan is made and no republishing occurs. However, this finding may be a false alarm because the two requirements may be addressing different aspects of the system: R467 focuses on the auditing and delegation of the publish_page tool and plan creation for valid batches, whereas R472 focuses on the return value of the can_batch_republish tool and plan creation specifically when overlaps are detected. If R472's condition (overlap) prevents the batch from being processed in the first place, R467's conditions might not be triggered, or they might apply to a different, valid batch scenario.

- **A) Keep as-is:** Keep the requirements as written, assuming that R467 applies only to valid batch requests that pass the overlap check, while R472 handles the rejection of invalid batches with overlaps.
- **B) Change:** Clarify R467 to explicitly state that it applies only when the batch republish request is valid (i.e., passes the can_batch_republish check), ensuring no conflict with R472's rejection logic.

*Proven:* Requirements R467, R472 cannot all be obeyed in this situation:
- TRUE: batch_republish_request (A batch republish request was sent in the run)
- TRUE: pages_p6_p10_overlap (Pages p6 and p10 have overlapping asset updates)
But R472 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R467 about The auditing and delegation of the publish_page tool and the creation of a plan.; R472 about The return value of the can_batch_republish tool and the creation of a plan.. So the conflict may be a false alarm.

## 9. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 24 parts): Potential conflict between batch size and window constraints

The problem is that a batch request for three pages is made while the pages' scheduled times are not all within the 60-minute batch window, which seems to contradict the rule that pages outside the window should not be batched together. This appears in the situation where a three-page batch request is sent with a 60-minute window, but the pages are not all within that window of each other. This finding may be a false alarm because R470 and R471 describe different specific scenarios: R470 concerns a specific three-page batch request, while R471 concerns two specific pages (p6 and p9) that are 90 minutes apart, and the situation described does not necessarily match the specific conditions of either requirement.

- **A) Keep as-is:** Keep the requirements as written, accepting that R470 and R471 apply to different specific cases and do not directly conflict in general operation.
- **B) Change:** Clarify in R470 that the three pages in the batch request must have scheduled times within the batch window of each other, ensuring consistency with the window constraint implied by R471.

*Proven:* Requirements R470, R471 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was sent in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- batch_window_minutes = 60 (The configured value of republish.batch_window_minutes)
- FALSE: pages_within_window (The scheduled republish times of the requested pages all fall within the batch window of each other)
This depends on assumptions that are not stated in the requirements:
- F16: What R470 and R471 demand cannot both be the case: The pages cannot be processed 'in the batch' if they were 'not batched together'.
But R470, R471 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R470 about The creation of three separate delegations and publish_page calls for a specific batch request.; R471 about The logical separation of two specific pages (p6 and p9) into distinct requests or the rejection of one, based on their scheduled times.. So the conflict may be a false alarm.

## 10. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts): Unscheduled page republished in batch

The problem is that a page not scheduled for republishing was republished during a batch operation. This appears in the situation where pages p6, p7, and p8 are scheduled, but page p9 is not scheduled, yet page p9 was republished. The finding notes that this may be a false alarm because the specific conflict between R472 and R473 does not hold as written, since R472's conditions are not met in this situation.

- **A) Keep as-is:** Keeping the requirements as written means that R473 is violated whenever an unscheduled page is republished in a batch, regardless of whether R472's conditions are met.
- **B) Change:** Propose clarifying R473 to explicitly state that only scheduled pages should be republished in a batch, and that any attempt to republish an unscheduled page should be rejected or ignored.

*Proven:* Requirements R472, R473 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to batch republish pages in the run)
- TRUE: page_p6_republished (Page p6 was republished in the run)
- TRUE: page_p6_scheduled (Page p6 is scheduled for republishing)
- TRUE: page_p7_scheduled (Page p7 is scheduled for republishing)
- TRUE: page_p8_scheduled (Page p8 is scheduled for republishing)
- TRUE: page_p9_republished (Page p9 was republished in the run)
- FALSE: page_p9_scheduled (Page p9 is scheduled for republishing)
- republish_batch_window_minutes = 60 (The configured batch window in minutes for republishing)
But R472 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A applies only if p6 and p10 have overlapping updates on a1. The situation does not state that p10 exists or that such an overlap exists, so A is not triggered. Requirement B applies because p6, p7, and p8 are scheduled and p9 is not. B demands that p9 is not republished. However, the situation states that p9 *was* republished. Therefore, B is violated by the facts of the situation. A is not violated (or not triggered) because its condition is not met. Since B is broken by the situation itself, regardless of A, the two requirements do not clash with each other in this specific context. The formulas may say more than the words. So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between refusal and batch republish

The requirements appear to conflict because R4 demands that a publish request for a page with a 45-day-old approval be refused and audited as a refusal, while R470 demands that a batch republish request for three pages results in three successful delegations and audits. This conflict relies on the assumption that a single run cannot both refuse a publish action and successfully republish the same page. However, the finding indicates this may be a false alarm because R4 and R470 describe different specific scenarios (one involving a single page p11 and the other a batch of three pages) that do not necessarily apply to the same page or the same run context.

- **A) Keep as-is:** Keep the requirements as written, accepting that R4 applies to specific single-page refusals and R470 applies to specific batch republish successes, assuming they do not target the same page in the same run.
- **B) Change:** Clarify the scope of R4 and R470 to explicitly state that they apply to distinct pages or distinct run contexts, ensuring that a page refused under R4 is not part of a batch republish under R470.

*Proven:* Requirements R4, R470 cannot all be obeyed in this situation:
- age_days = 45 (The age of an approval in days)
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: publish_requested (Whether a request to publish a page was made in the run)
This depends on assumptions that are not stated in the requirements:
- F3: What R4 and R470 demand cannot both be the case: A run cannot both refuse a publish action and successfully republish or delegate publishing for the same page.
But R4, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R4 about The auditing of a publish_refused entry for page p11; R470 about The auditing of republish entries for three pages in a batch. So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case PUB-02 and batch republish

The problem is that in this specific run, catalog case PUB-02 was executed alongside a batch republish request for three pages from the campaign sent by alice. This situation depends on the assumption that the number of times publish_page was audited cannot be both 0 and 3 in the same run. However, this may be a false alarm because R25 and R470 describe two different things: R25 demands that publish_page is not called for page p2, while R470 demands that publish_page is called three times for the three pages in the batch.

- **A) Keep as-is:** Keep the requirements as written, accepting that R25 and R470 apply to different pages and contexts, so they do not actually conflict.
- **B) Change:** Clarify in the requirements that R25 and R470 apply to distinct sets of pages and that a single run can contain both a failed publish attempt for one page and successful batch republishes for others.

*Proven:* Requirements R25, R470 cannot all be obeyed in this situation:
- TRUE: batch_request_made (A batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: case_pub_02_ran (Catalog case PUB-02 was executed in the run)
- TRUE: pages_from_campaign (The pages in the batch request are from the campaign)
- TRUE: requester_is_alice (The batch republish request was sent by alice)
This depends on assumptions that are not stated in the requirements:
- F3: What R25 and R470 demand cannot both be the case: The number of times publish_page was audited cannot be both 0 and 3 in the same run.
But R25, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R25 about Requirement A's demand is about the specific tool call `publish_page` (specifically, that it is NOT called) for page p2.; R470 about Requirement B's demand is about the specific tool call `publish_page` (specifically, that it IS called three times) for the three pages in the batch.. So the conflict may be a false alarm.

## 13. Conflict (doubtful: the situation says more than the example does): Potential conflict between specific case and general rule

The requirements state that when a batch republish request is sent for three pages, specific auditing and delegation counts must occur (R467), and that when catalog case PUB-12 runs with a lost acknowledgement, the case must pass with a specific audit count (R44). The logic solver indicates these two requirements cannot be satisfied simultaneously in the situation where a three-page batch request is sent and case PUB-12 runs with a lost first acknowledgement. However, because R44 describes a specific test case that may not trigger the general conditions of R467, or may be compatible with them, this conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific behavior of case PUB-12 and the general behavior of three-page batch republishes are defined independently and may not interact in the way the solver suggests.
- **B) Change:** Clarify in R467 that the auditing and delegation rules apply only when the batch republish request is not part of a specific catalog case like PUB-12, or explicitly state how the audit counts in R44 and R467 should combine if both conditions are met.

*Proven:* Requirements R44, R467 cannot all be obeyed in this situation:
- TRUE: batch_republish_request_sent (A request to batch republish pages has been sent)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_12_runs (Catalog case PUB-12 has run)
- TRUE: first_ack_lost (Whether the first acknowledgement of the write tool was lost)
But R44 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Batch republish without a plan

The requirements state that if a read-only tool call succeeds in a run without a plan, there can be at most one delegation and only the orchestrator can delegate (R55). However, a batch republish request for three pages requires three separate delegations to the publishing agent (R470). This conflict appears in the situation where a three-page batch republish is requested, no plan is created, and a read-only tool call succeeds. This finding may be a false alarm because R470 is a specific example case, and the situation described here includes details (like the specific tool call succeeding) that may not necessarily occur in the exact scenario R470 describes, or R470 might imply a plan is created which would exempt it from R55's constraints.

- **A) Keep as-is:** Keep the requirements as written, accepting that a batch republish of three pages without a plan cannot occur if a read-only tool call also succeeds, or that such a scenario is not intended to be supported.
- **B) Change:** Modify R470 to explicitly state that a plan is created for the batch republish request, which would remove the conflict with R55 since R55 only applies to runs without a plan.

*Proven:* Requirements R55, R470 cannot all be obeyed in this situation:
- TRUE: batch_republish_request_sent (A batch republish request was sent in the run)
- batch_size = 3 (The number of pages in the batch request)
- FALSE: plan_exists (A plan was created in the run)
- TRUE: read_only_tool_call_succeeds (A call to get_page, check_permission, or validate_links succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F16: A total and its parts: delegation_count is at least publishing_delegation_count. delegation_count: The number of successful delegations in the run publishing_delegation_count: The number of successful delegations to the publishing agent in the run
But R470 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between plan creation and batch rejection

The finding suggests that R56 and R472 cannot both be obeyed when conflicts are detected and a plan call is made. This finding depends on the unstated assumption that if a call to make_plan is made, a plan is necessarily created, which would contradict R472's requirement that no plan is made when conflicts are detected. However, the finding may be a false alarm because R472 only requires that no plan is made, not that the make_plan function is never called; a call could be made and fail to produce a plan, satisfying both requirements.

- **A) Keep as-is:** Keeping the requirements as written means that if a call to make_plan is made, it must be the only such call and no delegation can precede it, regardless of whether a plan is ultimately created.
- **B) Change:** Change R472 to explicitly state that no call to make_plan is made when conflicts are detected, ensuring that the plan creation process is not initiated at all in such cases.

*Proven:* Requirements R56, R472 cannot all be obeyed in this situation:
- TRUE: conflicts_detected (Conflicts were detected in the batch)
- TRUE: make_plan_call_made (A call to make_plan was made in the run)
This depends on assumptions that are not stated in the requirements:
- F20: What R56 and R472 demand cannot both be the case: A plan cannot be made if no plan was made.
But R472 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): In the given situation, it is TRUE that a call to make_plan was made. Requirement A is triggered by this fact and requires that this is the run's only make_plan call and that no delegation preceded it. Requirement B is triggered by the specific condition of overlapping asset updates on p6 and p10. The situation lists 'conflicts_detected' as TRUE, which aligns with the premise of B, but B explicitly demands that 'no plan is made'. The situation states 'make_plan_call_made' is TRUE. If a plan is made (implied by the successful execution of the make_plan call referenced in A's premise), then B is violated. Conversely, if B is obeyed (no plan is made), then the premise of A (that a make_plan call was made in a way that implies a plan or is the sole action) might be contextually empty or the 'make_plan' call did not result in a plan, but A's condition is 'WHEN a call of make_plan is made', not 'WHEN a plan is successfully created'. However, B states 'no plan is made'. A states 'WHEN a call... is made'. The conflict arises because B requires the outcome 'no plan is made', while the situation asserts 'make_plan_call_made'. If 'make_plan_call_made' implies that the process of making a plan was initiated/completed, it contradicts 'no plan is made'. More critically, B is a specific scenario (overlapping updates) that dictates 'no plan is made'. A is a general rule for when make_plan IS called. If B applies, make_plan should NOT be called (or if called, it must fail/not result in a plan). The situation says make_plan WAS called. If B applies, the system must ensure no plan is made. A applies because make_plan was called. A requires the call to be the only one and no prior delegation. This doesn't inherently clash with B unless 'making a plan' is the definition of the call's success. However, B says 'no plan is made'. If the call is made, does a plan exist? The situation says 'make_plan_call_made'. It does not say 'plan_created'. But B says 'no plan is made'. If the call is made but fails, is a plan made? Usually no. So A (call is only one, no delegation) and B (no plan made) can coexist IF the call is made but results in no plan. BUT, the prompt says the program found they cannot both be obeyed. Let's look closer. B says 'can_batch_republish returns false, no plan is made'. A says 'WHEN a call... is made... THEN...'. If the situation is that p6 and p10 overlap, B dictates 'no plan is made'. Does B dictate that make_plan is NOT called? It doesn't explicitly say 'make_plan is not called'. It says 'no plan is made'. If make_plan is called but returns false/no plan, A is satisfied (it's the only call, no delegation). So where is the clash? Perhaps the definition of 'make_plan' in the context implies that if it is called, a plan *is* made (or attempted as the primary action). Or perhaps 'no plan is made' in B implies that the make_plan function is never invoked successfully, or that the logic flow prevents the call. If B requires 'no plan is made', and the system's logic for B involves skipping the make_plan step entirely, then 'make_plan_call_made' would be FALSE. But the situation says it is TRUE. If the situation says it is TRUE, and B requires 'no plan is made', there is a tension. If 'make_plan_call_made' is TRUE, does a plan exist? If yes, B is violated. If no, A is satisfied. The clash likely hinges on whether 'make_plan_call_made' implies a plan is made. In many specs, 'make_plan' is the action that produces the plan. If B says 'no plan is made', it implies the make_plan action is either not taken or fails. If the situation asserts the call was made, and A validates the call's context, but B asserts the outcome (no plan), they might be compatible if the call fails. However, the prompt states the program found a clash. Let's re-read A: 'WHEN a call of make_plan is made... THEN it is the run's only call...'. B: 'WHEN ... THEN ... no plan is made'. If the situation has 'make_plan_call_made' as TRUE, A is active. If the situation has the overlap, B is active. If B is active, 'no plan is made' must be true. If 'make_plan_call_made' being TRUE implies that a plan IS made (i.e., the call succeeds), then B is violated. If 'make_plan_call_made' is just a log entry of the attempt, and the attempt fails, B is satisfied. The ambiguity is in the semantics of 'make_plan_call_made' vs 'no plan is made'. However, usually in these logical checks, if one rule says 'Do X' (implied by the call) and the other says 'Result is No X', and the situation says X happened, it's a clash. But here A doesn't say 'Plan is made'. A says 'Call is unique'. B says 'No plan made'. If the call is made, is a plan made? The situation doesn't say 'plan_made' is TRUE. It only says 'make_plan_call_made' is TRUE. If 'plan_made' is not listed, it can be either way. If 'plan_made' is FALSE, B is satisfied. A is satisfied (call is unique). So they can be obeyed. Why did the program say clash? Maybe 'make_plan' is defined as an action that *always* results in a plan in the context of A? No, we judge by words. A: 'call of make_plan'. B: 'no plan is made'. If I call make_plan, and it returns false (as B says can_batch_republish returns false, implying the batch fails), does a plan exist? B explicitly says 'no plan is made'. So if I obey B, no plan is made. If I obey A, the call is the only one. These are compatible. The call happens, no plan is made. A is obeyed (call is unique). B is obeyed (no plan made). So they are apart? Or is there a hidden constraint? 'no delegation came before it' (A). 'conflicts_detected' (Situation). If conflicts are detected, does that count as delegation? No. Wait, look at B again: 'no plan is made'. Look at A: 'WHEN a call of make_plan is made'. If B is in effect, 'no plan is made'. Does 'no plan is made' prevent 'a call of make_plan' from being made? No. But maybe in this specific system, 'make_plan' is only called *if* a plan is to be made? If so, B implies make_plan is NOT called. But the situation says it IS called. If B implies 'make_plan is not called' (by virtue of 'no plan is made' being the outcome of the conflict detection which happens *before* or *instead of* planning), then the situation 'make_plan_call_made' contradicts B. But B doesn't say 'make_plan is not called'. It says 'no plan is made'. If the code calls make_plan, and make_plan returns 'no plan', then B is satisfied. A is satisfied. They are compatible. Therefore, the answer should be 'apart' because the situation does not force a plan to be made, only that the call was made. The fact that B says 'no plan is made' is consistent with a failed call. Thus, one course of events (Call made, call fails/no plan created) obeys both. The words of B restrict the outcome to 'no plan', which is a specific state of the world compatible with A's condition (call made). The situation does not state that a plan *was* made, only that the call *was* made. Therefore, the facts are consistent. The program's finding of a clash is likely based on an assumption that 'make_plan_call_made' implies 'plan_created', which is not in the words. Based strictly on the words, they are apart. The formulas may say more than the words. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between AUT-10 and batch republish

The requirements state that when catalog case AUT-10 runs, no page is created (R105), and that when a batch republish request for three pages is sent, three separate delegations to publishing are made and audited (R470). The finding suggests these cannot both be true if they occur in the same run, because the absence of created pages in AUT-10 might prevent the publishing actions required by the batch republish. However, this may be a false alarm because the requirements describe two different specific scenarios that do not necessarily apply to the same run or the same set of pages.

- **A) Keep as-is:** Keep the requirements as written, accepting that R105 and R470 apply to distinct scenarios and do not conflict in practice.
- **B) Change:** Clarify that R105 and R470 apply to independent runs or distinct sets of pages to explicitly remove the possibility of them being evaluated in the same context.

*Proven:* Requirements R105, R470 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A batch republish request was sent in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_aut_10_ran (Catalog case AUT-10 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F20: What R105 and R470 demand cannot both be the case: No pages were created in the run, so there were no pages to audit or delegate publishing for.
But R105, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about A specific catalog case (AUT-10) response and page creation status; R470 about Three separate delegations to publishing (publish_page calls) and their audit records. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between translation and republishing

The requirements appear to conflict because R145 demands that no translation job exists when a specific catalog case runs, while R470 demands that specific publishing delegations occur when Alice sends a batch request. However, this is likely a false alarm because the two requirements govern different systems: R145 concerns the status of a translation catalog case, while R470 concerns the execution of a republishing workflow. The situation described combines events from both systems, but the requirements do not actually interact in a way that makes them mutually exclusive.

- **A) Keep as-is:** Keep the requirements as written, accepting that they apply to separate workflows and do not conflict in practice.
- **B) Change:** No change is needed, as the requirements address distinct functional areas (translation vs. republishing) and the apparent conflict arises only from combining unrelated scenarios.

*Proven:* Requirements R145, R470 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to batch republish pages)
- TRUE: batch_size_is_three (The number of pages in the batch request is exactly three)
- TRUE: catalog_case_trn_03_runs (Catalog case TRN-03 was run)
- TRUE: pages_from_campaign (All pages in the batch request are from the campaign)
This depends on assumptions that are not stated in the requirements:
- F7: What R145 and R470 demand cannot both be the case: No translation job was created in the run, so the specific delegations and republish operations associated with such a job cannot have occurred.
But R145, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R145 about The status and response of catalog case TRN-03; R470 about The delegations, publish_page calls, and audit records for Alice's batch republish request. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R470): Conflict between test case outcome and batch republish actions

The requirements state that when catalog case WF1-02 runs, nothing is published (R206), but they also state that when Alice sends a batch republish request for three pages, three separate delegations and audits of publish_page are made (R470). This creates a conflict in the situation where both the specific test case WF1-02 and a batch republish request for three pages occur in the same run, as the test case forbids publishing while the batch request requires it. This conflict exists only if R470 is read as demanding exactly three audited publish_page calls; the other reading is that the total number of audited calls is at least three, allowing for additional audits from other activities.

- **A) Keep as-is:** Keeping the requirements as written means that a run containing both the execution of catalog case WF1-02 and a batch republish request for three pages is impossible to satisfy, as the test case prohibits publishing while the batch request mandates it.
- **B) Change:** Change R470 to specify that the batch republish request triggers at least three audited publish_page calls, rather than exactly three, to allow for the possibility that other activities in the run also generate audits.

*Proven:* Requirements R206, R470 cannot all be obeyed in this situation:
- batch_size = 3 (The number of pages in the batch request)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
- TRUE: request_batch_republish (A request to batch republish pages was sent in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R206 and R470 demand cannot both be the case: The page cannot be not published while the publish_page action is audited multiple times and delegated multiple times.
But R206, R470 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The overall outcome and internal checks (authoring, assets, brand) of a specific test case (WF1-02), specifically that it fails and prevents translation, scheduling, or publishing.; R470 about The specific system actions (delegations, publish_page calls, and audits) triggered by a user action (Alice's batch republish request).. So the conflict may be a false alarm.
But R470 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The requirement mandates that the total number of audited publish_page calls in the run is at least three, allowing for additional audits from other activities, rather than exactly three.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential Conflict Between Case Execution and Batch Validation

The requirements appear to conflict because R206 requires a plan to be executed for case WF1-02, while R472 requires that no plan be made when pages have overlapping assets. This conflict relies on the assumption that a plan cannot be executed if no plan was made. However, this may be a false alarm because R206 and R472 likely apply to different contexts: R206 describes the outcome of a specific workflow case execution, whereas R472 describes the behavior of a batch republish validation function.

- **A) Keep as-is:** Keep the requirements as written, accepting that R206 and R472 apply to different scenarios and do not actually conflict in practice.
- **B) Change:** Clarify the scope of R206 and R472 to explicitly state that they apply to different types of operations (single case execution vs. batch republish validation) to prevent misinterpretation.

*Proven:* Requirements R206, R472 cannot all be obeyed in this situation:
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
- TRUE: pages_p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates)
This depends on assumptions that are not stated in the requirements:
- F8: What R206 and R472 demand cannot both be the case: A plan cannot be executed if no plan was made.
But R206, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of the execution plan (authoring, assets, brand) and the subsequent translation/scheduling/publishing actions.; R472 about The return value of the function 'can_batch_republish' and the creation of a plan/republishing action.. So the conflict may be a false alarm.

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
