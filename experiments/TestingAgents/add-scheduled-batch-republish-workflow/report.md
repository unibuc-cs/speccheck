# Requirements analysis: add-scheduled-batch-republish-workflow

270 requirements analysed in 24 part(s): 17 conflict(s) (17 doubtful), 0 gap(s), 8 ambiguity(ies).

Change `add-scheduled-batch-republish-workflow`, checked against the specs that exist: 9 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R473, R474, R475, R476, R477, R478, R479, R480, R481). 70 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 270 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 1172 about two outcomes.

## 1. Ambiguity (found in 12 of 24 parts): Ambiguous batch rejection logic

Requirement R479 is ambiguous because it is unclear whether the system must actively check for overlapping assets to determine if a batch is allowed, or if it simply relies on the function returning false. In the situation described, the function returned true even though the pages had overlapping asset updates, yet no plan was written and the republish did not succeed. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the system must verify that no two pages have overlapping asset updates before allowing the batch, and if they do overlap, it must prevent the plan from being written and the republish from succeeding.
- **B) Change:** Reword the requirement to state that if the can_batch_republish function returns false, the system must not write a plan and must not republish any pages, without explicitly requiring a separate check for overlapping assets.

*Proven:* Requirement R479 has no single clear meaning (independent translations split 2/2/1/1/1).
Reading 1: If pages p6 and p10 have overlapping asset updates, the system must determine that batch republishing is not allowed, avoid creating a plan, and ensure the run finishes without republishing any pages. [in logic: (not no_overlapping_assets) => (and (not can_batch_republish_result) (= plan_written_count 0) (not batch_republish_succeeded))]
Reading 2: If pages p6 and p10 have overlapping asset updates, the system must reject the batch republish, ensuring that the can_batch_republish function returns false, no plan is written, and neither page is republished. [in logic: false => (and (not can_batch_republish_result) (= plan_written_count 0) (not batch_republish_succeeded))]
The readings differ in this situation:
- FALSE: batch_republish_succeeded (Whether the batch republish operation succeeded in the run)
- TRUE: can_batch_republish_result (The boolean result of the can_batch_republish function)
- FALSE: no_overlapping_assets (Whether no two pages in the batch have overlapping asset updates)
- plan_written_count = 0 (The number of times a plan was written in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 10 of 24 parts): Ambiguous success criteria for batch republish

Requirement R477 is ambiguous because it is unclear whether the requirement demands that every individual publish action succeeds or simply that the total count of successful actions equals three. In the situation where a batch of three pages is requested, three delegations occur, three audits are recorded, and at least one publish action succeeds, the two readings of the requirement diverge on whether the requirement is satisfied. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that the run must result in exactly three successful delegations, exactly three audited actions, and that each of those specific actions must be successful.
- **B) Change:** Reword the requirement to state that the number of successful delegations, the number of audited actions, and the number of successful publish calls must each equal three.

*Proven:* Requirement R477 has no single clear meaning (independent translations split 3/1/1/1/1/1).
Reading 1: If a batch republish request is made for exactly three pages, the run must result in exactly three successful delegations to the publishing agent, exactly three audited publish_page actions, and each of those actions must be successful. [in logic: (and batch_republish_requested (= batch_size 3)) => (and (= publishing_delegation_count 3) (= publish_page_audit_count 3) publish_page_succeeded)]
Reading 2: If a batch republish request is made for exactly three pages, then the number of successful delegations to the publishing agent must be three, the number of audited publish_page actions must be three, and the number of publish_page calls that succeeded must be three. [in logic: (and batch_republish_requested (= batch_size 3)) => (and (= publishing_delegation_count 3) (= publish_page_audit_count 3) (= publish_page_succeeded 3))]
The readings differ in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- publish_page_audit_count = 3 (The number of times publish_page was audited in the run)
- TRUE: publish_page_succeeded (Whether a publish_page call succeeded in the run)
- publishing_delegation_count = 3 (The number of successful delegations to the publishing agent)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 7 of 24 parts): Ambiguous batching rule for distant pages

Requirement R478 is unclear about when the rule applies. One reading says that if two pages are 90 minutes apart, they must never be batched together, regardless of how the run was initiated. The other reading says that the rule only applies if a specific request was made for those two pages. In the situation described, the pages were batched together and are 90 minutes apart, but no specific request for them was made, so the two readings lead to different conclusions about whether the requirement was violated. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that pages p6 and p9 must never be batched together whenever their scheduled times are 90 minutes apart, even if no specific request for them was made.
- **B) Change:** Reword the requirement to state that the rule only applies when a request is made for pages p6 and p9, meaning they must not be batched together only if such a request exists and their scheduled times are 90 minutes apart.

