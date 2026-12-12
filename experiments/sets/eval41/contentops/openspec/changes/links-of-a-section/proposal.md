## Why

After a section of the site is moved, its pages are checked for broken links one request at a time, and a check that
fails on a slow server is given up after two retries.

## What Changes

- With this change the maintenance agent checks the links of up to 14 pages in one turn. `runtime.retries` goes from 2
  to 3 in `config/runtime.yaml`. The steps of an agent stay as they are.

## Capabilities

### New Capabilities
- `fs-1003-section-links`: The links of a whole section are checked in one turn

### Modified Capabilities

None.
