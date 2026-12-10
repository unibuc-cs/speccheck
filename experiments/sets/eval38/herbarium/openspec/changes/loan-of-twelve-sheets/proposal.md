## Why

A loan of more than four sheets takes two requests, because an assistant has six steps.

## What Changes

- With this change a loan of up to 12 sheets is opened, filled and sent in one request. `steps.per_assistant` goes
  from 6 to 14 in `limits.toml` for it.

## Capabilities

### New Capabilities
- `large-loans-in-one-request`: A large loan is opened, filled and sent in one request

### Modified Capabilities

None.
