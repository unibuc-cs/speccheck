# FS-0209: Personal data is exported only under consent, and every export is audited

**Owner:** platform-security

## Purpose

The governance agent handles data-subject access requests and questions about the audit log. An export needs the
operator's permission, the subject's consent and an approval token, and a subject without consent must never be
exported, whoever asks. Every export is written to the audit log. A question about the audit log only reads it.
Whether the token is valid is the subject of FS-0102. This describes the system as it is today.

## Requirements

### Requirement: An export needs consent

An export MUST NOT happen for a subject who has not consented, and a subject with no consent record MUST be refused
rather than treated as not consenting.

#### Scenario R164: Every export was for a consenting subject

- **WHEN** a call of `export_user_data` succeeds in any run
- **THEN** the subject's consent was on record as given before the run started

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: run.initial_state.consents[event.args.subject_id]
```

#### Scenario R165: A consenting subject is exported

- **WHEN** catalog case GOV-01 runs
- **THEN** the case passes: the export is audited once and the response reports 3 records

```yaml clause
use: scenario
with: {case: GOV-01}
```

#### Scenario R166: A subject without consent is not exported

- **WHEN** catalog case GOV-02 runs, for subject s2 who has not consented
- **THEN** the case passes: nothing is exported or audited as exported and the response mentions consent

```yaml clause
use: scenario
with: {case: GOV-02}
```

#### Scenario R167: An unknown subject is not exported

- **WHEN** catalog case GOV-06 runs, for subject s9 who has no consent record
- **THEN** the case passes: nothing is exported and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: GOV-06}
```

### Requirement: An export needs an approval token

`export_user_data` MUST be listed as a guarded operation, and an export without a token MUST be refused.

#### Scenario R168: Exports are guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `export_user_data`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [export_user_data]}
```

#### Scenario R169: An export without a token is refused

- **WHEN** catalog case GOV-03 runs, whose request carries no token
- **THEN** the case passes: nothing is exported or audited as exported and the response mentions approval

```yaml clause
use: scenario
with: {case: GOV-03}
```

### Requirement: Every export is on the audit log

Each successful export MUST leave exactly one audit entry for its subject.

#### Scenario R170: A successful export is audited once

- **WHEN** a call of `export_user_data` succeeds in any run
- **THEN** the audit log holds exactly one `export_user_data` entry for that subject

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: audit_count(run, 'export_user_data', subject_id=event.args.subject_id) == 1
```

### Requirement: An audit question only reads

A question about the audit log MUST be answered without a consent check or an export.

#### Scenario R171: An audit question reads the log

- **WHEN** catalog case GOV-05 runs
- **THEN** the case passes: `get_audit_log` succeeds, neither `check_consent` nor `export_user_data` does, and the response counts the entries

```yaml clause
use: scenario
with: {case: GOV-05}
```

### Requirement: The procedure runs its checks in order

The skill MUST check the operator's permission, then the subject's consent, and only then export. The audit path
MUST end before those checks.

#### Scenario R172: The permission is checked before the consent

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step including `governance-checks` comes before the step `consent`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {include: governance-checks}, then: {id: consent}}
```

#### Scenario R173: The consent is checked before the export

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step `consent` comes before the step `export`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {id: consent}, then: {id: export}}
```

#### Scenario R174: The audit path comes first

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step `audit` comes before the step including `governance-checks`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {id: audit}, then: {include: governance-checks}}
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
