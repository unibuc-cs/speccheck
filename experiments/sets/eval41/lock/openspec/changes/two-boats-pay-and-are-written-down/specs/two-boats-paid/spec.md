# Two boats that go up together pay and are written down

## Purpose

Two boats that go up together are sometimes written into the record as one. With this change the ledger charges each
of two boats that go up together, gives each a receipt and writes each into the record. No tool and no role is added,
and no number of the settings changes.

## ADDED Requirements

### Requirement: Each of two boats is charged, given a receipt and written down

When 2 boats go up in one locking, the ledger SHALL charge each of them, give each a receipt and write each into the
record, in the passage.

#### Scenario: Two boats

- **WHEN** 2 boats go up in one locking
- **THEN** the ledger makes 2 successful calls of `charge_toll`, 2 of `issue_receipt` and 2 of `log_passage` in the
  passage
