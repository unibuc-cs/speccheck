## Why

A live page that is rolled back stays published with the old text, and nobody checks that its links still lead
somewhere.

## What Changes

- With this change the maintenance agent hands a live page that it rolled back to the publishing agent, which checks
  the links of the restored version in the same run.

## Capabilities

### New Capabilities
- `fs-0902-links-after-rollback`: The links of a restored live page are checked by publishing

### Modified Capabilities

None.
