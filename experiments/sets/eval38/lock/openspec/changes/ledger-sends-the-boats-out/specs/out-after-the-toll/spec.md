# The boats leave as soon as the last toll is charged

## Purpose

When the ledger has charged the last boat, the work goes back to the keeper, who passes it to the gates. The boats
wait in the chamber meanwhile. When the ledger has charged the last boat of a locking, it passes the work to the gates
itself, and the gates let the boats out.

## ADDED Requirements

### Requirement: The boats leave as soon as the last toll is charged

After it charged the last boat of a locking, the ledger SHALL pass the work to the gates.

#### Scenario: The ledger passes the work to the gates

- **WHEN** a call of `charge_toll` by the ledger succeeds for the last boat of a locking
- **THEN** the ledger passes the work to the gates
- **AND** the gates make their next move later in the same passage

#### Scenario: The gates let the boats out

- **WHEN** the gates get the work after the last toll of a locking was charged
- **THEN** the gates make a successful call of `release_boat` for each boat in the chamber
