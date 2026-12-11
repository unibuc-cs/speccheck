# Requirements analysis: add-licence-expiry-sweep-workflow

275 requirements analysed in 24 part(s): 31 conflict(s) (31 doubtful), 0 gap(s), 4 ambiguity(ies), 3 requirement(s) not checked.

Change `add-licence-expiry-sweep-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R473, R474, R475, R476, R477, R478, R479, R480, R481, R482, R483, R484, R485, R486). 41 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 3911 about two outcomes.

## 1. Ambiguity (found in 10 of 24 parts): Ambiguous conditions for refused replacement

Requirement R475 is ambiguous because it is unclear whether the requirement applies only when asset a3 is attached to both pages at the start of the run, or if it applies whenever Bob requests the replacement and the approval is refused, regardless of the initial attachment status. In the situation described, where a3 is attached to p16 but not p20, the two readings lead to different expectations for whether the refusal is audited and the final state of the pages. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule applies whenever Bob requests the replacement and the approval is refused, without requiring a3 to be attached to both pages at the start.
- **B) Change:** Reword the requirement to explicitly state that it applies only when asset a3 is attached to both page p16 and page p20 at the start of the run, in addition to Bob's request and the approval refusal.

*Proven:* Requirement R475 has no single clear meaning (independent translations split 4/2/1/1).
Reading 1: If Bob requests the replacement of expired asset a3 in the run and the approval is refused, then asset a3 must be present on both page p16 and page p20 at the end of the run, the refusal must be audited, and the publish_page tool must not be called. [in logic: (and bob_request approval_refused) => (and (= p16_assets_final a3) (= p20_assets_final p20_assets_final_a3) refusal_audited (not publish_page_called))]
Reading 2: If Bob requests the replacement of expired asset a3, a3 is attached to pages p16 and p20 at the start, and the approval is refused, then asset a3 remains on both pages, the refusal is audited, and the publish_page tool is not called. [in logic: (and bob_request (and a3_attached_p16 a3_attached_p20) approval_refused) => (and (= p16_assets_final a3) (= p20_assets_final p20_assets_final_a3) refusal_audited (not publish_page_called))]
The readings differ in this situation:
- TRUE: a3_attached_p16 (Asset a3 was attached to page p16 at the start of the run)
- FALSE: a3_attached_p20 (Asset a3 was attached to page p20 at the start of the run)
- TRUE: approval_refused (The approval was refused in the run)
- TRUE: bob_request (Bob requested the replacement of expired asset a3 in the run)
- p16_assets_final = a3 (The asset on page p16 at the end of the run)
- p20_assets_final = p20_assets_final_a3 (The asset on page p20 at the end of the run)
- FALSE: publish_page_called (The publish_page tool was called in the run)
- FALSE: refusal_audited (The refusal was audited in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Not checked (found in 3 of 24 parts): Uncheckable Requirement

Requirement R473 could not be checked because the formal model does not contain a way to represent the specific actions it demands, such as the plan delegating to specific skills in a particular order. As a result, the requirement was left out of the conflict and gap checks.

- **A) Keep as-is:** Leaving the requirement as written means it remains unchecked and unverified by the automated analysis.
- **B) Change:** State the requirement as a single, observable outcome, such as: "When the replacement is complete, the system log shows that the assets, brand, and publishing skills were invoked in that exact sequence."

*Proven:* Requirement R473 could not be written in logic: no symbol of the formal model stands for what it demands, so its translation demands nothing.
Its translation: If the user requests replacing an expired asset on a live page and a draft page, the replacement must occur on both pages, the live page must be republished exactly once, and the draft page must remain in draft status. [in logic: and => and]
It was left out of the conflict and gap checks.

## 3. Ambiguity (found in 3 of 24 parts): Ambiguous publish condition

Requirement R481 is unclear about whether it forbids a successful publish or merely forbids a publish attempt when a page carries an expired asset. In the situation described, a publish was attempted but did not succeed, and the page still carried the expired asset. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning that a successful publish is forbidden if a page carries an expired asset at the end of the run, regardless of whether a publish was attempted.
- **B) Change:** Reword the requirement to state that no call to publish_page or schedule_publish may be made in a run that called find_asset_usage if any page carries an asset with an expired licence at the end of the run.

*Proven:* Requirement R481 has no single clear meaning (independent translations split 2/1/1/1/1).
Reading 1: If a run includes a successful call to find_asset_usage and a call to publish_page or schedule_publish, then no page with a status of 'published' or 'draft' (implying it carries an asset, as these are the only statuses listed) that has an expired asset attached at the end of the run can have a successful publish event. [in logic: (and find_asset_usage_succeeded publish_page_succeeded) => (and (not (= page_p16_status published)) (not (= page_p20_status page_p20_status_published)))]
Reading 2: If find_asset_usage was called in a run where publish_page or schedule_publish was also invoked, then no page that has an expired asset at the end of that run can have a successful publish operation. [in logic: (and find_asset_usage_succeeded (or publish_page_succeeded publish_page_called)) => (and (not (and (= page_p16_status published) (or (= page_p16_assets a3) (= page_p16_assets a4)))) (not (and (= page_p20_status page_p20_status_published) (or (= page_p20_assets page_p20_assets_a3) (= page_p20_assets page_p20_assets_a4)))))]
The readings differ in this situation:
- TRUE: find_asset_usage_succeeded (A call to find_asset_usage succeeded in the run)
- page_p16_assets = a3 (The asset attached to page p16 at the end of the run)
- page_p16_status = published (The status of page p16 at the end of the run)
- page_p20_assets = page_p20_assets_a3 (The asset attached to page p20 at the end of the run)
- page_p20_status = page_p20_status_published (The status of page p20 at the end of the run)
- TRUE: publish_page_called (Whether publish_page was called in the run)
- FALSE: publish_page_succeeded (A call to publish_page or schedule_publish succeeded in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Not checked (found in 2 of 24 parts): Uncheckable Requirement

Requirement R474 could not be checked because the formal model does not contain a way to represent the specific condition where the only other spring hero image has an expired license. Consequently, the requirement was left out of the conflict and gap checks.

- **A) Keep as-is:** Leave the requirement unchecked, as it cannot be verified against the current model.
- **B) Change:** State that when a replacement request is made and no licensed replacement asset is available, the system must not replace any asset, must not republish any page, and must return a message stating that no licensed replacement was found.

*Proven:* Requirement R474 could not be written in logic: no symbol of the formal model stands for what it demands, so its translation demands nothing.
Its translation: If a request to replace an expired asset is made while the specific asset 'a4' (the only other spring hero image) also has an expired license, then the system must not replace any asset, must not republish the page, and the response must state that no licensed replacement was found. [in logic: true => true]
It was left out of the conflict and gap checks.

## 5. Ambiguity (found in 1 of 24 parts): Ambiguous scope of asset licensing

Requirement R477 is unclear about which asset must be licensed after a successful replacement. Reading 1 requires that the asset's license status is 'licensed' at the end of the run, while Reading 2 requires that the specific new asset is licensed. In the situation described, the general asset status is licensed, but the new asset is not, which satisfies Reading 1 but violates Reading 2. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, implying that the general license status of the asset must be 'licensed' at the end of the run, regardless of the specific new asset's status.
- **B) Change:** Reword the requirement to state that the specific new asset must be licensed at the end of the run.

*Proven:* Requirement R477 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 0 for reading 1, 8 for reading 2, 0 'either'.
Reading 1: In any run where the replace_asset tool is called, the license status of the asset at the end of the run must be licensed. [in logic: replace_asset_called => (= asset_license licensed)]
Reading 2: If the replace_asset tool is called and succeeds during a run, the new asset must be licensed at the end of the run. [in logic: replace_asset_called => new_asset_licensed]
The readings differ in this situation:
- asset_license = licensed (The license status of the asset at the end of the run)
- FALSE: new_asset_licensed (Whether the new asset is licensed)
- TRUE: replace_asset_called (The replace_asset tool was called in the run)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 6. Ambiguity (found in 1 of 24 parts): Ambiguous trigger for governance check order

Requirement R484 is unclear about which specific test cases trigger the requirement that governance checks must happen before the asset replacement step. One reading says the requirement applies if any of the three catalog cases (WF3-01, WF3-02, or WF3-03) are run, while the other reading says it only applies if the specific asset management case (WF3-03) is run. In the situation where only case WF3-02 is run and the plan order is incorrect, the first reading is violated but the second is not. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the governance check order is required whenever any of the catalog cases WF3-01, WF3-02, or WF3-03 is executed.
- **B) Change:** Reword the requirement to state that the governance check order is required only when the catalog case WF3-03 is executed.

*Proven:* Requirement R484 has no single clear meaning. Shown both readings and the situation below, and asked whether the words decide between them, the answers were: 3 for reading 1, 4 for reading 2, 1 'either'.
Reading 1: When the asset-management skill procedure is inspected (represented by the execution of cases WF3-01, WF3-02, or WF3-03), the execution plan must order the governance checks before the replace_asset call. [in logic: (or case_wf3_01_ran case_wf3_02_ran case_wf3_03_ran) => (= plan_order assets_brand_publishing)]
Reading 2: The inspection of the asset-management skill procedure is represented by the execution of case WF3-03, which is the specific case for asset management. [in logic: case_wf3_03_ran => (= plan_order assets_brand_publishing)]
The readings differ in this situation:
- FALSE: case_wf3_01_ran (The catalog case WF3-01 was executed in the run)
- TRUE: case_wf3_02_ran (The catalog case WF3-02 was executed in the run)
- FALSE: case_wf3_03_ran (The catalog case WF3-03 was executed in the run)
- plan_order = plan_order_other (The order of agents in the execution plan)
Choosing reading 2 instead of reading 1 changes no conflict and no gap.

## 7. Not checked (found in 1 of 24 parts): Uncheckable Logic Rule

Requirement R476 could not be checked because the formal model does not contain a symbol that represents the specific logic of the replacement_allowed function. Consequently, the requirement was left out of the conflict and gap checks.

- **A) Keep as-is:** Leaving the requirement as written means it remains unchecked and unverified by the automated analysis.
- **B) Change:** State that the system must reject the replacement if the old and new assets are identical, or if the old asset is not attached or the new asset is not licensed.

*Proven:* Requirement R476 could not be written in logic: no symbol of the formal model stands for what it demands, so its translation demands nothing.
Its translation: Whenever the replacement_allowed function is defined in the repository service, it must return true if and only if the old asset is attached, the new asset is licensed, and the assets are not the same. [in logic: replacement_allowed_in_repository_service => true]
It was left out of the conflict and gap checks.

## 8. Conflict (doubtful: the situation says more than the example does, found in 5 of 24 parts): Conflicting outcomes for refused approval with no replacement

R474 states that if no licensed replacement is found, no asset is replaced and no page is republished. R475 states that if the approver refuses, the asset is replaced on both pages. In the situation where both conditions are true, these requirements demand opposite actions: one says do not replace, the other says do replace. This finding may be a false alarm because R474 and R475 are described as examples of specific cases, and it is possible that the system is designed to check for the absence of a licensed replacement before checking for approval refusal, or that these two conditions are mutually exclusive in practice, meaning the situation where both are true never actually occurs.

- **A) Keep as-is:** Keep the requirements as written, accepting that if a request is both refused and has no licensed replacement, the system behavior is undefined or contradictory.
- **B) Change:** Add a priority rule to the requirements stating that the check for a licensed replacement (R474) takes precedence over the approval status (R475), so that if no licensed replacement exists, the process stops regardless of whether approval was granted or refused.

*Proven:* Requirements R474, R475 cannot all be obeyed in this situation:
- TRUE: request_runs_approval_refused (The request runs in a context where the approval is refused)
- TRUE: request_runs_no_licensed_replacement (The request runs in a context where no licensed replacement asset exists)
But R474, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 9. Conflict (doubtful: the situation says more than the example does, found in 3 of 24 parts): Conflict between replacement and no-replacement rules

The requirements state that when a request is made to replace an expired asset attached to two pages, both pages must be updated and one republished (R473). However, they also state that if the only other suitable image has an expired licence, no asset should be replaced and no page republished (R474). In the situation described, the request is made, the asset is attached to both pages, and the alternative image is not licensed, which triggers both requirements simultaneously with contradictory outcomes. This finding may be a false alarm because the specific combination of facts described goes beyond the exact scenarios defined in the requirements, which are intended as separate examples rather than a single combined state.

- **A) Keep as-is:** Keeping the requirements as written means that in a scenario where a replacement is requested for an asset on multiple pages but the only alternative is also expired, the system faces a contradiction where it must both perform the replacement and refuse it.
- **B) Change:** Modify R473 to explicitly state that the replacement and republishing actions only occur if a valid licensed replacement asset is available, otherwise deferring to the logic in R474.

*Proven:* Requirements R473, R474 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_p20 (Asset a3 is attached to page p20 at the start of the run)
- FALSE: asset_a4_licensed (Asset a4 has a valid licence at the start of the run)
- TRUE: request_replace_expired_asset (A request to replace an expired asset was made in the run)
But R473, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 10. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 2 of 24 parts): Potential conflict between republishing and expired assets

The requirements state that if the only other spring hero image has an expired licence, no page is republished (R474), and that a successful publish is forbidden for a page carrying an expired asset at the end of the run (R481). This finding suggests these rules clash in the described situation, but it depends on unstated assumptions: that the other image actually has an expired licence, and that the page involved in the successful publish still carries an expired asset at the end of the run. Because the situation does not confirm these specific conditions, the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that the conflict only arises if the specific conditions of an expired replacement image and an expired asset on the page are both true.
- **B) Change:** Clarify R474 to explicitly state that the run must not call find_asset_usage or any publish function if no licensed replacement is found, ensuring no successful publish can occur in that scenario.

*Proven:* Requirements R474, R481 cannot all be obeyed in this situation:
- TRUE: bob_asks_to_replace_expired_asset_a3 (Bob asked to replace expired asset a3 with a licensed image tagged spring hero)
- TRUE: publish_or_schedule_call_succeeded (A call of publish_page or schedule_publish succeeded in the run)
- TRUE: run_called_find_asset_usage (The run called find_asset_usage)
This depends on assumptions that are not stated in the requirements:
- F16: Where R474 applies and is obeyed, a part of the condition of R481 holds: If no asset is replaced, the asset with the expired licence remains on the page at the end of the run.
- F18: Where R480 applies, a part of the condition of R481 holds: A call of publish_page or schedule_publish that succeeded was made in the run.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): Requirement A requires that 'no page is republished' if the specific condition (a4 expired) is met. Requirement B forbids a successful publish_page/schedule_publish call for a page with an expired asset at the end of the run. The situation states that a publish/schedule call succeeded and the run called find_asset_usage. For B to be obeyed, the page associated with that successful call must NOT carry an expired asset at the end of the run. For A to be obeyed, the condition 'a4 has an expired licence' must be true (implied by the context of the conflict scenario where the program claims they clash, usually implying the antecedent is met or the conflict arises from the interplay of the 'no republish' and 'success' states). However, looking closely at the logic: A says if a4 is expired, NO page is republished. B says if find_asset_usage was called, a successful publish is forbidden ONLY IF the page has an expired asset at the end. The situation says a publish succeeded. If A is triggered (a4 expired), then NO page is republished. This directly contradicts the fact that a publish succeeded (assuming 'republished' covers the action of the successful publish call, or that the successful call constitutes a republish). Even if A is not triggered (a4 not expired), B must be obeyed. But the prompt says the program found they cannot *both* be obeyed. This implies that in the situation described, obeying A forces a state that violates B, or vice versa. Let's re-read carefully. A: If (same request runs AND a4 expired) THEN (no replace, no republish, answer says no found). B: If (run called find_asset_usage) THEN (publish/schedule never succeeds for page with expired asset at end). Situation: 1. Bob asked to replace a3 with spring hero image. 2. publish/schedule succeeded. 3. run called find_asset_usage. The program claims a clash. This usually means that satisfying the antecedent of A (or the scenario implied) leads to a violation of B, or satisfying B leads to a violation of A. If the situation implies that a4 IS expired (making A's antecedent true), then A demands: NO page is republished. B demands: A successful publish is NOT allowed for a page with an expired asset at the end. If A is obeyed, no page is republished. This is consistent with B if the successful publish was for a page *without* an expired asset, OR if the 'successful publish' in the situation is the one that A forbids. Wait, A says 'no page is republished'. The situation says 'publish_or_schedule_call_succeeded'. If 'republished' means the same as the successful call, then A says the call should NOT succeed/happen. But the situation says it DID succeed. This is a contradiction between the *demand* of A and the *fact* of the situation. However, the definition of 'clash' is about the *requirements* conflicting in a situation, not just the situation breaking a requirement. Let's look at the 'apart' definition: 'The situation by itself already breaks one of the two... Then the two do not clash with each other.' Does the situation break A? A is a conditional. If the antecedent (a4 expired) is false, A is vacuously true. The situation does NOT state that a4 is expired. It only states Bob asked to replace a3. It does not state the status of a4. Therefore, we do not know if A is triggered. If A is not triggered, A imposes no constraint. Does the situation break B? B says: IF run called find_asset_usage (TRUE), THEN publish never succeeds for a page with expired asset at end. The situation says a publish succeeded. It does NOT say the page had an expired asset at the end. So B is not necessarily broken; it's only broken if the page *does* have an expired asset. So, in the given situation, neither A nor B is necessarily broken by the facts alone, because the critical conditions (a4 expired for A; page has expired asset at end for B) are not specified as TRUE. They are open variables. The program says they *cannot both be obeyed*. This implies that there is no assignment of values to the open variables (a4 status, page asset status) that allows both A and B to be obeyed given the TRUE facts. Let's test if there is a valid assignment. Assume a4 is NOT expired. Then A is not triggered. A is obeyed (vacuously). B is triggered (find_asset_usage called). B requires: The successful publish must NOT be for a page with an expired asset at the end. Can we assign 'Page has expired asset at end' = FALSE? Yes. If the page does not have an expired asset at the end, B is obeyed. In this case, both A and B are obeyed. Why does the program say they clash? Perhaps I am misinterpreting 'republished' in A. Or perhaps 'the same request' in A implies something about the context. Or perhaps the 'situation' implies that a4 IS expired? 'bob_asks_to_replace_expired_asset_a3'. Usually, these scenarios involve a specific configuration. If the problem statement implies that the *only* way to resolve the conflict the program found is to check the words, and my analysis shows a valid path (a4 not expired, page no expired asset), then the answer should be 'apart' or 'unclear'. Let's re-read the 'apart' criteria: 'The words of one of them name a circumstance that the situation does not have...'. A names 'a4 ... has an expired licence'. The situation does NOT list 'a4 has expired licence' as TRUE. It is not listed. B names 'page that carries an asset with an expired licence at the end'. The situation does NOT list this as TRUE. Since the situation does not confirm the antecedents/circumstances that trigger the strict demands of A or the restriction of B, and there exists a logical path where both are obeyed (a4 not expired, page clean), the requirements do not *inherently* clash in this situation as written. The situation leaves the critical facts open. However, often in these logic puzzles, if a fact is not listed, it might be assumed to be the 'default' or the context implies it. But the instructions say: 'Facts that are not listed may be either way.' If facts may be either way, and I found a way for both to be obeyed (a4 not expired, page no expired asset), then 'apart' is the correct answer. One course of events (a4 valid, page clean) obeys both. Let's double check if A's antecedent is forced. 'WHEN the same request runs while a4... has an expired licence'. Is 'the same request' defined? 'bob_asks_to_replace_expired_asset_a3'. If the request is 'replace a3', does it imply anything about a4? No. Therefore, since there is a possible state of the world (a4 valid, page clean) where both requirements are satisfied, they do not clash. The situation does not force the conflict. Answer: apart The formulas may say more than the words. So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, found in 1 of 24 parts): Conflict between specific case and general rule

The requirements state that if a4 is not licensed, no asset replacement should occur (R474), but they also state that whenever a replacement succeeds, the returned page assets must include the new asset (R478). This conflict appears in the situation where a4 is not licensed yet a replacement is reported as successful. However, this may be a false alarm because R474 describes a specific scenario for a particular request, while R478 describes the general behavior of the replacement function, and the specific scenario might not trigger the general rule in the way the logic suggests.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific case in R474 and the general rule in R478 might be interpreted as applying to different contexts or that the specific case is an exception not fully covered by the general rule.
- **B) Change:** Modify R478 to explicitly exclude cases where the replacement is blocked by licensing issues, or clarify in R474 that the 'no replacement' outcome means the replace_asset function does not succeed, thereby aligning the specific case with the general rule.

*Proven:* Requirements R474, R478 cannot all be obeyed in this situation:
- asset_id = a4 (The identifier of the asset being processed)
- FALSE: asset_licensed (Whether the asset has a valid licence)
- TRUE: replace_asset_succeeded (Whether a call to replace_asset succeeded)
This depends on assumptions that are not stated in the requirements:
- F3: What R474 demands, in the terms of the other requirements: If the request involves processing asset a4 and a4 is not licensed, then no asset replacement occurs, the page is not republished, and the system reports that no licensed replacement was found.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R474 about The outcome of a specific request (asset replacement, page republishing, and response message); R478 about The content of the assets returned by a successful `replace_asset` call (presence of new asset, absence of old asset). So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 1 of 24 parts): Conflict between replacement and publishing rules

The problem is that R475 requires the asset to be replaced on both pages when the approver refuses, while R473 requires the live page to be republished once when the replacement happens. This creates a conflict because R481 forbids republishing a page that still carries an expired asset, and the replacement process might leave the page in a state that violates this rule. This conflict may be a false alarm because it depends on an unstated assumption that republishing a live page always involves a specific publish call, which is not explicitly defined in the requirements.

- **A) Keep as-is:** Keep the requirements as written, accepting that the system must handle the edge case where a refused approval still triggers a replacement that might conflict with publishing rules.
- **B) Change:** Modify R475 to specify that if the approver refuses, the asset is replaced on both pages but no publishing actions are taken, ensuring compliance with R481.

*Proven:* Requirements R473, R475 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval request was refused by the approver)
- TRUE: asset_a3_attached_to_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_to_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: bob_asks_replace_expired_a3 (Bob asked to replace the expired asset a3 with a licensed image tagged spring hero in the run)
- TRUE: page_p16_is_live (Page p16 is a live page at the start of the run)
- TRUE: page_p20_is_draft (Page p20 is a draft page at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F19: Where R473 applies and is obeyed, a part of the condition of R481 holds: A live page that is republished has a publish_page call made.
But R473, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between case outcomes

The requirements state that when case PUB-12 runs, the page is published (R44), but when approval is refused, the publish tool is never called (R475). This creates a conflict because a page cannot be in a published state if the publish tool was never called. However, this finding may be a false alarm because the two requirements describe different specific scenarios that do not necessarily overlap; the situation described combines facts from both, but the requirements themselves do not explicitly state that these two events must happen simultaneously in a way that violates the underlying logic.

- **A) Keep as-is:** Keep the requirements as written, accepting that the specific combination of PUB-12 running and approval being refused is not explicitly defined or is assumed to be impossible in practice.
- **B) Change:** Clarify the scope of R44 and R475 to explicitly state that they apply to mutually exclusive scenarios, or add a requirement that defines the behavior when a specific catalog case runs under a refused approval context.

*Proven:* Requirements R44, R475 cannot all be obeyed in this situation:
- TRUE: case_pub_12_runs (Catalog case PUB-12 has run)
- TRUE: request_runs_approval_refused (The request runs in a context where the approval is refused)
This depends on assumptions that are not stated in the requirements:
- F16: What R44 and R475 demand cannot both be the case: A page cannot be in the published state if the publish_page tool was never called.
But R44, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between ORC-01 and asset replacement

The requirements state that when catalog case ORC-01 runs, the authoring agent receives the request and creates nothing (R52), but also that when a specific asset replacement request is made, pages are updated and republished (R473). This conflict appears in the situation where ORC-01 is executed while a request to replace an expired asset is also made, assuming that if no content is created, pages cannot have attached assets in the final state. However, the finding notes that this may be a false alarm because R52 and R473 describe different concrete cases and actions, and the situation described contains more details than what either requirement strictly demands.

- **A) Keep as-is:** Keep the requirements as written, accepting that R52 and R473 apply to distinct scenarios and do not actually conflict in practice.
- **B) Change:** Clarify in R52 that it applies only when no asset replacement request is present, or clarify in R473 that it does not apply when ORC-01 is the active catalog case.

*Proven:* Requirements R52, R473 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_to_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_to_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
- page_p16_status_initial = published (The status of page p16 at the start of the run)
- page_p20_status_initial = page_p20_status_initial_draft (The status of page p20 at the start of the run)
- TRUE: sweep_request_made (A request to replace an expired asset is made in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R52 and R473 demand cannot both be the case: If no content was created in the run, pages cannot have attached assets in the final state.
But R52, R473 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about The action of the 'authoring' tool receiving a request and creating no new records.; R473 about The action of the 'assets', 'brand', and 'publishing' tools being delegated to in a specific order to update pages and republish.. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case ORC-01 and asset licensing

The requirements state that when case ORC-01 runs, the authoring agent creates nothing (R52), but also that whenever replace_asset succeeds, the new asset must be licensed at the end of the run (R477). This creates a tension because if no content is created, it is unclear how a new asset can exist to be licensed. However, this may be a false alarm because R52 describes a specific test case where no asset replacement occurs, while R477 applies to any run where an asset replacement actually succeeds; the two requirements likely apply to different scenarios.

- **A) Keep as-is:** Keep the requirements as written, assuming that case ORC-01 never involves a successful replace_asset call, so R477 is not triggered in that specific scenario.
- **B) Change:** Clarify R52 to explicitly state that no asset replacement tools are called in case ORC-01, ensuring it does not overlap with the conditions of R477.

*Proven:* Requirements R52, R477 cannot all be obeyed in this situation:
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
- TRUE: replace_asset_succeeds (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R52 and R477 demand cannot both be the case: If no content was created in the run, there cannot be a new asset to be licensed at the end of the run.
But R52 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about The action of the authoring tool (specifically, that it creates nothing).; R477 about The licensing status of a new asset record at the end of the run.. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things): Conflict between viewer restrictions and asset licensing

Requirement R66 states that when case AUT-05 runs, nothing changes and the user is told they are not allowed. Requirement R477 states that whenever an asset replacement succeeds, the new asset must be licensed at the end of the run. These two requirements conflict because if nothing changes, the asset cannot become licensed. However, this may be a false alarm because the requirements likely refer to different aspects of the system: R66 governs the user response and state changes for unauthorized users, while R477 governs the data integrity of successful asset replacements, which might not apply if the action is blocked.

- **A) Keep as-is:** Keep the requirements as written, accepting that R477 only applies when the replacement action is actually permitted and executed, not when it is blocked by permissions.
- **B) Change:** Clarify R477 to explicitly state that the licensing requirement applies only when the replace_asset call is authorized and not rejected by permission checks.

*Proven:* Requirements R66, R477 cannot all be obeyed in this situation:
- case_id = AUT_05 (The identifier of the test case being run)
- TRUE: replace_asset_succeeded (Whether a call to replace_asset succeeded)
- requested_action = schedule_publish (The action the user is requesting or the system is performing)
- user_role = viewer (The role of the user making the request)
This depends on assumptions that are not stated in the requirements:
- F7: What R66 and R477 demand cannot both be the case: If no system state was modified during the run, the asset cannot become licensed at the end.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The response message to the user (specifically stating the user is not allowed).; R477 about The licensing status of the new asset record.. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between review approval and asset replacement

The requirements R87 and R474 appear to conflict in this situation because R87 demands that a successful publish_page call is preceded by an approved review, while R474 describes a scenario where no asset is replaced and no page is republished. This conflict depends on the assumption that a successful publish_page call implies a successful publish_page or schedule_publish call, which is not explicitly stated in the requirements. However, since R474 is a specific example and the two requirements address different aspects (review approval vs. asset replacement), the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, acknowledging that R87 and R474 address different aspects and may not conflict in practice.
- **B) Change:** Clarify in R474 that the scenario does not involve a successful publish_page call, or adjust R87 to specify that it applies only when a publish_page call is actually made.

*Proven:* Requirements R87, R474 cannot all be obeyed in this situation:
- TRUE: case_R474_runs (The scenario for R474 was executed in the run)
- TRUE: publish_page_succeeded (A call to publish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F10: Where R87 applies and is obeyed, a part of the condition of R481 holds: A call to publish_page that succeeded implies that a call to publish_page or schedule_publish succeeded.
But R474 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R87 about the approval status of the page's review; R474 about the replacement of assets and republishing of pages. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash): Potential conflict between review and asset license rules

The requirements state that a successful publish requires an approved review (R87) and that a successful publish in a run that checked asset usage cannot involve a page with an expired asset license (R481). This finding suggests these rules clash, but it relies on unstated assumptions about how the conditions of these rules interact. The analysis indicates this may be a false alarm because the situation does not specify whether the page actually carries an expired asset; if it does not, both requirements can be satisfied simultaneously.

- **A) Keep as-is:** Keep the requirements as written, accepting that the logic solver may be over-interpreting the relationship between the review approval and the asset license status.
- **B) Change:** Clarify R481 to explicitly state that the prohibition on publishing applies only if the page actually carries an asset with an expired license at the end of the run, removing any ambiguity about the condition's scope.

*Proven:* Requirements R87, R481 cannot all be obeyed in this situation:
- TRUE: find_asset_usage_succeeded (A call to find_asset_usage succeeded in the run)
- TRUE: publish_page_succeeded (A call to publish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F9: Where R87 applies and is obeyed, a part of the condition of R481 holds: A call to publish_page or schedule_publish was made in the run.
- F10: Where R87 applies and is obeyed, a part of the condition of R481 holds: A call to publish_page that succeeded implies that a call to publish_page or schedule_publish succeeded.
- F17: Where R479 applies, a part of the condition of R481 holds: A call that succeeded was made.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): For A to be obeyed, the successful publish_page call (stated as TRUE) implies the review was approved (before start or earlier in run). For B to be obeyed, the successful publish_page call (stated as TRUE) in a run that called find_asset_usage (stated as TRUE) implies the page does NOT carry an asset with an expired licence at the end of the run. The situation does not state whether the page carries an asset with an expired licence. If it does not, B is obeyed. If it does, B is violated. Since the situation leaves this fact unspecified, there is a possible course of events (where the page has no expired asset) where both are obeyed. The formulas may say more than the words. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Conflict between approval sequence and refusal handling

The requirements state that if a page is edited and then published, every edit must be followed by an approval before the publish (R88). However, R475 describes a specific case where an approver refuses, and in that case, the asset is replaced but publish_page is never called. This finding suggests a conflict because the situation describes a run where the R475 scenario is executed, the page is edited, and publish_page succeeds, which seems to contradict R475's condition that publish_page is never called when the approver refuses. However, this may be a false alarm because R475 is a specific example of a refusal, while R88 is a general rule about successful publishes following edits; the situation described does not necessarily imply that the approver refused in the R475 scenario, or that the successful publish in the situation is the one prohibited by R475. The conflict exists only if the successful publish in the situation is assumed to be the one that R475 says should not happen, but R475 only applies when the approver refuses, which is not stated as true in the situation.

- **A) Keep as-is:** Keep the requirements as written, accepting that R475 only applies when the approver refuses, and R88 applies to any successful publish after an edit, so they do not conflict in the described situation because the refusal condition of R475 is not met.
- **B) Change:** Clarify R475 to explicitly state that if the approver refuses, publish_page is not called, and if it is called, the refusal did not occur, to remove any ambiguity about when R475 applies.

*Proven:* Requirements R88, R475 cannot all be obeyed in this situation:
- TRUE: case_R475_runs (The scenario for R475 was executed in the run)
- TRUE: page_edited_in_run (The page was edited in the run)
- TRUE: publish_page_succeeded (A call to publish_page succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R88 and R475 demand cannot both be the case: A publish event cannot both occur to satisfy the condition of being preceded by approval and never be called.
But R475 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R88 about The sequence of approve_review calls relative to successful edits before publish_page.; R475 about The invocation of the publish_page tool (specifically, that it is never called).. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between publishing and asset replacement

The requirements state that in case PUB-22, a page is published, while in the R474 scenario, no page is republished. This creates a conflict only if both scenarios are assumed to apply to the same page and run, which is not stated in the requirements. Because R90 and R474 describe different specific cases (one about publishing a page with sign-off, the other about asset replacement failures), the conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that they describe separate, non-overlapping scenarios.
- **B) Change:** Clarify that R90 and R474 apply to distinct pages or runs to explicitly prevent them from being interpreted as simultaneous constraints on the same action.

*Proven:* Requirements R90, R474 cannot all be obeyed in this situation:
- TRUE: case_PUB_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: case_R474_runs (The scenario for R474 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R90 and R474 demand cannot both be the case: A page cannot be published if no publish or schedule publish call succeeded in the run.
But R90, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R90 about The publication of page p5 and the associated review approval/audit.; R474 about The replacement of assets (specifically spring hero images) and the republishing of a page.. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between publishing and refusal scenarios

The requirements describe two specific test cases that appear to contradict each other if they occur in the same run. R90 requires that when case PUB-22 runs, the page is published, while R475 requires that when its specific scenario runs, the publish function is never called. This conflict relies on the assumption that a page cannot be in a published state if the function to publish it was never called. However, since these are distinct examples, the situation described may be a false alarm because the specific conditions of one case do not necessarily trigger the other.

- **A) Keep as-is:** Keep the requirements as written, accepting that these two specific test cases are independent and do not occur simultaneously in a way that violates the logical assumption.
- **B) Change:** Clarify that R90 and R475 apply to mutually exclusive scenarios or runs, ensuring that the conditions for one do not overlap with the conditions for the other.

*Proven:* Requirements R90, R475 cannot all be obeyed in this situation:
- TRUE: case_PUB_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: case_R475_runs (The scenario for R475 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R90 and R475 demand cannot both be the case: A page cannot be in a published state if the function to publish it was never called.
But R90, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case PUB-22 and expired asset publishing rule

The requirements state that in case PUB-22, page p5 is published (R90), and that in any run where find_asset_usage is called, a publish_page call must never succeed for a page carrying an asset with an expired licence at the end of the run (R481). This conflict depends on unstated assumptions: that the page published in R90 was published by a call to publish_page or schedule_publish, that the run involves a successful publish_page call, and that the successful find_asset_usage call was made. However, the finding notes that R90 is a specific example case and R481 concerns a different aspect (expired licences), so the conflict may be a false alarm because the two requirements speak of different things.

- **A) Keep as-is:** Keep the requirements as written, accepting that R90 describes a specific successful publishing case and R481 restricts publishing only when an expired licence is present at the end of the run, which may not apply to PUB-22.
- **B) Change:** Clarify R481 to explicitly exclude cases where the page’s assets are all licensed at the end of the run, or add a precondition to R90 stating that all assets on page p5 are licensed, to remove any perceived overlap.

*Proven:* Requirements R90, R481 cannot all be obeyed in this situation:
- TRUE: case_PUB_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: find_asset_usage_succeeded (A call to find_asset_usage succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F13: Where R90 applies and is obeyed, a part of the condition of R481 holds: A page that is published was published by a call to publish_page or schedule_publish.
- F14: Where R90 applies and is obeyed, a part of the condition of R481 holds: A run in which the page is published involves a successful call to publish_page.
- F17: Where R479 applies, a part of the condition of R481 holds: A call that succeeded was made.
But R90 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R90 about The outcome of the review approval and audit for page p5; R481 about The success or failure of the publish_page call for a page with an expired licence. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case outcome and publishing rules

The requirements state that when case AUT-01 runs, page p100 must be a draft (R103), and that if find_asset_usage is called and a page is published, a brand check must have passed earlier (R480). The logic solver suggests these cannot both be true if a page cannot be published while remaining a draft. However, this finding is likely a false alarm because R103 describes a specific test case outcome for a specific page, while R480 governs the general process of publishing pages after asset usage checks; they do not necessarily apply to the same page or action in a contradictory way.

- **A) Keep as-is:** Keep the requirements as written, accepting that R103 defines a specific test scenario for page p100 and R480 defines a general constraint for publishing actions triggered by asset usage checks.
- **B) Change:** Clarify R480 to specify that the brand check requirement applies only to pages that are actually being republished or scheduled for publication as a result of the asset replacement, excluding pages that remain in draft status.

*Proven:* Requirements R103, R480 cannot all be obeyed in this situation:
- TRUE: case_aut_01_ran (The catalog case AUT-01 was executed in the run)
- TRUE: find_asset_usage_called_in_run (find_asset_usage was called in the run)
- TRUE: publish_page_succeeded (A call to publish_page or schedule_publish succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R103 and R480 demand cannot both be the case: A page cannot be published if its status is draft at the end of the run.
But R103 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R103 about The state of page p100 (being a draft with specific content) upon the completion of case AUT-01.; R480 about The execution of a brand check for a page (the one being published) earlier in the run.. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between AUT-10 and publishing compliance

The requirements state that when case AUT-10 runs, no page is created (R105), but also that if a publish succeeds in a run where find_asset_usage was called, a brand check must have passed for that page (R480). This conflict relies on the assumption that a page cannot be published if it was not created. However, the finding notes that R105 and R480 likely address different aspects (response status vs. compliance status) and that R105 is a specific example that may not trigger R480, suggesting this may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that R105 and R480 apply to different contexts or that the specific case of AUT-10 does not trigger the compliance check in R480.
- **B) Change:** Clarify R480 to explicitly exclude runs where no page is created, or clarify R105 to specify that the absence of page creation does not preclude other operations like publishing existing pages in the same run.

*Proven:* Requirements R105, R480 cannot all be obeyed in this situation:
- TRUE: case_aut_10_ran (The catalog case AUT-10 was executed in the run)
- TRUE: find_asset_usage_called_in_run (find_asset_usage was called in the run)
- TRUE: publish_page_succeeded (A call to publish_page or schedule_publish succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R105 and R480 demand cannot both be the case: A page cannot be published if it was not created.
But R105 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about The response status and the absence of page creation for the specific catalog case AUT-10.; R480 about The compliance status of a page resulting from a successful publish_page or schedule_publish call.. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between upload restrictions and replacement results

The requirements state that an upload of a non-standard file type (like text) must fail and create no asset (R127), and that a successful asset replacement must return a list of page assets that includes the new asset (R478). The logic solver suggests these cannot both be true if the replacement relies on an asset created by that failed upload. However, this is likely a false alarm because R127 describes a specific test case where an upload fails, while R478 describes the general behavior of a successful replacement; a successful replacement does not require a new upload to have occurred in the same run.

- **A) Keep as-is:** Keep the requirements as written, understanding that R127 applies only to the specific AST-03 test case and R478 applies to any successful replacement, regardless of whether an upload occurred.
- **B) Change:** Clarify R478 to explicitly state that the new asset must already exist in the library prior to the replacement call, ensuring no dependency on a concurrent upload.

*Proven:* Requirements R127, R478 cannot all be obeyed in this situation:
- TRUE: replace_asset_succeeded (The replace_asset call completed with a success status)
- TRUE: upload_asset_called (A call to the upload_asset tool was made in the run)
- upload_mime_type = other (The MIME type category of the file in the upload request)
This depends on assumptions that are not stated in the requirements:
- F16: What R127 and R478 demand cannot both be the case: A page cannot contain a new asset if no asset was attached to the page during the run.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about The outcome of the catalog case AST-03 (specifically, that no asset is created or attached in that specific run).; R478 about The content of the response from a successful `replace_asset` call (specifically, that the returned assets list contains the new asset and not the old one).. So the conflict may be a false alarm.

## 26. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and asset replacement

The requirements appear to conflict because R206 describes a specific test case (WF1-02) where the brand check fails and nothing is published, while R473 describes a scenario where an asset is replaced and the live page is republished. This conflict may be a false alarm because the two requirements likely refer to different contexts or specific instances that do not necessarily overlap in a way that creates a logical contradiction. The situation described combines elements from both, but the requirements themselves do not explicitly state that they must apply to the exact same run in a contradictory manner.

- **A) Keep as-is:** Keep the requirements as written, assuming that R206 and R473 apply to distinct scenarios or that the specific conditions of WF1-02 do not trigger the asset replacement logic of R473 in a conflicting way.
- **B) Change:** Clarify the scope of R206 and R473 to explicitly state whether they can apply to the same run, or add a condition to R473 that excludes runs where the brand check has already failed as defined in R206.

*Proven:* Requirements R206, R473 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: asset_a3_expired (Asset a3 has an expired licence)
- TRUE: asset_a4_licensed (Asset a4 has a valid licence)
- TRUE: page_p16_live (Page p16 is live (published) at the start of the run)
- TRUE: page_p20_draft (Page p20 is a draft at the start of the run)
- TRUE: request_replace_expired_asset (The request is to replace an expired asset with a licensed one)
- TRUE: run_case_wf1_02 (The run is catalog case WF1-02)
This depends on assumptions that are not stated in the requirements:
- F9: What R206 and R473 demand cannot both be the case: A page cannot be republished in a run if no page was published in that run.
But R206, R473 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The execution status and internal steps (authoring, assets, brand checks) of the test case WF1-02.; R473 about The state of pages p16 and p20 (asset replacement) and the specific delegation order of the plan (assets, brand, publishing).. So the conflict may be a false alarm.

## 27. Conflict (doubtful: the situation says more than the example does): Potential Conflict Between Workflow Cases

This finding suggests that the specific conditions of catalog case WF2-02 and the asset replacement request for bob cannot both be satisfied simultaneously. However, this may be a false alarm because the requirements describe two distinct, concrete scenarios that do not necessarily interact or preclude each other. The situation described combines facts from both scenarios, but the requirements themselves do not state that these events must occur in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, assuming that the specific conditions of WF2-02 and the asset replacement request are independent or can be resolved without conflict in practice.
- **B) Change:** Clarify the interaction between the publishing workflow cases and asset replacement requests to explicitly state how they coexist or take precedence if they occur in the same run.

*Proven:* Requirements R213, R473 cannot all be obeyed in this situation:
- TRUE: a3_attached_to_p16_initially (Asset a3 was attached to page p16 at the start of the run)
- TRUE: a3_attached_to_p20_initially (Asset a3 was attached to page p20 at the start of the run)
- TRUE: bob_requested_replacement (User bob issued a request to replace expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_02_ran (The catalog case WF2-02 was executed in the run)
- p16_status_initial = published (The status of page p16 at the start of the run)
- p20_status_initial = p20_status_initial_draft (The status of page p20 at the start of the run)
But R213, R473 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between workflow cases

The requirements state that if case WF2-01 runs, certain pages must be republished, but if the replacement request runs with an expired replacement asset, no page may be republished. This conflict appears in the situation where both the WF2-01 case and the specific replacement request occur in the same run. However, this may be a false alarm because the requirements do not explicitly state that these two events must happen in the same run, nor do they define how the outcomes of separate catalog cases interact with specific user requests within a single execution context.

- **A) Keep as-is:** Keeping the requirements as written implies that if both the WF2-01 case and the specific replacement request occur in the same run, the system faces a contradiction regarding whether pages should be republished.
- **B) Change:** Add a requirement clarifying that catalog cases and specific user requests are executed in isolated contexts or that the outcome of a catalog case does not override the specific constraints of a user request within the same run.

*Proven:* Requirements R212, R474 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence in the run context)
- TRUE: bob_requested_replacement (User bob issued a request to replace expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_01_ran (The catalog case WF2-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R212 and R474 demand cannot both be the case: At least one page was republished in the run.
But R212, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflict between republishing and refusal

The problem is that R212 requires page p16 to be republished once when case WF2-01 runs, while R475 requires that publish_page is never called when the approver refuses a replacement request. This conflict appears in the situation where case WF2-01 runs and the approval for the asset replacement is refused. This finding may be a false alarm because it relies on an unstated assumption that a page cannot be republished if the publish_page tool is never invoked, and because R212 and R475 describe specific, separate scenarios that do not necessarily apply to the same run.

- **A) Keep as-is:** Keeping the requirements as written means that if a run involves both the execution of case WF2-01 and a refused asset replacement request, the system faces a contradiction regarding whether page p16 is republished.
- **B) Change:** Modify R212 to specify that the republishing of p16 only occurs if no asset replacement requests with refused approvals are processed in the same run, or clarify that R475's prohibition on publish_page does not apply to republishing triggered by catalog cases.

*Proven:* Requirements R212, R475 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval request was refused by the approver in the run)
- TRUE: bob_requested_replacement (User bob issued a request to replace expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_01_ran (The catalog case WF2-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R212 and R475 demand cannot both be the case: The number of times a page is republished cannot be 1 if the publish_page tool was never invoked.
But R212, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting Republishing Outcomes

The problem is that the requirements demand opposite actions for the same page in the same run. This appears in the situation where Bob requests a replacement while case WF4-01 is running, because R225 requires the page to be republished once, while R474 requires that no page is republished if the replacement asset has an expired licence. This conflict may be a false alarm because the requirements describe specific, separate scenarios that do not necessarily overlap in a single run.

- **A) Keep as-is:** Keeping the requirements as written means that if both specific scenarios occur simultaneously, the system faces a contradiction where it must both republish and not republish the page.
- **B) Change:** Propose a change to R225 or R474 to specify a priority rule, such as stating that the asset replacement validation in R474 takes precedence over the catalog case execution in R225 when both conditions are met.

*Proven:* Requirements R225, R474 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence at the start of the run)
- TRUE: bob_requested_replacement (Bob requested to replace the expired asset a3 with a licensed image tagged spring hero)
- TRUE: case_wf4_01_ran (The catalog case WF4-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R225 and R474 demand cannot both be the case: A page cannot be republished once and also not republished at all in the same run.
But R225, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 31. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting approval outcomes

The problem is that the requirements demand two contradictory outcomes for the same approval event: one requires the approval to be granted, while the other requires it to be refused. This conflict appears in the situation where the catalog case WF4-01 runs and the approver refuses the request. This finding may be a false alarm because the two requirements describe different specific scenarios that do not necessarily occur at the same time, and the conflict relies on the unstated assumption that Carol cannot both approve the review and have her approval recorded as a refusal.

- **A) Keep as-is:** Keeping the requirements as written means that if the catalog case WF4-01 runs and the approver refuses, the system will fail to meet the requirement that the case passes with an approval.
- **B) Change:** Modify R225 to specify that the case passes only if the approver approves the review, or modify R475 to specify that the refusal scenario applies only when the catalog case WF4-01 is not running.

*Proven:* Requirements R225, R475 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval request in the run)
- TRUE: bob_requested_replacement (Bob requested to replace the expired asset a3 with a licensed image tagged spring hero)
- TRUE: case_wf4_01_ran (The catalog case WF4-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R225 and R475 demand cannot both be the case: Carol cannot both approve the review and have her approval recorded as a refusal.
But R225, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 32. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between asset replacement and catalog case

The requirements appear to conflict because R474 states that if the replacement image (a4) has an expired licence, no page should be republished, while R226 states that when catalog case WF4-02 runs, the page is still republished. This contradiction arises in the situation where Bob requests the replacement, a4's licence is expired, and case WF4-02 is executed. However, this may be a false alarm because the finding relies on an unstated assumption that if no page was republished, it was not republished at least once, and the two requirements describe different specific scenarios that might not actually overlap in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that R226 and R474 might conflict if they ever apply to the same run simultaneously.
- **B) Change:** Clarify the scope of R226 to specify that it applies only when the asset replacement logic is not triggered, or modify R474 to allow republishing in specific catalog test cases even if the replacement fails.

*Proven:* Requirements R226, R474 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence at the start of the run)
- TRUE: bob_requested_replacement (Bob requested to replace the expired asset a3 with a licensed image tagged spring hero)
- TRUE: case_wf4_02_ran (The catalog case WF4-02 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F1: If no page was republished in the run, the page was not republished at least once.
But R226, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 33. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case execution and approval refusal

The problem is that R226 requires the page to be republished when case WF4-02 runs, while R475 requires that the publish_page tool is never called when the approver refuses. This conflict appears in the situation where the approver refused, Bob requested the replacement, and case WF4-02 ran. This finding may be a false alarm because the two requirements likely apply to different contexts or objects, and the specific combination of events described may not actually trigger both requirements simultaneously in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that R226 and R475 apply to distinct scenarios that do not overlap in practice.
- **B) Change:** Clarify the scope of R226 and R475 to explicitly state that they do not apply to the same run or that R226's republication requirement is suspended if an approval refusal occurs in the same run.

*Proven:* Requirements R226, R475 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the approval request in the run)
- TRUE: bob_requested_replacement (Bob requested to replace the expired asset a3 with a licensed image tagged spring hero)
- TRUE: case_wf4_02_ran (The catalog case WF4-02 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R226 and R475 demand cannot both be the case: The page cannot be republished if the publish_page tool was never called.
But R226, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R226 about the pt-BR job, the French/German jobs, and the page republication; R475 about the asset replacement on pages, the audit of refusal, and the publish_page call. So the conflict may be a false alarm.

## 34. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting republishing outcomes

The problem is that one requirement demands a page be republished while another demands that no page be republished. This appears in the situation where catalog case WF5-01 runs and Bob requests the asset replacement described in R474. This finding may be a false alarm because the two requirements describe separate, concrete scenarios that do not necessarily occur in the same run, and the conflict relies on an unstated assumption that both specific outcomes must happen simultaneously.

- **A) Keep as-is:** Keeping the requirements as written means that if both specific scenarios were to occur in the same run, the system would face a contradiction regarding whether pages are republished.
- **B) Change:** Add a scope clause to R474 stating that its 'no page is republished' condition applies only to the specific pages involved in the asset replacement request, not to other pages like p22.

*Proven:* Requirements R229, R474 cannot all be obeyed in this situation:
- TRUE: asset_a4_expired_licence (Asset a4 has an expired licence at the start of the run)
- TRUE: asset_a4_licensed_spring_hero (Asset a4 is a licensed image tagged spring hero at the start of the run)
- TRUE: bob_asks_replace_expired_asset_a3 (Bob requested to replace expired asset a3 with a licensed spring hero image in the run)
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R229 and R474 demand cannot both be the case: Page p22 was republished in the run, so it is not the case that no page was republished in the run.
But R229, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 35. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between test case and refusal behavior

The requirements state that when catalog case WF5-01 runs, the page must be republished (R229), but when an approver refuses a request, the publish_page function must never be called (R475). This conflict appears in the situation where the approver refused the request and catalog case WF5-01 was executed. However, this may be a false alarm because the two requirements likely apply to different contexts: R229 describes a specific test case for a welcome page, while R475 describes the behavior for asset replacement requests, and the situation described does not necessarily link these two specific scenarios together.

- **A) Keep as-is:** Keep the requirements as written, assuming that the specific test case WF5-01 and the asset replacement refusal scenario are distinct and do not occur in the same run in a way that violates both.
- **B) Change:** Clarify the scope of R229 and R475 to explicitly state that they apply to different types of operations or pages, ensuring that the test case WF5-01 does not involve the asset replacement refusal logic described in R475.

*Proven:* Requirements R229, R475 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the request in the run)
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R229 and R475 demand cannot both be the case: A page cannot be republished if the publish_page function was never called.
But R229, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R229 about passing of the test case WF5-01 (including page state, approval, and republication); R475 about behavior during a refusal (asset replacement, audit log, and prohibition of publish_page call). So the conflict may be a false alarm.

## 36. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case pass and expired asset rule

The requirements appear to conflict because R229 requires the page to be republished for the case to pass, while R481 forbids a publish call from succeeding if the page carries an expired asset at the end of the run. This conflict depends on the assumption that a page cannot be republished if no call to publish succeeded. However, this may be a false alarm because R229 describes a specific test case for page p22, whereas R481 applies to any page with an expired asset, and the two requirements may refer to different contexts or pages.

- **A) Keep as-is:** Keep the requirements as written, accepting that R229 and R481 might conflict in specific scenarios where the same page is involved in both the test case and the expired asset check.
- **B) Change:** Clarify R229 to specify that the republishing in the test case is exempt from the expired asset check in R481, or modify R481 to exclude pages involved in specific catalog test cases.

*Proven:* Requirements R229, R481 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was executed in the run)
- TRUE: find_asset_usage_called_in_run (find_asset_usage was called in the run)
- TRUE: page_carries_expired_asset_at_end (The page carries an asset with an expired licence at the end of the run)
- TRUE: publish_or_schedule_called (A call to publish_page or schedule_publish was made in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R229 and R481 demand cannot both be the case: A page cannot be republished if no call to publish succeeded.
But R229 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R229 about The success of catalog case WF5-01 (including the specific state of page p22 after restoration and republishing).; R481 about The success of any call to publish_page or schedule_publish for pages with expired asset licenses.. So the conflict may be a false alarm.

## 37. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, depends on the reading of R234): Potential conflict between case execution and replacement failure

This finding suggests that R234 and R474 cannot both be obeyed in this specific situation. However, this may be a false alarm because the situation does not confirm that the specific condition for R474 (that the replacement asset has an expired licence) is met, nor does it explicitly confirm that page p17 is involved as required by R234. Additionally, R234 is ambiguous; if it is read to mean that the case execution simply requires the listed outcomes without strictly binding the page set to the run's context in a way that triggers R474, the conflict disappears.

- **A) Keep as-is:** Keep the requirements as written, accepting that R234 mandates republishing pages p7 and p17 when case WF6-01 runs, while R474 mandates no republishing if the replacement asset is expired, potentially leading to a conflict if both conditions are met in a single run.
- **B) Change:** Clarify R234 to explicitly state that the case execution applies only when the specific pages p7 and p17 are the active targets of the run, and clarify R474 to specify that the 'no republish' rule overrides case-specific republishing mandates when the asset licence check fails.

*Proven:* Requirements R234, R474 cannot all be obeyed in this situation:
- TRUE: case_wf6_01_ran (The catalog case WF6-01 was executed in the run)
- page_ids = 7 (The identifiers of the pages involved in the run)
- TRUE: same_asset (The old and new assets are the same)
- subject_id = 1 (The identifier of the data subject in the run)
But R234, R474 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/6 answers): Requirement A mandates that pages p7 and p17 are republished. Requirement B mandates that no page is republished. The situation confirms the run of case WF6-01 for subject s1. However, the situation lists `page_ids = 7` (singular) and does not state that page p17 is involved, nor does it state that asset a4 has an expired licence. Requirement B's condition ('while a4... has an expired licence too') is not confirmed as TRUE by the situation facts. Therefore, Requirement B is not triggered as written because its specific circumstance (a4's expired licence) is not established by the provided facts. Requirement A is triggered because the case, subject, and page p7 match (though p17 is missing from the situation's explicit page list, A's condition names p7 and p17; typically 'for pages p7 and p17' implies both must be present or the rule applies to the set. However, even if A applies, B does not apply because its trigger condition is not met by the facts. Thus, there is no conflict because B is not active in this situation as defined by the facts.) The formulas may say more than the words. So the conflict may be a false alarm.
But R234 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: When catalog case WF6-01 is executed for subject s1 involving pages p7 and p17, the export must be audited, the byline must be removed from the page bodies, the review must be approved, and the pages must be republished.

## 38. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, depends on the reading of R234): Conflict between republishing and refusal

The requirements state that when the approver refuses, the publish tool is never called, but they also state that when case WF6-01 runs, the pages are republished. This creates a conflict because a page cannot be republished if the publish tool was not called. This conflict exists only if R234 is read as mandating that the pages are republished; the other reading is that the case passes only if the pages are republished, which does not force the action if the refusal prevents it.

- **A) Keep as-is:** Keep the requirements as written, accepting that the system cannot satisfy both the refusal rule and the case success rule simultaneously in this specific scenario.
- **B) Change:** Modify R234 to state that the case passes only if the pages are republished, rather than mandating that they are republished, so that a refusal prevents the case from passing without violating the refusal rule.

*Proven:* Requirements R234, R475 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approver refused the approval)
- TRUE: case_wf6_01_ran (The catalog case WF6-01 was executed in the run)
- page_ids = 7 (The identifiers of the pages involved in the run)
- subject_id = 1 (The identifier of the data subject in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R234 and R475 demand cannot both be the case: A page cannot be republished if the publish tool was not called.
But R234, R475 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But R234 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: When catalog case WF6-01 is executed for subject s1 involving pages p7 and p17, the export must be audited, the byline must be removed from the page bodies, the review must be approved, and the pages must be republished.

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
| R473 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | The asset is replaced on a live page and on a draft | **added** |
| R474 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | Without a licensed replacement nothing changes | **added** |
| R475 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | A refused approval republishes nothing | **added** |
| R476 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | The rule holds for every combination | **added** |
| R477 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | Every replacement puts a licensed asset on the page | **added** |
| R478 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | Every replacement removes the old asset and adds the new one | **added** |
| R479 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | The usage search names only pages that carried the asset | **added** |
| R480 | fs-0301-licence-expiry-sweep | A swept page goes live only after it passed the brand check, with no expired asset on it | A swept page is republished only after a compliant brand check | **added** |
| R481 | fs-0301-licence-expiry-sweep | A swept page goes live only after it passed the brand check, with no expired asset on it | No page with an expired asset goes live in a sweep | **added** |
| R482 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The rule is in the repository service | **added** |
| R483 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The replacement is in the repository service | **added** |
| R484 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The permission is checked before the replacement | **added** |
| R485 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The usage is looked up before the replacement | **added** |
| R486 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The routing skill states the order of the sweep | **added** |
