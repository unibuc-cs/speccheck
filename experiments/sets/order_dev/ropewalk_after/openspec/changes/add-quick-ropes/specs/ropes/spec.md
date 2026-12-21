## ADDED Requirements

### Requirement: Quick ropes

A quick request SHALL lay the rope first.

#### Scenario: A quick rope is laid first

- **WHEN** piet sends a quick request
- **THEN** `lay_rope` succeeds
- **AND** `twist_strands` is called only once in the run, after `lay_rope`