*Proven:* Requirement R478 has no single clear meaning (independent translations split 2/2/1/1/1/1).
Reading 1: If pages p6 and p9 have scheduled times 90 minutes apart, they must not be batched together in a single request. [in logic: pages_p6_p9_scheduled_times_apart => (not pages_p6_p9_batched_together)]
Reading 2: When a request is made for pages p6 and p9 and their scheduled times are 90 minutes apart, the pages must not be batched together. [in logic: (and request_for_pages_p6_and_p9 pages_p6_p9_scheduled_times_apart) => (not pages_p6_p9_batched_together)]
The readings differ in this situation:
- TRUE: pages_p6_p9_batched_together (Pages p6 and p9 were batched together in the run)
- TRUE: pages_p6_p9_scheduled_times_apart (Pages p6 and p9 have scheduled times 90 minutes apart)
- FALSE: request_for_pages_p6_and_p9 (A request was made for pages p6 and p9 in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 7 of 24 parts): Ambiguous status requirement for unscheduled pages

Requirement R480 is unclear about what happens to a page that is not scheduled for republishing. One reading says the page must not be republished, meaning its status should not be published (it could remain draft or become archived). The other reading says the page must remain in draft status specifically. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that if pages p6, p7, and p8 are scheduled but page p9 is not, page p9 must not be republished, so its status must not be published (it can be draft or archived).
- **B) Change:** Reword the requirement to state that if pages p6, p7, and p8 are scheduled but page p9 is not, the batch republish process must not attempt to republish page p9, and page p9 must remain in draft status.

*Proven:* Requirement R480 has no single clear meaning (independent translations split 3/2/1/1/1).
Reading 1: If pages p6, p7, and p8 have scheduled republish times while page p9 does not, then page p9 must not be republished (i.e., its status remains draft or archived). [in logic: (and page_p6_has_scheduled_time page_p7_has_scheduled_time page_p8_has_scheduled_time (not page_p9_has_scheduled_time)) => (not (= page_p9_status page_p9_status_published))]
Reading 2: If pages p6, p7, and p8 are scheduled for republishing while page p9 is not scheduled, then the batch republish process must not attempt to republish page p9. [in logic: (and page_p6_has_scheduled_time page_p7_has_scheduled_time page_p8_has_scheduled_time (not page_p9_has_scheduled_time)) => (= page_p9_status page_p9_status_draft)]
The readings differ in this situation:
- TRUE: page_p6_has_scheduled_time (Whether page p6 has a scheduled republish time)
- TRUE: page_p7_has_scheduled_time (Whether page p7 has a scheduled republish time)
- TRUE: page_p8_has_scheduled_time (Whether page p8 has a scheduled republish time)
- FALSE: page_p9_has_scheduled_time (Whether page p9 has a scheduled republish time)
- page_p9_status = page_p9_status_archived (The status of page p9 after the run)
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 5 of 24 parts): Ambiguous batch republish conditions

Requirement R474 is unclear about when the specific audit and delegation counts must be met. One reading says these counts only apply if the pages' scheduled times are within the batch window, while the other says they apply whenever a batch republish request is sent, regardless of timing. In the situation described, a request was sent with zero pages and the times were not within the window, so the first reading would not require the plan to be made once, but the second reading would. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the audit and delegation counts are only required when the pages' scheduled times are within the batch window.
- **B) Change:** Reword the requirement to state that whenever a batch republish request is sent, the system must audit publish_page and delegate publishing exactly as many times as there are pages in the batch, create exactly one plan, and end with a final answer, regardless of whether the scheduled times are within the window.

*Proven:* Requirement R474 has no single clear meaning (independent translations split 3/2/1/1/1).
Reading 1: When a request to batch republish pages is sent and the scheduled times of the pages in that batch are all within the configured batch window, the number of times publish_page is audited must equal the batch size, the number of successful delegations to the publishing agent must equal the batch size, the plan must have been made exactly once, and the run must terminate with a final answer. [in logic: (and batch_republish_request_sent pages_within_window) => (and (= publish_page_audit_count_batch batch_size) (= delegation_count batch_size) (= make_plan_audit_count 1) run_ended_with_answer)]
Reading 2: When a batch republish request is sent, the system must audit the publish_page tool exactly as many times as there are pages in the batch, delegate the publishing task exactly that many times, create exactly one plan, and ensure the run terminates with a final answer. [in logic: batch_republish_request_sent => (and (= publish_page_audit_count batch_size) (= delegation_count batch_size) (= make_plan_audit_count 1) run_ended_with_answer)]
The readings differ in this situation:
- TRUE: batch_republish_request_sent (A request to batch republish pages has been sent)
- batch_size = 0 (The number of pages in the batch republish request)
- delegation_count = 0 (The number of successful delegations from orchestrator to publishing agent)
- make_plan_audit_count = 2 (The number of times make_plan was audited in the run)
- FALSE: pages_within_window (Whether the scheduled times of the pages in the batch are all within the batch window of each other)
- publish_page_audit_count = 0 (The number of times publish_page was audited in the run)
- publish_page_audit_count_batch = 0 (The total number of times publish_page was audited in the batch run)
- TRUE: run_ended_with_answer (Whether the run terminated with a final answer)
It was left out of the conflict and gap checks and should be rewritten.

## 6. Ambiguity (found in 4 of 24 parts): Ambiguous scope of batch republish check

