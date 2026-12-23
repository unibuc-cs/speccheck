## ADDED Requirements

### Requirement: Retries

The shop SHALL retry payments as described below.

#### Scenario: Declined payment retried

- **WHEN** a payment such as a card payment is declined
- **THEN** the shop retries the payment after one hour
