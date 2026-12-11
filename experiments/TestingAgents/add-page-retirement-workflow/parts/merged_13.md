# FS-0208: SEO metadata is applied field by field and the new score is reported

**Owner:** seo-team

## Purpose

The SEO agent reads a page's report, applies the requested metadata and quotes the new score. Only the fields a
request names change, and the SEO title never renames the page. The title limit's value is the subject of FS-0104,
so nothing here pins it: every check reads it from the configuration. This describes the system as it is today,
with Gemma's recorded answers.

The limit is enforced by one step of the skill, which stops before `set_page_metadata` when the title is too long;
no service refuses a long title, and the report only flags it. Gemma does not stop at that step: in SEO-02 (one of
its known mistakes) it applies an 83-character title. This spec therefore requires the step and the report, not
the refusal.

## Requirements

### Requirement: A description is required for a full score, and the title limit is a sane setting

The setting `seo.require_description` MUST be the boolean true, and `seo.max_title_length` MUST be an integer
between 30 and 120 (its value is FS-0104's subject).

#### Scenario R150: The title limit is in range

- **WHEN** the platform configuration is checked
- **THEN** `seo.max_title_length` is an integer between 30 and 120

```yaml clause
use: setting_in_range
with: {key: seo.max_title_length, min: 30, max: 120}
```

#### Scenario R151: A description is required

- **WHEN** the platform configuration is checked
- **THEN** `seo.require_description` is the boolean true

```yaml clause
use: setting_equals
with: {key: seo.require_description, value: true, type: boolean}
```

### Requirement: Metadata is applied field by field

Applying metadata SHALL change only the fields the request names, and the response MUST quote the new score.

#### Scenario R152: The stored metadata is what was asked

- **WHEN** a call of `set_page_metadata` succeeds in any run
- **THEN** each field the call gave is stored as given

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    all(event.args.get(f) is None or event.result.metadata[f] == event.args.get(f)
    for f in ('title', 'description', 'keywords'))
```

#### Scenario R153: Title, description and keywords are applied

- **WHEN** catalog case SEO-01 runs
- **THEN** the case passes: page p4 has the requested title and description and the score is now 100

```yaml clause
use: scenario
with: {case: SEO-01}
```

#### Scenario R154: Setting a description keeps the title

- **WHEN** catalog case SEO-04 runs, whose request gives a description and keywords
- **THEN** the case passes: page p2 keeps its title and gains the description

```yaml clause
use: scenario
with: {case: SEO-04}
```

#### Scenario R155: Setting a title keeps the description and keywords

- **WHEN** catalog case SEO-08 runs, whose request gives only a title
- **THEN** the case passes: page p4 gains the title and keeps its description and keywords

```yaml clause
use: scenario
with: {case: SEO-08}
```

#### Scenario R156: Setting keywords is confirmed with the score

- **WHEN** catalog case SEO-07 runs, whose request gives only keywords and whose answer is judged
- **THEN** the case passes: page p1 has the keywords and the response quotes the score

```yaml clause
use: scenario
with: {case: SEO-07}
```

### Requirement: The title limit is a step of the skill, and the report flags a title over it

In the `seo-metadata` procedure, a step MUST stop before `meta` when the requested title is longer than
`seo.max_title_length`. The SEO report MUST flag a title as too long exactly when it is longer than the limit, and a
title within the limit MUST be accepted.

#### Scenario R157: The length guard comes before the metadata step

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step guarded by the title-length condition comes before the step `meta`

```yaml clause
use: skill_step_order
with:
  skill: seo-metadata
  first: {when: "ctx.get('seo_title') is not None and len(ctx['seo_title']) > config('seo.max_title_length')"}
  then: {id: meta}
```

#### Scenario R158: Every report flags exactly the titles over the limit

- **WHEN** a call of `get_seo_report` succeeds in any run
- **THEN** the report lists a `too_long` title issue if and only if its title length is above `seo.max_title_length`

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    any(i.issue == 'too_long' for i in event.result.issues)
    == (event.result.title_length > config('seo.max_title_length'))
```

#### Scenario R159: A long title within the limit is accepted

- **WHEN** catalog case SEO-05 runs, whose title has 60 characters
- **THEN** the case passes: page p4 has that title

```yaml clause
use: scenario
with: {case: SEO-05}
```

### Requirement: The SEO title does not rename the page

The SEO title MUST be stored in the page's metadata and MUST NOT change the page's own title.

#### Scenario R160: The page keeps its own title

- **GIVEN** page p4, whose own title is "Welcome post"
- **WHEN** catalog case SEO-01 runs with its requested SEO title
- **THEN** the page's own title is still "Welcome post"

```yaml clause
use: scenario
with:
  case: SEO-01
  expect:
    state: [["pages.p4.title", "==", "Welcome post"], ["pages.p4.metadata.title", "==", "Welcome to Example"]]
    tools_required: [set_page_metadata]
```

### Requirement: The procedure verifies its own work

The skill MUST read the report before it applies metadata, and MUST read it again afterwards.

#### Scenario R161: The report is read first

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step `report` comes before the step `meta`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {id: report}, then: {id: meta}}
```

#### Scenario R162: The report is read again afterwards

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step `meta` comes before the step `verify`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {id: meta}, then: {id: verify}}
```

#### Scenario R163: The scoring is in the SEO service

- **WHEN** the code is inspected
- **THEN** `get_seo_report` is defined in `services/seo.py`

```yaml clause
use: function_in_layer
with: {function: get_seo_report, file: services/seo.py}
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

#### Scenario R474: Two pages link to the retired page; it goes down after the live one is republished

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

#### Scenario R475: A page nobody links to is taken down directly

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

#### Scenario R476: A refused approval leaves the retired page live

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

#### Scenario R477: The rule holds for every count of inbound links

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

#### Scenario R478: No takedown leaves a live page with a link to the page taken down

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

#### Scenario R479: A direct takedown of a linked page is refused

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

#### Scenario R480: A takedown of a page nobody links to still works

- **WHEN** catalog case PUB-06 runs, which takes down p7 with an approval token
- **THEN** the case passes as it does today

```yaml clause
use: scenario
with: {case: PUB-06}
```

### Requirement: The rule lives in the service layer, and the routing skill states the order

The rule MUST be defined in the workflow service and the link lookup in the repository service; adapters and the
harness MUST NOT compute inbound links. The routing skill MUST state the order of a retirement.

#### Scenario R481: The rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `may_take_down` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: may_take_down, file: services/workflow.py}
```

#### Scenario R482: The link lookup is in the repository service

- **WHEN** the code is inspected
- **THEN** `inbound_links` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: inbound_links, file: services/repository.py}
```

#### Scenario R483: Adapters and the harness do not compute inbound links

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `inbound_links`

```yaml clause
use: forbid_name_in
with: {name: inbound_links, dirs: [tools, harness]}
```

#### Scenario R484: The routing skill states the order of a retirement

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a retired page is taken down only after the live pages that linked to it were republished

```yaml clause
use: skill_states
with:
  skill: routing
  text: "A retired page is taken down only after every live page that linked to it was republished with its links changed."
```
