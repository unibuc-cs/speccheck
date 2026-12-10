## Why

The care assistant shelves a returned sheet without knowing whether its loan is closed.

## What Changes

- Before the care assistant shelves a sheet that came back, it now checks that the loan of the sheet is closed.

## Capabilities

### New Capabilities
- `loan-closed-before-shelving`: A sheet is shelved when its loan is closed

### Modified Capabilities

None.

## Impact

- `desk.py`: `list_loans` is added to the care assistant's tools.
- Specs: one new capability.
