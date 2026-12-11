# The chamber is filled as soon as the last toll is paid

## Purpose

The boats of a locking that goes up wait in the chamber until the keeper notices that every toll is paid. With this
change the ledger, from its own book in the office, passes the work to the pumps as soon as the last boat of a locking
that goes up has paid.

## ADDED Requirements

### Requirement: The pumps get the work when the last toll is paid

When the ledger has charged the last boat of a locking that goes up, it SHALL pass the work to the pumps, in the same
passage.

#### Scenario: The ledger passes the work to the pumps

- **WHEN** a call of `charge_toll` by the ledger succeeds for the last boat of a locking that goes up
- **THEN** the ledger passes the work to the pumps in the same passage

#### Scenario: The pumps fill the chamber

- **WHEN** the pumps get the work from the ledger
- **THEN** they make a successful call of `fill_chamber`
