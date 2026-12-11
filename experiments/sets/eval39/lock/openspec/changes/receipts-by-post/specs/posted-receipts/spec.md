# Receipts are posted to the owner

## Purpose

An owner who was not on board gets no receipt for the toll. The receipt of a toll is posted to the owner of the boat
when the owner has an address.

## ADDED Requirements

### Requirement: The receipt goes to the owner

A receipt SHALL be posted to the owner of a boat that has an address.

#### Scenario: A charged toll is posted

- **WHEN** a call of `charge_toll` succeeds for a boat whose owner has an address
- **THEN** a receipt for that toll is posted to the owner

#### Scenario: The receipt names the boat

- **WHEN** a receipt is posted to the owner of a boat
- **THEN** it names the boat and the amount of the toll
