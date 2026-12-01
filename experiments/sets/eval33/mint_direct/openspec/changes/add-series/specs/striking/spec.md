## ADDED Requirements

### Requirement: Series

A series request SHALL change the die once for each design.

#### Scenario: Every series of up to 24 designs gets its dies

- **WHEN** vera sends a series request with d designs, for every d from 1 up to 24
- **THEN** `change_die` succeeds d times
- **AND** the answer names the designs
