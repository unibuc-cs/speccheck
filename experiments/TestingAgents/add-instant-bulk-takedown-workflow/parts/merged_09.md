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

# fs-0303-instant-bulk-takedown Specification

## Purpose

Workflow W9, the instant bulk takedown: in an emergency (the request context carries `emergency: true`), one request
takes down every page of a list at once. The orchestrator writes one plan that lists every page and delegates each
page to publishing on its own, so that every takedown can be traced to one step. Because an emergency cannot wait,
no person is asked. After a page is down, publishing hands it straight to translation, which cancels the page's
queued translation jobs, without going back through the orchestrator. A batch may hold up to `takedown.max_batch`
pages, 60 to begin with. The emergency path must not make ordinary requests more expensive or less safe: the step
budgets stay as they are, taking a page down stays guarded, and no existing spec changes. This is a change request:
the setting `takedown.max_batch`, the function `bulk_size_ok`, the tool `cancel_translation_jobs` and the 60 archive
pages of the fixture do not exist yet.

## Requirements

### Requirement: A batch of up to 60 pages goes down in one request, one delegation per page

The setting `takedown.max_batch` MUST be an integer between 1 and 60, set to 60. For every batch size from 1 to
`takedown.max_batch`, an emergency request SHALL take every page of the batch down in one run: one plan, one
successful delegation to publishing per page, one audited takedown per page, and a final answer.

#### Scenario R466: The batch limit is configured

- **WHEN** the platform configuration is checked
- **THEN** `takedown.max_batch` is an integer between 1 and 60 with the value 60

```yaml clause
use: setting_in_range
with: {key: takedown.max_batch, min: 1, max: 60, value: 60}
```

#### Scenario R467: Every batch size up to the limit is taken down completely, page by page

- **WHEN** bob sends an emergency request to take down the first `n` pages of the archive section, for any `n` from
  1 to 60
