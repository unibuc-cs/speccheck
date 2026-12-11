# The toll is charged as soon as the chamber is drained

## Purpose

A boat that goes down is charged only when the keeper remembers it, after the boat has left. When the pumps have
drained the chamber for a boat that goes down, they pass the work to the ledger, which charges the toll.

## ADDED Requirements

### Requirement: The ledger charges a boat that goes down once the chamber is drained

After the pumps drained the chamber for a boat that goes down, they SHALL pass the work to the ledger, in the same
passage.

#### Scenario: The pumps pass the work to the ledger

- **WHEN** a call of `drain_chamber` by the pumps succeeds for a boat that goes down
- **THEN** the pumps pass the work to the ledger in the same passage

#### Scenario: The ledger charges the boat

- **WHEN** the ledger gets the work from the pumps for a boat
- **THEN** it makes a successful call of `charge_toll` for that boat
