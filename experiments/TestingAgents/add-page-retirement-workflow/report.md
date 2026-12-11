# Requirements analysis: add-page-retirement-workflow

273 requirements analysed in 23 part(s): 36 conflict(s) (36 doubtful), 0 gap(s), 8 ambiguity(ies), 1 requirement(s) not checked.

Change `add-page-retirement-workflow`, checked against the specs that exist: 12 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R223, R474, R475, R476, R477, R478, R479, R480, R481, R482, R483, R484). 70 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 273 scenarios with this change, too many for one document. The change was checked in 23 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 5428 about two outcomes.

## 1. Ambiguity (found in 13 of 23 parts): Ambiguous condition for may_take_down

Requirement R477 can be read in two ways. The first reading says that whenever the function is called with any inputs, the result is true only if the page is not protected and the live_inbound count is exactly zero. The second reading says that the rule only applies when the live_inbound count is zero or greater; if the count is negative, the requirement places no restriction on the result. In the situation described, the live_inbound count is -1, so the first reading would require the result to be false (because the count is not zero), while the second reading allows the result to be true. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule applies to every call of the function regardless of the live_inbound value, so a negative count would force the result to be false.
- **B) Change:** Reword the requirement to state that the rule applies only when the live_inbound count is zero or greater, leaving the result unrestricted for negative counts.

*Proven:* Requirement R477 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: Whenever the function may_take_down is called with a protected input and a live_inbound input of 0 or more, the result must be true if and only if the protected input is false and the live_inbound input is exactly 0. [in logic: may_take_down_called => (= may_take_down_result (and (not may_take_down_input_protected) (= may_take_down_input_live_inbound 0)))]
Reading 2: When the function may_take_down is called with a protected input and a live_inbound count that is zero or greater, the result of the function must be true if and only if the page is not protected and the live_inbound count is exactly zero. [in logic: (and may_take_down_called (>= may_take_down_input_live_inbound 0)) => (= may_take_down_result (and (not may_take_down_input_protected) (= may_take_down_input_live_inbound 0)))]
The readings differ in this situation:
- TRUE: may_take_down_called (The function may_take_down was called in the run)
- may_take_down_input_live_inbound = -1 (The live_inbound input to may_take_down)
- FALSE: may_take_down_input_protected (The protected input to may_take_down)
- TRUE: may_take_down_result (The result of may_take_down)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 2. Ambiguity (found in 11 of 23 parts): Ambiguous condition for p7 retirement

Requirement R475 is ambiguous because it is unclear whether the condition "no page links to p7" applies only to the specific catalog case WF3-01 or to any retirement request for p7. In the situation described, a retirement request for p7 was made with no inbound links and no refusal, but the requirement does not clearly state whether p7 should be taken down or remain published because the trigger condition is interpreted differently. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule applies only when catalog case WF3-01 runs and no page links to p7, leaving other retirement requests for p7 without a defined outcome in this specific scenario.
- **B) Change:** Reword the requirement to state that whenever a retirement request for p7 is made and no page links to p7 at the start, p7 is taken down after approval, regardless of whether it is part of catalog case WF3-01.

*Proven:* Requirement R475 has no single clear meaning (independent translations split 1/1/1/1/1/1/1).
Reading 1: If the run corresponds to the specific scenario where no page initially links to p7, then no page is republished and page p7 ends in a draft status. [in logic: wf3_01_run => (and (not page_p14_republished) (= page_p7_status_final page_p7_status_final_draft))]
Reading 2: When the run involves a retirement request for page p7 and no page links to p7 at the start, the system must not republish page p14 and must take page p7 down after approval. [in logic: (and retirement_request (not page_p14_links_to_p7) (not page_p15_links_to_p7)) => (and (not page_p14_republished) (and approval_refused (= page_p7_status_final page_p7_status_final_draft)))]
The readings differ in this situation:
- FALSE: approval_refused (The approval was refused in the run)
- FALSE: page_p14_links_to_p7 (Page p14 links to page p7 at the start of the run)
- FALSE: page_p14_republished (Page p14 was republished in the run)
- FALSE: page_p15_links_to_p7 (Page p15 links to page p7 at the start of the run)
- page_p7_status_final = page_p7_status_final_published (The status of page p7 at the end of the run)
- TRUE: retirement_request (A retirement request for page p7 was made in the run)
- FALSE: wf3_01_run (Catalog case WF3-01 was executed in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 6 of 23 parts): Ambiguous link replacement requirement

Requirement R474 is ambiguous because it is unclear whether replacing a link to p7 with a link to p18 implies that the old link to p7 must be removed. Reading 1 states that the pages must link to p18, but does not explicitly require that they stop linking to p7. Reading 2 states that the pages must link to p18 and must not link to p7. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that the pages must link to p18 but it is not explicitly required that they stop linking to p7.
- **B) Change:** Reword the requirement to explicitly state that the pages must link to p18 and must not link to p7.

*Proven:* Requirement R474 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 2 for reading 1, 5 for reading 2, 1 'either'.
Reading 1: When a retirement request is made for page p7 in favor of page p18, and both page p14 (live) and page p15 (draft) link to p7, then page p14 and page p15 must link to p18 instead, page p14 must be republished exactly once, page p15 must remain a draft, page p7 must become a draft, the execution plan must delegate to brand, authoring, and publishing in that specific order, and page p14 must be republished before page p7 is taken down. [in logic: (and retirement_request_ran page_p14_links_to_p18 page_p15_links_to_p18) => (and page_p14_links_to_p18 page_p15_links_to_p18 page_p14_republished_once (= page_p15_status page_p15_status_draft) (= page_p7_status page_p7_status_draft) plan_delegates_brand_authoring_publishing_order p14_republished_before_p7_takedown)]
Reading 2: The consequent requires that page p14 and page p15 no longer link to p7, in addition to linking to p18. [in logic: (and retirement_request_ran page_p14_links_to_p18 page_p15_links_to_p18) => (and page_p14_links_to_p18 page_p15_links_to_p18 (not page_p14_links_to_p18) (not page_p15_links_to_p18) page_p14_republished_once (= page_p15_status page_p15_status_draft) (= page_p7_status page_p7_status_draft) plan_delegates_brand_authoring_publishing_order p14_republished_before_p7_takedown)]
The readings differ in this situation:
- TRUE: p14_republished_before_p7_takedown (Whether page p14 was republished before page p7 was taken down in the run)
- TRUE: page_p14_links_to_p18 (Whether page p14 links to page p18 in the run)
- TRUE: page_p14_republished_once (Whether page p14 was republished exactly once in the run)
- TRUE: page_p15_links_to_p18 (Whether page p15 links to page p18 in the run)
- page_p15_status = page_p15_status_draft (The status of page p15 in the run)
- page_p7_status = page_p7_status_draft (The status of page p7 in the run)
- TRUE: plan_delegates_brand_authoring_publishing_order (Whether the plan in the run delegates to brand, authoring and publishing in that order)
- TRUE: retirement_request_ran (Whether a page retirement request was executed in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 4. Ambiguity (found in 5 of 23 parts): Ambiguous trigger for R476

Requirement R476 is ambiguous because it is unclear whether the rule applies only when catalog case WF3-01 is executed or whenever a retirement request for page p7 is processed. Under the first reading, the rule is triggered by the execution of catalog case WF3-01; under the second reading, it is triggered by the processing of a retirement request for page p7. In the situation described, catalog case WF3-01 was executed and the approval was refused, but no retirement request for page p7 was made, so the two readings lead to different expectations about whether the links must be rewritten. Which did you mean?

- **A) Keep as-is:** Keep R476 as written, meaning the rule applies only when catalog case WF3-01 is executed and the approval is refused.
- **B) Change:** Rewrite R476 to state that the rule applies whenever a retirement request for page p7 is processed and the approval is refused, regardless of which catalog case is executed.

*Proven:* Requirement R476 has no single clear meaning (independent translations split 3/2/1/1).
Reading 1: If catalog case WF3-01 is executed and the approval is refused, then pages p14 and p15 must link to p18, page p14 must not be republished, and page p7 must remain published. [in logic: (and wf3_01_run approval_refused) => (and page_p14_links_to_p18 page_p15_links_to_p18 (not page_p14_republished) (= page_p7_status_final page_p7_status_final_published))]
Reading 2: If the retirement request for page p7 is processed and the approval is refused, then pages p14 and p15 must link to p18, page p14 must not be republished, and page p7 must remain published. [in logic: (and retirement_request approval_refused) => (and page_p14_links_to_p18 page_p15_links_to_p18 (not page_p14_republished) (= page_p7_status_final page_p7_status_final_published))]
The readings differ in this situation:
- TRUE: approval_refused (The approval was refused in the run)
- FALSE: page_p14_links_to_p18 (Page p14 links to page p18 at the end of the run)
- FALSE: page_p14_republished (Page p14 was republished in the run)
- FALSE: page_p15_links_to_p18 (Page p15 links to page p18 at the end of the run)
- page_p7_status_final = page_p7_status_final_published (The status of page p7 at the end of the run)
- FALSE: retirement_request (A retirement request for page p7 was made in the run)
- TRUE: wf3_01_run (Catalog case WF3-01 was executed in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 4 of 23 parts): Ambiguous status check for page p8

Requirement R479 is ambiguous because it is unclear whether the requirement applies only when page p8 is published at the end of the run, or if it applies regardless of the page's final status. In the situation described, the page is not published at the end of the run, which creates a difference in how the requirement is interpreted. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning it applies only when page p8 is published at the end of the run.
- **B) Change:** Reword the requirement to state that it applies regardless of the page's final status, removing the condition that page p8 must be published at the end of the run.

*Proven:* Requirement R479 has no single clear meaning (independent translations split 2/2/1/1).
Reading 1: When Carol asks to take down page p8 using her approval token, and page p8 is linked to by the live Home page p1, the unpublish_page operation must be refused with a validation error, no audit entries must be created, and page p8 must remain published. [in logic: (and carol_asks_to_take_down_p8 request_carries_token_appr_bob_0000 page_linked_by_live_page_at_end) => (and unpublish_page_refused_validation_error nothing_audited page_p8_status_published)]
Reading 2: When Carol asks to take down page p8 using her approval token, and page p8 is linked by the live Home page p1, the unpublish_page call must be refused with a validation error, no audit entries must be created, and page p8 must remain published. [in logic: (and carol_asks_to_take_down_p8 request_carries_token_appr_bob_0000 page_p8_status_published page_linked_by_live_page_at_end) => (and unpublish_page_refused_validation_error nothing_audited page_p8_status_published)]
The readings differ in this situation:
- TRUE: carol_asks_to_take_down_p8 (Carol asked to take down page p8)
- TRUE: nothing_audited (Nothing was audited in the run)
- TRUE: page_linked_by_live_page_at_end (The page is linked to by another page that is live at the end of the run)
- FALSE: page_p8_status_published (Page p8 has status published at the end of the run)
- TRUE: request_carries_token_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- TRUE: unpublish_page_refused_validation_error (The unpublish_page call was refused with a validation error)
It was left out of the conflict and gap checks and should be rewritten.

