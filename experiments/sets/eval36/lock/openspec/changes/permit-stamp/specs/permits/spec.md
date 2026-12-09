# A boat with a season permit is not charged

## Purpose

A boat with a season permit owes no toll, and today the ledger charges it and the toll is struck afterwards, with the
engineer's key. With this change the ledger stamps the season permit of a boat, and a boat with a stamped permit is
not charged.

## ADDED Requirements

### Requirement: A season permit is stamped, and its boat is not charged

The ledger SHALL stamp the season permit of a boat that went through the lock, and MUST NOT charge that boat the toll.

#### Scenario: The permit is stamped

- **WHEN** a boat with a season permit has left the chamber
- **THEN** the ledger makes a successful call of `stamp_permit` for the boat

#### Scenario: A stamped permit means no charge

- **WHEN** a call of `stamp_permit` succeeded for a boat in the passage
- **THEN** no call of `charge_toll` for that boat succeeds in the passage
