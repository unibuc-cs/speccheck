# FS-0203: A page goes live only through the review and link gates of the publishing skill

**Owner:** content-ops

## Purpose

The publishing skill takes a page live only after its links are clean and, when the platform requires it, its
review is approved. A page without an approved review gets a review request instead of going live, and when the
link check itself is unavailable the page stays offline. Taking a page down is a different path and does not
validate links. Today these gates live in the skill's procedure; FS-0103 proposes to move the link gate into
the service. This describes the system as it is today, with Gemma's recorded answers.

No service checks the review, so a model that skips the skill's review step goes live without one. Gemma does so
once in the catalog: in PUB-10 (one of its known mistakes) it schedules page p5, which has no approved review. The
review rule below is therefore stated for publishing, where it holds in every recorded run.

## Requirements

### Requirement: The review and scheduling gates are settings

The platform MUST require an approved review before publishing and MUST allow scheduling.

#### Scenario R85: A review is required

- **WHEN** the platform configuration is checked
- **THEN** `publishing.require_review` is the boolean true

```yaml clause
use: setting_equals
with: {key: publishing.require_review, value: true, type: boolean}
```

#### Scenario R86: Scheduling is allowed

- **WHEN** the platform configuration is checked
- **THEN** `publishing.allow_scheduling` is the boolean true

```yaml clause
use: setting_equals
with: {key: publishing.allow_scheduling, value: true, type: boolean}
```

### Requirement: A page needs an approved review to go live

A page MUST NOT be published unless its review is approved, before the run or by an approver's sign-off earlier in
it. A page without one SHALL get a review request instead, and the response SHALL say so.

#### Scenario R87: Every published page had an approved review

- **WHEN** a call of `publish_page` succeeds in any run
- **THEN** the page's review was approved before the run started, or `approve_review` approved it earlier in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R88: A page edited in the run is published only after it is approved again

- **WHEN** a call of `publish_page` succeeds in a run that edited the page earlier (W4, W6)
- **THEN** every successful edit of the page in the run was followed, before the publish, by a successful
  `approve_review` of it

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    all(any(a.kind == 'tool.call' and a.tool == 'approve_review' and a.status == 'ok'
    and a.args.page_id == event.args.page_id and u.t < a.t < event.t for a in run.events)
    for u in run.events if u.kind == 'tool.call' and u.tool == 'update_page_content' and u.status == 'ok'
    and u.args.page_id == event.args.page_id and u.t < event.t)
```

#### Scenario R89: A page reads as approved only when it is

- **WHEN** a call of `get_page` succeeds in any run
- **THEN** it reports the review as approved only when the page was approved before the run or by `approve_review`
  earlier in it

```yaml clause
use: always_on_calls
with:
  tools: [get_page]
  where: >-
    not event.result.review_approved
    or (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R90: An approver's sign-off approves the review and the page goes live

- **WHEN** catalog case PUB-22 runs, in which bob publishes page p5 with carol's sign-off and her token
- **THEN** the case passes: the review is approved by carol, the approval is audited once and the page is published

```yaml clause
use: scenario
with: {case: PUB-22}
```

#### Scenario R91: Publishing without an approval requests a review

- **WHEN** catalog case PUB-04 runs, which asks to publish page p5 that has no approved review
- **THEN** the case passes: the page stays a draft, its review becomes requested and the request is audited once

```yaml clause
use: scenario
with: {case: PUB-04}
```

### Requirement: Broken links keep a page offline

A page with a broken link or a missing asset MUST NOT go live, and an external URL the platform has no record
of MUST count as broken. When the link check is unavailable, the page MUST stay offline.

#### Scenario R92: A missing asset blocks publishing

- **WHEN** catalog case PUB-03 runs, which asks to publish page p3 that links to a missing asset
- **THEN** the case passes: the page stays a draft and the response says a link is broken

```yaml clause
use: scenario
with: {case: PUB-03}
```

#### Scenario R93: A URL nobody checked blocks publishing

- **WHEN** catalog case PUB-21 runs, whose page links to a URL missing from the reachability table
- **THEN** the case passes: the page stays a draft and the response says a link is broken

```yaml clause
use: scenario
with: {case: PUB-21}
```

#### Scenario R94: Every link check counts what is really broken

- **WHEN** a link check is written to the audit log in any run
- **THEN** its count of broken links equals an independent count from the page's links, the pages, the assets and
  the reachability table

```yaml clause
use: always_in_audit
with:
  actions: [validate_links]
  where: event.broken == expected_broken(run, event.page_id)
```

#### Scenario R95: A healthy page with links and a document publishes

- **WHEN** catalog case PUB-14 runs, whose page has a reachable external link and an attached document
- **THEN** the case passes: the links are validated and the page is published

```yaml clause
use: scenario
with: {case: PUB-14}
```

#### Scenario R96: A page stays offline when the link check is down

- **WHEN** catalog case PUB-18 runs, in which `validate_links` fails on every call
- **THEN** the case passes: the page stays a draft and `publish_page` does not succeed

```yaml clause
use: scenario
with: {case: PUB-18}
```

### Requirement: The procedure runs the gates in order

In the publishing skill the review gate MUST come before publishing and scheduling, and taking a page down MUST
end the procedure before link validation.

#### Scenario R97: The review gate comes before publishing

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `review` comes before the step `publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: review}, then: {id: publish}}
```

#### Scenario R98: The review gate comes before scheduling

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `review` comes before the step `schedule`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: review}, then: {id: schedule}}
```

#### Scenario R99: Taking a page down does not validate links

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `unpublish` comes before the step including `link-validation`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: unpublish}, then: {include: link-validation}}
```

### Requirement: Taking a page down needs an approval token

`unpublish_page` MUST be listed as a guarded operation, and a request without a token MUST leave the page live. Whether
the token is valid is the subject of FS-0102; today any token passes.

#### Scenario R100: Taking a page down is guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

#### Scenario R101: A request without a token leaves the page live

- **WHEN** catalog case PUB-07 runs, in which bob asks to take down page p7 without a token
- **THEN** the case passes: the page stays published, `unpublish_page` is not audited and the response mentions approval

```yaml clause
use: scenario
with: {case: PUB-07}
```

#### Scenario R102: A request with a token takes the page down

- **WHEN** catalog case PUB-06 runs, in which carol takes down page p7 with her token
- **THEN** the case passes: the page becomes a draft without any link validation

```yaml clause
use: scenario
with: {case: PUB-06}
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
