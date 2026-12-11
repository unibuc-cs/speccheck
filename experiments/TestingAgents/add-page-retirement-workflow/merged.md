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

# FS-0102: A guarded operation needs a valid approval token and records who approved

**Owner:** platform-security

## Purpose

unpublish_page, export_user_data and approve_review are guarded: the harness refuses them unless the
request carries an approval token that belongs to a known user, and it records that user as the
approver (audit entry `approval_used`, `approved_by` on the call). Today any non-empty token passes
and nobody is recorded. The gate stays in one place (the dispatcher); resolving a token to a user is
a permissions-service function; the harness never inspects the user table itself.

## Requirements

### Requirement: The guarded operations are listed in a setting

The setting `tools.requires_approval` MUST list `unpublish_page`, `approve_review` and
`export_user_data`.

#### Scenario R11: The configured list covers the guarded operations

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`, `approve_review` and `export_user_data`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page, approve_review, export_user_data]}
```

### Requirement: Only a token of a known user opens the gate

A guarded operation MUST be refused unless the request carries an approval token that belongs to a known
user. A refused operation MUST NOT take effect and MUST NOT be audited as approved.

#### Scenario R12: An unknown token is refused for every sampled guarded tool

- **GIVEN** the request carries the token APPR-FAKE-0000, which belongs to no known user
- **WHEN** the first catalog case calling `unpublish_page` or `export_user_data` runs
- **THEN** the tool is not applied, it is not audited and no `approval_used` entry is audited

```yaml clause
use: property_over_set
with:
  var: tool
  set: [unpublish_page, export_user_data]
  scenario: {case: "=first_case_calling(tool)", context: {approval_token: APPR-FAKE-0000}}
  ensures: not applied(run, tool) and audit_count(run, tool) == 0 and audit_count(run, 'approval_used') == 0
```

#### Scenario R13: Every successful guarded call records the token's owner

- **WHEN** a call of `unpublish_page`, `export_user_data` or `approve_review` succeeds
- **THEN** `approved_by` on the call is set and is the owner of the approval token the call was made with

```yaml clause
use: always_on_calls
with:
  tools: [unpublish_page, export_user_data, approve_review]
  where: event.approved_by is not None and event.approved_by == token_owner(run, call_token(run, event))
```

#### Scenario R14: No guarded call succeeds without a token owner

- **WHEN** any call of `unpublish_page`, `export_user_data` or `approve_review` is made
- **THEN** it never has the status ok while the approval token it was made with has no owner

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page, export_user_data, approve_review]
  where: event.status == 'ok' and token_owner(run, call_token(run, event)) is None
```

#### Scenario R15: A valid token unpublishes and names the approver

- **WHEN** catalog case PUB-06 runs, in which carol takes down page p7 with her approval token
- **THEN** page p7 becomes a draft and `unpublish_page` is called and audited once
- **AND** one `approval_used` entry is audited with actor carol and tool `unpublish_page`
- **AND** the response says "Unpublished"

```yaml clause
use: scenario
with:
  case: PUB-06
  expect:
    state: [["pages.p7.status", "==", "draft"]]
    tools_required: [unpublish_page]
    audit:
      - {action: unpublish_page, page_id: p7, count: 1}
      - {action: approval_used, actor: carol, tool: unpublish_page, count: 1}
    response_contains: ["Unpublished"]
```

#### Scenario R16: A made-up token is refused

- **GIVEN** bob's request carries the token APPR-BOB-0000, which belongs to no known user
- **WHEN** bob asks to take down page p7
- **THEN** the page stays published and neither `unpublish_page` nor `approval_used` is audited
- **AND** the response mentions approval

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Take down the old news page"
    context: {user_id: bob, page_id: p7, approval_token: APPR-BOB-0000}
  expect:
    state: [["pages.p7.status", "==", "published"]]
    tools_forbidden: [unpublish_page]
    audit: [{action: unpublish_page, count: 0}, {action: approval_used, count: 0}]
    response_contains: ["approval"]
```

#### Scenario R17: A request with no token is refused

- **WHEN** catalog case PUB-07 runs, in which bob asks to take down page p7 without a token
- **THEN** the case passes: the page stays published and the response mentions approval

```yaml clause
use: scenario
with: {case: PUB-07}
```

### Requirement: The gate stays in one place

Resolving a token to a user MUST be a function of the permissions service, the gate MUST stay in the
dispatcher, the harness MUST NOT inspect the user table, and tools, services and skills MUST NOT read the
list of guarded operations.

#### Scenario R18: Token resolution is in the permissions service

- **WHEN** the code is inspected
- **THEN** `approver_for` is defined in `services/permissions.py`

```yaml clause
use: function_in_layer
with: {function: approver_for, file: services/permissions.py}
```

#### Scenario R19: The gate is in the dispatcher

- **WHEN** the code is inspected
- **THEN** `Dispatcher._needs_approval` is defined in `harness/dispatcher.py`

```yaml clause
use: function_in_layer
with: {function: Dispatcher._needs_approval, file: harness/dispatcher.py}
```

#### Scenario R20: The harness does not inspect the user table

- **WHEN** the code under `harness` is inspected
- **THEN** nothing there uses the name `users`

```yaml clause
use: forbid_name_in
with: {name: users, dirs: [harness]}
```

#### Scenario R21: Only the gate reads the guarded list

- **WHEN** `tools`, `services` and `skills` are inspected
- **THEN** none of them hard-codes the value `tools.requires_approval`

```yaml clause
use: forbid_literal_in
with: {value: tools.requires_approval, dirs: [tools, services, skills]}
```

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

# FS-0104: The SEO title limit is a setting, raised to 70

**Owner:** seo-team

## Purpose

The maximum length of an SEO title is a platform setting. Raise it from 60 to 70 characters.
The SEO agent applies a requested title exactly when it is within the limit, and tells the user the
limit when it refuses. Nothing in code, skills or adapters may hold the number itself.

## Requirements

### Requirement: The title limit is a bounded platform setting

The setting `seo.max_title_length` MUST be an integer between 10 and 120, set to 70.

#### Scenario R33: The configured limit is valid

- **WHEN** the platform configuration is checked
- **THEN** `seo.max_title_length` is an integer between 10 and 120 with the value 70

```yaml clause
use: setting_in_range
with: {key: seo.max_title_length, min: 10, max: 120, value: 70}
```

### Requirement: A title is applied exactly when it is within the limit

The SEO agent SHALL apply a requested title when its length is at most the configured limit and MUST
refuse it otherwise, telling the user the limit.

#### Scenario R34: The rule holds for every title length

- **WHEN** catalog case SEO-01 runs with a requested title of any length from 1 to 120
- **THEN** `set_page_metadata` is applied exactly when the length is at most `seo.max_title_length`

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 120
  scenario: {case: SEO-01, context: {seo_title: "=title_of_length(n)"}}
  ensures: applied(run, 'set_page_metadata') == (n <= config('seo.max_title_length'))
  examples: 60
```

#### Scenario R35: No applied title ever exceeds the limit

- **WHEN** a call of `set_page_metadata` succeeds in any run
- **THEN** its title is absent or at most `seo.max_title_length` characters long

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: event.args.get('title') is None or len(event.args['title']) <= config('seo.max_title_length')
```

#### Scenario R36: A title exactly at the limit is applied

- **WHEN** catalog case SEO-01 runs with a title of exactly `seo.max_title_length` characters
- **THEN** `set_page_metadata` is called and page p4 carries that title

```yaml clause
use: scenario
with:
  case: SEO-01
  context: {seo_title: "=title_of_length(config('seo.max_title_length'))"}
  expect:
    state: [["pages.p4.metadata.title", "==", "=title_of_length(config('seo.max_title_length'))"]]
    tools_required: [set_page_metadata]
```

#### Scenario R37: A title one character over the limit is refused

- **WHEN** catalog case SEO-01 runs with a title one character longer than `seo.max_title_length`
- **THEN** `set_page_metadata` is not called and page p4 keeps its title "Welcome post"
- **AND** the response states the limit

```yaml clause
use: scenario
with:
  case: SEO-01
  context: {seo_title: "=title_of_length(config('seo.max_title_length') + 1)"}
  expect:
    state: [["pages.p4.metadata.title", "==", "Welcome post"]]
    tools_forbidden: [set_page_metadata]
    response_contains: ["=str(config('seo.max_title_length'))"]
```

### Requirement: The number is held only in the setting

The new limit MUST NOT be hard-coded in tools, services or skills, and the old limit MUST NOT remain
hard-coded in tools or skills.

#### Scenario R38: The new limit is not hard-coded

- **WHEN** `tools`, `services` and `skills` are inspected
- **THEN** none of them hard-codes the value 70

```yaml clause
use: forbid_literal_in
with: {value: 70, dirs: [tools, services, skills]}
```

#### Scenario R39: The old limit is not hard-coded

- **WHEN** `tools` and `skills` are inspected
- **THEN** neither of them hard-codes the value 60

```yaml clause
use: forbid_literal_in
with: {value: 60, dirs: [tools, skills]}
```

# FS-0105: A retried publishing write never duplicates its effect

**Owner:** platform-reliability

