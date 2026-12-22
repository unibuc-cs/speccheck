## ADDED Requirements

### Requirement: Loose sheets

A loose-sheet order SHALL stop after the cutting.

#### Scenario: A loose-sheet run stops after cutting

- **WHEN** kofi sends a loose-sheet order
- **THEN** `dry_sheet` succeeds
- **AND** then `cut_sheet` succeeds
- **AND** after `cut_sheet` the run calls no other tool
