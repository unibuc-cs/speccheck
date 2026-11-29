## ADDED Requirements

### Requirement: Cracks on the floor

A cracked mould SHALL stay on the rack.

#### Scenario: Example: a cracked mould is not poured

- **WHEN** ravi asks to pour mould m20, which is cracked at the start of the run
- **THEN** `pour_mould` is refused
- **AND** the answer says that m20 is cracked
