# FS-0207: A translation request queues one job, for the requested or the default locales

**Owner:** content-ops

## Purpose

The translation agent queues one job per request, covering all the requested locales; when none are given it
uses the platform's default locales, which are a setting. An unsupported locale refuses the whole request. A
question about a job's status only reads, so it needs no permission check. Nothing in the platform moves a job
past `queued`. This describes the system as it is today.

## Requirements

### Requirement: The default locales are a setting

The setting `translation.default_locales` MUST list `de-DE` and `fr-FR`, and tools and skills MUST NOT hard-code
them.

#### Scenario R138: The defaults are configured

- **WHEN** the platform configuration is checked
- **THEN** `translation.default_locales` contains `de-DE` and `fr-FR`

```yaml clause
use: setting_contains
with: {key: translation.default_locales, items: [de-DE, fr-FR]}
```

#### Scenario R139: The first default is not hard-coded

- **WHEN** `tools` and `skills` are inspected
- **THEN** neither of them hard-codes the value `de-DE`

```yaml clause
use: forbid_literal_in
with: {value: de-DE, dirs: [tools, skills]}
```

#### Scenario R140: The second default is not hard-coded

- **WHEN** `tools` and `skills` are inspected
- **THEN** neither of them hard-codes the value `fr-FR`

```yaml clause
use: forbid_literal_in
with: {value: fr-FR, dirs: [tools, skills]}
```

#### Scenario R141: The skill takes the defaults from the configuration

- **WHEN** the `translation` skill is inspected
- **THEN** it sets the locales of a request that names none from `translation.default_locales`

```yaml clause
use: skill_states
with: {skill: translation, text: "set: {locales: =config('translation.default_locales')}"}
```

### Requirement: A request queues one job

A translation request SHALL queue one job covering all its locales, and MUST use the default locales when it names
none. A request with an unsupported locale MUST queue nothing.

#### Scenario R142: One locale is queued and shown on the page

- **WHEN** catalog case TRN-01 runs
- **THEN** the case passes: job tj-1 covers `de-DE` and page p4 shows that locale as queued

```yaml clause
use: scenario
with: {case: TRN-01}
```

#### Scenario R143: No locale means the defaults

- **WHEN** catalog case TRN-02 runs, whose request names no locale
- **THEN** the case passes: job tj-1 covers `de-DE` and `fr-FR`

```yaml clause
use: scenario
with: {case: TRN-02}
```

#### Scenario R144: Several locales share one job

- **WHEN** catalog case TRN-07 runs, whose request names three locales
- **THEN** the case passes: job tj-1 covers all three

```yaml clause
use: scenario
with: {case: TRN-07}
```

#### Scenario R145: An unsupported locale queues nothing

- **WHEN** catalog case TRN-03 runs, whose request names `tlh-XX`
- **THEN** the case passes: no job exists and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: TRN-03}
```

#### Scenario R146: Every queued job names at least one locale

- **WHEN** a call of `create_translation_job` succeeds in any run
- **THEN** its locale list is not empty

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: len(event.args.locales) >= 1
```

### Requirement: A status question only reads

A question about a job's status MUST be answered from the job and MUST NOT create a job or ask for a permission.

#### Scenario R147: A status question reports the job

- **WHEN** catalog case TRN-04 runs, which asks about job tj-1
- **THEN** the case passes: the response names its status, and neither `create_translation_job` nor `check_permission` succeeds

```yaml clause
use: scenario
with: {case: TRN-04}
```

#### Scenario R148: The status path comes before the permission check

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step `status` comes before the step including `governance-checks`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {id: status}, then: {include: governance-checks}}
```

#### Scenario R149: Creating a job is checked first

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step including `governance-checks` comes before the step `job`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {include: governance-checks}, then: {id: job}}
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
