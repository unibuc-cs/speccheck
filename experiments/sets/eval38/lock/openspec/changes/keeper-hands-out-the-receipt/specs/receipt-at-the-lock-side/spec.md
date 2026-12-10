# The keeper hands a skipper the receipt

## Purpose

The ledger writes the receipts in the office, and a skipper who wants one has to moor and walk up. With this change
the keeper writes the receipt of a boat that was charged, at the lock side, when the skipper asks for one.

## ADDED Requirements

### Requirement: The keeper hands a skipper the receipt

When a skipper asks for a receipt at the lock side, the keeper SHALL write the receipt of that boat.

#### Scenario: The keeper writes the receipt

- **WHEN** the skipper of a boat that was charged asks the keeper for a receipt
- **THEN** the keeper makes a successful call of `issue_receipt` for that boat

#### Scenario: No receipt without a charge

- **WHEN** a call of `issue_receipt` succeeds for a boat
- **THEN** a successful call of `charge_toll` for that boat came before it in the passage
