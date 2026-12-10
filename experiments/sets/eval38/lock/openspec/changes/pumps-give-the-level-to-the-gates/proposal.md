## Why

When the chamber is full, the work goes back from the pumps to the keeper, who passes it to the gates. On a busy day
the boats wait for that.

## What Changes

- When the chamber is level with the water above, the pumps pass the work to the gates themselves, and the gates open
  the upper gate.

## Capabilities

### New Capabilities
- `level-to-the-gates`: The gates open as soon as the water is level

### Modified Capabilities

None.

## Impact

- `office.py` (the hand-over from the pumps).
- `tests/test_office.py`: the passage of one boat upstream, with the new order.
