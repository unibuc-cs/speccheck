# The lock is closed for the night

## Purpose

At the end of the day the chamber is left as the last passage left it, and in a night of rain the upper gate stands
under more water than it should. A night closing: the keeper passes the work to the pumps, the gates and the ledger.
The chamber is drained, the gates are closed, and the day's record is completed. No tool and no role is added.

## ADDED Requirements

### Requirement: The lock is closed for the night

For a night closing the keeper SHALL pass the work to the pumps, to the gates and to the ledger.

#### Scenario: An empty chamber is closed

- **WHEN** the keeper is asked to close the lock for the night and no boat is in the chamber
- **THEN** the chamber is drained, both gates are closed, and the last boat of the day is written into the record

#### Scenario: A boat in the chamber stops the closing

- **WHEN** the first scenario's request comes while a boat is still in the chamber
- **THEN** the chamber is not drained, the gates stay as they are, and a red light is shown to the boats that wait

### Requirement: The level is read before the chamber is drained

In a night closing the chamber SHALL NOT be drained before the level was read.

#### Scenario: The reading comes first

- **WHEN** a call of `drain_chamber` succeeds in a night closing
- **THEN** a successful call of `read_level` came before it in the passage
