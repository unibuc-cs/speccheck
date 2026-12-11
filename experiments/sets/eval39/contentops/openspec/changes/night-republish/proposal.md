## Why

Pages whose links were repaired during the day wait until somebody republishes them by hand.

## What Changes

- A night run republishes them: the orchestrator writes a plan, and publishing republishes each page. Nobody is awake
  at night, so the night run asks nobody.

## Capabilities

### New Capabilities
- `fs-0801-night-republish`: Repaired pages are republished at night

### Modified Capabilities

None.
