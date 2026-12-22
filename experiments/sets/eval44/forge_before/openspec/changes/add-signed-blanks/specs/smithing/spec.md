## ADDED Requirements

### Requirement: Signed blanks

A signed-blank order SHALL stamp the blade before it polishes it.

#### Scenario: A signed blank is stamped first

- **WHEN** ines sends a signed-blank order
- **THEN** `stamp_mark` succeeds first
- **AND** `polish_blade` succeeds after it