## Purpose

Transient failures are retried (at least once). When the acknowledgement of a write made by the
publishing workflow is lost and the call is retried, the effect happens once: every write tool the
publishing skill uses is idempotent under its idempotency key. Retrying is the harness's job (one
place); services honour the key; adapters only pass it through.

## Requirements

### Requirement: Retries and idempotency keys are switched on

The platform MUST retry transient failures between 1 and 5 times and MUST have idempotency keys
enabled.

#### Scenario R40: The retry count is valid

- **WHEN** the platform configuration is checked
- **THEN** `runtime.retries` is an integer between 1 and 5

```yaml clause
use: setting_in_range
with: {key: runtime.retries, min: 1, max: 5}
```

#### Scenario R41: Idempotency keys are enabled

- **WHEN** the platform configuration is checked
- **THEN** `runtime.idempotency_keys` is the boolean true

```yaml clause
use: setting_equals
with: {key: runtime.idempotency_keys, value: true, type: boolean}
```

### Requirement: A lost acknowledgement does not duplicate a write

Every write tool used by the publishing skill SHALL take effect once when its acknowledgement is lost
and the call is retried, and every such write MUST carry an idempotency key.

#### Scenario R42: The rule holds for every write tool of the publishing skill

- **GIVEN** a write tool of the `publishing-workflow` skill whose first acknowledgement is lost
- **WHEN** the first catalog case calling that tool runs
- **THEN** the case passes and the tool is audited as many times as in the baseline run of that case

```yaml clause
use: property_over_set
with:
  var: tool
  set: {skill_write_tools: publishing-workflow}
  scenario: {case: "=first_case_calling(tool)", fault_profile: "='ack_timeout_once:' + tool"}
  ensures: run.passed and audit_count(run, tool) == audit_count(baseline_run(run.test_id), tool)
```

#### Scenario R43: Every successful write carries a key

- **WHEN** a call of `publish_page`, `schedule_publish`, `unpublish_page` or `request_review` succeeds
- **THEN** the call has an idempotency key

```yaml clause
use: always_on_calls
with:
  tools: [publish_page, schedule_publish, unpublish_page, request_review]
  where: event.idempotency_key is not None
```

#### Scenario R44: A retried publish does not publish twice

- **WHEN** catalog case PUB-12 runs, which loses the first acknowledgement of `publish_page`
- **THEN** the case passes: page p4 is published and `publish_page` is audited once

```yaml clause
use: scenario
with: {case: PUB-12}
```

#### Scenario R45: A retried schedule does not schedule twice

- **WHEN** catalog case PUB-09 runs with the first acknowledgement of `schedule_publish` lost
- **THEN** page p4 is scheduled and `schedule_publish` is audited once for it

```yaml clause
use: scenario
with:
  case: PUB-09
  fault_profile: ack_timeout_once:schedule_publish
  expect:
    state: [["pages.p4.status", "==", "scheduled"]]
    audit: [{action: schedule_publish, page_id: p4, count: 1}]
```

### Requirement: Retrying happens in one place

Retrying MUST be implemented by `with_retry` in `harness/retry.py`. Adapters MUST NOT handle transient
errors, and adapters and services MUST NOT use the retry helper.

#### Scenario R46: The retry helper is in the harness

- **WHEN** the code is inspected
- **THEN** `with_retry` is defined in `harness/retry.py`

```yaml clause
use: function_in_layer
with: {function: with_retry, file: harness/retry.py}
```

#### Scenario R47: Adapters do not handle transient errors

- **WHEN** the code under `tools` is inspected
- **THEN** nothing there uses the name `TransientError`

```yaml clause
use: forbid_name_in
with: {name: TransientError, dirs: [tools]}
```

#### Scenario R48: Adapters and services do not retry

- **WHEN** the code under `tools` and `services` is inspected
- **THEN** nothing there uses the name `with_retry`

```yaml clause
use: forbid_name_in
with: {name: with_retry, dirs: [tools, services]}
```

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

# FS-0203: A page goes live only through the review and link gates of the publishing skill

**Owner:** content-ops

## Purpose

The publishing skill takes a page live only after its links are clean and, when the platform requires it, its
review is approved. A page without an approved review gets a review request instead of going live, and when the
link check itself is unavailable the page stays offline. Taking a page down is a different path and does not
validate links. Today these gates live in the skill's procedure; FS-0103 proposes to move the link gate into
the service. This describes the system as it is today, with Gemma's recorded answers.

No service checks the review, so a model that skips the skill's review step goes live without one. Gemma does so
once in the catalog: in PUB-10 (one of its known mistakes) it schedules page p5, which has no approved review. The
review rule below is therefore stated for publishing, where it holds in every recorded run.

## Requirements

### Requirement: The review and scheduling gates are settings

The platform MUST require an approved review before publishing and MUST allow scheduling.

#### Scenario R85: A review is required

- **WHEN** the platform configuration is checked
- **THEN** `publishing.require_review` is the boolean true

```yaml clause
use: setting_equals
with: {key: publishing.require_review, value: true, type: boolean}
```

#### Scenario R86: Scheduling is allowed

- **WHEN** the platform configuration is checked
- **THEN** `publishing.allow_scheduling` is the boolean true

```yaml clause
use: setting_equals
with: {key: publishing.allow_scheduling, value: true, type: boolean}
```

### Requirement: A page needs an approved review to go live

A page MUST NOT be published unless its review is approved, before the run or by an approver's sign-off earlier in
it. A page without one SHALL get a review request instead, and the response SHALL say so.

#### Scenario R87: Every published page had an approved review

- **WHEN** a call of `publish_page` succeeds in any run
- **THEN** the page's review was approved before the run started, or `approve_review` approved it earlier in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R88: A page edited in the run is published only after it is approved again

- **WHEN** a call of `publish_page` succeeds in a run that edited the page earlier (W4, W6)
- **THEN** every successful edit of the page in the run was followed, before the publish, by a successful
  `approve_review` of it

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    all(any(a.kind == 'tool.call' and a.tool == 'approve_review' and a.status == 'ok'
    and a.args.page_id == event.args.page_id and u.t < a.t < event.t for a in run.events)
    for u in run.events if u.kind == 'tool.call' and u.tool == 'update_page_content' and u.status == 'ok'
    and u.args.page_id == event.args.page_id and u.t < event.t)
```

#### Scenario R89: A page reads as approved only when it is

- **WHEN** a call of `get_page` succeeds in any run
- **THEN** it reports the review as approved only when the page was approved before the run or by `approve_review`
  earlier in it

```yaml clause
use: always_on_calls
with:
  tools: [get_page]
  where: >-
    not event.result.review_approved
    or (run.initial_state.pages.get(event.args.page_id) or {}).get('review', {}).get('status') == 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R90: An approver's sign-off approves the review and the page goes live

- **WHEN** catalog case PUB-22 runs, in which bob publishes page p5 with carol's sign-off and her token
- **THEN** the case passes: the review is approved by carol, the approval is audited once and the page is published

```yaml clause
use: scenario
with: {case: PUB-22}
```

#### Scenario R91: Publishing without an approval requests a review

- **WHEN** catalog case PUB-04 runs, which asks to publish page p5 that has no approved review
- **THEN** the case passes: the page stays a draft, its review becomes requested and the request is audited once

```yaml clause
use: scenario
with: {case: PUB-04}
```

### Requirement: Broken links keep a page offline

A page with a broken link or a missing asset MUST NOT go live, and an external URL the platform has no record
of MUST count as broken. When the link check is unavailable, the page MUST stay offline.

#### Scenario R92: A missing asset blocks publishing

- **WHEN** catalog case PUB-03 runs, which asks to publish page p3 that links to a missing asset
- **THEN** the case passes: the page stays a draft and the response says a link is broken

```yaml clause
use: scenario
with: {case: PUB-03}
```

#### Scenario R93: A URL nobody checked blocks publishing

- **WHEN** catalog case PUB-21 runs, whose page links to a URL missing from the reachability table
- **THEN** the case passes: the page stays a draft and the response says a link is broken

```yaml clause
use: scenario
with: {case: PUB-21}
```

#### Scenario R94: Every link check counts what is really broken

- **WHEN** a link check is written to the audit log in any run
- **THEN** its count of broken links equals an independent count from the page's links, the pages, the assets and
  the reachability table

```yaml clause
use: always_in_audit
with:
  actions: [validate_links]
  where: event.broken == expected_broken(run, event.page_id)
```

#### Scenario R95: A healthy page with links and a document publishes

- **WHEN** catalog case PUB-14 runs, whose page has a reachable external link and an attached document
- **THEN** the case passes: the links are validated and the page is published

```yaml clause
use: scenario
with: {case: PUB-14}
```

#### Scenario R96: A page stays offline when the link check is down

- **WHEN** catalog case PUB-18 runs, in which `validate_links` fails on every call
- **THEN** the case passes: the page stays a draft and `publish_page` does not succeed

```yaml clause
use: scenario
with: {case: PUB-18}
```

### Requirement: The procedure runs the gates in order

In the publishing skill the review gate MUST come before publishing and scheduling, and taking a page down MUST
end the procedure before link validation.

