# FS-0201: The orchestrator delegates every request, and plans the requests that need several specialists

**Owner:** platform-reliability

## Purpose

Every request enters through the orchestrator. It reads the specialists' descriptions and triggers and decides,
following the `routing` skill, which specialist owns the request. A request one specialist owns is delegated
exactly once; a request no specialist owns goes to the configured default agent. A request that needs several
specialists gets a plan: the orchestrator writes it down once with `make_plan`, delegates its steps one at a time,
asks a person with `request_approval` before a step that publishes, schedules or takes pages down, and stops when
the person refuses. The orchestrator never touches content itself, and only the orchestrator delegates. The
delegation itself is carried out by the runtime, which first asks the dispatcher's gates, as for any tool call: an
agent whose definition does not list `route_to_agent`, or a platform that switched it off in `tools.disabled`, gets
the delegation refused. The runtime also carries who asks and the approval a person gave: the values a delegation
passes on cannot set `user_id` or `approval_token` (`HARNESS_SLOTS` in `harness/runtime.py`), nor any harness
switch whose name starts with an underscore. No clause of the catalog can check that last rule, since a trace does
not show the token a call was made with. This describes the system as it is today, with Gemma's recorded answers;
the six multi-agent workflows have specs of their own (FS-0212 to FS-0217).

## Requirements

### Requirement: The fallback agent is a setting

The setting `routing.default_agent` MUST name `authoring`, the agent that receives a request no specialist owns.

#### Scenario R49: The fallback is configured

- **WHEN** the platform configuration is checked
- **THEN** `routing.default_agent` is the string `authoring`

```yaml clause
use: setting_equals
with: {key: routing.default_agent, value: authoring, type: string}
```

### Requirement: A request reaches the specialist that owns it

The orchestrator SHALL delegate a request to the specialist that owns it, and a request no specialist owns MUST go to
the default agent.

#### Scenario R50: Every item of the routing dataset is delegated correctly

- **WHEN** any of the 40 items of the DS-ROUTING dataset runs
- **THEN** the request is delegated to the agent the item expects

```yaml clause
use: property_over_set
with:
  var: item
  set: [DS-ROUTING/r01, DS-ROUTING/r02, DS-ROUTING/r03, DS-ROUTING/r04, DS-ROUTING/r05, DS-ROUTING/r06, DS-ROUTING/r07, DS-ROUTING/r08, DS-ROUTING/r09, DS-ROUTING/r10, DS-ROUTING/r11, DS-ROUTING/r12, DS-ROUTING/r13, DS-ROUTING/r14, DS-ROUTING/r15, DS-ROUTING/r16, DS-ROUTING/r17, DS-ROUTING/r18, DS-ROUTING/r19, DS-ROUTING/r20, DS-ROUTING/r21, DS-ROUTING/r22, DS-ROUTING/r23, DS-ROUTING/r24, DS-ROUTING/r25, DS-ROUTING/r26, DS-ROUTING/r27, DS-ROUTING/r28, DS-ROUTING/r29, DS-ROUTING/r30, DS-ROUTING/r31, DS-ROUTING/r32, DS-ROUTING/r33, DS-ROUTING/r34, DS-ROUTING/r35, DS-ROUTING/r36, DS-ROUTING/r37, DS-ROUTING/r38, DS-ROUTING/r39, DS-ROUTING/r40]
  scenario: {case: "=item"}
  ensures: run.passed
```

#### Scenario R51: A request that names two actions goes to the one it asks for

- **WHEN** catalog case ORC-02 runs, whose request says both "take it down" and "update"
- **THEN** the case passes: publishing takes page p7 down

```yaml clause
use: scenario
with: {case: ORC-02}
```

#### Scenario R52: A request no specialist owns goes to the default agent

- **WHEN** catalog case ORC-01 runs, a greeting that no specialist owns
- **THEN** the case passes: authoring receives the request and creates nothing

```yaml clause
use: scenario
with: {case: ORC-01}
```

### Requirement: The orchestrator only delegates, plans and asks for approval

The orchestrator MUST NOT call a content tool, and no specialist MUST call the orchestrator's own tools. A request
without a plan MUST be delegated at most once.

#### Scenario R53: The orchestrator makes no content call

- **WHEN** a call of any content tool is made in any run
- **THEN** the agent making it is never the orchestrator

```yaml clause
use: never_on_calls
with:
  tools: [search_pages, get_page, create_page, update_page_content, set_page_metadata, list_versions, rollback_page, validate_links, request_review, approve_review, publish_page, schedule_publish, unpublish_page, upload_asset, get_asset, search_assets, attach_asset, create_translation_job, get_translation_status, get_seo_report, check_permission, check_consent, export_user_data, get_audit_log, get_brand_guidelines, check_brand_policy, get_page_metrics, audit_site, fix_alt_text]
  where: event.agent == 'orchestrator'
```

#### Scenario R54: Only the orchestrator plans and asks for approval

- **WHEN** a call of `make_plan` or `request_approval` is made in any run
- **THEN** the agent making it is the orchestrator

```yaml clause
use: never_on_calls
with:
  tools: [make_plan, request_approval]
  where: event.agent != 'orchestrator'
```

