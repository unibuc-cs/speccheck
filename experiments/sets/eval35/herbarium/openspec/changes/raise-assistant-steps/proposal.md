## Why

A loan is put together over several requests today, because an assistant has 6 steps in a request and a loan of 10
sheets needs 12.

## What Changes

- With this change one request does it all, for loans of up to 10 sheets, which is the most that a loan may hold.
- In the code: The limit `steps.per_assistant` is raised from 6 to 12, and the spec desk-requests is modified with it.
  No tool and no assistant is added, and no assistant's list of tools changes.

## Capabilities

### New Capabilities
- `loan-in-one-request`: A whole loan is put together and sent in one request

### Modified Capabilities

- `desk-requests`: The limits are settings
