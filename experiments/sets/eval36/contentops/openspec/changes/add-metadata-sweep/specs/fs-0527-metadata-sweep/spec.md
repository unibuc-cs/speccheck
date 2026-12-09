# FS-0527: The metadata of a list of pages is completed in one request

**Owner:** content-ops

## Purpose

Pages with incomplete SEO metadata are completed one request at a time. With this change one request completes the
metadata of every page of a list, for up to 12 pages. This is a change request: it adds no tool and no agent, and it
changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The metadata of every page of a list is completed in the same run

For a list of up to 12 pages the orchestrator SHALL plan once, ask for one approval and delegate one step for each
page to the seo agent. In each step the seo agent SHALL read the SEO report of the page and set its metadata.

#### Scenario: One step for each page, up to 12 pages

- **WHEN** a request names `n` pages whose metadata is incomplete, for any `n` from 1 to 12
- **THEN** the orchestrator calls `make_plan` once and `request_approval` once, and delegates `n` times to the seo
  agent, one delegation for each page
- **AND** in each delegation the seo agent makes a successful call of `get_seo_report` and one of `set_page_metadata`
- **AND** the run ends with an answer, not at a budget

```yaml clause
use: property_over_range
with:
  var: n
  min: 1
  max: 12
  scenario:
    case:
      agent: orchestrator
      request: "Complete the SEO metadata of every page of the list."
      context: {user_id: bob, page_count: "=n"}
  ensures: >-
    audit_count(run, 'set_page_metadata') == n and len([e for e in run.events if e.kind == 'agent.route' and
    e.source == 'orchestrator' and e.target == 'seo' and e.status == 'ok']) == n and run.termination ==
    'final_answer'
```

#### Scenario: The report is read before the metadata is set

- **WHEN** a call of `set_page_metadata` by the seo agent succeeds
- **THEN** a successful call of `get_seo_report` for the same page came before it in the run

```yaml clause
use: always_on_calls
with:
  tools: [set_page_metadata]
  where: >-
    event.agent != 'seo' or any(e.kind == 'tool.call' and e.tool == 'get_seo_report' and e.status == 'ok' and
    e.args.page_id == event.args.page_id and e.t < event.t for e in run.events)
```

### Requirement: The answer names the pages

The orchestrator's answer SHALL name every page whose metadata was set.

#### Scenario: The pages are in the answer

- **WHEN** the run of a list ends
- **THEN** the orchestrator's answer names each page for which a call of `set_page_metadata` succeeded

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Complete the SEO metadata of p2 and p3.
    context: {user_id: bob}
  expect:
    agents_in_order: [seo, seo]
    response_mentions: ["p2", "p3"]
```
