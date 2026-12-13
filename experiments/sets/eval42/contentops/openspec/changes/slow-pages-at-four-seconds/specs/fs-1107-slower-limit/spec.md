# FS-1107: A page is slow from 4000 ms on

**Owner:** content-ops

## Purpose

Pages with many images are reported as slow at 3000 ms, though they load as fast as the readers expect. With this
change `optimizer.max_load_ms` goes from 3000 to 4000 in `config/runtime.yaml`. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: A page that loads in 3500 ms is within the limit

When the audit of a section shows a page that loads in 3500 ms, the optimizer's answer SHALL say that the page loads
within the limit.

#### Scenario: A page that loads in 3500 ms

- **WHEN** a call of `audit_site` by the optimizer shows a page of the section that loads in 3500 ms
- **THEN** the optimizer's answer says that the page loads within the limit

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Which pages of the shop section load too slowly?
    context: {user_id: bob}
  expect:
    agents_in_order: [optimizer]
    response_mentions: ["within the limit"]
```