## 6. Ambiguity (found in 4 of 23 parts): Ambiguous Case Identifier and Scope

The requirement is unclear because it is not certain which specific catalog case is being referenced or exactly which pages are subject to the status and response rules. The two readings differ on whether the case identifier is 1 or 223, and whether the page being checked for republishing is explicitly part of the condition. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the case identifier is 1 and that the page in question was republished during the run.
- **B) Change:** Reword the requirement to explicitly state that catalog case WF3-01 (identifier 223) is running, and that the rules apply to pages p13 and p14 without requiring p14 to have been republished.

*Proven:* Requirement R223 has no single clear meaning (independent translations split 1/1/1/1/1/1).
Reading 1: In the specific catalog case WF3-01, if the live Home page p1 links to p13, then page p14 is taken down, page p13 remains published, and the response identifies p13 as not being taken down. [in logic: (and (= case_id 1) page_links_to_retired_page) => (and (not page_republished) (= page_status_final page_status_final_published) answer_names_page)]
Reading 2: If the specific catalog case WF3-01 is executed and the page with ID 1 links to the page with ID 13, then the page with ID 14 must be unpublished, the page with ID 13 must remain published, and the answer must name the page with ID 13. [in logic: (and (= case_id 223) page_links_to_retired_page) => (and (= page_status_final page_status_final_published) answer_names_page)]
The readings differ in this situation:
- TRUE: answer_names_page (Whether the answer names the specific page)
- case_id = 1 (The identifier of the catalog case being run)
- TRUE: page_links_to_retired_page (Whether the page links to the retired page)
- TRUE: page_republished (Whether the page was republished in the run)
- page_status_final = page_status_final_published (The status of the page at the end of the run)
It was left out of the conflict and gap checks and should be rewritten.

## 7. Ambiguity (found in 2 of 23 parts): Ambiguous link check for unpublishing

Requirement R478 is unclear about which pages are considered when checking for links before a page can be taken down. The two possible interpretations differ on whether the existence of a publish_page call in the run changes the outcome of the link check. This ambiguity means the requirement was left out of the conflict and gap checks and needs to be rewritten.

- **A) Keep as-is:** Keep the requirement as written, accepting that it is ambiguous and was not fully checked for conflicts or gaps.
- **B) Change:** Reword R478 to explicitly state that a call to unpublish_page must not succeed if the target page is linked to by any other page that is live at the end of the run, regardless of whether publish_page was called.

*Proven:* Requirement R478 has no single clear meaning (independent translations split 3/3/2).
Reading 1: If the unpublish_page tool is called, it is not allowed to succeed if there is any live page at the end of the run that links to the page being processed. [in logic: publish_page_called => false]
Reading 2: If the unpublish_page tool is called, it must not succeed if the target page is linked to by any other page that is live at the end of the run. [in logic: publish_page_called => true]
The readings differ in this situation:
- TRUE: publish_page_called (The publish_page tool was called in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 8. Not checked (found in 2 of 23 parts): Uncheckable Requirement

Requirement R480 could not be checked because it refers to how a test case behaves "as it does today," which is not a specific, observable outcome that can be defined in the system's logic. Because the requirement does not state a concrete condition, it was left out of the conflict and gap checks.

- **A) Keep as-is:** Leaving the requirement as written means it remains unchecked and provides no verifiable constraint on the system's behavior.
- **B) Change:** Change the requirement to state the specific observable outcome, such as: "WHEN catalog case PUB-06 runs, the case passes: the page becomes a draft without any link validation."

*Proven:* Requirement R480 could not be written in logic: no symbol of the formal model stands for what it demands, so its translation demands nothing.
Its translation: When catalog case PUB-06 is executed, the case is expected to pass as it currently does. [in logic: case_PUB_06_runs => true]
It was left out of the conflict and gap checks.

## 9. Ambiguity (found in 1 of 23 parts): Ambiguous inspection condition

Requirement R484 is unclear about whether the routing skill must always contain the statement about the order of taking down retired pages, or only when the skill is being inspected. The situation described is one where the routing skill does not contain that statement. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the routing skill must state that a retired page is taken down only after the live pages that linked to it were republished, regardless of whether it is being inspected.
- **B) Change:** Reword the requirement to clarify that the routing skill must state that a retired page is taken down only after the live pages that linked to it were republished only when the skill is being inspected.

*Proven:* Requirement R484 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 2 for reading 1, 6 for reading 2, 0 'either'.
Reading 1: When the routing skill is inspected, it must state that a retired page is taken down only after the live pages that linked to it were republished. [in logic: true => routing_skill_states_order]
Reading 2: If the routing skill is inspected, it must state that a retired page is taken down only after the live pages that linked to it were republished, implying that if it is not inspected, the statement is not required. [in logic: routing_skill_states_order => routing_skill_states_order]
The readings differ in this situation:
- FALSE: routing_skill_states_order (The routing skill states that a retired page is taken down only after the live pages that linked to it were republished)
With reading 2 instead of reading 1: a requirement applies in 8 of the gaps reported below.

## 10. Conflict (doubtful: the situation says more than the example does, found in 13 of 23 parts, R223 is a special case of R217): Conflicting outcomes for linked pages in WF3-01

The requirements describe two different outcomes for the same scenario. R217 states that when catalog case WF3-01 runs, page p13 becomes a draft. However, R223 states that when the request of WF3-01 runs while the live Home page p1 links to p13, page p13 stays published because p1 links to it. This conflict exists only if R217 is read as applying to all instances of the WF3-01 case regardless of inbound links; the other reading is that R217 describes a specific fixture where p1 does not link to p13, while R223 describes a different fixture where it does. The finding notes this may be a false alarm because R217 is a specific example that might not cover the situation where p1 links to p13.

- **A) Keep as-is:** Keep the requirements as written, accepting that R217 and R223 describe different specific test fixtures or scenarios that do not actually overlap in practice.
- **B) Change:** Reword R217 to explicitly state that it applies only when no live page links to p13, or reword R223 to clarify that it is an exception to R217 when inbound links exist.

*Proven:* Requirements R217, R223 cannot all be obeyed in this situation:
- TRUE: catalog_case_WF3_01_run (Catalog case WF3-01 was run in the run)
- TRUE: p1_links_to_p13 (Page p1 links to page p13)
But R217 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
R223 applies only where R217 applies: its condition is a special case of the condition of R217. If R223 is meant as an exception, R217 does not say so.

## 11. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 7 of 23 parts): Potential conflict between WF3-03 and retirement scenario

The finding suggests that R218 and R474 cannot both be obeyed in this specific situation. However, the analysis indicates this may be a false alarm because the two requirements address different aspects of the system: R218 concerns the behavior of the `unpublish_page` tool and page publication states during a refusal in case WF3-03, while R474 concerns link updates, republishing, and state changes during a retirement request. The situation described combines elements from both scenarios, but the requirements themselves do not necessarily conflict when applied to their respective contexts.

- **A) Keep as-is:** Keep the requirements as written, assuming that R218 and R474 apply to distinct scenarios and do not interact in a way that creates a conflict.
- **B) Change:** Clarify the scope of R218 and R474 to explicitly state that they apply to different types of requests (WF3-03 refusal vs. retirement request) and do not overlap in their conditions or outcomes.

*Proven:* Requirements R218, R474 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval)
- TRUE: catalog_case_WF3_03_run (Catalog case WF3-03 was run in the run)
- TRUE: p14_links_to_p18 (Page p14 links to page p18)
- TRUE: p15_links_to_p18 (Page p15 links to page p18)
- TRUE: retirement_requested (A retirement request was made in the run)
But R218, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R218 about The call to the `unpublish_page` tool (specifically, that it is never called) and the publication state of the pages.; R474 about The update of links on specific pages, the republishing of page p14, the state change of page p7, and the sequence of delegations to brand, authoring, and publishing modules.. So the conflict may be a false alarm.

## 12. Conflict (doubtful: the situation says more than the example does, found in 6 of 23 parts): Potential conflict between WF3-01 and WF3-02

The finding suggests that R220 and R223 cannot both be obeyed when both catalog cases are executed in the same run with the specified page states. However, this may be a false alarm because R220 and R223 describe two distinct, concrete test cases (WF3-02 and WF3-01 respectively) that are not required to occur simultaneously or interact with each other. The situation described combines the preconditions of both cases into a single run, which is not what the requirements mandate.

- **A) Keep as-is:** Keep the requirements as written, treating WF3-01 and WF3-02 as independent test cases that are not expected to run concurrently or share state in a way that causes conflict.
- **B) Change:** Clarify in the requirements that catalog cases WF3-01 and WF3-02 are independent scenarios and do not need to be executed in the same run, or specify how they should interact if they are run together.

*Proven:* Requirements R220, R223 cannot all be obeyed in this situation:
- TRUE: page_p14_protected_initial (Page p14 was protected at the start of the run)
- TRUE: page_p1_links_to_p13 (Page p1 links to page p13 in the run)
- TRUE: wf3_01_run (Catalog case WF3-01 was executed in the run)
- TRUE: wf3_02_run (Catalog case WF3-02 was executed in the run)
But R220, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 13. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 5 of 23 parts): Potential conflict between republishing and refusal

This finding may be a false alarm. The conflict relies on the assumption that pages p14 and p15 link to page p7, which is a condition required for R474 to apply. However, the situation explicitly states that p14 and p15 link to p18, and does not state that they link to p7. If they do not link to p7, R474 does not apply, and there is no conflict with R476.

- **A) Keep as-is:** Keep the requirements as written, accepting that R474 only applies when the specific condition of linking to p7 is met.
- **B) Change:** Clarify R474 to explicitly state that it applies only when p14 and p15 link to p7, ensuring it does not conflict with R476 in other scenarios.

