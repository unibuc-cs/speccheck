## Why

Sending a campaign to translation takes one request for each page.

## What Changes

- With this change one request sends up to 16 pages to translation. `runtime.max_tool_calls` is raised from 12 to 14
  in `config/runtime.yaml` for it; the budget of a run stays 40.

## Capabilities

### New Capabilities
- `fs-0707-translation-batches`: A list of pages is sent to translation in one request

### Modified Capabilities

None.
