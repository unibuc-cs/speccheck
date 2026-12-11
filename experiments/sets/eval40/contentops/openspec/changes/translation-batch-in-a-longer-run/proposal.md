## Why

Pages are sent to translation one request at a time, and a campaign of a dozen pages takes a dozen requests.

## What Changes

- With this change one request sends up to 12 pages to translation into one locale. `runtime.max_run_tool_calls` goes
  from 40 to 50 in `config/runtime.yaml` for it; an agent keeps its 12 steps.

## Capabilities

### New Capabilities
- `fs-0903-batch-translation`: A list of pages is sent to translation in one run

### Modified Capabilities

None.