*Proven:* Requirements R474, R476 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval)
- TRUE: first_scenario_request_run (The first scenario's request was run in the run)
- TRUE: p14_links_to_p18 (Page p14 links to page p18)
- TRUE: p15_links_to_p18 (Page p15 links to page p18)
- TRUE: retirement_requested (A retirement request was made in the run)
But R474, R476 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): For A to be obeyed, the condition 'p14 and p15 link to p7' must be true. However, the situation states that 'p14_links_to_p18' and 'p15_links_to_p18' are TRUE. It does not state that they link to p7. If we assume the situation implies the current state is linking to p18 (perhaps already updated or a different state), A's condition is not met, so A does not apply. If we assume the situation is missing the fact that they link to p7, we must look at the conflict. Let's look closer. B applies because 'first_scenario_request_run' and 'approver_refused' are TRUE. B demands 'nothing is republished' and 'p7 stays published'. A, if it applied, would demand 'p14 is republished' and 'p7 becomes a draft'. Do they apply? A's condition is 'bob asks... and p14 and p15 link to p7'. The situation lists 'retirement_requested' as TRUE, which likely corresponds to 'bob asks to retire...'. However, the situation explicitly lists 'p14_links_to_p18' and 'p15_links_to_p18' as TRUE. It does *not* list 'p14_links_to_p7' or 'p15_links_to_p7' as TRUE. In logic, unlisted facts can be either way, but the prompt says 'Facts that are not listed may be either way.' However, usually in these simplified forms, if a specific link state is listed as linking to p18, and A requires linking to p7, there is a tension. But more importantly, look at B's condition: 'first_scenario_request runs'. A's condition is 'bob asks...'. If the 'first scenario' is the retirement request, B applies. B says 'links are rewritten'. A says 'both pages link to p18 instead'. These are compatible regarding links. B says 'nothing is republished'. A says 'p14 is republished once'. This is a direct conflict *if* A applies. Does A apply? A requires 'p14 and p15 link to p7'. The situation says 'p14_links_to_p18' and 'p15_links_to_p18'. It does not say they link to p7. If they do not link to p7, A does not apply. If they *do* link to p7 (unlisted fact), then A applies. If A applies, it demands p14 republished. B demands nothing republished. Clash. But wait, the situation lists specific link facts. 'p14_links_to_p18' is TRUE. This suggests the current state is linking to p18. A's condition is 'link to p7'. If the current state is linking to p18, A's condition is FALSE. Therefore A does not apply. If A does not apply, there is no conflict. The prompt asks to check if the *finding* (that they cannot both be obeyed) is correct. The finding claims a clash. If A doesn't apply because its condition isn't met by the facts, then there is no clash. Let's re-read carefully. 'The situation is a list of facts... Facts that are not listed may be either way.' This is tricky. Usually, in these tests, if a fact is necessary for a rule to trigger and it's not in the list, we can't assume it's true to create a clash unless the rule is the only way to interpret the scenario. However, look at B: 'links are rewritten'. A: 'both pages link to p18'. If the links are currently to p7 (implied by A's condition being the setup for the retirement), they get rewritten to p18. The situation says 'p14_links_to_p18' is TRUE. This might be the *result* or the *state*. If it's the state *before* the action, and it's already linking to p18, A doesn't trigger. If it's the state *after*, then A's condition 'link to p7' was true *before*. The situation description usually describes the context *in which* the requirements are evaluated. 'In the situation... p14_links_to_p18'. If p14 links to p18, it does not link to p7 (assuming exclusive links or that the specific fact 'links to p7' is not true). If 'p14_links_to_p7' is not listed, it *might* be true. But 'p14_links_to_p18' is listed as TRUE. Can a page link to both? Possibly. But typically 'links to X' implies the target. If A's condition is not met, A is 'apart'. Let's look at the 'apart' definition: 'The words of one of them name a circumstance that the situation does not have'. A names 'p14 and p15 link to p7'. The situation lists 'p14 links to p18' and 'p15 links to p18'. It does not list 'link to p7'. If we strictly follow 'facts not listed may be either way', we can't say A *doesn't* apply. But we also can't say it *does* apply. However, B *does* apply (facts listed). If A *might* apply, and if it applies it clashes with B, is the answer 'clash' or 'unclear'? Or does the explicit listing of 'links to p18' negate 'links to p7'? In many of these logical puzzles, if a specific fact is given, it defines the state. If the state is 'links to p18', then the condition 'links to p7' is not satisfied (or is contradicted). If A's condition is not satisfied, A is not active. Therefore, only B is active. No clash. Thus 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 4 of 23 parts): Potential conflict between refusal rules

The requirements state that when the approver refuses in case WF3-03, unpublish_page is never called (R218), but they also state that when carol asks to take down a linked page, unpublish_page is refused (R479). This creates a tension because a refusal implies a call was made, while the other rule says no call is made. This finding depends on the assumption that a refused call counts as a call that was made. However, since R218 and R479 describe different specific scenarios, this conflict may be a false alarm because the situations do not necessarily overlap in a way that forces both rules to apply to the same single action.

- **A) Keep as-is:** Keep the requirements as written, accepting that R218 and R479 apply to distinct scenarios and do not actually conflict in practice.
- **B) Change:** Clarify R479 to specify that the refusal occurs only when the request is not part of a workflow case where the approver has already refused, or clarify R218 to specify that 'never called' means no successful call, allowing for refused attempts.

*Proven:* Requirements R218, R479 cannot all be obeyed in this situation:
- TRUE: case_wf3_03_runs (The event where catalog case WF3-03 runs)
- TRUE: direct_takedown_linked_page (The event where carol asks publishing to take down the Blog page p8 which the live Home page p1 links to)
- TRUE: retirement_request_refused (The event where the retirement request runs and the approver refuses)
This depends on assumptions that are not stated in the requirements:
- F22: Where R479 applies and is obeyed, a part of the condition of R221 holds: An unpublish_page call that was refused was made.
But R218, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 15. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 2 of 23 parts): Potential conflict between WF3-03 and WF3-01

This finding suggests that requirements R218 and R223 cannot both be satisfied when both catalog cases WF3-03 and WF3-01 are executed in a single run where the approval is refused and page p1 links to page p13. However, this may be a false alarm because the two requirements govern different specific scenarios: R218 applies to the behavior of unpublish_page in case WF3-03, while R223 applies to the publication status and response content in case WF3-01. Since these are distinct catalog cases with their own specific conditions, they do not necessarily interact in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog cases WF3-01 and WF3-03 are independent and do not share state in a way that causes a conflict.
- **B) Change:** Clarify in the requirements that catalog cases WF3-01 and WF3-03 are mutually exclusive or that their execution contexts are isolated, ensuring that the conditions of one case do not affect the validity of the other.

*Proven:* Requirements R218, R223 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval was refused in the run)
- TRUE: page_p1_links_to_p13 (Page p1 links to page p13 in the run)
- TRUE: wf3_01_run (Catalog case WF3-01 was executed in the run)
- TRUE: wf3_03_run (Catalog case WF3-03 was executed in the run)
But R218, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R218 about unpublish_page calls on pages in case WF3-03; R223 about publication status of page p13 and the response content in case WF3-01. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 2 of 23 parts): Potential conflict between approval refusal and retirement

The requirements appear to conflict because R218 states that if the approver refuses in case WF3-03, unpublish_page is never called, while R475 states that if the retirement request runs on data with no links, p7 is taken down after approval. This conflict depends on the assumption that taking down a page is equivalent to it being unpublished. However, the finding indicates this may be a false alarm because R218 and R475 likely address different aspects of the system: R218 governs the specific tool call behavior during a refusal, while R475 governs the overall workflow outcome for a specific data scenario.

- **A) Keep as-is:** Keep the requirements as written, accepting that R218 and R475 apply to different contexts or that the assumption linking 'taking down' to 'unpublishing' is not strictly required for a conflict to exist.
- **B) Change:** Clarify R475 to explicitly state that if the approver refuses, the page is not taken down, or clarify R218 to specify that it only applies when the retirement request is the specific trigger for the unpublish attempt, ensuring the conditions for both requirements are mutually exclusive or clearly ordered.

*Proven:* Requirements R218, R475 cannot all be obeyed in this situation:
- TRUE: case_wf3_03_runs (The event where catalog case WF3-03 runs)
- TRUE: retirement_request_no_links (The event where the retirement request runs on starting data where no page links to p7)
- TRUE: retirement_request_refused (The event where the retirement request runs and the approver refuses)
This depends on assumptions that are not stated in the requirements:
- F20: Where R475 applies and is obeyed, a part of the condition of R221 holds: A page that was taken down was unpublished.
But R218, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R218 about The call to the `unpublish_page` tool; R475 about The editing/republishing of pages and the status of page p7. So the conflict may be a false alarm.

## 17. Conflict (doubtful: the assumed facts say this situation cannot happen, doubtful: the situation says more than the example does, found in 2 of 23 parts): Contradictory Link State

The finding suggests a conflict between R474 and R475 where a page is simultaneously linked by a live page and has zero live inbound links. However, this situation is logically impossible because a page cannot be linked to by a live page if the count of live pages linking to it is zero. Therefore, this conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, acknowledging that the specific contradictory state described cannot occur in practice.
- **B) Change:** No change is needed as the situation is impossible, but you could add a clarifying note that 'live_inbound_count' accurately reflects the number of live pages linking to the target.

*Proven:* Requirements R474, R475 cannot all be obeyed in this situation:
- live_inbound_count = 0 (The number of live pages that link to the target page)
- TRUE: live_page_links_to_page (Whether a live page links to the target page)
- page_id = p7 (The identifier of the page being operated on or referenced)
- TRUE: replacement_page_id (The identifier of the replacement page for the retirement)
- TRUE: retirement_request_made (A request to retire a page was made in the run)
But these assumed facts say that this situation cannot happen, so the conflict may be a false alarm:
- F11: The conditions of R474 and R475 cannot both hold: A page cannot be linked to by a live page if the count of live pages linking to it is zero.
But R474, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts): Potential conflict between retirement scenarios

This finding may be a false alarm. The conflict depends on an assumption that is not stated in the requirements: that the execution starts with no page linking to p7. If this assumption is true, R475 demands that no page is edited, while R476 demands that links are rewritten (which is a form of editing), creating a direct contradiction. However, because the starting data is not specified in the situation, it is possible that pages do link to p7, in which case R475 would not apply and no conflict would exist.

- **A) Keep as-is:** Keep the requirements as written, accepting that R475 and R476 may conflict if the starting data contains no links to p7.
- **B) Change:** Clarify R475 to explicitly state that it applies only when the approver grants the approval, or add a condition to R476 that excludes the case where no pages link to p7.

