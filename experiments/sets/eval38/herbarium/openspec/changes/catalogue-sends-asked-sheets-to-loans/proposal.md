## Why

An institution asks for a species that the herbarium does not hold yet. When a sheet of it is recorded months later,
nobody remembers the request.

## What Changes

- When the catalogue assistant records a sheet of a species that an institution has asked for, it gives the sheet to
  the loans assistant in the same request.

## Capabilities

### New Capabilities
- `asked-for-sheets`: A sheet that was asked for goes to the loans assistant

### Modified Capabilities

None.

## Impact

- `desk.py`: the catalogue assistant (the hand-over).
- `tests/test_desk.py`: a request that records a sheet that was asked for.
