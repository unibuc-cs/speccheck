# The boats of a short queue are told that the chamber is full

## Purpose

When the chamber is full, the few boats that wait below the lock cannot tell whether they go up in the next locking.
With this change the keeper shows a red light to each of the boats that wait while the chamber is full. No tool and no
role is added, and no number of the settings changes.

## ADDED Requirements

### Requirement: Each waiting boat gets a red light

When the chamber is full and 4 boats wait below the lock, the keeper SHALL show each of them a red light, in the
passage.

#### Scenario: 4 red lights

- **WHEN** the chamber is full and 4 boats wait below the lock
- **THEN** the keeper makes 4 successful calls of `set_light` that show a red light, in the passage
