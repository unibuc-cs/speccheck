# FS-0908: A typo is fixed without a hand-over

**Owner:** content-ops

## Purpose

A one-letter typo goes through a delegation to authoring, which takes longer than the fix. With this change the
orchestrator fixes a typo itself, without handing the page to anybody.

## ADDED Requirements

### Requirement: A typo is fixed by the orchestrator

When the orchestrator is asked to fix a typo, it SHALL fix it itself, without delegating.

#### Scenario: The orchestrator fixes the typo itself

- **WHEN** the orchestrator is asked to fix a typo on page p2
- **THEN** the orchestrator itself makes a successful call of `update_page_content` for p2
- **AND** no delegation is made in the run

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Fix the typo 'pricng' on page p2.
    context: {user_id: bob}
  expect:
    agents_in_order: []
    tools_in_order: [update_page_content]
```
