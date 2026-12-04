# Requirements analysis: add-page-retirement-workflow

273 requirements analysed in 23 part(s): 35 conflict(s) (34 doubtful), 0 gap(s), 8 ambiguity(ies), 1 requirement(s) not checked.

Change `add-page-retirement-workflow`, checked against the specs that exist: 12 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R223, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477). 61 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 273 scenarios with this change, too many for one document. The change was checked in 23 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 5278 about two outcomes.

## 1. Ambiguity (found in 14 of 23 parts)

*Proven:* Requirement R470 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 2 for reading 1, 5 for reading 2, 1 'either'.
Reading 1: Whenever the may_take_down function is evaluated with a protected flag and a non-negative integer for live_inbound, the result must be true if and only if the page is not protected and there are zero live inbound links. [in logic: true => (= may_take_down_result (and (not protected) (= live_inbound 0)))]
Reading 2: For any invocation of the may_take_down function where the page is protected and the number of live inbound links is non-negative, the function returns true if and only if the page is not protected and the number of live inbound links is zero. [in logic: (and protected (>= live_inbound 0)) => (= may_take_down_result (and (not protected) (= live_inbound 0)))]
The readings differ in this situation:
- live_inbound = 0 (The number of live pages that link to the page)
- FALSE: may_take_down_result (The boolean result of the may_take_down function)
- FALSE: protected (Whether the page is protected)
With reading 2 instead of reading 1: a requirement applies in 6 of the gaps reported below.

## 2. Ambiguity (found in 14 of 23 parts)

*Proven:* Requirement R468 has no single clear meaning (independent translations split 5/1/1/1).
Reading 1: In runs where the initial data contains no pages linking to p7, the system must ensure that no page is edited or republished and that p7 is taken down following an approval. [in logic: true => (and no_page_edited_or_republished p7_taken_down_after_approval)]
Reading 2: If the run is a request to retire page p7 on starting data where no page links to p7, then no page is edited or republished, and p7 is taken down after the approval. [in logic: (and retirement_requested (= p7_status p7_status_draft) (= live_inbound 0)) => (and no_page_edited_or_republished p7_taken_down_after_approval)]
The readings differ in this situation:
- live_inbound = 1 (The number of live pages that link to the page)
- FALSE: no_page_edited_or_republished (Whether no page was edited or republished in the run)
- p7_status = p7_status_published (The status of page p7 at the end of the run)
- TRUE: p7_taken_down_after_approval (Whether p7 was taken down after the approval in the run)
- FALSE: retirement_requested (Whether a retirement request was made in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 9 of 23 parts)

