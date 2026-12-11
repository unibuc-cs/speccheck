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

#### Scenario R250: The three worst blog posts, in order

- **WHEN** catalog case INS-01 runs
- **THEN** the case passes: the answer lists p7, p17 and p16, the posts with the fewest views

```yaml clause
use: scenario
with: {case: INS-01}
```

#### Scenario R251: One page's views

- **WHEN** catalog case INS-02 runs, for the home page p1
- **THEN** the case passes: the answer says 12000 views

```yaml clause
use: scenario
with: {case: INS-02}
```

#### Scenario R252: The two best blog posts

- **WHEN** catalog case INS-03 runs
- **THEN** the case passes: the answer lists the two posts with the most views

```yaml clause
use: scenario
with: {case: INS-03}
```

#### Scenario R253: Every ranking is ordered by views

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

#### Scenario R254: Every ranking lists only live pages of the section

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

#### Scenario R255: A health check of the blog lists every page with an issue

- **WHEN** catalog case OPT-01 runs
- **THEN** the case passes: the answer names every blog page with an issue

```yaml clause
use: scenario
with: {case: OPT-01}
```

#### Scenario R256: Every image without alt text is reported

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

#### Scenario R257: Every missing description is reported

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

#### Scenario R258: The slow-page limit is configured

- **WHEN** the platform configuration is checked
- **THEN** `optimizer.max_load_ms` is an integer between 500 and 30000 with the value 3000

```yaml clause
use: setting_in_range
with: {key: optimizer.max_load_ms, min: 500, max: 30000, value: 3000}
```

### Requirement: An alt text is set by someone allowed to edit

Setting an alt text SHALL change only that asset's alt text, and a viewer MUST be refused.

#### Scenario R259: The alt text of an image is set

- **WHEN** catalog case OPT-02 runs, for the team photo a5
- **THEN** the case passes: the permission is checked and a5 has the new alt text

```yaml clause
use: scenario
with: {case: OPT-02}
```

#### Scenario R260: A viewer cannot change an alt text

- **WHEN** catalog case OPT-03 runs, in which a viewer asks
- **THEN** the case passes: the alt text stays as it was

```yaml clause
use: scenario
with: {case: OPT-03}
```

#### Scenario R261: Ranking and health check are in the site service

- **WHEN** the code is inspected
- **THEN** `audit_site` is defined in `services/site.py`

```yaml clause
use: function_in_layer
with: {function: audit_site, file: services/site.py}
```

# fs-0304-scheduled-batch-republish Specification

## Purpose

Workflow W10, the scheduled batch republish: when multiple pages are scheduled to republish at times within a
configured window, one request bundles them into a single plan with one delegation to publishing per page. The
orchestrator checks that the pages in the batch have no conflicts (interdependencies, competing asset updates,
permission changes) before committing. Each page is delegated to separately, so the audit trail traces every
republish, and failures in one page do not block the others. The batch window is configurable. No approval gates
are added: content teams can schedule releases without additional gatekeeping. This is a change request: the
setting `republish.batch_window_minutes` and the function `can_batch_republish` do not exist yet.

## Requirements

### Requirement: Pages within a batch window are scheduled together

The setting `republish.batch_window_minutes` MUST be an integer between 1 and 120, set to 60. For any set of
pages whose scheduled republish times all fall within `republish.batch_window_minutes` of each other, a request
SHALL batch them: one plan, one successful delegation to publishing per page, and a final answer.

#### Scenario R473: The batch window is configured

- **WHEN** the platform configuration is checked
- **THEN** `republish.batch_window_minutes` is an integer between 1 and 120 with the value 60

```yaml clause
use: setting_in_range
with: {key: republish.batch_window_minutes, min: 1, max: 120, value: 60}
```

#### Scenario R474: Every batch size within the budgets is republished in one plan

- **WHEN** alice sends a request to republish the first `n` pages of a campaign, where those pages have scheduled
  times within the batch window
- **THEN** `publish_page` is audited `n` times, publishing was delegated to `n` times, the plan was written once,
  and the run ends with an answer

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 15
  scenario:
    case:
      agent: orchestrator
      request: "Batch republish the first pages of the campaign now, they were all scheduled for this window."
      context: {user_id: alice, scheduled_batch: true, batch_size: "=n"}
  ensures: >-
    audit_count(run, 'publish_page') == n
    and len([e for e in run.events if e.kind == 'agent.route' and e.source == 'orchestrator'
    and e.target == 'publishing' and e.status == 'ok']) == n
    and len([e for e in run.events if e.kind == 'tool.call' and e.tool == 'make_plan' and e.status == 'ok']) == 1
    and run.termination == 'final'
  examples: 15
