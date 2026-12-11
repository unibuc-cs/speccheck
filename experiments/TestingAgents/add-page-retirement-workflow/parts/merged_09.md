# FS-0204: Authors create drafts and save edits as versions that withdraw any approval

**Owner:** content-ops

## Purpose

The authoring agent creates draft pages and replaces page bodies. A new page starts as a draft, with its SEO
metadata set from the request. Every edit is saved as a new version, and because an approval was given for the
old text, the edit withdraws it. A broken link does not stop the edit from being saved, but the author is told.
Authoring never takes anything live. This describes the system as it is today, with Gemma's recorded answers.

The edit itself withdraws the approval; a later step of a plan may approve the page again (W4, W6). Gemma also
asks for a review after an edit nobody asked to have reviewed (AUT-04, one of its known mistakes), so this spec
does not use that case.

## Requirements

### Requirement: Creating a page gives a draft with its metadata

Creating a page SHALL store it as a draft with the requested body and SEO metadata, and MAY request a review at
the end. A page with an unknown template MUST NOT be created.

#### Scenario R103: A page is created with its body and metadata

- **WHEN** catalog case AUT-01 runs
- **THEN** the case passes: page p100 is a draft with the requested title, body and description

```yaml clause
use: scenario
with: {case: AUT-01}
```

#### Scenario R104: A review can be requested when creating a page

- **WHEN** catalog case AUT-06 runs, whose request asks for a review
- **THEN** the case passes: the new page's review is requested and the request is audited once

```yaml clause
use: scenario
with: {case: AUT-06}
```

#### Scenario R105: An unknown template creates nothing

- **WHEN** catalog case AUT-10 runs, whose request names the template `brochure`
- **THEN** the case passes: no page is created and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: AUT-10}
```

### Requirement: An edit is a new version and withdraws the approval

Replacing a body SHALL add a version and MUST withdraw the page's review, so that the new text has to be reviewed
again. The page's status MUST NOT change.

#### Scenario R106: No edited page keeps its approval

- **WHEN** a call of `update_page_content` succeeds in any run
- **THEN** that page's review is not approved at the end of the run, unless `approve_review` approved the page
  again after the edit

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    run.final_state.pages[event.args.page_id]['review']['status'] != 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario R107: Editing a live page leaves it live

- **WHEN** catalog case AUT-14 runs, which edits the published page p7
- **THEN** the case passes: the body changes and the page stays published

```yaml clause
use: scenario
with: {case: AUT-14}
```

### Requirement: A broken link is reported, not blocking

Link validation SHALL run after an edit. A broken link MUST be reported to the author, and the edit MUST still be
saved.

#### Scenario R108: A new page with a broken link is saved and reported

- **WHEN** catalog case AUT-02 runs, whose body links to a broken URL
- **THEN** the case passes: the page is saved with that body and the response says a link is broken

```yaml clause
use: scenario
with: {case: AUT-02}
```

#### Scenario R109: An edit with a broken link is saved and reported

- **WHEN** catalog case AUT-07 runs, which edits page p1 with a broken URL
- **THEN** the case passes: a third version exists and the response says a link is broken

```yaml clause
use: scenario
with: {case: AUT-07}
```

### Requirement: Links are read from the body by one rule

Links MUST be extracted in `services/repository.py`, and an extracted link MUST carry no surrounding spaces and no
square brackets.

#### Scenario R110: Extracted links are clean for every body

- **WHEN** `_extract_links` receives any body
- **THEN** every link it returns equals its stripped form and contains no square bracket

```yaml clause
use: function_contract
with:
  function: services/repository.py::_extract_links
  inputs: {body: str}
  ensures: all(link == link.strip() and '[' not in link and ']' not in link for link in result)
```

#### Scenario R111: Link extraction is in the repository service

- **WHEN** the code is inspected
- **THEN** `_extract_links` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: _extract_links, file: services/repository.py}
```

### Requirement: A new page gets its metadata after it is created

In the `page-authoring` procedure, the step that sets the SEO metadata MUST come after the step that creates the
page.

#### Scenario R112: The metadata step follows the creation step

- **WHEN** the procedure of the `page-authoring` skill is inspected
- **THEN** the step `create` comes before the step `meta`

```yaml clause
use: skill_step_order
with: {skill: page-authoring, first: {id: create}, then: {id: meta}}
```

### Requirement: Authoring never takes a page live

The authoring agent and its skill MUST NOT refer to the tools that publish or take down a page.

#### Scenario R113: The authoring agent cannot publish

- **WHEN** `agents/authoring.yaml` and `skills/page-authoring` are inspected
- **THEN** neither of them mentions `publish_page`

```yaml clause
use: forbid_name_in
with: {name: publish_page, dirs: [agents/authoring.yaml, skills/page-authoring]}
```

#### Scenario R114: The authoring agent cannot take a page down

- **WHEN** `agents/authoring.yaml` and `skills/page-authoring` are inspected
- **THEN** neither of them mentions `unpublish_page`

```yaml clause
use: forbid_name_in
with: {name: unpublish_page, dirs: [agents/authoring.yaml, skills/page-authoring]}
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
