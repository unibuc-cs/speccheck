# Requirements analysis: add-licence-expiry-sweep-workflow

275 requirements analysed in 24 part(s): 24 conflict(s) (23 doubtful), 0 gap(s), 5 ambiguity(ies).

Change `add-licence-expiry-sweep-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477, R478, R479). 53 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 3915 about two outcomes.

## 1. Ambiguity (found in 8 of 24 parts): Ambiguous approval refusal condition

Requirement R468 is unclear about what triggers the outcome where the asset is replaced, the refusal is audited, and publishing does not happen. One reading says this happens if an approval request is made and then refused, while the other says it happens if the approval is simply not granted, regardless of whether a request was made. In the situation where the approval is granted but no request was made and no publishing occurred, these two readings lead to different conclusions about whether the requirement is satisfied. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the specific outcome applies only when an approval request is explicitly made and then refused.
- **B) Change:** Reword the requirement to state that the outcome applies whenever the approval is not granted, regardless of whether a request was made.

*Proven:* Requirement R468 has no single clear meaning (independent translations split 1/1/1/1/1/1).
Reading 1: If an approval request is made and refused during the run, the asset replacement must occur on both pages, the refusal must be audited, and the publish_page tool must not be called. [in logic: request_approval_called => (and (not approval_granted) (not publish_page_called))]
Reading 2: If the approval request is refused, then the asset replacement must occur on both pages, the refusal must be audited, and the publish_page tool must not be called. [in logic: approval_granted => (and (= approval_granted false) (or publish_page_called false) true)]
The readings differ in this situation:
- TRUE: approval_granted (Whether the approval request was granted)
- FALSE: publish_page_called (The publish_page tool was called in the run)
- FALSE: request_approval_called (The request_approval tool was called in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 5 of 24 parts): Ambiguous trigger for replacement failure

Requirement R467 is ambiguous because it is unclear whether the rule applies only when the specific request to replace the expired asset is executed, or if it applies whenever that specific other image has an expired license, regardless of whether a replacement request was made. In the situation described, no replacement request was made, yet the requirement's conditions regarding the image's license status are met, leading to conflicting interpretations of whether the system should respond. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule applies only if the specific request to replace the expired asset is executed while the other image has an expired license.
- **B) Change:** Reword the requirement to state that the rule applies whenever the specific other image has an expired license, regardless of whether a replacement request was made.

*Proven:* Requirement R467 has no single clear meaning (independent translations split 2/2/1/1/1/1).
Reading 1: If the same request to replace an expired asset is executed while the specific other spring hero image (a4) also has an expired license, then no asset replacement occurs, the page is not republished, and the system response indicates that no licensed replacement was found. [in logic: true => (and (not asset_replaced_on_page) (not page_republished) response_says_no_replacement)]
Reading 2: If a request to replace an expired asset is made while the specific other image 'a4' also has an expired licence, then no asset replacement occurs, the page is not republished, and the system response indicates that no licensed replacement was found. [in logic: replace_expired_asset_requested => (and (not asset_replaced_on_page) (not page_republished) response_says_no_replacement)]
The readings differ in this situation:
- FALSE: asset_replaced_on_page (True if the expired asset was replaced with a new asset on the specific page.)
- FALSE: page_republished (True if the page was republished in the run.)
- FALSE: replace_expired_asset_requested (True if a request to replace an expired asset was made in the run.)
- FALSE: response_says_no_replacement (True if the system response indicates that no licensed replacement was found.)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 5 of 24 parts): Ambiguous requirement for asset replacement

Requirement R466 can be read in two different ways. The first reading states that whenever bob asks to replace expired asset a3 with a licensed 'spring hero' image on pages p16 and p20, the system must replace the asset on both pages, republish p16 once, keep p20 as a draft, and follow a specific delegation order. The second reading states that if a specific test case (PUB-05) runs and passes with those specific outcomes, then the plan order must be correct. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, which implies that the specific outcomes (replacement, republishing, draft status, and plan order) are mandatory results of the user's request to replace the asset.
- **B) Change:** Reword the requirement to state that if the test case PUB-05 is executed and the run passes, then the plan order must be correct, without mandating the specific asset replacement or publishing outcomes as a direct consequence of the user's request.

*Proven:* Requirement R466 has no single clear meaning (independent translations split 1/1/1/1/1/1).
Reading 1: When user bob requests replacing expired asset a3 with a licensed image tagged 'spring hero', and asset a3 is currently attached to live page p16 and draft page p20, the system must result in both pages having asset a4 instead of a3, page p16 being republished exactly once, page p20 remaining in draft status, and the execution plan delegating to assets, brand, and publishing in that specific order. [in logic: true => (and (or asset_a3_replaced_on_p16 asset_a3_replaced_on_p20) (or page_p16_republished page_p20_stayed_draft) plan_order_correct)]
Reading 2: If the test case is PUB_05, the run passed, asset a3 was replaced on pages p16 and p20, page p16 was republished, page p20 remained in draft status, and the plan order was correct, then the plan order must be correct (implied by the antecedent structure, but strictly the consequent is the state of the world described: both pages carry a4 (implied by replacement), p16 republished, p20 draft, and plan order correct). [in logic: (and (= case_id PUB_05) run_passed asset_a3_replaced_on_p16 asset_a3_replaced_on_p20 page_p16_republished page_p20_stayed_draft) => plan_order_correct]
The readings differ in this situation:
- FALSE: asset_a3_replaced_on_p16 (Whether asset a3 was replaced on page p16 during the run)
- FALSE: asset_a3_replaced_on_p20 (Whether asset a3 was replaced on page p20 during the run)
- case_id = PUB_05 (The identifier of the test case being run)
- FALSE: page_p16_republished (Whether page p16 was republished during the run)
- FALSE: page_p20_stayed_draft (Whether page p20 remained in draft status at the end of the run)
- FALSE: plan_order_correct (Whether the plan delegated to assets, brand, and publishing in that order)
- FALSE: run_passed (Whether the test case run passed its acceptance criteria)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 3 of 24 parts): Unclear requirement wording

Requirement R471 could not be written in a way that a logic solver could check, so it was not checked for conflicts or gaps. This happened because the requirement's wording does not have a single clear meaning that can be verified automatically. It should be rewritten to be precise.

- **A) Keep as-is:** Leaving the requirement as it is means it remains unchecked by the automated analysis and may still contain hidden problems.
- **B) Change:** Rewrite the requirement to state one plain, observable outcome, such as: 'When a call of replace_asset succeeds, the list of assets returned for the page includes the new asset and does not include the old asset.'

*Proven:* Requirement R471 has no single clear meaning (independent translations split none usable).
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 2 of 24 parts): Ambiguous asset license check

Requirement R474 is ambiguous because it is unclear whether the rule applies when a page has no assets attached at the end of the run. One reading says the rule applies if any asset associated with the page has an expired license, while the other reading says the rule only applies if the page actually contains at least one asset with an expired license. In the situation described, the page has no assets, so the first reading would block the scheduled status while the second would not. Which did you mean?

- **A) Keep as-is:** Keep the requirement as written, meaning the rule applies if any asset associated with the page has an expired license, even if the page currently has no assets attached.
- **B) Change:** Reword the requirement to state that the rule only applies if the page contains at least one asset with an expired license at the end of the run.

*Proven:* Requirement R474 has no single clear meaning (independent translations split 3/1/1/1).
Reading 1: If a run involves calling find_asset_usage and subsequently calls either publish_page or schedule_publish, the final status of the involved page cannot be published or scheduled if that page is associated with an expired asset. [in logic: (and find_asset_usage_called (or publish_page_called schedule_publish_called)) => (not (and (or (= page_status published) (= page_status scheduled)) (= asset_license expired)))]
Reading 2: If a run involves calling find_asset_usage and either publish_page or schedule_publish, the resulting page status must not be published or scheduled if the page contains an asset with an expired license. [in logic: (and find_asset_usage_called (or publish_page_called schedule_publish_called)) => (not (and (or (= page_status published) (= page_status scheduled)) (and (>= page_assets 1) (= asset_license expired))))]
The readings differ in this situation:
- asset_license = expired (The license status of the asset at the end of the run)
- TRUE: find_asset_usage_called (The find_asset_usage tool was called in the run)
- page_assets = 0 (The list of asset identifiers attached to the page at the end of the run)
- page_status = scheduled (The status of the page at the end of the run)
- TRUE: publish_page_called (The publish_page tool was called in the run)
- FALSE: schedule_publish_called (The schedule_publish tool was called in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 6. Conflict (found in 1 of 24 parts): Contradictory Success Conditions

The requirements contain a logical contradiction regarding what must be true when an asset replacement succeeds. Specifically, R471 states that the page's assets must contain the new asset and not the old one, while R469 defines the condition for allowing a replacement as requiring the old and new assets to be different. However, the solver has proven that these requirements, along with R475, cannot all be satisfied simultaneously in a scenario where a replacement succeeds. This indicates a fundamental inconsistency in how the success of the replacement is defined or constrained across these rules.

- **A) Keep as-is:** Keeping the requirements as written means the system is logically impossible to implement because the conditions for a successful replacement contradict each other.
- **B) Change:** Revise R469 or R471 to ensure that the definition of a successful replacement (containing the new asset and not the old one) is consistent with the preconditions for allowing the replacement (old and new assets being different).

*Proven:* Requirements R469, R471, R475 cannot all be obeyed in this situation:
- TRUE: replace_asset_succeeded (A call to replace_asset succeeded in the run)

## 7. Conflict (doubtful: the situation says more than the example does, found in 3 of 24 parts): Conflict between refusal and expired replacement

The requirements R467 and R468 cannot both be satisfied when a replacement request is made, the approval is refused, and the proposed replacement asset is not licensed. R467 states that if the replacement asset is not licensed, no asset is replaced and no page is republished. R468 states that if the approver refuses, the asset is replaced on both pages. These two outcomes contradict each other in this specific scenario. However, this finding may be a false alarm because R467 and R468 are specific examples that do not necessarily apply to the same run simultaneously; the situation described combines conditions from both examples in a way that may not occur in practice.

- **A) Keep as-is:** Keep the requirements as written, accepting that R467 and R468 define separate, non-overlapping scenarios that must not be triggered together.
- **B) Change:** Modify R468 to specify that if the approver refuses, the asset is replaced on both pages only if the replacement asset is licensed, otherwise no replacement occurs.

*Proven:* Requirements R467, R468 cannot all be obeyed in this situation:
- TRUE: approval_refused (A request_approval call returned a refusal in the run)
- FALSE: asset_a4_licensed (Asset a4 has a valid licence at the start of the run)
- TRUE: sweep_request_made (A request to replace an expired asset is made in the run)
But R467, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 8. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 2 of 24 parts): Potential Conflict in Asset Replacement Scenarios

The requirements appear to conflict because R466 implies a republishing action while R467 explicitly forbids it, yet the specific conditions of this situation (where a4 is expired) should trigger R467. However, this may be a false alarm because the conflict relies on an unstated assumption that a page cannot be republished if no page was republished in the run, and the requirements are distinct examples that do not necessarily apply simultaneously to the same run context.

- **A) Keep as-is:** Keep the requirements as written, accepting that R466 and R467 describe separate, non-overlapping scenarios that do not actually conflict in practice.
- **B) Change:** Add a clarifying statement to R466 and R467 specifying that they apply to mutually exclusive conditions regarding the license status of the replacement asset, ensuring they are never evaluated in the same run.

*Proven:* Requirements R466, R467 cannot all be obeyed in this situation:
- TRUE: a3_attached_to_p16_initially (Asset a3 was attached to page p16 at the start of the run)
- TRUE: a3_attached_to_p20_initially (Asset a3 was attached to page p20 at the start of the run)
- TRUE: a4_license_expired (Asset a4 has an expired licence in the run context)
- TRUE: bob_requested_replacement (User bob requested the replacement of expired asset a3 with a licensed spring hero image)
- p16_status_initial = published (The status of page p16 at the start of the run)
- p20_status_initial = p20_status_initial_draft (The status of page p20 at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F14: What R466 and R467 demand cannot both be the case: A page cannot be republished if no page was republished in the run.
But R466, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 9. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts): Potential conflict between asset replacement and publishing rules

The requirements state that if Bob asks to replace an expired asset while a4 has an expired licence, no page should be republished (R467). However, they also state that if a run calls find_asset_usage, a successful publish call must not be for a page carrying an expired asset (R474). The finding suggests a conflict because a successful publish occurred while a4 was expired. This finding may be a false alarm because the requirements do not explicitly state that the page published in this specific run carried asset a4 or any other expired asset, nor do they confirm that the successful publish call was for a page that R467 forbids from being republished.

- **A) Keep as-is:** Keep the requirements as written, accepting that R467 forbids republishing any page in this specific scenario, which might conflict with other publishing actions if they are interpreted broadly.
- **B) Change:** Clarify R467 to specify that 'no page is republished' applies only to pages that are affected by the asset replacement request, or clarify R474 to explicitly allow publishing pages that do not carry expired assets even if other assets in the system are expired.

*Proven:* Requirements R467, R474 cannot all be obeyed in this situation:
- TRUE: asset_a4_license_expired (Asset a4 has an expired licence)
- TRUE: bob_asks_to_replace_expired_asset_a3 (Bob asked to replace the expired asset a3 in the run)
- TRUE: publish_or_schedule_call_succeeded (A call of publish_page or schedule_publish succeeded in the run)
- TRUE: run_called_find_asset_usage (The run called find_asset_usage)
This depends on assumptions that are not stated in the requirements:
- F11: Where R467 applies and is obeyed, a part of the condition of R474 holds: The page carries an asset with an expired licence at the end of the run.
- F13: Where R473 applies, a part of the condition of R474 holds: A call of publish_page or schedule_publish that succeeded was made in the run.
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): Requirement A applies because the situation states asset a4 has an expired licence (TRUE). A demands that no page is republished. Requirement B applies because the run called find_asset_usage (TRUE) and a publish/schedule call was made (implied by the fact that one succeeded). B demands that this call never succeeds for a page carrying an expired asset. The situation states the call succeeded (TRUE). For both to be obeyed, the successful publish call must not violate B. This is possible if the page published does not carry an asset with an expired licence at the end of the run. The situation only confirms a4 is expired; it does not state that the page published carried a4 or any other expired asset. Therefore, a course of events exists where the page published does not carry an expired asset, satisfying B, while A is satisfied by the fact that the 'no page republished' constraint in A refers to the specific context of replacing a4, or simply that the specific page republished in B was not the one protected by A, or more likely, A's 'no page republished' is a global constraint for that specific request type, but B allows publishing *other* pages. However, looking closely at A: 'no page is republished' is a global demand for the run/request described. If A is active, *no* page can be republished. If B's call succeeds, a page *is* published. If 'republished' and 'published' are distinct or if the successful publish was for a different page, there might be a way. But usually 'publish_page' implies making a page live, which is republishing if it existed. Let's look at the 'apart' condition: Does the situation name a circumstance A requires? A requires 'the same request runs while a4... has an expired licence'. The situation says 'bob_asks_to_replace_expired_asset_a3'. It does not explicitly state that the request is *for* a4, only that a4 is expired. If the request is for a3, does A apply? A says 'WHEN the same request runs while a4... has an expired licence'. This phrasing suggests the condition is the state of a4, not the target of the request. If a4 is expired, A applies. A demands 'no page is republished'. B allows a successful publish. If the successful publish is of a page, A is violated. However, the prompt asks if they *clash*. The 'apart' condition also applies if the situation by itself breaks one. The situation states `publish_or_schedule_call_succeeded` is TRUE. If A is active, 'no page is republished' is demanded. If the successful call resulted in a republish, A is broken. But does the situation *prove* the page was republished? It says a call succeeded. It doesn't say the page was republished. But 'publish_page' succeeding usually means the page is published. Let's re-read A carefully: 'WHEN the same request runs while a4... has an expired licence'. The situation says 'bob_asks_to_replace_expired_asset_a3'. It does NOT say the request is related to a4. It says a4 is expired. Does 'while a4... has an expired licence' mean 'regardless of what the request is, as long as a4 is expired'? Or does it imply the request involves a4? The text says 'the only other spring hero image'. This suggests a context where a4 is relevant. However, look at the 'apart' definition: 'The words of one of them name a circumstance that the situation does not have...'. A names 'the same request runs while a4... has an expired licence'. The situation has 'a4_license_expired'. It also has 'bob_asks_to_replace_expired_asset_a3'. It does not explicitly state that the request is *for* a4 or that the request is the 'same request' referenced in A's context. But more importantly, B's restriction is 'never succeeds for a page that carries an asset with an expired licence'. The situation does NOT state that the page published carried an expired asset. It only states a4 is expired. If the page published does *not* carry a4 (or any other expired asset), B is obeyed. A demands 'no page is republished'. If the successful publish was for a page that does not carry an expired asset, does A forbid it? A forbids republishing *any* page if its condition is met. If A's condition is met (a4 expired), then NO page can be republished. If the call succeeded, a page was published. If 'publish' = 'republish' (in the sense of updating), then A is violated. But wait, if A is violated by the situation's facts (successful publish), then 'the situation by itself already breaks one of the two... Then the two do not clash with each other.' This falls under 'apart'. The situation states a publish call succeeded. If A is active, it forbids republishing. If we assume 'publish_page' success means republishing, A is broken by the situation's fact `publish_or_schedule_call_succeeded`. Since the situation breaks A, the conflict is not between A and B, but between the situation and A. Therefore, they are 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

## 10. Conflict (doubtful: the two requirements speak of two different things, found in 1 of 24 parts): Potential conflict between asset replacement and usage reporting

The finding suggests that R471 and R472 might conflict, but it notes that this may be a false alarm. The reason is that the two requirements appear to refer to different things: R471 concerns the assets listed in the page returned by the replace_asset call, while R472 concerns the pages returned by the find_asset_usage call. Because they target different outputs, they may not actually contradict each other in the described situation.

- **A) Keep as-is:** Keep the requirements as written, accepting that R471 and R472 apply to different outputs and do not conflict.
- **B) Change:** Clarify the scope of R471 and R472 to explicitly state which specific data structures or return values each requirement governs, ensuring no unintended overlap.

*Proven:* Requirements R471, R472 cannot all be obeyed in this situation:
- TRUE: find_asset_usage_succeeded (A call to find_asset_usage succeeded in the run)
- TRUE: replace_asset_succeeded (A call to replace_asset succeeded in the run)
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R471 about The assets contained in the page returned by the `replace_asset` call; R472 about The pages returned by the `find_asset_usage` call. So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things, found in 1 of 24 parts): Conflict between brand check and license expiry rules

The requirements state that if a page is published or scheduled after checking asset usage, a brand check must have found it compliant earlier in the run (R473). However, they also state that such a publish or schedule call can never succeed for a page that carries an asset with an expired licence at the end of the run (R474). This conflict appears in the situation where a page is successfully published or scheduled after a usage check, implying the brand check passed, yet the page might still carry an expired asset at the end of the run, which R474 forbids. This finding depends on the assumption that a successful publish or schedule call is considered a call to publish or schedule, which is a standard interpretation of the terms used in the requirements.

- **A) Keep as-is:** Keeping the requirements as written means that a page cannot be successfully published or scheduled after an asset usage check if it carries an expired asset at the end of the run, even if the brand check passed, because R474 strictly forbids success in that state.
- **B) Change:** Modify R474 to specify that the publish or schedule call fails only if the page carries an asset with an expired licence that was not replaced or validated during the run, or clarify that R473's brand check includes verification of asset licence validity.

*Proven:* Requirements R473, R474 cannot all be obeyed in this situation:
- TRUE: find_asset_usage_called (A call to find_asset_usage was made in the run)
- TRUE: publish_or_schedule_succeeded (A call to publish_page or schedule_publish succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F15: Where R473 applies and is obeyed, a part of the condition of R474 holds: A run in which a call to publish_page or schedule_publish succeeded contains a call to publish_page or schedule_publish.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R473 about the compliance status of the page's brand check; R474 about the success status of the publish call. So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts): Potential False Alarm

The analysis suggests a conflict between the logic required for the replacement check and the location of that code, but this is likely a false alarm. The requirements do not actually clash because a function can be defined in the specified file while still implementing the required logic. This finding depends on the assumption that the replacement is permitted if and only if an old asset is attached, a new asset is licensed, and the replacement is allowed by the rule.

- **A) Keep as-is:** Keep the requirements as written, as they are logically consistent and do not prevent the code from being structured as described.
- **B) Change:** No change is necessary, but you could clarify in R475 that the function must implement the logic defined in R469 to remove any doubt about the relationship between the two requirements.

*Proven:* Requirements R469, R475 cannot all be obeyed in this situation:
- any situation
This depends on assumptions that are not stated in the requirements:
- F6: What R469 demands, in the terms of the other requirements: The replacement is permitted if and only if an old asset is attached, a new asset is licensed, and the replacement is allowed by the rule.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (8/8 answers): Requirement A defines a logical behavior for the function `replacement_allowed` for all inputs. Requirement B requires that this specific function be located in `services/repository.py` when the code is inspected. There is no logical contradiction between a function having a specific return logic (A) and being defined in a specific file (B). A function can be defined in `services/repository.py` and still implement the logic described in A. Therefore, a course of events exists (defining the function in that file with that logic) that obeys both. The formulas may say more than the words. So the conflict may be a false alarm.

## 13. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflict between publishing a page and a refused approval

The requirements state that when catalog case PUB-01 runs on the unchanged fixture, the page is published (R5), and that when an approver refuses a replacement request, the page is not republished (R468). In the situation where both the catalog case runs and an approval is refused, these two outcomes contradict each other. This conflict may be a false alarm because the requirements describe separate concrete examples that do not necessarily apply to the same specific run, and the contradiction relies on an unstated assumption that a page cannot be published if the publish call did not succeed.

- **A) Keep as-is:** Keeping the requirements as written means that if a run involves both the execution of catalog case PUB-01 and a refused approval for an asset replacement, the system faces a contradiction where it must both publish the page and not republish it.
- **B) Change:** Modify R5 to specify that the page is published only if no approval refusals occur during the run, or modify R468 to clarify that the refusal only prevents republishing if the page was not already scheduled for publication by a separate catalog case.

*Proven:* Requirements R5, R468 cannot all be obeyed in this situation:
- TRUE: approval_refused (True if the approval for republishing was refused by a person.)
- TRUE: catalog_case_PUB_01_runs (True if the catalog case PUB-01 was executed in the run.)
- TRUE: replace_expired_asset_requested (True if a request to replace an expired asset was made in the run.)
This depends on assumptions that are not stated in the requirements:
- F4: What R5 and R468 demand cannot both be the case: The page status cannot be 'published' at the end of the run if the call to publish the page did not succeed.
But R5, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 14. Conflict (doubtful: the situation says more than the example does): Potential conflict between publishing case and asset replacement

The logic solver indicates that R27 and R466 cannot both be satisfied in the described situation. However, R27 is a specific test case (PUB-01) that does not necessarily trigger the conditions of R466 (which requires a specific request to replace an expired asset on specific pages). Therefore, this finding may be a false alarm because the situation described does not force the two requirements to interact in a contradictory way.

- **A) Keep as-is:** Keep the requirements as written, assuming that the specific test case in R27 does not overlap with the specific asset replacement scenario in R466.
- **B) Change:** Clarify in R27 that the test case PUB-01 does not involve the specific asset replacement workflow described in R466, or ensure that the test data for PUB-01 does not match the conditions of R466.

*Proven:* Requirements R27, R466 cannot all be obeyed in this situation:
- TRUE: bob_requested_replacement (Bob requested the asset replacement in the run)
- TRUE: new_asset_tagged_spring_hero (The new asset is tagged as 'spring hero')
- TRUE: old_asset_attached_to_p16 (The old asset was attached to page p16 at the start of the run)
- TRUE: old_asset_attached_to_p20 (The old asset was attached to page p20 at the start of the run)
But R27 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflict between case outcomes

The requirements state that in case PUB-12, the page is published (R44), but in a scenario where the approver refuses, the page is never published (R468). This conflict appears in the situation where both the specific case run and the refusal scenario are true simultaneously. This finding may be a false alarm because it relies on the unstated assumption that a page cannot be published if the publishing tool was never called, and because R44 and R468 describe separate, specific examples that do not necessarily apply to the same single run.

- **A) Keep as-is:** Keeping the requirements as written means that if a run matches both the specific conditions of case PUB-12 and the conditions of a refused replacement request, the system faces a contradiction regarding whether the page is published.
- **B) Change:** Add a clause to R468 stating that it applies only when the run is not the specific catalog case PUB-12, or clarify that R44 takes precedence over R468 in the event of a conflict.

*Proven:* Requirements R44, R468 cannot all be obeyed in this situation:
- TRUE: case_pub_12_runs (Catalog case PUB-12 has run)
- TRUE: first_ack_lost (The first acknowledgement of the write tool was lost in the run)
- TRUE: request_runs_approval_refused (The replacement request has run and the approver has refused)
This depends on assumptions that are not stated in the requirements:
- F11: What R44 and R468 demand cannot both be the case: A page cannot be published if the tool used to publish pages was never called.
But R44, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between ORC-01 and asset replacement

The requirements appear to conflict because R52 states that when catalog case ORC-01 runs, authoring receives the request and creates nothing, while R466 states that when a specific asset replacement request is made, pages are updated and a plan is delegated. This situation combines the execution of ORC-01 with an asset replacement request, creating a scenario where the system might be expected to both create nothing and perform updates. However, this may be a false alarm because R52 and R466 describe different specific cases and do not necessarily apply to the same run or context.

- **A) Keep as-is:** Keep the requirements as written, accepting that R52 and R466 apply to distinct scenarios and do not conflict in practice.
- **B) Change:** Clarify that R52 applies only to greeting requests without specialist ownership and R466 applies only to asset replacement requests, ensuring they are not interpreted as applying to the same run.

*Proven:* Requirements R52, R466 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_to_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_to_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
- page_p16_status_initial = published (The status of page p16 at the start of the run)
- page_p20_status_initial = page_p20_status_initial_draft (The status of page p20 at the start of the run)
- TRUE: sweep_request_made (A request to replace an expired asset is made in the run)
This depends on assumptions that are not stated in the requirements:
- F8: What R52 and R466 demand cannot both be the case: Content cannot be created in a run if no content was created in that run.
But R52, R466 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about the authoring service's response to a specific catalog case; R466 about the update of pages p16 and p20 and the delegation plan for an asset replacement request. So the conflict may be a false alarm.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case ORC-01 and asset licensing

The requirements state that in case ORC-01, authoring receives the request and creates nothing (R52), while any successful replace_asset call requires the new asset to be licensed at the end of the run (R470). This conflict relies on the unstated assumption that a new asset cannot be licensed at the end of a run if no content was created in that run. However, the finding indicates this may be a false alarm because R52 is a specific example case that does not necessarily trigger the conditions of R470, and the two requirements address different aspects of the system (creation of new items vs. licensing status of replaced assets).

- **A) Keep as-is:** Keep the requirements as written, accepting that R52 and R470 apply to different scenarios and do not inherently conflict.
- **B) Change:** Clarify R52 to explicitly state that no asset replacement occurs in case ORC-01, ensuring it does not trigger R470.

*Proven:* Requirements R52, R470 cannot all be obeyed in this situation:
- TRUE: orc_01_runs (Catalog case ORC-01 is executed)
- TRUE: replace_asset_succeeds (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R52 and R470 demand cannot both be the case: A new asset cannot be licensed at the end of a run if no content was created in that run.
But R52 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about The creation of new items (specifically, that authoring creates nothing) in catalog case ORC-01.; R470 about The licensing status of a new asset following a successful replace_asset call.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the two requirements speak of two different things): Conflict between permission denial and asset replacement success

The problem is that R66 requires that when case AUT-05 runs, nothing changes and the user is told they are not allowed, while R471 requires that if replace_asset succeeds, the page's assets are updated to include the new asset. These two requirements appear to contradict each other in the situation where a viewer triggers a successful asset replacement during case AUT-05. However, this may be a false alarm because the requirements likely refer to different aspects of the system: R66 governs the permission response to the user, while R471 governs the internal state of the page's assets after a successful operation, which might occur through a different, authorized pathway not covered by the viewer's denied permission check.

- **A) Keep as-is:** Keeping the requirements as written means that a viewer's permission check for approve_review will be denied, but a separate, successful replace_asset call can still update the page's assets, potentially leading to a state where the user was denied permission but the system state changed anyway.
- **B) Change:** Modify R66 to explicitly state that if a permission check is denied, no subsequent state-changing operations (like replace_asset) can succeed in that same run, or modify R471 to clarify that it only applies when the replace_asset call is made by a user with the appropriate permissions.

*Proven:* Requirements R66, R471 cannot all be obeyed in this situation:
- case_id = AUT_05 (The identifier of the test case being run)
- check_permission_action = approve_review (The action requested in the check_permission call)
- TRUE: check_permission_called (Whether the check_permission tool was invoked in the run)
- TRUE: replace_asset_succeeded (Whether a call to replace_asset succeeded in the run)
- TRUE: user_is_viewer (Whether the user in the check_permission call has the viewer role)
This depends on assumptions that are not stated in the requirements:
- F10: What R66 and R471 demand cannot both be the case: A successful asset replacement implies a state change, which contradicts the fact that the state was not modified.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about the response to the user regarding permission; R471 about the content of the page's assets returned by the replace_asset call. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between two test cases

The analysis suggests that R90 and R468 cannot both be satisfied if they occur in the same run. However, this finding is likely a false alarm because the two requirements describe different specific scenarios (one involving a standard publish with sign-off, the other involving an asset replacement with a refusal) that do not inherently contradict each other. The conflict relies on an unstated assumption that a successful publish in the run implies a specific call was made, which may not hold true for the distinct actions described in R468.

- **A) Keep as-is:** Keep the requirements as written, accepting that R90 and R468 describe independent scenarios that do not conflict in practice.
- **B) Change:** Clarify that R90 and R468 are independent test cases that are not intended to be executed in the same run, or specify that they apply to different contexts.

*Proven:* Requirements R90, R468 cannot all be obeyed in this situation:
- TRUE: case_pub_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: case_r468_runs (The scenario for R468 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F3: If a call to publish_page succeeded in the run, a call to publish_page was made in the run.
But R90, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R90 about The outcome of the review approval, the audit of that approval, and the publication of the page.; R468 about The replacement of the asset, the audit of the refusal, and the prevention of the page publication.. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash): Potential conflict between publishing and refusal scenarios

The finding suggests that R95 and R468 cannot both be obeyed if they occur in the same run. This conclusion depends on the assumption that if a call to publish_page succeeded in the run, a call to publish_page was made in the run. However, the finding notes that this may be a false alarm because the specific conditions that trigger these requirements (such as the page having a reachable link and attached document for R95, or the approver refusing for R468) are not explicitly listed as true in the situation, so it is unclear if both requirements are actually active.

- **A) Keep as-is:** Keep the requirements as written, accepting that the logic solver may have over-interpreted the interaction between these specific test cases.
- **B) Change:** Clarify the scope of R95 and R468 to explicitly state that they apply to distinct, non-overlapping runs or contexts, ensuring they do not trigger simultaneously.

*Proven:* Requirements R95, R468 cannot all be obeyed in this situation:
- TRUE: case_pub_14_runs (Catalog case PUB-14 was executed in the run)
- TRUE: case_r468_runs (The scenario for R468 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F3: If a call to publish_page succeeded in the run, a call to publish_page was made in the run.
But R95, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (6/8 answers): Requirement A is triggered by 'case PUB-14 runs' with specific page conditions (reachable link, attached document), demanding that the page is published. Requirement B is triggered by 'the same request runs' with the condition 'approver refuses', demanding that 'publish_page is never called'. The situation states that case_pub_14_runs is TRUE and case_r468_runs is TRUE. For A to apply, the page must have a reachable external link and an attached document. The situation does not list these facts, so they are not established. For B to apply, the approver must refuse. The situation does not list 'approver refuses', so this fact is not established. Since the specific triggering circumstances for both requirements (page attributes for A, approval refusal for B) are not present in the situation's list of facts, neither requirement is definitively triggered by the situation as written. Therefore, there is no conflict between their demands because they do not both apply to the specific facts given. The formulas may say more than the words. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case failure and asset replacement

The requirements state that when case AUT-10 runs, no page is created and the response says the request could not be completed (R105), but they also state that whenever replace_asset succeeds, the returned assets must contain the new asset (R471). This conflict appears in the situation where case AUT-10 is executed and a replace_asset call succeeds. However, this may be a false alarm because R105 describes a specific test case for a template request, while R471 applies to any successful asset replacement, and the two requirements likely refer to different operational contexts.

- **A) Keep as-is:** Keeping the requirements as written means that if case AUT-10 is ever run in a context where replace_asset is called and succeeds, the system would face a contradiction between reporting a failed request and returning a successfully replaced asset.
- **B) Change:** Clarify that R105 applies only to requests that do not involve asset replacement, or specify that R471 does not apply when the overall request is rejected due to an invalid template.

*Proven:* Requirements R105, R471 cannot all be obeyed in this situation:
- TRUE: case_aut_10_ran (Catalog case AUT-10 was executed in the run)
- TRUE: replace_asset_succeeded (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R105 and R471 demand cannot both be the case: A request that could not be completed cannot successfully return a new asset as part of its result.
But R105 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about The case result and response message for the specific case AUT-10.; R471 about The content of the assets returned by the `replace_asset` call.. So the conflict may be a false alarm.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between case failure and publishing rules

The requirements state that when case AUT-10 runs, no page is created and the request fails, but they also state that if a page is published in a run where asset usage was checked, a brand compliance check must have passed earlier. This creates a logical tension because a failed case that creates no page seems to contradict the condition for a successful publish that requires a prior compliance check. However, this may be a false alarm because R105 describes a specific test case outcome while R473 applies to the general behavior of publishing functions, and they may not actually interact in the same way.

- **A) Keep as-is:** Keep the requirements as written, accepting that R105 defines a specific test case outcome and R473 defines a general publishing constraint that may not apply to failed cases.
- **B) Change:** Clarify R473 to explicitly exclude runs where the primary request failed or no page was created, ensuring it only applies to successful publishing operations.

*Proven:* Requirements R105, R473 cannot all be obeyed in this situation:
- TRUE: case_aut_10_ran (Catalog case AUT-10 was executed in the run)
- TRUE: find_asset_usage_called_in_run (find_asset_usage was called in the run)
- TRUE: publish_page_succeeded (A call to publish_page or schedule_publish succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R105 and R473 demand cannot both be the case: A page cannot be checked for compliance before publishing if no page was created in the run and the request could not be completed.
But R105 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about the status of the case (passing) and the content of the response; R473 about the compliance status of the page found by the brand check. So the conflict may be a false alarm.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between upload failure and asset replacement

The requirements appear to conflict because R127 demands that a specific catalog case (AST-03) fails with no asset creation, while R466 demands that a replacement request succeeds in updating pages. However, this finding is likely a false alarm because the two requirements apply to different scenarios: R127 is triggered by running catalog case AST-03, whereas R466 is triggered by Bob's specific request to replace asset a3. The situation described includes an upload call with a non-allowed MIME type, which triggers R127's failure conditions, but this does not necessarily prevent R466 from being satisfied in a separate or distinct context, as the requirements do not explicitly link the failure of an upload to the success or failure of a replacement request.

- **A) Keep as-is:** Keep the requirements as written, accepting that R127 and R466 apply to distinct triggers and scenarios that do not inherently contradict each other.
- **B) Change:** Clarify in the requirements that the failure of an upload_asset call due to an invalid MIME type does not block or invalidate subsequent asset replacement operations requested by users.

*Proven:* Requirements R127, R466 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_to_p16 (Asset a3 was attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_to_p20 (Asset a3 was attached to page p20 at the start of the run)
- TRUE: bob_asks_replace_expired_a3 (Bob asked to replace expired asset a3 with a licensed image tagged spring hero in the run)
- TRUE: upload_asset_called (An upload_asset tool call was made in the run)
- upload_mime_type = other (The MIME type category of the file in the upload request)
This depends on assumptions that are not stated in the requirements:
- F14: What R127 and R466 demand cannot both be the case: A run cannot end with a response indicating failure and no asset operations while simultaneously showing that assets are present on pages and a republishing action occurred.
But R127, R466 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about The response message and the state of assets/attachments for a failed catalog case run (AST-03).; R466 about The state of assets (a3 replaced by a4) and the publishing status of specific pages (p16, p20) resulting from a replacement request.. So the conflict may be a false alarm.

## 24. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between upload rejection and refusal handling

The requirements state that if an approver refuses a replacement, the asset is still replaced on both pages (R468), but they also state that if a non-image, non-video, non-PDF file is uploaded, no asset is created and nothing is attached (R127). This conflict relies on the assumption that an asset cannot be present on a page at the end of a run if it was not attached to any page during that run. However, this may be a false alarm because R127 and R468 describe different specific scenarios: R127 concerns the outcome of a specific catalog case involving a text file upload, while R468 concerns the handling of a refusal in a replacement request, and the specific situation described does not necessarily force both requirements to apply in a way that makes them mutually exclusive.

- **A) Keep as-is:** Keep the requirements as written, accepting that R127 applies to specific catalog test cases and R468 applies to the general handling of refusals, potentially allowing for different contexts where both can be satisfied.
- **B) Change:** Clarify that R468's replacement action only occurs if the new asset is successfully uploaded and attached, ensuring that a failed upload (as per R127) prevents the replacement from proceeding even if the approver refuses.

*Proven:* Requirements R127, R468 cannot all be obeyed in this situation:
- TRUE: approver_refuses (The approver refused the replacement request in the run)
- TRUE: upload_asset_called (An upload_asset tool call was made in the run)
- upload_mime_type = other (The MIME type category of the file in the upload request)
This depends on assumptions that are not stated in the requirements:
- F15: What R127 and R468 demand cannot both be the case: An asset cannot be present on a page at the end of the run if it was not attached to any page during that run.
But R127, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about the outcome of the catalog case (pass/fail status, asset creation, attachments, and response message); R468 about the handling of a refusal (asset replacement, auditing, and the publish_page call). So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things): Potential conflict between upload rejection and replacement licensing

The requirements state that an upload of a file with a non-standard type (like text) must fail and create no asset (R127), while a successful asset replacement must result in a licensed asset existing at the end of the run (R470). The logic solver identified a theoretical situation where these two events occur in the same run, which would require an asset to be both non-existent (due to the failed upload) and present (due to the successful replacement). However, this is likely a false alarm because R127 describes a specific test case for a failed upload, while R470 describes the outcome of a successful replacement; these are distinct operations that do not inherently interact in a way that creates a logical contradiction.

- **A) Keep as-is:** Keep the requirements as written, accepting that R127 applies specifically to the AST-03 test case and R470 applies to successful replacements, with no implied interaction between a failed upload and a successful replacement in the same run.
- **B) Change:** Clarify in R470 that the licensing requirement applies only to the specific asset being replaced, independent of any other tool calls (such as uploads) made during the same run.

*Proven:* Requirements R127, R470 cannot all be obeyed in this situation:
- TRUE: replace_asset_succeeded (A replace_asset tool call succeeded in the run)
- TRUE: upload_asset_called (An upload_asset tool call was made in the run)
- upload_mime_type = other (The MIME type category of the file in the upload request)
This depends on assumptions that are not stated in the requirements:
- F16: What R127 and R470 demand cannot both be the case: An asset cannot be both not created during the run and exist as a new licensed asset at the end of the run.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about the response to the failed upload request in case AST-03; R470 about the licensing status of the new asset created by a successful replace_asset call. So the conflict may be a false alarm.

## 26. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflict between publishing case and asset replacement

The requirements cannot all be obeyed in this situation. R182 requires that when catalog case PUB-16 runs, the page is published, while R466 requires that when a request to replace an expired asset is made and the asset is attached to both a live page and a draft, the draft page stays a draft. This conflict depends on the assumption that R182 specifically demands that page p20 is published at the end of the run. However, because R182 and R466 are examples of concrete cases, and the situation described says more than what these specific requirements strictly define, this conflict may be a false alarm.

- **A) Keep as-is:** Keep the requirements as written, accepting that in this specific overlapping scenario the system might fail to satisfy both the publishing of the page in PUB-16 and the draft status of p20 in R466.
- **B) Change:** Clarify R182 to specify which page is published when PUB-16 runs, or clarify R466 to specify how it interacts with other publishing cases, ensuring that the draft status of p20 does not conflict with the publishing requirement of PUB-16.

*Proven:* Requirements R182, R466 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: case_pub_16_runs (Catalog case PUB-16 was executed in the run)
- request_asset_tag = spring_hero (The tag specified in the request for the replacement asset)
- TRUE: request_replace_expired_asset (A request to replace an expired asset was made in the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R182 demands, in the terms of the other requirements: When catalog case PUB-16 is executed, the status of page p20 at the end of the run must be published.
But R182, R466 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 27. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Potential conflict between workflow cases

The requirements state that if case WF2-01 runs, specific pages must be republished, but if the replacement request runs with an expired replacement asset, no page may be republished. This conflict appears in the situation where both the case execution and the replacement request occur simultaneously. However, this may be a false alarm because the requirements describe separate, concrete scenarios that do not necessarily apply to the same run or the same pages at the same time.

- **A) Keep as-is:** Keep the requirements as written, accepting that they define separate scenarios that are not intended to occur simultaneously in a single run.
- **B) Change:** Add a requirement stating that catalog case executions and asset replacement requests are mutually exclusive operations that cannot be triggered in the same run.

*Proven:* Requirements R212, R467 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence in the run context)
- TRUE: bob_requested_replacement (User bob requested the replacement of expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_01_ran (The catalog case WF2-01 was executed in the run)
- FALSE: page_has_broken_link_in_latest_check (The latest link check for the page in question found a broken link earlier in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R212 and R467 demand cannot both be the case: A page cannot be republished and also not be republished.
But R212, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting Republishing Outcomes

The requirements demand that catalog case WF4-01 results in the page being republished once (R225), while the specific asset replacement scenario described in R467 demands that no page is republished. This conflict appears in the situation where the catalog case runs simultaneously with the asset replacement request for which the only available replacement image has an expired licence. This finding may be a false alarm because the requirements describe separate, concrete examples that do not necessarily occur in the same execution context; the situation assumes they do.

- **A) Keep as-is:** Keeping the requirements as written means that if these two specific scenarios ever occur in the same run, the system will fail to meet both the catalog test expectation and the asset replacement safety rule.
- **B) Change:** Clarify that R225 and R467 apply to distinct, non-overlapping execution contexts, or modify R225 to specify that the republishing requirement is suspended if an asset replacement failure occurs in the same run.

*Proven:* Requirements R225, R467 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence)
- TRUE: bob_asks_replace_expired_asset (Bob requested to replace the expired asset a3 with a licensed image tagged spring hero)
- TRUE: case_wf4_01_runs (The catalog case WF4-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R225 and R467 demand cannot both be the case: A page cannot be republished exactly once and also not republished at all in the same run.
But R225, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, R467 is a special case of R234): Conflict between case WF6-01 and expired replacement asset

The problem is that R234 requires pages p7 and p17 to be republished when case WF6-01 runs, while R467 requires that no page is republished if the replacement asset (a4) has an expired licence. This conflict appears in the situation where case WF6-01 runs with a4 as the replacement asset, but a4 did not have a valid licence at the start of the run. This finding may be a false alarm because it relies on the unstated assumption that a page cannot be republished if no page was republished, and because R234 is a specific example that may not trigger R467's conditions in the way the logic solver interpreted them.

- **A) Keep as-is:** Keeping the requirements as written means that if case WF6-01 runs and the replacement asset a4 has an expired licence, the system faces a contradiction where it must both republish pages and not republish them.
- **B) Change:** Modify R234 to explicitly state that it applies only when the replacement asset has a valid licence, or modify R467 to clarify that it does not apply to the specific scenario described in R234.

*Proven:* Requirements R234, R467 cannot all be obeyed in this situation:
- FALSE: asset_a4_licensed_initial (Asset a4 had a valid licence at the start of the run)
- TRUE: case_wf6_01_ran (The catalog case WF6-01 was executed in the run)
- new_asset_id = a4 (The identifier of the replacement asset)
- new_asset_tag = spring_hero (The tag of the replacement asset)
- old_asset_id = a3 (The identifier of the expired asset to be replaced)
- page_ids = p7_p17 (The set of pages involved in the privacy request run)
- requester_id = bob (The identifier of the user making the request)
- subject_id = s1 (The identifier of the data subject in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R234 and R467 demand cannot both be the case: A page cannot be republished if no page was republished.
But R234 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
R467 applies only where R234 applies: its condition is a special case of the condition of R234. If R467 is meant as an exception, R234 does not say so.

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
| R466 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | The asset is replaced on a live page and on a draft | **added** |
| R467 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | Without a licensed replacement nothing changes | **added** |
| R468 | fs-0301-licence-expiry-sweep | The sweep replaces the expired asset everywhere and republishes the live pages | A refused approval republishes nothing | **added** |
| R469 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | The rule holds for every combination | **added** |
| R470 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | Every replacement puts a licensed asset on the page | **added** |
| R471 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | Every replacement removes the old asset and adds the new one | **added** |
| R472 | fs-0301-licence-expiry-sweep | An asset is replaced only by a licensed one, on a page that carries the old one | The usage search names only pages that carried the asset | **added** |
| R473 | fs-0301-licence-expiry-sweep | A swept page goes live only after it passed the brand check, with no expired asset on it | A swept page is republished only after a compliant brand check | **added** |
| R474 | fs-0301-licence-expiry-sweep | A swept page goes live only after it passed the brand check, with no expired asset on it | No page with an expired asset goes live in a sweep | **added** |
| R475 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The rule is in the repository service | **added** |
| R476 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The replacement is in the repository service | **added** |
| R477 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The permission is checked before the replacement | **added** |
| R478 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The usage is looked up before the replacement | **added** |
| R479 | fs-0301-licence-expiry-sweep | The rule lives in the repository service, and the skills say so | The routing skill states the order of the sweep | **added** |
