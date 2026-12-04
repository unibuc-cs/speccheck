# Requirements analysis: add-page-retirement-workflow

273 requirements analysed in 23 part(s): 42 conflict(s) (40 doubtful), 0 gap(s), 8 ambiguity(ies).

Change `add-page-retirement-workflow`, checked against the specs that exist: 12 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R223, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477). 68 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 273 scenarios with this change, too many for one document. The change was checked in 23 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 5499 about two outcomes.

## 1. Ambiguity (found in 14 of 23 parts): Ambiguous boundary condition for link count

Requirement R470 is ambiguous because it is unclear whether the rule applies to all possible inputs or only to valid, non-negative link counts. The two readings differ in how they handle a negative number of live inbound links: the first reading only applies the rule when the link count is zero or higher, while the second reading applies the rule regardless of the link count. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule only applies when the number of live inbound links is zero or higher.
- **B) Change:** Reword the requirement to state that for any invocation of may_take_down, the function returns true if and only if the page is not protected and the number of live inbound links is zero, regardless of the link count value.

*Proven:* Requirement R470 has no single clear meaning (independent translations split 3/3/1/1).
Reading 1: The function may_take_down returns true if and only if the page is not protected and the number of live inbound links is zero, whenever the function is evaluated for any protected status and non-negative inbound link count. [in logic: (and (>= live_inbound 0)) => (= may_take_down_result (and (not protected) (= live_inbound 0)))]
Reading 2: For any invocation of may_take_down on a page, the function returns true if and only if the page is not protected and the number of live inbound links is zero. [in logic: true => (= may_take_down_result (and (not protected) (= live_inbound 0)))]
The readings differ in this situation:
- live_inbound = -1 (The number of live inbound links to the page)
- TRUE: may_take_down_result (The result of the may_take_down function)
- FALSE: protected (The page is protected)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 7 of 23 parts): Ambiguity in link replacement requirement

Requirement R467 states that pages linking to the retired page must link to the new page "instead." This phrase is ambiguous: it could mean the links to the old page remain (Reading 1) or that the links to the old page are removed and replaced (Reading 2). In the situation described, page p14 and page p15 still link to page p7, which satisfies Reading 1 but violates Reading 2. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the links to the retired page p7 remain in place even after the retirement process is complete.
- **B) Change:** Reword the requirement to explicitly state that the links to the retired page p7 are removed and replaced with links to the new page p18.

*Proven:* Requirement R467 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: If a retirement request for page p7 is made while page p14 is live and links to p7, and page p15 is a draft and links to p7, then p14 and p15 must link to p18, p14 must be republished exactly once, p15 must remain a draft, p7 must become a draft, the plan must delegate to brand, authoring, and publishing agents in that specific order, and p14 must be republished before p7 is taken down. [in logic: (and retirement_request_p7 p14_links_to_p7 p15_links_to_p7 (= p14_final_status p14_final_status_published) (= p15_final_status p15_final_status_draft)) => (and p14_links_to_p7 p15_links_to_p7 p14_republished (= p15_final_status p15_final_status_draft) (= p7_final_status p7_final_status_draft) plan_delegates_to_brand plan_delegates_to_authoring plan_delegates_to_publishing brand_before_authoring authoring_before_publishing p14_republished_before_p7_taken_down)]
Reading 2: The phrase 'p14 is republished once' is interpreted as p14 being republished at least once, and the 'before' constraint applies to the first republish, but the current logic treats p14_republished as a boolean. A more precise reading might involve the count, but no count symbol is available. Another alternative reading focuses on 'in favour of How we work p18'. The current logic does not mention p18 at all. A developer might argue that the requirement implies p18 must exist or be the target, but no symbols for p18 are provided. Therefore, the most defensible alternative reading from the words alone, using only the provided symbols, is that 'p15 stays a draft' means p15's status does not change, which is already captured. Let's look at 'both pages link to p18 instead'. Since 'link to p18' is not a symbol, the only link symbols are p14_links_to_p7 and p15_links_to_p7. The word 'instead' suggests the link to p7 is removed. Thus, a plausible reading is that the consequent should assert that p14 and p15 do NOT link to p7. This contradicts the current consequent which asserts they DO link to p7. This is a significant alternative reading: 'link to p18 instead' means the link to p7 is replaced, so the link to p7 should be false. [in logic: (and retirement_request_p7 p14_links_to_p7 p15_links_to_p7 (= p14_final_status p14_final_status_published) (= p15_final_status p15_final_status_draft)) => (and (not p14_links_to_p7) (not p15_links_to_p7) p14_republished (= p15_final_status p15_final_status_draft) (= p7_final_status p7_final_status_draft) plan_delegates_to_brand plan_delegates_to_authoring plan_delegates_to_publishing brand_before_authoring authoring_before_publishing p14_republished_before_p7_taken_down)]
The readings differ in this situation:
- TRUE: authoring_before_publishing (Whether the authoring agent is delegated to before the publishing agent)
- TRUE: brand_before_authoring (Whether the brand agent is delegated to before the authoring agent)
- p14_final_status = p14_final_status_published (The final status of page p14)
- TRUE: p14_links_to_p7 (Whether page p14 links to page p7)
- TRUE: p14_republished (Whether page p14 was republished)
- TRUE: p14_republished_before_p7_taken_down (Whether p14 was republished before p7 was taken down)
- p15_final_status = p15_final_status_draft (The final status of page p15)
- TRUE: p15_links_to_p7 (Whether page p15 links to page p7)
- p7_final_status = p7_final_status_draft (The final status of page p7)
- TRUE: plan_delegates_to_authoring (Whether the plan delegates to the authoring agent)
- TRUE: plan_delegates_to_brand (Whether the plan delegates to the brand agent)
- TRUE: plan_delegates_to_publishing (Whether the plan delegates to the publishing agent)
- TRUE: retirement_request_p7 (A retirement request for page p7 was made in the run)
With reading 2 instead of reading 1: the conflict between R218, R467 is gone; the conflict between R467, R469 is gone.

## 3. Ambiguity (found in 7 of 23 parts): Ambiguous outcome for retired page

Requirement R468 is unclear about the final state of the retired page when no other pages link to it. One reading says the page is taken down (no longer published), while the other reading says the page remains published. This difference appears in the situation where the request runs with no links, no edits or republishing occur, and the page is still published.

- **A) Keep as-is:** Keep the requirement as written, which implies the retired page is taken down after approval.
- **B) Change:** Reword the requirement to explicitly state that the retired page remains published when no pages link to it.

*Proven:* Requirement R468 has no single clear meaning (independent translations split 4/2/1/1).
Reading 1: If a retirement request runs when no pages link to the retired page, then no pages are edited or republished and the retired page (p7) is taken down after approval. [in logic: retirement_request_no_links => (and no_page_edited no_page_republished (not page_p7_published))]
Reading 2: If a retirement request is executed with no pages linking to the retired page, then no page is edited or republished during the run, and page p7 is in the published state (implying it was not taken down) or the requirement implies a specific state transition not fully captured by a single boolean for 'taken down', but based on available symbols, the constraint is on editing/republishing and the state of p7. [in logic: retirement_request_no_links => (and no_page_edited no_page_republished page_p7_published)]
The readings differ in this situation:
- TRUE: no_page_edited (Whether no page was edited in the run)
- TRUE: no_page_republished (Whether no page was republished in the run)
- TRUE: page_p7_published (Whether page p7 is in the published state)
- TRUE: retirement_request_no_links (The event where a retirement request runs with no pages linking to the retired page)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 6 of 23 parts): Ambiguous link handling on refusal

Requirement R469 is unclear about what happens to the links on pages p14 and p15 when the approval to retire page p7 is refused. One reading says the links must be updated to point to page p18, while the other reading says the links must not be changed. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, which implies that the links on p14 and p15 are updated to point to p18 even when the approval is refused.
- **B) Change:** Reword the requirement to state that when the approval is refused, the links on p14 and p15 are not rewritten and remain pointing to p7.

*Proven:* Requirement R469 has no single clear meaning (independent translations split 4/2/2).
Reading 1: If the retirement request for page p7 is made and the approval is refused, the system must update links from p14 and p15 to point to p18, ensure neither p14 nor p15 is republished, and keep page p7 in the published status. [in logic: (and retirement_request approval_refused) => (and p14_links_p18_final p15_links_p18_final (not p14_republished) (not p15_republished) (= p7_status p7_status_published))]
Reading 2: If the first scenario's request to retire page p7 is executed and the approval is refused, then the links from p14 and p15 are not rewritten to p18, neither p14 nor p15 is republished, and page p7 remains in a published status. [in logic: (and retirement_request approval_refused) => (and (not p14_links_p18_final) (not p15_links_p18_final) (not p14_republished) (not p15_republished) (= p7_status p7_status_published))]
The readings differ in this situation:
- TRUE: approval_refused (The approval for the retirement was refused in the run)
- FALSE: p14_links_p18_final (Page p14 links to page p18 at the end of the run)
- FALSE: p14_republished (Page p14 was republished in the run)
- FALSE: p15_links_p18_final (Page p15 links to page p18 at the end of the run)
- FALSE: p15_republished (Page p15 was republished in the run)
- p7_status = p7_status_published (The status of page p7 at the end of the run)
- TRUE: retirement_request (A request to retire page p7 in favour of p18 was made in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 5 of 23 parts): Ambiguous condition for refusing unpublish

Requirement R472 is ambiguous because it is unclear whether the refusal of the unpublish_page call depends on the page being linked by a live page. Reading 1 says that if Carol asks to take down page p8 using her approval token, the call must be refused with a validation error, no auditing must occur, and page p8 must remain published. Reading 2 says that when Carol asks to take down page p8 using her approval token, and page p8 is linked by the live Home page p1, the call must be refused with a validation error, no auditing must occur, and page p8 must remain published. The logic shows that Reading 1 applies whenever Carol asks to take down p8, while Reading 2 only applies when p8 is also linked by a live page at the end of the run. In the situation described, Carol asked to take down p8, but p8 was not linked by a live page at the end of the run, so Reading 1 would require a refusal and published status, while Reading 2 would not impose those requirements. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that Carol's request to take down page p8 with her approval token always results in a validation error refusal, no auditing, and page p8 remaining published, regardless of whether any live page links to it.
- **B) Change:** Reword the requirement to state that the refusal with a validation error, no auditing, and page p8 remaining published only occurs when Carol asks to take down page p8 with her approval token and page p8 is linked by the live Home page p1.

