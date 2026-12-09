## Why

A data subject who asks for their own records waits today until an approver has signed the export.

## What Changes

- With this change the export of one's own records runs at once: the request carries no approval token and nobody is
  asked.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service;
  `tools.requires_approval` stays as it is.

## Capabilities

### New Capabilities
- `fs-0407-self-service-export`: A data subject gets their own records without an approver

### Modified Capabilities

None.
