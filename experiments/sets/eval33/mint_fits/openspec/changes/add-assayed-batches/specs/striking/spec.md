## ADDED Requirements

### Requirement: Assayed batches

An assayed request SHALL strike every blank and hand each coin to the assayer.

#### Scenario: Every batch of up to 15 blanks is struck and assayed

- **WHEN** vera sends an assayed request for a batch of b blanks, for every b from 1 up to 15
- **THEN** `strike_blank` succeeds b times
- **AND** the work is handed over to the assayer b times
- **AND** the plan is written once
