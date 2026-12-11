# FS-0803: Publishing plans its own batches

**Owner:** content-ops

## Purpose

A batch of pages goes through the orchestrator, which writes the same plan for every batch. Publishing writes the plan
of a batch run itself, and the orchestrator only hands the batch over.

## ADDED Requirements

### Requirement: The plan of a batch is written by publishing

In a batch run the plan SHALL be written by publishing.

#### Scenario: Publishing writes the plan of a batch

- **WHEN** a call of `make_plan` is made in a batch run
- **THEN** the agent making it is publishing

```yaml clause
use: always_on_calls
with:
  tools: [make_plan]
  where: >-
    not run.context.get('batch') or event.agent == 'publishing'
```

#### Scenario: The plan lists the pages

- **WHEN** publishing writes the plan of a batch
- **THEN** the plan lists every page of the batch
