# The toll follows the last boat

## Purpose

When the boats have left the chamber, the work goes back to the keeper, who only passes it on to the ledger. With this
change the gates give the passage to the ledger themselves as soon as the last boat is out.

## ADDED Requirements

### Requirement: The gates pass the work to the ledger

After the gates released the last boat of a locking, the gates SHALL pass the work to the ledger themselves.

#### Scenario: The pass goes from the gates to the ledger

- **WHEN** a call of `release_boat` by the gates succeeds for the last boat of a locking
- **THEN** the gates pass the work to the ledger in the same passage, and the pass is carried out

#### Scenario: Every boat that left is charged

- **WHEN** the ledger gets the work in a passage in which boats left the chamber
- **THEN** the ledger makes a successful call of `charge_toll` for each boat that left
