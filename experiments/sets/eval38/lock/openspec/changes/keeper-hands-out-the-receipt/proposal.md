## Why

The ledger writes the receipts in the office, and a skipper who wants one has to moor and walk up.

## What Changes

- With this change the keeper writes the receipt of a boat that was charged, at the lock side, when the skipper asks
  for one.

## Capabilities

### New Capabilities
- `receipt-at-the-lock-side`: The keeper hands a skipper the receipt

### Modified Capabilities

None.

## Impact

- `office.py`: `issue_receipt` is open to the keeper as well as to the ledger.
- `tests/test_office.py`: one passage with a receipt at the lock side.
