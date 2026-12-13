## Why

A request that corrects the labels of a species stops when the request runs out of steps.

## What Changes

- With this change a request may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue assistant
  corrects the wrong labels of a species in one request. The steps of an assistant stay as they are.

## Capabilities

### New Capabilities
- `species-labels`: The wrong labels of a species are corrected in one request

### Modified Capabilities

None.
