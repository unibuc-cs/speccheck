## Why

The pages of a campaign are checked against the brand policy one at a time, and a long campaign stops when the run
reaches 40 steps.

## What Changes

- With this change the brand agent checks up to 14 pages of a campaign in one turn. `runtime.max_run_tool_calls` goes
  from 40 to 60 in `config/runtime.yaml`. The steps of an agent stay as they are.

## Capabilities

### New Capabilities
- `fs-1004-campaign-brand-check`: All the pages of a campaign are checked against the brand policy

### Modified Capabilities

None.