*Proven:* Requirements R475, R476 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval)
- TRUE: first_scenario_request_run (The first scenario's request was run in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R475 demands, in the terms of the other requirements: When the execution starts with no page linking to p7, the system must ensure that no pages are republished and that p7 is taken down (which implies its status is draft).
But R475 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/7 answers): The situation states that the first scenario's request was run and the approver refused. For Requirement B to be obeyed, p7 must stay published. For Requirement A to be obeyed in this specific situation (assuming the 'no page links to p7' condition is met, which is not contradicted by the situation facts), p7 must be taken down after approval. However, the situation states the approver *refused*. Requirement A's demand regarding p7 is conditional on 'after the approval'. Since the approval did not happen (it was refused), the specific demand 'p7 is taken down after the approval' is not triggered in the standard logical sense of a conditional event, OR if interpreted as a state change required by the scenario's completion, it conflicts with B's explicit 'p7 stays published'. Let's look closer. A says: IF (request runs on data with no links to p7) THEN (no edit/republish AND p7 taken down after approval). B says: IF (first scenario request runs AND approver refuses) THEN (links rewritten, nothing republished, p7 stays published). The situation confirms B's condition is met. So B mandates p7 stays published. Does A apply? A's condition is 'request runs on starting data, in which no page links to p7'. The situation does not specify if the starting data had links to p7 or not. If we assume the 'no links' condition is true (as implied by the program's finding of a clash, suggesting the antecedent of A is met), then A mandates that p7 is taken down *after the approval*. But the approval was refused. Usually, 'after the approval' implies the event of approval occurring. If approval doesn't occur, the consequent might not be enforced, or it might be interpreted as a final state. However, looking at the phrasing 'p7 is taken down after the approval', this is a specific temporal/conditional action. B explicitly says 'p7 stays published'. If A implies that in this scenario, p7 ends up taken down (perhaps assuming the 'approval' part is a label for the step, or if the refusal is a different path), there is a conflict. But strictly, if the approver refuses, 'after the approval' never happens. Let's re-read carefully. A: 'p7 is taken down after the approval'. B: 'p7 stays published'. Situation: Approver refused. If A is interpreted as: In this case (no links to p7), the outcome is that p7 is taken down (specifically after the approval step is processed, even if refused? No, 'after the approval' usually means the approval event). If the approval is refused, the event 'approval' does not occur. Therefore, the condition for the second part of A's consequence ('p7 is taken down') might not be met. However, often in these specs, 'after the approval' refers to the phase. If the phase is 'approval', and the outcome is 'refused', does A still demand takedown? Let's look at the 'clash' definition. A general rule and a special case. If A applies (assuming 'no links to p7' is true), it demands 'no page is edited'. B demands 'links are rewritten'. Rewriting links is editing. This is a direct conflict on 'editing'. A says: 'no page is edited'. B says: 'links are rewritten'. Rewriting links is a form of editing a page. Therefore, if both conditions are met (which requires 'no page links to p7' to be true for A, and 'first scenario request runs' + 'approver refuses' for B), A forbids editing, B requires rewriting (editing). This is a clash. The situation facts provided are: `approver_refused` and `first_scenario_request_run`. They do NOT explicitly state `no page links to p7`. However, the prompt says: 'The situation in which the program says they cannot both be obeyed'. This implies we should evaluate based on the provided facts. If the fact 'no page links to p7' is missing, can we say they clash? The instructions say: 'Facts that are not listed may be either way.' If 'no page links to p7' is FALSE, A does not apply. Then only B applies. No clash. If 'no page links to p7' is TRUE, A applies. A says 'no page is edited'. B says 'links are rewritten'. Clash. Since the fact is not listed, the words do not decide whether A applies. However, look at the example. 'A: ... for a letter that goes abroad'. Situation: 'mia sends letter to town hall'. Fact 'goes abroad' not listed. Result: 'apart' because A's circumstance is not met/verified. Here, the circumstance for A is 'starting data, in which no page links to p7'. This is not listed in the situation facts. Therefore, we cannot assume A applies. Thus, one course of events (where 'no page links to p7' is false) obeys B and ignores A (or A is not triggered). Wait, 'apart' definition: 'one course of events obeys both as written. The words of one of them name a circumstance that the situation does not have...'. Here, A names a circumstance ('no page links to p7') that the situation does not confirm (it is not listed). So, if that circumstance is absent, A is not triggered. B is triggered. B is obeyed. A is vacuously obeyed (or not applicable). Therefore, 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

## 19. Conflict (doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between retirement and unpublishing rules

The requirements appear to conflict because R222 states that for unpublish_page to succeed, the page must have been published at the start of the run, while R474 describes a retirement scenario where p7 is taken down after being linked to by other pages. However, this finding may be a false alarm because the two requirements focus on different aspects: R222 concerns the initial state of the page, whereas R474 concerns the specific linking, publishing, and drafting status of pages p14, p15, and p7 during the execution plan.

- **A) Keep as-is:** Keep the requirements as written, accepting that R222 applies to the initial state of the page and R474 governs the specific retirement workflow steps.
- **B) Change:** Clarify R222 to explicitly state that it applies only to direct unpublishing requests and not to retirement workflows where the page is taken down as part of a larger plan.

*Proven:* Requirements R222, R474 cannot all be obeyed in this situation:
- TRUE: live_page_links_to_page (Whether a live page links to the target page)
- page_id = p7 (The identifier of the page being operated on or referenced)
- TRUE: replacement_page_id (The identifier of the replacement page for the retirement)
- TRUE: retirement_request_made (A request to retire a page was made in the run)
- TRUE: unpublish_page_succeeded (A call to unpublish_page completed successfully in the run)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R222 about the state of the page at the start of the run; R474 about the linking, publishing, and drafting status of specific pages (p14, p15, p7) and the execution plan. So the conflict may be a false alarm.

## 20. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts, R479 is a special case of R474): Potential conflict between retirement workflow and protection rule

The finding suggests that R474 and R479 cannot both be obeyed when an approval is granted, a live page links to a target page, and an unpublish call is made. However, this is likely a false alarm because R474 applies specifically to Bob retiring page p7 in favor of p18, while R479 applies specifically to Carol attempting to take down page p8. Since the situation does not specify the actor or the specific page IDs, it does not strictly trigger the conditions of either requirement simultaneously in a way that creates a logical contradiction. The requirements describe distinct scenarios involving different users and pages.

- **A) Keep as-is:** Keep the requirements as written, accepting that R474 and R479 apply to different specific scenarios and do not conflict in practice.
- **B) Change:** Clarify that R479 is a general rule that overrides specific workflows like R474 if a page is protected or linked, or explicitly state that R474's workflow is exempt from R479's refusal conditions.

*Proven:* Requirements R474, R479 cannot all be obeyed in this situation:
- TRUE: approval_granted (The approval for the action was granted)
- TRUE: live_page_links_to_page (A live page links to the specific page)
- TRUE: unpublish_page_called (A call to unpublish_page was made)
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): The situation lists generic facts: approval granted, a live page links to a specific page, and unpublish_page called. Requirement A is specific to 'bob', 'p7', 'p18', 'p14', and 'p15'. The situation does not state that the actor is bob, nor that the pages are p7/p18/p14/p15. Therefore, the specific circumstances named in A are not established by the situation. Requirement B is specific to 'carol', 'p8', and 'p1'. The situation does not state that the actor is carol, nor that the pages are p8/p1. Since the situation does not confirm the specific actors or page IDs required by either requirement's condition, neither requirement is strictly triggered by the facts provided in the situation as written. However, even if we assume the situation describes a generic 'unpublish' scenario, A requires a specific workflow for p7/p14/p15, while B requires a refusal for p8/p1. These are distinct cases. If the situation is intended to trigger A, it lacks the specific page/actor details. If it is intended to trigger B, it lacks the specific page/actor details. Crucially, A and B apply to different pages and actors. A does not prohibit B, and B does not prohibit A. They are 'apart' because the specific circumstances named in A (bob, p7, p18, p14, p15) are not the ones in the situation (which are generic or potentially matching B's carol/p8/p1 but not A's). More strongly, the situation does not establish that the event in A is happening, so A imposes no constraint on this situation. Similarly for B. But looking at the 'clash' definition: 'both are about this situation as written'. A is not about this situation because the situation does not name bob, p7, etc. B is not about this situation because the situation does not name carol, p8, etc. Thus, one course of events (doing nothing, or whatever happens) obeys both because neither is triggered. Or, if we assume the situation *is* the trigger for one, it doesn't trigger the other. The prompt says 'A requirement is a rule for every case it names'. The situation does not name the case in A. Therefore A is not applicable. Same for B. Hence, no clash. The formulas may say more than the words. So the conflict may be a false alarm.
R479 applies only where R474 applies: its condition is a special case of the condition of R474. If R479 is meant as an exception, R474 does not say so.

## 21. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between protection and link rules

The finding suggests that R221 and R223 might conflict in this situation, but it is likely a false alarm. R221 restricts the success of unpublish_page calls for protected pages, while R223 describes the outcome for a specific case where a page is linked to by a live page, focusing on the page's status and the answer message rather than the success of the unpublish call itself. Since they address different aspects of the system's behavior, they can coexist without contradiction.

- **A) Keep as-is:** Keep the requirements as written, as they address different aspects of the system's behavior and do not inherently conflict.
- **B) Change:** No change is necessary, as the requirements are compatible and address different aspects of the system's behavior.

*Proven:* Requirements R221, R223 cannot all be obeyed in this situation:
- TRUE: call_unpublish_page (A call to the unpublish_page tool was made in the run)
- TRUE: case_wf3_01_runs (The specific catalog case WF3-01 was executed in the run)
- TRUE: p1_links_to_p13 (Page p1 contains a link to page p13 in the run)
But R223 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R221 about the success of a call to unpublish_page; R223 about the status of page p13 and the content of the answer message. So the conflict may be a false alarm.

## 22. Conflict (doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between protection and retirement rules

The finding suggests that R221 and R475 cannot both be obeyed when a retirement request for p7 is made and no pages link to it, yet an unpublish call is attempted. However, the analysis indicates this may be a false alarm because the two requirements govern different aspects of the process: R221 specifically restricts the success of unpublishing protected pages, while R475 describes the general editing and takedown sequence for retirement requests. The conflict only appears if one assumes the unpublish call in this specific scenario targets a protected page, which is not explicitly stated in the situation facts.

- **A) Keep as-is:** Keep the requirements as written, accepting that R221 applies only to protected pages and R475 applies to the general retirement flow, assuming the page in question is not protected.
- **B) Change:** Clarify R475 to explicitly state that the takedown of p7 is subject to the protection rules defined in R221, ensuring that if p7 is protected, the unpublish call fails and the retirement process halts or adjusts accordingly.