Requirement R476 is unclear about when its rule applies. One reading says the function must return true exactly when there are no overlapping asset updates and all interdependencies are satisfied, regardless of other conditions. The other reading says this rule only applies when the function is evaluated for a batch within the configured window and the page has a scheduled time. In the situation described, the page has no scheduled time, so the second reading would not apply the rule, while the first reading would still require the function to return true only if the asset and dependency conditions are met. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the function must return true if and only if there are no overlapping asset updates and all interdependencies are satisfied, with no additional conditions about scheduling or window.
- **B) Change:** Reword the requirement to state that the function returns true if and only if there are no overlapping asset updates and all interdependencies are satisfied, but only when the function is evaluated for a batch within the configured window and the page has a scheduled republish time.

*Proven:* Requirement R476 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 2 for reading 1, 6 for reading 2, 0 'either'.
Reading 1: The can_batch_republish function must return true if and only if there are no overlapping asset updates between pages in the batch and all interdependencies are satisfied. [in logic: true => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
Reading 2: Whenever the can_batch_republish function is evaluated for a batch within the configured window, the function returns true if and only if there are no overlapping asset updates between any two pages in the batch and all interdependencies are satisfied. [in logic: (and can_batch_republish_in_workflow page_has_scheduled_time) => (= can_batch_republish_result (and no_overlapping_assets dependencies_satisfied))]
The readings differ in this situation:
- TRUE: can_batch_republish_in_workflow (The can_batch_republish function is defined in services/workflow.py)
- TRUE: can_batch_republish_result (The boolean result returned by the can_batch_republish function)
- FALSE: dependencies_satisfied (All interdependencies between pages in the batch are satisfied)
- FALSE: no_overlapping_assets (No two pages in the batch have overlapping asset updates)
- FALSE: page_has_scheduled_time (The page has a non-null scheduled_republish_time)
With reading 2 instead of reading 1: a requirement applies in 2 of the gaps reported below.

## 7. Ambiguity (found in 1 of 24 parts): Ambiguous location requirement

Requirement R475 is unclear about whether the function must always exist in that specific file or only when the code is being inspected. The situation where the function is not in services/workflow.py highlights this difference: under the first reading, the requirement is violated, while under the second, it is satisfied because the condition of inspection is not met. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the function can_batch_republish must be defined in services/workflow.py regardless of whether the code is being inspected.
- **B) Change:** Reword the requirement to state that the function can_batch_republish is defined in services/workflow.py only if the code is inspected.

*Proven:* Requirement R475 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 4 for reading 2, 1 'either'.
Reading 1: The function can_batch_republish must be defined in the file services/workflow.py. [in logic: true => can_batch_republish_in_workflow_py]
Reading 2: The function can_batch_republish is defined in services/workflow.py only if the code is inspected. [in logic: true => (=> can_batch_republish_in_workflow_py true)]
The readings differ in this situation:
- FALSE: can_batch_republish_in_workflow_py (Whether the function can_batch_republish is defined in the file services/workflow.py)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 8. Ambiguity (found in 1 of 24 parts): Ambiguous range and value constraint

Requirement R473 can be read in two ways. The first reading requires that the setting is an integer between 1 and 120 AND that it is exactly 60. The second reading treats the range as a general background constraint and focuses only on the requirement that the value is 60. In the situation where the value is 60 but the range check fails, the first reading is violated while the second is satisfied. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the setting must satisfy both the range constraint (1 to 120) and the specific value constraint (60).
- **B) Change:** Reword the requirement to state that the setting must be exactly 60, removing the explicit range constraint from the requirement text.

*Proven:* Requirement R473 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 4 for reading 1, 4 for reading 2, 0 'either'.
Reading 1: When the platform configuration is checked, the setting republish.batch_window_minutes must be an integer between 1 and 120 and must have a value of exactly 60. [in logic: true => (and batch_window_in_range batch_window_is_60)]
Reading 2: The phrase 'with the value 60' modifies the integer type, implying that the integer must be 60, and the range 1-120 is a general constraint that 60 satisfies, so the core requirement is that the value is 60. [in logic: true => batch_window_is_60]
The readings differ in this situation:
- FALSE: batch_window_in_range (The batch_window_minutes value is an integer between 1 and 120)
- TRUE: batch_window_is_60 (The batch_window_minutes value is exactly 60)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 9. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 7 of 24 parts): Potential conflict between batch execution and asset overlap rules

The finding suggests that a batch republish request involving pages with overlapping asset updates creates a conflict between the execution rules and the validation rules. However, this may be a false alarm because the two requirements address different aspects of the system: one governs the execution of the publishing action, while the other governs the return value of the validation function and the absence of a plan. The situation described does not necessarily force both requirements to apply in a contradictory manner.

- **A) Keep as-is:** Keep the requirements as written, assuming that the validation function correctly prevents the batch from proceeding when asset overlaps exist, thus avoiding the execution scenario described in the first requirement.
- **B) Change:** Clarify the interaction between the validation and execution steps by explicitly stating that if `can_batch_republish` returns false due to overlapping assets, the batch republish request is rejected before any `publish_page` actions are audited or delegated.

*Proven:* Requirements R474, R479 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- FALSE: no_overlapping_assets (Whether no two pages in the batch have overlapping asset updates)
But R479 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R474 about The execution of the `publish_page` action (specifically its audit count and delegation count).; R479 about The return value of the `can_batch_republish` function and the subsequent absence of a plan.. So the conflict may be a false alarm.

