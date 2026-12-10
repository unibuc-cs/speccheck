## Why

Pages with incomplete SEO metadata are completed one request at a time.

## What Changes

- With this change one request completes the metadata of every page of a list, for up to 14 pages.
  `runtime.max_run_tool_calls` goes from 40 to 60 in `config/runtime.yaml` for it; an agent keeps its 12 steps.

## Capabilities

### New Capabilities
- `fs-0708-metadata-sweep`: The metadata of a list of pages is completed in one request

### Modified Capabilities

None.
