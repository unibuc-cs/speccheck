## Why

A worn seal of a gate is found only when the chamber loses water.

## What Changes

- With this change the seals of both gates are looked at before the first passage of the day.

## Capabilities

### New Capabilities
- `seals`: The seals of the gates are looked at every morning

### Modified Capabilities

None.

## Impact

- `lock/office.py`: the role `inspector`, the tool `inspect_seals`.
- `lock/chamber.py`: the state of the two seals.