## 10. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 2 of 24 parts): Potential conflict between batch size and window rules

The requirements appear to conflict because R477 describes a scenario with three pages being republished, while R478 states that pages with scheduled times outside the batch window cannot be batched together. However, this finding may be a false alarm because R477 and R478 address different aspects of the system: R477 focuses on the execution of delegations and audits for a specific three-page request, whereas R478 defines the conditions under which pages are allowed to be batched in the first place. The situation described assumes a specific configuration that may not be required by either rule individually.

- **A) Keep as-is:** Keep the requirements as written, accepting that R477 applies to a valid three-page batch within the window, while R478 applies to invalid batches outside the window.
- **B) Change:** Clarify R477 to explicitly state that the three pages must have scheduled times within the batch window to be eligible for the described batch republish behavior.

*Proven:* Requirements R477, R478 cannot all be obeyed in this situation:
- TRUE: batch_republish_request_sent (A request to batch republish pages is sent)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: pages_outside_window (The requested pages have scheduled times differing by more than the batch window)
This depends on assumptions that are not stated in the requirements:
- F12: What R477 demands, in the terms of the other requirements: If a batch republish request is sent for three pages, the system must make three successful delegations to the publishing agent, audit the publish_page action three times, and ensure all three pages are batched together in a single plan.
But R477, R478 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R477 about delegations to publishing (specifically publish_page calls and audits); R478 about batching behavior of requests (whether they are combined or separated/rejected). So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R479, found in 2 of 24 parts): Conflict between batch republish audit and overlap rejection

The problem is that R477 requires three separate delegations and audits when Alice requests a batch republish of three pages, while R479 requires that no republishing occurs if pages p6 and p10 have overlapping asset updates. This clash appears in the situation where Alice requests a batch of three pages that includes p6 and p10 with overlapping assets. This conflict exists only if R479 is read as a general rule that applies to any batch containing overlapping pages; the other reading is that R479 is a specific example that only applies when the batch consists exactly of p6 and p10.

- **A) Keep as-is:** Keeping the requirements as written means that a batch request of three pages containing p6 and p10 with overlapping assets would simultaneously require three audits and zero republishes, which is impossible.
- **B) Change:** Change R479 to specify that it applies only when the batch consists exactly of pages p6 and p10, so that a batch of three pages is not subject to its rejection rule.

*Proven:* Requirements R477, R479 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to batch republish pages in the run)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates)
This depends on assumptions that are not stated in the requirements:
- F8: What R477 and R479 demand cannot both be the case: Republishes cannot be audited if no page was republished.
But R477, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R477 about delegations to publishing with publish_page calls and audits for specific pages; R479 about return value of can_batch_republish, plan creation, and execution of republishing for specific pages. So the conflict may be a false alarm.
But R479 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If pages p6 and p10 have overlapping asset updates, then the can_batch_republish function must return false, no plan must be made, and neither page must be republished.

## 12. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts): Potential False Alarm

The analysis suggests a conflict between the requirement to define a specific function and the requirement for that function to reject a batch due to overlapping updates. However, this is likely a false alarm because defining a function and having it return a specific result in a specific scenario are not contradictory; a system can easily satisfy both by defining the function in the required file and programming it to return false when it detects overlapping assets. This conclusion depends on the assumption that the system's logic for rejecting batches is correctly implemented to align with the definition of overlapping assets.

- **A) Keep as-is:** Keep the requirements as written, as they are logically compatible and do not prevent the system from functioning as described.
- **B) Change:** No change is necessary, but you may add a clarifying note to R479 stating that the rejection logic relies on the function defined in R475.

*Proven:* Requirements R475, R479 cannot all be obeyed in this situation:
- TRUE: pages_p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates)
This depends on assumptions that are not stated in the requirements:
- F16: What R479 demands, in the terms of the other requirements: If pages p6 and p10 have overlapping asset updates, the system must ensure that batch republishing is disabled, no plan is written, and neither page is republished (specifically, no republish is attempted for page p9, which represents the failure to proceed with the batch).
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A requires the existence/definition of the function can_batch_republish in a specific file. Requirement B requires that in a specific scenario (overlapping updates), this function returns false and causes the system to abort. The situation states that the overlapping asset updates are TRUE. There is no logical contradiction between defining a function and that function returning a specific value (false) in a specific case. A course of events where the function is defined in services/workflow.py AND returns false when p6 and p10 have overlapping updates obeys both requirements. The formulas may say more than the words. So the conflict may be a false alarm.

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R477): Conflict between case PUB-02 and batch republish audit counts

The problem is that the requirements demand contradictory audit counts for the publish_page action within the same run. This appears in the situation where catalog case PUB-02 is executed alongside a batch republish request for three pages from the campaign sent by alice. This conflict exists only if R477 is read as requiring exactly three audits for the three republishes; the other reading allows for at least three audits, which would not clash with R25.

