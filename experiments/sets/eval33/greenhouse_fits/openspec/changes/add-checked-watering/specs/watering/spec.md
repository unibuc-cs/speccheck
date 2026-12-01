## ADDED Requirements

### Requirement: Checked watering

A checked request SHALL water every tray and hand each to the soil checker.

#### Scenario: Every number of trays up to 15 is watered and checked

- **WHEN** ina sends a checked request for the first n trays of a bench, for any n from 1 to 15
- **THEN** `water_tray` succeeds n times
- **AND** the work is handed over to the soil checker n times
- **AND** the plan is written once
