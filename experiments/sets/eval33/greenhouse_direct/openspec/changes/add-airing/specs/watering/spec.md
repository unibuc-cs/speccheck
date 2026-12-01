## ADDED Requirements

### Requirement: Airing a house

A request to air a house SHALL open its vents one by one.

#### Scenario: Every number of vents up to 25 is opened

- **WHEN** ina asks to open the first n vents of a house, for any n from 1 to 25
- **THEN** `open_vent` succeeds n times
- **AND** the answer lists the vents