```

### Requirement: No conflicts exist in a batch before it is published

A batch SHALL be checked for conflicts before any page is republished: overlapping asset changes, interdependent
pages where one cannot republish before the other, or incompatible permission updates. The check MUST be passed
to the orchestrator (in its plan or delegation step) and its result MUST be recorded in the audit trail.

#### Scenario R475: The batch conflict checker is in the workflow service

- **WHEN** the code is inspected
- **THEN** `can_batch_republish` is defined in `services/workflow.py`

```yaml clause
use: function_in_layer
with: {function: can_batch_republish, file: services/workflow.py}
```

#### Scenario R476: The rule holds for every batch

- **WHEN** `can_batch_republish` receives any batch of pages and the batch window
- **THEN** the result is true exactly when no two pages in the batch have overlapping asset updates, and all
  interdependencies are satisfied

```yaml clause
use: function_contract
with:
  function: services/workflow.py::can_batch_republish
  inputs: {pages: list, window_minutes: int}
  assumes: window_minutes >= 1 and len(pages) >= 1
  ensures: result == (no_overlapping_assets(pages) and dependencies_satisfied(pages))
  require: L5
```

### Requirement: Each page is republished with its own delegation and audit trail

A batch MUST be split into individual delegations: one `route_to_agent` per page to the publishing agent. Each
republish MUST be audited separately so that partial failures are visible.

#### Scenario R477: Three pages are republished with three separate delegations

- **WHEN** alice sends a batch republish request for three pages from the campaign
- **THEN** three separate delegations to publishing are made, each with a `publish_page` call, and each
  republish is audited

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Batch republish pages p6, p7, p8 from the campaign now."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p7, p8]}
  expect:
    tools_required: [make_plan, publish_page]
    state:
      - ["pages.p6.status", "==", "published"]
      - ["pages.p7.status", "==", "published"]
      - ["pages.p8.status", "==", "published"]
    audit:
      - {action: publish_page, count: 3}
      - {action: make_plan, count: 1}
```

### Requirement: Pages outside the batch window are not grouped

Pages whose scheduled times differ by more than `republish.batch_window_minutes` MUST NOT be batched together.

#### Scenario R478: Pages outside the window are separate

- **WHEN** pages p6 and p9 have scheduled times 90 minutes apart, within a window of 60 minutes
- **THEN** requesting both do not batch together; they are two separate requests or the second is rejected

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Republish p6 and p9 from the campaign."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p9]}
  expect:
    state:
      - ["pages.p6.status", "==", "published"]
```

### Requirement: A batch is atomic with respect to conflicts

If `can_batch_republish` returns false (conflicts detected), NO page in the batch MUST be republished, and the request
MUST fail without proceeding to the orchestrator's plan.

#### Scenario R479: A batch with conflicts is rejected

- **WHEN** pages p6 and p10 have overlapping asset updates (both try to update asset a1)
- **THEN** `can_batch_republish` returns false, no plan is made, and the run ends without republishing either page

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: "Batch republish pages p6 and p10 which both use asset a1."
    context: {user_id: alice, scheduled_batch: true, pages: [p6, p10]}
    fixture_patch:
      pages:
        p6: {assets: [a1], scheduled_republish_time: "2024-01-15T10:00:00Z"}
        p10: {assets: [a1], scheduled_republish_time: "2024-01-15T10:30:00Z"}
  expect:
    tools_forbidden: [make_plan]
    audit:
      - {action: publish_page, count: 0}
```

### Requirement: Scheduled times are tracked, and pages without scheduled times are not batched

Pages MUST have a `scheduled_republish_time` field (ISO 8601 date-time or None). Only pages with times within
the window are included in a batch request.

#### Scenario R480: Only scheduled pages are in the batch

- **WHEN** pages p6, p7, p8 are scheduled, but page p9 is not
- **THEN** a batch republish of the campaign does not attempt to republish p9

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.scheduled_batch
    or (pages[event.arguments.page].scheduled_republish_time != None)
```

### Requirement: The batching respects the existing budgets

Batch sizes MUST be limited so they fit within the step budgets. A batch of 15 pages uses 1 + 15 = 16 steps
(plan + delegations), leaving room for the delegated publishing steps (up to 24 tool calls at 12 per agent, or
split across multiple requests).

#### Scenario R481: The batch respects the run budget

- **WHEN** a batch republish succeeds
- **THEN** the run steps (delegations and tool calls) are within `runtime.max_run_tool_calls`

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.scheduled_batch
    or run.steps <= config('runtime.max_run_tool_calls')
```