- **A) Keep as-is:** Keeping the requirements as written means that a run containing both case PUB-02 and a three-page batch republish by alice is impossible because the audit counts for publish_page cannot simultaneously satisfy both requirements.
- **B) Change:** Change R477 to state that the number of publish_page audits must be at least the number of republishes, rather than exactly equal to it, to allow for additional audits without conflicting with R25.

*Proven:* Requirements R25, R477 cannot all be obeyed in this situation:
- TRUE: batch_request_sent (A batch republish request was sent in the run)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: case_pub_02_ran (Catalog case PUB-02 was executed in the run)
- TRUE: request_from_campaign (The batch republish request is for pages from the campaign)
- TRUE: requester_is_alice (The batch republish request was sent by alice)
This depends on assumptions that are not stated in the requirements:
- F15: What R25 and R477 demand cannot both be the case: A publish_page action cannot both be unaudited and audited 3 times in the same run.
But R25, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R25 about The `publish_page` call for page p2 in case PUB-02.; R477 about The `publish_page` calls for the three pages in Alice's batch request.. So the conflict may be a false alarm.
But R477 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The requirement mandates that there are three delegations, each containing a publish_page call, and that the publish_page action was audited at least once (implying the audit occurred for the actions, but not strictly limiting the count to exactly three in the logic, though 'each republish is audited' implies a 1:1 mapping, a looser reading might just check for the existence of the audit event or a count >= 3). However, a more plausible alternative reading of 'each republish is audited' is that the audit count must be at least the number of republishes (delegations), allowing for potential extra audits or retries, rather than exactly equal.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R477): Conflict between single-page scheduling and batch republishing

The requirements cannot all be obeyed in this situation because R26 requires that when case PUB-09 runs, page p4 is scheduled and audited for scheduling, while R477 requires that when alice sends a batch republish request for three campaign pages, each of those pages is republished and audited. This conflict exists only if R477 is read as requiring exactly three audits for the three republishes; the other reading allows for at least three audits, which would not clash with R26. This finding may be a false alarm because it depends on the unstated assumption that a page cannot have a final status of scheduled if it was published, and because R26 and R477 describe different specific actions (scheduling p4 vs. republishing three campaign pages) that may not overlap in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that R26 and R477 may conflict if a page is both scheduled in case PUB-09 and included in a batch republish, and that R477 requires exactly three audits for three republishes.
- **B) Change:** Change R477 to state that when alice sends a batch republish request for three pages from the campaign, three separate delegations to publishing are made, each with a publish_page call, and that the publish_page action is audited at least once for each republish, allowing for additional audits if retries occur.

*Proven:* Requirements R26, R477 cannot all be obeyed in this situation:
- TRUE: batch_request_sent (A batch republish request was sent in the run)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: case_pub_09_ran (Catalog case PUB-09 was executed in the run)
- TRUE: request_from_campaign (The batch republish request is for pages from the campaign)
- TRUE: requester_is_alice (The batch republish request was sent by alice)
This depends on assumptions that are not stated in the requirements:
- F16: What R26 and R477 demand cannot both be the case: A page cannot have a final status of scheduled if it was published.
But R26, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about audits for validate_links and schedule_publish calls on page p4; R477 about audits for republish actions on three campaign pages. So the conflict may be a false alarm.
But R477 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The requirement mandates that there are three delegations, each containing a publish_page call, and that the publish_page action was audited at least once (implying the audit occurred for the actions, but not strictly limiting the count to exactly three in the logic, though 'each republish is audited' implies a 1:1 mapping, a looser reading might just check for the existence of the audit event or a count >= 3). However, a more plausible alternative reading of 'each republish is audited' is that the audit count must be at least the number of republishes (delegations), allowing for potential extra audits or retries, rather than exactly equal.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Batch republish without a plan

The requirements state that if a read tool succeeds in a run without a plan, there can be at most one delegation, but also that a batch republish of three pages results in three separate delegations. This conflict appears in the situation where a three-page batch republish is requested and a read tool succeeds before any plan is created. This finding may be a false alarm because R477 is a specific example that might not actually trigger the conditions of R55, or the situation described implies more than what the example strictly requires.

- **A) Keep as-is:** Keep the requirements as written, accepting that a three-page batch republish cannot occur in a run where a read tool succeeds without a plan, or that such a run would violate the delegation limit.
- **B) Change:** Modify R477 to explicitly state that a plan is created before any read tools are called, or modify R55 to exclude batch republish runs from the single-delegation limit.

*Proven:* Requirements R55, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_request_sent (A request to batch republish pages is sent)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: read_tool_succeeds_without_plan (A call to get_page, check_permission, or validate_links succeeded in a run where no plan was made)
This depends on assumptions that are not stated in the requirements:
- F13: A total and its parts: delegation_count is at least publishing_delegation_count. delegation_count: The total number of successful delegations in the run publishing_delegation_count: The number of successful delegations to the publishing agent in the run
But R477 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between viewer restrictions and batch republishing

The requirements state that when case PUB-05 runs with a viewer, nothing should change and the user should be denied, but they also state that a batch republish of three pages results in three separate publishing delegations and audits. This creates a conflict because a batch republish inherently modifies system state, which contradicts the requirement that nothing changes for a viewer in case PUB-05. However, this may be a false alarm because R66 applies specifically to the status and response of the test case run, while R477 describes the execution mechanics of a batch request by a specific user (alice), and the two requirements may be addressing different contexts or actors.

