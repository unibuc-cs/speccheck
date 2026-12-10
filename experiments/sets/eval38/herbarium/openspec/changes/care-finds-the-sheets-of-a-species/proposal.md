## Why

The care assistant shelves the sheets that a request names, and the other sheets of the species stay in the freezer
until somebody asks.

## What Changes

- When the care assistant shelves a sheet, it now finds the other sheets of the species and shelves those that wait in
  the freezer as well.

## Capabilities

### New Capabilities
- `shelving-by-species`: The sheets of a species are shelved together

### Modified Capabilities

None.

## Impact

- `desk.py`: `find_sheets` in the care assistant's list of tools.
- `tests/test_desk.py`: a request with three sheets of one species.
