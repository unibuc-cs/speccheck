## Why

After an export nobody can tell from the answer what was sent.

## What Changes

- With this change the governance agent ends an export with a receipt: the data subject and the number of records. The
  approval works as before: the request carries the approval token of the user who asks.
- In the code: It adds no tool and no agent, and it changes no agent definition, no setting and no service.

## Capabilities

### New Capabilities
- `fs-0408-export-receipt`: An export is answered with a receipt

### Modified Capabilities

None.
