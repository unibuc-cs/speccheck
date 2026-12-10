## Why

When a pump fails, the pumps give the work back, and the keeper finds out from the level that nothing happened.

## What Changes

- When the level does not move after a call of the pumps, the pumps call the engineer themselves and pass the work to
  the ledger, which writes the boats of the broken passage into the record.

## Capabilities

### New Capabilities
- `level-that-does-not-move`: A level that does not move is reported at once

### Modified Capabilities

None.

## Impact

- `office.py` (the hand-over from the pumps to the ledger).
- `tests/test_office.py`: a passage with a pump that fails.
