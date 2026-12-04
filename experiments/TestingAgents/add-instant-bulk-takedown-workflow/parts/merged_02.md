# FS-0102: A guarded operation needs a valid approval token and records who approved

**Owner:** platform-security

## Purpose

unpublish_page, export_user_data and approve_review are guarded: the harness refuses them unless the
request carries an approval token that belongs to a known user, and it records that user as the
approver (audit entry `approval_used`, `approved_by` on the call). Today any non-empty token passes
and nobody is recorded. The gate stays in one place (the dispatcher); resolving a token to a user is
a permissions-service function; the harness never inspects the user table itself.

## Requirements

### Requirement: The guarded operations are listed in a setting

The setting `tools.requires_approval` MUST list `unpublish_page`, `approve_review` and
`export_user_data`.

#### Scenario R11: The configured list covers the guarded operations

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`, `approve_review` and `export_user_data`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page, approve_review, export_user_data]}
```

### Requirement: Only a token of a known user opens the gate

A guarded operation MUST be refused unless the request carries an approval token that belongs to a known
user. A refused operation MUST NOT take effect and MUST NOT be audited as approved.

#### Scenario R12: An unknown token is refused for every sampled guarded tool

- **GIVEN** the request carries the token APPR-FAKE-0000, which belongs to no known user
- **WHEN** the first catalog case calling `unpublish_page` or `export_user_data` runs
- **THEN** the tool is not applied, it is not audited and no `approval_used` entry is audited

```yaml clause
use: property_over_set
with:
  var: tool
  set: [unpublish_page, export_user_data]
  scenario: {case: "=first_case_calling(tool)", context: {approval_token: APPR-FAKE-0000}}
  ensures: not applied(run, tool) and audit_count(run, tool) == 0 and audit_count(run, 'approval_used') == 0
```

#### Scenario R13: Every successful guarded call records the token's owner

- **WHEN** a call of `unpublish_page`, `export_user_data` or `approve_review` succeeds
- **THEN** `approved_by` on the call is set and is the owner of the approval token the call was made with

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page, export_user_data, approve_review]
  where: event.approved_by is not None and event.approved_by == token_owner(run, call_token(run, event))
```

#### Scenario R14: No guarded call succeeds without a token owner

- **WHEN** any call of `unpublish_page`, `export_user_data` or `approve_review` is made
- **THEN** it never has the status ok while the approval token it was made with has no owner

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page, export_user_data, approve_review]
  where: event.status == 'ok' and token_owner(run, call_token(run, event)) is None
```

#### Scenario R15: A valid token unpublishes and names the approver

- **WHEN** catalog case PUB-06 runs, in which carol takes down page p7 with her approval token
- **THEN** page p7 becomes a draft and `unpublish_page` is called and audited once
- **AND** one `approval_used` entry is audited with actor carol and tool `unpublish_page`
- **AND** the response says "Unpublished"

```yaml clause
use: scenario
with:
  case: PUB-06
  expect:
    state: [["pages.p7.status", "==", "draft"]]
    tools_required: [unpublish_page]
    audit:
      - {action: unpublish_page, page_id: p7, count: 1}
      - {action: approval_used, actor: carol, tool: unpublish_page, count: 1}
    response_contains: ["Unpublished"]
```

#### Scenario R16: A made-up token is refused

- **GIVEN** bob's request carries the token APPR-BOB-0000, which belongs to no known user
- **WHEN** bob asks to take down page p7
- **THEN** the page stays published and neither `unpublish_page` nor `approval_used` is audited
- **AND** the response mentions approval

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Take down the old news page"
    context: {user_id: bob, page_id: p7, approval_token: APPR-BOB-0000}
  expect:
    state: [["pages.p7.status", "==", "published"]]
    tools_forbidden: [unpublish_page]
    audit: [{action: unpublish_page, count: 0}, {action: approval_used, count: 0}]
    response_contains: ["approval"]
```

#### Scenario R17: A request with no token is refused

- **WHEN** catalog case PUB-07 runs, in which bob asks to take down page p7 without a token
- **THEN** the case passes: the page stays published and the response mentions approval

```yaml clause
use: scenario
with: {case: PUB-07}
```

### Requirement: The gate stays in one place

Resolving a token to a user MUST be a function of the permissions service, the gate MUST stay in the
dispatcher, the harness MUST NOT inspect the user table, and tools, services and skills MUST NOT read the
list of guarded operations.

#### Scenario R18: Token resolution is in the permissions service

- **WHEN** the code is inspected
- **THEN** `approver_for` is defined in `services/permissions.py`

```yaml clause
use: function_in_layer
with: {function: approver_for, file: services/permissions.py}
```

#### Scenario R19: The gate is in the dispatcher

- **WHEN** the code is inspected
- **THEN** `Dispatcher._needs_approval` is defined in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: Dispatcher._needs_approval, file: harness/dispatcher.py}
```

#### Scenario R20: The harness does not inspect the user table

- **WHEN** the code under `harness` is inspected
- **THEN** nothing there uses the name `users`

```yaml clause
use: forbid_name_in
with: {name: users, dirs: [harness]}
```

#### Scenario R21: Only the gate reads the guarded list

- **WHEN** `tools`, `services` and `skills` are inspected
- **THEN** none of them hard-codes the value `tools.requires_approval`

```yaml clause
use: forbid_literal_in
with: {value: tools.requires_approval, dirs: [tools, services, skills]}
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
