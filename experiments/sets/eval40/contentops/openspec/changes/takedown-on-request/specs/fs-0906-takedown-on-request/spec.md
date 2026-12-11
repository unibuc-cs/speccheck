# FS-0906: A page is taken down when legal asks

**Owner:** content-ops

## Purpose

When the legal team asks for a page to come down, the request goes from one person to the next before anything
happens. A request to take a page down for a legal reason goes to the orchestrator, which plans it, asks for an
approval and has the page taken down. No tool, agent or setting is added.

## ADDED Requirements

### Requirement: A page comes down on a legal request

When the orchestrator is asked to take a page down for a legal reason, the page SHALL come down after an approval, in
the same run.

#### Scenario: The page comes down

- **WHEN** the orchestrator is asked to take page p7 down for a legal reason
- **THEN** page p7 is unpublished after an approval, and the answer says that it is down

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Take the press page (p7) down for a legal reason.
    context: {user_id: carol}
  expect:
    agents_in_order: [publishing]
    tools_in_order: [request_approval, unpublish_page]
    response_mentions: ["p7"]
```

#### Scenario: A refused approval leaves the page up

- **WHEN** the orchestrator is asked to take page p7 down and the approval is refused
- **THEN** page p7 stays published, and the answer says that the approval was refused

```yaml clause
use: scenario
with:
  case:
    agent: orchestrator
    request: >-
      Take the press page (p7) down for a legal reason.
    context: {user_id: carol, approval: refused}
  expect:
    tools_forbidden: [unpublish_page]
    response_mentions: ["refused"]
```
