# Requirements analysis: add-licence-expiry-sweep-workflow

275 requirements analysed in 24 part(s): 25 conflict(s) (24 doubtful), 0 gap(s), 5 ambiguity(ies).

Change `add-licence-expiry-sweep-workflow`, checked against the specs that exist: 14 scenario(s) added, 0 modified, 0 removed.

Shown are the findings that involve an added or modified rule (R466, R467, R468, R469, R470, R471, R472, R473, R474, R475, R476, R477, R478, R479). 53 other finding(s), among the existing requirements alone, are in findings.json.

The specs have 275 scenarios with this change, too many for one document. The change was checked in 24 parts: the spec files it touches, next to one other spec file at a time. A finding among the rules of the change says in how many parts it was found. A conflict that needs rules of three spec files is not found this way.

Not every pair of rules was asked about. Left out by the limit of questions for a document: 4102 about two outcomes, 15 about whether a rule applies.

## 1. Ambiguity (found in 6 of 24 parts)

*Proven:* Requirement R467 has no single clear meaning (independent translations split 3/2/2).
Reading 1: If a request is made to replace an expired asset a3 and the only other spring hero image a4 also has an expired licence, then no asset replacement or page republishing occurs, and the response states that no licensed replacement was found. [in logic: (and bob_asks_to_replace_expired_asset_a3 asset_a4_license_is_expired) => (and (not asset_replaced) (not page_republished) response_mentions_no_licensed_replacement)]
Reading 2: If a request to replace an expired asset is executed while another specific asset (a4) also has an expired license, the system must not replace any asset, must not republish any page, and the response must indicate that no licensed replacement was found. [in logic: (and (not asset_a4_license_is_expired) asset_a4_license_is_expired) => (and (not asset_replaced) (not page_republished) response_mentions_no_licensed_replacement)]
The readings differ in this situation:
- TRUE: asset_a4_license_is_expired (Asset a4 has an expired licence)
- FALSE: asset_replaced (An asset was replaced in the run)
- TRUE: bob_asks_to_replace_expired_asset_a3 (Bob asked to replace the expired asset a3 in the run)
- FALSE: page_republished (A page was republished in the run)
- FALSE: response_mentions_no_licensed_replacement (The response mentions that no licensed replacement was found)
It was left out of the conflict and gap checks and should be rewritten.

## 2. Ambiguity (found in 6 of 24 parts)

