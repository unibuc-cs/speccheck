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
