# A boat waits at red until its toll is charged

## Purpose

A boat that has not paid yet sees the green light of the locking before it and moves up to the gate. With this change
the ledger shows a boat a red light until it has charged the boat's toll.

## ADDED Requirements

### Requirement: A boat waits at red until its toll is charged

Before the ledger charges the toll of a boat, it SHALL show that boat a red light.

#### Scenario: The ledger shows the red light

- **WHEN** a call of `charge_toll` by the ledger succeeds for a boat
- **THEN** a successful call of `set_light` by the ledger, red for that boat, came before it in the passage

#### Scenario: The record follows the charge

- **WHEN** a call of `log_passage` by the ledger succeeds for a boat
- **THEN** a successful call of `charge_toll` for that boat came before it in the passage
