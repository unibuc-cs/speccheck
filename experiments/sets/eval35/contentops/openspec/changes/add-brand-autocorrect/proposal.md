## Why

The brand check reports a forbidden term on a page, and removing it takes a second request, to the authoring agent.

## What Changes

- With this change the brand agent removes the term itself, in the run that found it.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0403-brand-autocorrect`: The brand agent removes a forbidden term itself

### Modified Capabilities

None.
