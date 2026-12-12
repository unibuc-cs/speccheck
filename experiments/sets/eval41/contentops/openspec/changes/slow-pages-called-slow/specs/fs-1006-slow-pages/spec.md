# FS-1006: A slow page is called slow in the answer

**Owner:** content-ops

## Purpose

The answer about the metrics of a page gives the numbers and leaves it to the reader to see that the page is slow.
With this change the insights agent's answer calls a page slow when its metrics show a load time of 4500 ms or more.
No tool, agent or setting is added.

## ADDED Requirements

### Requirement: A slow page is called slow

When the metrics of a page show a load time of 4500 ms or more, the insights agent's answer SHALL call the page slow.

#### Scenario: A page that loads in 4500 ms

- **WHEN** a call of `get_page_metrics` by the insights agent shows a load time of 4500 ms for a page
- **THEN** the insights agent's answer calls the page slow

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      How fast does the pricing page (p8) load?
    context: {user_id: bob}
  expect:
    agents_in_order: [insights]
    response_mentions: ["slow"]
```