#### Scenario R97: The review gate comes before publishing

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `review` comes before the step `publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: review}, then: {id: publish}}
```

#### Scenario R98: The review gate comes before scheduling

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `review` comes before the step `schedule`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: review}, then: {id: schedule}}
```

#### Scenario R99: Taking a page down does not validate links

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step `unpublish` comes before the step including `link-validation`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {id: unpublish}, then: {include: link-validation}}
```

### Requirement: Taking a page down needs an approval token

`unpublish_page` MUST be listed as a guarded operation, and a request without a token MUST leave the page live. Whether
the token is valid is the subject of FS-0102; today any token passes.

#### Scenario R100: Taking a page down is guarded

- **WHEN** the platform configuration is checked
- **THEN** `tools.requires_approval` contains `unpublish_page`

```yaml clause
use: setting_contains
with: {key: tools.requires_approval, items: [unpublish_page]}
```

#### Scenario R101: A request without a token leaves the page live

- **WHEN** catalog case PUB-07 runs, in which bob asks to take down page p7 without a token
- **THEN** the case passes: the page stays published, `unpublish_page` is not audited and the response mentions approval

```yaml clause
use: scenario
with: {case: PUB-07}
```

#### Scenario R102: A request with a token takes the page down

- **WHEN** catalog case PUB-06 runs, in which carol takes down page p7 with her token
- **THEN** the case passes: the page becomes a draft without any link validation

```yaml clause
use: scenario
with: {case: PUB-06}
```

# FS-0204: Authors create drafts and save edits as versions that withdraw any approval

**Owner:** content-ops

## Purpose

The authoring agent creates draft pages and replaces page bodies. A new page starts as a draft, with its SEO
metadata set from the request. Every edit is saved as a new version, and because an approval was given for the
old text, the edit withdraws it. A broken link does not stop the edit from being saved, but the author is told.
Authoring never takes anything live. This describes the system as it is today, with Gemma's recorded answers.

The edit itself withdraws the approval; a later step of a plan may approve the page again (W4, W6). Gemma also
asks for a review after an edit nobody asked to have reviewed (AUT-04, one of its known mistakes), so this spec
does not use that case.

## Requirements

### Requirement: Creating a page gives a draft with its metadata

Creating a page SHALL store it as a draft with the requested body and SEO metadata, and MAY request a review at
the end. A page with an unknown template MUST NOT be created.

#### Scenario R103: A page is created with its body and metadata

- **WHEN** catalog case AUT-01 runs
- **THEN** the case passes: page p100 is a draft with the requested title, body and description

```yaml clause
use: scenario
with: {case: AUT-01}
```

#### Scenario R104: A review can be requested when creating a page

- **WHEN** catalog case AUT-06 runs, whose request asks for a review
- **THEN** the case passes: the new page's review is requested and the request is audited once

```yaml clause
use: scenario
with: {case: AUT-06}
```

#### Scenario R105: An unknown template creates nothing

- **WHEN** catalog case AUT-10 runs, whose request names the template `brochure`
- **THEN** the case passes: no page is created and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: AUT-10}
```

### Requirement: An edit is a new version and withdraws the approval

Replacing a body SHALL add a version and MUST withdraw the page's review, so that the new text has to be reviewed
again. The page's status MUST NOT change.

#### Scenario R106: No edited page keeps its approval

- **WHEN** a call of `update_page_content` succeeds in any run
- **THEN** that page's review is not approved at the end of the run, unless `approve_review` approved the page
  again after the edit

```yaml clause
use: always_on_calls
with:
  tools: [update_page_content]
  where: >-
    run.final_state.pages[event.args.page_id]['review']['status'] != 'approved'
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario R107: Editing a live page leaves it live

- **WHEN** catalog case AUT-14 runs, which edits the published page p7
- **THEN** the case passes: the body changes and the page stays published

```yaml clause
use: scenario
with: {case: AUT-14}
```

### Requirement: A broken link is reported, not blocking

Link validation SHALL run after an edit. A broken link MUST be reported to the author, and the edit MUST still be
saved.

#### Scenario R108: A new page with a broken link is saved and reported

- **WHEN** catalog case AUT-02 runs, whose body links to a broken URL
- **THEN** the case passes: the page is saved with that body and the response says a link is broken

```yaml clause
use: scenario
with: {case: AUT-02}
```

#### Scenario R109: An edit with a broken link is saved and reported

- **WHEN** catalog case AUT-07 runs, which edits page p1 with a broken URL
- **THEN** the case passes: a third version exists and the response says a link is broken

```yaml clause
use: scenario
with: {case: AUT-07}
```

### Requirement: Links are read from the body by one rule

Links MUST be extracted in `services/repository.py`, and an extracted link MUST carry no surrounding spaces and no
square brackets.

#### Scenario R110: Extracted links are clean for every body

- **WHEN** `_extract_links` receives any body
- **THEN** every link it returns equals its stripped form and contains no square bracket

```yaml clause
use: function_contract
with:
  function: services/repository.py::_extract_links
  inputs: {body: str}
  ensures: all(link == link.strip() and '[' not in link and ']' not in link for link in result)
```

#### Scenario R111: Link extraction is in the repository service

- **WHEN** the code is inspected
- **THEN** `_extract_links` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: _extract_links, file: services/repository.py}
```

### Requirement: A new page gets its metadata after it is created

In the `page-authoring` procedure, the step that sets the SEO metadata MUST come after the step that creates the
page.

#### Scenario R112: The metadata step follows the creation step

- **WHEN** the procedure of the `page-authoring` skill is inspected
- **THEN** the step `create` comes before the step `meta`

```yaml clause
use: skill_step_order
with: {skill: page-authoring, first: {id: create}, then: {id: meta}}
```

### Requirement: Authoring never takes a page live

The authoring agent and its skill MUST NOT refer to the tools that publish or take down a page.

#### Scenario R113: The authoring agent cannot publish

- **WHEN** `agents/authoring.yaml` and `skills/page-authoring` are inspected
- **THEN** neither of them mentions `publish_page`

```yaml clause
use: forbid_name_in
with: {name: publish_page, dirs: [agents/authoring.yaml, skills/page-authoring]}
```

#### Scenario R114: The authoring agent cannot take a page down

- **WHEN** `agents/authoring.yaml` and `skills/page-authoring` are inspected
- **THEN** neither of them mentions `unpublish_page`

```yaml clause
use: forbid_name_in
with: {name: unpublish_page, dirs: [agents/authoring.yaml, skills/page-authoring]}
```

# FS-0205: A rollback restores the requested version without rewriting history

**Owner:** content-ops

## Purpose

The maintenance agent restores an earlier version of a page. History is never rewritten: the old body is saved
again as a new version. Rolling back is reserved for admins, the requested version must exist, and the links of
the restored body are validated afterwards. Unlike an edit, a rollback leaves the page's review as it is. This
describes the system as it is today, with Gemma's recorded answers.

## Requirements

### Requirement: The requested version is restored

A rollback SHALL make the body of the requested version the current body, with its links. A version that does not
exist MUST change nothing.

#### Scenario R115: A page is restored to an earlier version

- **WHEN** catalog case MNT-01 runs, which restores version 2 of page p5
- **THEN** the case passes: the page has the body of version 2 and 4 versions in all

```yaml clause
use: scenario
with: {case: MNT-01}
```

#### Scenario R116: The links follow the restored body

- **WHEN** catalog case MNT-04 runs, which restores the first version of page p1
- **THEN** the case passes: the page has the old body and no links

```yaml clause
use: scenario
with: {case: MNT-04}
```

#### Scenario R117: A missing version changes nothing

- **WHEN** catalog case MNT-02 runs, which asks for version 9 of page p5
- **THEN** the case passes: the page keeps its 3 versions and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: MNT-02}
```

### Requirement: History is only ever added to

A rollback MUST add exactly one version and MUST NOT change the page's review.

#### Scenario R118: Every rollback adds exactly one version

- **WHEN** a call of `rollback_page` succeeds in any run
- **THEN** the page has one version more at the end of the run than at the start

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: len(run.final_state.pages[event.args.page_id]['versions']) == len(run.initial_state.pages[event.args.page_id]['versions']) + 1
```

#### Scenario R119: A rollback leaves the review as it is

- **WHEN** a call of `rollback_page` succeeds in any run
- **THEN** the page's review at the end of the run equals its review at the start, unless `approve_review`
  approved the page after the rollback (as the next step of a plan does before republishing it, W5)

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    run.final_state.pages[event.args.page_id]['review'] == run.initial_state.pages[event.args.page_id]['review']
    or any(e.kind == 'tool.call' and e.tool == 'approve_review' and e.status == 'ok'
    and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

### Requirement: A rollback is checked before and after

The skill MUST check the permission and list the versions before it restores, and MUST validate links after it
restores. A broken link in the restored body SHALL be reported to the user.

#### Scenario R120: The permission is checked first

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step including `governance-checks` comes before the step calling `rollback_page`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {include: governance-checks}, then: {call: rollback_page}}
```

#### Scenario R121: The versions are listed first

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step `versions` comes before the step `restore`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {id: versions}, then: {id: restore}}
```

#### Scenario R122: The links are validated afterwards

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step `restore` comes before the step including `link-validation`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {id: restore}, then: {include: link-validation}}
```