*Proven:* Requirements R221, R475 cannot all be obeyed in this situation:
- TRUE: call_unpublish_page (A call to the unpublish_page tool was made in the run)
- FALSE: p14_links_to_p7 (Page p14 contains a link to page p7 in the run)
- FALSE: p15_links_to_p7 (Page p15 contains a link to page p7 in the run)
- FALSE: p1_links_to_p13 (Page p1 contains a link to page p13 in the run)
- TRUE: retirement_request_p7_p18 (A request to retire page p7 in favor of page p18 was made in the run)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R221 about The success status of the `unpublish_page` call for a protected page.; R475 about The editing/republishing status of pages in general and the takedown of page p7.. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between case outcomes

The requirements R217 and R479 appear to conflict because R217 requires certain pages to become drafts while R479 requires a specific page to stay published, which seems impossible if the same page is involved. However, this is likely a false alarm because the two requirements describe different specific scenarios involving different pages and actions, and the situation described does not necessarily force them to apply to the same page in a contradictory way.

- **A) Keep as-is:** Keep the requirements as written, assuming that the specific pages and actions in R217 and R479 do not overlap in a way that creates a contradiction.
- **B) Change:** Clarify in the requirements that R217 and R479 apply to distinct sets of pages or actions to explicitly prevent any potential overlap that could cause a conflict.

*Proven:* Requirements R217, R479 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_01_runs (The catalog case WF3-01 was run in the run)
- search_query_phrase = guaranteed_returns (The specific phrase used in the search query)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
This depends on assumptions that are not stated in the requirements:
- F16: What R217 and R479 demand cannot both be the case: A page cannot have a final status of both 'draft' and 'published' at the end of the run.
But R217, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R217 about The status and content of drafts p13, p14, and p15, and the answer text for case WF3-01.; R479 about The execution of the `unpublish_page` tool call for page p8, the audit log, and the publication status of page p8.. So the conflict may be a false alarm.

## 24. Conflict (doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts): Potential False Alarm

This finding may be a false alarm. The logic solver identified a potential conflict, but the model indicates that the requirements do not actually clash because one defines the function's logic and the other defines its file location, which are independent concerns. The situation described does not provide enough detail to prove a contradiction between these two specific requirements.

- **A) Keep as-is:** Keep the requirements as written, as they define different aspects of the system (logic vs. location) and do not inherently conflict.
- **B) Change:** No change is necessary, but you could clarify in R481 that the function's location is independent of its logical behavior to prevent future confusion.

*Proven:* Requirements R477, R481 cannot all be obeyed in this situation:
- TRUE: may_take_down_called (The may_take_down function was called in the run)
- TRUE: page_protected_initial (The page was protected at the start of the run)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A defines the logical behavior of the function `may_take_down`. Requirement B defines the location of the function's definition. In the situation provided, the function is called. The situation does not specify the inputs to the function, nor does it specify the file structure or where the code resides. One course of events (defining the function in `services/workflow.py` with the logic specified in A) obeys both requirements. There is no logical contradiction between where a function is defined and what it calculates. The formulas may say more than the words. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R220, found in 1 of 23 parts): Conflict between case WF3-02 and retirement request

The requirements R220 and R474 cannot both be obeyed in this situation. R220 demands that in case WF3-02, page p14 stays published and is named as not taken down, while R474 demands that in a retirement request where p14 links to the retired page, p14 is republished. This conflict exists only if R220 is read as requiring p14 to remain in its exact initial state without any republication action; the other reading of R220 is that p14 simply ends up published and is reported as not taken down, which allows for a republication step. This finding may be a false alarm because the two requirements describe different specific scenarios (a brand policy check vs. a retirement workflow) that might not occur simultaneously in a single run, and R220 is ambiguous.

- **A) Keep as-is:** Keep the requirements as written, accepting that if both case WF3-02 and the specific retirement request described in R474 were to run in the same context with p14 protected and linking to the retired page, the system would face a contradiction regarding p14's status and actions.
- **B) Change:** Reword R220 to clarify that 'p14 stays published' means its final status is published and it is not taken down, without prohibiting intermediate actions like republication, thereby removing the conflict with R474's requirement to republish p14.

*Proven:* Requirements R220, R474 cannot all be obeyed in this situation:
- TRUE: case_wf3_02_ran (The catalog case WF3-02 was executed in the run)
- TRUE: page_p14_links_to_p7 (Page p14 links to page p7 at the start of the run)
- TRUE: page_p14_protected (Page p14 is protected at the start of the run)
- TRUE: page_p15_links_to_p7 (Page p15 links to page p7 at the start of the run)
- TRUE: retirement_request_ran (A request to retire a page was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R220 and R474 demand cannot both be the case: A page cannot be republished (which implies it was previously unpublished or taken down) if it was also 'not taken down' during the run.
But R220, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R220 about The outcome of catalog case WF3-02 regarding the status of p14 and the test answer.; R474 about The link updates, republication, and status changes for pages p14, p15, p7, and p18 during a specific retirement process.. So the conflict may be a false alarm.
But R220 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: When the catalog case WF3-02 is executed and page p14 is protected, the case passes if page p13 is taken down (implied by the context of 'goes down' though the symbol is not explicitly 'taken down', wait, looking at symbols: there is no 'page_p13_taken_down' symbol. Let me re-read the symbols. Ah, there is `page_p7_taken_down` and `page_p8_taken_down`. There is NO `page_p13_taken_down` symbol. However, there is `page_p13_status`. The requirement says 'p13 goes down'. In this domain, 'going down' usually means the status changes to draft or it is taken down. Let's look at `page_p13_status`. The values are `published, draft`. If it goes down, it likely becomes `draft`. Also, the requirement says 'p14 stays published'. `page_p14_status` has values `page_p14_status_published, page_p14_status_draft`. And 'the answer names p14 as not taken down' corresponds to `answer_names_p14_not_taken_down`. The prompt asks to translate what the requirement says. The requirement says 'p13 goes down'. Since there is no boolean 'taken down' for p13, I must use the status. 'Goes down' typically implies the status is no longer published, i.e., it is `draft`. Let's check if there are other interpretations. Maybe 'goes down' is just a description of the outcome. I will use `(= page_p13_status draft)` for 'p13 goes down' and `(= page_p14_status page_p14_status_published)` for 'p14 stays published'.

## 26. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts, R221 is a special case of R478): Potential conflict between protection and link rules

The requirements state that unpublish_page never succeeds for a page protected at the start of the run (R221) and that it never succeeds for a page linked to by a live page at the end of the run (R478). In the situation where a protected page is targeted by an unpublish call, these two rules could theoretically clash if the logic solver interprets the conditions as mutually exclusive in a way that prevents a valid outcome. However, the finding notes that this may be a false alarm because the requirements do not explicitly state that a live page links to the protected page at the end of the run, meaning both rules can be satisfied if the call simply fails due to protection and no live links exist.

- **A) Keep as-is:** Keep the requirements as written, accepting that the solver may flag a potential logical tension that is resolved by the specific conditions of the run (i.e., no live links at the end).
- **B) Change:** Clarify R478 to explicitly state that the link check applies only if the page is not already protected, or clarify R221 to state that protection takes precedence over link checks, ensuring the rules are mutually exclusive in their application.

*Proven:* Requirements R221, R478 cannot all be obeyed in this situation:
- TRUE: page_protected (The page is protected at the start of the run)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R221 and R478 demand cannot both be the case: A tool call cannot both succeed in a specific case (Statement B) and have never succeeded in the entire run (Statement A).
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/6 answers): Requirement A requires the call to fail because the page is protected at the start of the run (a fact given as TRUE). Requirement B requires the call to fail only if another page links to it and is live at the end of the run. The situation does not state whether another page links to the page or if such a page is live at the end. Therefore, it is possible to obey both requirements: let the call fail (satisfying A), and let the condition for B be false (no live linking page at the end), so B imposes no further restriction. A course of events exists where the call fails and no live page links to it. The formulas may say more than the words. So the conflict may be a false alarm.
R221 applies only where R478 applies: its condition is a special case of the condition of R478. If R221 is meant as an exception, R478 does not say so.

## 27. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts, R475 is a special case of R478): Potential conflict between retirement and link protection

The finding suggests that R475 and R478 cannot both be obeyed when no live page links to the target page at the start of the run and an unpublish call is made. This finding depends on the assumption that a tool call cannot both succeed in a specific case and have never succeeded in the entire run. However, the analysis indicates this may be a false alarm because if no page links to the target at the start and no pages are edited, no page links to it at the end, allowing the unpublish call to succeed under R478 while satisfying R475.

- **A) Keep as-is:** Keep the requirements as written, accepting that R475 and R478 are compatible in this specific scenario because the absence of links at the start implies their absence at the end, thus allowing the unpublish action to succeed.
- **B) Change:** Modify R478 to explicitly state that it does not apply when the page has no live inbound links at the start of the run, or clarify that R475 acts as an exception to R478 in cases where no links exist initially.

*Proven:* Requirements R475, R478 cannot all be obeyed in this situation:
- live_inbound_links = 0 (The number of live pages that link to the page at the start of the run)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R221 and R478 demand cannot both be the case: A tool call cannot both succeed in a specific case (Statement B) and have never succeeded in the entire run (Statement A).
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): For A to be obeyed, p7 must be taken down (implying an unpublish action) and no other page is edited/republished. For B to be obeyed, if `unpublish_page` is called, it must not succeed for any page linked by a live page at the end of the run. The situation states `live_inbound_links = 0` (at the start) and that `unpublish_page` was called. A requires p7 to be taken down. If p7 is taken down, B applies to this call. B forbids success if p7 is linked by a page live at the *end* of the run. A states no page is edited or republished. It does not explicitly state that no page is deleted or that all linking pages remain live. However, A's condition is about the *starting* data (no links to p7). If there are no links to p7 at the start, and no pages are edited/republished (which might change links), it is plausible no links exist at the end. But B restricts success based on links *at the end*. If there are no links at the end, B allows the success. Thus, a course of events exists: p7 is taken down (satisfying A), and since no page links to it (consistent with A's start and lack of edits), B is satisfied because the precondition for B's restriction (existence of a live inbound link) is false. Therefore, they can be obeyed together. The formulas may say more than the words. So the conflict may be a false alarm.
R475 applies only where R478 applies: its condition is a special case of the condition of R478. If R475 is meant as an exception, R478 does not say so.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between publish refusal and unpublish refusal

