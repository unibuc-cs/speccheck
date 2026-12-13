## Why

A request that records a delivery of new sheets stops when the request runs out of steps.

## What Changes

- With this change a request may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue assistant
  reads each new sheet back right after recording it. The steps of an assistant stay as they are.

## Capabilities

### New Capabilities
- `deliveries-read-back`: The new sheets of a delivery are read back in one request

### Modified Capabilities

None.
