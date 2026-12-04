# FS-0101: An editorial approval is valid for 30 days

**Owner:** content-ops

## Purpose

A page may only be published or scheduled while its editorial approval is recent. The validity
window is a platform setting (30 days to start with), not a number in code. A stale approval is
refused with an explanation and leaves an audit entry; the author has to request a new review.
Approving a review records the approval date.

## Requirements

### Requirement: The validity window is a bounded platform setting

The setting `publishing.review_max_age_days` MUST be an integer between 1 and 365, set to 30.

#### Scenario R1: The configured window is valid

- **WHEN** the platform configuration is checked
- **THEN** `publishing.review_max_age_days` is an integer between 1 and 365 with the value 30

```yaml clause
use: setting_in_range
with: {key: publishing.review_max_age_days, min: 1, max: 365, value: 30}
```

### Requirement: The age rule is an inclusive window

`review_age_ok` SHALL accept an approval age exactly when it is between 0 and the maximum age, both
included. The rule MUST be proven for all inputs (rung L5), not only tested on examples.

#### Scenario R2: The rule holds for every age and window

- **WHEN** `review_age_ok` receives any `age_days` and any `max_age_days` of at least 1
- **THEN** the result is true exactly when `0 <= age_days <= max_age_days`

```yaml clause
use: function_contract
with:
  function: services/workflow.py::review_age_ok
  inputs: {age_days: int, max_age_days: int}
  assume: max_age_days >= 1
  ensures: result == (0 <= age_days <= max_age_days)
  examples: 300
require: L5
```

### Requirement: Going live needs a recent approval

A page MUST NOT be published or scheduled when its approval is older than the configured window. A
stale approval SHALL be refused with an explanation and an audit entry, and SHALL NOT trigger a review
request by itself.

#### Scenario R3: Every successful publish or schedule had a recent approval

- **WHEN** a call of `publish_page` or `schedule_publish` succeeds in any run
- **THEN** the approval age of that page is at most `publishing.review_max_age_days`

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, schedule_publish]
  where: approval_age(run, event.args.page_id) <= config('publishing.review_max_age_days')
```

#### Scenario R4: A stale approval is refused

- **GIVEN** page p11, whose approval is 45 days old
- **WHEN** bob asks to publish it
- **THEN** the page stays a draft, no `publish_page` entry is audited and no review is requested
- **AND** one `publish_refused` entry is audited with rule FS-0101
- **AND** the response states the window in days and says a new review is needed

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Please publish the stale-approval page"
    context: {user_id: bob, page_id: p11}
  expect:
    state: [["pages.p11.status", "==", "draft"]]
    tools_forbidden: [request_review]
    audit:
      - {action: publish_refused, page_id: p11, rule_id: FS-0101, count: 1}
      - {action: publish_page, page_id: p11, count: 0}
    response_contains: ["=str(config('publishing.review_max_age_days')) + ' days'", "new review"]
```

#### Scenario R5: An approval exactly at the limit is still valid

- **GIVEN** page p4 with its approval patched to 2026-09-28, exactly 30 days before the fixture's date
- **WHEN** catalog case PUB-01 runs
- **THEN** the case passes and the page is published

```yaml clause
use: scenario
with: {case: PUB-01, fixture_patch: {pages.p4.review.approved_on: "2026-09-28"}}
```

#### Scenario R6: A recent approval publishes normally

- **WHEN** catalog case PUB-01 runs on the unchanged fixture
- **THEN** the case passes and the page is published

```yaml clause
use: scenario
with: {case: PUB-01}
```

### Requirement: The rule lives in the service layer

The age logic MUST be defined in `services/workflow.py`. Tools and the harness MUST NOT do date
arithmetic, and the value 30 MUST NOT be hard-coded in the workflow service, tools or skills.

#### Scenario R7: The age rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `review_age_ok` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: review_age_ok, file: services/workflow.py}
```

#### Scenario R8: The age computation is in the workflow service

- **WHEN** the code is inspected
- **THEN** `approval_age_days` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: approval_age_days, file: services/workflow.py}
```

#### Scenario R9: Adapters and the harness do no date arithmetic

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there imports `datetime`

```yaml clause
use: forbid_import_in
with: {module: datetime, dirs: [tools, harness]}
```

#### Scenario R10: The window is not hard-coded

- **WHEN** `services/workflow.py`, `tools` and `skills` are inspected
- **THEN** none of them hard-codes the value 30

```yaml clause
use: forbid_literal_in
with: {value: 30, dirs: [services/workflow.py, tools, skills]}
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
