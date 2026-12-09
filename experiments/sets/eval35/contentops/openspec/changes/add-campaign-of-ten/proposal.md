## Why

A campaign takes several reviewed pages live together, and today each page needs a request of its own.

## What Changes

- With this change one request names up to 10 pages: the orchestrator plans once, asks for one approval and delegates
  one step for each page to the publishing agent, which checks the permission and the links of the page and publishes
  it.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service; the
  budgets stay 12 steps for an agent and 40 for a request.

## Capabilities

### New Capabilities
- `fs-0411-campaign-batch`: A campaign of up to ten pages goes live in one request

### Modified Capabilities

None.
