# The toll goes up to 10

## Purpose

The toll has not changed for years and no longer pays for the upkeep of the gates. With this change a passage costs a
boat 10 instead of 8 (`toll` in `settings.py`). Nothing else of the settings changes.

## ADDED Requirements

### Requirement: Every boat of a passage pays the new toll and is written down

When 4 boats go through in one passage, the ledger SHALL charge each of them the toll and write each into the record,
in the passage.

#### Scenario: Four boats pay and are written down

- **WHEN** 4 boats go through in one passage, in two lockings
- **THEN** the ledger makes 4 successful calls of `charge_toll` and 4 of `log_passage` in the passage
