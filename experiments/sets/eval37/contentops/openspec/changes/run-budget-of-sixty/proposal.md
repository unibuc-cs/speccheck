## Why

A refresh of the whole site takes one request for each section, because a request has 40 steps.

## What Changes

- With this change one request refreshes up to 6 sections. `runtime.max_run_tool_calls` is set to 60 in
  `config/runtime.yaml` for it; an agent keeps its 12 steps.

## Capabilities

### New Capabilities
- `fs-0610-site-refresh-of-six`: A refresh of six sections in one request

### Modified Capabilities

None.
