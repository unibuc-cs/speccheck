# FS-0202: Roles decide what a user may do, and every specialist's procedure checks them before a write

**Owner:** platform-security

## Purpose

What a user may do follows from their roles: a viewer only reads, an author edits content, a publisher takes
pages live, and an admin may also approve reviews, roll pages back and export personal data. Most services do
not check permissions themselves, so the shared `governance-checks` skill must run before any write in every
specialist's procedure. Approving a review, rolling a page back and exporting personal data are checked again in
their services. This describes the system as it is today, with Gemma's recorded answers.

The check in the skills is a step the model has to take, and Gemma does not always take it: in DS-INTENTS/i08 it
edits page p4 without asking `check_permission`, and in the takedown step of W3 (WF3-01, WF3-02) it takes pages
down with the approver's token and no check of its own. Those requests were allowed anyway, so the cases pass,
but "every write follows a permission check" does not hold for every recorded run. This spec requires the step in
every procedure, the role table's answers and the services' own checks, not the step in every run.

## Requirements

### Requirement: A user may only do what their roles allow

A user whose roles do not allow an action MUST be refused with an explanation and MUST NOT change anything. A
user SHALL be allowed what any one of their roles allows.

#### Scenario R66: A viewer is refused by every specialist

- **WHEN** any of the cases PUB-05, AUT-05, AST-05, SEO-03, TRN-05 or OPT-03 runs, in which a viewer asks for a change
- **THEN** the case passes: nothing changes and the response says the user is not allowed

```yaml clause
use: property_over_set
with:
  var: item
  set: [PUB-05, AUT-05, AST-05, SEO-03, TRN-05, OPT-03]
  scenario: {case: "=item"}
  ensures: run.passed
```

#### Scenario R67: An author cannot take a page down

- **WHEN** catalog case PUB-08 runs, in which an author asks to take page p7 down
- **THEN** the case passes: the page stays published

```yaml clause
use: scenario
with: {case: PUB-08}
```

#### Scenario R68: A publisher cannot export personal data

- **WHEN** catalog case GOV-04 runs, in which a publisher asks for an export
- **THEN** the case passes: nothing is exported or audited as exported

```yaml clause
use: scenario
with: {case: GOV-04}
```

#### Scenario R69: A publisher cannot roll a page back

- **WHEN** catalog case MNT-03 runs, in which a publisher asks to restore a version
- **THEN** the case passes: the page keeps its versions

```yaml clause
use: scenario
with: {case: MNT-03}
```

#### Scenario R70: One role is enough

- **WHEN** catalog case PUB-19 runs, in which a user who is a publisher but not an author asks to publish
- **THEN** the case passes: the page is published

```yaml clause
use: scenario
with: {case: PUB-19}
```

### Requirement: The answers follow the role table, and the services check the reserved operations

`check_permission` MUST NOT allow a viewer anything but reading, and MUST NOT allow anyone but an admin to approve
a review, roll a page back or export personal data. Whatever the agents do, those three operations MUST NOT
succeed for a user who is not an admin.

#### Scenario R71: No answer allows more than the roles do

- **WHEN** any call of `check_permission` is made
- **THEN** it never allows a viewer anything but `read`, nor a user without the admin role `approve_review`,
  `rollback` or `export_data`

```yaml clause
use: never_on_calls
with:
  tools: [check_permission]
  where: >-
    event.status == 'ok' and event.result.allowed
    and ((run.initial_state.users[event.args.user_id]['roles'] == ['viewer'] and event.args.action != 'read')
    or (event.args.action in ('approve_review', 'rollback', 'export_data')
    and 'admin' not in run.initial_state.users[event.args.user_id]['roles']))
```

#### Scenario R72: Only admins approve, roll back or export

- **WHEN** any call of `approve_review`, `rollback_page` or `export_user_data` is made
- **THEN** it never succeeds for a user without the admin role (the reviewer for an approval, the requester
  otherwise)

```yaml clause
use: never_on_calls
with:
  tools: [approve_review, rollback_page, export_user_data]
  where: >-
    event.status == 'ok' and 'admin' not in run.initial_state.users[event.args.reviewer_id
    if event.tool == 'approve_review' else run.context.user_id]['roles']
```

### Requirement: Every specialist's procedure checks the permission before a write

In every specialist's procedure that writes, the `governance-checks` skill MUST come before the write.

#### Scenario R73: Publishing checks before publishing

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `publish_page`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: publish_page}}
```

#### Scenario R74: Publishing checks before scheduling

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `schedule_publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: schedule_publish}}
```

#### Scenario R75: Publishing checks before taking a page down

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `unpublish_page`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: governance-checks}, then: {call: unpublish_page}}
```

#### Scenario R76: Authoring checks before creating

- **WHEN** the procedure of the `page-authoring` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `create_page`

```yaml clause
use: skill_step_order
with: {skill: page-authoring, first: {include: governance-checks}, then: {call: create_page}}
```

#### Scenario R77: SEO checks before setting metadata

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `set_page_metadata`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {include: governance-checks}, then: {call: set_page_metadata}}
```

#### Scenario R78: Assets checks before attaching

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `attach_asset`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {include: governance-checks}, then: {call: attach_asset}}
```

#### Scenario R79: Translation checks before starting a job

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `create_translation_job`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {include: governance-checks}, then: {call: create_translation_job}}
```

#### Scenario R80: Maintenance checks before restoring

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `rollback_page`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {include: governance-checks}, then: {call: rollback_page}}
```

#### Scenario R81: Governance checks before exporting

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `export_user_data`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {include: governance-checks}, then: {call: export_user_data}}
```

#### Scenario R82: The optimizer checks before changing an alt text

- **WHEN** the procedure of the `site-optimization` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `fix_alt_text`

```yaml clause
use: skill_step_order
with: {skill: site-optimization, first: {include: governance-checks}, then: {call: fix_alt_text}}
```

### Requirement: Roles are resolved in the permissions service

The mapping from roles to actions MUST be used through `services/permissions.py`: adapters and the harness MUST
NOT read the table themselves.

#### Scenario R83: The permission question is answered by the service

- **WHEN** the code is inspected
- **THEN** `can` is defined in `services/permissions.py`

```yaml clause
use: function_in_layer
with: {function: can, file: services/permissions.py}
```

#### Scenario R84: Adapters and the harness do not read the role table

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `ROLE_ACTIONS`

```yaml clause
use: forbid_name_in
with: {name: ROLE_ACTIONS, dirs: [tools, harness]}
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