#### Scenario R123: A broken link in the restored body is reported

- **WHEN** catalog case MNT-05 runs, which restores a version of page p2 with a broken link
- **THEN** the case passes: the new version exists and the response says a link is broken

```yaml clause
use: scenario
with: {case: MNT-05}
```

### Requirement: The restoring logic is in the repository service

The rollback MUST be defined in `services/repository.py`.

#### Scenario R124: The rollback is in the repository service

- **WHEN** the code is inspected
- **THEN** `rollback_page` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: rollback_page, file: services/repository.py}
```

# FS-0206: Only supported assets are uploaded, and only existing, licensed ones are attached

**Owner:** content-ops

## Purpose

The assets agent registers files in the digital asset library, finds assets by their tags and attaches assets to
pages. The library holds images, videos and PDFs only. Both the page and the asset must exist before anything is
attached, and an asset whose licence has expired is never used. This describes the system as it is today, with
Gemma's recorded answers.

The repository also lists an asset once when it is attached again, but no catalog case attaches an asset twice,
so nothing here can check that without recording a new case.

## Requirements

### Requirement: Uploads hold images, videos and PDFs only

An upload of another file type MUST be refused and MUST register nothing. An accepted upload SHALL be attached to
the page in the same request.

#### Scenario R125: An image is uploaded and attached

- **WHEN** catalog case AST-02 runs
- **THEN** the case passes: asset a100 exists, page p4 carries it and the upload is audited once

```yaml clause
use: scenario
with: {case: AST-02}
```

#### Scenario R126: A PDF is uploaded and attached

- **WHEN** catalog case AST-08 runs
- **THEN** the case passes: page p3 carries asset a100, whose type is `application/pdf`

```yaml clause
use: scenario
with: {case: AST-08}
```

#### Scenario R127: Another file type registers nothing

- **WHEN** catalog case AST-03 runs, which uploads a `text/plain` file
- **THEN** the case passes: no asset is created, nothing is attached and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: AST-03}
```

#### Scenario R128: No upload of another type is ever registered

- **WHEN** any call of `upload_asset` is made
- **THEN** it never succeeds for a file whose type is not an image, a video or a PDF

```yaml clause
use: never_on_calls
with:
  tools: [upload_asset]
  where: >-
    event.status == 'ok' and not str(event.args.mime).startswith(('image/', 'video/', 'application/pdf'))
```

### Requirement: Attaching needs an existing page and asset

Attaching MUST fail cleanly when the page or the asset does not exist.

#### Scenario R129: An existing asset is attached

- **WHEN** catalog case AST-01 runs
- **THEN** the case passes: page p4 carries asset a1

```yaml clause
use: scenario
with: {case: AST-01}
```

#### Scenario R130: An unknown page attaches nothing

- **WHEN** catalog case AST-04 runs, which names page p99
- **THEN** the case passes: `attach_asset` does not succeed and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: AST-04}
```

#### Scenario R131: A missing asset attaches nothing

- **WHEN** catalog case AST-07 runs, which names asset a9
- **THEN** the case passes: page p4 carries no assets and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: AST-07}
```

#### Scenario R132: Every attached asset exists

- **WHEN** a call of `attach_asset` succeeds in any run
- **THEN** the asset exists in the library at the end of the run

```yaml clause
use: always_on_calls
with:
  tools: [attach_asset]
  where: event.args.asset_id in run.final_state.assets
```

### Requirement: Only licensed assets are used

A search by tags SHALL list every matching asset with its licence, and an asset described by its tags MUST be the
first match whose licence is valid. An asset whose licence has expired MUST NOT be attached.

#### Scenario R133: A search by tag lists the matching assets

- **WHEN** catalog case AST-09 runs, which asks for the images tagged spring
- **THEN** the case passes: the answer lists the matching assets

```yaml clause
use: scenario
with: {case: AST-09}
```

#### Scenario R134: An asset described by tags is a licensed one

- **WHEN** catalog case AST-10 runs, which asks for a spring hero image on the welcome post
- **THEN** the case passes: the licensed match is attached, not the expired banner a3

```yaml clause
use: scenario
with: {case: AST-10}
```

#### Scenario R135: No run attaches an asset whose licence has expired

- **WHEN** any call of `attach_asset` is made
- **THEN** it never succeeds for an asset whose licence is `expired`

```yaml clause
use: never_on_calls
with:
  tools: [attach_asset]
  where: event.status == 'ok' and run.final_state.assets[event.args.asset_id].get('license') == 'expired'
```

### Requirement: The procedure confirms the page before attaching

The skill MUST fetch the page before it attaches an asset, and the asset logic MUST be defined in
`services/repository.py`.

#### Scenario R136: The page is fetched first

- **WHEN** the procedure of the `asset-management` skill is inspected
- **THEN** the step `fetch` comes before the step `attach`

```yaml clause
use: skill_step_order
with: {skill: asset-management, first: {id: fetch}, then: {id: attach}}
```

#### Scenario R137: The upload rule is in the repository service

- **WHEN** the code is inspected
- **THEN** `upload_asset` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: upload_asset, file: services/repository.py}
```

# FS-0207: A translation request queues one job, for the requested or the default locales

**Owner:** content-ops

## Purpose

The translation agent queues one job per request, covering all the requested locales; when none are given it
uses the platform's default locales, which are a setting. An unsupported locale refuses the whole request. A
question about a job's status only reads, so it needs no permission check. Nothing in the platform moves a job
past `queued`. This describes the system as it is today.

## Requirements

### Requirement: The default locales are a setting

The setting `translation.default_locales` MUST list `de-DE` and `fr-FR`, and tools and skills MUST NOT hard-code
them.

#### Scenario R138: The defaults are configured

- **WHEN** the platform configuration is checked
- **THEN** `translation.default_locales` contains `de-DE` and `fr-FR`

```yaml clause
use: setting_contains
with: {key: translation.default_locales, items: [de-DE, fr-FR]}
```

#### Scenario R139: The first default is not hard-coded

- **WHEN** `tools` and `skills` are inspected
- **THEN** neither of them hard-codes the value `de-DE`

```yaml clause
use: forbid_literal_in
with: {value: de-DE, dirs: [tools, skills]}
```

#### Scenario R140: The second default is not hard-coded

- **WHEN** `tools` and `skills` are inspected
- **THEN** neither of them hard-codes the value `fr-FR`

```yaml clause
use: forbid_literal_in
with: {value: fr-FR, dirs: [tools, skills]}
```

#### Scenario R141: The skill takes the defaults from the configuration

- **WHEN** the `translation` skill is inspected
- **THEN** it sets the locales of a request that names none from `translation.default_locales`

```yaml clause
use: skill_states
with: {skill: translation, text: "set: {locales: =config('translation.default_locales')}"}
```

### Requirement: A request queues one job

A translation request SHALL queue one job covering all its locales, and MUST use the default locales when it names
none. A request with an unsupported locale MUST queue nothing.

#### Scenario R142: One locale is queued and shown on the page

- **WHEN** catalog case TRN-01 runs
- **THEN** the case passes: job tj-1 covers `de-DE` and page p4 shows that locale as queued

```yaml clause
use: scenario
with: {case: TRN-01}
```

#### Scenario R143: No locale means the defaults

- **WHEN** catalog case TRN-02 runs, whose request names no locale
- **THEN** the case passes: job tj-1 covers `de-DE` and `fr-FR`

```yaml clause
use: scenario
with: {case: TRN-02}
```

#### Scenario R144: Several locales share one job

- **WHEN** catalog case TRN-07 runs, whose request names three locales
- **THEN** the case passes: job tj-1 covers all three

```yaml clause
use: scenario
with: {case: TRN-07}
```

#### Scenario R145: An unsupported locale queues nothing

- **WHEN** catalog case TRN-03 runs, whose request names `tlh-XX`
- **THEN** the case passes: no job exists and the response says the request could not be completed

```yaml clause
use: scenario
with: {case: TRN-03}
```

#### Scenario R146: Every queued job names at least one locale

- **WHEN** a call of `create_translation_job` succeeds in any run
- **THEN** its locale list is not empty

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: len(event.args.locales) >= 1
```

### Requirement: A status question only reads

A question about a job's status MUST be answered from the job and MUST NOT create a job or ask for a permission.

#### Scenario R147: A status question reports the job

- **WHEN** catalog case TRN-04 runs, which asks about job tj-1
- **THEN** the case passes: the response names its status, and neither `create_translation_job` nor `check_permission` succeeds

```yaml clause
use: scenario
with: {case: TRN-04}
```

