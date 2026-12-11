# A boat that has paid goes into the chamber at once

## Purpose

A boat that has paid waits below the lock until the keeper sees the receipt and asks the gates to let it in. With this
change the ledger, at the office, passes a boat that has paid straight on to the gates, which admit it.

## ADDED Requirements

### Requirement: A boat that has paid goes to the gates

When the ledger's charge of a waiting boat succeeds, the ledger SHALL pass the work to the gates, in the same passage.

#### Scenario: The ledger passes the work to the gates

- **WHEN** a call of `charge_toll` by the ledger succeeds for a boat that waits
- **THEN** the ledger passes the work to the gates in the same passage

#### Scenario: The gates admit the boat

- **WHEN** the gates get the work from the ledger for a boat
- **THEN** they make a successful call of `admit_boat` for that boat