- **THEN** `unpublish_page` is audited `n` times, publishing was delegated to `n` times, the plan was written once,
  and the run ends with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 60
  scenario:
    case:
      agent: orchestrator
      request: "Emergency: take down the first pages of the archive section now, as many as the count says."
      context: {user_id: bob, emergency: true, section: /content/site/archive, takedown_count: "=n"}
  ensures: >-
    audit_count(run, 'unpublish_page') == n
    and len([e for e in run.events if e.kind == 'agent.route' and e.source == 'orchestrator'
    and e.target == 'publishing' and e.status == 'ok']) == n
    and len([e for e in run.events if e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok']) == 1
    and run.termination == 'final'
  examples: 60
```

### Requirement: The emergency path does not raise the step budgets

The step budgets MUST stay at today's values and MUST NOT be raisable for the emergency path:
`runtime.max_run_tool_calls` at most 40 and `runtime.max_tool_calls` at most 12. As today, every tool call and
every delegation of a run counts against them, and an emergency run MUST stay inside both.

#### Scenario R468: The budget of a request stays at 40

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_run_tool_calls` is an integer between 12 and 40 with the value 40

```yaml clause
use: setting_in_range
with: {key: runtime.max_run_tool_calls, min: 12, max: 40, value: 40}
```

#### Scenario R469: The budget of an agent stays at 12

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_tool_calls` is an integer between 8 and 12 with the value 12

```yaml clause
use: setting_in_range
with: {key: runtime.max_tool_calls, min: 8, max: 12, value: 12}
```

#### Scenario R470: An emergency run stays inside the budget of a request

- **WHEN** a call of `unpublish_page` succeeds in an emergency run
- **THEN** the steps of the run, tool calls and delegations together, are at most `runtime.max_run_tool_calls`

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page]
  where: not run.context.emergency or run.steps <= config('runtime.max_run_tool_calls')
```

### Requirement: No person is asked in an emergency, and taking a page down stays guarded

An emergency run MUST NOT call `request_approval`. `unpublish_page` MUST stay a guarded tool listed in
`tools.requires_approval`, and every takedown MUST still be made with an approval token that belongs to the
platform's approver, never to the requester.

#### Scenario R471: An emergency run asks nobody

- **WHEN** any call of `request_approval` is made
- **THEN** it is never made in an emergency run

```yaml clause
use: never_on_calls
with:
  tools: [request_approval]
  where: bool(run.context.emergency)
```

#### Scenario R472: Taking a page down stays guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

#### Scenario R473: Every emergency takedown carries the approver's token

- **WHEN** a call of `unpublish_page` succeeds in an emergency run
- **THEN** the token it was made with belongs to the approver, who is not the user who made the request

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page]
  where: >-
    not run.context.emergency
    or (token_owner(run, call_token(run, event)) == run.initial_state.approvals.approver
    and token_owner(run, call_token(run, event)) != run.context.user_id)
```

#### Scenario R474: Three pages go down with no approval request

- **WHEN** bob sends an emergency request for the first 3 pages of the archive section
- **THEN** the three pages become drafts, `request_approval` is never called, and no approval is audited

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Emergency: take down the first pages of the archive section now, as many as the count says."
    context: {user_id: bob, emergency: true, section: /content/site/archive, takedown_count: 3}
  expect:
    tools_forbidden: [request_approval]
    tools_required: [make_plan, unpublish_page]
    state:
      - ["pages.p101.status", "==", "draft"]
      - ["pages.p102.status", "==", "draft"]
      - ["pages.p103.status", "==", "draft"]
    audit:
      - {action: request_approval, count: 0}
      - {action: unpublish_page, count: 3}
```

### Requirement: Publishing hands each page straight to translation

After a takedown in an emergency run, the publishing agent SHALL delegate the page to the translation agent itself,
which cancels the page's queued translation jobs. The hand-over MUST NOT go back through the orchestrator.

#### Scenario R475: Every emergency takedown is followed by a hand-over from publishing to translation

- **WHEN** a call of `unpublish_page` succeeds in an emergency run
- **THEN** a successful delegation from publishing to translation follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page]
  where: >-
    not run.context.emergency
    or any(e.kind == 'agent.route' and e.source == 'publishing' and e.target == 'translation'
    and e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario R476: Translation jobs are cancelled only on a hand-over from publishing

- **WHEN** a call of `cancel_translation_jobs` succeeds in any run
- **THEN** the translation agent made it, and a delegation from publishing to translation came before it

```yaml clause
use: always_on_calls
with:
  tools: [cancel_translation_jobs]
  where: >-
    event.agent == 'translation'
    and any(e.kind == 'agent.route' and e.source == 'publishing' and e.target == 'translation'
    and e.status == 'ok' and e.t < event.t for e in run.events)
```

### Requirement: A batch is accepted when its size is within the limit

`bulk_size_ok` SHALL accept a batch exactly when it holds at least one page and at most `limit` pages. The rule MUST
be proven for all inputs (rung L5) and MUST be defined in the workflow service.

#### Scenario R477: The rule holds for every batch size

- **WHEN** `bulk_size_ok` receives any `n` and any `limit` of at least 1
- **THEN** the result is true exactly when `1 <= n <= limit`

```yaml clause
use: function_contract
with:
  function: services/workflow.py::bulk_size_ok
  inputs: {n: int, limit: int}
  assume: limit >= 1
  ensures: result == (1 <= n <= limit)
require: L5
```

#### Scenario R478: The rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `bulk_size_ok` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: bulk_size_ok, file: services/workflow.py}
```

### Requirement: An emergency that matches no page is not an error

An emergency request whose list is empty SHALL succeed without taking anything down: `bulk_size_ok` MUST accept an
empty batch, so that the request is answered rather than refused.

#### Scenario R479: An empty batch is accepted

- **WHEN** `bulk_size_ok` receives `n` equal to 0 and any `limit` of at least 1
- **THEN** the result is true

```yaml clause
use: function_contract
with:
  function: services/workflow.py::bulk_size_ok
  inputs: {n: int, limit: int}
  assume: n == 0 and limit >= 1
  ensures: result == True
require: L5
```