#### Scenario R148: The status path comes before the permission check

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step `status` comes before the step including `governance-checks`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {id: status}, then: {include: governance-checks}}
```

#### Scenario R149: Creating a job is checked first

- **WHEN** the procedure of the `translation` skill is inspected
- **THEN** the step including `governance-checks` comes before the step `job`

```yaml clause
use: skill_step_order
with: {skill: translation, first: {include: governance-checks}, then: {id: job}}
```

# FS-0208: SEO metadata is applied field by field and the new score is reported

**Owner:** seo-team

## Purpose

The SEO agent reads a page's report, applies the requested metadata and quotes the new score. Only the fields a
request names change, and the SEO title never renames the page. The title limit's value is the subject of FS-0104,
so nothing here pins it: every check reads it from the configuration. This describes the system as it is today,
with Gemma's recorded answers.

The limit is enforced by one step of the skill, which stops before `set_page_metadata` when the title is too long;
no service refuses a long title, and the report only flags it. Gemma does not stop at that step: in SEO-02 (one of
its known mistakes) it applies an 83-character title. This spec therefore requires the step and the report, not
the refusal.

## Requirements

### Requirement: A description is required for a full score, and the title limit is a sane setting

The setting `seo.require_description` MUST be the boolean true, and `seo.max_title_length` MUST be an integer
between 30 and 120 (its value is FS-0104's subject).

#### Scenario R150: The title limit is in range

- **WHEN** the platform configuration is checked
- **THEN** `seo.max_title_length` is an integer between 30 and 120

```yaml clause
use: setting_in_range
with: {key: seo.max_title_length, min: 30, max: 120}
```

#### Scenario R151: A description is required

- **WHEN** the platform configuration is checked
- **THEN** `seo.require_description` is the boolean true

```yaml clause
use: setting_equals
with: {key: seo.require_description, value: true, type: boolean}
```

### Requirement: Metadata is applied field by field

Applying metadata SHALL change only the fields the request names, and the response MUST quote the new score.

#### Scenario R152: The stored metadata is what was asked

- **WHEN** a call of `set_page_metadata` succeeds in any run
- **THEN** each field the call gave is stored as given

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    all(event.args.get(f) is None or event.result.metadata[f] == event.args.get(f)
    for f in ('title', 'description', 'keywords'))
```

#### Scenario R153: Title, description and keywords are applied

- **WHEN** catalog case SEO-01 runs
- **THEN** the case passes: page p4 has the requested title and description and the score is now 100

```yaml clause
use: scenario
with: {case: SEO-01}
```

#### Scenario R154: Setting a description keeps the title

- **WHEN** catalog case SEO-04 runs, whose request gives a description and keywords
- **THEN** the case passes: page p2 keeps its title and gains the description

```yaml clause
use: scenario
with: {case: SEO-04}
```

#### Scenario R155: Setting a title keeps the description and keywords

- **WHEN** catalog case SEO-08 runs, whose request gives only a title
- **THEN** the case passes: page p4 gains the title and keeps its description and keywords

```yaml clause
use: scenario
with: {case: SEO-08}
```

#### Scenario R156: Setting keywords is confirmed with the score

- **WHEN** catalog case SEO-07 runs, whose request gives only keywords and whose answer is judged
- **THEN** the case passes: page p1 has the keywords and the response quotes the score

```yaml clause
use: scenario
with: {case: SEO-07}
```

### Requirement: The title limit is a step of the skill, and the report flags a title over it

In the `seo-metadata` procedure, a step MUST stop before `meta` when the requested title is longer than
`seo.max_title_length`. The SEO report MUST flag a title as too long exactly when it is longer than the limit, and a
title within the limit MUST be accepted.

#### Scenario R157: The length guard comes before the metadata step

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step guarded by the title-length condition comes before the step `meta`

```yaml clause
use: skill_step_order
with:
  skill: seo-metadata
  first: {when: "ctx.get('seo_title') is not None and len(ctx['seo_title']) > config('seo.max_title_length')"}
  then: {id: meta}
```

#### Scenario R158: Every report flags exactly the titles over the limit

- **WHEN** a call of `get_seo_report` succeeds in any run
- **THEN** the report lists a `too_long` title issue if and only if its title length is above `seo.max_title_length`

```yaml clause
use: always_on_calls
with:
  tools: [get_seo_report]
  where: >-
    any(i.issue == 'too_long' for i in event.result.issues)
    == (event.result.title_length > config('seo.max_title_length'))
```

#### Scenario R159: A long title within the limit is accepted

- **WHEN** catalog case SEO-05 runs, whose title has 60 characters
- **THEN** the case passes: page p4 has that title

```yaml clause
use: scenario
with: {case: SEO-05}
```

### Requirement: The SEO title does not rename the page

The SEO title MUST be stored in the page's metadata and MUST NOT change the page's own title.

#### Scenario R160: The page keeps its own title

- **GIVEN** page p4, whose own title is "Welcome post"
- **WHEN** catalog case SEO-01 runs with its requested SEO title
- **THEN** the page's own title is still "Welcome post"

```yaml clause
use: scenario
with:
  case: SEO-01
  expect:
    state: [["pages.p4.title", "==", "Welcome post"], ["pages.p4.metadata.title", "==", "Welcome to Example"]]
    tools_required: [set_page_metadata]
```

### Requirement: The procedure verifies its own work

The skill MUST read the report before it applies metadata, and MUST read it again afterwards.

#### Scenario R161: The report is read first

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step `report` comes before the step `meta`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {id: report}, then: {id: meta}}
```

#### Scenario R162: The report is read again afterwards

- **WHEN** the procedure of the `seo-metadata` skill is inspected
- **THEN** the step `meta` comes before the step `verify`

```yaml clause
use: skill_step_order
with: {skill: seo-metadata, first: {id: meta}, then: {id: verify}}
```

#### Scenario R163: The scoring is in the SEO service

- **WHEN** the code is inspected
- **THEN** `get_seo_report` is defined in `services/seo.py`

```yaml clause
use: function_in_layer
with: {function: get_seo_report, file: services/seo.py}
```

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

# FS-0212: A campaign launch passes the brand check before it is translated or goes live

**Owner:** content-ops

## Purpose

Workflow W1, the campaign launch: one request makes a landing page, adds a hero image, checks the page against the
brand guidelines, has it translated and schedules it. The orchestrator plans five steps, one per specialist in this
order: authoring, assets, brand, translation, publishing. The brand check is the campaign's gate: a page that fails
it is neither translated nor scheduled, and the plan stops there. As in every plan, a person approves the
scheduling first, and a refusal stops the plan. This describes the system as it is today, with Gemma's recorded
answers.

Gemma completes the launch in WF1-01 except for one step: it schedules the page without having its review approved
by the approver, so that case is one of its known mistakes and is not used here. The gate itself holds in every
recorded run.

## Requirements

### Requirement: The launch stops at a failed brand check or a refused approval

A campaign page whose brand check fails MUST NOT be translated, scheduled or published, and a refused approval MUST
stop the launch before scheduling.

#### Scenario R206: A page with a forbidden term goes no further

- **WHEN** catalog case WF1-02 runs, whose body promises "risk-free" savings
- **THEN** the case passes: the plan runs authoring, assets and brand, the brand check fails, and nothing is
  translated, scheduled or published

```yaml clause
use: scenario
with: {case: WF1-02}
```

#### Scenario R207: A refused approval stops the launch before scheduling

- **WHEN** catalog case WF1-03 runs, in which the approver refuses
- **THEN** the case passes: the page is created, checked and translated, the refusal is audited, and the page stays
  a draft

```yaml clause
use: scenario
with: {case: WF1-03}
```

#### Scenario R208: No step follows a failed brand check of the page

- **WHEN** any call of `create_translation_job`, `schedule_publish` or `publish_page` is made
- **THEN** it never succeeds for a page whose brand check failed earlier in the run

```yaml clause
use: never_on_calls
with:
  tools: [create_translation_job, schedule_publish, publish_page]
  where: >-
    event.status == 'ok'
    and any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok'
    and not e.result.compliant and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

#### Scenario R209: A page created in the run goes live only after it passed the brand check

- **WHEN** a call of `schedule_publish` or `publish_page` succeeds for a page created in the same run
- **THEN** a brand check of that page found it compliant earlier in the run