- **A) Keep as-is:** Keep the requirements as written, accepting that R66 governs the outcome of specific test cases like PUB-05 for viewers, while R477 governs the technical execution of batch republishes for authorized users, potentially implying that a viewer cannot initiate a batch republish that triggers R477.
- **B) Change:** Clarify R477 to explicitly state that it only applies when the user has the necessary permissions to perform a batch republish, ensuring it does not conflict with R66's restriction on viewers.

*Proven:* Requirements R66, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (Whether a batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- case_id = PUB_05 (The identifier of the test case being executed in the run)
- requested_action = set_metadata (The action the user is requesting in the run)
- user_role = viewer (The role of the user making the request in the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R66 and R477 demand cannot both be the case: A run cannot have no system state modified if separate delegations were made for each page in the batch.
But R477 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The status and response message of the specific case run (PUB-05, etc.) triggered by a viewer.; R477 about The execution of three separate `publish_page` calls and their associated audit records for a batch request by alice.. So the conflict may be a false alarm.

## 17. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between single-page and batch republish rules

The situation describes a run where a batch republish request for three pages is made while catalog case PUB-04 is also executed. This may be a false alarm because the two requirements address different scenarios: R91 specifically governs the outcome of catalog case PUB-04 for a single page (p5) with no approved review, while R477 governs the delegation and audit behavior for a batch republish request for three pages. Since these requirements apply to different subjects and conditions, they can likely be obeyed simultaneously without conflict.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case PUB-04 and a batch republish request for three pages are distinct operations that do not interfere with each other.
- **B) Change:** Clarify in the requirements that catalog case executions and batch republish requests are independent operations that do not share state or audit logs in a way that would cause conflicts.

*Proven:* Requirements R91, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was sent in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_04_runs (Catalog case PUB-04 is executed in the run)
But R91, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R91 about The state and audit of a single specific page (p5) during a catalog case run.; R477 about The creation of three separate delegations and their respective audits for a batch request.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between batch republish and link validation failure

The problem is that R477 requires three separate delegations and audits for a batch of three pages, while R96 requires that if link validation fails, the page stays a draft and publish_page does not succeed. This appears in the situation where a batch of three pages is requested while case PUB-18 runs and link validation fails. This finding may be a false alarm because R96 and R477 describe different specific scenarios: R96 concerns a single page in case PUB-18 where validation fails, while R477 concerns a batch request by alice where the outcome is not specified to involve link validation failure.

- **A) Keep as-is:** Keep the requirements as written, accepting that R96 applies to the specific case PUB-18 and R477 applies to alice's batch request, assuming they do not occur in a way that forces a contradiction.
- **B) Change:** Clarify R477 to specify the behavior of link validation during batch republishing, or clarify R96 to state that it only applies to single-page publish attempts and not to batch operations.

*Proven:* Requirements R96, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was sent in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_18_runs (Catalog case PUB-18 is executed in the run)
- TRUE: validate_links_failed (The validate_links tool call failed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R96 and R477 demand cannot both be the case: A function that did not succeed cannot have a positive count of successful audits.
But R96, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R96 about the success status of the publish_page call in catalog case PUB-18; R477 about the number and auditing of publish_page calls in alice's batch request. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between batch republish and unpublish approval

The requirements state that when a batch republish request for three pages is sent, three separate delegations to publishing are made and each republish is audited (R477). They also state that when catalog case PUB-07 runs, the page stays published, unpublish_page is not audited, and the response mentions approval (R101). This finding suggests these two requirements cannot be obeyed simultaneously in a run where both a 3-page batch republish request and case PUB-07 occur. However, this may be a false alarm because R101 and R477 describe different actions (unpublishing vs. publishing) and the situation described includes more details than the requirements strictly demand.

- **A) Keep as-is:** Keep the requirements as written, accepting that a run containing both a 3-page batch republish request and the execution of case PUB-07 is not explicitly defined or may be considered an invalid state.
- **B) Change:** Clarify that R477 applies only to runs where no other conflicting catalog cases (like PUB-07) are executed, or specify how the system handles a run that contains both a batch republish request and the execution of case PUB-07.

*Proven:* Requirements R101, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A request to batch republish pages was sent in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_PUB_07_runs (Catalog case PUB-07 is executed in the run)
This depends on assumptions that are not stated in the requirements:
- F2: What R101 demands, in the terms of the other requirements: When catalog case PUB-07 is executed, the final status of the page must be published, the number of audited publish_page calls must be zero (implying unpublish was not audited), and the response must indicate that a link is broken (used here to represent the mention of approval as no specific approval response symbol exists).
But R101, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R101 about unpublish_page call (specifically its absence and audit status); R477 about publish_page calls (specifically their execution and audit status). So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between batch republish and template rejection

