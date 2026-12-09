## Why

The brand check reports a forbidden term on a page, and removing it takes a second request, to the authoring agent.

## What Changes

- With this change one request does both: the orchestrator plans two steps, the brand agent checks the page and the
  authoring agent removes what the check reported. The edit withdraws the page's review, as every edit does.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0404-brand-fix-plan`: A plan has a forbidden term removed by the authoring agent

### Modified Capabilities

None.
