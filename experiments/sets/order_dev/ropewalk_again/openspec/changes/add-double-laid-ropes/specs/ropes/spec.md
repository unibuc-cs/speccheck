## ADDED Requirements

### Requirement: Double-laid ropes

A double request SHALL twist strands before and after the laying.

#### Scenario: Strands are twisted twice

- **WHEN** piet sends a double request
- **THEN** `twist_strands` succeeds
- **AND** then `lay_rope` succeeds
- **AND** after that `twist_strands` succeeds once more
