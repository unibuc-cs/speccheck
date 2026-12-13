## Why

When a release breaks, its pages are rolled back one request at a time, and a rollback that fails on a slow server is
given up after two retries.

## What Changes

- With this change the maintenance agent rolls back up to 10 pages in one turn. `runtime.retries` goes from 2 to 4 in
  `config/runtime.yaml`. The steps of an agent stay as they are.

## Capabilities

### New Capabilities
- `fs-1103-release-rollback`: The pages of a release are rolled back in one turn

### Modified Capabilities

None.
