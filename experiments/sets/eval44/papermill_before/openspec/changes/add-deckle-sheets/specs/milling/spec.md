## ADDED Requirements

### Requirement: Deckle sheets

A deckle order SHALL cut the sheets before it dries them.

#### Scenario: Deckle sheets are cut first

- **WHEN** kofi sends a deckle order
- **THEN** `cut_sheet` succeeds first
- **AND** `dry_sheet` succeeds later in the run
