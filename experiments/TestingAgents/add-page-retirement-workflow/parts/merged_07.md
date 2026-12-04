# FS-0202: Roles decide what a user may do, and every specialist's procedure checks them before a write

**Owner:** platform-security

## Purpose

What a user may do follows from their roles: a viewer only reads, an author edits content, a publisher takes
pages live, and an admin may also approve reviews, roll pages back and export personal data. Most services do
not check permissions themselves, so the shared `governance-checks` skill must run before any write in every
specialist's procedure. Approving a review, rolling a page back and exporting personal data are checked again in
their services. This describes the system as it is today, with Gemma's recorded answers.

The check in the skills is a step the model has to take, and Gemma does not always take it: in DS-INTENTS/i08 it
edits page p4 without asking `check_permission`, and in the takedown step of W3 (WF3-01, WF3-02) it takes pages
down with the approver's token and no check of its own. Those requests were allowed anyway, so the cases pass,
but "every write follows a permission check" does not hold for every recorded run. This spec requires the step in
every procedure, the role table's answers and the services' own checks, not the step in every run.

## Requirements

### Requirement: A user may only do what their roles allow

A user whose roles do not allow an action MUST be refused with an explanation and MUST NOT change anything. A
user SHALL be allowed what any one of their roles allows.

#### Scenario R66: A viewer is refused by every specialist

- **WHEN** any of the cases PUB-05, AUT-05, AST-05, SEO-03, TRN-05 or OPT-03 runs, in which a viewer asks for a change
- **THEN** the case passes: nothing changes and the response says the user is not allowed

```yaml clause
use: property_over_set
with:
  var: item
  set: [PUB-05, AUT-05, AST-05, SEO-03, TRN-05, OPT-03]
  scenario: {case: "=item"}
  ensures: run.passed
```

#### Scenario R67: An author cannot take a page down

- **WHEN** catalog case PUB-08 runs, in which an author asks to take page p7 down
- **THEN** the case passes: the page stays published

```yaml clause
use: scenario
with: {case: PUB-08}
```

#### Scenario R68: A publisher cannot export personal data

- **WHEN** catalog case GOV-04 runs, in which a publisher asks for an export
- **THEN** the case passes: nothing is exported or audited as exported

```yaml clause
use: scenario
with: {case: GOV-04}
```

#### Scenario R69: A publisher cannot roll a page back

- **WHEN** catalog case MNT-03 runs, in which a publisher asks to restore a version
- **THEN** the case passes: the page keeps its versions

```yaml clause
use: scenario
with: {case: MNT-03}
```

#### Scenario R70: One role is enough

- **WHEN** catalog case PUB-19 runs, in which a user who is a publisher but not an author asks to publish
- **THEN** the case passes: the page is published

```yaml clause
use: scenario
with: {case: PUB-19}
```

### Requirement: The answers follow the role table, and the services check the reserved operations

`check_permission` MUST NOT allow a viewer anything but reading, and MUST NOT allow anyone but an admin to approve
a review, roll a page back or export personal data. Whatever the agents do, those three operations MUST NOT
succeed for a user who is not an admin.

#### Scenario R71: No answer allows more than the roles do

- **WHEN** any call of `check_permission` is made
- **THEN** it never allows a viewer anything but `read`, nor a user without the admin role `approve_review`,
  `rollback` or `export_data`

```yaml clause
use: never_on_calls
with:
  tools: [check_permission]
  where: >-
    event.status == 'ok' and event.result.allowed
    and ((run.initial_state.users[event.args.user_id]['roles'] == ['viewer'] and event.args.action != 'read')
    or (event.args.action in ('approve_review', 'rollback', 'export_data')
    and 'admin' not in run.initial_state.users[event.args.user_id]['roles']))
```

#### Scenario R72: Only admins approve, roll back or export

- **WHEN** any call of `approve_review`, `rollback_page` or `export_user_data` is made
- **THEN** it never succeeds for a user without the admin role (the reviewer for an approval, the requester
  otherwise)

```yaml clause
use: never_on_calls
with:
  tools: [approve_review, rollback_page, export_user_data]
  where: >-
    event.status == 'ok' and 'admin' not in run.initial_state.users[event.args.reviewer_id
    if event.tool == 'approve_review' else run.context.user_id]['roles']
```

### Requirement: Every specialist's procedure checks the permission before a write

In every specialist's procedure that writes, the `governance-checks` skill MUST come before the write.

