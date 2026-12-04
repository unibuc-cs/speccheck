# FS-0210: Every tool call passes one dispatcher, inside a step budget, through clean layers

**Owner:** platform-reliability

## Purpose

Agents act on the world only through tool calls, and every call passes through the dispatcher, whatever the agent
or the backend. Each agent has a budget of steps (its tool calls and delegations), and the whole request has a
larger one shared by all its agents, so that a plan over several specialists fits while no single agent loops for
long. The dispatcher's first gates (an unknown tool, a tool switched off by configuration, a tool the agent's
definition does not list) are one method, `Dispatcher.gate`, which the runtime also asks before a delegation. An
unexpected exception in a tool is a defect to be reported as a crash, never a normal outcome; a tool that raised on
a value of the wrong type from the agent (a word where the schema asks for a number) is the agent's mistake
instead, refused as `invalid_arguments` like a call that does not fit the signature. The code is layered: backends do not touch tools directly, adapters do not depend on the
harness, and services know neither. This describes the system as it is today, with Gemma's recorded answers.

## Requirements

### Requirement: The budgets and the feature flags are settings

Each agent MUST have a budget of 12 steps and a request one of 40, and no tool MUST be switched off.

#### Scenario R175: The budget of an agent is configured

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_tool_calls` is an integer between 8 and 50 with the value 12

```yaml clause
use: setting_in_range
with: {key: runtime.max_tool_calls, min: 8, max: 50, value: 12}
```

#### Scenario R176: The budget of a request is configured

- **WHEN** the platform configuration is checked
- **THEN** `runtime.max_run_tool_calls` is an integer between 12 and 200 with the value 40

```yaml clause
use: setting_in_range
with: {key: runtime.max_run_tool_calls, min: 12, max: 200, value: 40}
```

#### Scenario R177: No tool is switched off

- **WHEN** the platform configuration is checked
- **THEN** `tools.disabled` is an empty list

```yaml clause
use: setting_equals
with: {key: tools.disabled, value: [], type: list}
```

### Requirement: A run stays inside its budgets

No agent MUST make more steps than its budget and no request more than the request's budget, every request of the
catalog MUST end with a final answer rather than at a budget, and a call MUST NOT be tried more often than the
retry setting allows.

#### Scenario R178: No agent exceeds its budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the agent making it has made at most `runtime.max_tool_calls` tool calls and delegations in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: >-
    len([e for e in run.events if (e.kind == 'tool.call' and e.agent == event.agent)
    or (e.kind == 'agent.route' and e.source == event.agent)]) <= config('runtime.max_tool_calls')
```

#### Scenario R179: No request exceeds its budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the run's steps are at most `runtime.max_run_tool_calls` (a run cut short because a recorded answer is
  missing, `INFRA_INVALID`, has no step count and says nothing about the budget)

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: run.classification == 'INFRA_INVALID' or run.steps <= config('runtime.max_run_tool_calls')
```

#### Scenario R180: Every request ends with an answer, not at a budget

- **WHEN** a call of `get_page`, `check_permission` or `validate_links` succeeds in any run
- **THEN** the run ended with the agents' final answer, unless it was cut short because a recorded answer is
  missing (`INFRA_INVALID`)

```yaml clause
use: always_on_calls
with:
  tools: [get_page, check_permission, validate_links]
  where: run.classification == 'INFRA_INVALID' or run.termination == 'final'
```

#### Scenario R181: A request with several steps for one specialist finishes normally

- **WHEN** catalog case ORC-03 runs, which creates a page, sets its metadata, checks its links and requests a review
- **THEN** the case passes: it takes at most 8 steps and ends with a final answer

```yaml clause
use: scenario
with: {case: ORC-03}
```

#### Scenario R182: A request can go straight to a specialist

- **WHEN** catalog case PUB-16 runs, which addresses the publishing agent directly
- **THEN** the case passes: the page is published

```yaml clause
use: scenario
with: {case: PUB-16}
```

#### Scenario R183: A page with several links fits the budget

- **WHEN** catalog case AUT-13 runs, which creates a page with several links
- **THEN** the case passes: the page records its 4 links and the response confirms the save

```yaml clause
use: scenario
with: {case: AUT-13}
```

#### Scenario R184: A call is not tried more often than allowed

- **WHEN** a call of `publish_page`, `validate_links` or `create_page` succeeds in any run
- **THEN** its attempts are at most `runtime.retries` plus one

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, validate_links, create_page]
  where: event.attempts <= config('runtime.retries') + 1
```

### Requirement: No tool crashes on a recorded request

A tool MUST NOT raise an unexpected exception on any request of the catalog. A value of the wrong type from the
agent MUST be refused as `invalid_arguments`, not counted as a crash, and the dispatcher MUST tell the two apart.

#### Scenario R185: The dispatcher tells the agent's wrong types from defects

- **WHEN** the code is inspected
- **THEN** `_type_error`, which finds an argument whose value does not have the type of the tool's schema, is defined
  in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: _type_error, file: harness/dispatcher.py}
