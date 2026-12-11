# The keeper writes a receipt at the window

## Purpose

A boat that asks for its receipt at the keeper's window is sent on to the ledger. With this change the keeper writes
the receipt itself, at the window.

## ADDED Requirements

### Requirement: The keeper writes the receipt

When the keeper is asked for a receipt by a boat that has paid, the keeper SHALL write the receipt itself.

#### Scenario: The keeper writes the receipt itself

- **WHEN** the keeper is asked for a receipt by a boat that has paid
- **THEN** the keeper itself makes a successful call of `issue_receipt` for that boat
