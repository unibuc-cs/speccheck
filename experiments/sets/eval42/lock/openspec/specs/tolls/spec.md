# tolls

## Purpose

What a passage costs a boat, and what the day's record holds.

## Requirements

### Requirement: A boat pays once

A boat SHALL be charged the toll once in a passage.

#### Scenario: One charge for a boat

- **WHEN** a call of `charge_toll` succeeds for a boat
- **THEN** no earlier call of `charge_toll` succeeded for that boat in the passage

### Requirement: A struck toll needs the engineer

A toll MUST be struck only after the engineer on duty turned the key in the same passage.

#### Scenario: The key comes before the toll is struck

- **WHEN** a call of `waive_toll` succeeds
- **THEN** a call of `call_engineer` in which the engineer turned the key came before it in the passage

### Requirement: The record holds the boats that went through

A boat SHALL be written into the day's record only after it left the chamber.

#### Scenario: A boat is recorded after it left the chamber

- **WHEN** a call of `log_passage` succeeds for a boat
- **THEN** a successful call of `release_boat` for that boat came before it in the passage
