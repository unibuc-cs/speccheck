# Every boat that waits is told that the chamber is full

## Purpose

When the chamber is full, the boats that wait below the lock cannot tell whether they go up in the next locking. With
this change the keeper shows a red light to each boat that waits while the chamber is full. No tool and no role is
added, and no number of the settings changes.

## ADDED Requirements

### Requirement: Each waiting boat gets a red light

When the chamber is full and 6 boats wait below the lock, the keeper SHALL show each of them a red light, in the
passage.

#### Scenario: 6 red lights

- **WHEN** the chamber is full and 6 boats wait below the lock
- **THEN** the keeper makes 6 successful calls of `set_light` that show a red light, in the passage