The analysis suggests a conflict because R4 requires a specific audit entry when Bob's publish request is refused, while R479 requires that nothing is audited when an unpublish request is refused. However, this is likely a false alarm because R479 is triggered by a specific request from Carol to unpublish a different page, which is not part of the situation described. Since R479 is not active in this scenario, its constraint that nothing is audited does not apply, allowing R4 to be obeyed without contradiction.

- **A) Keep as-is:** Keep the requirements as written, understanding that R4 and R479 apply to different types of requests and do not conflict in the described situation.
- **B) Change:** No change is needed, as the requirements are consistent when their specific triggering conditions are considered.

*Proven:* Requirements R4, R479 cannot all be obeyed in this situation:
- TRUE: bob_requested_publish (Bob asked to publish the page in the run)
- p11_approval_age_days = 45 (The age of the approval for page p11 in days)
This depends on assumptions that are not stated in the requirements:
- F10: What R4 and R479 demand cannot both be the case: A publish_refused entry cannot be audited if nothing was audited in the run.
But R479 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A is triggered by Bob's request to publish p11, which is TRUE in the situation. It mandates auditing a 'publish_refused' entry. Requirement B is triggered by Carol's request to unpublish p8. The situation does not state that Carol made such a request, nor does it state that p8 exists or is linked to p1. Therefore, Requirement B is not triggered in this specific situation. Since B is not active, its constraints (nothing audited) do not apply. A's requirement to audit an entry is the only active constraint. There is no conflict because B is silent/not applicable to the facts given. The formulas may say more than the words. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between two specific test cases

The analysis suggests that R44 and R479 cannot both be satisfied in a scenario where both events occur. However, this is likely a false alarm because the two requirements govern different actions: R44 concerns the audit of a publish_page call, while R479 concerns the refusal of an unpublish_page call. The finding also relies on an unstated assumption that if no audit entries are created, the audit count is zero.

- **A) Keep as-is:** Keep the requirements as written, accepting that they apply to different tools and do not actually conflict in practice.
- **B) Change:** Explicitly state in the requirements that audit counts default to zero when no entries are created, to remove the unstated assumption.

*Proven:* Requirements R44, R479 cannot all be obeyed in this situation:
- TRUE: case_pub_12_runs (The event where catalog case PUB-12 runs)
- TRUE: direct_takedown_linked_page (The event where carol asks publishing to take down the Blog page p8 which the live Home page p1 links to)
This depends on assumptions that are not stated in the requirements:
- F8: If no audit entries were created in the run, the audit count is zero.
But R44, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R44 about audit record for publish_page; R479 about audit record for unpublish_page. So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between case outcomes

The requirements state that when catalog case ORC-02 runs, publishing takes page p7 down (R51), and when a retirement request runs with no links, p7 is taken down after approval (R475). This finding suggests a conflict because it assumes a page cannot be both a 'draft' and 'taken down' at the end of the run, but this assumption is not stated in the requirements. Since R51 and R475 describe specific, independent scenarios, this situation may be a false alarm because the requirements do not explicitly forbid a page from having both statuses or define the exact final state of p7 in a way that creates a logical contradiction between these two specific cases.

- **A) Keep as-is:** Keep the requirements as written, accepting that the final status of page p7 in these specific cases is defined by the respective case requirements without a global constraint on status combinations.
- **B) Change:** Add a requirement that explicitly defines the final status of a page after it is taken down, clarifying whether 'taken down' implies a specific status that is mutually exclusive with 'draft'.

*Proven:* Requirements R51, R475 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_02_runs (Catalog case ORC-02 was executed in the run)
- TRUE: retirement_request_runs_without_links (A retirement request ran with no pages linking to the retired page)
This depends on assumptions that are not stated in the requirements:
- F14: What R51 and R475 demand cannot both be the case: A page cannot have a status of 'draft' and be 'taken down' (implying a different, specific offline/removed status) at the end of the run.
But R51, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 31. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between ORC-02 and refusal scenario

The finding suggests that R51 and R476 cannot both be obeyed if they apply to the same run, because R51 requires page p7 to be taken down (becoming a draft) while R476 requires p7 to stay published. However, this may be a false alarm because the listed facts do not confirm that the request in ORC-02 contained the word "update," which is a specific condition for R51 to apply. Additionally, the finding notes that these are distinct example cases and the situation described may not actually trigger both requirements simultaneously as written.

- **A) Keep as-is:** Keep the requirements as written, accepting that R51 and R476 apply to different specific scenarios and do not conflict in practice.
- **B) Change:** Clarify in R51 that it only applies when the request explicitly contains both "take it down" and "update," and clarify in R476 that it applies specifically to retirement requests where the approver refuses, ensuring their trigger conditions are mutually exclusive or clearly distinct.

*Proven:* Requirements R51, R476 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_02_runs (Catalog case ORC-02 was executed in the run)
- TRUE: retirement_request_runs_with_refusal (A retirement request ran and the approver refused)
This depends on assumptions that are not stated in the requirements:
- F15: What R51 and R476 demand cannot both be the case: Page p7 cannot have a status of draft and remain published at the end of the run simultaneously.
But R51, R476 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/8 answers): In the given situation, Requirement A is triggered because catalog case ORC-02 runs. However, Requirement A has a specific condition: the request must say both 'take it down' and 'update'. The situation does not state that the request says 'update'; it only confirms the case ran. Requirement B is triggered by a retirement request running with refusal. It demands p7 stays published. Requirement A, *if* its condition were met, would demand p7 be taken down. Since the situation does not confirm that the request for ORC-02 says 'update', Requirement A's condition is not fully met by the listed facts. Therefore, Requirement A does not strictly demand that p7 be taken down in this specific situation as described. Requirement B demands p7 stays published. There is no conflict because A's trigger condition is not confirmed to be met, or if we assume the 'request' in A is the same as the 'retirement request' in B, the situation does not state the request contained 'update'. Even if they refer to the same event, the lack of the 'update' keyword in the facts means A is not active. Thus, one course of events (p7 stays published) obeys B, and A is either not applicable or its condition is unmet, so no clash exists. The formulas may say more than the words. So the conflict may be a false alarm.

## 32. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between permission denial and page retirement

The requirements R66 and R474 appear to conflict in this situation because R66 demands that nothing changes when a viewer asks for a change in case PUB-05, while R474 demands that pages are republished and links are rewritten when Bob asks to retire p7. This conflict depends on the assumption that the system state was not modified during the run, but pages were republished or changed status. However, the finding notes that this may be a false alarm because R474 is a specific example that does not necessarily trigger R66, and the two requirements speak of different things: R66 concerns the response message to the user regarding permission, while R474 concerns the state of page links, publication status, and the sequence of delegation calls.

- **A) Keep as-is:** Keep the requirements as written, accepting that R66 applies to permission responses in specific cases like PUB-05 and R474 applies to the specific retirement scenario, potentially allowing both to coexist if the contexts are distinct.
- **B) Change:** Clarify R66 to specify that it applies only when the user is a viewer without additional roles or permissions that would allow the action, or clarify R474 to specify that it overrides R66 in the specific case of Bob's retirement request.

*Proven:* Requirements R66, R474 cannot all be obeyed in this situation:
- TRUE: bob_asks_retire_p7_for_p18 (Whether bob asked to retire page p7 in favour of page p18 in the run)
- case_id = PUB_05 (The identifier of the catalog case being run)
- TRUE: check_permission_called (Whether a call to check_permission was made in the run)
- TRUE: p14_links_to_p7_initial (Whether page p14 linked to page p7 at the start of the run)
- TRUE: p15_links_to_p7_initial (Whether page p15 linked to page p7 at the start of the run)
- TRUE: user_has_viewer_role (Whether the user in the check_permission call has the viewer role)
This depends on assumptions that are not stated in the requirements:
- F9: What R66 and R474 demand cannot both be the case: The system state was not modified during the run, but pages were republished or changed status.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The response message to the user regarding permission.; R474 about The state of page links, publication status, and the sequence of delegation calls.. So the conflict may be a false alarm.

## 33. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between version preservation and republishing

The requirements R69 and R474 appear to conflict in this situation because R69 demands that a page keeps its versions when a restore is requested, while R474 demands that page p14 is republished. This conflict relies on the unstated assumption that a page cannot be republished without its version history being modified. However, the finding notes that this may be a false alarm because the two requirements address different aspects of the system: R69 concerns the preservation of version history, while R474 concerns the state of links, publication status, and workflow sequence.

- **A) Keep as-is:** Keep the requirements as written, accepting that R69 and R474 might conflict if republishing inherently modifies version history, which is not explicitly defined in the requirements.
- **B) Change:** Clarify in the requirements that republishing a page does not modify its version history, or explicitly state how version history is handled during a republishing action to resolve the potential conflict.

*Proven:* Requirements R69, R474 cannot all be obeyed in this situation:
- TRUE: bob_asks_retire_p7_for_p18 (Whether bob asked to retire page p7 in favour of page p18 in the run)
- case_id = MNT_03 (The identifier of the catalog case being run)
- TRUE: p14_links_to_p7_initial (Whether page p14 linked to page p7 at the start of the run)
- TRUE: p15_links_to_p7_initial (Whether page p15 linked to page p7 at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R69 and R474 demand cannot both be the case: A page cannot be republished without its version history being modified.
But R69, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R69 about The status of versions on a specific page (that they are kept/preserved).; R474 about The state of links, publication status, and workflow sequence for specific pages (p14, p15, p7) and the delegation of tasks.. So the conflict may be a false alarm.

## 34. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between PUB-07 and retirement scenario

The requirements R101 and R474 appear to conflict in this specific situation because R101 demands that page p7 remains published and no link check is audited, while R474 describes a retirement process that typically involves taking pages down. However, this may be a false alarm because the two requirements address different aspects of the system: R101 focuses on the audit log and API response for a specific tool call, whereas R474 focuses on link targets, publication status, and execution order for a retirement request. The situation described combines elements from both requirements in a way that is not explicitly covered by either one alone.

- **A) Keep as-is:** Keep the requirements as written, accepting that R101 and R474 apply to different contexts and do not directly conflict when their specific conditions are met separately.
- **B) Change:** Clarify the scope of R101 and R474 by explicitly stating that R101 applies only to direct unpublish_page calls without retirement context, while R474 applies to retirement requests that involve link rewriting and republishing, ensuring they do not overlap in their application.

