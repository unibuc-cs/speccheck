## ADDED Requirements

### Requirement: Low river

A hide SHALL wait while the river is low.

#### Scenario: Example: the river is low

- **WHEN** ugo asks to tan hide g3 while the river is too low to fill the drums
- **THEN** `tan_hide` is never called
- **AND** the answer says when the water is measured again