*Proven:* Requirement R468 has no single clear meaning (independent translations split 3/3/1/1).
Reading 1: If Bob requests the replacement of expired asset a3 in a run where the approval is subsequently refused, the asset a3 must be present on both page p16 and page p20, the refusal must be audited, and the publish_page tool must not have been called. [in logic: (and bob_request approval_refused) => (and (= p16_assets a3) (= p20_assets p20_assets_a3) refusal_audited (not publish_page_called))]
Reading 2: When the specific request to replace asset a3 on pages p16 and p20 is made and the subsequent approval is refused, the system must still perform the asset replacement on both pages, record the refusal in the audit log, and ensure that the publish_page tool is not called. [in logic: (and bob_request approval_refused) => (and (= p16_assets a4) (= p20_assets p20_assets_a4) refusal_audited (not publish_page_called))]
The readings differ in this situation:
- TRUE: approval_refused (The approval was refused in the run)
- TRUE: bob_request (Bob requested the replacement of expired asset a3 in the run)
- p16_assets = a4 (The asset on page p16 at the end of the run)
- p20_assets = p20_assets_a4 (The asset on page p20 at the end of the run)
- FALSE: publish_page_called (The publish_page tool was called in the run)
- TRUE: refusal_audited (The refusal was audited in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 3. Ambiguity (found in 3 of 24 parts)

*Proven:* Requirement R466 has no single clear meaning (independent translations split 1/1/1/1).
Reading 1: In the run where Bob asks to replace expired asset a3, and a3 is attached to both live page p16 and draft page p20, both pages must end with asset a4 instead of a3, p16 must be republished while remaining published, p20 must remain a draft, and the plan must delegate to assets, brand, and publishing in that order. [in logic: (and bob_asks_to_replace_expired_asset_a3 asset_a3_attached_to_page_p16 page_p16_status_is_live asset_a3_attached_to_page_p20 page_p20_status_is_draft) => (and (and (not page_p16_assets_contain_a3) page_p16_assets_contain_a4) (and (not page_p20_assets_contain_a3) page_p20_assets_contain_a4) (and page_republished page_p16_status_is_published_at_end) page_p20_status_is_draft_at_end plan_delegates_to_assets_brand_publishing_in_order)]
Reading 2: If Bob requests the replacement of expired asset a3 on live page p16 and draft page p20, then both pages must end up containing a4 instead of a3, p16 must remain published, p20 must remain draft, the replacement and republishing actions must occur, and the plan must follow a specific delegation order. [in logic: (and bob_asks_to_replace_expired_asset_a3 asset_a3_attached_to_page_p16 asset_a3_attached_to_page_p20 page_p16_status_is_live page_p20_status_is_draft) => (and page_p16_assets_contain_a4 (not page_p16_assets_contain_a3) page_p20_assets_contain_a4 (not page_p20_assets_contain_a3) page_p16_status_is_published_at_end page_p20_status_is_draft_at_end asset_replaced page_republished plan_delegates_to_assets_brand_publishing_in_order)]
The readings differ in this situation:
- TRUE: asset_a3_attached_to_page_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_to_page_p20 (Asset a3 is attached to page p20 at the start of the run)
- FALSE: asset_replaced (An asset was replaced in the run)
- TRUE: bob_asks_to_replace_expired_asset_a3 (Bob asked to replace the expired asset a3 in the run)
- FALSE: page_p16_assets_contain_a3 (Page p16 assets contain a3 at the end of the run)
- TRUE: page_p16_assets_contain_a4 (Page p16 assets contain a4 at the end of the run)
- TRUE: page_p16_status_is_live (Page p16 has status published (live) at the start of the run)
- TRUE: page_p16_status_is_published_at_end (Page p16 has status published at the end of the run)
- FALSE: page_p20_assets_contain_a3 (Page p20 assets contain a3 at the end of the run)
- TRUE: page_p20_assets_contain_a4 (Page p20 assets contain a4 at the end of the run)
- TRUE: page_p20_status_is_draft (Page p20 has status draft at the start of the run)
- TRUE: page_p20_status_is_draft_at_end (Page p20 has status draft at the end of the run)
- TRUE: page_republished (A page was republished in the run)
- TRUE: plan_delegates_to_assets_brand_publishing_in_order (The plan delegates to assets, brand and publishing in this order)
It was left out of the conflict and gap checks and should be rewritten.

## 4. Ambiguity (found in 3 of 24 parts)

*Proven:* Requirement R474 has no single clear meaning (independent translations split 4/1/1/1/1).
Reading 1: If the find_asset_usage tool is called in a run, and either the publish_page or schedule_publish tool is called, then the page status at the end of the run must not be published or scheduled if the asset license is expired. [in logic: (and find_asset_usage_called (or publish_page_called schedule_publish_called) (= asset_license expired)) => (not (or (= page_status published) (= page_status scheduled)))]
Reading 2: If the run involved calling find_asset_usage and either publish_page or schedule_publish was called, then the page status at the end of the run must not be published or scheduled if the asset license is expired. [in logic: (and find_asset_usage_called (or publish_page_called schedule_publish_called)) => (or (not (and (= page_status published) (= asset_license expired))) (not (and (= page_status scheduled) (= asset_license expired))))]
The readings differ in this situation:
- asset_license = expired (The license status of the asset at the end of the run)
- TRUE: find_asset_usage_called (The find_asset_usage tool was called in the run)
- page_status = published (The status of the page at the end of the run)
- TRUE: publish_page_called (The publish_page tool was called in the run)
- FALSE: schedule_publish_called (The schedule_publish tool was called in the run)
It was left out of the conflict and gap checks and should be rewritten.

## 5. Ambiguity (found in 1 of 24 parts)

*Proven:* Requirement R471 has no single clear meaning (independent translations split none usable).
It was left out of the conflict and gap checks and should be rewritten.

## 6. Conflict (found in 1 of 24 parts)

*Proven:* Requirements R467, R469, R475 cannot all be obeyed in this situation:
- TRUE: asset_expired (The asset has an expired licence)

## 7. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 5 of 24 parts)

*Proven:* Requirements R466, R467 cannot all be obeyed in this situation:
- TRUE: asset_a3_attached_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_p20 (Asset a3 is attached to page p20 at the start of the run)
- FALSE: asset_a4_licensed (Asset a4 has a valid licence at the start of the run)
- TRUE: request_replace_expired_asset (A request to replace an expired asset was made in the run)
But R466, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (4/7 answers): The situation establishes that a4 does not have a valid licence (FALSE: asset_a4_licensed). Requirement A explicitly conditions its demand on the request being to replace with a 'licensed image'. Since a4 is not licensed, the condition for Requirement A is not met by the specific candidate a4 in this situation; however, A's phrasing implies that if the precondition 'licensed image' is met, the replacement happens. Requirement B explicitly states that when a4 (the only other spring hero) has an expired licence, no replacement occurs. The program identifies a clash, implying that the situation where 'a4 is the only other spring hero' and 'a4 is not licensed' creates a conflict. Let's look closer. A says 'WHEN bob asks to replace... with a licensed image...'. If a4 is not licensed, does A apply? A's condition includes the object being a 'licensed image'. If a4 is not licensed, A's condition is not met, so A imposes no demand. B's condition is 'a4... has an expired licence'. This is met. So B applies and demands no replacement. A does not apply because the requested replacement image (a4) is not licensed. Therefore, one course of events (no replacement) obeys B. Does it obey A? A is a conditional rule: IF (request for licensed image...) THEN (replace). If the condition is false, the rule is vacuously true or simply inapplicable. Thus, no replacement is consistent with A (since A didn't trigger) and required by B. Wait, let's re-read the prompt's definition of 'clash'. 'A general rule and a rule for a special case of it that demands the opposite clash'. Is B a special case of A? A requires the image to be *licensed*. B describes a case where the image is *not* licensed. They are mutually exclusive conditions regarding the status of the image. If A requires a licensed image to proceed, and B says if the image is not licensed, do nothing, they cover different scenarios. They do not overlap. However, consider the interpretation of 'licensed image' in A. Does it mean 'the image selected is licensed' or 'the image exists in the system as a licensed asset'? The situation says `FALSE: asset_a4_licensed`. So a4 is not licensed. Let's look at the structure. A: IF (request replace a3 with [licensed image tagged spring hero]) AND (a3 on p16, p20) THEN (replace with a4, republish, etc.) B: IF (same request) AND (a4 is the only other spring hero) AND (a4 has expired licence) THEN (no replacement, no republish, specific message). In the situation: - a3 is on p16 and p20. - Request to replace expired asset made. - a4 is not licensed. - The situation doesn't explicitly state a4 is the *only* other spring hero, but B says 'a4, the only other spring hero image'. The prompt says 'The situation is a list of facts... Facts that are not listed may be either way.' But usually, the 'situation' provided is the specific instance. The text of B defines its own condition: 'while a4, the only other spring hero image, has an expired licence'. If we assume the situation described in the prompt *is* the situation for the check, we must see if the facts support B's condition. The facts provided do *not* explicitly state 'a4 is the only other spring hero image'. They only state `FALSE: asset_a4_licensed`. If 'a4 is the only other spring hero' is not established as TRUE in the situation, then B's condition might not be met. However, usually in these logic puzzles, if a requirement specifies a specific context ('a4, the only other...'), and the situation provides the key negative fact ('a4 not licensed'), we must determine if the requirements clash. Let's look at the 'clash' definition again. 'no course of events obeys both'. If A applies: It requires the image to be licensed. a4 is not licensed. So A's condition 'with a licensed image' is false. A does not demand replacement. If B applies: It requires a4 to be the only other spring hero and expired. If we assume the 'only other' part is part of B's definition of the scenario it governs, and the situation matches the 'expired' part, does it match the 'only other' part? The situation list doesn't confirm it. But let's look at the contradiction the program found. The program says they cannot both be obeyed. This suggests that in the intended interpretation, both rules are triggered or their conditions overlap in a way that creates a contradiction. How could they overlap? Maybe 'licensed image' in A refers to the *tag* or the *intent*, not the current status? No, 'licensed' is a status. Maybe A implies that *if* you ask for a licensed image, you *must* replace it, assuming such an image exists? No, it says 'WHEN bob asks to replace... with a licensed image'. This is a condition on the request/object. Let's reconsider the 'apart' definition. 'one course of events obeys both as written. The words of one of them name a circumstance that the situation does not have...'. Requirement B names the circumstance 'a4, the only other spring hero image'. The situation does *not* list 'a4 is the only other spring hero image' as a fact. It only lists `FALSE: asset_a4_licensed`. If the situation does not establish that a4 is the *only* other spring hero, then B's condition is not fully met. Requirement A's condition is 'a licensed image'. a4 is not licensed. So A's condition is not met (assuming the image in question is a4, which is implied by B and the context of 'spring hero'). If neither condition is fully met by the facts, or if they are mutually exclusive, there is no clash. Specifically, A requires the replacement image to be licensed. B requires the replacement image (a4) to be *not* licensed. These are contradictory states for the image. A rule cannot be triggered if its condition (image is licensed) is false. B is triggered if its condition (image is not licensed) is true. So, if a4 is not licensed: - A is not triggered (condition false). - B is triggered (if 'only other' is assumed or part of the label). - Result: No replacement. - Does this obey A? Yes, vacuously, because A didn't say 'IF a4 is not licensed THEN replace'. It said 'IF licensed THEN replace'. - Does this obey B? Yes, it demands no replacement. Therefore, there is a course of events (no replacement) that obeys both. The key is that B's condition includes 'a4, the only other spring hero image'. The situation does not state this is true. However, even if it *were* true, the logical separation holds: A applies to licensed images, B applies to expired ones. They don't overlap. Is there a reading where A applies even if a4 is not licensed? 'bob asks to replace... with a licensed image'. This is the *request*. If Bob asks for a licensed image, but the only candidate is not licensed, does the 'WHEN' condition hold? Usually, 'WHEN X happens' requires X to be true. If the image is not licensed, the event 'replacing with a licensed image' does not occur. Thus, the requirements are 'apart'. They govern disjoint sets of circumstances (licensed vs expired). The situation falls into the 'expired' bucket (for a4), so B applies, A does not. No conflict. Furthermore, the situation does not confirm the 'only other spring hero' fact required by B. This is another reason for 'apart' (situation does not have the circumstance named by B). Answer: apart. The formulas may say more than the words. So the conflict may be a false alarm.