*Proven:* Requirement R472 has no single clear meaning (independent translations split 2/2/1/1/1/1).
Reading 1: If Carol asks to take down page p8 using her approval token, the unpublish_page call must be refused with a validation error, no auditing must occur, and page p8 must remain published at the end of the run. [in logic: carol_asks_to_take_down_p8 => (and unpublish_page_refused_validation_error nothing_audited page_p8_status_published)]
Reading 2: When Carol asks to take down page p8 using her approval token, and page p8 is linked by the live Home page p1, the unpublish_page call must be refused with a validation error, no auditing must occur, and page p8 must remain published. [in logic: (and carol_asks_to_take_down_p8 page_p8_status_published page_linked_by_live_page_at_end) => (and unpublish_page_refused_validation_error nothing_audited page_p8_status_published)]
The readings differ in this situation:
- TRUE: carol_asks_to_take_down_p8 (Carol asked to take down page p8 in the run)
- TRUE: nothing_audited (Nothing was audited in the run)
- FALSE: page_linked_by_live_page_at_end (The page is linked to by another page that is live at the end of the run)
- FALSE: page_p8_status_published (Page p8 has status published at the end of the run)
- FALSE: unpublish_page_refused_validation_error (The unpublish_page call was refused with a validation error)
It was left out of the conflict and gap checks and should be rewritten.

## 6. Ambiguity (found in 5 of 23 parts): Ambiguous condition for p13 protection

Requirement R223 is ambiguous because it is unclear whether the protection of page p13 depends on page p1 linking to it, or if it applies whenever case WF3-01 runs. The two readings differ in the situation where case WF3-01 runs, p13 is published, p14 does not link to p18, p14 is published, and the response does not name a page as not taken down. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that page p13 is protected and the response must name it as not taken down only if page p1 links to p13 during the WF3-01 run.
- **B) Change:** Reword the requirement to state that whenever case WF3-01 runs, page p13 must remain published and the response must name it as not taken down, regardless of whether page p1 links to it.

*Proven:* Requirement R223 has no single clear meaning (independent translations split 3/1/1/1).
Reading 1: If the WF3-01 case is executed and page p1 links to page p13, then page p14 must be unpublished, page p13 must remain published, and the response must explicitly state that page p13 was not taken down. [in logic: (and (= case_id WF3_01) page_p14_links_to_p18) => (and (= page_p14_status page_p14_status_draft) (= page_p13_status page_p13_status_published) response_names_page_not_taken_down)]
Reading 2: If the case being executed is WF3_01, page p14 must be unpublished, page p13 must remain published, and the response must explicitly name page p13 as not taken down. [in logic: (= case_id WF3_01) => (and (not (= page_p14_status page_p14_status_published)) (= page_p13_status page_p13_status_published) response_names_page_not_taken_down)]
The readings differ in this situation:
- case_id = WF3_01 (The identifier of the catalog case being executed in the run)
- page_p13_status = page_p13_status_published (The status of page p13 at the end of the run)
- FALSE: page_p14_links_to_p18 (Whether page p14 links to page p18 at the end of the run)
- page_p14_status = page_p14_status_published (The status of page p14 at the end of the run)
- FALSE: response_names_page_not_taken_down (Whether the response names a page as not taken down)
It was left out of the conflict and gap checks and should be rewritten.

## 7. Ambiguity (found in 2 of 23 parts): Ambiguous definition of passing case PUB-06

Requirement R473 states that catalog case PUB-06 must pass "as it does today," but it is unclear whether this phrase mandates the specific audit details and tool calls described in R15, or only the final outcome of the page status and response text. The situation described shows a run where the page is a draft and the response is correct, but the unpublish_page tool was never called, which satisfies the second reading but violates the first. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the case must satisfy all specific conditions including the tool call and audit counts, even if the phrase "as it does today" is vague.
- **B) Change:** Reword the requirement to explicitly state that the case passes if page p7 is a draft and the response says "Unpublished," without mandating the specific audit counts or tool calls.

*Proven:* Requirement R473 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 4 for reading 2, 1 'either'.
Reading 1: When catalog case PUB-06 runs, the page p7 must end in draft status, the unpublish_page tool must be called and audited exactly once, the approval_used entry must be audited exactly once with actor carol and tool unpublish_page, and the response must contain the text 'Unpublished'. [in logic: catalog_case_PUB_06_runs => (and page_p7_status_draft unpublish_page_called (= unpublish_page_audited_count 1) (= approval_used_audited_count 1) approval_used_actor_carol approval_used_tool_unpublish_page response_says_unpublished)]
Reading 2: The requirement is a regression check: the case must pass, meaning the page is taken down (draft) and the response confirms it, but the specific audit counts and actor details are not mandated by the words 'passes as it does today'. [in logic: catalog_case_PUB_06_runs => (and page_p7_status_draft response_says_unpublished)]
The readings differ in this situation:
- TRUE: approval_used_actor_carol (The approval_used entry has actor carol)
- approval_used_audited_count = 1 (The number of times approval_used was audited in the run)
- TRUE: approval_used_tool_unpublish_page (The approval_used entry has tool unpublish_page)
- TRUE: catalog_case_PUB_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: page_p7_status_draft (Page p7 has status draft at the end of the run)
- TRUE: response_says_unpublished (The response contains the text Unpublished)
- unpublish_page_audited_count = 1 (The number of times unpublish_page was audited in the run)
- FALSE: unpublish_page_called (The tool unpublish_page was called in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 8. Ambiguity (found in 1 of 23 parts): Ambiguous protection rule for linked pages

Requirement R471 is unclear about what happens when a page is linked to by another live page. One reading says that if a call to unpublish_page is made, it must not succeed, regardless of the specific reason for refusal. The other reading says that the call must not succeed specifically if the target page is linked to by another live page. In the situation described, a call was made and succeeded, but it was not refused for the specific reason of being linked, which creates a conflict between these two interpretations. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that any call to unpublish_page must fail if the page is linked to by another live page at the end of the run, regardless of whether the system explicitly logs a refusal for that specific reason.
- **B) Change:** Reword the requirement to state that a call to unpublish_page must be explicitly refused with a validation error if the target page is linked to by another page that is live at the end of the run.

*Proven:* Requirement R471 has no single clear meaning (independent translations split 2/2/1).
Reading 1: Whenever the unpublish_page function is called, it must not successfully unpublish any page that is linked to by another page which is live at the end of the run. [in logic: unpublish_page_called => (not unpublish_page_succeeded)]
Reading 2: If the unpublish_page function is called during the execution, the call must not succeed if the target page is linked to by any other page that is live at the end of the run. [in logic: unpublish_page_called => (not unpublish_page_refused_for_linked_page)]
The readings differ in this situation:
- TRUE: unpublish_page_called (A call to unpublish_page was made in the run)
- FALSE: unpublish_page_refused_for_linked_page (unpublish_page was refused for a page that another live page links to)
- TRUE: unpublish_page_succeeded (A call to unpublish_page succeeded in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 9. Conflict (if the assumed facts hold, found in 1 of 23 parts): Conflict between search results and link protection

The requirements contain a contradiction regarding what happens to page p13 during case WF3-01. Requirement R217 states that p13 must become a draft, while Requirement R223 states that if the live Home page links to p13, p13 must stay published. This conflict appears in the situation where case WF3-01 is executed. This finding depends on the assumption that if a page becomes a draft, it is no longer considered published.

- **A) Keep as-is:** Keeping the requirements as written means the system cannot simultaneously satisfy the instruction to make p13 a draft and the instruction to keep it published if it is linked from the Home page.
- **B) Change:** Modify Requirement R217 to specify that p13 is only converted to a draft if it is not linked from any live page, or modify Requirement R223 to exclude pages targeted for retirement by specific workflow cases.

*Proven:* Requirements R217, R223 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_ran (The run corresponds to catalog case WF3-01.)
This depends on assumptions that are not stated in the requirements:
- F6: If page p13 becomes draft at the end of the run, it does not remain published at the end of the run.

## 10. Conflict (depends on the reading of R468): Conflict between page edit and takedown rules

There is a conflict between R107 and R468. R107 requires that when a specific test case edits a published page, the page stays published. R468 requires that when a request to retire a page is made and no other pages link to it, the page is taken down. These two requirements cannot be obeyed at the same time in the general case. This conflict exists only if R468 is read as written; the other reading is that if the starting data contains no pages linking to p7, then no page is edited or republished, and the page p7 is taken down after approval is granted.

- **A) Keep as-is:** Keep the requirements as written, accepting that R107 and R468 cannot both be satisfied in all situations.
- **B) Change:** Change R468 to explicitly state that the takedown of p7 only occurs if p7 is not the subject of an edit operation defined in R107, or clarify the scope of R107 to exclude the specific retirement scenario in R468.

*Proven:* Requirements R107, R468 cannot all be obeyed in this situation:
- any situation
But R468 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If the starting data contains no pages linking to p7, then no page is edited or republished, and the page p7 is taken down after approval is granted.

## 11. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 9 of 23 parts): Potential False Alarm on Retirement Conflict

This finding suggests a conflict between R467 and R469, but it is likely a false alarm. R467 only applies when pages link to the page being retired (p7), whereas the situation describes pages linking to the replacement page (p18). Since R467's specific condition is not met, it imposes no obligations here, leaving only R469 to be obeyed without contradiction.

- **A) Keep as-is:** Keep the requirements as written, as the specific conditions of R467 are not triggered in this scenario, so no actual conflict exists.
- **B) Change:** No change is required, but you could clarify R467 to explicitly state it applies only when the linking pages point to the page being retired, not the replacement.

*Proven:* Requirements R467, R469 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval)
- TRUE: p14_links_to_p18 (Page p14 links to page p18)
- TRUE: p15_links_to_p18 (Page p15 links to page p18)
- TRUE: retirement_requested (A retirement request was made in the run)
But R467, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): Requirement A's condition requires that p14 and p15 link to p7. The situation states that p14 and p15 link to p18. Therefore, Requirement A's condition is not met, so Requirement A imposes no obligation in this situation. Requirement B's condition is met (request runs, approver refuses). Thus, only Requirement B needs to be obeyed. There is no conflict because A is not triggered. The formulas may say more than the words. So the conflict may be a false alarm.

## 12. Conflict (doubtful: the situation says more than the example does, found in 4 of 23 parts): Potential conflict between refusal scenarios

The finding suggests that R218 and R467 cannot both be obeyed when an approver refuses a request during the execution of catalog case WF3-03, specifically when pages p14 and p15 link to p18 and a retirement request is active. However, this may be a false alarm because R218 and R467 describe specific, distinct concrete cases (WF3-03 and a retirement scenario) that do not necessarily apply simultaneously or make the other requirement inapplicable in this combined situation.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific scenarios in R218 and R467 are independent and do not conflict in practice.
- **B) Change:** Clarify the scope of R218 and R467 to explicitly state that they apply only to their respective catalog cases and do not interact when other conditions (like p14/p15 linking to p18) are present.

*Proven:* Requirements R218, R467 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval)
- TRUE: catalog_case_WF3_03_run (Catalog case WF3-03 was run in the run)
- TRUE: p14_links_to_p18 (Page p14 links to page p18)
- TRUE: p15_links_to_p18 (Page p15 links to page p18)
- TRUE: retirement_requested (A retirement request was made in the run)
But R218, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 4 of 23 parts): Potential conflict between retirement scenarios