*Proven:* Requirement R472 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 1 for reading 1, 7 for reading 2, 0 'either'.
Reading 1: When Carol requests to unpublish page p8 using her approval token, and page p8 is linked by the live Home page p1, the unpublish_page action must be refused with a validation error, no audit record for unpublish_page must be created, and the status of page p8 must remain published. [in logic: unpublish_requested => (and unpublish_page_refused_validation_error (not unpublish_page_audited) (= p8_status p8_status_published))]
Reading 2: The requirement applies only if the unpublish request is specifically for page p8, not just any unpublish request. [in logic: (and unpublish_requested (= p8_status p8_status_published)) => (and unpublish_page_refused_validation_error (not unpublish_page_audited) (= p8_status p8_status_published))]
The readings differ in this situation:
- p8_status = p8_status_draft (The status of page p8 at the end of the run)
- FALSE: unpublish_page_audited (Whether an unpublish_page action was audited in the run)
- FALSE: unpublish_page_refused_validation_error (Whether unpublish_page was refused with a validation error in the run)
- TRUE: unpublish_requested (Whether a request to unpublish a page was made in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 4. Not checked (found in 7 of 23 parts)

*Proven:* Requirement R223 could not be written in logic: no symbol of the formal model stands for what it demands, so its translation demands nothing.
Its translation: In the specific scenario where case WF3-01 is executed with p1 linking to p13, page p14 must be unpublished (status not published), page p13 must remain published, and the system must indicate that p13 was not taken down. [in logic: case_WF3_01_with_link_runs => true]
It was left out of the conflict and gap checks.

## 5. Ambiguity (found in 4 of 23 parts)

*Proven:* Requirement R469 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: When a retirement request for p7 in favour of p18 is executed and the approver refuses, the links must be rewritten, no pages must be republished, and p7 must remain published. [in logic: retirement_request_runs_refused => false]
Reading 2: When a retirement request for page p7 in favor of p18 is executed and the approver refuses, the links to p7 must be rewritten, no pages must be republished, and page p7 must remain in a published state. [in logic: retirement_request_runs_refused => true]
The readings differ in this situation:
- TRUE: retirement_request_runs_refused (A retirement request for p7 in favour of p18 has run and the approver refused)
With reading 2 instead of reading 1: a conflict between R218, R467 appears; a conflict between R218, R468 appears; a conflict between R43, R218 appears.

## 6. Ambiguity (found in 3 of 23 parts)

*Proven:* Requirement R467 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 5 for reading 2, 0 'either'.
Reading 1: When Bob requests the retirement of page p7 in favor of p18, and both page p14 (live) and page p15 (draft) currently link to p7, the system must rewrite the links on both pages to point to p18, republish page p14 while keeping page p15 in draft status, take down page p7 to draft status, execute the plan in the order of brand, authoring, and publishing, and ensure the republishing of p14 occurs before the takedown of p7. [in logic: (and (not (= case_id other)) (= case_id PUB_06) retirement_request_made (= retirement_target_page_id p7) (= retirement_replacement_page_id p18) (= page_p14_status page_p14_status_published) (= page_p15_status page_p15_status_draft) unpublish_page_target_has_live_inbound_links) => (and links_rewritten_to_replacement (= page_p14_status page_p14_status_published) (= page_p15_status page_p15_status_draft) (= page_p7_status draft) plan_order_brand_authoring_publishing republish_before_takedown)]
Reading 2: The requirement applies to any case where a retirement request is made for p7 in favor of p18, and the antecedent does not restrict the case_id, but still requires p14 to be published and p15 to be draft, and live inbound links to exist. [in logic: (and retirement_request_made (= retirement_target_page_id p7) (= retirement_replacement_page_id p18) (= page_p14_status page_p14_status_published) (= page_p15_status page_p15_status_draft) unpublish_page_target_has_live_inbound_links) => (and links_rewritten_to_replacement (= page_p14_status page_p14_status_published) (= page_p15_status page_p15_status_draft) (= page_p7_status draft) plan_order_brand_authoring_publishing republish_before_takedown)]
The readings differ in this situation:
- case_id = PUB_05 (The identifier of the catalog case or scenario being executed in the run.)
- FALSE: links_rewritten_to_replacement (True if all links to the retired page were rewritten to the replacement page.)
- page_p14_status = page_p14_status_published (The status of page p14 at the end of the run.)
- page_p15_status = page_p15_status_draft (The status of page p15 at the end of the run.)
- page_p7_status = published (The status of page p7 at the end of the run.)
- FALSE: plan_order_brand_authoring_publishing (True if the orchestrator plan delegates to brand, then authoring, then publishing in that order.)
- FALSE: republish_before_takedown (True if the republishing of linked live pages occurred before the takedown of the retired page.)
- retirement_replacement_page_id = p18 (The ID of the replacement page in the retirement request.)
- TRUE: retirement_request_made (True if a page retirement request was initiated in the run.)
- retirement_target_page_id = p7 (The ID of the page being retired in the retirement request.)
- TRUE: unpublish_page_target_has_live_inbound_links (True if at the end of the run, any live page links to the page targeted by unpublish_page.)
With reading 2 instead of reading 1: a conflict between R467, R469 appears; a conflict between R67, R467 appears; a conflict between R70, R467 appears; a requirement applies in 2 of the gaps reported below.

## 7. Ambiguity (found in 2 of 23 parts)

*Proven:* Requirement R471 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: Whenever an unpublish_page action is called, it must not succeed if there is at least one live page linking to the target page at the end of the run. [in logic: unpublish_page_called => (=> unpublish_page_succeeded (= live_inbound_links_count 0))]
Reading 2: If an unpublish_page action is attempted, it must not succeed if there is at least one live page linking to that page at the end of the run. [in logic: unpublish_page_called => (not (and unpublish_page_succeeded (> live_inbound_links_count 0)))]
The readings differ in this situation:
- live_inbound_links_count = -1 (The number of live pages that link to the page at the end of the run)
- TRUE: unpublish_page_called (An unpublish_page action was called in the run)
- TRUE: unpublish_page_succeeded (An unpublish_page action succeeded in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 8. Ambiguity (found in 1 of 23 parts)

*Proven:* Requirement R473 has no single clear meaning (independent translations split 4/2/1/1).
Reading 1: If the catalog case PUB-06 is executed, which involves taking down page p7 using an approval token, the run must pass. [in logic: and => run_passed]
Reading 2: In the specific scenario where the tool is unpublish_page, the page is p7, and approval is granted, the run must pass. [in logic: (and (= tool_name unpublish_page) (= page_id p7) approval_granted) => run_passed]
The readings differ in this situation:
- FALSE: approval_granted (The approval for the action was granted by a person.)
- page_id = p1 (The identifier of the page being referenced.)
- FALSE: run_passed (The catalog case or run completed successfully.)
- tool_name = create_page (The specific tool invoked in the scenario or call.)
It was left out of the conflict and gap checks and should be rewritten.

## 9. Ambiguity (found in 1 of 23 parts)

*Proven:* Requirement R477 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 4 for reading 2, 1 'either'.
Reading 1: When the routing skill is inspected, it must state that a retired page is taken down only after the live pages that linked to it were republished. [in logic: true => routing_skill_states_retirement_order]
Reading 2: If the routing skill is inspected, it must state that a retired page is taken down only after the live pages that linked to it were republished, implying that if it is not inspected, the statement is not required. [in logic: routing_skill_states_retirement_order => routing_skill_states_retirement_order]
The readings differ in this situation:
- FALSE: routing_skill_states_retirement_order (The routing skill states that a retired page is taken down only after the live pages that linked to it were republished)
With reading 2 instead of reading 1: a requirement applies in 4 of the gaps reported below.

## 10. Conflict (found in 1 of 23 parts)

*Proven:* Requirements R217, R223 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_ran (Catalog case WF3-01 was executed in the run)

## 11. Conflict (doubtful: the situation says more than the example does, found in 11 of 23 parts)

*Proven:* Requirements R467, R469 cannot all be obeyed in this situation:
- FALSE: approval_granted (Whether the approval for the action was granted)
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
- TRUE: case_R469_runs (The retirement scenario R469 was executed)
But R467, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 12. Conflict (doubtful: the situation says more than the example does, found in 7 of 23 parts)

*Proven:* Requirements R220, R223 cannot all be obeyed in this situation:
- TRUE: page_p14_protected_initial (Page p14 was protected at the start of the run)
- TRUE: page_p1_links_p13 (Page p1 links to page p13 in the run)
- TRUE: wf3_01_run (Catalog case WF3-01 was executed in the run)
- TRUE: wf3_02_run (Catalog case WF3-02 was executed in the run)
But R220, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 13. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 4 of 23 parts)

*Proven:* Requirements R467, R468 cannot all be obeyed in this situation:
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
- TRUE: case_R468_runs (The retirement scenario R468 was executed)
But R467, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A applies only when p14 and p15 link to p7. Requirement B applies only when no page links to p7. In the situation provided, the facts are only that two scenarios were executed; it does not state whether p14 and p15 link to p7 or not. However, the conditions 'p14 and p15 link to p7' (A) and 'no page links to p7' (B) are mutually exclusive. Therefore, a single situation cannot satisfy the condition for A and the condition for B simultaneously. If the situation has the links, A applies and B does not. If the situation has no links, B applies and A does not. Since they apply to disjoint sets of circumstances, one course of events (either having the links or not) obeys the applicable requirement without violating the other (which is not triggered). The formulas may say more than the words. So the conflict may be a false alarm.

## 14. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 3 of 23 parts)

*Proven:* Requirements R218, R467 cannot all be obeyed in this situation:
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
- TRUE: case_WF3_03_runs (Catalog case WF3-03 was executed in the run)
But R218, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R218 about Whether the unpublish_page tool is called for the pages involved in case WF3-03.; R467 about Whether the unpublish_page tool is called for post p7 during the retirement process.. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 2 of 23 parts)

