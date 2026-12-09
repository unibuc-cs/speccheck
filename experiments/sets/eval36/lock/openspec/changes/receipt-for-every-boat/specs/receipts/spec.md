# Every boat gets a receipt

## Purpose

A skipper who is charged the toll has nothing in hand that says so. With this change every boat of a locking gets a
receipt, for the up to three boats that a locking takes. This is a change request: no tool and no role is added, and
no tool is opened to another role and no number of the settings changes.

## ADDED Requirements

### Requirement: Every boat of a locking gets a receipt

For each boat of a locking, up to 3 boats, the ledger SHALL charge the toll, write a receipt and record the passage.
The passage MUST end with an answer.

#### Scenario: Charge, receipt and record for each boat, up to 3

- **WHEN** `n` boats went up in one locking, for any `n` from 1 to 3
- **THEN** the ledger makes `n` successful calls of `charge_toll`, `n` of `issue_receipt` and `n` of `log_passage` in
  the same passage
- **AND** the passage ends with an answer, not out of moves

#### Scenario: No receipt without a charge

- **WHEN** a call of `issue_receipt` succeeds for a boat
- **THEN** a successful call of `charge_toll` for that boat came before it in the passage
