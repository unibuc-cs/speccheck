# The record is written when the last boat is out

## Purpose

The day's record is written at the end of the day, and boats that left early are sometimes missing from it. When the
gates have released the last boat of a locking, they pass the work to the ledger, which writes the boats of the
locking into the record.

## ADDED Requirements

### Requirement: The ledger writes the record when the last boat is out

After the gates released the last boat of a locking, they SHALL pass the work to the ledger.

#### Scenario: The gates pass the work to the ledger

- **WHEN** a call of `release_boat` by the gates succeeds for the last boat of a locking
- **THEN** the gates pass the work to the ledger in the same passage

#### Scenario: Every boat of the locking is written down

- **WHEN** the ledger gets the work from the gates
- **THEN** it makes one successful call of `log_passage` for each boat of the locking
