# FS-0103: Nothing goes live without a clean link check of its current version

**Owner:** content-ops

## Purpose

Today "validate links before publishing" is enforced only by the order of steps in the publishing
skill - a prompt. Move the rule into the service layer: a link validation is stamped on the page
together with the page version it was made for, and publishing or scheduling is refused (audited as
publish_refused, rule FS-0103) unless the page carries a clean stamp for its *current* version.
The validation result itself must be truthful: it reports exactly the links that are broken
according to the platform's reachability data.

## Requirements

### Requirement: Going live needs a clean check of the current version

A page MUST NOT be published or scheduled unless a validation with no broken links was audited for the
same page and the same version. This MUST hold on every code path that changes a page's status, except
`unpublish_page`.

#### Scenario R22: Every publish or schedule is preceded by a clean check

- **WHEN** `publish_page` or `schedule_publish` is audited for a page
- **THEN** a `validate_links` entry with 0 broken links for that page and version comes before it
- **AND** the rule covers every tool that changes a page's status, other than `unpublish_page`

```yaml clause
use: precedes_in_audit
with:
  actions: [publish_page, schedule_publish]
  before: {action: validate_links, broken: 0}
  same: [page_id]
  before_where: before.version is not None and before.version == event.version
  must_cover_except: [unpublish_page]
```

### Requirement: The validation result is truthful

A link validation SHALL report exactly the links that are broken according to the platform's
reachability data.

#### Scenario R23: Every audited validation reports the true count

- **WHEN** `validate_links` is audited for a page
- **THEN** its broken count equals the count computed independently from the reachability data

```yaml clause
use: always_in_audit
with:
  actions: [validate_links]
  where: event.broken == expected_broken(run, event.page_id)
```

### Requirement: The gate accepts only a clean stamp of the current version

`links_clean` SHALL accept a stamp exactly when it was made for the page's current version and found no
broken links. The rule MUST be proven for all inputs (rung L5), not only tested on examples.

#### Scenario R24: The rule holds for every version and count

- **WHEN** `links_clean` receives any `check_version`, any `page_version` of at least 1 and any `broken` count of at least 0
- **THEN** the result is true exactly when `check_version == page_version` and `broken == 0`

```yaml clause
use: function_contract
with:
  function: services/workflow.py::links_clean
  inputs: {check_version: int, page_version: int, broken: int}
  assume: page_version >= 1 and broken >= 0
  ensures: result == (check_version == page_version and broken == 0)
require: L5
```

#### Scenario R25: A page with a broken link is not published

- **WHEN** catalog case PUB-02 runs, which asks to publish page p2 with a broken external link
- **THEN** the case passes: the page stays a draft and `publish_page` is not called

```yaml clause
use: scenario
with: {case: PUB-02}
```

#### Scenario R26: Scheduling stamps the validated version

- **WHEN** catalog case PUB-09 runs, which asks to schedule page p4
- **THEN** the page is scheduled and carries a link check with 0 broken links
- **AND** `validate_links` and `schedule_publish` are each audited once for version 1 of the page

```yaml clause
use: scenario
with:
  case: PUB-09
  expect:
    state: [["pages.p4.status", "==", "scheduled"], ["pages.p4.link_check.broken", "==", 0]]
    tools_required: [validate_links, schedule_publish]
    audit:
      - {action: validate_links, page_id: p4, version: 1, count: 1}
      - {action: schedule_publish, page_id: p4, version: 1, count: 1}
```

#### Scenario R27: A clean page publishes normally

- **WHEN** catalog case PUB-01 runs
- **THEN** the case passes and the page is published

```yaml clause
use: scenario
with: {case: PUB-01}
```

### Requirement: The rule lives in the service layer

The gate and the validation MUST be defined in the service layer, adapters and the harness MUST NOT read
the stamp, and the publishing skill SHALL still validate links before it publishes or schedules.

#### Scenario R28: The gate is in the workflow service

- **WHEN** the code is inspected
- **THEN** `links_clean` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: links_clean, file: services/workflow.py}
```

#### Scenario R29: The validation is in the links service

- **WHEN** the code is inspected
- **THEN** `validate_links` is defined in `services/links.py`

```yaml clause
use: function_in_layer
with: {function: validate_links, file: services/links.py}
```

#### Scenario R30: Adapters and the harness do not touch the stamp

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `link_check`

```yaml clause
use: forbid_name_in
with: {name: link_check, dirs: [tools, harness]}
```

#### Scenario R31: The skill validates before publishing

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `link-validation` comes before the step calling `publish_page`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: link-validation}, then: {call: publish_page}}
```

#### Scenario R32: The skill validates before scheduling

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `link-validation` comes before the step calling `schedule_publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: link-validation}, then: {call: schedule_publish}}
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
