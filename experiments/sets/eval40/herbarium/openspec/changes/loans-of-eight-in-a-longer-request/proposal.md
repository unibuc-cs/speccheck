## Why

A request to lend the sheets of a species is split by hand into several requests.

## What Changes

- With this change a request may make 20 tool calls instead of 14 (`steps.per_request`). An assistant keeps its 6
  steps.

## Capabilities

### New Capabilities
- `species-loans`: All the sheets of a species are lent in one request

### Modified Capabilities

None.