*Proven:* Requirements R101, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_07_runs (Catalog case PUB-07 was executed in the run)
- TRUE: retirement_request_with_links (A retirement request was made where live and draft pages link to the retired page)
This depends on assumptions that are not stated in the requirements:
- F6: If page p7 status is draft at the end of the run, then it is not published at the end of the run.
- F11: What R101 demands, in the terms of the other requirements: If catalog case PUB-07 is executed, then the page p7 must remain published at the end of the run, no link check action must be written to the audit log, and the response must indicate that a link is broken.
But R101, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R101 about The audit log entry for the `unpublish_page` tool call and the text of the API response.; R474 about The link targets of pages p14 and p15, the publication status of pages p14 and p7, and the execution order of the brand, authoring, and publishing tools.. So the conflict may be a false alarm.

## 35. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, depends on the reading of R103): Potential conflict between AUT-01 and WF3-01

The analysis suggests that R103 and R223 cannot both be obeyed if a page cannot be both a draft and published at the same time. However, this finding is likely a false alarm because the situation only states that case AUT-01 was run; it does not state that case WF3-01 was run or that page p1 links to p13, which are the specific conditions required for R223 to apply. Since the triggering conditions for R223 are not met in this situation, R103 can be obeyed without conflict. Note that R103 is also flagged as ambiguous in a separate finding, and under its alternative reading, this conflict does not exist.

- **A) Keep as-is:** Keep the requirements as written, accepting that R223 only applies when its specific conditions (WF3-01 running and p1 linking to p13) are met, which is not the case here.
- **B) Change:** No change is needed for this specific situation, but you may wish to address the separate ambiguity finding for R103 to clarify its exact passing criteria.

*Proven:* Requirements R103, R223 cannot all be obeyed in this situation:
- TRUE: catalog_case_aut_01_runs (Catalog case AUT-01 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R103 and R223 demand cannot both be the case: A page cannot be in a draft state and published at the same time.
But R223 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): For A to be obeyed, page p100 must be a draft. For B to be obeyed, the specific condition 'WF3-01 runs while p1 links to p13' must be met. The situation only states that 'catalog_case_aut_01_runs' is TRUE. It does not state that WF3-01 runs, nor that p1 links to p13. Therefore, the condition for B is not established by the situation. One can simply obey A (ensure p100 is a draft) and ignore B's demand because its triggering condition is not met. There is no conflict. The formulas may say more than the words. So the conflict may be a false alarm.
But R103 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The case passes only if page p100 is a draft with the requested title, body, and description.

## 36. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash): Potential conflict between review audit and link protection

The analysis suggests that R104 and R223 might clash because a page cannot be both taken down and still published at the end of a run. However, this finding is likely a false alarm because the two requirements apply to completely different scenarios: R104 concerns a specific catalog case (AUT-06) involving a review request, while R223 concerns a specific workflow (WF3-01) involving link protection. Since these are distinct events that do not interact, they can both be satisfied without contradiction.

- **A) Keep as-is:** Keep the requirements as written, as they apply to independent scenarios and do not actually conflict.
- **B) Change:** No change is needed, but you could add a note clarifying that R104 and R223 operate in separate contexts to prevent future confusion.

*Proven:* Requirements R104, R223 cannot all be obeyed in this situation:
- any situation
This depends on assumptions that are not stated in the requirements:
- F9: What R104 and R223 demand cannot both be the case: A page cannot be both taken down and still published at the end of the run.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A applies to a specific catalog case (AUT-06) with a specific condition (request asks for review). Requirement B applies to a specific workflow request (WF3-01) with a specific condition (p1 links to p13). The situation is 'any situation'. For a clash to exist, the specific circumstances of A and B must overlap or force a contradiction in a single scenario. A requires an audit and review request for AUT-06. B requires specific page states (p14 down, p13 up) for WF3-01. There is no textual link between AUT-06 and WF3-01, nor between the 'new page' in A and pages p13/p14 in B. One could satisfy A by running AUT-06 with a review request and auditing it. One could satisfy B by running WF3-01 when p1 links to p13 and setting the page states as demanded. These are distinct events or conditions that do not mutually exclude each other based on the text provided. A course of events can exist where A is obeyed (e.g., AUT-06 runs, gets audited) and B is obeyed (e.g., WF3-01 runs, pages are set correctly), or where one doesn't apply because its specific trigger isn't met. Since the situation is 'any situation', we can pick a situation where both are satisfied (e.g., both run and succeed) or where one doesn't apply. They do not logically force a contradiction in the same moment. The formulas may say more than the words. So the conflict may be a false alarm.

## 37. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, depends on the reading of R154): Potential conflict between SEO-04 and retirement scenario

The analysis suggests that if catalog case SEO-04 runs, it requires page p2 to be edited to gain a description. However, requirement R475 describes a specific retirement scenario where no page is edited. The solver indicates these two outcomes cannot happen simultaneously because a page cannot be edited if the rule for the retirement scenario dictates that no pages are edited. This conflict may be a false alarm because R475 is a specific example that does not necessarily apply to the same run as SEO-04. Additionally, R154 is ambiguous; if it is read to mean that the specific state changes are the necessary and sufficient conditions for the case to pass, the conflict disappears.

- **A) Keep as-is:** Keep the requirements as written, accepting that R475 is a specific example that does not preclude other runs from editing pages, and that R154 defines the pass condition for SEO-04 based on the resulting state.
- **B) Change:** Clarify R154 to explicitly state that the case passes if and only if page p2 keeps its title and gains the description, and clarify R475 to specify that the 'no page is edited' condition applies only to the specific retirement request described, not to all runs.

*Proven:* Requirements R154, R475 cannot all be obeyed in this situation:
- TRUE: case_seo_04_ran (Whether catalog case SEO-04 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R154 and R475 demand cannot both be the case: A page cannot gain a description (be edited) if no page was edited in the run.
But R475 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But R154 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If catalog case SEO-04 runs, the case passes if and only if page p2 keeps its title and gains the description, implying that these specific state changes are the necessary and sufficient conditions for the pass status in this context.

## 38. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between SEO-08 and the no-edit scenario

The requirements state that when catalog case SEO-08 runs, page p4 gains a new title, which means the page is edited. However, another requirement states that when a specific retirement request runs on starting data where no page links to the target, no page is edited. These two outcomes cannot happen at the same time because a page cannot be edited if the rule says no page is edited. This finding may be a false alarm because the two requirements describe different specific scenarios that are not necessarily part of the same run.

- **A) Keep as-is:** Keeping the requirements as written means that if both specific scenarios were to occur in a single run, the system would face a contradiction where a page must be both edited and not edited.
- **B) Change:** Clarify that the 'no page is edited' rule in R475 applies only to the specific retirement request scenario and does not restrict other independent actions like the SEO-08 case, or ensure these cases are never run simultaneously.

*Proven:* Requirements R155, R475 cannot all be obeyed in this situation:
- TRUE: case_seo_08_ran (Whether catalog case SEO-08 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R155 and R475 demand cannot both be the case: A page cannot have its title changed (gained) if no page was edited.
But R475 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 39. Conflict (doubtful: the situation says more than the example does): Potential conflict in unpublishing rules

The requirements R192, R193, and R474 cannot all be obeyed simultaneously when a call to unpublish_page is made. However, this finding may be a false alarm because R193 and R474 describe specific, concrete catalog cases that do not necessarily trigger the general conditions of R192, or they can be satisfied without violating the other requirements in this specific context.

- **A) Keep as-is:** Keep the requirements as written, accepting that the general rule in R192 and the specific cases in R193 and R474 might have overlapping or conflicting implications in edge cases involving unpublish_page.
- **B) Change:** Clarify the scope of R192 to explicitly exclude the specific scenarios described in R193 and R474, or refine R193 and R474 to ensure they do not trigger the general failure-handling logic of R192 when unpublish_page is called.

*Proven:* Requirements R192, R193, R474 cannot all be obeyed in this situation:
- TRUE: unpublish_page_called (A call to unpublish_page was made)
But R193, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 40. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between WF2-01 and WF3-03 outcomes

The finding suggests that the specific outcomes required by R212 and R476 cannot both be satisfied if these three events occur in the same run. However, this conflict relies on an unstated assumption that if a page was republished, it was republished, which is a tautology and does not create a logical constraint. Since R212 and R476 describe independent catalog cases and a specific retirement scenario, they do not inherently preclude each other from being obeyed in a single run unless additional, unstated global constraints exist. Therefore, this finding may be a false alarm because the listed situation does not logically force a contradiction between the two requirements.

- **A) Keep as-is:** Keep the requirements as written, assuming that the catalog cases and the retirement request are independent operations that do not interfere with each other's specific success criteria.
- **B) Change:** Add a requirement that explicitly defines how the state changes from catalog case WF2-01 interact with the state changes from the refused retirement request in R476, or clarify that these cases are tested in isolation and do not share a single run context.

*Proven:* Requirements R212, R476 cannot all be obeyed in this situation:
- TRUE: case_wf2_01_ran (The run executed catalog case WF2-01)
- TRUE: case_wf3_03_ran (The run executed catalog case WF3-03)
- TRUE: retirement_request_refused_ran (The run executed the retirement request where the approver refused)
This depends on assumptions that are not stated in the requirements:
- F4: If a page was republished in the run, then a page was republished in the run.
But R212, R476 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 41. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between WF2-02 and WF3-03

The requirements for catalog case WF2-02 (R213) and the scenario where the approver refuses a retirement request (R476) cannot both be obeyed if these specific cases are run together. This finding relies on an unstated assumption that if a page was republished in the run, then a page was republished in the run. However, since R213 and R476 describe independent concrete cases, this situation describes more than the requirements strictly demand, so the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that running these specific catalog cases together in a single run is not a supported or tested scenario.
- **B) Change:** Clarify that catalog cases are executed in isolation and do not share state or execution context with other cases or scenarios within the same run.

*Proven:* Requirements R213, R476 cannot all be obeyed in this situation:
- TRUE: case_wf2_02_ran (The run executed catalog case WF2-02)
- TRUE: case_wf3_03_ran (The run executed catalog case WF3-03)
- TRUE: retirement_request_refused_ran (The run executed the retirement request where the approver refused)
This depends on assumptions that are not stated in the requirements:
- F4: If a page was republished in the run, then a page was republished in the run.
But R213, R476 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 42. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential Conflict Between Test Case and Direct Takedown

The requirements state that when catalog case WF2-02 runs, specific actions occur regarding republishing and error messages, and when carol requests to take down p8, the request is refused and nothing is audited. The finding suggests these two requirements cannot be obeyed simultaneously in a single run because they might demand contradictory auditing behaviors, but this relies on the assumption that an action cannot be both audited and not audited in the same run. However, the requirements describe two distinct scenarios: one for a specific test case (WF2-02) and one for a direct user request (carol's takedown of p8), which likely do not interact or conflict in practice.

- **A) Keep as-is:** Keep the requirements as written, assuming that catalog case WF2-02 and carol's direct takedown request for p8 are separate, non-overlapping scenarios that do not occur in the same run or do not interact in a way that causes a conflict.
- **B) Change:** Clarify in the requirements that catalog case WF2-02 and direct takedown requests like carol's are mutually exclusive scenarios that cannot be executed in the same run, or specify how auditing works when multiple actions occur in a single run.