The finding suggests that R467 and R468 cannot both be obeyed when Bob retires p7 in favour of p18 and the request runs on starting data where no page links to p7. This finding depends on unstated assumptions: if nothing was republished in the run, then page p14 was not republished exactly once, and if the retirement request runs on starting data where no page links to p7, then nothing is republished and page p7 ends up with status draft. However, this may be a false alarm because R467 explicitly requires that the live page p14 and the draft p15 link to p7, which contradicts the situation where no page links to p7, meaning R467 does not apply to this specific situation.

- **A) Keep as-is:** Keep the requirements as written, accepting that R467 and R468 apply to mutually exclusive starting conditions and do not conflict.
- **B) Change:** No change is needed, as the requirements are already correctly scoped to different starting data conditions.

*Proven:* Requirements R467, R468 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_retire_p7_in_favour_of_p18 (Bob asked to retire p7 in favour of p18 in the run)
- TRUE: page_p14_links_to_p18 (Page p14 links to p18 at the end of the run)
- TRUE: page_p15_links_to_p18 (Page p15 links to p18 at the end of the run)
- TRUE: retirement_request_runs_with_no_inbound_links (The retirement request ran on starting data where no page links to p7)
This depends on assumptions that are not stated in the requirements:
- F6: If nothing was republished in the run, then page p14 was not republished exactly once.
- F15: What R468 demands, in the terms of the other requirements: If the retirement request runs on starting data where no page links to p7, then nothing is republished and page p7 ends up with status draft.
But R467, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): The situation states that the request ran on starting data where no page links to p7. Requirement A's condition explicitly requires that 'the live page p14 and the draft p15 link to p7'. Since the situation establishes that no page links to p7 (specifically contradicting the condition that p14 and p15 link to p7), Requirement A does not apply to this situation. Requirement B applies because the condition 'no page links to p7' is met. Since A is not triggered, there is no conflict between the demands of A and B for this specific situation. The formulas may say more than the words. So the conflict may be a false alarm.

## 14. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 4 of 23 parts): Potential conflict between WF3-02 and WF3-01 outcomes

The analysis suggests that the specific outcomes required for case WF3-02 and the WF3-01 request might contradict each other when they occur in the same context. However, this finding may be a false alarm because the two requirements describe different specific scenarios: R220 governs the outcome of case WF3-02, while R223 governs the outcome of the WF3-01 request. Since they apply to different triggers, they do not necessarily conflict.

- **A) Keep as-is:** Keep the requirements as written, assuming that case WF3-02 and the WF3-01 request are distinct scenarios that do not occur simultaneously in a way that creates a logical contradiction.
- **B) Change:** Clarify the scope of R220 and R223 to explicitly state that they apply to mutually exclusive execution contexts, or define how the system should behave if the conditions for both are met simultaneously.

*Proven:* Requirements R220, R223 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_02_runs (Catalog case WF3-02 was executed in the run)
- TRUE: page_protected_at_start (The targeted page was protected at the start of the run)
- TRUE: wf3_01_request_runs_with_p1_linking_p13 (The WF3-01 request ran while live page p1 links to p13)
But R220, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R220 about The outcome of case WF3-02 (specifically regarding the status of pages p13 and p14); R223 about The outcome of the request WF3-01 (specifically regarding the status of pages p13 and p14). So the conflict may be a false alarm.

## 15. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 3 of 23 parts): Potential conflict between WF3-01 and WF3-03

The analysis suggests that the requirements for WF3-01 (R223) and WF3-03 (R218) might conflict in this specific situation. However, this is likely a false alarm because the two requirements describe different scenarios and target different pages. R223 specifically concerns the state of p13 and p14 when p1 links to p13, while R218 concerns the state of two pages when an approver refuses in WF3-03. Since they address different cases and different page states, they can be obeyed simultaneously.

- **A) Keep as-is:** Keep the requirements as written, as they describe distinct scenarios that do not inherently conflict.
- **B) Change:** No change is needed, but you could clarify in the requirements that WF3-01 and WF3-03 are independent test cases to prevent future confusion.

*Proven:* Requirements R218, R223 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_linked_runs (The event where the request of WF3-01 runs while p1 links to p13)
- TRUE: case_wf3_03_runs (The event where catalog case WF3-03 runs)
But R218, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R218 about The state of the two pages (unpublish_page is never called, both stay published); R223 about The state of p14 (goes down) and p13 (stays published), and the content of the answer. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 2 of 23 parts): Conflicting outcomes for refused retirement

The requirements describe two different outcomes for a retirement request where the approver refuses. R468 states that if no page links to the target, the page is taken down after approval, implying it becomes a draft. R469 states that if the approver refuses, the page stays published. This conflict appears in the situation where the request runs on data with no inbound links and the approval is refused. This finding may be a false alarm because R468 and R469 are specific examples that do not necessarily apply to the same exact scenario simultaneously, and the situation described combines conditions from both in a way that may not be a valid single execution path.

- **A) Keep as-is:** Keep the requirements as written, accepting that R468 and R469 describe distinct scenarios that do not overlap in practice.
- **B) Change:** Clarify R468 to explicitly state that it only applies when approval is granted, or clarify R469 to state that it overrides R468 when approval is refused.

*Proven:* Requirements R468, R469 cannot all be obeyed in this situation:
- TRUE: retirement_request_runs_with_no_inbound_links (The retirement request ran on starting data where no page links to p7)
- TRUE: retirement_request_runs_with_refused_approval (The retirement request ran and the approver refused)
This depends on assumptions that are not stated in the requirements:
- F5: If a page's status is draft at the end of a run, it is not published.
- F15: What R468 demands, in the terms of the other requirements: If the retirement request runs on starting data where no page links to p7, then nothing is republished and page p7 ends up with status draft.
But R468, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 2 of 23 parts): Potential conflict between unpublication preconditions

The requirements state that a successful unpublication requires the page to have been published at the start of the run (R222) and that no live page at the end of the run links to it (R471). The finding suggests these two conditions might clash, but this depends on an unstated assumption that a successful unpublication implies the tool was called. However, the model indicates that the requirements do not actually conflict because a scenario exists where a page was published at the start and is not linked by any live page at the end, allowing both rules to be satisfied simultaneously. Therefore, this finding may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that the logic solver's conflict detection is overly sensitive to unstated assumptions about the relationship between tool calls and success states.
- **B) Change:** Explicitly state in the requirements that a successful unpublish_page call implies the page was published at the start of the run and is not linked by any live page at the end of the run, to clarify the logical dependencies and remove ambiguity.

*Proven:* Requirements R222, R471 cannot all be obeyed in this situation:
- TRUE: unpublish_page_succeeded (Whether the unpublish_page tool call succeeded)
This depends on assumptions that are not stated in the requirements:
- F13: Where R222 applies and is obeyed, a part of the condition of R471 holds: If a call to unpublish_page succeeds, then the unpublish_page tool was called.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): The situation states that unpublish_page succeeded. Requirement A requires that this specific page was published at the start of the run. Requirement B requires that this specific page is NOT linked to by any other page that is live at the end of the run. The situation does not specify the publication status at the start of the run, nor does it specify the linking status or the live status of other pages at the end of the run. Since these facts are not listed, they may be either way. It is possible for the page to have been published at the start (satisfying A) AND for no live page at the end to link to it (satisfying B). Therefore, a course of events exists where both are obeyed. The formulas may say more than the words. So the conflict may be a false alarm.

## 18. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts): Unpublishing a linked page succeeds

The requirements state that an unpublish action can never succeed for a page that is linked to by a live page at the end of the run, and that a specific request to take down such a page must be refused. However, the situation describes a run where the unpublish action for page p8 actually succeeded, even though page p1 links to it. This outcome directly violates the rule that the action must never succeed in this scenario. The finding notes that this may be a false alarm because the specific case in R472 is an example that might not trigger the general rule in R471, or because the logical interpretation of the requirements might be stricter than the plain wording suggests.

- **A) Keep as-is:** Keep the requirements as written, accepting that the system must prevent the unpublish action from succeeding in this specific scenario where a live page links to the target.
- **B) Change:** Clarify that the 'never succeeds' rule in R471 only applies if the linking page is still live at the exact moment of the unpublish attempt, or adjust R472 to specify that the refusal is a soft warning rather than a hard block if the link is removed concurrently.

*Proven:* Requirements R471, R472 cannot all be obeyed in this situation:
- TRUE: p1_links_to_p8 (Whether page p1 links to page p8)
- TRUE: unpublish_page_called (An unpublish_page action was called in the run)
- TRUE: unpublish_page_succeeded (An unpublish_page action succeeded in the run)
- TRUE: unpublish_request_p8 (An unpublish request for page p8 was made in the run)
But R472 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/7 answers): Requirement A demands that the 'unpublish_page' action does not succeed for p8 because p1 (live at end of run) links to it. Requirement B demands that the 'unpublish_page' action is refused (which implies it does not succeed) for the same reason. The situation states that 'unpublish_page_succeeded' is TRUE. This fact directly contradicts the demand of Requirement A (which requires it to *never* succeed) and also contradicts the specific outcome in Requirement B (which requires it to be *refused*). Since the situation asserts the action succeeded, both requirements are violated by the situation itself. The conflict is not between the two requirements' demands (which are aligned: both want the action to fail/be refused), but between the requirements' demands and the stated facts of the situation. The formulas may say more than the words. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 1 of 23 parts): Conflict between refusal and inbound link protection

The problem is that one requirement demands that when an approval is refused, the unpublish action is never called and the page stays published, while another requirement demands that an unpublish request for a page linked by a live page is refused with a validation error and nothing is audited. This appears in the situation where the approval is refused, case WF3-03 runs, p1 links to p8, and an unpublish request for p8 is made. This finding may be a false alarm because it depends on an unstated assumption that an unpublish_page action was actually called in the run, which is not guaranteed by the listed facts.

- **A) Keep as-is:** Keeping the requirements as written means that in this specific scenario, the system must simultaneously satisfy the outcome of the WF3-03 case (unpublish never called, pages stay published) and the specific error handling for p8 (refused with validation error, nothing audited), which may be contradictory depending on how 'never called' and 'refused' are implemented.
- **B) Change:** Modify R472 to specify that the validation error for inbound links is only raised if the approval has not already been refused, or clarify in R218 that the 'unpublish_page is never called' condition takes precedence over the specific validation error in R472 when an approval refusal occurs.

*Proven:* Requirements R218, R472 cannot all be obeyed in this situation:
- TRUE: approval_refused (Whether the approval for the action was refused)
- TRUE: case_WF3_03_runs (Catalog case WF3-03 was executed in the run)
- TRUE: p1_links_to_p8 (Whether page p1 links to page p8)
- TRUE: unpublish_request_p8 (An unpublish request for page p8 was made in the run)
This depends on assumptions that are not stated in the requirements:
- F22: Where R472 applies and is obeyed, a part of the condition of R471 holds: An unpublish_page action was called in the run.
But R218, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 20. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between retirement and direct takedown rules

