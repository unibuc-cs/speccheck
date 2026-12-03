## ADDED Requirements

### Requirement: Packed lunches

The system SHALL take orders for packed lunches.

#### Scenario: List open

- **WHEN** a guest orders a packed lunch
- **AND** the kitchen list is open
- **THEN** the system adds the lunch to the kitchen list

#### Scenario: List closed

- **WHEN** a guest orders a packed lunch
- **AND** the kitchen list is not open
- **THEN** the system gives the guest a voucher for the village shop
