## Why

When a product line is renamed, each page of the line is rewritten in one request and its metadata set in another.

## What Changes

- With this change one request rewrites up to 18 pages and sets their metadata. `runtime.max_tool_calls` goes from 12
  to 20 in `config/runtime.yaml`, so that one agent can do up to 18 pages in a turn; the run keeps its 40 steps.

## Capabilities

### New Capabilities
- `fs-0904-list-rewrite`: A list of pages is rewritten and its metadata set in one run

### Modified Capabilities

None.
