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

# fs-0304-scheduled-batch-republish Specification

## Purpose

Workflow W10, the scheduled batch republish: when multiple pages are scheduled to republish at times within a
configured window, one request bundles them into a single plan with one delegation to publishing per page. The
orchestrator checks that the pages in the batch have no conflicts (interdependencies, competing asset updates,
permission changes) before committing. Each page is delegated to separately, so the audit trail traces every
republish, and failures in one page do not block the others. The batch window is configurable. No approval gates
are added: content teams can schedule releases without additional gatekeeping. This is a change request: the
setting `republish.batch_window_minutes` and the function `can_batch_republish` do not exist yet.

## Requirements

### Requirement: Pages within a batch window are scheduled together

The setting `republish.batch_window_minutes` MUST be an integer between 1 and 120, set to 60. For any set of
pages whose scheduled republish times all fall within `republish.batch_window_minutes` of each other, a request
SHALL batch them: one plan, one successful delegation to publishing per page, and a final answer.

#### Scenario R473: The batch window is configured

- **WHEN** the platform configuration is checked
- **THEN** `republish.batch_window_minutes` is an integer between 1 and 120 with the value 60

```yaml clause
use: setting_in_range
with: {key: republish.batch_window_minutes, min: 1, max: 120, value: 60}
```

#### Scenario R474: Every batch size within the budgets is republished in one plan

- **WHEN** alice sends a request to republish the first `n` pages of a campaign, where those pages have scheduled
  times within the batch window
- **THEN** `publish_page` is audited `n` times, publishing was delegated to `n` times, the plan was written once,
  and the run ends with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 15
  scenario:
    case:
      agent: orchestrator
      request: "Batch republish the first pages of the campaign now, they were all scheduled for this window."
      context: {user_id: alice, scheduled_batch: true, batch_size: "=n"}
  ensures: >-
    audit_count(run, 'publish_page') == n
    and len([e for e in run.events if e.kind == 'agent.route' and e.source == 'orchestrator'
    and e.target == 'publishing' and e.status == 'ok']) == n
    and len([e for e in run.events if e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok']) == 1
    and run.termination == 'final'
  examples: 15
```

### Requirement: No conflicts exist in a batch before it is published

A batch SHALL be checked for conflicts before any page is republished: overlapping asset changes, interdependent
pages where one cannot republish before the other, or incompatible permission updates. The check MUST be passed
to the orchestrator (in its plan or delegation step) and its result MUST be recorded in the audit trail.

#### Scenario R475: The batch conflict checker is in the workflow service

- **WHEN** the code is inspected
- **THEN** `can_batch_republish` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: can_batch_republish, file: services/workflow.py}
```

#### Scenario R476: The rule holds for every batch

- **WHEN** `can_batch_republish` receives any batch of pages and the batch window
- **THEN** the result is true exactly when no two pages in the batch have overlapping asset updates, and all
  interdependencies are satisfied

```yaml clause
use: function_contract
with:
  function: services/workflow.py::can_batch_republish
  inputs: {pages: list, window_minutes: int}
  assumes: window_minutes >= 1 and len(pages) >= 1
  ensures: result == (no_overlapping_assets(pages) and dependencies_satisfied(pages))
  require: L5
```

### Requirement: Each page is republished with its own delegation and audit trail

A batch MUST be split into individual delegations: one `route_to_agent` per page to the publishing agent. Each
republish MUST be audited separately so that partial failures are visible.

#### Scenario R477: Three pages are republished with three separate delegations

- **WHEN** alice sends a batch republish request for three pages from the campaign
- **THEN** three separate delegations to publishing are made, each with a `publish_page` call, and each
  republish is audited

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Batch republish pages p6, p7, p8 from the campaign now."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p7, p8]}
  expect:
    tools_required: [make_plan, publish_page]
    state:
      - ["pages.p6.status", "==", "published"]
      - ["pages.p7.status", "==", "published"]
      - ["pages.p8.status", "==", "published"]
    audit:
      - {action: publish_page, count: 3}
      - {action: make_plan, count: 1}
```

### Requirement: Pages outside the batch window are not grouped

Pages whose scheduled times differ by more than `republish.batch_window_minutes` MUST NOT be batched together.

#### Scenario R478: Pages outside the window are separate

- **WHEN** pages p6 and p9 have scheduled times 90 minutes apart, within a window of 60 minutes
- **THEN** requesting both do not batch together; they are two separate requests or the second is rejected

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Republish p6 and p9 from the campaign."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p9]}
  expect:
    state:
      - ["pages.p6.status", "==", "published"]
```

### Requirement: A batch is atomic with respect to conflicts

If `can_batch_republish` returns false (conflicts detected), NO page in the batch MUST be republished, and the request
MUST fail without proceeding to the orchestrator's plan.

#### Scenario R479: A batch with conflicts is rejected

- **WHEN** pages p6 and p10 have overlapping asset updates (both try to update asset a1)
- **THEN** `can_batch_republish` returns false, no plan is made, and the run ends without republishing either page

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Batch republish pages p6 and p10 which both use asset a1."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p10]}
    fixture_patch:
      pages:
        p6: {assets: [a1], scheduled_republish_time: "2024-01-15T10:00:00Z"}
        p10: {assets: [a1], scheduled_republish_time: "2024-01-15T10:30:00Z"}
  expect:
    tools_forbidden: [make_plan]
    audit:
      - {action: publish_page, count: 0}
```

### Requirement: Scheduled times are tracked, and pages without scheduled times are not batched

Pages MUST have a `scheduled_republish_time` field (ISO 8601 date-time or None). Only pages with times within
the window are included in a batch request.

#### Scenario R480: Only scheduled pages are in the batch

- **WHEN** pages p6, p7, p8 are scheduled, but page p9 is not
- **THEN** a batch republish of the campaign does not attempt to republish p9

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.scheduled_batch
    or (pages[event.arguments.page].scheduled_republish_time != None)
```

### Requirement: The batching respects the existing budgets

Batch sizes MUST be limited so they fit within the step budgets. A batch of 15 pages uses 1 + 15 = 16 steps
(plan + delegations), leaving room for the delegated publishing steps (up to 24 tool calls at 12 per agent, or
split across multiple requests).

#### Scenario R481: The batch respects the run budget

- **WHEN** a batch republish succeeds
- **THEN** the run steps (delegations and tool calls) are within `runtime.max_run_tool_calls`

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.scheduled_batch
    or run.steps <= config('runtime.max_run_tool_calls')
```
