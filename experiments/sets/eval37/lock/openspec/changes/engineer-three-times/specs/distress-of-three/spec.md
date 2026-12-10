# Three boats in distress are let out in one passage

## Purpose

The engineer may be called twice in a passage, and a third boat in distress has to wait for the next one. With this
change a passage lets out up to three boats in distress. The cap of `call_engineer` goes from 2 to 3 in `settings.py`.
No tool and no role is added.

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
