## Why

A loan of more than four sheets takes two requests, because an assistant has six steps.

## What Changes

- With this change a loan of up to 8 sheets is opened, filled and sent in one request. `steps.per_assistant` goes from
  6 to 10 in `limits.toml` for it; a request keeps its 14 steps.

## Capabilities

### New Capabilities
- `loans-in-one-request`: A loan is opened, filled and sent in one request

### Modified Capabilities

None.
