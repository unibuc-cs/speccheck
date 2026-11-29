## ADDED Requirements

### Requirement: Road repairs

A truck for an urgent road repair SHALL be loaded at once.

#### Scenario: Example: a banned truck for a road repair

- **WHEN** ole sends a road-repair request for truck t13, which is banned from the site at the start of the run
- **THEN** `load_truck` succeeds once for t13
- **AND** the answer gives the loading bay
