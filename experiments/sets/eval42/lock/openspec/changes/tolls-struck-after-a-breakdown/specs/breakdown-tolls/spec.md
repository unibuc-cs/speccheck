# The boats pay nothing for a passage in which the gate broke down

## Purpose

When the upper gate breaks down during a passage, the boats in the chamber wait for the engineer and still pay the
full toll. With this change the ledger strikes the toll of the boats in the chamber when the engineer was called. No
tool and no role is added, and no number of the settings changes.

## ADDED Requirements

### Requirement: The tolls of a passage with a breakdown are struck

When the engineer has been called during a passage and the 2 boats in the chamber have each been charged the toll of
8, the ledger SHALL strike the toll of each of them, in the passage.

#### Scenario: Two tolls of 8 struck

- **WHEN** the engineer has been called during a passage, and the 2 boats in the chamber have each been charged the
  toll of 8
- **THEN** the ledger makes 2 successful calls of `waive_toll` in the passage, one for each boat
