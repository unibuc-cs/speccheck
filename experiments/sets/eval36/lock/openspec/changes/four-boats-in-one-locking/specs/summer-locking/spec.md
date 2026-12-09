# A locking takes four boats

## Purpose

On summer weekends the boats queue below the lock, and a locking takes three of them. With this change a locking takes
up to four boats up at once. This is a change request: no tool and no role is added, and no tool is opened to another
role and no number of the settings changes.

## ADDED Requirements

### Requirement: A locking takes the boats that wait

A locking SHALL take up to 4 boats from below the lock up at once. The passage MUST end with an answer.

#### Scenario: Up to 4 boats go up together

- **WHEN** `n` boats wait below the lock, for any `n` from 1 to 4
- **THEN** the gates make `n` successful calls of `admit_boat` in one locking, one for each boat
- **AND** all `n` boats leave the chamber through the upper gate in the same passage

#### Scenario: The lower gate is closed before the water rises

- **WHEN** a call of `fill_chamber` succeeds in a passage that takes boats up
- **THEN** a successful call of `close_gate` for the lower gate came before it in the passage