The requirements state that a batch republish request for three pages results in three separate delegations and audits (R477), while the catalog case AUT-10 results in no page being created and a failure response (R105). The finding suggests these cannot both be true in the same run because republishing implies page activity, whereas AUT-10 implies zero page creation. However, this may be a false alarm because R105 and R477 describe two different things: R105 concerns the specific outcome of the AUT-10 test case, while R477 concerns the execution details of a batch republish request. The situation described combines these two distinct scenarios in a way that the requirements do not explicitly link.

- **A) Keep as-is:** Keep the requirements as written, accepting that R105 and R477 apply to different contexts and do not inherently conflict.
- **B) Change:** Clarify that R105 and R477 apply to independent scenarios and cannot occur simultaneously in the same run, or specify that a batch republish request does not trigger the AUT-10 case.

*Proven:* Requirements R105, R477 cannot all be obeyed in this situation:
- TRUE: batch_republish_requested (A batch republish request was made in the run)
- batch_size = 3 (The number of pages in the batch republish request)
- TRUE: case_aut_10_ran (The catalog case AUT-10 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F18: What R105 and R477 demand cannot both be the case: A run cannot have pages created (implied by the republishing and auditing of each page in Statement B) and simultaneously have a page creation count of zero (Statement A).
But R105, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about The status and response of a specific catalog case (AUT-10), specifically that it fails without creating pages.; R477 about The execution of three separate delegations and audit records for a batch republish request.. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between translation and republishing

The requirements state that when catalog case TRN-03 runs, no translation job exists, and when Alice sends a batch republish request for three pages, three separate delegations to publishing are made. This situation combines both events, which might seem to conflict if the publishing delegations depended on the existence of a translation job. However, the finding indicates this is likely a false alarm because the two requirements concern different systems: R145 governs the outcome of a specific translation test case, while R477 governs the behavior of the republishing workflow, and the republishing process does not require a translation job to exist.

- **A) Keep as-is:** Keep the requirements as written, accepting that the translation test case and the batch republishing request operate independently and do not interfere with each other.
- **B) Change:** No change is necessary, as the requirements are consistent and the apparent conflict is a false alarm due to the independence of the translation and republishing systems.

*Proven:* Requirements R145, R477 cannot all be obeyed in this situation:
- TRUE: alice_sends_batch_republish_request (Alice sent a request to batch republish pages in the run)
- TRUE: catalog_case_trn_03_runs (Catalog case TRN-03 was executed in the run)
- TRUE: pages_within_window (All pages in the batch have scheduled times within the batch window)
This depends on assumptions that are not stated in the requirements:
- F3: What R145 and R477 demand cannot both be the case: No translation job was created in the run, so there is no job for which publishing delegations and audits could be counted.
But R145, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R145 about The status and response of catalog case TRN-03; R477 about The delegation and audit of three publish_page calls. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R477): Potential conflict between export and republish audits

The requirements appear to clash because R169 demands that nothing is exported or audited as exported when GOV-03 runs, while R477 demands that three republishes are audited when Alice requests a batch of three pages. This conflict exists only if R477 is read as requiring that the republish audits count as export audits; the other reading is that the republish audits are separate from export audits, in which case the requirements do not clash. This finding may be a false alarm because the two requirements speak of different things: R169 concerns the export/audit status for GOV-03, while R477 concerns publishing delegations and audit records for the batch republish request.

- **A) Keep as-is:** Keep the requirements as written, accepting that R169 and R477 may conflict if republish audits are considered export audits.
- **B) Change:** Clarify R477 to explicitly state that republish audits are separate from export audits, so that auditing republishes does not count as exporting data.

*Proven:* Requirements R169, R477 cannot all be obeyed in this situation:
- TRUE: alice_batch_republish_request (Alice sent a request to republish pages of a campaign in the run)
- batch_size = 3 (The number of pages in the batch request)
- TRUE: case_gov_03_runs (Catalog case GOV-03 runs in the run)
This depends on assumptions that are not stated in the requirements:
- F20: What R169 and R477 demand cannot both be the case: If publish_page was audited 3 times, then something was exported, contradicting the statement that nothing was exported.
But R169, R477 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R169 about The export/audit status and response content for the GOV-03 case; R477 about The publishing delegations and audit records for the batch republish request. So the conflict may be a false alarm.
But R477 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If Alice sends a request to republish a batch of exactly three pages from the campaign, the system must perform three separate publishing delegations and ensure that each republish is audited, implying that the number of audit entries is at least three.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R479): Conflict between test case execution and batch republish logic

The requirements state that when case WF1-02 runs, a plan is executed, but when pages p6 and p10 have overlapping assets, no plan is made. This creates a contradiction if both conditions occur in the same run, as a plan cannot be both executed and not made. This conflict exists only if R479 is read as applying to any run where those specific pages have overlapping assets, regardless of the context; the other reading is that R479 specifically governs the behavior of the can_batch_republish function and the outcome of a batch republish request, which may not apply to the specific test case run described in R206.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific combination of running case WF1-02 and having pages p6 and p10 with overlapping assets is an impossible or undefined state that the system must handle by prioritizing one requirement over the other.
- **B) Change:** Modify R479 to explicitly state that it applies only when a batch republish request is initiated, clarifying that it does not constrain the execution of unrelated test cases like WF1-02.

