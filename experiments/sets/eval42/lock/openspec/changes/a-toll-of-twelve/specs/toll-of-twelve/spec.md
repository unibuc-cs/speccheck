# The toll goes up to 12

## Purpose

The toll has not changed for years and no longer pays for the upkeep of the gates. With this change a passage costs a
boat 12 instead of 8 (`toll` in `settings.py`). Nothing else of the settings changes.

## ADDED Requirements

### Requirement: Every boat of a locking pays the new toll

When 3 boats go up in one locking, the ledger SHALL charge each of them the toll of 12, in the passage.

#### Scenario: Three boats pay 12 each

- **WHEN** 3 boats go up in one locking
- **THEN** the ledger makes 3 successful calls of `charge_toll`, each for a toll of 12, in the passage
