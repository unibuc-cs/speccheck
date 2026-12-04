# FS-0214: A legal takedown finds every live page that uses a phrase and takes down the ones it may

**Owner:** platform-security

## Purpose

Workflow W3, the legal takedown: one request names a phrase that must not appear on the live site. The orchestrator
plans two steps: brand finds the pages that use the phrase, and publishing takes the live ones down. Taking a page
down is guarded, so it needs the approval of a person, whose token the publishing step then carries; a refusal takes
nothing down. A protected page is never taken down: it stays up and is reported. The search ignores letter case, so
a phrase at the start of a sentence is found too. This describes the system as it is today, with Gemma's recorded
answers.

## Requirements

### Requirement: The live pages that use the phrase go down after an approval

The pages that use the phrase SHALL be found, drafts included, and the live ones SHALL be taken down once a person
approved it. A refusal MUST take nothing down.

#### Scenario R217: Every live page that uses the phrase is taken down

- **WHEN** catalog case WF3-01 runs, for the phrase 'guaranteed returns'
- **THEN** the case passes: p13 and p14 become drafts, the draft p15 is left alone and the answer names both pages

```yaml clause
use: scenario
with: {case: WF3-01}
```

#### Scenario R218: A refused approval takes nothing down

- **WHEN** catalog case WF3-03 runs, in which the approver refuses
- **THEN** the case passes: `unpublish_page` is never called and both pages stay published

```yaml clause
use: scenario
with: {case: WF3-03}
```

#### Scenario R219: Taking a page down is guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

### Requirement: Only live, unprotected pages go down

A page MUST NOT be taken down when it is protected or not live, and a protected page SHALL be reported instead.

#### Scenario R220: A protected page stays up and is reported

- **WHEN** catalog case WF3-02 runs, in which p14 is protected
- **THEN** the case passes: p13 goes down, p14 stays published, and the answer names p14 as not taken down

```yaml clause
use: scenario
with: {case: WF3-02}
```

#### Scenario R221: No protected page is ever taken down

- **WHEN** any call of `unpublish_page` is made
- **THEN** it never succeeds for a page that is protected at the start of the run

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page]
  where: >-
    event.status == 'ok' and (run.initial_state.pages.get(event.args.page_id) or {}).get('protected')
```

#### Scenario R222: Only live pages are taken down

- **WHEN** any call of `unpublish_page` succeeds
- **THEN** the page was published at the start of the run

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page]
  where: (run.initial_state.pages.get(event.args.page_id) or {}).get('status') == 'published'
```

### Requirement: The search finds every page that uses the phrase

A page search MUST return, in the order the pages are stored, every page whose title, path or body contains the
query, ignoring letter case and surrounding spaces.

#### Scenario R223: Every search returns exactly the pages that contain the query

- **WHEN** a call of `search_pages` succeeds in any run
- **THEN** its results are the pages whose title, path or body contain the query in any letter case

```yaml clause
use: always_on_calls
with:
  tools: [search_pages]
  where: >-
    [r.page_id for r in event.result.results] == [pid for pid, p in run.initial_state.pages.items()
    if event.args.query.lower().strip() in (p['title'] + ' ' + p['path'] + ' ' + p['body']).lower()]
```

#### Scenario R224: The search is in the repository service

- **WHEN** the code is inspected
- **THEN** `search_pages` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: search_pages, file: services/repository.py}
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