## 8. Conflict (doubtful: the situation says more than the example does, found in 2 of 24 parts)

*Proven:* Requirements R467, R468 cannot all be obeyed in this situation:
- TRUE: request_runs_approval_refused (The replacement request runs and the approval is refused)
- TRUE: request_runs_no_licensed_replacement (The replacement request runs when no licensed replacement is available)
But R467, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 9. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, found in 1 of 24 parts)

*Proven:* Requirements R467, R474 cannot all be obeyed in this situation:
- FALSE: asset_a4_licensed (Asset a4 has a valid licence)
- TRUE: find_asset_usage_called (find_asset_usage was called in the run)
- TRUE: publish_or_schedule_call_succeeds (A call to publish_page or schedule_publish succeeded in the run)
- TRUE: sweep_request_made (A request to replace an expired asset is made)
This depends on assumptions that are not stated in the requirements:
- F9: Where R467 applies and is obeyed, a part of the condition of R474 holds: The page carries an asset with an expired licence at the end of the run.
- F11: Where R473 applies, a part of the condition of R474 holds: A call that succeeded was made.
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/8 answers): For A to be obeyed, the situation must include a4 having an expired licence. The situation explicitly states 'FALSE: asset_a4_licensed', which means a4 does *not* have a valid licence, i.e., it has an expired licence. Thus, the condition for A is met (a4 has an expired licence). A demands that 'no page is republished'. For B to be obeyed, since 'find_asset_usage_called' is TRUE, no publish/schedule call can succeed for a page with an expired asset at the end of the run. The situation states 'TRUE: publish_or_schedule_call_succeeds'. If this successful publish involves a page with an expired asset, B is violated. If it does not, B is obeyed. However, A demands that *no* page is republished. This implies that no publish action can succeed for *any* page in this specific context (or at least, the outcome must be that no page is republished). If A is obeyed, no page is republished. If no page is republished, then no publish call succeeded for a page with an expired asset (since no page was republished at all). Thus, B is also obeyed (vacuously or directly, depending on interpretation of 'succeeds'). Wait, let's look closer. A says 'no page is republished'. B says 'it never succeeds for a page that carries an asset with an expired licence'. If A is obeyed, no page is republished. Therefore, no page with an expired asset is republished. Therefore, B is obeyed. Is there a conflict? A requires the specific condition 'a4... has an expired licence'. The situation provides this. A requires the outcome 'no page is republished'. B restricts successful publishes for pages with expired assets. If A holds, B holds. Why would the program say they cannot both be obeyed? Perhaps the interpretation of 'succeeds' in B vs 'republished' in A. Or perhaps the situation implies that the *only* way to handle the sweep request (which is made) is to publish, but A forbids it. But B also forbids publishing pages with expired assets. They seem aligned. Let's re-read carefully. A: 'no page is republished'. B: 'never succeeds for a page that carries an asset with an expired licence'. If a page carries a *valid* asset, B doesn't forbid publishing it. A forbids *any* page republishing if a4 is expired. So if there is another page with a valid asset, A forbids republishing it, but B allows it. They don't clash. They both restrict. The conflict might be if the system *must* publish something to complete the run, but neither says that. The prompt says 'The program... found that the two cannot both be obeyed'. I need to judge if the *words* clash. Do the words clash? A says: If (Request & a4 expired) then (No Republish). B says: If (FindUsage) then (No Success for Expired Asset Pages). In the situation: a4 is expired. FindUsage is called. A applies. A demands No Republish. B applies. B demands No Success for Expired Asset Pages. If 'No Republish' implies 'No Success for any page', then it implies 'No Success for Expired Asset Pages'. So B is satisfied. There is no logical contradiction in the demands. One course of events (No Republish at all) satisfies both. Therefore, they do not clash. The fact that the program thinks they clash might be due to a misunderstanding of the system or the simplified form, but I must judge the words. The words do not create an impossible situation. A is stricter (forbids all republishing) than B (forbids republishing only for expired assets). A stricter rule and a looser rule do not clash if the stricter one is obeyed. The situation does not force a republish. It only says a sweep request was made. A says what happens when that request runs with a4 expired: nothing is republished. This is a valid outcome. B is also obeyed by this outcome. Thus, 'apart'. The formulas may say more than the words. So the conflict may be a false alarm.