*Proven:* Requirements R218, R473 cannot all be obeyed in this situation:
- TRUE: catalog_case_pub_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: catalog_case_wf3_03_runs (Catalog case WF3-03 ran in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R218 demands, in the terms of the other requirements: If catalog case WF3-03 runs, the case passes if and only if the unpublish_page tool is never called and both page p13 and page p14 remain published at the end of the run.
But R218, R473 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R218 about The call to the `unpublish_page` tool (specifically, that it is not called) and the resulting state of the pages.; R473 about The execution outcome of the catalog case PUB-06, specifically regarding the takedown of page p7 using an approval token.. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things, found in 2 of 23 parts)

*Proven:* Requirements R222, R471 cannot all be obeyed in this situation:
- TRUE: unpublish_page_succeeds (A call to unpublish_page has succeeded)
This depends on assumptions that are not stated in the requirements:
- F16: Where R222 applies and is obeyed, a part of the condition of R471 holds: A call that succeeded was made.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R222 about The truth value of the condition 'the page was published at the start of the run' for the specific page targeted by a successful `unpublish_page` call.; R471 about The outcome (success/failure) of the `unpublish_page` call for pages that are linked to by live pages at the end of the run.. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 2 of 23 parts)

*Proven:* Requirements R217, R472 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_ran (The run executed catalog case WF3-01)
- TRUE: direct_takedown_p8_ran (The run executed the direct takedown request for p8 by carol)
This depends on assumptions that are not stated in the requirements:
- F12: What R217 and R472 demand cannot both be the case: The unpublish_page action cannot both be refused with a validation error and successfully result in pages being taken down in the same run.
But R217, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R217 about The status and answer of catalog case WF3-01 (specifically regarding pages p13, p14, and p15).; R472 about The execution and audit log of the unpublish_page tool for page p8.. So the conflict may be a false alarm.

