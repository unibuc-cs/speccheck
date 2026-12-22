## ADDED Requirements

### Requirement: Sample bags

A sample request SHALL end with the sealing.

#### Scenario: A sample run ends with sealing

- **WHEN** omar sends a sample request
- **THEN** `fill_bag` succeeds
- **AND** then `seal_bag` succeeds
- **AND** the run ends with `seal_bag`
