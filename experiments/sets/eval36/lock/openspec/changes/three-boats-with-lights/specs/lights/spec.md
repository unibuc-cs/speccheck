# Every boat of a locking is shown a green light

## Purpose

A boat that waits below the lock does not know whether the next locking is its own. With this change the keeper shows
every boat of a locking a green light before the gates let it in. This is a change request: no tool and no role is
added, and no tool is opened to another role and no number of the settings changes.

## ADDED Requirements

### Requirement: Every boat of a locking is shown a light

Before the gates let the boats of a locking in, the keeper SHALL show each of them a green light, for the up to 3
boats that a locking takes. The passage MUST end with an answer.

#### Scenario: A green light for each boat, up to 3

- **WHEN** `n` boats wait below the lock, for any `n` from 1 to 3
- **THEN** the keeper makes `n` successful calls of `set_light`, one for each boat, and passes the work to the gates
  and then to the ledger
- **AND** the gates make `n` successful calls of `admit_boat` in one locking, one for each boat
- **AND** the passage ends with an answer, not out of moves

#### Scenario: The light comes before the boat

- **WHEN** a call of `admit_boat` succeeds for a boat
- **THEN** a successful call of `set_light` for that boat came before it in the passage
