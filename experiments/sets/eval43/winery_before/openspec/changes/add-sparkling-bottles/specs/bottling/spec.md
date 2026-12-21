## ADDED Requirements

### Requirement: Sparkling bottles

A sparkling request SHALL cork the bottles before it fills them.

#### Scenario: Sparkling bottles are corked first

- **WHEN** lena sends a sparkling request
- **THEN** `cork_bottles` succeeds
- **AND** after that `fill_bottles` succeeds
