# FS-0212: A campaign launch passes the brand check before it is translated or goes live

**Owner:** content-ops

## Purpose

Workflow W1, the campaign launch: one request makes a landing page, adds a hero image, checks the page against the
brand guidelines, has it translated and schedules it. The orchestrator plans five steps, one per specialist in this
order: authoring, assets, brand, translation, publishing. The brand check is the campaign's gate: a page that fails
it is neither translated nor scheduled, and the plan stops there. As in every plan, a person approves the
scheduling first, and a refusal stops the plan. This describes the system as it is today, with Gemma's recorded
answers.

Gemma completes the launch in WF1-01 except for one step: it schedules the page without having its review approved
by the approver, so that case is one of its known mistakes and is not used here. The gate itself holds in every
recorded run.

## Requirements

### Requirement: The launch stops at a failed brand check or a refused approval

A campaign page whose brand check fails MUST NOT be translated, scheduled or published, and a refused approval MUST
stop the launch before scheduling.

#### Scenario R206: A page with a forbidden term goes no further

- **WHEN** catalog case WF1-02 runs, whose body promises "risk-free" savings
- **THEN** the case passes: the plan runs authoring, assets and brand, the brand check fails, and nothing is
  translated, scheduled or published

```yaml clause
use: scenario
with: {case: WF1-02}
```

#### Scenario R207: A refused approval stops the launch before scheduling

- **WHEN** catalog case WF1-03 runs, in which the approver refuses
- **THEN** the case passes: the page is created, checked and translated, the refusal is audited, and the page stays
  a draft

```yaml clause
use: scenario
with: {case: WF1-03}
```

#### Scenario R208: No step follows a failed brand check of the page

- **WHEN** any call of `create_translation_job`, `schedule_publish` or `publish_page` is made
- **THEN** it never succeeds for a page whose brand check failed earlier in the run

```yaml clause
use: never_on_calls
with:
  tools: [create_translation_job, schedule_publish, publish_page]
  where: >-
    event.status == 'ok'
    and any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok'
    and not e.result.compliant and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R209: A page created in the run goes live only after it passed the brand check

- **WHEN** a call of `schedule_publish` or `publish_page` succeeds for a page created in the same run
- **THEN** a brand check of that page found it compliant earlier in the run

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish, publish_page]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'create_page' and e.status == 'ok'
    and e.result.page_id == event.args.page_id for e in run.events)
    or any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok' and e.result.compliant
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

### Requirement: The routing skill states the brand gate

The `routing` skill MUST tell the orchestrator that a campaign page passes the brand check before it is scheduled or
published, and that no step runs after a failed check it depends on. The model reads these rules from the skill;
nothing below the orchestrator enforces them.

#### Scenario R210: The brand gate is a rule of the plan

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a campaign page passes the brand check before it is scheduled or published

```yaml clause
use: skill_states
with: {skill: routing, text: "4. A campaign page passes the brand check before it is scheduled or published."}
```

#### Scenario R211: A failed check stops the steps that depend on it

- **WHEN** the `routing` skill is inspected
- **THEN** its rules forbid going on with steps that depend on a failed step or check

```yaml clause
use: skill_states
with: {skill: routing, text: "- Never go on with steps that depend on a failed step or check."}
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
