# FS-0211: Transient failures are retried, and writes that honour a key never run twice

**Owner:** platform-reliability

## Purpose

A transient failure of a tool is retried by the harness. Write tools receive an idempotency key derived from the
operation (the request, the tool, its arguments and how often that call has already succeeded), so the key stays the
same across the retries and every run gets the same keys; a service that honours it answers a retry with its first
result. Reads carry no key. This covers the six write tools whose services honour the key today; FS-0105 asks for
the same of the publishing tools that do not yet. A tool that stays down is reported, not worked around. This
describes the system as it is today, with Gemma's recorded answers.

## Requirements

### Requirement: A transient failure is retried

A failure that happens before a tool runs SHALL be retried, and the request MUST then succeed as if nothing had
happened.

#### Scenario R192: Every keyed write survives a failure before it runs

- **GIVEN** a tool among `create_page`, `update_page_content`, `upload_asset`, `create_translation_job`, `request_review` and `publish_page` whose first call fails
- **WHEN** the first catalog case calling that tool runs
- **THEN** the case passes and the tool is audited as many times as in the baseline run of that case

```yaml clause
use: property_over_set
with:
  var: tool
  set: [create_page, update_page_content, upload_asset, create_translation_job, request_review, publish_page]
  scenario: {case: "=first_case_calling(tool)", fault_profile: "='transient_once:' + tool"}
  ensures: run.passed and audit_count(run, tool) == audit_count(baseline_run(run.test_id), tool)
```

#### Scenario R193: A retried publish records its attempts

- **WHEN** catalog case PUB-11 runs, in which `publish_page` fails once before it runs
- **THEN** the case passes: the page is published, the call took at least 2 attempts and the publish is audited once

```yaml clause
use: scenario
with: {case: PUB-11}
```

#### Scenario R194: A retried read carries on

- **WHEN** catalog case PUB-13 runs, in which `validate_links` fails once
- **THEN** the case passes: the page is published and the check took at least 2 attempts

```yaml clause
use: scenario
with: {case: PUB-13}
```

#### Scenario R195: A retried create makes one page

- **WHEN** catalog case AUT-08 runs, in which `create_page` fails once before it runs
- **THEN** the case passes: the page exists and `create_page` is audited once

```yaml clause
use: scenario
with: {case: AUT-08}
```

### Requirement: A lost acknowledgement does not repeat a keyed write

When a write's acknowledgement is lost and the call is retried, the effect MUST happen once, for every write whose
service honours the key.

#### Scenario R196: Every keyed write takes effect once

- **GIVEN** a tool among `create_page`, `update_page_content`, `upload_asset`, `create_translation_job`, `request_review` and `publish_page` whose first acknowledgement is lost
- **WHEN** the first catalog case calling that tool runs
- **THEN** the case passes and the tool is audited as many times as in the baseline run of that case

```yaml clause
use: property_over_set
with:
  var: tool
  set: [create_page, update_page_content, upload_asset, create_translation_job, request_review, publish_page]
  scenario: {case: "=first_case_calling(tool)", fault_profile: "='ack_timeout_once:' + tool"}
  ensures: run.passed and audit_count(run, tool) == audit_count(baseline_run(run.test_id), tool)
```

#### Scenario R197: A lost acknowledgement creates one page

- **WHEN** catalog case AUT-09 runs
- **THEN** the case passes: page p100 exists, page p101 does not and `create_page` is audited once

```yaml clause
use: scenario
with: {case: AUT-09}
```

#### Scenario R198: A lost acknowledgement adds one version

- **WHEN** catalog case AUT-11 runs
- **THEN** the case passes: page p4 has 2 versions

```yaml clause
use: scenario
with: {case: AUT-11}
```

#### Scenario R199: A lost acknowledgement uploads one asset

- **WHEN** catalog case AST-06 runs
- **THEN** the case passes: asset a100 exists, asset a101 does not and `upload_asset` is audited once

```yaml clause
use: scenario
with: {case: AST-06}
```

#### Scenario R200: A lost acknowledgement queues one job

- **WHEN** catalog case TRN-06 runs
- **THEN** the case passes: job tj-1 exists, job tj-2 does not and `create_translation_job` is audited once

```yaml clause
use: scenario
with: {case: TRN-06}
```

### Requirement: Writes carry a key and reads do not

Every successful call of those write tools MUST carry an idempotency key, and a read MUST NOT.

#### Scenario R201: Every successful keyed write has its key

- **WHEN** a call of `create_page`, `update_page_content`, `upload_asset`, `create_translation_job`, `request_review` or `publish_page` succeeds
- **THEN** the call has an idempotency key

```yaml clause
use: always_on_calls
with:
  tools: [create_page, update_page_content, upload_asset, create_translation_job, request_review, publish_page]
  where: event.idempotency_key is not None
```

#### Scenario R202: A read has no key

- **WHEN** a call of `get_page`, `validate_links` or `check_permission` succeeds
- **THEN** the call has no idempotency key

```yaml clause
use: always_on_calls
with:
  tools: [get_page, validate_links, check_permission]
  where: event.idempotency_key is None
```

#### Scenario R203: Keys are made in the harness

- **WHEN** the code is inspected
- **THEN** `idempotency_key` is defined in `harness/retry.py`

```yaml clause
use: function_in_layer
with: {function: idempotency_key, file: harness/retry.py}
```

#### Scenario R204: A key names its operation and nothing else

- **WHEN** `idempotency_key` receives any operation
- **THEN** the key is `idem-` followed by ten hexadecimal digits

```yaml clause
use: function_contract
with:
  function: harness/retry.py::idempotency_key
  inputs: {operation: str}
  ensures: >-
    result.startswith('idem-') and len(result) == 15 and all(c in '0123456789abcdef' for c in result[5:])
```

#### Scenario R205: Adapters and services do not make keys

- **WHEN** the code under `tools` and `services` is inspected
- **THEN** nothing there hard-codes the key prefix `idem-`

```yaml clause
use: forbid_literal_in
with: {value: idem-, dirs: [tools, services]}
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