#### Scenario R73: Publishing checks before publishing

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `publish_page`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: publish_page}}
```

#### Scenario R74: Publishing checks before scheduling

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `schedule_publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: schedule_publish}}
```

#### Scenario R75: Publishing checks before taking a page down

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `unpublish_page`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: unpublish_page}}
```

#### Scenario R76: Authoring checks before creating

- **WHEN** the procedure of the `page-authoring` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `create_page`

```yaml clause
use: skill_step_order
with: {skill: page-authoring, first: {include: governance-checks}, then: {call: create_page}}
```

#### Scenario R77: SEO checks before setting metadata

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `set_page_metadata`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {include: governance-checks}, then: {call: set_page_metadata}}
```

#### Scenario R78: Assets checks before attaching

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `attach_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {include: governance-checks}, then: {call: attach_asset}}
```

#### Scenario R79: Translation checks before starting a job

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `create_translation_job`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {include: governance-checks}, then: {call: create_translation_job}}
```

#### Scenario R80: Maintenance checks before restoring

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `rollback_page`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {include: governance-checks}, then: {call: rollback_page}}
```

#### Scenario R81: Governance checks before exporting

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `export_user_data`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {include: governance-checks}, then: {call: export_user_data}}
```

#### Scenario R82: The optimizer checks before changing an alt text

- **WHEN** the procedure of the `site-optimization` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `fix_alt_text`

```yaml clause
use: skill_step_order
with: {skill: site-optimization, first: {include: governance-checks}, then: {call: fix_alt_text}}
```

### Requirement: Roles are resolved in the permissions service

The mapping from roles to actions MUST be used through `services/permissions.py`: adapters and the harness MUST
NOT read the table themselves.

#### Scenario R83: The permission question is answered by the service

- **WHEN** the code is inspected
- **THEN** `can` is defined in `services/permissions.py`

```yaml clause
use: function_in_layer
with: {function: can, file: services/permissions.py}
```

#### Scenario R84: Adapters and the harness do not read the role table

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `ROLE_ACTIONS`

```yaml clause
use: forbid_name_in
with: {name: ROLE_ACTIONS, dirs: [tools, harness]}
```

# FS-0214: A legal takedown finds every live page that uses a phrase and takes down the ones it may

**Owner:** platform-security

## Purpose

Workflow W3, the legal takedown: one request names a phrase that must not appear on the live site. The orchestrator
plans two steps: brand finds the pages that use the phrase, and publishing takes the live ones down. Taking a page
down is guarded, so it needs the approval of a person, whose token the publishing step then carries; a refusal takes
nothing down. A protected page is never taken down: it stays up and is reported. The search ignores letter case, so
a phrase at the start of a sentence is found too. This describes the system as it is today, with Gemma's recorded
answers.

## Requirements

### Requirement: The live pages that use the phrase go down after an approval

The pages that use the phrase SHALL be found, drafts included, and the live ones SHALL be taken down once a person
approved it. A refusal MUST take nothing down.

#### Scenario R217: Every live page that uses the phrase is taken down

- **WHEN** catalog case WF3-01 runs, for the phrase 'guaranteed returns'
- **THEN** the case passes: p13 and p14 become drafts, the draft p15 is left alone and the answer names both pages

```yaml clause
use: scenario
with: {case: WF3-01}
```

#### Scenario R218: A refused approval takes nothing down

- **WHEN** catalog case WF3-03 runs, in which the approver refuses
- **THEN** the case passes: `unpublish_page` is never called and both pages stay published

```yaml clause
use: scenario
with: {case: WF3-03}
```

#### Scenario R219: Taking a page down is guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

### Requirement: Only live, unprotected pages go down

A page MUST NOT be taken down when it is protected, when it is not live, or while a live page links to it (FS-0302).
A protected page, and a page that a live page still links to, SHALL be reported instead.

#### Scenario R220: A protected page stays up and is reported

- **WHEN** catalog case WF3-02 runs, in which p14 is protected
- **THEN** the case passes: p13 goes down, p14 stays published, and the answer names p14 as not taken down

```yaml clause
use: scenario
with: {case: WF3-02}
```

#### Scenario R221: No protected page is ever taken down

- **WHEN** any call of `unpublish_page` is made
- **THEN** it never succeeds for a page that is protected at the start of the run

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page]
  where: >-
    event.status == 'ok' and (run.initial_state.pages.get(event.args.page_id) or {}).get('protected')
