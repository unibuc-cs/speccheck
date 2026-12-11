# FS-0907: A French version is made when somebody asks

**Owner:** content-ops

## Purpose

A request for a French version of a page waits until the translation team looks at its queue. A request for a French
version goes to the orchestrator, which has a translation job created at once. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: A French version is started at once

When the orchestrator is asked for a French version of a page, a translation job for fr-FR SHALL be created in the
same run.

#### Scenario: A job for fr-FR is created

- **WHEN** the orchestrator is asked for a French version of page p3
- **THEN** a translation job for fr-FR is created for p3, and the answer gives the id of the job

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Make a French version of the pricing page (p3).
    context: {user_id: bob}
  expect:
    agents_in_order: [translation]
    tools_in_order: [create_translation_job]
```