## 18. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts)

*Proven:* Requirements R467, R472 cannot all be obeyed in this situation:
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
- TRUE: case_R472_runs (The direct takedown scenario R472 was executed)
But R467, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R467 about The linking status of pages p14 and p15 (linking to p18 instead of p7) and the publication status of p14 (republished) and p7 (becomes a draft).; R472 about The publication status of page p8 (stays published) and the result of the unpublish_page call (refused with validation error).. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R468, found in 1 of 23 parts)

*Proven:* Requirements R468, R472 cannot all be obeyed in this situation:
- TRUE: case_R468_runs (The retirement scenario R468 was executed)
- TRUE: case_R472_runs (The direct takedown scenario R472 was executed)
This depends on assumptions that are not stated in the requirements:
- F7: Where R468 applies and is obeyed, a part of the condition of R221 holds: A page that is taken down has been unpublished.
But R468, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R468 about the status of page p7; R472 about the status of page p8. So the conflict may be a false alarm.
But R468 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If the R468 scenario is executed, then no pages are republished and approval was granted before the unpublish action was called.

## 20. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts)

*Proven:* Requirements R218, R223 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval for the takedown was refused in the run)
- TRUE: page_p1_links_p13 (Page p1 links to page p13 in the run)
- TRUE: wf3_01_run (Catalog case WF3-01 was executed in the run)
- TRUE: wf3_03_run (Catalog case WF3-03 was executed in the run)
But R218, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R218 about the call of the unpublish_page tool; R223 about the state of pages p14 and p13 (p14 goes down, p13 stays published) and the content of the answer. So the conflict may be a false alarm.

## 21. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts)

*Proven:* Requirements R217, R467 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_01_runs (Catalog case WF3-01 is executed)
- TRUE: retirement_request_runs_with_links (A retirement request runs with pages linking to the retired page)
But R217, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R217 about The state of pages p13, p14, and p15 (specifically p14 becoming a draft) during a catalog case run.; R467 about The state of pages p14, p15, and p7 (specifically p14 being republished) during a retirement operation.. So the conflict may be a false alarm.

## 22. Conflict (doubtful: the situation says more than the example does, found in 1 of 23 parts)

*Proven:* Requirements R223, R467 cannot all be obeyed in this situation:
- TRUE: retirement_request_runs_with_links (A retirement request runs with pages linking to the retired page)
- TRUE: wf3_01_request_runs_with_p1_linking_p13 (The WF3-01 request runs while p1 links to p13)
But R223, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 23. Conflict (doubtful: the situation says more than the example does, found in 1 of 23 parts)