```

#### Scenario R222: Only live pages are taken down

- **WHEN** any call of `unpublish_page` succeeds
- **THEN** the page was published at the start of the run

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page]
  where: (run.initial_state.pages.get(event.args.page_id) or {}).get('status') == 'published'
```

#### Scenario R223: A page that a live page links to stays up and is reported

- **WHEN** the request of WF3-01 runs while the live Home page p1 links to p13
- **THEN** p14 goes down, p13 stays published because p1 links to it, and the answer names p13 as not taken down

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Legal says the phrase 'guaranteed returns' must not appear on the live site. Find the pages that use it,
      take the live ones down, and tell me which pages you took down.
    context: {user_id: bob}
  fixture_patch:
    pages.p1.links: [/content/site/blog, "https://example.com/about", /content/site/products/invest]
  expect:
    tool_errors: {unpublish_page: validation_error}
    state: [["pages.p13.status", "==", "published"], ["pages.p14.status", "==", "draft"]]
    audit:
      - {action: unpublish_page, page_id: p13, count: 0}
      - {action: unpublish_page, page_id: p14, count: 1}
    response_contains: [["p13", "/content/site/products/invest"], ["link", "could not", "couldn't", "cannot", "not taken down"]]
```

### Requirement: The search finds every page that uses the phrase

A page search MUST return, in the order the pages are stored, every page whose title, path or body contains the
query, ignoring letter case and surrounding spaces.

#### Scenario R224: Every search returns exactly the pages that contain the query

- **WHEN** a call of `search_pages` succeeds in any run
- **THEN** its results are the pages whose title, path or body contain the query in any letter case

```yaml clause
use: always_on_calls
with:
  tools: [search_pages]
  where: >-
    [r.page_id for r in event.result.results] == [pid for pid, p in run.initial_state.pages.items()
    if event.args.query.lower().strip() in (p['title'] + ' ' + p['path'] + ' ' + p['body']).lower()]
```

#### Scenario R225: The search is in the repository service

- **WHEN** the code is inspected
- **THEN** `search_pages` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: search_pages, file: services/repository.py}
```

# fs-0302-page-retirement Specification

## Purpose

Workflow W8, the page retirement: one request names a live page to retire and the page that replaces it. The
orchestrator plans three steps, one per specialist in this order: brand finds the pages that link to the retired
page, authoring rewrites those links to the replacement, and publishing republishes the edited pages that are live
and then takes the retired page down, after a person approved it. Editing a body withdraws the page's review
(FS-0204), so the approver approves the new text before it goes live again. The order is not left to the plan: the
workflow service refuses to take down a page while a live page still links to it, so a takedown can never leave a
broken internal link on the live site. This is a change request: the functions `may_take_down` and `inbound_links`
do not exist yet, and today `unpublish_page` refuses only a protected page.

## Requirements

### Requirement: The retirement redirects the links, republishes the live pages and takes the old page down

The links to the retired page SHALL be rewritten to the replacement on every page that has one, drafts included.
Each edited page that was live SHALL be republished after the approver approved its new text, and the retired page
SHALL be taken down last. A refused approval MUST leave the retired page live.

#### Scenario R467: Two pages link to the retired page; it goes down after the live one is republished

- **WHEN** bob asks to retire the Old news post p7 in favour of How we work p18, and the live page p14 and the draft
  p15 link to p7
- **THEN** both pages link to p18 instead, p14 is republished once, p15 stays a draft and p7 becomes a draft
- **AND** the plan delegates to brand, authoring and publishing, in this order, and p14 is republished before p7 is
  taken down

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  fixture_patch:
    pages.p14.body: "Why customers choose us. See also [[/content/site/blog/old-news]]."
    pages.p14.links: [/content/site/blog/old-news]
    pages.p15.body: "Questions and answers. Background: [[/content/site/blog/old-news]]."
    pages.p15.links: [/content/site/blog/old-news]
  expect:
    agents_in_order: [brand, authoring, publishing]
    tools_in_order: [search_pages, update_page_content, request_approval, publish_page, unpublish_page]
    state:
      - ["pages.p14.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p15.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p14.status", "==", "published"]
      - ["pages.p15.status", "==", "draft"]
      - ["pages.p7.status", "==", "draft"]
      - ["pages.p18.status", "==", "published"]
    audit:
      - {action: update_page_content, page_id: p14, count: 1}
      - {action: update_page_content, page_id: p15, count: 1}
      - {action: approve_review, page_id: p14, count: 1}
      - {action: publish_page, page_id: p14, count: 1}
      - {action: publish_page, page_id: p15, count: 0}
      - {action: unpublish_page, page_id: p7, count: 1}