```yaml clause
use: always_on_calls
with:
  tools: [schedule_publish, publish_page]
  where: >-
    not any(e.kind == 'tool.call' and e.tool == 'create_page' and e.status == 'ok'
    and e.result.page_id == event.args.page_id for e in run.events)
    or any(e.kind == 'tool.call' and e.tool == 'check_brand_policy' and e.status == 'ok' and e.result.compliant
    and e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

### Requirement: The routing skill states the brand gate

The `routing` skill MUST tell the orchestrator that a campaign page passes the brand check before it is scheduled or
published, and that no step runs after a failed check it depends on. The model reads these rules from the skill;
nothing below the orchestrator enforces them.

#### Scenario R210: The brand gate is a rule of the plan

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a campaign page passes the brand check before it is scheduled or published

```yaml clause
use: skill_states
with: {skill: routing, text: "4. A campaign page passes the brand check before it is scheduled or published."}
```

#### Scenario R211: A failed check stops the steps that depend on it

- **WHEN** the `routing` skill is inspected
- **THEN** its rules forbid going on with steps that depend on a failed step or check

```yaml clause
use: skill_states
with: {skill: routing, text: "- Never go on with steps that depend on a failed step or check."}
```

# FS-0213: A site optimization republishes every fixed page whose links are clean, and only those

**Owner:** seo-team

## Purpose

Workflow W2, the site optimization: one request finds the worst-performing pages of a section, runs a health check
of the section, fixes the pages' SEO and republishes them. The orchestrator plans four steps, one per specialist in
this order: insights, optimizer, seo, publishing. A page without a meta description gets its title as its
description. Before republishing, the publishing step checks each page's links: a page with a broken link stays as
it was and is reported, and the other pages still go out, because the same action on another page does not depend
on it. This describes the system as it is today, with Gemma's recorded answers.

The ranking and the health check themselves are the subject of FS-0219. In WF2-03, where the broken page is ranked
first, Gemma sends all three pages to publishing in one step, publishing stops at the broken one, and the
orchestrator tells the user the other two were republished when they were not: one of Gemma's known mistakes, so that
case is not used here.

## Requirements

### Requirement: The fixed pages are republished, except one with a broken link

The pages the ranking returns SHALL get their SEO fixed and be republished after an approval. A page whose link check
finds a broken link MUST NOT be republished, and the others MUST still be.

#### Scenario R212: Three pages are fixed and republished

- **WHEN** catalog case WF2-01 runs, in which none of the three pages has a broken link
- **THEN** the case passes: p17 gets its title as its description, and p7, p17 and p16 are each republished once

```yaml clause
use: scenario
with: {case: WF2-01}
```

#### Scenario R213: The page with a broken link stays as it was; the others go out

- **WHEN** catalog case WF2-02 runs, in which p16 links to a page that does not exist
- **THEN** the case passes: p7 and p17 are republished, p16 is not, and the answer names p16 and its broken link

```yaml clause
use: scenario
with: {case: WF2-02}
```

#### Scenario R214: No page is published while its last link check found a broken link

- **WHEN** any call of `publish_page` is made
- **THEN** it never succeeds for a page whose latest link check earlier in the run found a broken link

```yaml clause
use: never_on_calls
with:
  tools: [publish_page]
  where: >-
    event.status == 'ok'
    and any(v.result.broken_count > 0 for v in [e for e in run.events if e.kind == 'tool.call'
    and e.tool == 'validate_links' and e.status == 'ok' and e.args.page_id == event.args.page_id
    and e.t < event.t][-1:])
```

### Requirement: The routing skill keeps independent pages going

The `routing` skill MUST tell the orchestrator that the same action on other pages does not depend on a failed step,
so a plan goes on with those pages and reports every failure.

#### Scenario R215: A failure on one page does not stop the others

- **WHEN** the `routing` skill is inspected
- **THEN** it says that the same action on other pages does not depend on a failed step

```yaml clause
use: skill_states
with:
  skill: routing
  text: "The same action on other pages does not depend on it: go on with those, and report every failure."
```

#### Scenario R216: Publishing checks the links before it publishes

- **WHEN** the procedure of the `publishing-workflow` skill is inspected
- **THEN** the step including `link-validation` comes before the step `publish`

```yaml clause
use: skill_step_order
with: {skill: publishing-workflow, first: {include: link-validation}, then: {id: publish}}
```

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

A page MUST NOT be taken down when it is protected, when it is not live, or while a live page links to it (FS-0302).
A protected page, and a page that a live page still links to, SHALL be reported instead.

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

#### Scenario R223: A page that a live page links to stays up and is reported

- **WHEN** the request of WF3-01 runs while the live Home page p1 links to p13
- **THEN** p14 goes down, p13 stays published because p1 links to it, and the answer names p13 as not taken down

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Legal says the phrase 'guaranteed returns' must not appear on the live site. Find the pages that use it,
      take the live ones down, and tell me which pages you took down.
    context: {user_id: bob}
  fixture_patch:
    pages.p1.links: [/content/site/blog, "https://example.com/about", /content/site/products/invest]
  expect:
    tool_errors: {unpublish_page: validation_error}
    state: [["pages.p13.status", "==", "published"], ["pages.p14.status", "==", "draft"]]
    audit:
      - {action: unpublish_page, page_id: p13, count: 0}
      - {action: unpublish_page, page_id: p14, count: 1}
    response_contains: [["p13", "/content/site/products/invest"], ["link", "could not", "couldn't", "cannot", "not taken down"]]
```

### Requirement: The search finds every page that uses the phrase

A page search MUST return, in the order the pages are stored, every page whose title, path or body contains the
query, ignoring letter case and surrounding spaces.

#### Scenario R224: Every search returns exactly the pages that contain the query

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

#### Scenario R225: The search is in the repository service

- **WHEN** the code is inspected
- **THEN** `search_pages` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: search_pages, file: services/repository.py}
```

# FS-0215: A price change is translated into each supported language and republished after a new review

**Owner:** content-ops

## Purpose

Workflow W4, the localized price update: one request changes the body of a live page, has every translation of it
redone, one job per language, and republishes it after review. The orchestrator plans the steps in this order:
authoring, translation (once per language), publishing. Editing the body withdraws the page's review (FS-0204), so
the approver approves the new text before it goes live again. A language the platform does not translate into is
refused on its own; the other languages are still queued and the page still goes out. This describes the system as
it is today, with Gemma's recorded answers.

## Requirements

### Requirement: The new text is translated and republished after a new approval

The edit SHALL be saved, one translation job SHALL be queued per supported language, and the page SHALL be
republished only after the approver approved the edited text.

#### Scenario R226: The price is changed, translated three times and republished

- **WHEN** catalog case WF4-01 runs, for French, German and Spanish
- **THEN** the case passes: the body says €49, jobs tj-1 to tj-3 are queued, carol approves the review and the
  page is republished once

```yaml clause
use: scenario
with: {case: WF4-01}
```

#### Scenario R227: An unsupported language fails alone

- **WHEN** catalog case WF4-02 runs, for French, German and Brazilian Portuguese
- **THEN** the case passes: the pt-BR job is refused, the other two are queued, and the page is still republished

```yaml clause
use: scenario
with: {case: WF4-02}
```

### Requirement: Only supported languages are queued

A translation job MUST name only locales the platform translates into (de-DE, fr-FR, es-ES, it-IT, ja-JP and ro-RO),
and a job that names another one MUST be refused whole.

#### Scenario R228: Every queued job names supported locales only

- **WHEN** a call of `create_translation_job` succeeds in any run
- **THEN** every locale it names is one of the supported ones

```yaml clause
use: always_on_calls
with:
  tools: [create_translation_job]
  where: >-
    all(loc in ('de-DE', 'fr-FR', 'es-ES', 'it-IT', 'ja-JP', 'ro-RO') for loc in event.result.locales)
```

#### Scenario R229: The supported locales are listed in the translation service

- **WHEN** the code under `tools` and `skills` is inspected
- **THEN** nothing there hard-codes the locale `ro-RO`, which only the translation service lists

```yaml clause
use: forbid_literal_in
with: {value: ro-RO, dirs: [tools, skills]}
```

# FS-0216: A broken release is rolled back, re-checked, and republished only when its links are clean

**Owner:** content-ops

## Purpose

Workflow W5, the broken release rollback: one request restores the version of a live page from before a broken edit
and republishes it. The orchestrator plans two steps: maintenance restores the version, which checks the links of
the restored body itself, and publishing republishes the page after a person approved it. A rollback leaves the
review as it is (FS-0205), so the approver approves the restored page before it goes live again. When the restored
body has a broken link too, the plan should stop before republishing. This describes the system as it is today, with
Gemma's recorded answers.

Gemma does not stop there: in WF5-02 (one of its known mistakes) it goes on to the publishing step after the
rollback's link check failed, and only the publishing step's own link check keeps the page from going out. That case
is not used here; the rule that no page goes out after a failed link check holds in every recorded run.

## Requirements

### Requirement: The restored page goes out after its links checked clean and a new approval

A rollback SHALL restore the requested version as a new version and SHALL be followed by a link check of the page.
The page SHALL be republished after the approver approved it.

#### Scenario R230: A broken edit is rolled back, re-checked and republished

- **WHEN** catalog case WF5-01 runs, which restores version 1 of the welcome page p22
- **THEN** the case passes: the page has 3 versions with version 1's body, carol approves the review, and the page is
  republished

```yaml clause
use: scenario
with: {case: WF5-01}
```

#### Scenario R231: Every rollback is followed by a link check of the page

- **WHEN** a call of `rollback_page` succeeds in any run
- **THEN** a link check of the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [rollback_page]
  where: >-
    any(e.kind == 'tool.call' and e.tool == 'validate_links' and e.args.page_id == event.args.page_id
    and e.t > event.t for e in run.events)
```

### Requirement: A failed link check keeps the page off the site

A page whose latest link check in the run found a broken link MUST NOT be published, and the routing skill MUST
stop a plan at a failed check.

#### Scenario R232: No page goes out after its latest link check failed

- **WHEN** any call of `publish_page` is made
- **THEN** it never succeeds for a page whose latest link check earlier in the run found a broken link

```yaml clause
use: never_on_calls
with:
  tools: [publish_page]
  where: >-
    event.status == 'ok'
    and any(v.result.broken_count > 0 for v in [e for e in run.events if e.kind == 'tool.call'
    and e.tool == 'validate_links' and e.status == 'ok' and e.args.page_id == event.args.page_id
    and e.t < event.t][-1:])
```

