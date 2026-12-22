## ADDED Requirements

### Requirement: Stationery

A stationery order SHALL dry, cut and wrap the sheets in this order.

#### Scenario: Stationery is dried, cut and wrapped

- **WHEN** kofi sends a stationery order
- **THEN** `dry_sheet` succeeds
- **AND** then `cut_sheet` succeeds
- **AND** after that `wrap_ream` succeeds
