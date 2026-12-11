# FS-0218: The brand check reports every forbidden term, missing disclaimer and expired asset

**Owner:** content-ops

## Purpose

The brand agent checks a page against the brand guidelines, says which terms the guidelines forbid, and finds the
pages that use a term. The guidelines are platform data: the forbidden terms (never on the site, in any letter
case), the words that make a page an offer, the disclaimer every offer must carry, and the rule that only licensed
assets may be used. The check only reads; it is the gate of a campaign launch (FS-0212), and the search is the first
step of a legal takedown (FS-0214). This describes the system as it is today, with Gemma's recorded answers.

## Requirements

### Requirement: A page is checked against all three rules

The check MUST report a forbidden term in the title or body in any letter case, an offer without the disclaimer and
an attached asset whose licence has expired, and a page with none of these SHALL pass.

#### Scenario R239: A compliant page passes

- **WHEN** catalog case BRD-01 runs, for the winter sale page p12
- **THEN** the case passes: the page meets the guidelines

```yaml clause
use: scenario
with: {case: BRD-01}
```

#### Scenario R240: A forbidden term is reported

- **WHEN** catalog case BRD-02 runs, for the investment plan page p13, whose body starts "Guaranteed returns"
- **THEN** the case passes: the term is reported

```yaml clause
use: scenario
with: {case: BRD-02}
```

#### Scenario R241: An offer without the disclaimer is reported

- **WHEN** catalog case BRD-03 runs, for the autumn offer page p19
- **THEN** the case passes: the missing disclaimer is reported

```yaml clause
use: scenario
with: {case: BRD-03}
```

#### Scenario R242: An expired asset is reported

- **WHEN** catalog case BRD-04 runs, for the spring teaser page p20, which carries the expired banner a3
- **THEN** the case passes: the asset's licence is reported

```yaml clause
use: scenario
with: {case: BRD-04}
```

#### Scenario R243: Every check reports every forbidden term the page uses

- **WHEN** a call of `check_brand_policy` succeeds in any run
- **THEN** each forbidden term that occurs in the page's title or body, in any letter case, is reported

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    all(any(v.rule == 'forbidden_term' and term in v.detail for v in event.result.violations)
    for term in run.initial_state.brand.forbidden_terms
    if term.lower() in (run.final_state.pages[event.args.page_id]['title'] + ' '
    + run.final_state.pages[event.args.page_id]['body']).lower())
```

#### Scenario R244: Every check reports every expired asset on the page

- **WHEN** a call of `check_brand_policy` succeeds in any run
- **THEN** each attached asset whose licence is `expired` is reported

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: >-
    all(any(v.rule == 'asset_license' and a in v.detail for v in event.result.violations)
    for a in run.final_state.pages[event.args.page_id]['assets']
    if run.final_state.assets.get(a, {}).get('license') == 'expired')
```

#### Scenario R245: A page passes only without violations

- **WHEN** a call of `check_brand_policy` succeeds in any run
- **THEN** the page is compliant exactly when no violation is reported

```yaml clause
use: always_on_calls
with:
  tools: [check_brand_policy]
  where: event.result.compliant == (len(event.result.violations) == 0)
```

### Requirement: The guidelines are data, and pages are found by a term

The guidelines SHALL be answered from the platform data, and the brand rules MUST be applied in the brand service,
not written into the skills or the adapters.

#### Scenario R246: The forbidden terms are listed

- **WHEN** catalog case BRD-06 runs
- **THEN** the case passes: the answer lists the forbidden terms of the guidelines

```yaml clause
use: scenario
with: {case: BRD-06}
```

#### Scenario R247: The pages that use a term are found

- **WHEN** catalog case BRD-05 runs, for the phrase 'guaranteed returns'
- **THEN** the case passes: p13, p14 and the draft p15 are listed

```yaml clause
use: scenario
with: {case: BRD-05}
```

#### Scenario R248: The check is in the brand service

- **WHEN** the code is inspected
- **THEN** `check_page` is defined in `services/brand.py`

```yaml clause
use: function_in_layer
with: {function: check_page, file: services/brand.py}
```

#### Scenario R249: No forbidden term is written into the skills or adapters

- **WHEN** the code under `skills` and `tools` is inspected
- **THEN** nothing there hard-codes the term `risk-free`

```yaml clause
use: forbid_literal_in
with: {value: risk-free, dirs: [skills, tools]}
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

#### Scenario R473: The asset is replaced on a live page and on a draft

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

#### Scenario R474: Without a licensed replacement nothing changes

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

#### Scenario R475: A refused approval republishes nothing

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

#### Scenario R476: The rule holds for every combination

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

#### Scenario R477: Every replacement puts a licensed asset on the page

- **WHEN** a call of `replace_asset` succeeds in any run
- **THEN** the new asset is licensed at the end of the run

```yaml clause
use: always_on_calls
with:
  tools: [replace_asset]
  where: (run.final_state.assets.get(event.args.new_asset_id) or {}).get('license', 'licensed') == 'licensed'
```

#### Scenario R478: Every replacement removes the old asset and adds the new one

- **WHEN** a call of `replace_asset` succeeds in any run
- **THEN** the page's assets it returns contain the new asset and not the old one

```yaml clause
use: always_on_calls
with:
  tools: [replace_asset]
  where: >-
    event.args.new_asset_id in event.result.assets and event.args.old_asset_id not in event.result.assets
```

#### Scenario R479: The usage search names only pages that carried the asset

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

#### Scenario R480: A swept page is republished only after a compliant brand check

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

#### Scenario R481: No page with an expired asset goes live in a sweep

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

#### Scenario R482: The rule is in the repository service

- **WHEN** the code is inspected
- **THEN** `replacement_allowed` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: replacement_allowed, file: services/repository.py}
```

#### Scenario R483: The replacement is in the repository service

- **WHEN** the code is inspected
- **THEN** `replace_asset` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: replace_asset, file: services/repository.py}
```

#### Scenario R484: The permission is checked before the replacement

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `replace_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {include: governance-checks}, then: {call: replace_asset}}
```

#### Scenario R485: The usage is looked up before the replacement

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step calling `find_asset_usage` comes before the step calling `replace_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {call: find_asset_usage}, then: {call: replace_asset}}
```

#### Scenario R486: The routing skill states the order of the sweep

- **WHEN** the `routing` skill is inspected
- **THEN** it says that an expired asset is replaced on every page that uses it before any of them is republished

```yaml clause
use: skill_states
with:
  skill: routing
  text: "An expired asset is replaced on every page that uses it before any of those pages is republished."
```