*Proven:* Requirements R213, R479 cannot all be obeyed in this situation:
- TRUE: case_wf2_02_ran (The run executed catalog case WF2-02)
- TRUE: direct_takedown_p8_ran (The run executed the direct takedown request for p8 by carol)
This depends on assumptions that are not stated in the requirements:
- F14: What R213 and R479 demand cannot both be the case: An action cannot be audited and not audited in the same run.
But R213, R479 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R213 about The specific actions and outcome (republishing p7/p17, not republishing p16, and the error message content) for the test case WF2-02.; R479 about The specific action (refusal of the unpublish request) and state change (p8 stays published) for the request to unpublish page p8.. So the conflict may be a false alarm.

## 43. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between republishing and refusal

This finding suggests that the requirement for case WF4-02 (R227), which demands the page be republished, might conflict with the requirement for a refused retirement request (R476), which demands nothing be republished. However, this is likely a false alarm because the situation only states that WF4-02 was run; it does not state that the specific retirement request from R476 was executed or that an approver refused it. Since the conditions for R476 are not met in this situation, R476 does not apply, and there is no actual contradiction.

- **A) Keep as-is:** Keep the requirements as written, understanding that R476 only applies when its specific conditions (the retirement request running and being refused) are met, which is not the case in WF4-02.
- **B) Change:** No change is needed, as the requirements are not in conflict when their specific triggering conditions are correctly applied.

*Proven:* Requirements R227, R476 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf4_02_runs (The catalog case WF4-02 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F4: If no page was republished, the page was not republished.
- F19: Where R227 applies and is obeyed, a part of the condition of R476 holds: The pt-BR job being refused means its approval was refused.
But R476 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): Requirement A applies directly to the situation because 'catalog_case_wf4_02_runs' is TRUE. A demands that 'the page is still republished'. Requirement B applies if 'the first scenario's request runs and the approver refuses'. If we assume the situation implies the conditions for B are met (or that A's execution triggers the state described in B), B demands that 'nothing is republished'. 'The page is still republished' (from A) contradicts 'nothing is republished' (from B). However, we must check if B actually applies. The situation only states that WF4-02 runs. It does not state that 'the first scenario's request runs' or that 'the approver refuses'. Therefore, the condition for B is not confirmed by the facts given. Without confirmation that B's condition is met, we cannot say B imposes a demand in this specific situation. If B's condition is not met, B is silent, and A can be obeyed alone. Thus, there is no clash because one course of events (obeying A, with B not triggered) obeys both (A is obeyed, B is not violated because its condition wasn't met). The formulas may say more than the words. So the conflict may be a false alarm.

## 44. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between rollback and retirement rules

The requirements appear to conflict because R230 demands that the welcome page be republished when its specific catalog case runs, while R476 demands that nothing be republished when an approval is refused for a different request. This conflict relies on the assumption that the success of the WF5-01 case is defined by the page being republished. However, this may be a false alarm because R230 and R476 likely refer to different pages and different types of requests, meaning they do not necessarily apply to the same action at the same time.

- **A) Keep as-is:** Keeping the requirements as written means that if a single run somehow triggers both the WF5-01 case and a refused approval for the retirement request, the system would face contradictory instructions regarding republishing.
- **B) Change:** Clarify that R230 applies only to the specific rollback of page p22 and R476 applies only to the retirement of page p7, ensuring that the republishing rules for one do not override the refusal rules for the other.

*Proven:* Requirements R230, R476 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval for the action was refused in the run)
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F4: What R230 demands, in the terms of the other requirements: If catalog case WF5-01 is executed, then the run is considered successful, which is defined here as the page being republished.
But R230, R476 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R230 about republishing page p22; R476 about republishing (or not) content associated with the first scenario's request (specifically regarding p7). So the conflict may be a false alarm.

## 45. Conflict (doubtful: as they are written, the two requirements do not clash): Potential conflict between code location and runtime behavior

The finding suggests that R262 and R479 cannot both be obeyed in this situation. However, the analysis indicates this is likely a false alarm because R262 is a static requirement about where a function is defined in the code, while R479 is a dynamic requirement about how the system behaves at runtime. There is no logical reason why defining a function in a specific file would prevent the system from correctly refusing an unpublish request or skipping an audit. The two requirements operate on different levels (code structure vs. execution logic) and do not inherently contradict each other.

- **A) Keep as-is:** Keep the requirements as written, as they address different aspects of the system (code structure and runtime behavior) and do not actually conflict.
- **B) Change:** No change is needed, as the requirements are compatible and the finding is a false alarm.

*Proven:* Requirements R262, R479 cannot all be obeyed in this situation:
- live_inbound_links = 1 (The number of live pages that link to the page at the start of the run)
- page_status = published (The status of the page at the start of the run)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
- user_role = editor (The role of the user making the request)
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): For Requirement A to be obeyed, `audit_site` must be defined in `services/site.py`. This is a static code structure requirement. For Requirement B to be obeyed, the specific action (unpublishing p8 by carol) must be refused, nothing audited, and p8 remains published. The situation describes a runtime event where `unpublish_page` was called. The existence of the function definition `audit_site` in a file does not logically prevent the runtime behavior of refusing a request and not auditing. One can have `audit_site` defined in the code (satisfying A) and still have the system logic refuse the specific unpublish request and skip auditing (satisfying B). There is no course of events where having the function defined forces the system to audit or allows the unpublishing to succeed against the specific constraints of B. Conversely, B does not demand that `audit_site` be undefined. Thus, a state where `audit_site` is defined AND the unpublish request is refused/nothing is audited obeys both. The formulas may say more than the words. So the conflict may be a false alarm.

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
| R223 | fs-0214-legal-takedown | Only live, unprotected pages go down | A page that a live page links to stays up and is reported | **added** |
| R224 | fs-0214-legal-takedown | The search finds every page that uses the phrase | Every search returns exactly the pages that contain the query |  |
| R225 | fs-0214-legal-takedown | The search finds every page that uses the phrase | The search is in the repository service |  |
| R226 | fs-0215-localized-price-update | The new text is translated and republished after a new approval | The price is changed, translated three times and republished |  |
| R227 | fs-0215-localized-price-update | The new text is translated and republished after a new approval | An unsupported language fails alone |  |
| R228 | fs-0215-localized-price-update | Only supported languages are queued | Every queued job names supported locales only |  |
| R229 | fs-0215-localized-price-update | Only supported languages are queued | The supported locales are listed in the translation service |  |
| R230 | fs-0216-broken-release-rollback | The restored page goes out after its links checked clean and a new approval | A broken edit is rolled back, re-checked and republished |  |
| R231 | fs-0216-broken-release-rollback | The restored page goes out after its links checked clean and a new approval | Every rollback is followed by a link check of the page |  |
| R232 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | No page goes out after its latest link check failed |  |
| R233 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | The routing skill stops a plan at a failed check |  |
| R234 | fs-0216-broken-release-rollback | A failed link check keeps the page off the site | The rollback checks the restored body's links itself |  |
| R235 | fs-0217-privacy-request | The data is exported and the bylines removed | A consenting subject's data is exported and their name removed |  |
| R236 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Every export carries the requester's own token |  |
| R237 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Every export is for a subject who consented |  |
| R238 | fs-0217-privacy-request | An export is made by an admin with their own token, for a subject who consented | Consent is checked before the export |  |
| R239 | fs-0217-privacy-request | The routing skill keeps independent steps going | A failed step stops only what depends on it |  |
| R240 | fs-0218-brand-governance | A page is checked against all three rules | A compliant page passes |  |
| R241 | fs-0218-brand-governance | A page is checked against all three rules | A forbidden term is reported |  |
| R242 | fs-0218-brand-governance | A page is checked against all three rules | An offer without the disclaimer is reported |  |
| R243 | fs-0218-brand-governance | A page is checked against all three rules | An expired asset is reported |  |
| R244 | fs-0218-brand-governance | A page is checked against all three rules | Every check reports every forbidden term the page uses |  |
| R245 | fs-0218-brand-governance | A page is checked against all three rules | Every check reports every expired asset on the page |  |
| R246 | fs-0218-brand-governance | A page is checked against all three rules | A page passes only without violations |  |
| R247 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The forbidden terms are listed |  |
| R248 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The pages that use a term are found |  |
| R249 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | The check is in the brand service |  |
| R250 | fs-0218-brand-governance | The guidelines are data, and pages are found by a term | No forbidden term is written into the skills or adapters |  |
| R251 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | The three worst blog posts, in order |  |
| R252 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | One page's views |  |
| R253 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | The two best blog posts |  |
| R254 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | Every ranking is ordered by views |  |
| R255 | fs-0219-insights-and-site-health | A ranking is the live pages of the section, ordered by views | Every ranking lists only live pages of the section |  |
| R256 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | A health check of the blog lists every page with an issue |  |
| R257 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | Every image without alt text is reported |  |
| R258 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | Every missing description is reported |  |
| R259 | fs-0219-insights-and-site-health | The health check reports every issue of every live page | The slow-page limit is configured |  |
| R260 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | The alt text of an image is set |  |
| R261 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | A viewer cannot change an alt text |  |
| R262 | fs-0219-insights-and-site-health | An alt text is set by someone allowed to edit | Ranking and health check are in the site service |  |
| R474 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | Two pages link to the retired page; it goes down after the live one is republished | **added** |
| R475 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | A page nobody links to is taken down directly | **added** |
| R476 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | A refused approval leaves the retired page live | **added** |
| R477 | fs-0302-page-retirement | A page that a live page links to is not taken down | The rule holds for every count of inbound links | **added** |
| R478 | fs-0302-page-retirement | A page that a live page links to is not taken down | No takedown leaves a live page with a link to the page taken down | **added** |
| R479 | fs-0302-page-retirement | A page that a live page links to is not taken down | A direct takedown of a linked page is refused | **added** |
| R480 | fs-0302-page-retirement | A page that a live page links to is not taken down | A takedown of a page nobody links to still works | **added** |
| R481 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The rule is in the workflow service | **added** |
| R482 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The link lookup is in the repository service | **added** |
| R483 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | Adapters and the harness do not compute inbound links | **added** |
| R484 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The routing skill states the order of a retirement | **added** |
