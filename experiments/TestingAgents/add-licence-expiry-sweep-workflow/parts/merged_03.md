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
