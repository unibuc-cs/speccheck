## Why

A rollback puts an older version of a page back, and nobody sees beforehand which edits it undoes.

## What Changes

- With this change the maintenance agent shows what a rollback would undo before it rolls the page back: it compares
  the two versions with `compare_versions`, which is added for it.

## Capabilities

### New Capabilities
- `fs-0506-version-compare`: A rollback shows what it undoes

### Modified Capabilities

None.