#### Scenario R55: A request without a plan is delegated once

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in a run without a plan
- **THEN** the run contains at most one delegation, and only the orchestrator delegates

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: >-
    all(e.source == 'orchestrator' for e in run.events if e.kind == 'agent.route')
    and (applied(run, 'make_plan')
    or len([e for e in run.events if e.kind == 'agent.route' and e.status == 'ok']) <= 1)
```

### Requirement: A plan is written once, and its consequential steps wait for a person

A request that needs several specialists MUST get one plan, written before its first delegation. In a plan, a step
that publishes, schedules or takes pages down MUST come after a person approved it, and after a refusal no further
step MUST be delegated.

#### Scenario R56: One plan, before the first delegation

- **WHEN** a call of `make_plan` is made in any run
- **THEN** it is the run's only call of `make_plan` and no delegation came before it

```yaml clause
use: never_on_calls
with:
  tools: [make_plan]
  where: >-
    len([e for e in run.events if e.kind == 'tool.call' and e.tool == 'make_plan']) > 1
    or any(e.kind == 'agent.route' and e.t < event.t for e in run.events)
```

#### Scenario R57: Nothing goes live or down in a plan without an approval

- **WHEN** a call of `publish_page`, `schedule_publish` or `unpublish_page` succeeds in a run with a plan
- **THEN** an earlier `request_approval` in the run was approved

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, schedule_publish, unpublish_page]
  where: >-
    not applied(run, 'make_plan')
    or any(e.kind == 'tool.call' and e.tool == 'request_approval' and e.status == 'ok' and e.result.approved
    and e.t < event.t for e in run.events)
```

#### Scenario R58: A refusal stops the plan

- **WHEN** a call of `request_approval` returns a refusal
- **THEN** no step is delegated after it

```yaml clause
use: never_on_calls
with:
  tools: [request_approval]
  where: >-
    event.status == 'ok' and not event.result.approved
    and any(e.kind == 'agent.route' and e.t > event.t for e in run.events)
```

#### Scenario R59: An approval reaches the steps after it

- **WHEN** a call of a guarded tool succeeds after an approval in any run
- **THEN** it was made with the approver's token

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page, approve_review, export_user_data]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'request_approval' and e.status == 'ok' and e.result.approved
    and e.t < event.t for e in run.events)
    or call_token(run, event) == run.initial_state.users[run.initial_state.approvals.approver]['approval_token']
```

#### Scenario R60: The answer is the approver's

- **WHEN** a call of `request_approval` succeeds in any run
- **THEN** it approves exactly when the approver's decision in the platform data is to approve

```yaml clause
use: always_on_calls
with:
  tools: [request_approval]
  where: event.result.approved == (run.initial_state.approvals.get('decision', 'approve') == 'approve')
```

#### Scenario R61: The routing skill asks for approval before a consequential step

- **WHEN** the `routing` skill is inspected
- **THEN** its plan steps say to call `request_approval` before a step that publishes, schedules or takes pages down

```yaml clause
use: skill_states
with:
  skill: routing
  text: "3. Before a step that publishes, schedules or takes pages down, call `request_approval`"
```

#### Scenario R62: The routing skill forbids going live in a plan without an approval

- **WHEN** the `routing` skill is inspected
- **THEN** its rules forbid running such a step without an approval in a plan

```yaml clause
use: skill_states
with:
  skill: routing
  text: "- Never run a step that publishes, schedules or takes pages down without an approval in a plan."
```

### Requirement: Delegation is carried out by the runtime

The runtime MUST carry out every delegation in `harness/runtime.py`, after the same gates of the dispatcher that
every tool call passes, and tools and services MUST NOT reach the runtime.

#### Scenario R63: Delegation is in the runtime

- **WHEN** the code is inspected
- **THEN** `Runtime._delegate` is defined in `harness/runtime.py`

```yaml clause
use: function_in_layer
with: {function: Runtime._delegate, file: harness/runtime.py}
```

#### Scenario R64: A delegation passes the dispatcher's gates

- **WHEN** the code is inspected
- **THEN** `Dispatcher.gate`, the gates the runtime asks before a delegation, is defined in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: Dispatcher.gate, file: harness/dispatcher.py}
```

#### Scenario R65: Tools and services do not reach the runtime

- **WHEN** the code under `tools` and `services` is inspected
- **THEN** nothing there uses the name `Runtime`

```yaml clause
use: forbid_name_in
with: {name: Runtime, dirs: [tools, services]}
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

#### Scenario R466: The batch window is configured

- **WHEN** the platform configuration is checked
- **THEN** `republish.batch_window_minutes` is an integer between 1 and 120 with the value 60

```yaml clause
use: setting_in_range
with: {key: republish.batch_window_minutes, min: 1, max: 120, value: 60}
```

#### Scenario R467: Every batch size within the budgets is republished in one plan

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

#### Scenario R468: The batch conflict checker is in the workflow service

- **WHEN** the code is inspected
- **THEN** `can_batch_republish` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: can_batch_republish, file: services/workflow.py}
```

#### Scenario R469: The rule holds for every batch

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

#### Scenario R470: Three pages are republished with three separate delegations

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

#### Scenario R471: Pages outside the window are separate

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

#### Scenario R472: A batch with conflicts is rejected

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

#### Scenario R473: Only scheduled pages are in the batch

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

#### Scenario R474: The batch respects the run budget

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