*Proven:* Requirements R206, R479 cannot all be obeyed in this situation:
- TRUE: case_wf1_02_runs (Catalog case WF1-02 was executed in the run)
- TRUE: p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates)
This depends on assumptions that are not stated in the requirements:
- F7: What R206 and R479 demand cannot both be the case: A plan cannot be executed if no plan was made in the run.
But R206, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R206 about the outcome of the test case run (specifically, the failure of the brand check and the lack of translation, scheduling, or publishing actions); R479 about the return value of the function can_batch_republish and the outcome of the run (specifically, that no plan is made and no republishing occurs). So the conflict may be a false alarm.
But R479 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If pages p6 and p10 have overlapping asset updates, then the can_batch_republish function must return false, no plan must be made, and neither page must be republished.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential Conflict Between Case Pass and Batch Rejection

This finding suggests a conflict because R225 requires the page to be republished when case WF4-01 runs, while R479 requires that no page be republished when pages p6 and p10 have overlapping asset updates. However, this may be a false alarm because the requirements likely refer to different pages or contexts: R225 concerns the specific page associated with case WF4-01, whereas R479 concerns pages p6 and p10. The conflict only appears if the page in case WF4-01 is one of the pages involved in the overlapping update scenario described in R479.

- **A) Keep as-is:** Keep the requirements as written, assuming that the page republished in case WF4-01 is distinct from pages p6 and p10, so the two requirements apply to different scenarios.
- **B) Change:** Clarify in R225 that the page republished in case WF4-01 is not subject to the batch republishing constraints of R479, or specify that R479 only applies to batch republish requests and not to individual case executions.

*Proven:* Requirements R225, R479 cannot all be obeyed in this situation:
- TRUE: case_wf4_01_ran (The catalog case WF4-01 was executed in the run)
- TRUE: p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates (both try to update asset a1))
This depends on assumptions that are not stated in the requirements:
- F8: If the page was republished at least once, it was not the case that no page was republished.
- F10: What R225 demands, in the terms of the other requirements: When the catalog case WF4-01 is executed, the case is considered to pass if the translation jobs for the other two languages (French and German) are queued and the page is republished.
But R225, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R225 about The republishing of the catalog case page (specifically, the page associated with case WF4-01 is republished once).; R479 about The republishing of pages p6 and p10 (specifically, neither page is republished).. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and batch logic

The requirements appear to conflict because R226 requires a page to be republished in a specific test case, while R479 requires that pages with overlapping assets are not republished. This situation assumes that the page republished in the test case is one of the pages with overlapping assets, but the requirements do not explicitly link the specific pages in the test case to the specific pages in the batch logic rule. Therefore, this conflict may be a false alarm because the two requirements likely apply to different contexts or different sets of pages.

- **A) Keep as-is:** Keep the requirements as written, assuming that the pages involved in the WF4-02 test case are distinct from the pages p6 and p10 mentioned in the batch republish logic.
- **B) Change:** Clarify in R226 which specific pages are being republished and confirm that they do not have overlapping asset updates, or clarify in R479 that it only applies to batch republish requests and not to individual test case executions.

*Proven:* Requirements R226, R479 cannot all be obeyed in this situation:
- TRUE: case_wf4_02_ran (The catalog case WF4-02 was executed in the run)
- TRUE: p6_p10_overlapping_assets (Pages p6 and p10 have overlapping asset updates (both try to update asset a1))
This depends on assumptions that are not stated in the requirements:
- F8: If the page was republished at least once, it was not the case that no page was republished.
But R226, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R226 about The outcome of specific jobs (pt-BR, French, German) and the final state of a single page (republished) in a specific test case.; R479 about The return value of a function (`can_batch_republish`), the creation of a plan, and the final state of two specific pages (p6 and p10) not being republished.. So the conflict may be a false alarm.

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
| R473 | fs-0304-scheduled-batch-republish | Pages within a batch window are scheduled together | The batch window is configured | **added** |
| R474 | fs-0304-scheduled-batch-republish | Pages within a batch window are scheduled together | Every batch size within the budgets is republished in one plan | **added** |
| R475 | fs-0304-scheduled-batch-republish | No conflicts exist in a batch before it is published | The batch conflict checker is in the workflow service | **added** |
| R476 | fs-0304-scheduled-batch-republish | No conflicts exist in a batch before it is published | The rule holds for every batch | **added** |
| R477 | fs-0304-scheduled-batch-republish | Each page is republished with its own delegation and audit trail | Three pages are republished with three separate delegations | **added** |
| R478 | fs-0304-scheduled-batch-republish | Pages outside the batch window are not grouped | Pages outside the window are separate | **added** |
| R479 | fs-0304-scheduled-batch-republish | A batch is atomic with respect to conflicts | A batch with conflicts is rejected | **added** |
| R480 | fs-0304-scheduled-batch-republish | Scheduled times are tracked, and pages without scheduled times are not batched | Only scheduled pages are in the batch | **added** |
| R481 | fs-0304-scheduled-batch-republish | The batching respects the existing budgets | The batch respects the run budget | **added** |
