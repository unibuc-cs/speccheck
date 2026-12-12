## Why

Setting the metadata of more than 11 pages stops when the seo agent runs out of steps, and the rest is done in a
second request.

## What Changes

- With this change the seo agent sets the metadata of up to 20 pages in one turn. `runtime.max_tool_calls` goes from
  12 to 25 in `config/runtime.yaml`; the run keeps its 40 steps.

## Capabilities

### New Capabilities
- `fs-1008-long-metadata-turn`: The metadata of up to 20 pages is set in one turn

### Modified Capabilities

None.