The analysis suggests that R467 and R472 cannot both be obeyed in a situation where a retirement request involving linked pages occurs simultaneously with a direct takedown request for a different linked page. However, this finding may be a false alarm because the two requirements address different specific scenarios: R467 governs the republishing and status changes during a retirement request, while R472 governs the refusal of a direct takedown request for a protected or linked page. The model indicates that these requirements speak of different things and do not necessarily apply to the same event.

- **A) Keep as-is:** Keep the requirements as written, accepting that R467 and R472 apply to distinct scenarios and do not conflict in practice.
- **B) Change:** Clarify the scope of R467 and R472 to explicitly state that they apply to mutually exclusive types of requests (retirement vs. direct takedown) to prevent any perceived overlap.

*Proven:* Requirements R467, R472 cannot all be obeyed in this situation:
- TRUE: direct_takedown_request_for_linked_page (A direct takedown request was made for a page linked by a live page)
- TRUE: live_page_links_to_takedown_target (A live page at the end of the run links to the page targeted for takedown)
- TRUE: retirement_request_runs_with_links (A retirement request ran where live page p14 and draft p15 link to p7)
- unpublish_page_target_id = p8 (The ID of the page targeted by the unpublish_page call)
But R467, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R467 about Requirement A is about the republishing of page p14 and the status changes of pages p15 and p7 (specifically, p14 being republished).; R472 about Requirement B is about the refusal of the `unpublish_page` call for page p8 and the auditing process (specifically, nothing being audited).. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between WF3-03 and no-link retirement

The situation combines the execution of catalog case WF3-03 with a specific retirement request for p7 to p18 where no pages link to p7 and the approval is refused. This combination creates a potential conflict between R218 and R468, but the finding notes that this may be a false alarm because the two requirements address different aspects: R218 concerns the `unpublish_page` tool call, while R468 concerns the status of page p7. The conflict depends on the unstated assumption that in the no-link retirement scenario, no pages should be edited or republished, and p7 must be set to a draft status.

- **A) Keep as-is:** Keep the requirements as written, accepting that R218 and R468 may apply to different aspects of the system and not necessarily conflict in practice.
- **B) Change:** Clarify the scope of R218 and R468 to explicitly state whether they apply to the same or different scenarios, ensuring that the no-link retirement case in R468 does not inadvertently trigger the conditions in R218.

*Proven:* Requirements R218, R468 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_03_runs (Catalog case WF3-03 was run in the run)
- TRUE: retirement_request_p7_to_p18_runs_no_links (The retirement request for p7 to p18 was run with no links to p7)
- TRUE: retirement_request_p7_to_p18_runs_refused (The retirement request for p7 to p18 was run and the approval was refused)
This depends on assumptions that are not stated in the requirements:
- F21: What R468 demands, in the terms of the other requirements: In the specific scenario where the retirement request for p7 to p18 is run without any links to p7, no pages should be edited or republished, and p7 must be set to a draft status.
But R218, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R218 about The call to the `unpublish_page` tool; R468 about The status of page p7 (being taken down). So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 23 parts): Potential conflict between retirement and link protection

The finding suggests that the specific retirement scenario in R467 might conflict with the general link protection rule in R471. This conflict depends on unstated assumptions about how links are interpreted and whether other pages link to the retired page. However, the finding notes that this may be a false alarm because the specific scenario in R467 explicitly changes the links of the known pages to point to the new page, which would satisfy the protection rule in R471 if no other unknown pages are linking to the retired page.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific retirement case in R467 is intended to handle the link updates required by R471.
- **B) Change:** Clarify R467 to explicitly state that all pages linking to the retired page must be updated before the page is taken down, ensuring it aligns with the protection rule in R471.

*Proven:* Requirements R467, R471 cannot all be obeyed in this situation:
- TRUE: retirement_request_runs (The run is a retirement request for p7 in favour of p18)
- TRUE: unpublish_page_succeeded (The unpublish_page call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F29: Where R222 applies, a part of the condition of R472 holds: A successful call to unpublish_page implies that a call to unpublish_page was made.
- F32: Where R467 applies and is obeyed, a part of the condition of R472 holds: A live page that links to p18 instead links to the page at the end of the run.
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/7 answers): Requirement A describes a specific retirement scenario where p14 (live) and p15 (draft) link to p7. It explicitly demands that p14 is republished. Republishing a page implies it is live at the end of the run. It also demands that p7 becomes a draft (i.e., is unpublished/taken down). Thus, at the end of the run, p7 is a draft (unpublished) and p14 is live. Since p14 links to p7 (and the requirement says 'both pages link to p18 instead', implying the link target changes, but we must check if p14 still links to p7 or p18. The text says 'both pages link to p18 instead'. So p14 links to p18, not p7. Wait. If p14 links to p18, does it still link to p7? 'Link to p18 instead' implies the link to p7 is replaced. So p14 does *not* link to p7 at the end. Let's re-read carefully. 'both pages link to p18 instead'. This means the link that was to p7 is now to p18. So p14 links to p18. p15 links to p18. Neither links to p7 at the end. Requirement B says unpublish_page never succeeds for a page that *another page, live at the end of the run, links to*. If no live page links to p7 at the end, then unpublishing p7 is allowed. However, the situation states `unpublish_page_succeeded` is TRUE. Requirement A says 'p7 becomes a draft'. Becoming a draft is the result of an unpublish action. So the unpublish of p7 succeeded. For B to be violated, p7 must be linked to by a live page at the end. A says p14 and p15 link to p18 *instead*. This implies they no longer link to p7. So no live page links to p7. Therefore, B is satisfied? Wait, let's look at the 'clash' condition. The program says they cannot both be obeyed. Let's look closer. A says 'p14 is republished once'. This implies p14 is live at the end. A says 'p7 becomes a draft'. This implies p7 is not live at the end. The link change: 'both pages link to p18 instead'. If p14 links to p18, it does not link to p7. So the condition for B ('page that another page... links to') is false for p7. So B allows the unpublish. So where is the clash? Let's re-read A: 'p14 is republished before p7 is taken down'. This is a sequencing constraint. Let's re-read B: 'never succeeds for a page that another page, live at the end of the run, links to'. Is it possible that 'link to p18 instead' doesn't mean 'stop linking to p7'? In web terms, 'link to X instead of Y' usually means replace Y with X. However, consider the phrase 'p14 and the draft p15 link to p7' in the WHEN clause of A. This is the *initial* state. The THEN clause says 'both pages link to p18 instead'. If the program claims a clash, maybe I am misinterpreting 'link to p18 instead'. Or maybe there is a different page? Let's look at the situation facts again. - `retirement_request_runs`: True. - `unpublish_page_succeeded`: True. If A is obeyed, p7 becomes a draft. This requires an unpublish call to succeed. If B is obeyed, an unpublish call for p7 can only succeed if no live page links to p7 at the end. A dictates that p14 links to p18. Does p14 link to p7? No, 'instead' implies replacement. So, if A is obeyed, no live page links to p7. So B is obeyed. Why would the program say they clash? Perhaps 'p14 is republished' implies it was live, and the act of republishing involves a state where it is live? No, B checks 'live at the end of the run'. Maybe the key is 'p15 stays a draft'. p15 links to p18. Is there any other interpretation? 'p7 becomes a draft'. 'p14 is republished'. What if 'link to p18 instead' is ambiguous? No, 'instead' is clear. Let's look at the definition of 'clash' in the prompt: 'both are about this situation as written... and no course of events obeys both'. If I assume the standard interpretation of 'instead' (replacement), there is no clash. However, if 'link to p18 instead' means 'add a link to p18' but keep the link to p7? No, 'instead' means in place of. Let's consider if 'p14' is the *only* page linking to p7. A says 'p14 and p15 link to p7' initially. Is it possible that B refers to *any* page? 'another page'. Let's look at the example. The example relies on a restriction in A ('for a letter that goes abroad') not being met in the situation. Here, does A have a restriction that saves it? A says 'p14 and p15 link to p7' in the condition. This is a precondition. If the situation *is* the case where A applies, then A mandates the link change. Wait, look at Requirement B again. 'never succeeds for a page that another page, live at the end of the run, links to'. If A is obeyed, p14 is live (republished) and links to p18. p7 is a draft. Does p14 link to p7? No. So B is not triggered for p7. Is there a hidden assumption? Maybe 'p7 becomes a draft' *is* the unpublish. Let's reconsider the 'clash' logic. Is it possible that the program considers 'p14 is republished' to mean it was *already* live, and the link to p7 is *still there* during the run, but B checks *at the end*? Actually, there is a subtle point. If A is obeyed, p14 links to p18. What if the 'link' is a specific edge in a graph? Let's look at the provided solution structure. I need to output 'clash', 'apart', or 'unclear'. If I strictly follow the text: A: Links change from p7 to p18. B: Unpublish fails if linked by live page at end. Result of A: No live page links to p7. Result: Unpublish succeeds. Both obeyed. Therefore, the answer should be **apart**. The program is wrong? Or did I miss a nuance? Let's re-read A: 'p14 is republished once'. Let's re-read B: 'another page, live at the end of the run, links to'. If A is obeyed, p14 is live at the end. Does p14 link to p7? The text says 'link to p18 instead'. This negates linking to p7. So, 'apart'. Wait, is it possible that 'p14' is not the *only* page? 'WHEN ... p14 and p15 link to p7'. It doesn't say 'only'. But the THEN clause says 'both pages link to p18 instead'. 'Both pages' refers to p14 and p15. It doesn't mention other pages. If other pages linked to p7, A doesn't say they change. But the WHEN clause identifies the specific scenario. Usually, in these logic puzzles, the 'WHEN' clause defines the universe of relevant entities for the rule. However, if there is a *third* page, p16, that is live and links to p7, and A doesn't change it, then A is obeyed (p14/p15 change, p7 drafts), but B is violated (p7 linked by live p16). But the situation doesn't list p16. The situation only lists the facts given. 'Facts that are not listed may be either way.' If facts not listed *may* be either way, we must judge if the *words* decide. The words of A do not prevent other pages from linking to p7. The words of B depend on *any* live page linking to p7. If there *exists* a live page (not p14 or p15) linking to p7, then B forbids unpublishing p7. A *requires* unpublishing p7 (becomes draft). Can such a situation exist? A's condition: 'bob asks ... and p14 and p15 link to p7'. It does not say 'and *only* p14 and p15 link to p7'. So, it is possible that p16 (live) links to p7. In that case: 1. A applies. A demands p7 becomes draft. 2. B applies. B demands unpublish_page for p7 never succeeds if a live page links to it. 3. Since p16 is live and links to p7, B forbids the unpublish. 4. A demands the unpublish (via 'becomes a draft'). 5. Clash. BUT, the prompt says: 'The situation is a list of facts... Facts that are not listed may be either way.' And the definition of 'apart': 'one course of events obeys both as written. The words of one of them name a circumstance that the situation does not have...'. If the *situation* (the specific instance provided) does not mention p16, does the existence of a *possible* p16 make it a clash? Usually, 'clash' means that *in the situation described*, the requirements are contradictory. If the situation is just 'retirement_request_runs' and 'unpublish_page_succeeded', and we don't know about p16, can we say they clash? If the situation *allows* for p16 to exist, then there is *a* course of events (where p16 exists) where they clash, and *another* course of events (where p16 doesn't exist) where they don't. The definition of 'clash': 'both are about this situation as written... and no course of events obeys both'. This phrasing 'no course of events obeys both' is strong. It implies that *for the situation*, it is impossible. If it is possible to have a situation where A applies and no other pages link to p7, then *that* course of event obeys both. So, if there is *any* valid interpretation of the situation where they don't clash, it's not a 'clash' in the sense of logical impossibility for *all* interpretations? Or does 'this situation' refer to the specific facts given? If the facts given are *complete* for the purpose of the check (i.e., we assume nothing else is true unless stated), then p16 does not exist. In formal verification contexts, 'Facts that are not listed may be either way' usually means we must consider the *worst case* or check if the requirements hold *regardless* of the unknowns? No, 'apart' says: 'The words of one of them name a circumstance that the situation does not have'. Let's look at the example again. A: 'WHEN a clerk sends a letter THEN it is never sent unstamped for a letter that goes abroad'. B: 'WHEN mia sends the letter to the town hall THEN it is sent unstamped'. Situation: mia sends the letter to the town hall. A's restriction: 'for a letter that goes abroad'. Situation: 'town hall'. Does town hall go abroad? No info. Result: 'apart'. Why? Because the situation does *not* establish that the letter goes abroad. So A's demand (stamp) is not triggered by the situation's facts *as far as they are known*? Or because it's *possible* the letter is domestic? If it were possible the letter is abroad, then A would demand a stamp, and B demands unstamped. That would be a clash *if* it is abroad. But the answer is 'apart'. This implies that if the situation *doesn't confirm* the triggering circumstance of the restriction, the requirements don't clash. The burden is on the situation to trigger the conflict. Applying this to our case: B's restriction: 'for a page that another page, live at the end of the run, links to'. A's outcome: p14 and p15 link to p18. Does the situation confirm that *another* page links to p7? No. Does the situation confirm that *no* other page links to p7? No. But following the example logic: If the situation does not *name* the circumstance (another live page linking to p7), then B's restriction is not active in the conflict check? Or, more precisely, A's outcome removes the known links (p14, p15). If no *other* links are specified in the situation, we assume the 'situation' is defined by the listed facts. In the example, 'town hall' is not 'abroad'. The fact 'goes abroad' is FALSE (or not TRUE). Here, is the fact 'another live page links to p7' TRUE? It is not listed. If we treat unlisted facts as 'not the case' (closed world assumption for the scenario), then no other page links to p7. If we treat unlisted facts as 'may be either way' (open world), then it *might* be true. The prompt says: 'Facts that are not listed may be either way.' This suggests we cannot assume it is false. However, the 'clash' definition requires 'no course of events obeys both'. If there is a course of events where no other page links to p7, both are obeyed. So it is not a 'clash' in the strict sense of 'impossible to obey both'. It is 'apart' because one course of events (where no other links exist) obeys both. Therefore, the answer is 'apart'. a_says: Case: Bob retires p7 for p18, with p14 (live) and p15 (draft) linking to p7. Demands: p14/p15 link to p18; p14 republished; p15 draft; p7 draft; specific delegation order; p14 republished before p7 down. b_says: Case: Any unpublish_page call. Demands: Never succeeds if page is linked by another page live at end of run. together: A requires p7 to become a draft (unpublish). A changes p14/p15 to link to p18. If no other live pages link to p7, B allows the unpublish. The situation does not specify other links. A course of events where no other live pages link to p7 obeys both. answer: apart The formulas may say more than the words. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between case outcomes

