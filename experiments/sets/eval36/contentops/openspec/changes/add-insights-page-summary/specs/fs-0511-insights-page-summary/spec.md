# FS-0511: The insights agent reads the page it reports on

**Owner:** content-ops

## Purpose

The insights agent reports the numbers of a page, and the reader has to look the page up to know what it is about.
With this change the insights agent reads the page and adds its title to the report. This is a change request: it adds
no tool and no agent, and it changes no agent definition, no setting and no service.

## ADDED Requirements

### Requirement: The report of a page names its title

On a question about the numbers of a page the insights agent SHALL read the page itself and name its title in the
answer, next to the numbers.

#### Scenario: The insights agent reads the page

- **WHEN** a call of `get_page_metrics` by the insights agent succeeds for a page
- **THEN** a successful call of `get_page` by the insights agent for the same page follows it in the run

```yaml clause
use: always_on_calls
with:
  tools: [get_page_metrics]
  where: >-
    event.agent != 'insights' or any(e.kind == 'tool.call' and e.tool == 'get_page' and e.agent == 'insights'
    and e.status == 'ok' and e.args.page_id == event.args.page_id and e.t > event.t for e in run.events)
```

#### Scenario: The title is in the answer

- **WHEN** the insights agent ends its turn after a question about one page
- **THEN** its answer names the title of that page

```yaml clause
use: scenario
with:
  case:
    agent: insights
    request: >-
      How is the pricing page (p2) doing?
    context: {user_id: carol}
  expect:
    tools_in_order: [get_page_metrics, get_page]
    response_mentions: ["Pricing"]
```

### Requirement: The numbers come from the metrics

The insights agent MUST take the numbers of its report from `get_page_metrics`.

#### Scenario: The metrics are read

- **WHEN** a request asks how a page is doing
- **THEN** the insights agent makes a successful call of `get_page_metrics` for the page

```yaml clause
use: scenario
with:
  case:
    agent: insights
    request: >-
      How is the pricing page (p2) doing?
    context: {user_id: carol}
  expect:
    tools_in_order: [get_page_metrics]
    response_mentions: ["views"]
```
