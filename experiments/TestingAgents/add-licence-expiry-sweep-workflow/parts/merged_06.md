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