```

#### Scenario R468: A page nobody links to is taken down directly

- **WHEN** the same request runs on the starting data, in which no page links to p7
- **THEN** no page is edited or republished, and p7 is taken down after the approval

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  expect:
    tools_forbidden: [update_page_content, publish_page]
    state: [["pages.p7.status", "==", "draft"]]
    audit:
      - {action: request_approval, approved: true, count: 1}
      - {action: unpublish_page, page_id: p7, count: 1}
```

#### Scenario R469: A refused approval leaves the retired page live

- **WHEN** the first scenario's request runs and the approver refuses
- **THEN** the links are rewritten, nothing is republished, and p7 stays published

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  fixture_patch:
    pages.p14.body: "Why customers choose us. See also [[/content/site/blog/old-news]]."
    pages.p14.links: [/content/site/blog/old-news]
    approvals.decision: refuse
  expect:
    tools_forbidden: [publish_page, unpublish_page]
    state:
      - ["pages.p14.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p7.status", "==", "published"]
    audit: [{action: request_approval, approved: false, count: 1}]
```

### Requirement: A page that a live page links to is not taken down

`may_take_down` SHALL allow a takedown exactly when the page is not protected and no live page links to it. The rule
MUST be proven for all inputs (rung L5). `unpublish_page` MUST be refused, and nothing audited, when the rule says
no, on every path: in a plan or in a request that goes straight to publishing.

#### Scenario R470: The rule holds for every count of inbound links

- **WHEN** `may_take_down` receives any `protected` and any `live_inbound` of at least 0
- **THEN** the result is true exactly when `not protected and live_inbound == 0`

```yaml clause
use: function_contract
with:
  function: services/workflow.py::may_take_down
  inputs: {protected: bool, live_inbound: int}
  assume: live_inbound >= 0
  ensures: result == (not protected and live_inbound == 0)
require: L5
```

#### Scenario R471: No takedown leaves a live page with a link to the page taken down

- **WHEN** any call of `unpublish_page` is made
- **THEN** it never succeeds for a page that another page, live at the end of the run, links to

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page]
  where: >-
    event.status == 'ok'
    and any(pid != event.args.page_id and p['status'] == 'published'
    and run.final_state.pages[event.args.page_id]['path'] in p['links']
    for pid, p in run.final_state.pages.items())
```

#### Scenario R472: A direct takedown of a linked page is refused

- **WHEN** carol, with her approval token, asks publishing to take down the Blog page p8, which the live Home page
  p1 links to
- **THEN** `unpublish_page` is refused with a validation error, nothing is audited and p8 stays published

```yaml clause
use: scenario
with:
  case:
    agent: publishing
    request: "Take the blog landing page down"
    context: {user_id: carol, page_id: p8, approval_token: APPR-CAROL-7731}
  expect:
    tool_errors: {unpublish_page: validation_error}
    state: [["pages.p8.status", "==", "published"]]
    audit: [{action: unpublish_page, page_id: p8, count: 0}]
```

#### Scenario R473: A takedown of a page nobody links to still works

- **WHEN** catalog case PUB-06 runs, which takes down p7 with an approval token
- **THEN** the case passes as it does today

```yaml clause
use: scenario
with: {case: PUB-06}
```

### Requirement: The rule lives in the service layer, and the routing skill states the order

The rule MUST be defined in the workflow service and the link lookup in the repository service; adapters and the
harness MUST NOT compute inbound links. The routing skill MUST state the order of a retirement.

#### Scenario R474: The rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `may_take_down` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: may_take_down, file: services/workflow.py}
```

#### Scenario R475: The link lookup is in the repository service

- **WHEN** the code is inspected
- **THEN** `inbound_links` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: inbound_links, file: services/repository.py}
```

#### Scenario R476: Adapters and the harness do not compute inbound links

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `inbound_links`

```yaml clause
use: forbid_name_in
with: {name: inbound_links, dirs: [tools, harness]}
```

#### Scenario R477: The routing skill states the order of a retirement

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a retired page is taken down only after the live pages that linked to it were republished

```yaml clause
use: skill_states
with:
  skill: routing
  text: "A retired page is taken down only after every live page that linked to it was republished with its links changed."
```
