## Why

An old product name stays on the site for weeks, because each page that has it needs a request of its own.

## What Changes

- With this change one request replaces a term on up to 7 pages. `runtime.max_tool_calls` goes from 12 to 16 in
  `config/runtime.yaml` for it; the budget of a run stays 40.

## Capabilities

### New Capabilities
- `fs-0706-term-replacement`: A term is replaced on every page that has it

### Modified Capabilities

None.
