# FS-0701: The section of a slow page is audited at once

**Owner:** content-ops

## Purpose

A page that loads slowly shows up in the metrics, and nothing happens until somebody asks the optimizer for an audit.
When the metrics of a page show a load time above the limit, the insights agent now audits the section of the page in
the same turn.

## ADDED Requirements

### Requirement: The section of a slow page is audited at once

When the insights agent reads metrics that show a load time above `optimizer.max_load_ms`, it SHALL audit the section
of that page in the same turn.

#### Scenario: The insights agent audits the section

- **WHEN** a call of `get_page_metrics` by the insights agent reports a load time above 3000 ms for a page
- **THEN** a successful call of `audit_site` by the insights agent follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_page_metrics]
  where: >-
    event.agent != 'insights' or event.result.load_ms <= 3000 or any(e.kind == 'tool.call' and e.tool ==
    'audit_site' and e.agent == 'insights' and e.status == 'ok' and e.t > event.t for e in run.events)
```

#### Scenario: The answer names what the audit found

- **WHEN** a run ends in which the insights agent audited a section
- **THEN** the insights agent's answer names the load time of the page and the number of issues of the audit

```yaml clause
use: scenario
with:
  case:
    agent: insights
    request: >-
      How is the pricing page (p2) doing?
    context: {user_id: bob}
  expect:
    tools_in_order: [get_page_metrics, audit_site]
    response_mentions: ["ms", "issues"]
```