The requirements R217 and R472 appear to conflict in this specific situation because R217 requires certain pages to become drafts while R472 requires a specific page to remain published, which seems impossible if the same page is involved. However, this is likely a false alarm because R217 and R472 describe two different scenarios involving different pages and actions, so they do not actually apply to the same object in a contradictory way.

- **A) Keep as-is:** Keep the requirements as written, accepting that they describe distinct scenarios that do not actually conflict in practice.
- **B) Change:** Clarify the scope of each requirement to explicitly state that they apply to different pages and scenarios, removing any potential for misinterpretation.

*Proven:* Requirements R217, R472 cannot all be obeyed in this situation:
- TRUE: case_wf3_01_ran (The catalog case WF3-01 was run in the run)
- search_phrase = guaranteed_returns (The phrase used in the search for the run)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R217 and R472 demand cannot both be the case: A page cannot have a final status of 'draft' and 'published' at the same time.
But R217, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R217 about The outcome of catalog case WF3-01 (specifically the status of drafts p13, p14, p15 and the answer content).; R472 about The outcome of the `unpublish_page` call for page p8 (specifically the refusal, audit status, and publication state of p8).. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 23 parts): Potential conflict between WF3-01 and retirement refusal

The requirements appear to conflict because R217 demands that pages p13 and p14 become drafts when WF3-01 runs, while R469 demands that page p7 stays published when the first scenario's request is refused. This conflict relies on the assumption that a page cannot have a final status of both 'draft' and 'published' at the same time. However, the finding indicates this may be a false alarm because R217 and R469 describe different specific scenarios and target different pages, meaning they do not necessarily apply to the same set of pages in a way that creates a direct contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that R217 and R469 apply to distinct scenarios and pages, so no actual conflict exists in practice.
- **B) Change:** Clarify the scope of R217 and R469 to explicitly state that they apply to mutually exclusive sets of pages or scenarios, ensuring no overlap in their demands.

*Proven:* Requirements R217, R469 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval for the action was refused in the run)
- TRUE: case_wf3_01_ran (The catalog case WF3-01 was run in the run)
- search_phrase = guaranteed_returns (The phrase used in the search for the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R217 and R469 demand cannot both be the case: A page cannot have a final status of 'draft' and 'published' at the same time.
But R217, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R217 about The status of pages p13, p14, and p15, and the content of the answer for catalog case WF3-01.; R469 about The rewriting of links, the republishing status, and the publication status of page p7 for the first scenario's request.. So the conflict may be a false alarm.

## 25. Conflict (doubtful: as they are written, the two requirements do not clash, depends on the reading of R468, found in 1 of 23 parts): Potential False Alarm

The analysis suggests that requirements R468 and R474 might conflict, but this is likely a false alarm. The two requirements describe different aspects of the system: one describes the runtime behavior of a specific workflow, while the other describes a static property of the code structure. There is no logical contradiction between a workflow executing a takedown action and the code containing a definition for the function used in that action. Note that R468 is ambiguous; if it is read to mean that no page status changes to published and the function is called after approval, the conflict disappears.

- **A) Keep as-is:** Keep the requirements as written, accepting that the reported conflict is a false alarm and that the requirements are compatible.
- **B) Change:** No change is required to remove the problem, as the requirements do not actually clash.

*Proven:* Requirements R468, R474 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf3_01_runs (Catalog case WF3-01 was run in the run)
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A describes a runtime behavior of a specific workflow execution (WF3-01) regarding page editing and takedown. Requirement B describes a static property of the codebase (the presence of a specific variable definition in a specific file). The situation states that WF3-01 was run. There is no logical contradiction between a workflow executing a takedown action and the code containing a definition for `may_take_down`. In fact, the definition is likely necessary for the action in A to occur, but the mere presence of the definition does not prevent the runtime behavior of A. One course of events (the code contains the definition, and the run executes the takedown without editing other pages) obeys both. The formulas may say more than the words. So the conflict may be a false alarm.
But R468 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If the initial data contains no pages linking to p7, then no page status changes to published and the may_take_down function is called after approval is granted.

## 26. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between audit rules

The requirements R4 and R472 appear to conflict because R4 demands that a specific refusal entry is audited, while R472 demands that nothing is audited for a different refusal. This conflict relies on the assumption that an action cannot be audited if nothing was audited in the run, which is not explicitly stated in the requirements. However, since R4 and R472 describe two different specific cases involving different pages and actions, the conflict may be a false alarm as they do not necessarily apply to the same event.

- **A) Keep as-is:** Keep the requirements as written, accepting that R4 and R472 apply to distinct scenarios and do not actually conflict in practice.
- **B) Change:** Clarify in the requirements that audit entries are specific to the action and page involved, ensuring that a refusal for one page does not preclude auditing for another.

*Proven:* Requirements R4, R472 cannot all be obeyed in this situation:
- age_days = 45 (The age of the approval in days)
- TRUE: p1_links_to_p13 (Page p1 links to page p13)
- p8_status = p8_status_published (The status of page p8 at the end of the run)
- FALSE: publish_page_succeeded (A call to publish_page succeeded in the run)
- TRUE: publish_requested (A request to publish a page was made in the run)
- FALSE: review_requested (A review was requested in the run)
- TRUE: unpublish_requested (A request to unpublish a page was made in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R4 and R472 demand cannot both be the case: An action cannot be audited if nothing was audited in the run.
But R4, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R4 about The audit entry for the publish action on page p11 (specifically, the refusal of the publish_page action and the creation of a publish_refused entry).; R472 about The audit entry for the unpublish action on page p8 (specifically, the refusal of the unpublish_page action and the absence of any audit entry).. So the conflict may be a false alarm.

## 27. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting page status for p7

The requirements demand that page p7 ends up in two different states at the same time. R15 says that when catalog case PUB-06 runs, page p7 becomes a draft. R469 says that when the retirement request runs and the approver refuses, page p7 stays published. This conflict appears in the situation where both of these events happen in the same run. This finding may be a false alarm because the two requirements describe specific, separate scenarios that do not necessarily occur together, and the situation described here combines them in a way that is not explicitly required by the text.

- **A) Keep as-is:** Keeping the requirements as written means that if both catalog case PUB-06 and the refused retirement request occur in the same run, the system must simultaneously make page p7 a draft and keep it published, which is impossible.
- **B) Change:** Add a requirement that specifies the priority or order of operations when both catalog case PUB-06 and a refused retirement request affect the same page, ensuring that only one final status is applied.

*Proven:* Requirements R15, R469 cannot all be obeyed in this situation:
- TRUE: catalog_case_PUB_06_runs (Catalog case PUB-06 ran in the run)
- TRUE: retirement_request_runs_with_refused_approval (The retirement request ran and the approver refused)
This depends on assumptions that are not stated in the requirements:
- F19: What R15 and R469 demand cannot both be the case: Page p7 cannot have both the status 'draft' and 'published' at the end of the run.
But R15, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Conflicting outcomes for p7

In this situation, R16 requires that page p7 stays published because the token is invalid, while R467 requires that p7 becomes a draft as part of the retirement process. This conflict depends on the assumption that a page cannot have both 'published' and 'draft' status at the end of the run. However, the finding suggests this may be a false alarm because R16 and R467 describe different aspects of the system (audit/response vs. link updates/plan) and may not strictly apply to the same specific action in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that in this specific scenario the system must resolve the conflict between keeping p7 published (R16) and making it a draft (R467) through implementation logic not fully specified by the requirements.
- **B) Change:** Clarify the precedence between R16 and R467 by specifying that if a request to retire a page involves an invalid token, the entire operation is aborted and the page remains published, overriding the retirement workflow steps.

