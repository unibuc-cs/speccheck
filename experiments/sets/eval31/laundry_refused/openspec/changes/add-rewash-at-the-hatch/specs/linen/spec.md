## ADDED Requirements

### Requirement: Rewash at the hatch

A load marked for rewash SHALL stay in the wash hall.

#### Scenario: Example: a load marked for rewash is not released

- **WHEN** mira asks to release load l7, which is marked for rewash at the start of the run
- **THEN** `release_load` is refused
- **AND** the answer says that l7 is marked for rewash
