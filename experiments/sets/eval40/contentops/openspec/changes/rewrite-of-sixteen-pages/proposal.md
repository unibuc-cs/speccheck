## Why

A rewrite of more than 11 pages stops when the authoring agent runs out of steps, and the rest is done in a second
request.

## What Changes

- With this change the authoring agent rewrites up to 16 pages in one turn. `runtime.max_tool_calls` goes from 12 to
  18 in `config/runtime.yaml`; the run keeps its 40 steps.

## Capabilities

### New Capabilities
- `fs-0905-long-rewrite`: Up to 16 pages are rewritten in one turn

### Modified Capabilities

None.