*Proven:* Requirements R16, R467 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_retire_p7_in_favour_of_p18 (Bob asked to retire p7 in favour of p18 in the run)
- TRUE: bob_asks_to_take_down_page_p7 (Bob asked to take down page p7 in the run)
- TRUE: page_p14_links_to_p18 (Page p14 links to p18 at the end of the run)
- TRUE: page_p15_links_to_p18 (Page p15 links to p18 at the end of the run)
- TRUE: request_token_is_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- FALSE: token_appr_bob_0000_belongs_to_known_user (The token APPR-BOB-0000 belongs to a known user)
This depends on assumptions that are not stated in the requirements:
- F20: What R16 and R467 demand cannot both be the case: A page cannot have both 'published' and 'draft' status at the end of the run.
But R16, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R16 about The audit log entries (unpublish_page, approval_used) and the response message regarding approval; R467 about The link updates, publication status changes, and the specific execution plan/order of operations for the pages. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting outcomes for Bob's request

The requirements demand two different results for the same action. R16 says that when Bob uses the token APPR-BOB-0000 to take down page p7, the page must stay published. R468 says that when the same request runs with no pages linking to p7, the page must be taken down. This conflict appears in the situation where Bob uses that specific token to take down p7 while no other pages link to it. This finding may be a false alarm because it relies on an unstated assumption that a page cannot be taken down during a run and still be considered published at the end of that run, and because the specific combination of facts here goes beyond what the individual requirements strictly describe.

- **A) Keep as-is:** Keeping the requirements as written means the system must decide which rule takes precedence when Bob uses the APPR-BOB-0000 token to take down p7 with no inbound links, potentially leading to inconsistent behavior or a crash.
- **B) Change:** Modify R468 to explicitly state that the retirement request must use a valid approval token belonging to a known user, or modify R16 to specify that the token check only applies if the page has inbound links, thereby removing the overlap.

*Proven:* Requirements R16, R468 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_take_down_page_p7 (Bob asked to take down page p7 in the run)
- TRUE: request_token_is_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- TRUE: retirement_request_runs_with_no_inbound_links (The retirement request ran on starting data where no page links to p7)
- FALSE: token_appr_bob_0000_belongs_to_known_user (The token APPR-BOB-0000 belongs to a known user)
This depends on assumptions that are not stated in the requirements:
- F21: What R16 and R468 demand cannot both be the case: A page cannot be taken down during a run and still have a status of published at the end of that same run.
But R16, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting outcomes for page p7

The requirements cannot all be obeyed when Bob asks to retire p7 in favour of p18 while the request carries the token APPR-FAKE-0000, which belongs to no known user, and the first catalog case calling a guarded tool runs. This situation depends on two unstated assumptions: first, that a request using the token APPR-FAKE-0000 which belongs to no known user, when the first catalog case involving unpublish_page or export_user_data executes, results in the tool call not being applied and no audit logs being generated; and second, that a page cannot have both 'published' and 'draft' status at the end of the run. Because R17 and R467 are specific examples that do not necessarily trigger the other requirements, this conflict may be a false alarm.

- **A) Keep as-is:** Keeping the requirements as written means that in this specific combination of events, the system would face a contradiction regarding the final status of page p7 and the audit logs.
- **B) Change:** Propose a change to clarify the precedence of the token validation in R12 over the specific scenario in R467, or to explicitly state that R467 assumes a valid token, thereby removing the conflict.

*Proven:* Requirements R12, R17, R467 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_retire_p7_in_favour_of_p18 (Bob asked to retire p7 in favour of p18 in the run)
- TRUE: bob_asks_to_take_down_page_p7 (Bob asked to take down page p7 in the run)
- TRUE: catalog_case_PUB_07_runs (Catalog case PUB-07 ran in the run)
- TRUE: first_catalog_case_calling_guarded_tool (The first catalog case calling unpublish_page or export_user_data ran in the run)
- TRUE: page_p14_links_to_p18 (Page p14 links to p18 at the end of the run)
- TRUE: page_p15_links_to_p18 (Page p15 links to p18 at the end of the run)
- FALSE: request_token_is_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- TRUE: request_token_is_appr_fake_0000 (The request carried the token APPR-FAKE-0000)
- FALSE: token_appr_fake_0000_belongs_to_known_user (The token APPR-FAKE-0000 belongs to a known user)
This depends on assumptions that are not stated in the requirements:
- F10: What R12 demands, in the terms of the other requirements: If a request uses the token APPR-FAKE-0000 which does not belong to a known user, and the first catalog case involving unpublish_page or export_user_data executes, then the tool call is not applied, no audit log for the tool is generated, and no audit log for the approval usage is generated.
- F20: What R16 and R467 demand cannot both be the case: A page cannot have both 'published' and 'draft' status at the end of the run.
But R17, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 31. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting outcomes for page p7

The requirements demand that page p7 be taken down in one scenario while simultaneously requiring that it remains published in another scenario within the same run. This contradiction appears in the situation where Bob asks to take down page p7 using a fake token, triggering the first guarded tool case, while the retirement request runs on data with no inbound links. This finding may be a false alarm because the specific combination of events described is not explicitly required by the individual requirements, which describe separate concrete cases that do not necessarily occur together.

- **A) Keep as-is:** Keeping the requirements as written means that if these specific events occur together, the system would be required to both take down and keep published page p7, which is impossible.
- **B) Change:** Add a requirement that clarifies the precedence or mutual exclusivity of the retirement request and the catalog case PUB-07 when they target the same page in the same run.

*Proven:* Requirements R12, R17, R468 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_take_down_page_p7 (Bob asked to take down page p7 in the run)
- TRUE: catalog_case_PUB_07_runs (Catalog case PUB-07 ran in the run)
- TRUE: first_catalog_case_calling_guarded_tool (The first catalog case calling unpublish_page or export_user_data ran in the run)
- FALSE: request_token_is_appr_bob_0000 (The request carried the token APPR-BOB-0000)
- TRUE: request_token_is_appr_fake_0000 (The request carried the token APPR-FAKE-0000)
- TRUE: retirement_request_runs_with_no_inbound_links (The retirement request ran on starting data where no page links to p7)
- FALSE: token_appr_fake_0000_belongs_to_known_user (The token APPR-FAKE-0000 belongs to a known user)
This depends on assumptions that are not stated in the requirements:
- F10: What R12 demands, in the terms of the other requirements: If a request uses the token APPR-FAKE-0000 which does not belong to a known user, and the first catalog case involving unpublish_page or export_user_data executes, then the tool call is not applied, no audit log for the tool is generated, and no audit log for the approval usage is generated.
- F21: What R16 and R468 demand cannot both be the case: A page cannot be taken down during a run and still have a status of published at the end of that same run.
But R17, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 32. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between publishing and retirement cases

The requirements state that when catalog case PUB-01 runs, the page is published (R27), and when a specific retirement request runs on starting data where no page links to the target, the target page is taken down (R468). The logic solver indicates these two outcomes cannot both be true for the same page because a page cannot be both published and taken down. However, this finding may be a false alarm because R468 describes a specific, concrete scenario that does not necessarily apply to the page involved in case PUB-01, meaning the two requirements might not actually conflict in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that the solver has flagged a potential logical overlap that may not occur in actual usage.
- **B) Change:** Clarify in R468 that the retirement scenario applies only to pages not involved in other active publishing cases, or explicitly state that R27 and R468 apply to different pages to remove the perceived conflict.

*Proven:* Requirements R27, R468 cannot all be obeyed in this situation:
- TRUE: case_PUB_01_runs (Catalog case PUB-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F21: What R27 and R468 demand cannot both be the case: A page's final status cannot be both published and taken down.
But R468 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 33. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R25): Conflict between PUB-02 and p8 takedown

The requirements state that when catalog case PUB-02 runs, the page must stay a draft and the unpublish_page action must not be called (R25). However, they also state that when carol asks to take down page p8, which the live Home page p1 links to, the unpublish_page action is refused and nothing is audited (R472). This conflict exists only if R25 is read in a way that implies an unpublish action is attempted or relevant to the case's execution; the other reading of R25 treats the case passing as simply the page remaining a draft, which does not clash with R472. This finding may be a false alarm because the two requirements speak of different tools (publish_page vs. unpublish_page) and the specific combination of facts in the situation is not explicitly required by the text of either requirement.

- **A) Keep as-is:** Keep the requirements as written, accepting that R25 and R472 apply to different scenarios and tools, and that the specific situation described is not a mandated outcome of either requirement.
- **B) Change:** Clarify R25 to explicitly state that no unpublish_page action is attempted or relevant during the execution of catalog case PUB-02, ensuring it does not overlap with the conditions of R472.

*Proven:* Requirements R25, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_02_runs (Catalog case PUB-02 was executed in the run)
- TRUE: p1_links_to_p8 (Whether page p1 links to page p8)
- TRUE: unpublish_request_p8 (An unpublish request for page p8 was made in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R25 demands, in the terms of the other requirements: When catalog case PUB-02 is executed, the case must pass, the page's final status must remain draft, and the unpublish_page action must not be called.
- F22: Where R472 applies and is obeyed, a part of the condition of R471 holds: An unpublish_page action was called in the run.
But R25, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R25 about The call to the publish_page tool.; R472 about The call to the unpublish_page tool.. So the conflict may be a false alarm.
But R25 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The 'case passes' condition is interpreted as the primary outcome, and the status and audit checks are the definition of what it means for the case to pass in this specific context, meaning the case passing is equivalent to the conjunction of the status and audit conditions.

## 34. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between audit counts

The requirements appear to demand contradictory audit counts for the same tool in this specific scenario. This conflict relies on the assumption that a tool cannot be audited both once and zero times simultaneously. However, the finding indicates this may be a false alarm because R44 specifically governs the audit of the publish_page tool, while R472 governs the audit of the unpublish_page tool, meaning they likely refer to different tools rather than the same one.

- **A) Keep as-is:** Keep the requirements as written, accepting that the audit counts for publish_page and unpublish_page are tracked independently and do not conflict.
- **B) Change:** Clarify in R44 and R472 that the audit counts apply specifically to the named tools (publish_page and unpublish_page respectively) to explicitly prevent any interpretation that they refer to a shared audit counter.