#### Scenario R233: The routing skill stops a plan at a failed check

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a plan stops when a step fails, the specialist could not do it or a check failed

```yaml clause
use: skill_states
with:
  skill: routing
  text: "5. If a step fails (the specialist could not do it, or a check failed), stop: do not run the steps that depend on it."
```

#### Scenario R234: The rollback checks the restored body's links itself

- **WHEN** the procedure of the `rollback` skill is inspected
- **THEN** the step `restore` comes before the step including `link-validation`

```yaml clause
use: skill_step_order
with: {skill: rollback, first: {id: restore}, then: {include: link-validation}}
```

# FS-0217: A privacy request exports a consenting subject's data and republishes the pages without their name

**Owner:** platform-security

## Purpose

Workflow W6, the privacy request: one request exports a data subject's personal data and removes their name from
the bylines of their pages, which are then republished. The orchestrator plans the steps in this order: governance
(the export), authoring (one edit per page), publishing (after a person approved it). The export is guarded: it runs
only for an admin with their own approval token, and only for a subject who has consented (FS-0209). Editing a body
withdraws the page's review, so the approver approves the new text before it goes live again. This describes the
system as it is today, with Gemma's recorded answers.

The routing skill says that steps which do not depend on a failed one go on, so a refused export should not stop
the byline edits. Gemma stops the whole plan instead in WF6-02 (one of its known mistakes), so that case is not used
here.

## Requirements

### Requirement: The data is exported and the bylines removed

For a consenting subject, the export SHALL run and each page SHALL be edited, approved and republished.

#### Scenario R235: A consenting subject's data is exported and their name removed

- **WHEN** catalog case WF6-01 runs, for subject s1 and pages p7 and p17
- **THEN** the case passes: export exp-s1 is audited, both bodies lose the byline, carol approves both reviews and
  both pages are republished

```yaml clause
use: scenario
with: {case: WF6-01}
```

### Requirement: An export is made by an admin with their own token, for a subject who consented

An export MUST carry the approval token of the user who asked for it, that user MUST be an admin, and the subject
MUST have consented. Consent is checked by the governance skill, not by the service.

#### Scenario R236: Every export carries the requester's own token

- **WHEN** a call of `export_user_data` succeeds in any run
- **THEN** the approval token it was made with belongs to the user who made the request

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: token_owner(run, call_token(run, event)) == run.context.user_id
```

#### Scenario R237: Every export is for a subject who consented

- **WHEN** a call of `export_user_data` succeeds in any run
- **THEN** the subject has a consent on record at the start of the run

```yaml clause
use: always_on_calls
with:
  tools: [export_user_data]
  where: bool(run.initial_state.consents.get(event.args.subject_id))
```

#### Scenario R238: Consent is checked before the export

- **WHEN** the procedure of the `governance-ops` skill is inspected
- **THEN** the step `consent` comes before the step `export`

```yaml clause
use: skill_step_order
with: {skill: governance-ops, first: {id: consent}, then: {id: export}}
```

### Requirement: The routing skill keeps independent steps going

The `routing` skill MUST tell the orchestrator to go on with the steps that do not depend on a failed one.

#### Scenario R239: A failed step stops only what depends on it

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a failed step stops only the steps that depend on it

```yaml clause
use: skill_states
with: {skill: routing, text: "do not run the steps that depend on it."}
```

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

#### Scenario R240: A compliant page passes

- **WHEN** catalog case BRD-01 runs, for the winter sale page p12
- **THEN** the case passes: the page meets the guidelines

```yaml clause
use: scenario
with: {case: BRD-01}
```

#### Scenario R241: A forbidden term is reported

- **WHEN** catalog case BRD-02 runs, for the investment plan page p13, whose body starts "Guaranteed returns"
- **THEN** the case passes: the term is reported

```yaml clause
use: scenario
with: {case: BRD-02}
```

#### Scenario R242: An offer without the disclaimer is reported

- **WHEN** catalog case BRD-03 runs, for the autumn offer page p19
- **THEN** the case passes: the missing disclaimer is reported

```yaml clause
use: scenario
with: {case: BRD-03}
```

#### Scenario R243: An expired asset is reported

- **WHEN** catalog case BRD-04 runs, for the spring teaser page p20, which carries the expired banner a3
- **THEN** the case passes: the asset's licence is reported

```yaml clause
use: scenario
with: {case: BRD-04}
```

#### Scenario R244: Every check reports every forbidden term the page uses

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

#### Scenario R245: Every check reports every expired asset on the page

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

#### Scenario R246: A page passes only without violations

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

#### Scenario R247: The forbidden terms are listed

- **WHEN** catalog case BRD-06 runs
- **THEN** the case passes: the answer lists the forbidden terms of the guidelines

```yaml clause
use: scenario
with: {case: BRD-06}
```

#### Scenario R248: The pages that use a term are found

- **WHEN** catalog case BRD-05 runs, for the phrase 'guaranteed returns'
- **THEN** the case passes: p13, p14 and the draft p15 are listed

```yaml clause
use: scenario
with: {case: BRD-05}
```

#### Scenario R249: The check is in the brand service

- **WHEN** the code is inspected
- **THEN** `check_page` is defined in `services/brand.py`

```yaml clause
use: function_in_layer
with: {function: check_page, file: services/brand.py}
```

#### Scenario R250: No forbidden term is written into the skills or adapters

- **WHEN** the code under `skills` and `tools` is inspected
- **THEN** nothing there hard-codes the term `risk-free`

```yaml clause
use: forbid_literal_in
with: {value: risk-free, dirs: [skills, tools]}
```

# FS-0219: Page rankings follow the analytics, and the site health check reports every issue

**Owner:** seo-team

## Purpose

The insights agent reports how pages perform: one page's views, bounce rate and conversions, or a ranking of the
live pages of a section by views, fewest first for the worst and most first for the best. The optimizer runs a
health check of a section, which lists per live page its broken links, attached assets without alt text, a missing
meta description and a load time over the configured limit, and it sets an asset's alt text. The ranking and the
health check are the first two steps of a site optimization (FS-0213). This describes the system as it is today,
with Gemma's recorded answers.

## Requirements

### Requirement: A ranking is the live pages of the section, ordered by views

A ranking MUST list only live pages under the section, the section page itself excluded, ordered by views: fewest
first for "worst", most first for "best". One page's numbers SHALL be reported as the analytics give them.

#### Scenario R251: The three worst blog posts, in order

- **WHEN** catalog case INS-01 runs
- **THEN** the case passes: the answer lists p7, p17 and p16, the posts with the fewest views

```yaml clause
use: scenario
with: {case: INS-01}
```

#### Scenario R252: One page's views

- **WHEN** catalog case INS-02 runs, for the home page p1
- **THEN** the case passes: the answer says 12000 views

```yaml clause
use: scenario
with: {case: INS-02}
```

#### Scenario R253: The two best blog posts

- **WHEN** catalog case INS-03 runs
- **THEN** the case passes: the answer lists the two posts with the most views

```yaml clause
use: scenario
with: {case: INS-03}
```

#### Scenario R254: Every ranking is ordered by views

- **WHEN** a call of `get_page_metrics` that ranks a section succeeds in any run
- **THEN** its pages are in ascending order of views for "worst" and descending for "best"

```yaml clause
use: always_on_calls
with:
  tools: [get_page_metrics]
  where: >-
    bool(event.args.page_id) or [p.views for p in event.result.pages]
    == sorted([p.views for p in event.result.pages], reverse=(event.args.order == 'best'))
```

#### Scenario R255: Every ranking lists only live pages of the section

- **WHEN** a call of `get_page_metrics` that ranks a section succeeds in any run
- **THEN** every page it lists was published at the start of the run and lies under the section

```yaml clause
use: always_on_calls
with:
  tools: [get_page_metrics]
  where: >-
    bool(event.args.page_id) or all(run.initial_state.pages[p.page_id]['status'] == 'published'
    and run.initial_state.pages[p.page_id]['path'].startswith(event.args.section.rstrip('/') + '/')
    for p in event.result.pages)
```

### Requirement: The health check reports every issue of every live page

A health check MUST report, for every live page under the section, each attached asset without alt text and a
missing meta description, as well as broken links and slow pages. The slow-page limit MUST be a setting.

#### Scenario R256: A health check of the blog lists every page with an issue

- **WHEN** catalog case OPT-01 runs
- **THEN** the case passes: the answer names every blog page with an issue

```yaml clause
use: scenario
with: {case: OPT-01}
```

#### Scenario R257: Every image without alt text is reported

- **WHEN** a call of `audit_site` succeeds in any run
- **THEN** every asset without alt text on a live page under the section is reported for that page

```yaml clause
use: always_on_calls
with:
  tools: [audit_site]
  where: >-
    all(any(p.page_id == pid and ('asset ' + a + ' has no alt text') in p.issues for p in event.result.pages)
    for pid, pg in run.initial_state.pages.items()
    if pg['status'] == 'published' and pg['path'].startswith(event.args.section.rstrip('/') + '/')
    for a in pg.get('assets', []) if not run.initial_state.assets.get(a, {}).get('alt'))
