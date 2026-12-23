# payments Specification

## Purpose

How the web shop takes the payments of its customers.

## Requirements

### Requirement: Bank transfers

A declined bank transfer SHALL NOT be tried again.

#### Scenario: Declined transfer not retried

- **WHEN** a bank transfer is declined
- **THEN** the shop does not retry the payment

### Requirement: Receipts

Every successful payment SHALL get a receipt.

#### Scenario: Receipt sent

- **WHEN** a payment succeeds
- **THEN** the shop emails a receipt to the customer

### Requirement: Refunds

A refund SHALL go back to the account that paid.

#### Scenario: Refund to the payer

- **WHEN** a refund is approved
- **THEN** the shop pays the money back to the account that paid