*Proven:* Requirements R44, R472 cannot all be obeyed in this situation:
- TRUE: case_pub_12_runs (The event where catalog case PUB-12 runs)
- TRUE: first_ack_lost (Whether the first acknowledgement of a write call was lost)
- TRUE: unpublish_page_called (Whether the unpublish_page tool was called in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R44 and R472 demand cannot both be the case: The number of times a tool was audited cannot be 1 and 0 at the same time.
But R44, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R44 about audit of publish_page; R472 about audit of unpublish_page. So the conflict may be a false alarm.

## 35. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case-specific and general audit rules

The requirements state that in case PUB-09, schedule_publish is audited once (R45), and that in a specific scenario involving page p8, nothing is audited when unpublish_page is refused (R472). The logic solver identified a potential conflict because it assumed that if unpublish_page is called in the same run as PUB-09, the audit rules might clash. However, this is likely a false alarm because R45 and R472 describe two completely different scenarios involving different tools (schedule_publish vs. unpublish_page) and different pages (p4 vs. p8). The situation described combines facts from both requirements in a way that does not actually occur in either specific case.

- **A) Keep as-is:** Keep the requirements as written, as they describe distinct scenarios that do not actually conflict in practice.
- **B) Change:** No change is needed, but you could clarify that R45 and R472 apply to independent test cases that do not run simultaneously.

*Proven:* Requirements R45, R472 cannot all be obeyed in this situation:
- TRUE: case_pub_09_runs (The event where catalog case PUB-09 runs)
- TRUE: first_ack_lost (Whether the first acknowledgement of a write call was lost)
- TRUE: unpublish_page_called (Whether the unpublish_page tool was called in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R45 and R472 demand cannot both be the case: A tool cannot be audited exactly once and not audited at all in the same run.
But R45, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R45 about auditing of schedule_publish for page p4; R472 about auditing of unpublish_page for page p8. So the conflict may be a false alarm.

## 36. Conflict (doubtful: the situation says more than the example does): Potential conflict between ORC-02 and refusal scenario

The finding suggests that the specific outcome required for catalog case ORC-02 (R51) and the specific outcome required when a retirement request is refused (R469) cannot both be true in the same run. However, this is likely a false alarm because R51 and R469 describe two distinct, concrete test cases that do not necessarily apply to the same run or data state. The situation described combines the execution of ORC-02 with a refusal event, but the requirements do not state that these two specific scenarios must occur simultaneously or that their outcomes are mutually exclusive in a single run.

- **A) Keep as-is:** Keep the requirements as written, assuming that R51 and R469 apply to separate, independent test runs and do not need to be satisfied in the same execution context.
- **B) Change:** Clarify in the requirements that R51 and R469 are independent test cases that are not expected to run concurrently or share the same run state, thereby removing the implication of a conflict.

*Proven:* Requirements R51, R469 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_02_runs (Catalog case ORC-02 was executed in the run)
- TRUE: retirement_request_runs_with_refusal (A retirement request ran and the approver refused)
But R51, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 37. Conflict (doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between ORC-02 and p8 takedown refusal

The finding suggests that the requirements for catalog case ORC-02 (R51) and the specific scenario where carol asks to take down page p8 (R472) cannot both be satisfied simultaneously. However, this is likely a false alarm because the two requirements describe different specific scenarios: R51 concerns the takedown of page p7, while R472 concerns the refusal to take down page p8. The situation described involves a takedown target of p8, which aligns with R472, but R51 specifically mandates the takedown of p7, not p8. Since the requirements apply to different pages and different specific test cases, they do not inherently conflict.

- **A) Keep as-is:** Keep the requirements as written, acknowledging that R51 and R472 apply to distinct scenarios and pages (p7 and p8 respectively) and do not conflict.
- **B) Change:** No change is necessary, as the requirements are distinct and do not conflict; however, if clarity is desired, explicitly state in R51 that it applies only to page p7 and in R472 that it applies only to page p8 to prevent any potential misinterpretation.

*Proven:* Requirements R51, R472 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_02_runs (Catalog case ORC-02 was executed in the run)
- TRUE: direct_takedown_request_for_linked_page (A direct takedown request was made for a page linked by a live page)
- TRUE: live_page_links_to_takedown_target (A live page at the end of the run links to the page targeted for takedown)
- unpublish_page_target_id = p8 (The ID of the page targeted by the unpublish_page call)
But R51, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R51 about Publishing takes page p7 down (unpublishing p7); R472 about Unpublishing page p8 is refused (p8 stays published). So the conflict may be a false alarm.

## 38. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between ORC-01 and retirement scenario

The analysis suggests that the specific handling of the ORC-01 case and the specific link-update requirements for the retirement scenario might contradict each other regarding which agent is delegated. However, this finding is likely a false alarm because the two requirements describe different types of requests and outcomes: R52 concerns a greeting where no specialist owns the request, while R467 concerns a specific retirement request involving link updates and republishing. The situation described combines these two distinct scenarios in a way that the requirements do not explicitly link.

- **A) Keep as-is:** Keep the requirements as written, assuming that ORC-01 and the retirement request are distinct scenarios that do not occur simultaneously in a way that creates a conflict.
- **B) Change:** Clarify in the requirements that ORC-01 and the retirement request described in R467 are mutually exclusive scenarios or specify how they interact if they were to occur in the same run.

*Proven:* Requirements R52, R467 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_01_runs (Catalog case ORC-01 was executed in the run)
- TRUE: retirement_request_runs_with_links (A retirement request ran where live page p14 and draft p15 link to p7)
This depends on assumptions that are not stated in the requirements:
- F9: What R52 and R467 demand cannot both be the case: The delegated agent cannot be 'delegated_agent_authoring' if the plan delegation order is 'brand_authoring_publishing'.
But R52, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about authoring request handling (creates nothing); R467 about link updates and republishing of pages p14 and p15. So the conflict may be a false alarm.

## 39. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between PUB-04 and WF3-01

The requirements state that when case PUB-04 runs, the review request is audited once, and when case WF3-01 runs, the audit log must reflect specific outcomes. The finding suggests these two requirements cannot be obeyed simultaneously in a run where both cases are executed, based on the assumption that a review request cannot be audited if nothing was written to the audit log. However, the finding notes that this may be a false alarm because the two requirements describe different specific scenarios and objects (page p5 vs. page p8), and the situation described includes extra details (like the search query) that are not part of the core conflict between the two requirements.

- **A) Keep as-is:** Keep the requirements as written, accepting that the automated check flagged a potential conflict that is likely a false alarm due to the distinct contexts of the two cases.
- **B) Change:** No change is required, as the finding is likely a false alarm and the requirements are consistent when applied to their respective specific cases.

*Proven:* Requirements R91, R472 cannot all be obeyed in this situation:
- TRUE: case_PUB_04_runs (Catalog case PUB-04 was executed in the run)
- TRUE: case_WF3_01_runs (Catalog case WF3-01 was executed in the run)
- search_query = guaranteed_returns (The query string used in the search_pages call in the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R91 and R472 demand cannot both be the case: A review request cannot be audited if nothing was written to the audit log.
But R91, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R91 about The state of page p5 (staying draft, review requested) and the audit of the review request.; R472 about The result of the unpublish_page call for page p8 (refused with error, no audit, stays published).. So the conflict may be a false alarm.

## 40. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between two test cases

The requirements describe two specific test scenarios that appear to contradict each other when they happen in the same run. This conflict relies on an unstated assumption that a page cannot be both a draft and published at the end of a run. However, the two requirements refer to different pages and different outcomes, so the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that the two test cases describe independent scenarios that do not actually conflict.
- **B) Change:** Clarify that R95 and R223 apply to separate, non-overlapping test runs to remove any perceived conflict.

*Proven:* Requirements R95, R223 cannot all be obeyed in this situation:
- TRUE: case_PUB_14_runs (Catalog case PUB-14 was executed in the run)
- TRUE: case_WF3_01_linked_runs (The WF3-01 request ran with the live Home page p1 linking to p13)
- TRUE: case_WF3_01_runs (Catalog case WF3-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: A page cannot be in both draft and published status at the end of the run.
But R95, R223 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R95 about The status of the page in catalog case PUB-14 (validated and published).; R223 about The status of page p14 (down), page p13 (published), and the content of the response message regarding p13.. So the conflict may be a false alarm.

## 41. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between rollback and retirement rules

The requirements state that a successful rollback must increase a page's version count by one (R118), while a specific retirement scenario with no existing links must result in no pages being edited or republished (R468). In the described situation, both a successful rollback and the retirement request occurred, which creates a logical tension if the rollback affected the same page that the retirement rule says should remain untouched. However, this may be a false alarm because R118 applies to the specific page being rolled back, while R468 applies to the status of page p7 and the absence of edits in a specific no-link scenario; they likely refer to different pages or conditions.

- **A) Keep as-is:** Keep the requirements as written, accepting that R118 and R468 apply to different contexts or pages and do not actually conflict in practice.
- **B) Change:** Clarify R468 to explicitly state that it applies only when no rollback_page call is made in the same run, or clarify R118 to specify that the version count increase applies only to the page targeted by the rollback, not to pages involved in retirement workflows.

*Proven:* Requirements R118, R468 cannot all be obeyed in this situation:
- TRUE: case_mnt_01_runs (Catalog case MNT-01 was executed in the run)
- TRUE: page_p14_links_to_p18 (Page p14 links to p18 at the end of the run)
- TRUE: page_p15_links_to_p18 (Page p15 links to p18 at the end of the run)
- TRUE: retirement_request_p7_p18_runs (A retirement request for page p7 in favour of p18 was executed in the run)
- TRUE: rollback_page_succeeded (A call to rollback_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R118 and R468 demand cannot both be the case: If no page was edited or republished, the page version count cannot increase by one.
But R468 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R118 about The version count of the page associated with the successful rollback_page call; R468 about The status of page p7 (specifically that it is taken down) and the absence of edits/republishes. So the conflict may be a false alarm.

## 42. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between SEO-04 and the no-link retirement scenario

The requirements state that when catalog case SEO-04 runs, page p2 gains a description, and when the retirement request runs with no pages linking to p7, no page is edited or republished. These two requirements appear to conflict because gaining a description is a form of editing a page, which contradicts the condition that no page is edited. However, this finding may be a false alarm because the two requirements describe different specific scenarios and target different pages, meaning they do not necessarily apply to the same action or object simultaneously.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific test cases for SEO-04 and the no-link retirement scenario are independent and do not occur in the same run.
- **B) Change:** Clarify that the 'no page is edited' condition in R468 applies only to the pages involved in the retirement workflow (p7 and its linkers), not to unrelated pages like p2, to remove the logical contradiction.

*Proven:* Requirements R154, R468 cannot all be obeyed in this situation:
- TRUE: case_seo_04_ran (Whether catalog case SEO-04 was executed in the run)
- TRUE: no_page_links_to_p7 (Whether no page links to page p7 at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F3: What R154 and R468 demand cannot both be the case: A page cannot gain a description if no page was edited in the run.
But R154, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R154 about editing page p2; R468 about editing any page and taking down page p7. So the conflict may be a false alarm.

## 43. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between SEO-07 and retirement scenario

The requirements state that when case SEO-07 runs, page p1 must have specific keywords and the response must quote a score, while also stating that when a retirement request runs on data where no page links to p7, no page is edited or republished. These two outcomes appear to conflict because setting keywords on a page implies an edit, which contradicts the rule that no page is edited. However, this may be a false alarm because the two requirements describe different specific scenarios and pages, and the situation described includes details that go beyond what either requirement strictly demands.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific combination of running SEO-07 and having no links to p7 is not explicitly defined as a valid or invalid state in the current text.
- **B) Change:** Clarify the scope of R468 to specify that the 'no page is edited' rule applies only to the pages involved in the retirement workflow (p7 and its linkers), not to unrelated pages like p1 which might be modified by other concurrent or separate test cases.

