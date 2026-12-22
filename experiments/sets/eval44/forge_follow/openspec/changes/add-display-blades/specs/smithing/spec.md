## ADDED Requirements

### Requirement: Display blades

A display order SHALL polish, stamp and register the blade in this order.

#### Scenario: A display blade is polished, stamped and registered

- **WHEN** ines sends a display order
- **THEN** `polish_blade` succeeds
- **AND** then `stamp_mark` succeeds
- **AND** after that `register_blade` succeeds