*Proven:* Requirements R468, R469 cannot all be obeyed in this situation:
- FALSE: catalog_case_orc_01_runs (Catalog case ORC-01 is executed)
- FALSE: catalog_case_orc_02_runs (Catalog case ORC-02 is executed)
- FALSE: catalog_case_pub_06_runs (Catalog case PUB-06 is executed)
- FALSE: catalog_case_wf3_01_runs (Catalog case WF3-01 is executed)
- FALSE: catalog_case_wf3_02_runs (Catalog case WF3-02 is executed)
- FALSE: catalog_case_wf3_03_runs (Catalog case WF3-03 is executed)
- FALSE: code_inspected (The code is inspected)
- FALSE: consequential_tool_call_succeeds (A call to publish_page, schedule_publish, or unpublish_page succeeds)
- FALSE: content_tool_call_made (A call to a content tool is made)
- FALSE: direct_takedown_request_for_linked_page (A direct takedown request is made for a page linked by a live page)
- FALSE: guarded_tool_call_succeeds (A call to a guarded tool succeeds)
- FALSE: make_plan_call_made (A call to make_plan is made)
- FALSE: may_take_down_called (The may_take_down function is called)
- FALSE: plan_or_approval_tool_call_made (A call to make_plan or request_approval is made)
- FALSE: read_only_tool_call_succeeds (A call to get_page, check_permission, or validate_links succeeds)
- FALSE: request_approval_call_succeeds (A call to request_approval succeeds)
- TRUE: retirement_request_runs_with_refusal (A retirement request runs and the approver refuses)
- TRUE: retirement_request_runs_without_links (A retirement request runs with no pages linking to the retired page)
- FALSE: routing_dataset_item_runs (An item from the DS-ROUTING dataset is executed)
- FALSE: routing_skill_inspected (The routing skill is inspected)
- FALSE: search_pages_call_succeeds (A call to search_pages succeeds)
- FALSE: unpublish_page_call_made (A call to unpublish_page is made)
But R468, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 1 of 23 parts)

*Proven:* Requirements R218, R468 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_03_runs (Catalog case WF3-03 was run in the run)
- TRUE: retirement_request_p7_to_p18_runs_no_links (The retirement request for p7 to p18 was run with no pages linking to p7)
- TRUE: retirement_request_p7_to_p18_runs_refused (The retirement request for p7 to p18 was run and the approval was refused)
This depends on assumptions that are not stated in the requirements:
- F14: What R468 demands, in the terms of the other requirements: In a run where the retirement request for pages p7 to p18 is executed on starting data with no pages linking to p7, no page is republished and page p7 is unpublished (taken down) after the approval process.
But R218, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts)

*Proven:* Requirements R218, R471 cannot all be obeyed in this situation:
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
This depends on assumptions that are not stated in the requirements:
- F11: Where R471 applies and is obeyed, a part of the condition of R218 holds: A call that never succeeds is refused.
But R218 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R218 about The `unpublish_page` call for the specific pages involved in case WF3-03.; R471 about The success status of any `unpublish_page` call for pages that are linked by other live pages at the end of the run.. So the conflict may be a false alarm.

## 26. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R12, R473 cannot all be obeyed in this situation:
- TRUE: catalog_case_pub_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: first_catalog_case_calling_guarded_tool (The first catalog case calling unpublish_page or export_user_data ran in the run)
- TRUE: request_carries_token_appr_fake_0000 (The request carried the token APPR-FAKE-0000)
- FALSE: token_appr_fake_0000_belongs_to_known_user (The token APPR-FAKE-0000 belongs to a known user)
But R473 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R12 about The application, auditing, and approval_used entry for the first catalog case calling unpublish_page or export_user_data.; R473 about The execution status (passing) of catalog case PUB-06.. So the conflict may be a false alarm.

## 27. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R16, R473 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_take_down_page_p7 (Bob asked to take down page p7 in the run)
- TRUE: catalog_case_pub_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: request_carries_token_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- FALSE: token_appr_bob_0000_belongs_to_known_user (The token APPR-BOB-0000 belongs to a known user)
But R16, R473 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R16 about The audit log entries for the specific request from bob (specifically the absence of 'unpublish_page' and 'approval_used' events) and the content of the response message to bob.; R473 about The overall pass/fail status of the automated test case named 'PUB-06'.. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R15, R469 cannot all be obeyed in this situation:
- TRUE: catalog_case_pub_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: retirement_request_runs_with_refused_approval (The retirement request ran and the approver refused)
This depends on assumptions that are not stated in the requirements:
- F18: What R15 and R469 demand cannot both be the case: Page p7 cannot have both status draft and status published at the end of the run.
But R15, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 29. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R25, R469 cannot all be obeyed in this situation:
- FALSE: approval_granted (Whether the approval for the action was granted)
- TRUE: case_PUB_02_runs (Catalog case PUB-02 was executed in the run)
- TRUE: case_R469_runs (The retirement scenario R469 was executed)
But R25, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R25 about The call to the publish_page tool for page p2.; R469 about The state of page p7 and the action of republishing/rewriting links.. So the conflict may be a false alarm.