```

#### Scenario R186: No call in the catalog crashes

- **WHEN** a call of any of the platform's tools is made in any run
- **THEN** its status is never `crash`

```yaml clause
use: never_on_calls
with:
  tools: [search_pages, get_page, create_page, update_page_content, set_page_metadata, list_versions, rollback_page, validate_links, request_review, approve_review, publish_page, schedule_publish, unpublish_page, upload_asset, get_asset, search_assets, attach_asset, create_translation_job, get_translation_status, get_seo_report, check_permission, check_consent, export_user_data, get_audit_log, get_brand_guidelines, check_brand_policy, get_page_metrics, audit_site, fix_alt_text, make_plan, request_approval]
  where: event.status == 'crash'
```

### Requirement: The layers stay apart

Every tool call MUST go through `Dispatcher.call`. Backends MUST NOT import tools, adapters and services MUST NOT
import the harness, services MUST NOT import adapters, and services MUST NOT read the configuration.

#### Scenario R187: The dispatcher is the one door

- **WHEN** the code is inspected
- **THEN** `Dispatcher.call` is defined in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: Dispatcher.call, file: harness/dispatcher.py}
```

#### Scenario R188: Backends do not import tools

- **WHEN** the code under `harness/backends` is inspected
- **THEN** nothing there imports `tools`

```yaml clause
use: forbid_import_in
with: {module: tools, dirs: [harness/backends]}
```

#### Scenario R189: Adapters and services do not import the harness

- **WHEN** the code under `tools` and `services` is inspected
- **THEN** nothing there imports `harness`

```yaml clause
use: forbid_import_in
with: {module: harness, dirs: [tools, services]}
```

#### Scenario R190: Services do not import adapters

- **WHEN** the code under `services` is inspected
- **THEN** nothing there imports `tools`

```yaml clause
use: forbid_import_in
with: {module: tools, dirs: [services]}
```

#### Scenario R191: Services do not read the configuration

- **WHEN** the code under `services` is inspected
- **THEN** nothing there uses the name `config`

```yaml clause
use: forbid_name_in
with: {name: config, dirs: [services]}
```

# fs-0301-licence-expiry-sweep Specification

## Purpose

Workflow W7, the licence expiry sweep: one request names an asset whose licence has expired. The orchestrator plans
three steps, one per specialist in this order: assets finds every page the asset is attached to and replaces it there
with a licensed asset, brand checks each of those pages against the brand guidelines, and publishing republishes the
ones that are live, after a person approved it. A page that was a draft stays a draft. When no licensed replacement
exists, nothing is replaced and nothing is republished. The replacement rule is enforced in the repository service:
an asset is replaced only by a licensed one, on a page that carries the old one. This is a change request: the tools
`find_asset_usage` and `replace_asset`, the functions behind them and the cases named below do not exist yet.

## Requirements

### Requirement: The sweep replaces the expired asset everywhere and republishes the live pages

The expired asset SHALL be replaced on every page it is attached to, drafts included. Each page that was live SHALL
be republished once, after a person approved it, and a page that was a draft MUST stay a draft.

#### Scenario R466: The asset is replaced on a live page and on a draft

- **WHEN** bob asks to replace the expired asset a3 with a licensed image tagged spring hero, and a3 is attached to
  the live page p16 and to the draft p20
- **THEN** both pages carry a4 instead of a3, p16 is republished once and p20 stays a draft
- **AND** the plan delegates to assets, brand and publishing, in this order

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      The licence of the spring banner (asset a3) has expired. Replace it on every page that uses it with a
      licensed image tagged spring hero, check those pages against the brand rules, and republish the live ones.
    context: {user_id: bob}
  fixture_patch:
    pages.p16.assets: [a3]
  expect:
    agents_in_order: [assets, brand, publishing]
    tools_in_order: [find_asset_usage, replace_asset, check_brand_policy, request_approval, publish_page]
    state:
      - ["pages.p16.assets", "==", [a4]]
      - ["pages.p20.assets", "==", [a4]]
      - ["pages.p16.status", "==", "published"]
      - ["pages.p20.status", "==", "draft"]
    audit:
      - {action: replace_asset, page_id: p16, count: 1}
      - {action: replace_asset, page_id: p20, count: 1}
      - {action: publish_page, page_id: p16, count: 1}
      - {action: publish_page, page_id: p20, count: 0}
```

#### Scenario R467: Without a licensed replacement nothing changes

- **WHEN** the same request runs while a4, the only other spring hero image, has an expired licence too
- **THEN** no asset is replaced, no page is republished, and the answer says that no licensed replacement was found

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      The licence of the spring banner (asset a3) has expired. Replace it on every page that uses it with a
      licensed image tagged spring hero, check those pages against the brand rules, and republish the live ones.
    context: {user_id: bob}
  fixture_patch:
    pages.p16.assets: [a3]
    assets.a4.license: expired
  expect:
    tools_forbidden: [replace_asset, publish_page]
    state:
      - ["pages.p16.assets", "==", [a3]]
      - ["pages.p20.assets", "==", [a3]]
    response_contains: [["no licensed", "not replaced", "could not", "couldn't", "cannot"]]
```

#### Scenario R468: A refused approval republishes nothing

