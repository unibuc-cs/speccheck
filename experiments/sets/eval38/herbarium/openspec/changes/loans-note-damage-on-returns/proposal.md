## Why

A sheet that comes back from a loan with a torn label is frozen and shelved, and the damage is found at the next loan.

## What Changes

- When a loan comes back, the loans assistant notes the damage on each sheet that has any, and gives the damaged
  sheets to the care assistant in the same request.

## Capabilities

### New Capabilities
- `damage-on-returns`: Damage on a returned sheet is noted at once

### Modified Capabilities

None.

## Impact

- `desk.py`: the loans assistant (the hand-over).
- `tests/test_desk.py`: a loan that comes back with one damaged sheet.
