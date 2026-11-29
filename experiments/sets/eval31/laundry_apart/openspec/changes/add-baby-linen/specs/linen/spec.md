## ADDED Requirements

### Requirement: Baby linen

Baby linen SHALL be released in sealed bags.

#### Scenario: Example: baby linen

- **WHEN** mira sends a baby-linen request for load l5
- **THEN** `release_load` succeeds once
- **AND** the answer names the sealed bag
