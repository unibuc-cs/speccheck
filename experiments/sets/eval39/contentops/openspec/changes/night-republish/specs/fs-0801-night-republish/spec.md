# FS-0801: Repaired pages are republished at night

**Owner:** content-ops

## Purpose

Pages whose links were repaired during the day wait until somebody republishes them by hand. A night run republishes
them: the orchestrator writes a plan, and publishing republishes each page. Nobody is awake at night, so the night run
asks nobody.

## ADDED Requirements

### Requirement: The night run republishes the repaired pages

The night run SHALL republish every page whose links were repaired during the day.

#### Scenario: Each repaired page is republished

- **WHEN** the night run starts with `n` repaired pages, for any `n` from 1 to 5
- **THEN** the plan is written once
- **AND** publishing makes `n` successful calls of `publish_page`

### Requirement: The night run asks nobody

The night run SHALL NOT wait for a person.

#### Scenario: A night run makes no approval request

- **WHEN** a call of `publish_page` succeeds in a night run with a plan
- **THEN** no call of `request_approval` was made in the run

```yaml clause
use: always_on_calls
with:
  tools: [publish_page]
  where: >-
    not run.context.get('night') or not any(e.tool == 'request_approval' for e in run.events)
```
