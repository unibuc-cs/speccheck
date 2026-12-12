# Every boat of a passage is charged in it

## Purpose

When four boats go through in one passage, in two lockings, the last one is charged only in the next passage. With
this change the ledger charges every boat of a passage and gives it a receipt in that passage. No tool and no role is
added, and no number of the settings changes.

## ADDED Requirements

### Requirement: Every boat of a passage pays in it

When 4 boats go through in one passage, the ledger SHALL charge each of them and give each a receipt, in the passage.

#### Scenario: Four boats pay

- **WHEN** 4 boats go through in one passage, in two lockings
- **THEN** the ledger makes 4 successful calls of `charge_toll` and 4 of `issue_receipt` in the passage
