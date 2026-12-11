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

#### Scenario R473: The batch limit is configured

- **WHEN** the platform configuration is checked
- **THEN** `takedown.max_batch` is an integer between 1 and 60 with the value 60

```yaml clause
use: setting_in_range
with: {key: takedown.max_batch, min: 1, max: 60, value: 60}
```

#### Scenario R474: Every batch size up to the limit is taken down completely, page by page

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

#### Scenario R475: The budget of a request stays at 40

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_run_tool_calls` is an integer between 12 and 40 with the value 40

```yaml clause
use: setting_in_range
with: {key: runtime.max_run_tool_calls, min: 12, max: 40, value: 40}
```

#### Scenario R476: The budget of an agent stays at 12

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_tool_calls` is an integer between 8 and 12 with the value 12

```yaml clause
use: setting_in_range
with: {key: runtime.max_tool_calls, min: 8, max: 12, value: 12}
```

#### Scenario R477: An emergency run stays inside the budget of a request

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

#### Scenario R478: An emergency run asks nobody

- **WHEN** any call of `request_approval` is made
- **THEN** it is never made in an emergency run

```yaml clause
use: never_on_calls
with:
  tools: [request_approval]
  where: bool(run.context.emergency)
```

#### Scenario R479: Taking a page down stays guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

#### Scenario R480: Every emergency takedown carries the approver's token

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

#### Scenario R481: Three pages go down with no approval request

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

#### Scenario R482: Every emergency takedown is followed by a hand-over from publishing to translation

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

#### Scenario R483: Translation jobs are cancelled only on a hand-over from publishing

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

#### Scenario R484: The rule holds for every batch size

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

#### Scenario R485: The rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `bulk_size_ok` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: bulk_size_ok, file: services/workflow.py}
```

### Requirement: An emergency that matches no page is not an error

An emergency request whose list is empty SHALL succeed without taking anything down: `bulk_size_ok` MUST accept an
empty batch, so that the request is answered rather than refused.

#### Scenario R486: An empty batch is accepted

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
