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