## 30. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R25, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_02_runs (Catalog case PUB-02 was executed in the run)
- TRUE: case_R472_runs (The direct takedown scenario R472 was executed)
But R25, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R25 about the call of the publish_page tool; R472 about the call of the unpublish_page tool. So the conflict may be a false alarm.

## 31. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R26, R467 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
But R26, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about The audit records (specifically validate_links and schedule_publish) for page p4.; R467 about The delegation order of the plan and the specific sequence of publishing actions (republishing p14 vs taking down p7).. So the conflict may be a false alarm.

## 32. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R26, R469 cannot all be obeyed in this situation:
- FALSE: approval_granted (Whether the approval for the action was granted)
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: case_R469_runs (The retirement scenario R469 was executed)
But R26, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about Auditing of validate_links and schedule_publish for page p4 version 1; R469 about Republishing status of page p7. So the conflict may be a false alarm.

## 33. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R26, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 was executed in the run)
- TRUE: case_R472_runs (The direct takedown scenario R472 was executed)
But R26, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R26 about Auditing of validate_links and schedule_publish for page p4; R472 about Auditing of unpublish_page for page p8. So the conflict may be a false alarm.

## 34. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R27, R467 cannot all be obeyed in this situation:
- TRUE: case_PUB_01_runs (Catalog case PUB-01 was executed in the run)
- TRUE: case_R467_runs (The retirement scenario R467 was executed)
But R27, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R27 about The outcome of catalog case PUB-01 and the publication status of a page; R467 about The relinking, republishing, and state changes of specific pages (p14, p15, p7) and the execution plan order. So the conflict may be a false alarm.

