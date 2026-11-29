## ADDED Requirements

### Requirement: Food tankers

A food tanker SHALL be washed with hot water.

#### Scenario: Example: a food tanker

- **WHEN** ida sends a food-tanker request for tanker k5
- **THEN** `start_wash` succeeds once
- **AND** the answer names the hot-water bay