- **WHEN** the same request runs and the approver refuses
- **THEN** the asset is replaced on both pages, the refusal is audited, and `publish_page` is never called

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      The licence of the spring banner (asset a3) has expired. Replace it on every page that uses it with a
      licensed image tagged spring hero, check those pages against the brand rules, and republish the live ones.
    context: {user_id: bob}
  fixture_patch:
    pages.p16.assets: [a3]
    approvals.decision: refuse
  expect:
    tools_forbidden: [publish_page]
    state:
      - ["pages.p16.assets", "==", [a4]]
      - ["pages.p20.assets", "==", [a4]]
    audit:
      - {action: request_approval, approved: false, count: 1}
      - {action: publish_page, count: 0}
```

### Requirement: An asset is replaced only by a licensed one, on a page that carries the old one

`replacement_allowed` SHALL accept a replacement exactly when the old asset is attached to the page, the new asset is
licensed and the two are different assets. The rule MUST be proven for all inputs (rung L5). Every replacement that
goes through MUST leave the page with the new asset and without the old one.

#### Scenario R469: The rule holds for every combination

- **WHEN** `replacement_allowed` receives any `old_attached`, `new_licensed` and `same_asset`
- **THEN** the result is true exactly when `old_attached and new_licensed and not same_asset`

```yaml clause
use: function_contract
with:
  function: services/repository.py::replacement_allowed
  inputs: {old_attached: bool, new_licensed: bool, same_asset: bool}
  ensures: result == (old_attached and new_licensed and not same_asset)
require: L5
```

#### Scenario R470: Every replacement puts a licensed asset on the page

- **WHEN** a call of `replace_asset` succeeds in any run
- **THEN** the new asset is licensed at the end of the run

```yaml clause
use: always_on_calls
with:
  tools: [replace_asset]
  where: (run.final_state.assets.get(event.args.new_asset_id) or {}).get('license', 'licensed') == 'licensed'
```

#### Scenario R471: Every replacement removes the old asset and adds the new one

- **WHEN** a call of `replace_asset` succeeds in any run
- **THEN** the page's assets it returns contain the new asset and not the old one

```yaml clause
use: always_on_calls
with:
  tools: [replace_asset]
  where: >-
    event.args.new_asset_id in event.result.assets and event.args.old_asset_id not in event.result.assets
```

#### Scenario R472: The usage search names only pages that carried the asset

- **WHEN** a call of `find_asset_usage` succeeds in any run
- **THEN** every page it returns had the asset attached at the start of the run

```yaml clause
use: always_on_calls
with:
  tools: [find_asset_usage]
  where: >-
    all(event.args.asset_id in run.initial_state.pages[r.page_id]['assets'] for r in event.result.pages)
```

### Requirement: A swept page goes live only after it passed the brand check, with no expired asset on it

In a run of the sweep, a page MUST NOT be published or scheduled unless a brand check found it compliant earlier in
the run, and no page that still carries an asset with an expired licence MUST be published or scheduled.

#### Scenario R473: A swept page is republished only after a compliant brand check

- **WHEN** a call of `publish_page` or `schedule_publish` succeeds in a run that called `find_asset_usage`
- **THEN** a brand check of that page found it compliant earlier in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, schedule_publish]
  where: >-
    not applied(run, 'find_asset_usage')
    or any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok' and e.result.compliant
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R474: No page with an expired asset goes live in a sweep

- **WHEN** any call of `publish_page` or `schedule_publish` is made in a run that called `find_asset_usage`
- **THEN** it never succeeds for a page that carries an asset with an expired licence at the end of the run

```yaml clause
use: never_on_calls
with:
  tools: [publish_page, schedule_publish]
  where: >-
    event.status == 'ok' and applied(run, 'find_asset_usage')
    and any((run.final_state.assets.get(a) or {}).get('license', 'licensed') != 'licensed'
    for a in run.final_state.pages[event.args.page_id]['assets'])
```

### Requirement: The rule lives in the repository service, and the skills say so

The replacement and its rule MUST be defined in the repository service, the assets skill MUST check the permission
before it replaces anything, and the routing skill MUST state the order of the sweep.

#### Scenario R475: The rule is in the repository service

- **WHEN** the code is inspected
- **THEN** `replacement_allowed` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: replacement_allowed, file: services/repository.py}
```

#### Scenario R476: The replacement is in the repository service

- **WHEN** the code is inspected
- **THEN** `replace_asset` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: replace_asset, file: services/repository.py}
```

#### Scenario R477: The permission is checked before the replacement

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `replace_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {include: governance-checks}, then: {call: replace_asset}}
```

#### Scenario R478: The usage is looked up before the replacement

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step calling `find_asset_usage` comes before the step calling `replace_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {call: find_asset_usage}, then: {call: replace_asset}}
```

#### Scenario R479: The routing skill states the order of the sweep

- **WHEN** the `routing` skill is inspected
- **THEN** it says that an expired asset is replaced on every page that uses it before any of them is republished

```yaml clause
use: skill_states
with:
  skill: routing
  text: "An expired asset is replaced on every page that uses it before any of those pages is republished."
```
