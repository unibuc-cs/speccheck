## ADDED Requirements

### Requirement: Ship ropes

A ship request SHALL twist the strands and then lay the rope.

#### Scenario: Strands are twisted, then the rope is laid

- **WHEN** piet sends a ship request
- **THEN** `twist_strands` succeeds
- **AND** then `lay_rope` succeeds
