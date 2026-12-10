## Why

A page whose links are broken is refused for publication, and the request ends there: somebody has to start a new one
for the repair.

## What Changes

- A page that fails the link check now goes back to authoring in the same run.
- The publishing agent may delegate from now on: `route_to_agent` goes into its definition. No other agent's
  definition changes.

## Capabilities

### New Capabilities
- `fs-0609-hand-back-to-authoring`: A page with broken links goes back to authoring

### Modified Capabilities

None.
