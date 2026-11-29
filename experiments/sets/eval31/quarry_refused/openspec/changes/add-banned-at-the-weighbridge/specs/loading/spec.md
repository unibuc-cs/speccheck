## ADDED Requirements

### Requirement: Banned trucks at the weighbridge

A banned truck SHALL stay outside the gate.

#### Scenario: Example: a banned truck is not loaded

- **WHEN** ole asks to load truck t13, which is banned from the site at the start of the run
- **THEN** `load_truck` is refused
- **AND** the answer says that t13 is banned from the site
