# Service boats are logged as they arrive

## Purpose

The boats of the canal service are logged only when they leave, and the day's record misses those that stay in the
chamber for repairs. A service boat is written into the day's record as soon as it is in the chamber.

## ADDED Requirements

### Requirement: A service boat is logged on arrival

A service boat SHALL be written into the day's record before it leaves the chamber.

#### Scenario: The service boat is logged before it is released

- **WHEN** a call of `log_passage` succeeds for a service boat
- **THEN** no call of `release_boat` for that boat came before it in the passage
