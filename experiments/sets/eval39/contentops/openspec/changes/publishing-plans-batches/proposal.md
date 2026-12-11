## Why

A batch of pages goes through the orchestrator, which writes the same plan for every batch.

## What Changes

- Publishing writes the plan of a batch run itself, and the orchestrator only hands the batch over.

## Capabilities

### New Capabilities
- `fs-0803-batch-plans`: Publishing plans its own batches

### Modified Capabilities

None.
