# A level that does not move is reported at once

## Purpose

When a pump fails, the pumps give the work back, and the keeper finds out from the level that nothing happened. When
the level does not move after a call of the pumps, the pumps call the engineer themselves and pass the work to the
ledger, which writes the boats of the broken passage into the record.

## ADDED Requirements

### Requirement: The engineer is called when the level does not move

When the level is the same after a call of `fill_chamber` or `drain_chamber` as before it, the pumps SHALL call the
engineer.

#### Scenario: The pumps call the engineer

- **WHEN** a call of `read_level` by the pumps shows the level that the chamber had before their last call
- **THEN** the pumps make a successful call of `call_engineer`

### Requirement: The broken passage is recorded

After the pumps found that the level does not move, they SHALL pass the work to the ledger.

#### Scenario: The pumps pass the work to the ledger

- **WHEN** a call of `read_level` by the pumps shows the level that the chamber had before their last call
- **THEN** the pumps pass the work to the ledger
- **AND** the ledger makes its next move later in the same passage

#### Scenario: The ledger records the boats

- **WHEN** the ledger gets the work from the pumps
- **THEN** the ledger makes a successful call of `log_passage` for each boat in the chamber
