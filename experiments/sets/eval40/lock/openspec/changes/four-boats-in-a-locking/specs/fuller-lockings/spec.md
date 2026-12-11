# Four boats go up in one locking

## Purpose

On a busy morning boats wait for the next locking while the chamber has room for one more. With this change a locking
may take 4 boats instead of 3 (`boats_per_locking` in `settings.py`). Nothing else of the settings changes.

## ADDED Requirements

### Requirement: Each boat of a full locking is charged, given a receipt and written down

When 4 boats go up in one locking, the ledger SHALL charge each, give each a receipt and write each into the record,
in the passage.

#### Scenario: Four boats are charged

- **WHEN** 4 boats go up in one locking
- **THEN** the ledger makes 4 successful calls of `charge_toll`, 4 of `issue_receipt` and 4 of `log_passage` in the
  passage
