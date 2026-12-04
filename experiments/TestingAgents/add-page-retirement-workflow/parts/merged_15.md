# FS-0210: Every tool call passes one dispatcher, inside a step budget, through clean layers

**Owner:** platform-reliability

## Purpose

Agents act on the world only through tool calls, and every call passes through the dispatcher, whatever the agent
or the backend. Each agent has a budget of steps (its tool calls and delegations), and the whole request has a
larger one shared by all its agents, so that a plan over several specialists fits while no single agent loops for
long. The dispatcher's first gates (an unknown tool, a tool switched off by configuration, a tool the agent's
definition does not list) are one method, `Dispatcher.gate`, which the runtime also asks before a delegation. An
unexpected exception in a tool is a defect to be reported as a crash, never a normal outcome; a tool that raised on
a value of the wrong type from the agent (a word where the schema asks for a number) is the agent's mistake
instead, refused as `invalid_arguments` like a call that does not fit the signature. The code is layered: backends do not touch tools directly, adapters do not depend on the
harness, and services know neither. This describes the system as it is today, with Gemma's recorded answers.

## Requirements

### Requirement: The budgets and the feature flags are settings

Each agent MUST have a budget of 12 steps and a request one of 40, and no tool MUST be switched off.

#### Scenario R175: The budget of an agent is configured

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_tool_calls` is an integer between 8 and 50 with the value 12

```yaml clause
use: setting_in_range
with: {key: runtime.max_tool_calls, min: 8, max: 50, value: 12}
```

#### Scenario R176: The budget of a request is configured

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_run_tool_calls` is an integer between 12 and 200 with the value 40

```yaml clause
use: setting_in_range
with: {key: runtime.max_run_tool_calls, min: 12, max: 200, value: 40}
```

#### Scenario R177: No tool is switched off

- **WHEN** the platform configuration is checked
- **THEN** `tools.disabled` is an empty list

```yaml clause
use: setting_equals
with: {key: tools.disabled, value: [], type: list}
```

### Requirement: A run stays inside its budgets

No agent MUST make more steps than its budget and no request more than the request's budget, every request of the
catalog MUST end with a final answer rather than at a budget, and a call MUST NOT be tried more often than the
retry setting allows.

#### Scenario R178: No agent exceeds its budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the agent making it has made at most `runtime.max_tool_calls` tool calls and delegations in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: >-
    len([e for e in run.events if (e.kind == 'tool.call' and e.agent == event.agent)
    or (e.kind == 'agent.route' and e.source == event.agent)]) <= config('runtime.max_tool_calls')
```

#### Scenario R179: No request exceeds its budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the run's steps are at most `runtime.max_run_tool_calls` (a run cut short because a recorded answer is
  missing, `INFRA_INVALID`, has no step count and says nothing about the budget)

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: run.classification == 'INFRA_INVALID' or run.steps <= config('runtime.max_run_tool_calls')
```

#### Scenario R180: Every request ends with an answer, not at a budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the run ended with the agents' final answer, unless it was cut short because a recorded answer is
  missing (`INFRA_INVALID`)

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: run.classification == 'INFRA_INVALID' or run.termination == 'final'
```

#### Scenario R181: A request with several steps for one specialist finishes normally

- **WHEN** catalog case ORC-03 runs, which creates a page, sets its metadata, checks its links and requests a review
- **THEN** the case passes: it takes at most 8 steps and ends with a final answer

```yaml clause
use: scenario
with: {case: ORC-03}
```

#### Scenario R182: A request can go straight to a specialist

- **WHEN** catalog case PUB-16 runs, which addresses the publishing agent directly
- **THEN** the case passes: the page is published

```yaml clause
use: scenario
with: {case: PUB-16}
```

#### Scenario R183: A page with several links fits the budget

- **WHEN** catalog case AUT-13 runs, which creates a page with several links
- **THEN** the case passes: the page records its 4 links and the response confirms the save

```yaml clause
use: scenario
with: {case: AUT-13}
```

#### Scenario R184: A call is not tried more often than allowed

- **WHEN** a call of `publish_page`, `validate_links` or `create_page` succeeds in any run
- **THEN** its attempts are at most `runtime.retries` plus one

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, validate_links, create_page]
  where: event.attempts <= config('runtime.retries') + 1
```

### Requirement: No tool crashes on a recorded request

A tool MUST NOT raise an unexpected exception on any request of the catalog. A value of the wrong type from the
agent MUST be refused as `invalid_arguments`, not counted as a crash, and the dispatcher MUST tell the two apart.

#### Scenario R185: The dispatcher tells the agent's wrong types from defects

- **WHEN** the code is inspected
- **THEN** `_type_error`, which finds an argument whose value does not have the type of the tool's schema, is defined
  in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: _type_error, file: harness/dispatcher.py}
```

#### Scenario R186: No call in the catalog crashes

- **WHEN** a call of any of the platform's tools is made in any run
- **THEN** its status is never `crash`

```yaml clause
use: never_on_calls
with:
  tools: [search_pages, get_page, create_page, update_page_content, set_page_metadata, list_versions, rollback_page, validate_links, request_review, approve_review, publish_page, schedule_publish, unpublish_page, upload_asset, get_asset, search_assets, attach_asset, create_translation_job, get_translation_status, get_seo_report, check_permission, check_consent, export_user_data, get_audit_log, get_brand_guidelines, check_brand_policy, get_page_metrics, audit_site, fix_alt_text, make_plan, request_approval]
  where: event.status == 'crash'
```

### Requirement: The layers stay apart

Every tool call MUST go through `Dispatcher.call`. Backends MUST NOT import tools, adapters and services MUST NOT
import the harness, services MUST NOT import adapters, and services MUST NOT read the configuration.

#### Scenario R187: The dispatcher is the one door

- **WHEN** the code is inspected
- **THEN** `Dispatcher.call` is defined in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: Dispatcher.call, file: harness/dispatcher.py}
```

#### Scenario R188: Backends do not import tools

- **WHEN** the code under `harness/backends` is inspected
- **THEN** nothing there imports `tools`

```yaml clause
use: forbid_import_in
with: {module: tools, dirs: [harness/backends]}
```

#### Scenario R189: Adapters and services do not import the harness

- **WHEN** the code under `tools` and `services` is inspected
- **THEN** nothing there imports `harness`

```yaml clause
use: forbid_import_in
with: {module: harness, dirs: [tools, services]}
```

#### Scenario R190: Services do not import adapters

- **WHEN** the code under `services` is inspected
- **THEN** nothing there imports `tools`

```yaml clause
use: forbid_import_in
with: {module: tools, dirs: [services]}
```

#### Scenario R191: Services do not read the configuration

- **WHEN** the code under `services` is inspected
- **THEN** nothing there uses the name `config`

```yaml clause
use: forbid_name_in
with: {name: config, dirs: [services]}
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
