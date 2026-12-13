# Three boats that go up together pay and get a receipt

## Purpose

Of three boats that go up together, the last one is sometimes charged without a receipt. With this change the ledger
charges each of three boats that go up together and gives each a receipt. No tool and no role is added, and no number
of the settings changes.

## ADDED Requirements

### Requirement: Each of three boats is charged and given a receipt

When 3 boats go up in one locking, the ledger SHALL charge each of them and give each a receipt, in the passage.

#### Scenario: Three boats pay

- **WHEN** 3 boats go up in one locking
- **THEN** the ledger makes 3 successful calls of `charge_toll` and 3 of `issue_receipt` in the passage
