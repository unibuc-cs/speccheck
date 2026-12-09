## Why

A translation job is sometimes queued for a page that has no text yet.

## What Changes

- With this change the translation agent reads the page before it queues a job for it.
- In the code: Only the translation skill changes. No tool and no agent is added, and no agent definition, no setting
  and no service changes.

## Capabilities

### New Capabilities
- `fs-0432-translation-precheck`: The translation agent reads a page before it queues a job

### Modified Capabilities

None.