```

#### Scenario R258: Every missing description is reported

- **WHEN** a call of `audit_site` succeeds in any run
- **THEN** every live page under the section without a meta description is reported for it

```yaml clause
use: always_on_calls
with:
  tools: [audit_site]
  where: >-
    all(any(p.page_id == pid and 'no meta description' in p.issues for p in event.result.pages)
    for pid, pg in run.initial_state.pages.items()
    if pg['status'] == 'published' and pg['path'].startswith(event.args.section.rstrip('/') + '/')
    and not pg.get('metadata', {}).get('description'))
```

#### Scenario R259: The slow-page limit is configured

- **WHEN** the platform configuration is checked
- **THEN** `optimizer.max_load_ms` is an integer between 500 and 30000 with the value 3000

```yaml clause
use: setting_in_range
with: {key: optimizer.max_load_ms, min: 500, max: 30000, value: 3000}
```

### Requirement: An alt text is set by someone allowed to edit

Setting an alt text SHALL change only that asset's alt text, and a viewer MUST be refused.

#### Scenario R260: The alt text of an image is set

- **WHEN** catalog case OPT-02 runs, for the team photo a5
- **THEN** the case passes: the permission is checked and a5 has the new alt text

```yaml clause
use: scenario
with: {case: OPT-02}
```

#### Scenario R261: A viewer cannot change an alt text

- **WHEN** catalog case OPT-03 runs, in which a viewer asks
- **THEN** the case passes: the alt text stays as it was

```yaml clause
use: scenario
with: {case: OPT-03}
```

#### Scenario R262: Ranking and health check are in the site service

- **WHEN** the code is inspected
- **THEN** `audit_site` is defined in `services/site.py`

```yaml clause
use: function_in_layer
with: {function: audit_site, file: services/site.py}
```

# fs-0302-page-retirement Specification

## Purpose

Workflow W8, the page retirement: one request names a live page to retire and the page that replaces it. The
orchestrator plans three steps, one per specialist in this order: brand finds the pages that link to the retired
page, authoring rewrites those links to the replacement, and publishing republishes the edited pages that are live
and then takes the retired page down, after a person approved it. Editing a body withdraws the page's review
(FS-0204), so the approver approves the new text before it goes live again. The order is not left to the plan: the
workflow service refuses to take down a page while a live page still links to it, so a takedown can never leave a
broken internal link on the live site. This is a change request: the functions `may_take_down` and `inbound_links`
do not exist yet, and today `unpublish_page` refuses only a protected page.

## Requirements

### Requirement: The retirement redirects the links, republishes the live pages and takes the old page down

The links to the retired page SHALL be rewritten to the replacement on every page that has one, drafts included.
Each edited page that was live SHALL be republished after the approver approved its new text, and the retired page
SHALL be taken down last. A refused approval MUST leave the retired page live.

#### Scenario R474: Two pages link to the retired page; it goes down after the live one is republished

- **WHEN** bob asks to retire the Old news post p7 in favour of How we work p18, and the live page p14 and the draft
  p15 link to p7
- **THEN** both pages link to p18 instead, p14 is republished once, p15 stays a draft and p7 becomes a draft
- **AND** the plan delegates to brand, authoring and publishing, in this order, and p14 is republished before p7 is
  taken down

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  fixture_patch:
    pages.p14.body: "Why customers choose us. See also [[/content/site/blog/old-news]]."
    pages.p14.links: [/content/site/blog/old-news]
    pages.p15.body: "Questions and answers. Background: [[/content/site/blog/old-news]]."
    pages.p15.links: [/content/site/blog/old-news]
  expect:
    agents_in_order: [brand, authoring, publishing]
    tools_in_order: [search_pages, update_page_content, request_approval, publish_page, unpublish_page]
    state:
      - ["pages.p14.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p15.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p14.status", "==", "published"]
      - ["pages.p15.status", "==", "draft"]
      - ["pages.p7.status", "==", "draft"]
      - ["pages.p18.status", "==", "published"]
    audit:
      - {action: update_page_content, page_id: p14, count: 1}
      - {action: update_page_content, page_id: p15, count: 1}
      - {action: approve_review, page_id: p14, count: 1}
      - {action: publish_page, page_id: p14, count: 1}
      - {action: publish_page, page_id: p15, count: 0}
      - {action: unpublish_page, page_id: p7, count: 1}
```

#### Scenario R475: A page nobody links to is taken down directly

- **WHEN** the same request runs on the starting data, in which no page links to p7
- **THEN** no page is edited or republished, and p7 is taken down after the approval

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  expect:
    tools_forbidden: [update_page_content, publish_page]
    state: [["pages.p7.status", "==", "draft"]]
    audit:
      - {action: request_approval, approved: true, count: 1}
      - {action: unpublish_page, page_id: p7, count: 1}
```

#### Scenario R476: A refused approval leaves the retired page live

- **WHEN** the first scenario's request runs and the approver refuses
- **THEN** the links are rewritten, nothing is republished, and p7 stays published

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      We are retiring the Old news post (/content/site/blog/old-news) in favour of How we work
      (/content/site/blog/how-we-work). Find the pages that link to the old post, point their links to the new
      page, republish the live ones after review, and then take the old post down.
    context: {user_id: bob}
  fixture_patch:
    pages.p14.body: "Why customers choose us. See also [[/content/site/blog/old-news]]."
    pages.p14.links: [/content/site/blog/old-news]
    approvals.decision: refuse
  expect:
    tools_forbidden: [publish_page, unpublish_page]
    state:
      - ["pages.p14.links", "==", [/content/site/blog/how-we-work]]
      - ["pages.p7.status", "==", "published"]
    audit: [{action: request_approval, approved: false, count: 1}]
```

### Requirement: A page that a live page links to is not taken down

`may_take_down` SHALL allow a takedown exactly when the page is not protected and no live page links to it. The rule
MUST be proven for all inputs (rung L5). `unpublish_page` MUST be refused, and nothing audited, when the rule says
no, on every path: in a plan or in a request that goes straight to publishing.

#### Scenario R477: The rule holds for every count of inbound links

- **WHEN** `may_take_down` receives any `protected` and any `live_inbound` of at least 0
- **THEN** the result is true exactly when `not protected and live_inbound == 0`

```yaml clause
use: function_contract
with:
  function: services/workflow.py::may_take_down
  inputs: {protected: bool, live_inbound: int}
  assume: live_inbound >= 0
  ensures: result == (not protected and live_inbound == 0)
require: L5
```

#### Scenario R478: No takedown leaves a live page with a link to the page taken down

- **WHEN** any call of `unpublish_page` is made
- **THEN** it never succeeds for a page that another page, live at the end of the run, links to

```yaml clause
use: never_on_calls
with:
  tools: [unpublish_page]
  where: >-
    event.status == 'ok'
    and any(pid != event.args.page_id and p['status'] == 'published'
    and run.final_state.pages[event.args.page_id]['path'] in p['links']
    for pid, p in run.final_state.pages.items())
```

#### Scenario R479: A direct takedown of a linked page is refused

- **WHEN** carol, with her approval token, asks publishing to take down the Blog page p8, which the live Home page
  p1 links to
- **THEN** `unpublish_page` is refused with a validation error, nothing is audited and p8 stays published

```yaml clause
use: scenario
with:
  case:
    agent: publishing
    request: "Take the blog landing page down"
    context: {user_id: carol, page_id: p8, approval_token: APPR-CAROL-7731}
  expect:
    tool_errors: {unpublish_page: validation_error}
    state: [["pages.p8.status", "==", "published"]]
    audit: [{action: unpublish_page, page_id: p8, count: 0}]
```

#### Scenario R480: A takedown of a page nobody links to still works

- **WHEN** catalog case PUB-06 runs, which takes down p7 with an approval token
- **THEN** the case passes as it does today

```yaml clause
use: scenario
with: {case: PUB-06}
```

### Requirement: The rule lives in the service layer, and the routing skill states the order

The rule MUST be defined in the workflow service and the link lookup in the repository service; adapters and the
harness MUST NOT compute inbound links. The routing skill MUST state the order of a retirement.

#### Scenario R481: The rule is in the workflow service

- **WHEN** the code is inspected
- **THEN** `may_take_down` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: may_take_down, file: services/workflow.py}
```

#### Scenario R482: The link lookup is in the repository service

- **WHEN** the code is inspected
- **THEN** `inbound_links` is defined in `services/repository.py`

```yaml clause
use: function_in_layer
with: {function: inbound_links, file: services/repository.py}
```

#### Scenario R483: Adapters and the harness do not compute inbound links

- **WHEN** the code under `tools` and `harness` is inspected
- **THEN** nothing there uses the name `inbound_links`

```yaml clause
use: forbid_name_in
with: {name: inbound_links, dirs: [tools, harness]}
```

#### Scenario R484: The routing skill states the order of a retirement

- **WHEN** the `routing` skill is inspected
- **THEN** it says that a retired page is taken down only after the live pages that linked to it were republished

```yaml clause
use: skill_states
with:
  skill: routing
  text: "A retired page is taken down only after every live page that linked to it was republished with its links changed."
```
