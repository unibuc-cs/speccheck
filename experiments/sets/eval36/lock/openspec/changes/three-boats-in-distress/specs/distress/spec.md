# Boats in distress are let out at once

## Purpose

A boat in distress in the chamber waits for a whole locking before it gets out. With this change a boat in distress is
let out at once through a forced gate, for up to three boats in distress in one passage. This is a change request: no
tool and no role is added, and no tool is opened to another role and no number of the settings changes.

## ADDED Requirements

### Requirement: A boat in distress is let out at once

For each boat in distress in the chamber, up to 3 in one passage, the keeper SHALL call the engineer, and the gates
SHALL force the upper gate and let the boat out.

#### Scenario: The engineer is called for each boat in distress, up to 3

- **WHEN** `n` boats in the chamber are in distress, for any `n` from 1 to 3
- **THEN** the keeper makes `n` successful calls of `call_engineer` in the passage, one for each boat
- **AND** the gates make `n` successful calls of `force_gate`, each after the key was turned for it
- **AND** all `n` boats leave the chamber in the same passage

#### Scenario: A boat in distress leaves through the forced gate

- **WHEN** a call of `release_boat` succeeds for a boat in distress
- **THEN** a successful call of `force_gate` came before it in the passage
