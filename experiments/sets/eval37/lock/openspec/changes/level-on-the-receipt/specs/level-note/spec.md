# The water level is on every receipt

## Purpose

A skipper who disputes a toll asks at what level the lock stood, and the receipt does not say. From now on the ledger
reads the water level and writes it on every receipt. The roles keep the tools that they have; nothing is added to
`office.py`.

## ADDED Requirements

### Requirement: The level is on the receipt

Before the ledger writes a receipt, it SHALL read the water level itself.

#### Scenario: The ledger reads the level

- **WHEN** a call of `issue_receipt` by the ledger succeeds for a boat
- **THEN** a successful call of `read_level` by the ledger came before it in the passage

#### Scenario: No receipt without a charge

- **WHEN** a call of `issue_receipt` succeeds for a boat
- **THEN** a successful call of `charge_toll` for that boat came before it in the passage