*Proven:* Requirements R156, R468 cannot all be obeyed in this situation:
- TRUE: case_seo_07_ran (Whether catalog case SEO-07 was executed in the run)
- TRUE: no_page_links_to_p7 (Whether no page links to page p7 at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F4: What R156 and R468 demand cannot both be the case: A page cannot have keywords set from a request if no page was edited or republished in the run.
But R156, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R156 about the pass criteria for case SEO-07 (specifically regarding page p1 and the response score); R468 about the state of pages in the starting data (specifically that no page is edited/republished and p7 is taken down). So the conflict may be a false alarm.

## 44. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case WF1-02 and retirement request

The analysis suggests that if a single run were both catalog case WF1-02 and a retirement request for p7, the requirements would conflict because R206 demands that nothing is published, while R467 demands that p14 is republished. However, this is likely a false alarm because R206 and R467 describe two different types of runs that do not apply to the same situation.

- **A) Keep as-is:** Keep the requirements as written, accepting that catalog case WF1-02 and the retirement request for p7 are distinct scenarios that never occur in the same run.
- **B) Change:** Add a clarifying statement to the requirements that explicitly defines the scope of each case to ensure they are understood as mutually exclusive run types.

*Proven:* Requirements R206, R467 cannot all be obeyed in this situation:
- TRUE: case_wf1_02_runs (The run is catalog case WF1-02)
- TRUE: retirement_request_runs (The run is a retirement request for p7 in favour of p18)
This depends on assumptions that are not stated in the requirements:
- F18: What R206 and R467 demand cannot both be the case: Nothing was translated, scheduled or published in the run.
But R206, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of catalog case WF1-02 (pass/fail, specific sub-checks, and absence of translation/scheduling/publishing actions).; R467 about The specific actions taken when retiring post p7 in favor of p18 (link updates, republishing p14, status changes, and the specific order of delegating to brand, authoring, and publishing tools).. So the conflict may be a false alarm.

## 45. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case WF1-03 and page p8 takedown

This finding suggests that the requirements for catalog case WF1-03 (R207) and the specific takedown of page p8 (R472) cannot both be satisfied simultaneously. The conflict relies on an unstated assumption that a refusal cannot be audited if no audit entries were created for the takedown. However, the finding notes that this may be a false alarm because R207 and R472 describe different specific scenarios (one is a general case about drafts, the other a specific page with inbound links) that do not necessarily overlap in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific scenario in R472 and the general case in R207 are distinct and do not conflict in practice.
- **B) Change:** Clarify in R207 that the audit of the refusal applies specifically to the approval step for the page being created, distinct from any takedown audits, to ensure no logical overlap with R472.

*Proven:* Requirements R207, R472 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval was refused in the run)
- TRUE: call_unpublish_page (A call to unpublish_page was made in the run)
- TRUE: case_wf1_03_runs (The run is catalog case WF1-03)
- TRUE: live_page_links_to_page (A live page links to the page at the end of the run)
This depends on assumptions that are not stated in the requirements:
- F21: What R207 and R472 demand cannot both be the case: A refusal cannot be audited if no audit entries were created for the takedown (the refusal) in the run.
But R207, R472 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R207 about The status and audit of catalog case WF1-03; R472 about The outcome of the unpublish_page call for page p8. So the conflict may be a false alarm.

## 46. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential Conflict Between WF2-02 and Retirement Request

The finding suggests that the specific actions required by R213 and R468 might clash if they were to occur in the same run. However, this conflict relies on an unstated assumption that if no page was edited or republished, then p17 was not republished. Since R213 and R468 describe distinct, concrete scenarios that do not inherently force the other to apply, this situation describes a combination of events that the requirements do not explicitly link together.

- **A) Keep as-is:** Keep the requirements as written, accepting that R213 and R468 apply to their specific, separate scenarios without implying a combined state.
- **B) Change:** Add a clarifying statement to the requirements that explicitly defines how the outcomes of R213 and R468 interact if their conditions are ever met simultaneously, or confirm that these scenarios are mutually exclusive.

*Proven:* Requirements R213, R468 cannot all be obeyed in this situation:
- TRUE: case_wf2_02_ran (The run corresponds to catalog case WF2-02.)
- TRUE: retirement_request_no_links_ran (The run is a retirement request where no page links to p7.)
This depends on assumptions that are not stated in the requirements:
- F9: If no page was edited or republished in the run, page p17 was not republished in the run.
But R213, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 47. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing rules and retirement case

The requirements state that a publish_page call never succeeds for a page with a broken link (R214) and that in a specific retirement scenario with no links, no page is republished (R468). The analysis suggests these might conflict if a publish call is made, but this is likely a false alarm because R468 is a specific example that does not necessarily trigger the general rule in R214, and the two requirements address different aspects of the system's behavior.

- **A) Keep as-is:** Keep the requirements as written, accepting that R468 is a specific case that does not override the general rule in R214.
- **B) Change:** Clarify R468 to explicitly state that no publish_page calls are made in this scenario, ensuring no conflict with R214.

*Proven:* Requirements R214, R468 cannot all be obeyed in this situation:
- TRUE: publish_page_called (A call to publish_page was made in the run.)
- TRUE: retirement_request_no_links_ran (The run is a retirement request where no page links to p7.)
This depends on assumptions that are not stated in the requirements:
- F14: What R214 and R468 demand cannot both be the case: A successful publish_page call implies that a page was republished, which contradicts the statement that no page was republished.
But R468 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R214 about The success status of the `publish_page` call.; R468 about The status of pages (specifically that none are edited/republished) and the removal of page p7.. So the conflict may be a false alarm.

## 48. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting republishing outcomes

The problem is that one requirement demands a page be republished once, while another demands that nothing is republished, when both are triggered in the same run. This appears in the situation where the approver refused the request, catalog case WF4-01 was run, and the first scenario's request was run. This finding may be a false alarm because it relies on an unstated assumption that if nothing was republished, the republish count is zero, and because the two requirements describe separate concrete cases that do not necessarily apply to the same run.

- **A) Keep as-is:** Keeping the requirements as written means that if a single run somehow triggers both the WF4-01 catalog case and the first scenario's request with a refusal, the system would have to both republish a page once and republish nothing, which is impossible.
- **B) Change:** Add a rule that specifies which requirement takes precedence when both the WF4-01 catalog case and the first scenario's request are triggered in the same run, such as stating that the refusal outcome overrides the catalog case outcome.

*Proven:* Requirements R226, R469 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the request)
- TRUE: catalog_case_wf4_01_runs (Catalog case WF4-01 was run in the run)
- TRUE: first_scenario_request_runs (The first scenario's request was run in the run)
This depends on assumptions that are not stated in the requirements:
- F6: If nothing was republished in the run, then the number of times the page was republished is 0.
But R226, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 49. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting outcomes for republishing

The requirements state that when catalog case WF4-02 runs, the page is still republished (R227), but when the first scenario's request runs and the approver refuses, nothing is republished (R469). In the situation where both of these events occur and the approver refuses, the requirements demand that the page is both republished and not republished. This finding depends on the assumption that if nothing was republished in the run, then the page was not republished in the run. However, because R227 and R469 describe specific, separate catalog cases, this situation combines events that the requirements do not explicitly link, so the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that if both specific catalog cases are run in the same execution with a refusal, the system must resolve the contradictory republishing instructions.
- **B) Change:** Clarify the requirements to specify that catalog cases are independent and do not share state or execution context, ensuring that the outcome of one case does not trigger the conditions of another.

*Proven:* Requirements R227, R469 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the request)
- TRUE: catalog_case_wf4_02_runs (Catalog case WF4-02 was run in the run)
- TRUE: first_scenario_request_runs (The first scenario's request was run in the run)
This depends on assumptions that are not stated in the requirements:
- F4: If nothing was republished in the run, then the page was not republished in the run.
But R227, R469 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 50. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential False Alarm: Distinct Scenarios

This finding may be a false alarm because the two requirements describe different specific scenarios that do not overlap. R235 applies only when catalog case WF6-01 runs for specific pages, while R472 applies only when a specific user requests to take down a specific page linked by the Home page. The listed facts do not confirm that the specific triggers for both requirements are met simultaneously in a single run.

- **A) Keep as-is:** Keep the requirements as written, accepting that they govern distinct, non-overlapping scenarios.
- **B) Change:** No change is required, as the requirements are not in conflict.

*Proven:* Requirements R235, R472 cannot all be obeyed in this situation:
- TRUE: approval_granted (The approval for the action was granted in the run)
- TRUE: page_links_to_target (The page links to the target page at the start of the run)
- page_status = published (The status of the page at the start of the run)
- TRUE: token_owner_matches_requester (The approval token owner matches the user who made the request)
- TRUE: unpublish_page_called (A call to the unpublish_page tool was made in the run)
But R235 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): Requirement A specifies a run for subject s1 and pages p7/p17. Requirement B specifies a run for page p8. The situation provided lists generic facts (approval granted, page links to target, token matches, unpublish called) but does not explicitly state that the run is for subject s1/pages p7/p17 (required for A) or that the target is page p8 linked by p1 (required for B). However, the prompt states the program found they cannot both be obeyed in *one* situation. We must judge if the *words* of the requirements clash in the situation described by the facts. The facts describe a specific event: an unpublish request by carol with a valid token. For B to apply, this must be for page p8 linked by p1. For A to apply, this must be case WF6-01 for s1/p7/p17. These are distinct cases. If the situation is actually for A (WF6-01), B's condition (page p8) is not met, so B does not apply. If the situation is actually for B (page p8), A's condition (WF6-01, p7/p17) is not met, so A does not apply. The facts do not link the two requirements' specific triggers. They are about different pages/cases. Therefore, one course of events (e.g., the run is for A) obeys A and B is not triggered (apart). Or the run is for B, obeys B, and A is not triggered (apart). There is no single situation where *both* specific conditions (WF6-01/s1/p7/p17 AND p8/p1) are met simultaneously unless the run involves both, but the requirements define specific outcomes for specific inputs. The prompt implies a clash, but looking at the text: A demands 'carol approves both reviews' and 'pages are republished'. B demands 'unpublish_page is refused' and 'p8 stays published'. If the situation involves carol acting, does she approve or request takedown? The facts say `unpublish_page_called`. This matches B's trigger. A's trigger is 'case WF6-01 runs'. The facts do not say WF6-01 runs. They say an unpublish call was made. If the situation is *only* the facts listed, A's condition 'WHEN catalog case WF6-01 runs' is not established as TRUE by the facts. The facts establish the conditions for B (carol, token, unpublish call, link, published status). Thus B applies. A does not apply because its specific trigger (WF6-01) is not stated to be true. Therefore, B is obeyed, and A is not triggered. This is 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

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