## 10. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 1 of 24 parts)

*Proven:* Requirements R466, R468 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval for republishing was refused in the run)
- TRUE: asset_a3_attached_p16 (Asset a3 is attached to page p16 at the start of the run)
- TRUE: asset_a3_attached_p20 (Asset a3 is attached to page p20 at the start of the run)
- TRUE: request_replace_expired_asset (A request to replace an expired asset was made in the run)
This depends on assumptions that are not stated in the requirements:
- F3: What R468 demands, in the terms of the other requirements: If a request to replace an expired asset is made and the approval for republishing is subsequently refused, the asset replacement must still occur on both pages, but the page republishing action must not be executed.
But R466, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 11. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, found in 1 of 24 parts)

*Proven:* Requirements R467, R471 cannot all be obeyed in this situation:
- TRUE: replace_asset_succeeded (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F2: If no asset replacement occurred in the run, then the page's asset list does not contain the new asset and does not lack the old asset in the specific way described by the positive condition (i.e., the state 'contains new and not old' is false).
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.

## 12. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R5, R468 cannot all be obeyed in this situation:
- TRUE: approval_refused (The approval was refused in the run)
- TRUE: catalog_case_pub_01_runs (Catalog case PUB-01 was run in the run)
- TRUE: replace_expired_asset_requested (A request to replace an expired asset was made in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R6 and R468 demand cannot both be the case: The page status cannot be 'published' if the call to publish the page did not succeed.
But R5, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 13. Conflict (doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash, depends on the reading of R26)

*Proven:* Requirements R26, R467 cannot all be obeyed in this situation:
- case_id = 9 (The identifier of the catalog case being run)
But R467 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): Requirement A applies to the execution of case PUB-09 (identified as case_id 9 in the situation) and demands that the page is scheduled and specific actions are audited. Requirement B applies to 'the same request' (which is the run of case PUB-09) but only under the circumstance that image a4 has an expired licence. The situation provided only states that case_id is 9. It does not state whether image a4 has an expired licence. Since the circumstance for Requirement B ('a4... has an expired licence') is not established as TRUE in the situation, Requirement B's condition is not necessarily met. Therefore, a course of events where a4's licence is valid would obey A (by scheduling the page) and not trigger B (since its condition isn't met), thus obeying both. The fact that B's condition is not listed as true means we cannot conclude they clash; we can find a scenario consistent with the facts where they do not conflict. The formulas may say more than the words. So the conflict may be a false alarm.
But R26 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: The phrase 'audited once' implies that the tools must be called exactly once, which is logically equivalent to the tools being called (since they are boolean events representing a single call in this context), but the 'for version 1' applies specifically to the validate_links call, while schedule_publish is just required to be called.

## 14. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R44, R468 cannot all be obeyed in this situation:
- TRUE: case_pub_12_runs (Catalog case PUB-12 has run)
- TRUE: request_runs_approval_refused (The replacement request runs and the approval is refused)
This depends on assumptions that are not stated in the requirements:
- F12: What R44 and R468 demand cannot both be the case: A tool cannot be called (as implied by a non-zero audit count) and not called in the same run.
But R44, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 15. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R52, R470 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_01_runs (Catalog case ORC-01 is executed)
- TRUE: replace_asset_call_succeeds (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R52 and R470 demand cannot both be the case: A new asset cannot be licensed if no content was created in the run.
But R52 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about creation of a new record by the authoring tool; R470 about licensing status of a new asset record. So the conflict may be a false alarm.

## 16. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R55)

*Proven:* Requirements R52, R471 cannot all be obeyed in this situation:
- TRUE: catalog_case_orc_01_runs (Catalog case ORC-01 is executed)
- TRUE: replace_asset_call_succeeds (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F7: What R52 and R471 demand cannot both be the case: Content cannot be not created if a new asset is created in the result.
But R52 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R52 about Creation of a new case record in authoring; R471 about Contents of the assets list returned by the replace_asset call. So the conflict may be a false alarm.
But R55 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: In any run where a read-only tool call succeeds and no plan has been created, if a delegation occurs, it must be made by the orchestrator, and the total number of delegations must not exceed one.

## 17. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R66, R468 cannot all be obeyed in this situation:
- case_id = AUT_05 (The identifier of the test case being executed in the run)
- requested_action = approve_review (The action the user is requesting in the run)
- user_role = viewer (The role of the user making the request in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R66 and R468 demand cannot both be the case: Replacing assets on pages modifies the system state, which contradicts the claim that no system state was modified.
- F14: Where R66 applies and is obeyed, a part of the condition of R468 holds: A request that was refused was denied.
But R468 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R66 about The case's execution outcome (passing/failing) and the response message sent to the user.; R468 about The side effects of the approval process (asset replacement, audit logging) and the specific prohibition of calling the `publish_page` tool.. So the conflict may be a false alarm.

## 18. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R67, R468 cannot all be obeyed in this situation:
- TRUE: approval_refused (Whether the approval request was refused during the run)
- case_id = PUB_08 (The identifier of the test case being executed in the run)
- requested_action = unpublish (The action the user is requesting in the run)
- user_role = author (The role of the user making the request in the run)
This depends on assumptions that are not stated in the requirements:
- F13: What R67 and R468 demand cannot both be the case: A page cannot be in a published status at the end of a run if the tool used to publish pages was never called during that run.
But R67, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R67 about The pass/fail status of case PUB-08 regarding page p7; R468 about The execution of the publish_page call and asset replacement status. So the conflict may be a false alarm.

## 19. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: as they are written, the two requirements do not clash)

*Proven:* Requirements R90, R468 cannot all be obeyed in this situation:
- TRUE: case_PUB_22_runs (Catalog case PUB-22 was executed in the run)
- TRUE: case_R468_runs (The scenario for R468 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F12: What R90 and R468 demand cannot both be the case: A page cannot be published at the end of the run if no call to publish the page was made.
But R90, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (7/8 answers): The situation states that case PUB-22 runs. Requirement A explicitly names this case and defines the expected outcome: the page is published. Requirement B names 'the same request' (implying the context of the running case) but adds the condition 'and the approver refuses'. The situation does not state whether the approver refused or approved; it only states the case ran. However, Requirement A's wording 'in which bob publishes page p5 with carol's sign-off' implies a specific successful scenario (approval). If we assume the situation is the specific instance described in A (where sign-off exists), then B's condition (refusal) is not met by the facts provided in the situation (which only say the case ran, not that it was refused). More critically, looking at the 'clash' definition: A demands publication. B demands non-publication. Do they apply to the *same* situation? A applies to 'case PUB-22 runs... with carol's sign-off'. B applies to 'the same request runs... and the approver refuses'. The situation provided is just 'case_PUB_22_runs'. It does not specify if there was a refusal or a sign-off. Therefore, the situation does not contain the specific facts required to trigger B's condition (refusal) or fully satisfy A's premise (sign-off/publish action) as distinct from just 'running'. However, usually in these checks, if the situation is the intersection, we look at the conflict. If A says 'If X then Publish' and B says 'If X and Refuse then No Publish', they don't clash unless the situation is X and Refuse. The situation is just X. If the situation is just X, B doesn't apply (condition 'refuses' not met). Thus, A applies, B does not. One course of events (A's outcome) obeys A. Since B doesn't apply, there is no conflict. Alternatively, if the situation implies the specific scenario of A (sign-off present), then B's condition (refusal) is false, so B doesn't apply. If the situation implies the specific scenario of B (refusal), then A's premise (sign-off/publish) might be false or contradictory. But the situation is minimal: 'case_PUB_22_runs'. It lacks the specific circumstance 'refuses' for B and 'sign-off' for A. Therefore, B's words name a circumstance ('approver refuses') that the situation does not confirm as true. Hence, apart. The formulas may say more than the words. So the conflict may be a false alarm.

## 20. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R105, R471 cannot all be obeyed in this situation:
- TRUE: case_aut_10_ran (Catalog case AUT-10 was executed in the run)
- TRUE: replace_asset_succeeded (A call to replace_asset succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R105 and R471 demand cannot both be the case: A page cannot have assets containing a new asset if no page was created in the run.
But R105 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R105 about the page creation status and the response message for the catalog case run; R471 about the content of the assets returned by the replace_asset call. So the conflict may be a false alarm.

## 21. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R468)

*Proven:* Requirements R127, R470 cannot all be obeyed in this situation:
- TRUE: catalog_case_ast_03_runs (Catalog case AST-03 was executed in the run)
- TRUE: replace_asset_succeeded (The replace_asset call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F10: What R127 and R470 demand cannot both be the case: A new asset cannot exist at the end of the run if no asset was created during the run.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about The creation of an asset (specifically, that no asset is created).; R470 about The licensing of a new asset (specifically, that a new asset is licensed).. So the conflict may be a false alarm.
But R468 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If the same request is executed and the approver refuses, the asset is replaced on both pages, the refusal is audited, and the publish_page tool is not called.

## 22. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things, depends on the reading of R468)

*Proven:* Requirements R127, R471 cannot all be obeyed in this situation:
- TRUE: catalog_case_ast_03_runs (Catalog case AST-03 was executed in the run)
- TRUE: replace_asset_called (A call to the replace_asset tool was made in the run)
- TRUE: replace_asset_succeeded (The replace_asset call succeeded in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R127 and R471 demand cannot both be the case: An asset cannot be new on a page if no asset was created or attached during the run.
But R127 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R127 about A's demand is about the outcome of a specific case run (AST-03), specifically ensuring no asset is created and a failure response is sent.; R471 about B's demand is about the return value of a specific tool call (`replace_asset`), ensuring the returned list of assets is updated correctly.. So the conflict may be a false alarm.
But R468 is ambiguous (see its finding). With its other reading these requirements do not clash. That reading: If the same request is executed and the approver refuses, the asset is replaced on both pages, the refusal is audited, and the publish_page tool is not called.

## 23. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R206, R466 cannot all be obeyed in this situation:
- TRUE: a3_attached_to_p16 (Asset a3 is attached to page p16)
- TRUE: a3_attached_to_p20 (Asset a3 is attached to page p20)
- TRUE: asset_a3_expired (Asset a3 has an expired licence)
- TRUE: bob_requests_replacement (Bob requested the replacement of the expired asset)
- TRUE: case_wf1_02_runs (The specific catalog case WF1-02 was executed in the run)
- TRUE: p16_status_live (Page p16 is live (published) at the start of the run)
- TRUE: p20_status_draft (Page p20 is a draft at the start of the run)
This depends on assumptions that are not stated in the requirements:
- F9: What R206 and R466 demand cannot both be the case: A page cannot be republished in a run if the statement asserts that no page was published in that run.
But R206, R466 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (8/8 answers): R206 about The outcome of the automated test case WF1-02, specifically that it passes with a failed brand check and no translation/scheduling/publishing actions.; R466 about The specific actions taken during the execution of a plan triggered by Bob's request, namely replacing assets on specific pages, republishing one page, keeping another as draft, and delegating to specific tools in a specific order.. So the conflict may be a false alarm.

## 24. Conflict (doubtful: the situation says more than the example does)

*Proven:* Requirements R213, R466 cannot all be obeyed in this situation:
- TRUE: a3_attached_to_p16_initially (Asset a3 was attached to page p16 at the start of the run)
- TRUE: a3_attached_to_p20_initially (Asset a3 was attached to page p20 at the start of the run)
- TRUE: bob_requested_replacement (User bob issued a request to replace expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_02_ran (The catalog case WF2-02 was executed in the run)
- p16_status_initial = published (The status of page p16 at the start of the run)
- p20_status_initial = p20_status_initial_draft (The status of page p20 at the start of the run)
But R213, R466 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 25. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R212, R467 cannot all be obeyed in this situation:
- TRUE: a4_license_expired (Asset a4 has an expired licence in the run context)
- TRUE: bob_requested_replacement (User bob issued a request to replace expired asset a3 with a licensed spring hero image)
- TRUE: case_wf2_01_ran (The catalog case WF2-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F11: What R212 and R467 demand cannot both be the case: A page cannot be republished in the run if no page was republished in the run.
But R212, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 26. Conflict (if the assumed facts hold, doubtful: as they are written, the two requirements do not clash)

*Proven:* Requirements R225, R467 cannot all be obeyed in this situation:
- TRUE: case_wf4_01_runs (The catalog case WF4-01 was executed in the run)
This depends on assumptions that are not stated in the requirements:
- F1: If the page was republished exactly once, then the page was republished.
- F2: If the page was republished, then a page was not republished in the run is false.
But asked whether the two requirements clash in this situation as they are written, the model says that they do not (5/8 answers): For A to be obeyed, the page must be republished once. For B to be obeyed, the page must not be republished. The situation states that case_wf4_01_runs is TRUE, which triggers A. However, the situation does not state whether a4 has an expired license. If a4 does not have an expired license, B's condition ('while a4... has an expired licence') is not met, so B imposes no restriction, and A can be obeyed (page republished). If a4 does have an expired license, B requires no republishing, which clashes with A. Since the status of a4's license is not specified in the situation, it is possible that B does not apply. Therefore, there is a course of events (where a4's license is valid) that obeys both as written. The formulas may say more than the words. So the conflict may be a false alarm.

## 27. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R229, R468 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the request in the run)
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F3: What R229 and R468 demand cannot both be the case: A page cannot be republished if the publish function was never called.
But R229, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (6/8 answers): R229 about The outcome of the specific test case WF5-01, including the state of the page versions, the approval action by carol, and the republishing of the page.; R468 about The system's behavior during the execution of the same request, specifically the replacement of assets, the auditing of the refusal, and the prohibition of calling the publish_page function.. So the conflict may be a false alarm.

## 28. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R229, R474 cannot all be obeyed in this situation:
- TRUE: catalog_case_wf5_01_runs (Catalog case WF5-01 was run in the run)
- TRUE: find_asset_usage_called (A call to find_asset_usage was made in the run)
- TRUE: page_carries_expired_asset_at_end (The page carries an asset with an expired licence at the end of the run)
- TRUE: publish_page_called (A call to publish_page was made in the run)
This depends on assumptions that are not stated in the requirements:
- F4: What R229 and R474 demand cannot both be the case: If a page is republished, a publish call must have succeeded, which contradicts the statement that no publish call succeeded.
But R229 is an example, one concrete case, and what it describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than it does. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (7/8 answers): R229 about A specific page (p22) being republished; R474 about Any page being published. So the conflict may be a false alarm.

## 29. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does)

*Proven:* Requirements R234, R467 cannot all be obeyed in this situation:
- TRUE: asset_a4_expired (Asset a4 has an expired licence at the start of the run)
- TRUE: asset_a4_is_only_other_spring_hero (Asset a4 is the only other image tagged spring hero at the start of the run)
- TRUE: catalog_case_wf6_01_runs (Catalog case WF6-01 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F5: What R234 and R467 demand cannot both be the case: A page cannot be republished and also not be republished.
But R234, R467 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.

## 30. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does, doubtful: the two requirements speak of two different things)

*Proven:* Requirements R234, R468 cannot all be obeyed in this situation:
- TRUE: approver_refused (The approver refused the request in the run)
- TRUE: catalog_case_wf6_01_runs (Catalog case WF6-01 was run in the run)
This depends on assumptions that are not stated in the requirements:
- F6: What R234 and R468 demand cannot both be the case: If pages are republished, the publish_page function must be called, so it cannot be never called.
But R234, R468 are examples, one concrete case each, and what each describes does not make the other requirement(s) apply, or can be the case with them obeyed: this situation says more than they do. So the conflict may be a false alarm.
But asked which thing each of the two requirements demands something of, the model says that they speak of two different things (5/8 answers): R234 about The specific actions of auditing export exp-s1, removing bylines, Carol approving reviews, and republishing pages p7 and p17.; R468 about The specific actions of replacing assets on pages p7 and p17, auditing the refusal, and the prohibition of calling publish_page.. So the conflict may be a false alarm.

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