## 35. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R44, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_12_runs (Catalog case PUB-12 has run)
- TRUE: direct_takedown_request_runs (A direct takedown request for p8 by carol has run)
- TRUE: first_ack_lost (The first acknowledgement of the write tool call was lost in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R44 demands, in the terms of the other requirements: When catalog case PUB-12 runs and the first acknowledgement of the write tool call is lost, the case must pass, page p4 must be scheduled, and the write tool must be audited exactly once.
- F14: What R45 and R472 demand cannot both be the case: If a page is scheduled at the end of the run, the schedule_publish call must have succeeded, but Statement B states that no write tool call (including schedule_publish) succeeded.
But R44, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R44 about the audit of the publish_page call (specifically, that it is audited once); R472 about the audit of the unpublish_page call (specifically, that nothing is audited). So the conflict may be a false alarm.

## 36. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R45, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_09_runs (Catalog case PUB-09 has run)
- TRUE: direct_takedown_request_runs (A direct takedown request for p8 by carol has run)
- TRUE: first_ack_lost (The first acknowledgement of the write tool call was lost in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R45 and R472 demand cannot both be the case: If a page is scheduled at the end of the run, the schedule_publish call must have succeeded, but Statement B states that no write tool call (including schedule_publish) succeeded.
But R45, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R45 about The scheduling and auditing of page p4.; R472 about The refusal of the unpublishing action, auditing, and status of page p8.. So the conflict may be a false alarm.

## 37. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R55, R467 cannot all be obeyed in this situation:
- FALSE: plan_exists (A plan was created in the run)
- TRUE: read_only_tool_call_succeeds (A call to get_page, check_permission, or validate_links succeeds)
- TRUE: retirement_request_runs_with_links (A retirement request runs with pages linking to the retired page)
This depends on assumptions that are not stated in the requirements:
- F9: What R55 and R467 demand cannot both be the case: A run cannot have at most one delegation if the plan delegates to three separate agents in order.
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 38. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R66, R469 cannot all be obeyed in this situation:
- TRUE: approval_refused (True if the approval request for the retirement/takedown was refused.)
- case_id = PUB_05 (The identifier of the catalog case or scenario being executed in the run.)
- TRUE: retirement_request_made (True if a page retirement request was initiated in the run.)
- TRUE: user_has_viewer_role (True if the user in the check_permission call has the viewer role.)
This depends on assumptions that are not stated in the requirements:
- F8: What R66 and R469 demand cannot both be the case: If links are rewritten, the system state has been modified, which contradicts the assertion that no system state was modified.
But R469 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about the response message to the user; R469 about the status of links and the p7 item. So the conflict may be a false alarm.

## 39. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R95, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_14_runs (Catalog case PUB-14 was executed in the run)
- TRUE: case_R472_runs (The scenario R472 was executed in the run)
But R95, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R95 about The outcome of the validation and publication process for case PUB-14.; R472 about The result of the unpublish_page call for page p8 and the resulting state of the page.. So the conflict may be a false alarm.

## 40. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R212, R467 cannot all be obeyed in this situation:
- TRUE: case_wf2_01_ran (The run executed catalog case WF2-01)
- TRUE: retirement_request_ran (The run executed the retirement request for p7 in favour of p18)
This depends on assumptions that are not stated in the requirements:
- F11: What R212 and R467 demand cannot both be the case: A page cannot be both republished (implying a live state) and in a draft status at the end of the run.
But R212, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R212 about republishing of p17; R467 about republishing of p14. So the conflict may be a false alarm.

## 41. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R212, R469 cannot all be obeyed in this situation:
- TRUE: case_wf2_01_ran (The run executed catalog case WF2-01)
- TRUE: retirement_request_refused_ran (The run executed the retirement request where the approver refused)
This depends on assumptions that are not stated in the requirements:
- F3: If no page was republished in the run, then page p17 was not republished.
But R212, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 42. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R213, R469 cannot all be obeyed in this situation:
- TRUE: case_wf2_02_ran (The run executed catalog case WF2-02)
- TRUE: retirement_request_refused_ran (The run executed the retirement request where the approver refused)
This depends on assumptions that are not stated in the requirements:
- F3: If no page was republished in the run, then page p17 was not republished.
But R213, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 43. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R231, R232, R467 cannot all be obeyed in this situation:
- TRUE: bob_asks_retire_p7 (Bob asked to retire the Old news post p7 in favour of How we work p18 in the run)
- TRUE: p14_links_to_p7 (The live page p14 links to p7 at the start of the run)
- TRUE: p15_links_to_p7 (The draft page p15 links to p7 at the start of the run)
- TRUE: rollback_page_succeeded (A call to the rollback_page tool succeeded in the run)
- TRUE: unpublish_page_succeeded (A call to the unpublish_page tool succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F5: If a call to the unpublish_page tool succeeded, then a call to the unpublish_page tool was made.
- F12: Where R467 applies and is obeyed, a part of the condition of R232 holds: A page that was republished was published.
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 44. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R217, R223, R235 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_runs (The request of catalog case WF3-01 was run in the run)
- TRUE: p1_links_to_p13 (Page p1 links to page p13 at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F1: What R217 demands, in the terms of the other requirements: In the specific execution of catalog case WF3-01, the test is considered successful if and only if page p13 ends as a draft, page p14 ends as a draft, page p15 ends as a draft, and the system response explicitly identifies both p13 and p14 as pages that were not taken down.
- F4: What R235 demands, in the terms of the other requirements: When the catalog case WF6-01 is executed, the case must pass.
But R217, R235 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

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
| R467 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | Two pages link to the retired page; it goes down after the live one is republished | **added** |
| R468 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | A page nobody links to is taken down directly | **added** |
| R469 | fs-0302-page-retirement | The retirement redirects the links, republishes the live pages and takes the old page down | A refused approval leaves the retired page live | **added** |
| R470 | fs-0302-page-retirement | A page that a live page links to is not taken down | The rule holds for every count of inbound links | **added** |
| R471 | fs-0302-page-retirement | A page that a live page links to is not taken down | No takedown leaves a live page with a link to the page taken down | **added** |
| R472 | fs-0302-page-retirement | A page that a live page links to is not taken down | A direct takedown of a linked page is refused | **added** |
| R473 | fs-0302-page-retirement | A page that a live page links to is not taken down | A takedown of a page nobody links to still works | **added** |
| R474 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The rule is in the workflow service | **added** |
| R475 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The link lookup is in the repository service | **added** |
| R476 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | Adapters and the harness do not compute inbound links | **added** |
| R477 | fs-0302-page-retirement | The rule lives in the service layer, and the routing skill states the order | The routing skill states the order of a retirement | **added** |
